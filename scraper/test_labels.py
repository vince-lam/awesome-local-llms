import json
import sqlite3
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from scraper import classifier, classify, import_labels, labels, luna_batch, review, update_stats

SCHEMA = (Path(__file__).parents[1] / "db/schema.sql").read_text()
RAW = {
    "scope": "in_scope",
    "category_slug": "skills-addons",
    "primary_subcategory": "skills-addons/connectors",
    "other_subcategories": ["agents/coding"],
    "formats": ["mcp-server", "cli"],
    "domains": ["software"],
    "keyword_slugs": ["mcp"],
    "confidence": 0.9,
    "reason": "Connects an agent to a database.",
}


class Db:
    def __init__(self, schema=SCHEMA):
        self.conn = sqlite3.connect(":memory:")
        self.conn.executescript(schema)

    def query(self, sql, args=None):
        return [list(row) for row in self.conn.execute(sql, args or [])]

    def execute(self, sql, args=None):
        self.conn.execute(sql, args or [])

    def executemany(self, statements):
        for sql, args in statements:
            self.conn.execute(sql, args)

    def transaction(self, statements):
        self.conn.commit()
        with self.conn:
            self.executemany(statements)

    def add_repo(self, name, category=None):
        owner, repo = name.split("/")
        self.execute(
            "INSERT INTO repos (full_name, owner, name, url, primary_category) VALUES (?, ?, ?, ?, ?)",
            [name, owner, repo, "https://github.com/" + name, category],
        )

    def add_candidate(self, name, stars=200, status="new", **columns):
        names = ["full_name", "stars", "status", *columns]
        self.execute(
            f"INSERT INTO candidates ({', '.join(names)}) VALUES ({', '.join('?' * len(names))})",
            [name, stars, status, *columns.values()],
        )


