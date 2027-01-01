from datetime import date, timedelta
import sqlite3
import unittest
from unittest.mock import Mock, patch

from scraper import discover
from scraper.spam import owners_by_description, readme_signals, spam_signals

TODAY = date(2026, 12, 30)
LONG = "AI Manus is a general-purpose AI Agent system that supports tools"


def item(name="owner/tool", stars=500, forks=0, age=8, description="A tool", topics=()):
    return {"full_name": name, "stargazers_count": stars, "forks_count": forks,
            "created_at": f"{TODAY - timedelta(days=age)}T10:00:00Z",
            "description": description, "topics": list(topics),
            "language": "Python", "archived": False, "html_url": f"https://github.com/{name}"}


def signals(owners=None, **kwargs):
    return spam_signals(discover.shape_candidate(item(**kwargs)), owners or {}, TODAY)


class SpamSignalsTest(unittest.TestCase):
    def test_young_popular_repo_without_forks(self):
        self.assertEqual(len(signals()), 1)
        for clean in ({"forks": 1}, {"stars": 99}, {"age": 61}):
            with self.subTest(clean=clean):
                self.assertEqual(signals(**clean), [])

    def test_description_shared_by_three_owners(self):
        owners = owners_by_description((f"{o}/x", LONG) for o in ("a", "b", "c"))
        self.assertEqual(len(signals(owners, forks=9, description=f" {LONG.upper()}\n")), 1)
        self.assertEqual(signals(owners, forks=9, description=LONG, age=400), [])

    def test_shared_descriptions_that_are_honest(self):
        siblings = owners_by_description((f"a/{n}", LONG) for n in ("js", "py", "go"))
        self.assertEqual(signals(siblings, forks=9, description=LONG), [])
        short = owners_by_description((f"{o}/x", "Agent skills") for o in "abc")
        self.assertEqual(signals(short, forks=9, description="Agent skills"), [])

    def test_search_bait_topics(self):
        bait = ["llama-cpp-tutorial", "llama-cpp-windows-11", "llm"]
        self.assertEqual(len(signals(name="x/llama.cpp", forks=9, topics=bait)), 1)
        self.assertEqual(signals(name="x/llama.cpp", forks=9, topics=bait[1:]), [])
        self.assertEqual(signals(name="x/mcp", forks=9, topics=["mcp-server", "mcp-client"]), [])

    def test_copied_product_description(self):
        self.assertEqual(len(signals(forks=9, description="strix — Adapted from a trending project")), 1)


class ReadmeSignalsTest(unittest.TestCase):
    def test_fake_repo_templates(self):
        for readme in (
            "## Navigation\n- [Requirements](#readme-section-1)",
            "### \U0001f680 PowerShell Quick Install\n[](https://A.github.io/b/)",
            "### \u2328\ufe0f PowerShell Command Button\n[](https://a.github.io/b/)",
            '<img src="https://img.shields.io/badge/Type-Reference-7c3aed">',
            '<a href="https://a.github.io/x/"><b>Essential Tutorial Docs</b></a>',
            "[](https://github.com/a/b/releases/download/v1/b-x64.msi)\n"
            "[](https://github.com/a/b/releases/download/v1/install.ps1)",
        ):
            with self.subTest(readme=readme):
                self.assertEqual(len(readme_signals("a/b", readme)), 1)

    def test_honest_readmes(self):
        for readme in (
            None, "", "# Tool\n## Install with PowerShell on Windows\nirm https://x.dev/install.ps1 | iex",
            "## PowerShell\n[](https://github.com/a/b/releases/download/v1/b.msi)",
            "## PowerShell Install\nDocs: https://a.github.io/b/",
            "### \U0001f680 PowerShell Install\nwinget install b",
            "[](https://github.com/a/b/releases/download/v1/b.msi)\n"
            "[](https://github.com/other/tool/releases/download/v1/install.ps1)",
        ):
            with self.subTest(readme=readme):
                self.assertEqual(readme_signals("a/b", readme), [])


class Db:
    """In-memory stand-in for TursoClient, using the candidates schema."""

    def __init__(self, candidates=()):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript("""
            CREATE TABLE repos (full_name TEXT, hidden_reason TEXT);
            CREATE TABLE candidates (
                full_name TEXT UNIQUE, description TEXT, topics TEXT, language TEXT,
                stars INTEGER, archived INTEGER, url TEXT, reason TEXT,
                status TEXT NOT NULL DEFAULT 'new',
                discovered_at TEXT NOT NULL DEFAULT '2026-12-30', decided_at TEXT);""")
        # discovered_at is old throughout: a hold runs from its own start date.
        self.db.executemany(
            "INSERT INTO candidates (full_name, status, decided_at, discovered_at) "
            "VALUES (?, ?, ?, '2026-12-16')", candidates)

    def query(self, sql, args=()):
        return [list(r) for r in self.db.execute(sql, args)]

    def executemany(self, statements):
        for sql, args in statements:
            self.db.execute(sql, args)

    def statuses(self):
        return dict(self.db.execute("SELECT full_name, status FROM candidates"))


