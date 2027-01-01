"""
One-off: add the repos found by the December 2026 wider searches to the candidates
table, with the labels they already have. The next stats run puts the accepted ones
on the site.

Dry run by default: pass --apply to write. Safe to run again, because it never
changes a repo that is already tracked. Run it before the wider searches go live,
or the daily job pays to label these repos again, and not while discover.py is running,
because both write to the same table. It expects lists that have already been through
the spam checks, with current GitHub names.

Usage:
    python add_repos.py results.jsonl --add add.txt [--reject reject.tsv] [--hold hold.tsv] [--apply]

    results.jsonl  the file import_labels.py reads.
    --add          repos to accept, one owner/name per line.
    --reject       repos never to offer again: owner/name, then a tab and the reason.
    --hold         the same, for repos discover.py should check again in 14 days.

Environment variables:
    TURSO_DATABASE_URL, TURSO_AUTH_TOKEN - Turso database
"""

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

try:
    from . import labels as rules
    from .apply_agent_skills_backfill import get_db
    from .classifier import load_taxonomy
    from .classify import AUTO_ACCEPT_CONFIDENCE
    from .import_labels import BATCH, FIRST_VERSION, read_hide, read_results
except ImportError:
    import labels as rules
    from apply_agent_skills_backfill import get_db
    from classifier import load_taxonomy
    from classify import AUTO_ACCEPT_CONFIDENCE
    from import_labels import BATCH, FIRST_VERSION, read_hide, read_results

ADD_SQL = """
INSERT INTO candidates (full_name, description, stars, archived, url, status, reason, decided_at,
                        suggested_category, suggested_subcategory, suggested_keywords,
                        labels, confidence)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(full_name) DO NOTHING
"""


def plan(add: list[str], reject: dict[str, str], hold: dict[str, str], results: list[dict],
         tracked: set[str], fake_owners: set[str], sub_to_category: dict[str, str],
         day: str) -> tuple[list, Counter, list[str]]:
    """Insert statements, a count of each outcome, and the repos without labels."""
    by_name = {}
    for result in results:
        by_name.setdefault(result["full_name"].lower(), result)
    by_name.update({result["asked"].lower(): result for result in results})
    seen = set(tracked)  # lower case; the table's unique key is not
    statements, counts, unlabelled = [], Counter(), []

    def insert(name, status, reason, labels=None):
        raw = by_name.get(name.lower(), {})
        old_category, old_tags = (rules.old_labels(labels, sub_to_category)
                                  if labels else (None, None))
        statements.append((ADD_SQL, [
            name, raw.get("description"), raw.get("stars") or 0, int(bool(raw.get("archived"))),
            f"https://github.com/{name}", status, reason, None if status == "classified" else day,
            old_category,
            json.dumps(old_tags) if labels else None,
            json.dumps(labels["keywords"]) if labels else None,
            json.dumps(labels) if labels else None,
            labels["confidence"] if labels else None,
        ]))
        counts[status] += 1

    # Rejections and holds first, so a repo on two lists is not added.
    decisions = [(name, "rejected", reason) for name, reason in reject.items()]
    decisions += [(name, "held", reason) for name, reason in hold.items()]
    decisions += [(name, "accepted", None) for name in add]
    for name, status, reason in decisions:
        if name.lower() in seen:
            counts["already tracked"] += 1
            continue
        seen.add(name.lower())
        if status != "accepted":
            insert(name, status, reason)
            continue
        if name.split("/")[0].lower() in fake_owners:
            insert(name, "held", "owner has another repo hidden as fake")
            continue
        result = by_name.get(name.lower())
        if not result:
            unlabelled.append(name)
            continue
        labels = {**rules.normalise(result), "version": result.get("version", FIRST_VERSION)}
        # These repos were picked to be added, so a doubtful label gets a manual look.
        if (labels["scope"] not in ("in_scope", "builder_tool")
                or labels["confidence"] < AUTO_ACCEPT_CONFIDENCE):
            insert(name, "classified", f"{labels['scope']}: {labels['reason']}", labels)
        else:
            insert(name, "accepted", labels["reason"], labels)
    return statements, counts, unlabelled


def find_conflicts(reject: dict[str, str], hold: dict[str, str],
                   status: dict[str, str]) -> list[str]:
    """Listed repos that are tracked already with a status that could put them on the site."""
    lists = [(name, ("rejected", "hidden")) for name in reject]
    lists += [(name, ("held", "rejected", "hidden")) for name in hold]
    return [f"{name} ({status[name.lower()]})" for name, fine in lists
            if status.get(name.lower(), fine[0]) not in fine]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results", type=Path)
    parser.add_argument("--add", type=Path, required=True)
    parser.add_argument("--reject", type=Path, nargs="*", default=[])
    parser.add_argument("--hold", type=Path)
    parser.add_argument("--apply", action="store_true", help="write to Turso")
    args = parser.parse_args()

    add = list(read_hide(args.add.read_text(encoding="utf-8")))
    reject = {name: reason for path in args.reject
              for name, reason in read_hide(path.read_text(encoding="utf-8")).items()}
    hold = read_hide(args.hold.read_text(encoding="utf-8")) if args.hold else {}

    db = get_db()
    on_site = db.query("SELECT full_name, hidden_reason FROM repos")
    status = {name.lower(): value for name, value in
              db.query("SELECT full_name, status FROM candidates")}
    status.update({name.lower(): "hidden" if hidden else "on the site" for name, hidden in on_site})
    fake_owners = {name.split("/")[0].lower() for name, hidden in on_site if hidden == "fake"}
    statements, counts, unlabelled = plan(
        add, reject, hold, read_results(args.results.read_text(encoding="utf-8")),
        set(status), fake_owners, load_taxonomy().sub_to_cat, date.today().isoformat())
    print(", ".join(f"{n} {status}" for status, n in counts.most_common()))
    print(f"{len(unlabelled)} left for the daily job: {', '.join(unlabelled[:20])}")
    conflicts = find_conflicts(reject, hold, status)
    if conflicts:
        raise SystemExit(f"Error: decide these by hand first, they are tracked already: {', '.join(conflicts)}")
    if not args.apply:
        print("Dry run only. Pass --apply to write.")
        return

    rules.ensure_columns(db)
    for i in range(0, len(statements), BATCH):
        db.executemany(statements[i : i + BATCH])
        print(f"  {min(i + BATCH, len(statements))}/{len(statements)}")
    print("Done. The next stats run adds the accepted repos to the site.")


if __name__ == "__main__":
    main()
