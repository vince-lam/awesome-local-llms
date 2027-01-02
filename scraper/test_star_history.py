import sqlite3
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd

from scraper import star_history as history
from scraper import update_stats as stats

D = date.fromisoformat
LATER = datetime(2027, 2, 1, tzinfo=timezone.utc)


class Db:
    def __init__(self, path=":memory:"):
        self.conn = sqlite3.connect(path)

    def query(self, sql, args=None):
        return [list(row) for row in self.conn.execute(sql, args or [])]

    def execute(self, sql, args=None):
        self.conn.execute(sql, args or [])

    def transaction(self, statements):
        self.conn.commit()
        with self.conn:
            for sql, args in statements:
                self.conn.execute(sql, args)


def response(status=200, body=None, headers=None):
    return Mock(status_code=status, headers=headers or {}, text="", json=Mock(return_value=body))


class EstimateTest(unittest.TestCase):
    def test_counts_back_from_our_first_count(self):
        daily = {D("2027-01-02"): 30, D("2027-01-01"): 60, D("2026-12-31"): 3}
        rows = history.estimate(daily, D("2027-01-02"), 1000, now=LATER)
        self.assertEqual(len(rows), 30)
        self.assertEqual(rows[-3:], [(D("2026-12-30"), 927), (D("2026-12-31"), 928), (D("2027-01-01"), 950)])
        self.assertEqual(rows[0], (D("2026-12-03"), 927))

    def test_first_day_still_in_progress(self):
        # By 10:00 GitHub has ten hours of stars, eight of them before our count.
        now = datetime(2027, 1, 2, 10, tzinfo=timezone.utc)
        rows = history.estimate({D("2027-01-02"): 100}, D("2027-01-02"), 1000, now=now)
        self.assertEqual(rows[-1], (D("2027-01-01"), 920))

    def test_stops_at_creation_and_never_goes_below_zero(self):
        rows = history.estimate({D("2027-01-01"): 90}, D("2027-01-02"), 50, D("2026-12-31"), LATER)
        self.assertEqual(rows, [(D("2026-12-31"), 0), (D("2027-01-01"), 0)])
        self.assertEqual(history.estimate({}, D("2027-01-02"), 50, D("2027-01-02"), LATER), [])


class RebuildTest(unittest.TestCase):
    def setUp(self):
        self.db = Db()
        self.db.conn.executescript((Path(__file__).parents[1] / "db/schema.sql").read_text())
        week = int(datetime(2026, 12, 27, tzinfo=timezone.utc).timestamp())
        self.body = [{"week": week, "total": 70, "days": [10] * 7}]
        for repo_id, name in enumerate(("new", "tracked", "hidden"), 1):
            self.db.execute("INSERT INTO repos (id, full_name, owner, name, url, hidden_reason) VALUES (?, ?, 'a', ?, '', ?)",
                            [repo_id, f"a/{name}", name, "spam" if name == "hidden" else None])
        self.count(1, "2027-01-02", 500)
        self.count(3, "2027-01-02", 500)
        for day in range(40):
            self.count(2, (D("2027-01-02") - timedelta(days=day)).isoformat(), 900 - day)
        stats.refresh_denormalized_columns(self.db)
        self.session = Mock()
        self.session.get.return_value = response(body=self.body)

    def count(self, repo_id, day, stars):
        self.db.execute("INSERT INTO snapshots (repo_id, scraped_date, stars, forks) VALUES (?, ?, ?, 7)", [repo_id, day, stars])

    def test_fills_growth_for_new_repos_only_and_only_once(self):
        self.assertEqual(history.rebuild(self.db, self.session, 10, apply=True, now=LATER), 1)
        stats.refresh_denormalized_columns(self.db)
        self.assertEqual(self.db.query("SELECT full_name, tracked_since, snapshot_count, latest_stars, latest_forks, delta_1d, delta_7d, delta_30d FROM repos ORDER BY id"), [
            ["a/new", "2027-01-02", 31, 500, 7, 10, 63, 63],
            ["a/tracked", None, 40, 900, 7, 1, 7, 30],
            ["a/hidden", None, 1, 500, 7, None, None, None],
        ])
        self.assertEqual(history.rebuild(self.db, self.session, 10, apply=True, now=LATER), 0)

    def test_dry_run_saves_nothing(self):
        before = self.db.conn.total_changes
        self.assertEqual(history.rebuild(self.db, self.session, 10, now=LATER), 1)
        self.assertEqual(self.db.conn.total_changes, before)

    def test_keeps_our_own_counts(self):
        self.count(1, "2026-12-20", 123)
        self.db.transaction(history.save_statements(1, D("2027-01-02"), [(D("2026-12-20"), 400), (D("2026-12-21"), 401)]))
        self.assertEqual(self.db.query("SELECT scraped_date, stars FROM snapshots WHERE repo_id = 1 ORDER BY 1")[:2], [["2026-12-20", 123], ["2026-12-21", 401]])

    def test_failed_and_limited_reads_are_left_for_the_next_run(self):
        for reply in (response(404), response(429), response(body={"message": "odd"}), response(body=self.body, headers={"X-RateLimit-Remaining": "50"})):
            self.session.get.return_value = reply
            self.assertEqual(history.rebuild(self.db, self.session, 10, apply=True), 0)
            self.assertEqual(self.db.query("SELECT tracked_since FROM repos WHERE id = 1"), [[None]])

    def test_reads_without_the_token_when_an_organisation_refuses_it(self):
        self.session.get.return_value = response(403, headers={"X-GitHub-SSO": "required"})
        with patch.object(history.github_public, "get", return_value=response(body=self.body)):
            self.assertEqual(history.rebuild(self.db, self.session, 10, apply=True, now=LATER), 1)

    def test_merging_a_renamed_repo_keeps_only_our_own_counts(self):
        history.rebuild(self.db, self.session, 10, apply=True, now=LATER)
        own = self.db.query("SELECT scraped_date, stars FROM snapshots WHERE repo_id = 2 ORDER BY 1")
        for old, new in (("a/tracked", "a/new"), ("a/new", "a/tracked")):
            with self.subTest(old=old):
                db = Db()
                self.db.conn.backup(db.conn)
                frame = pd.DataFrame([{"Owner": "a", "Repository Name": new[2:], "_requested_repo": old}])
                with patch("builtins.print"):
                    stats.reconcile_repository_names(db, frame)
                kept = db.query("SELECT s.scraped_date, s.stars FROM snapshots s JOIN repos r ON r.id = s.repo_id WHERE r.full_name = ? ORDER BY 1", [new])
                # Both counted 2 January; the surviving row's count wins there.
                self.assertEqual(kept[:-1], own[:-1])
                self.assertEqual(db.query("SELECT tracked_since FROM repos WHERE full_name = ?", [new]), [[None]])


if __name__ == "__main__":
    unittest.main()
