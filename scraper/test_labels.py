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


def imported(db):
    db.execute("INSERT INTO site_meta (key, value) VALUES (?, '2026-12-31')", [labels.IMPORT_DONE_KEY])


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

    def test_builder_tools_never_mix_with_ai_subcategories(self):
        tool = {"scope": "builder_tool", "primary_subcategory": "builder-tools/databases-data"}
        result = labels.normalise({**RAW, **tool})
        self.assertEqual((result["category"], result["subcategories"]), ("builder-tools", ["databases-data"]))
        result = labels.normalise({**RAW, "other_subcategories": ["builder-tools/databases-data", "agents/coding"]})
        self.assertEqual(result["subcategories"], ["connectors", "coding"])
        for raw in ({**RAW, **tool, "scope": "in_scope"}, {**RAW, "scope": "builder_tool"}):
            with self.assertRaises(ValueError):
                labels.normalise(raw)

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

    def test_column_added_by_the_other_job_meanwhile_is_fine(self):
        db = Db("CREATE TABLE repos (full_name TEXT); CREATE TABLE candidates (full_name TEXT);")
        add = db.execute

        def raced(sql, args=None):
            add(sql, args)
            add(sql, args)  # fails: duplicate column

        with patch.object(db, "execute", raced), patch("builtins.print"):
            labels.ensure_columns(db)
        with patch.object(db, "query", return_value=[]), self.assertRaises(sqlite3.OperationalError):
            labels.ensure_columns(db)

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

    def test_fake_readmes_are_held_before_paying_to_classify_them(self):
        db = Db()
        db.add_candidate("a/fake")
        db.add_candidate("a/real")
        readmes = {"a/fake": "[Requirements](#readme-section-1)", "a/real": "# Real",
                   "a/listed": "[Requirements](#readme-section-1)", "a/failed": None, "a/bare": ""}
        chunk = [{"full_name": name, "_needs_readme": True, "on_site": name == "a/listed"} for name in readmes]
        with (TemporaryDirectory() as directory,
              patch.object(classify, "make_github_session"),
              patch.object(classify, "fetch_readme", side_effect=lambda _, name: readmes[name]),
              patch.object(luna_batch, "submit", return_value={"id": "b", "requests": []}) as submit,
              patch.object(luna_batch, "collect", return_value=None),
              patch("builtins.print")):
            path = Path(directory) / "batch.json"
            tool = {"function": {"name": "x"}}
            self.assertIsNone(classify._run_chunk(chunk, 1, 1, tool, "", None, db, Mock(), path))
            self.assertEqual([r["custom_id"] for r in submit.call_args.args[1]], ["a/real", "a/listed", "a/bare"])
            # A chunk of nothing but fakes must not submit an empty batch.
            db.add_candidate("b/fake")
            readmes["b/fake"] = readmes["a/fake"]
            only = [{"full_name": "b/fake", "_needs_readme": True, "on_site": False}]
            self.assertEqual(classify._run_chunk(only, 1, 1, tool, "", None, db, Mock(), path), 0)
            submit.assert_called_once()
        self.assertEqual(
            db.query("SELECT full_name, status, reason IS NOT NULL, decided_at IS NOT NULL FROM candidates ORDER BY 1"),
            [["a/fake", "held", 1, 1], ["a/real", "new", 0, 0], ["b/fake", "held", 1, 1]])

    def test_status_follows_scope_confidence_and_stars(self):
        self.assertEqual(self.status(), ["accepted", 1])
        self.assertEqual(self.status(confidence=0.5), ["classified", 0])
        self.assertEqual(self.status(scope="not_ai"), ["rejected", 1])
        tool = {"scope": "builder_tool", "primary_subcategory": "builder-tools/databases-data"}
        self.assertEqual(self.status(**tool), ["accepted", 1])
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
        imported(db)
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
        imported(db)
        self.assertEqual(classify.unlabelled_repos(db), [])

    def test_site_repos_wait_for_the_import_and_are_capped(self):
        db = Db()
        for name in ("a/b", "a/c"):
            db.add_repo(name)
        with patch("builtins.print"):
            self.assertEqual(classify.unlabelled_repos(db), [])
        imported(db)
        self.assertEqual(len(classify.unlabelled_repos(db)), 2)
        with patch.object(classify, "MAX_UNLABELLED_REPOS", 1):
            self.assertEqual(len(classify.unlabelled_repos(db)), 1)

    def test_limit_covers_new_candidates_and_site_repos_together(self):
        db = Db()
        db.add_candidate("a/new")
        db.add_repo("A/New")
        db.add_repo("a/site")
        imported(db)
        env = {"OPENAI_API_KEY": "x", "TURSO_DATABASE_URL": "x", "TURSO_AUTH_TOKEN": "x"}
        for limit, expected in (("1", ["a/new"]), ("9", ["a/new", "a/site"])):
            with (
                TemporaryDirectory() as directory,
                patch("sys.argv", ["classify.py", "--limit", limit, "--state-dir", directory]),
                patch.dict("os.environ", env),
                patch.object(classify, "TursoClient", return_value=db),
                patch.object(classify, "github_token", return_value=None),
                patch.object(luna_batch, "client"),
                patch.object(classify, "_run_chunk", return_value=0) as run,
                patch("builtins.print"),
            ):
                classify.main()
            self.assertEqual([repo["full_name"] for repo in run.call_args.args[0]], expected)
            self.assertTrue(all(repo["on_site"] for repo in run.call_args.args[0]))