class DiscoverHoldTest(unittest.TestCase):
    def run_discover(self, db, found, live=None, argv=()):
        def get(url, timeout):
            body = (live or {}).get(url.removeprefix(discover.REPO_URL))
            return Mock(status_code=200 if body else 404, ok=bool(body), json=lambda: body)

        clock = Mock(wraps=discover.datetime)
        clock.now.return_value = discover.datetime(2026, 12, 30, tzinfo=discover.timezone.utc)
        env = {"GITHUB_TOKEN": "x", "TURSO_DATABASE_URL": "x", "TURSO_AUTH_TOKEN": "x"}
        with patch.dict("os.environ", env), \
                patch("sys.argv", ["discover.py", "--max-base", "1", "--skip-recency", *argv]), \
                patch.object(discover, "TursoClient", return_value=db), \
                patch.object(discover, "make_session", return_value=Mock(get=get)), \
                patch.object(discover, "search_repos", return_value=found), \
                patch.object(discover, "datetime", clock), \
                patch.object(discover, "REQUEST_DELAY", 0):
            discover.main()
        return db.statuses()

    def test_suspicious_repos_never_reach_the_classifier(self):
        db = Db([("a/waiting", "new", None), ("a/approved", "accepted", "2026-12-29")])
        found = [item(n) for n in ("a/fresh", "a/waiting", "a/approved")] + [item("a/clean", forks=3)]
        self.assertEqual(self.run_discover(db, found), {
            "a/fresh": "held", "a/waiting": "held", "a/approved": "accepted", "a/clean": "new"})
        self.assertIn("no forks", db.query(
            "SELECT reason FROM candidates WHERE full_name = 'a/fresh'")[0][0])

    def test_held_repos_are_rechecked_when_the_hold_ends(self):
        db = Db([("a/early", "held", "2026-12-17"), ("a/clean", "held", "2026-12-15"),
                 ("a/still", "held", "2026-12-15"), ("a/gone", "held", "2026-12-15")])
        live = {"a/early": item("a/early", forks=5), "a/clean": item("a/clean", forks=5),
                "a/still": item("a/still")}
        self.assertEqual(self.run_discover(db, [], live), {
            "a/early": "held", "a/clean": "new", "a/still": "held", "a/gone": "rejected"})

    def test_new_repo_from_the_owner_of_a_hidden_fake_is_held(self):
        db = Db([("Faker/waiting", "new", None)])
        db.executemany([("INSERT INTO repos VALUES (?, ?)", row) for row in (
            ("faker/old", "fake"), ("honest/gone", "not_on_github"))])
        found = [item("Faker/new", forks=9), item("honest/new", forks=9)]
        live = {"Faker/waiting": item("Faker/waiting", forks=9)}
        self.assertEqual(self.run_discover(db, found, live), {
            "Faker/waiting": "held", "Faker/new": "held", "honest/new": "new"})

    def test_dry_run_writes_nothing(self):
        db = Db([("a/gone", "held", "2026-12-16")])
        self.assertEqual(self.run_discover(db, [item("a/fresh")], argv=["--dry-run"]),
                         {"a/gone": "held"})

    def test_hold_starts_when_the_repo_is_held(self):
        db = Db([("a/waiting", "new", None)])
        self.run_discover(db, [item("a/waiting")])
        live = {"a/waiting": item("a/waiting", forks=1)}
        self.assertEqual(self.run_discover(db, [], live), {"a/waiting": "held"})

    def test_waiting_repos_missing_from_search_are_checked(self):
        db = Db([("a/spam", "new", None), ("a/clean", "new", None), ("a/gone", "new", None)])
        live = {"a/spam": item("a/spam"), "a/clean": item("a/clean", forks=4)}
        self.assertEqual(self.run_discover(db, [], live), {
            "a/spam": "held", "a/clean": "new", "a/gone": "rejected"})

    def test_release_stores_the_metadata_that_passed(self):
        db = Db([("a/clean", "held", "2026-12-01")])
        self.run_discover(db, [], {"a/clean": item("a/clean", stars=49, description="Now honest")})
        self.assertEqual(db.query("SELECT status, stars, description, reason, decided_at FROM candidates"),
                         [["new", 49, "Now honest", None, None]])

    def test_case_change_does_not_bypass_a_hold(self):
        db = Db([("a/Tool", "held", "2026-12-29")])
        self.assertEqual(self.run_discover(db, [item("a/tool", forks=5)]), {"a/Tool": "held"})

    def test_recheck_counts_the_live_description(self):
        db = Db([("a/x", "held", "2026-12-01")])
        found = [item(f"{o}/x", forks=5, description=LONG) for o in "bc"]
        live = {"a/x": item("a/x", forks=5, description=LONG)}
        self.assertEqual(self.run_discover(db, found, live)["a/x"], "held")


class SearchTest(unittest.TestCase):
    def test_private_repos_are_dropped(self):
        items = [{"full_name": "a/public", "private": False}, {"full_name": "a/secret", "private": True}]
        response = Mock(status_code=200, ok=True, headers={}, json=lambda: {"items": items})
        with patch.object(discover, "_get", return_value=response):
            found = discover.search_repos(None, "topic:codex", 100, 1)
        self.assertEqual([item["full_name"] for item in found], ["a/public"])


if __name__ == "__main__":
    unittest.main()
