import json
import unittest

from scraper import add_repos, classifier, labels, update_stats
from scraper.test_labels import RAW, Db


def result(name, **change):
    return {**RAW, "asked": name, "full_name": name, "description": "A tool", "stars": 300, **change}


def run(db, add=(), reject=None, hold=None, results=(), tracked=(), fake_owners=()):
    statements, counts, unlabelled = add_repos.plan(
        list(add), reject or {}, hold or {}, list(results), set(tracked), set(fake_owners),
        classifier.load_taxonomy().sub_to_cat, "2027-01-01")
    db.executemany(statements)
    return counts, unlabelled


class AddReposTest(unittest.TestCase):
    def setUp(self):
        self.db = Db()

    def status(self):
        return dict(self.db.query("SELECT full_name, status FROM candidates"))

    def test_accepted_repo_reaches_the_site_with_its_labels(self):
        run(self.db, add=["a/b"], results=[result("a/b")])
        update_stats.promote_accepted_candidates(self.db)
        name, category, subcategories, formats, version, old_category = self.db.query(
            "SELECT full_name, primary_category, subcategories, formats, labels_version, category FROM repos")[0]
        self.assertEqual((name, category, version), ("a/b", "skills-addons", add_repos.FIRST_VERSION))
        self.assertEqual(json.loads(subcategories), ["connectors", "coding"])
        self.assertEqual(json.loads(formats), ["mcp-server", "cli"])
        self.assertTrue(old_category)

    def test_only_confident_in_scope_repos_are_accepted(self):
        counts, unlabelled = run(
            self.db, add=["a/unsure", "a/other", "a/none"],
            results=[result("a/unsure", confidence=0.5), result("a/other", scope="not_ai", stars=50)])
        self.assertEqual(self.status(), {"a/unsure": "classified", "a/other": "classified"})
        self.assertEqual(unlabelled, ["a/none"])
        self.assertEqual(
            self.db.query("SELECT decided_at FROM candidates WHERE full_name = 'a/unsure'"), [[None]])

    def test_lists_and_fake_owners_keep_repos_off_the_site(self):
        names = ["a/fake", "a/wait", "Bad/new"]
        run(self.db, add=names, reject={"a/fake": "copy"}, hold={"a/wait": "no forks"},
            results=[result(n) for n in names], fake_owners={"bad"})
        self.assertEqual(self.status(), {"a/fake": "rejected", "a/wait": "held", "Bad/new": "held"})
        self.assertEqual(
            self.db.query("SELECT DISTINCT decided_at FROM candidates"), [["2027-01-01"]])

    def test_tracked_repo_that_could_go_live_blocks_its_rejection(self):
        status = {"a/new": "new", "a/live": "on the site", "a/held": "held", "a/done": "rejected",
                  "a/hidden": "hidden"}
        self.assertEqual(
            add_repos.find_conflicts(
                dict.fromkeys(["A/new", "a/live", "a/held", "a/done", "a/hidden", "a/unknown"], "x"),
                dict.fromkeys(["a/held", "a/new", "a/unknown"], "x"), status),
            ["A/new (new)", "a/live (on the site)", "a/held (held)", "a/new (new)"])

    def test_tracked_repos_are_left_alone(self):
        self.db.add_candidate("A/b", status="rejected")
        for tracked in ({"a/b"}, {"a/b", "c/d"}):
            counts, _ = run(self.db, add=["a/B"], results=[result("a/B")], tracked=tracked)
            self.assertEqual(counts, {"already tracked": 1})
        self.assertEqual(self.status(), {"A/b": "rejected"})


if __name__ == "__main__":
    unittest.main()
