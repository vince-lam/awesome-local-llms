import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scraper import daily_stats as daily
from scraper import update_stats as stats


def row(name):
    return {"_requested_repo": name, "_stars": 1}


class CheckpointTest(unittest.TestCase):
    def setUp(self):
        self.manifest = {
            "date": "2026-12-02",
            "entries": [{"repo": f"a/repo-{i}"} for i in range(80)],
        }
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)

    def test_resumes_checkpoint_after_rate_limit(self):
        previous = self.path / "stats-shard-0-1/checkpoint.json"
        resumed = self.path / "stats-shard-0-2/checkpoint.json"
        with patch.object(stats, "BATCH_SIZE", 10), patch.object(daily.time, "sleep"):
            with patch.object(stats, "fetch_batch", side_effect=[
                [row(entry["repo"]) for entry in daily.shard_entries(self.manifest, 0)[:10]],
                stats.GitHubRateLimited("test"),
            ]):
                self.assertFalse(daily.collect(self.manifest, 0, None, previous, None, {}))
            with patch.object(stats, "fetch_batch", side_effect=lambda _, entries, *__: [
                row(entry["repo"]) for entry in entries
            ]) as fetch:
                self.assertTrue(daily.collect(self.manifest, 0, daily.read_json(previous), resumed, None, {}))
                self.assertEqual(len(fetch.call_args.args[1]), 10)
        self.assertEqual(daily.newest_checkpoint(self.path, 0), resumed)
        self.assertEqual(len(daily.read_json(resumed)["results"]), 20)

    def test_bounds_retries_and_never_fans_out_to_every_repo(self):
        self.manifest["entries"] = [{"repo": f"a/repo-{i}"} for i in range(560)]
        with patch.object(stats, "fetch_batch", return_value=None) as fetch, patch.object(daily.time, "sleep"):
            self.assertFalse(daily.collect(self.manifest, 1, None, self.path / "failed.json", None, {}))
        self.assertEqual(fetch.call_count, 15)
        self.assertTrue(all(len(call.args[1]) > 1 for call in fetch.call_args_list))

    def test_publication_checks_every_shard_and_repository_coverage(self):
        for shard in range(daily.SHARD_COUNT):
            path = self.path / f"stats-shard-{shard}-1/checkpoint.json"
            results = {entry["repo"]: row(entry["repo"]) for entry in daily.shard_entries(self.manifest, shard)}
            daily.save_json(path, {"manifest": daily.manifest_digest(self.manifest), "shard": shard, "results": results})
        self.assertEqual(len(daily.verified_rows(self.manifest, self.path)), 80)
        checkpoint = daily.read_json(path)
        name = next(iter(checkpoint["results"]))
        checkpoint["results"][name] = None
        daily.save_json(path, checkpoint)
        self.assertEqual(len(daily.verified_rows(self.manifest, self.path)), 79)
        for name in list(checkpoint["results"])[:9]:
            checkpoint["results"][name] = None
        daily.save_json(path, checkpoint)
        with patch.object(daily, "open_db") as db:
            with self.assertRaisesRegex(RuntimeError, "reported unavailable"):
                daily.publish(self.manifest, self.path)
            db.assert_not_called()
        del checkpoint["results"][name]
        daily.save_json(path, checkpoint)
        with self.assertRaisesRegex(RuntimeError, "incomplete"):
            daily.verified_rows(self.manifest, self.path)

    def test_unresolved_requests_still_count_against_global_coverage(self):
        self.manifest["entries"] = [{"repo": f"a/repo-{i}"} for i in range(400)]
        for shard in range(daily.SHARD_COUNT):
            entries = daily.shard_entries(self.manifest, shard)
            results = {e["repo"]: row(e["repo"]) for e in entries[2:]}
            results[entries[2]["repo"]] = None
            daily.save_json(self.path / f"stats-shard-{shard}-1/checkpoint.json", {
                "manifest": daily.manifest_digest(self.manifest), "shard": shard, "results": results,
            })
        with self.assertRaisesRegex(RuntimeError, "coverage"):
            daily.verified_rows(self.manifest, self.path)

    def test_publication_keeps_summary_and_freshness_together(self):
        conn = sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        conn.executescript((Path(__file__).parents[1] / "db/schema.sql").read_text())
        name = "a/one"
        conn.execute("INSERT INTO repos (full_name, owner, name, url) VALUES (?, 'a', 'one', '')", [name])
        conn.commit()
        db = Mock()
        db.execute.side_effect = conn.execute
        db.query.side_effect = lambda sql, args=(): conn.execute(sql, args).fetchall()

        def write(statements):
            with conn:
                for sql, args in statements:
                    conn.execute(sql, args)

        db.executemany.side_effect = write
        def transaction(statements):
            conn.execute("BEGIN IMMEDIATE")
            write(statements)

        db.transaction.side_effect = transaction
        self.manifest["entries"] = [{"repo": name}]
        for shard in range(daily.SHARD_COUNT):
            results = {name: {
                **row(name), "Owner": "a", "Repository Name": "one",
                "Stars": 23, "Forks": 2, "Issues": 1, "_days": 1,
            }} if shard == 0 else {}
            daily.save_json(self.path / f"stats-shard-{shard}-1/checkpoint.json", {
                "manifest": daily.manifest_digest(self.manifest), "shard": shard, "results": results,
            })
        conn.execute("""
            CREATE TRIGGER reject_timestamp BEFORE INSERT ON site_meta
            BEGIN SELECT RAISE(ABORT, 'test rejection'); END
        """)
        with patch.object(daily, "open_db", return_value=db), patch.object(stats, "invalidate_website_cache") as callback:
            with self.assertRaises(sqlite3.IntegrityError):
                daily.publish(self.manifest, self.path)
            self.assertIsNone(conn.execute("SELECT latest_stars FROM repos").fetchone()[0])
            callback.assert_not_called()
            conn.execute("DROP TRIGGER reject_timestamp")
            daily.publish(self.manifest, self.path)
            callback.assert_called_once()
        self.assertEqual(conn.execute("SELECT latest_stars FROM repos").fetchone()[0], 23)
        self.assertEqual(conn.execute("SELECT scraped_date FROM snapshots").fetchall(), [("2026-12-02",)])
        self.assertIsNotNone(conn.execute("SELECT value FROM site_meta WHERE key='stats_updated_at'").fetchone())

    def test_graphql_partial_payload_is_retried_and_not_found_is_explicit(self):
        response = Mock(ok=True, headers={})
        entry = [{"repo": "a/gone"}]
        with patch.object(stats, "_post", return_value=response):
            for payload in ({"data": {}}, {"data": {"r0": None}}, {
                "data": {"r0": None}, "errors": [{"type": "INTERNAL", "path": ["r0"]}],
            }):
                response.json.return_value = payload
                self.assertIsNone(stats.fetch_batch(Mock(), entry, {}))
            response.json.return_value = {
                "data": {"r0": None}, "errors": [{"type": "NOT_FOUND", "path": ["r0"]}],
            }
            self.assertEqual(stats.fetch_batch(Mock(), entry, {}), [])