class RenameTest(unittest.TestCase):
    def merged(self, old, new):
        db = Db()
        db.add_repo("old/project", old)
        db.add_repo("new/project", new)
        self.reconcile(db)
        return db.query("SELECT full_name, primary_category FROM repos")

    def reconcile(self, db):
        frame = update_stats.pd.DataFrame(
            [
                {"Owner": "new", "Repository Name": "project", "_requested_repo": name}
                for name in ("old/project", "new/project")
            ]
        )
        with patch("builtins.print"):
            update_stats.reconcile_repository_names(db, frame)

    def test_merge_works_before_the_columns_exist(self):
        db = Db()
        for name in ("old/project", "new/project"):
            db.add_repo(name)
        for name in labels._REPO_COLUMNS:
            db.execute(f"ALTER TABLE repos DROP COLUMN {name}")
        self.reconcile(db)
        self.assertEqual(db.query("SELECT full_name FROM repos"), [["new/project"]])

    def test_merge_keeps_labels_from_either_row(self):
        self.assertEqual(self.merged("apps", None), [["new/project", "apps"]])
        self.assertEqual(self.merged("apps", "agents"), [["new/project", "agents"]])

    def test_merge_keeps_a_repo_hidden_unless_it_was_only_missing(self):
        for reason, kept in (("api_reseller", "api_reseller"), ("not_on_github", None)):
            db = Db()
            db.add_repo("old/project")
            db.add_repo("new/project")
            db.execute("UPDATE repos SET hidden_reason = ? WHERE full_name = 'old/project'", [reason])
            self.reconcile(db)
            self.assertEqual(db.query("SELECT full_name, hidden_reason FROM repos"), [["new/project", kept]])


class ReviewTest(unittest.TestCase):
    def accept(self, slugs, stored=True, formats=None):
        db = Db()
        db.add_candidate(
            "a/b",
            status="classified",
            suggested_category="applications",
            suggested_subcategory='["coding"]',
            labels=json.dumps(labels.normalise(RAW)) if stored else None,
        )
        with patch("builtins.print"):
            review.cmd_accept(db, Namespace(repo="a/b", slugs=slugs, formats=formats))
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
        with self.assertRaises(SystemExit):
            self.accept(["chat"], stored=False)
        new = self.accept(["chat"], stored=False, formats=["app", "cli", "app", "library", "model"])[1]
        self.assertEqual((new["category"], new["formats"]), ("apps", ["app", "cli", "library"]))

    def test_builder_tools_are_not_mixed_with_other_slugs(self):
        with self.assertRaises(SystemExit):
            self.accept(["code-terminal", "chat"])
        self.assertEqual(self.accept(["code-terminal", "ui-design"])[1]["category"], "builder-tools")

    def test_old_slugs_leave_labelling_to_the_daily_run(self):
        self.assertEqual(self.accept(["agent-sdk"]), (["agent-sdk"], None))


class ImportTest(unittest.TestCase):
    def test_only_a_finished_import_lets_the_daily_job_label_the_rest(self):
        db = Db()
        db.add_repo("a/b")
        db.add_repo("a/left")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "results.jsonl"
            path.write_text(json.dumps({**RAW, "asked": "a/b", "full_name": "a/b"}) + "\n")

            def run(*args):
                with (
                    patch("sys.argv", ["import_labels.py", str(path), *args]),
                    patch.object(import_labels, "get_db", return_value=db),
                    patch("builtins.print"),
                ):
                    import_labels.main()
                    return classify.unlabelled_repos(db)

            self.assertEqual(run(), [])
            with patch.object(import_labels, "MAX_LEFT", 0), self.assertRaises(SystemExit):
                run("--apply")
            self.assertEqual(db.query("SELECT COUNT(primary_category) FROM repos"), [[0]])
            with patch.object(db, "executemany", side_effect=RuntimeError), self.assertRaises(RuntimeError):
                run("--apply")
            with patch("builtins.print"):
                self.assertEqual(classify.unlabelled_repos(db), [])
            self.assertEqual([row[0] for row in run("--apply")], ["a/left"])

    def test_results_may_hold_unicode_line_separators(self):
        self.assertEqual(import_labels.read_results('{"a": "x\u2028y"}\n\n'), [{"a": "x\u2028y"}])

    def test_hide_file_gives_a_reason_or_means_gone_from_github(self):
        hide = import_labels.read_hide("a/gone\nA/Shop\tapi_reseller\n\n")
        self.assertEqual(hide, {"a/gone": "not_on_github", "A/Shop": "api_reseller"})
        _, take_off, _ = import_labels.plan(["a/shop"], [], hide, "2026-12-31")
        self.assertEqual(take_off, [(import_labels.HIDE_SQL, ["api_reseller", "a/shop"])])

    def test_plan_follows_renames_hides_missing_and_reports_the_rest(self):
        results = [{**RAW, "asked": "old/name", "full_name": "New/Name"}]
        db = Db()
        for name in ("new/name", "a/gone", "a/left"):
            db.add_repo(name)
        names = [row[0] for row in db.query("SELECT full_name FROM repos")]
        label, hide, left = import_labels.plan(names, results, {"A/gone": "not_on_github"}, "2026-12-31")
        self.assertEqual(left, ["a/left"])
        db.executemany(label + hide)
        self.assertEqual(
            db.query("SELECT full_name, primary_category, hidden_reason FROM repos ORDER BY id"),
            [["new/name", "skills-addons", None], ["a/gone", None, "not_on_github"], ["a/left", None, None]],
        )


if __name__ == "__main__":
    unittest.main()
