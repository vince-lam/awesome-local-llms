"""
One-off import of the December 2026 classification of the whole catalog.

Dry run by default: pass --apply to write. Safe to run again, because it only
fills in repos that have no labels and never changes the old category or tags. The daily
job labels whatever is left, but only once this has finished.

Usage:
    python import_labels.py results.jsonl [--hide names.txt] [--apply]

    results.jsonl  one classification per line: the fields of the model's answer,
                   plus "asked" (the name on the site when it was labelled) and
                   "full_name" (its name on GitHub).
    --hide         text file with one owner/name per line, to take off the site
                   because GitHub no longer has them. To undo, set
                   repos.hidden_reason back to NULL.

Environment variables:
    TURSO_DATABASE_URL, TURSO_AUTH_TOKEN - Turso database
"""

import argparse
import json
from datetime import date
from pathlib import Path

try:
    from . import labels as rules
    from .apply_agent_skills_backfill import get_db
except ImportError:
    import labels as rules
    from apply_agent_skills_backfill import get_db

BATCH = 100
FIRST_VERSION = "2026-12"  # results that don't name the rules they were made with
# The daily job pays to label what the import leaves, so an incomplete file must not pass.
MAX_LEFT = 1000
HIDDEN_REASON = "not_on_github"
HIDE_SQL = "UPDATE repos SET hidden_reason = ? WHERE full_name = ? AND hidden_reason IS NULL"


def plan(names: list[str], results: list[dict], hide: list[str], day: str) -> tuple[list, list, list]:
    """Label statements, hide statements, and the repos left without labels."""
    by_name = {}
    for result in results:
        # A repo renamed since keeps its labels under the new name.
        by_name.setdefault(result["full_name"].lower(), result)
    by_name.update({result["asked"].lower(): result for result in results})
    hidden = {name.lower() for name in hide}
    label, take_off, left = [], [], []
    for name in names:
        result = by_name.get(name.lower())
        if result:
            labels = {**rules.normalise(result), "version": result.get("version", FIRST_VERSION)}
            label.append((rules.LABEL_REPO_SQL, rules.label_repo_args(labels, name, day)))
        if name.lower() in hidden:
            take_off.append((HIDE_SQL, [HIDDEN_REASON, name]))
        elif not result:
            left.append(name)
    return label, take_off, left


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results", type=Path)
    parser.add_argument("--hide", type=Path)
    parser.add_argument("--apply", action="store_true", help="write to Turso")
    args = parser.parse_args()

    results = [json.loads(line) for line in args.results.read_text(encoding="utf-8").splitlines() if line]
    hide = args.hide.read_text(encoding="utf-8").split() if args.hide else []

    db = get_db()
    names = [row[0] for row in db.query("SELECT full_name FROM repos")]
    label, take_off, left = plan(names, results, hide, date.today().isoformat())
    print(f"{len(names)} repos on the site: {len(label)} to label, {len(take_off)} to hide, "
          f"{len(left)} left for classify.py")
    print("  " + ", ".join(left[:20]))
    if len(left) > MAX_LEFT:
        raise SystemExit(f"Error: over {MAX_LEFT} repos have no result. Is {args.results} complete?")
    if not args.apply:
        print("Dry run only. Pass --apply to write.")
        return

    rules.ensure_columns(db)
    statements = label + take_off
    for i in range(0, len(statements), BATCH):
        db.executemany(statements[i : i + BATCH])
        print(f"  {min(i + BATCH, len(statements))}/{len(statements)}")
    db.execute("CREATE TABLE IF NOT EXISTS site_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    db.execute(
        "INSERT INTO site_meta (key, value) VALUES (?, date('now')) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value", [rules.IMPORT_DONE_KEY])
    labelled, hidden = db.query(
        "SELECT COUNT(primary_category), COUNT(hidden_reason) FROM repos")[0]
    print(f"Done: {labelled} repos have labels, {hidden} are hidden.")


if __name__ == "__main__":
    main()