class ContributorRotationTest(unittest.TestCase):
    def test_rotation_cap_resumes_and_retains_last_successful_value(self):
        conn = sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        conn.executescript((Path(__file__).parents[1] / "db/schema.sql").read_text())
        conn.executemany(
            "INSERT INTO repos (full_name, owner, name, url) VALUES (?, 'a', ?, '')",
            [(f"a/{i}", str(i)) for i in range(7)],
        )
        db = Mock()
        db.execute.side_effect = lambda sql: conn.execute(sql)
        db.query.side_effect = lambda sql, args=(): conn.execute(sql, args).fetchall()
        db.executemany.side_effect = lambda statements: [
            conn.execute(sql, args) for sql, args in statements
        ]
        with patch.object(stats, "_fetch_one_contributor_count", return_value=("a/0", 42)) as fetch:
            daily.refresh_contributors(db, None, "2026-12-02")
            daily.refresh_contributors(db, None, "2026-12-02")
            fetch.assert_called_once_with(None, "a/0")
        with patch.object(stats, "_fetch_one_contributor_count", return_value=("unused", None)) as fetch:
            for day in range(3, 10):
                daily.refresh_contributors(db, None, f"2026-12-{day:02}")
            self.assertEqual(fetch.call_args.args[1], "a/0")
        self.assertEqual(stats.load_contributor_counts(db)["a/0"], 42)