class RulesTest(unittest.TestCase):
    def test_every_subcategory_maps_to_an_old_tag(self):
        self.assertEqual(set(labels.PARENTS), set(labels.OLD_TAGS))
        self.assertLessEqual(
            set(labels.OLD_TAGS.values()), set(classifier.load_taxonomy().subcategory_slugs)
        )

    def test_main_subcategory_decides_the_category(self):
        result = labels.normalise({**RAW, "category_slug": "apps"})
        self.assertEqual(result["category"], "skills-addons")
        self.assertEqual(result["subcategories"], ["connectors", "coding"])

    def test_unusable_answers_are_refused(self):
        for change in (
            {"scope": "maybe"},
            {"formats": []},
            {"formats": ["website"]},
            {"primary_subcategory": "apps/unknown"},
            {"confidence": 2},
            {"confidence": True},
            {"confidence": float("nan")},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                labels.normalise({**RAW, **change})

    def test_old_labels_keep_skills_and_servers_findable(self):
        parents = classifier.load_taxonomy().sub_to_cat
        category, tags = labels.old_labels(labels.normalise(RAW), parents)
        self.assertEqual(category, parents["tools-integrations"])
        self.assertEqual(tags, ["tools-integrations", "coding", "protocols"])
        _, tags = labels.old_labels(labels.normalise({**RAW, "formats": ["skill"]}), parents)
        self.assertIn("agent-skills", tags)


class ColumnsTest(unittest.TestCase):
    def test_older_database_gets_the_same_columns_once(self):
        db = Db("CREATE TABLE repos (full_name TEXT); CREATE TABLE candidates (full_name TEXT);")
        db.execute("INSERT INTO repos VALUES ('a/b')")
        with patch("builtins.print"):
            labels.ensure_columns(db)
            labels.ensure_columns(db)
        self.assertEqual(
            db.query("SELECT primary_category, subcategories, formats, fields, hidden_reason FROM repos"),
            [[None, "[]", "[]", "[]", None]],
        )

    def test_schema_file_already_has_every_column(self):
        db = Mock(wraps=Db())
        labels.ensure_columns(db)
        db.execute.assert_not_called()


class ClassifyTest(unittest.TestCase):
    def classify(self, db, **changes):
        raw = {**RAW, **changes}
        body = {
            "choices": [
                {
                    "finish_reason": "tool_calls",
                    "message": {"tool_calls": [{"function": {"arguments": json.dumps(raw)}}]},
                }
            ]
        }
        rows = [{"custom_id": "a/b", "response": {"status_code": 200, "body": body}}]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "batch.json"
            luna_batch.save(path, {"id": "saved", "requests": [{"custom_id": "a/b"}]})
            with patch.object(luna_batch, "collect", return_value=rows), patch("builtins.print"):
                classify._run_chunk([], 1, 1, None, None, classifier.load_taxonomy(), db, Mock(), path)

    def status(self, stars=200, **changes):
        db = Db()
        db.add_candidate("a/b", stars)
        self.classify(db, **changes)
        return db.query("SELECT status, decided_at IS NOT NULL FROM candidates")[0]

    def test_status_follows_scope_confidence_and_stars(self):
        self.assertEqual(self.status(), ["accepted", 1])
        self.assertEqual(self.status(confidence=0.5), ["classified", 0])
        self.assertEqual(self.status(scope="not_ai"), ["rejected", 1])
        self.assertEqual(self.status(scope="not_ai", confidence=0.5), ["classified", 0])
        self.assertEqual(self.status(stars=1000, scope="not_ai"), ["classified", 0])
        self.assertEqual(self.status(stars=1000), ["accepted", 1])

    def test_new_repo_reaches_the_site_with_both_sets_of_labels(self):
        db = Db()
        db.add_candidate("a/b")
        self.classify(db)
        with patch("builtins.print"):
            update_stats.promote_accepted_candidates(db)
        ((tags, category, subs, formats, fields, version, day),) = db.query(
            "SELECT tags, primary_category, subcategories, formats, fields, labels_version, labelled_at FROM repos"
        )
        self.assertEqual(json.loads(tags), ["tools-integrations", "coding", "protocols"])
        self.assertEqual(category, "skills-addons")
        self.assertEqual(json.loads(subs), ["connectors", "coding"])
        self.assertEqual(json.loads(formats), ["mcp-server", "cli"])
        self.assertEqual(json.loads(fields), ["software"])
        self.assertEqual(version, labels.VERSION)
        self.assertRegex(day, r"^\d{4}-\d{2}-\d{2}$")

    def test_candidate_from_before_the_change_is_promoted_without_labels(self):
        db = Db()
        db.add_candidate("a/b", status="accepted", suggested_category="applications")
        with patch("builtins.print"):
            update_stats.promote_accepted_candidates(db)
        self.assertEqual(
            db.query("SELECT primary_category, subcategories, formats, labelled_at FROM repos"),
            [[None, "[]", "[]", None]],
        )
        self.assertEqual([row[0] for row in classify.unlabelled_repos(db)], ["a/b"])

    def test_unlabelled_site_repo_is_filled_in_but_labels_are_never_replaced(self):
        db = Db()
        db.add_repo("a/b")
        self.classify(db)
        self.classify(db, primary_subcategory="apps/chat")
        self.assertEqual(db.query("SELECT primary_category FROM repos"), [["skills-addons"]])

    def test_hidden_and_labelled_repos_are_not_sent_to_the_model(self):
        db = Db()
        db.add_repo("a/labelled", "apps")
        db.add_repo("a/hidden")
        db.execute("UPDATE repos SET hidden_reason = 'not_on_github' WHERE name = 'hidden'")
        self.assertEqual(classify.unlabelled_repos(db), [])

    def test_a_missing_import_does_not_pay_to_label_the_catalog(self):
        db = Db()
        for name in ("a/b", "a/c"):
            db.add_repo(name)
        with patch.object(classify, "MAX_UNLABELLED_REPOS", 1), patch("builtins.print"):
            self.assertEqual(classify.unlabelled_repos(db), [])
        self.assertEqual(len(classify.unlabelled_repos(db)), 2)


class RenameTest(unittest.TestCase):
    def merged(self, old, new):
        db = Db()
        db.add_repo("old/project", old)
        db.add_repo("new/project", new)
        frame = update_stats.pd.DataFrame(
            [
                {"Owner": "new", "Repository Name": "project", "_requested_repo": name}
                for name in ("old/project", "new/project")
            ]
        )
        update_stats.reconcile_repository_names(db, frame)
        return db.query("SELECT full_name, primary_category FROM repos")

    def test_merge_keeps_labels_from_either_row(self):
        self.assertEqual(self.merged("apps", None), [["new/project", "apps"]])
        self.assertEqual(self.merged("apps", "agents"), [["new/project", "agents"]])


class ReviewTest(unittest.TestCase):
    def accept(self, slugs, stored=True):
        db = Db()
        db.add_candidate(
            "a/b",
            status="classified",
            suggested_category="applications",
            suggested_subcategory='["coding"]',
            labels=json.dumps(labels.normalise(RAW)) if stored else None,
        )
        with patch("builtins.print"):
            review.cmd_accept(db, Namespace(repo="a/b", slugs=slugs))
        status, tags, new = db.query("SELECT status, suggested_subcategory, labels FROM candidates")[0]
        self.assertEqual(status, "accepted")
        return json.loads(tags), json.loads(new) if new else None

    def test_accept_as_suggested_keeps_labels(self):
        tags, new = self.accept([])
        self.assertEqual((tags, new["category"]), (["coding"], "skills-addons"))

    def test_new_slugs_replace_both_sets_and_keep_formats(self):
        tags, new = self.accept(["chat", "gateways"])
        self.assertEqual((new["category"], new["subcategories"]), ("apps", ["chat", "gateways"]))
        self.assertEqual(new["formats"], ["mcp-server", "cli"])
        self.assertEqual(tags[:2], ["personal", "gateway"])

    def test_new_slugs_work_without_stored_labels(self):
        self.assertEqual(self.accept(["chat"], stored=False)[1]["category"], "apps")

    def test_old_slugs_leave_labelling_to_the_daily_run(self):
        self.assertEqual(self.accept(["agent-sdk"]), (["agent-sdk"], None))


class ImportTest(unittest.TestCase):
    def test_plan_follows_renames_hides_missing_and_reports_the_rest(self):
        results = [{**RAW, "asked": "old/name", "full_name": "New/Name"}]
        db = Db()
        for name in ("new/name", "a/gone", "a/left"):
            db.add_repo(name)
        names = [row[0] for row in db.query("SELECT full_name FROM repos")]
        label, hide, left = import_labels.plan(names, results, ["A/gone"], "2026-12-31")
        self.assertEqual(left, ["a/left"])
        db.executemany(label + hide)
        self.assertEqual(
            db.query("SELECT full_name, primary_category, hidden_reason FROM repos ORDER BY id"),
            [["new/name", "skills-addons", None], ["a/gone", None, "not_on_github"], ["a/left", None, None]],
        )


if __name__ == "__main__":
    unittest.main()
