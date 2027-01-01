"""
LLM categorisation via OpenAI Batch API: discovered candidates, plus any repo on
the site that has no labels yet (added by hand, or missed earlier).

Processes candidates in chunks: fetches READMEs for CHUNK_SIZE repos, submits
a batch, polls until done, writes results, then moves to the next chunk.
This gives progressive results and limits memory use vs. loading everything
at once.

Usage:
    python classify.py [--limit N] [--chunk-size N]

Environment variables:
    OPENAI_API_KEY                       — OpenAI API key
    TURSO_DATABASE_URL, TURSO_AUTH_TOKEN — Turso database
"""

import argparse
import json
import os
import sys
from datetime import date

from pathlib import Path

try:
    from . import luna_batch
    from .turso import TursoClient
    from . import labels as rules
    from .spam import readme_signals
    from .classifier import MODEL, load_taxonomy, github_token, make_github_session, fetch_readme
except ImportError:
    import luna_batch
    from turso import TursoClient
    import labels as rules
    from spam import readme_signals
    from classifier import MODEL, load_taxonomy, github_token, make_github_session, fetch_readme


CHUNK_SIZE    = 300   # repos per batch submission
POLL_INTERVAL = 30    # seconds between batch status checks
POLL_TIMEOUT  = 1800  # 30-minute ceiling per chunk (chunks are small)

# Classifications at or above this confidence are auto-accepted: they go live on
# the next update_stats.py run (which merges status='accepted' candidates straight
# from Turso — no human review, no repos.json commit needed). Below it they stay
# 'classified' as an optional manual-review bucket rather than being auto-rejected.
AUTO_ACCEPT_CONFIDENCE = 0.6

# A rejected candidate is never offered again, so a popular repo judged off-topic
# waits for a manual look instead.
REVIEW_REJECTION_STARS = 1000

# Repos on the site without labels are normally a handful. This caps the bill if not.
MAX_UNLABELLED_REPOS = 1000

_SELECT_NEW_SQL = """
SELECT full_name, description, topics, language, stars
FROM   candidates
WHERE  status = 'new'
ORDER BY stars DESC
"""

_SELECT_UNLABELLED_SQL = """
SELECT full_name, description, '[]', latest_language, latest_stars
FROM   repos
WHERE  primary_category IS NULL AND hidden_reason IS NULL
ORDER BY latest_stars DESC
LIMIT  ?
"""

_UPDATE_CLASSIFICATION_SQL = """
UPDATE candidates
SET    suggested_category = ?, suggested_subcategory = ?,
       suggested_keywords = ?, labels = ?, confidence = ?, reason = ?,
       status = CASE WHEN ? AND stars >= ? THEN 'classified' ELSE ? END,
       decided_at = CASE WHEN ? AND stars >= ? THEN NULL ELSE ? END
WHERE  full_name = ? AND status = 'new'
"""


_HOLD_SQL = """
UPDATE candidates SET status = 'held', reason = ?, decided_at = ?
WHERE  full_name = ? AND status = 'new'
"""


def _today() -> str:
    return date.today().isoformat()


def _build_request(custom_id: str, tool: dict, system: str, repo: dict) -> dict:
    return {"custom_id": custom_id, "method": "POST", "url": "/v1/chat/completions",
            "body": rules.build_params(system, tool, repo)}


def _run_chunk(chunk, chunk_num, total_chunks, tool, system, tax, db, client, state_path):
    """Resume a saved batch before submitting new candidates. None means pending."""
    if not state_path.exists():
        session = make_github_session(github_token())
        for cand in chunk:
            if cand.get("_needs_readme"):
                cand["readme"] = fetch_readme(session, cand["full_name"])
        chunk = hold_fakes(db, chunk)
        if not chunk:
            return 0
        requests = [_build_request(c["full_name"], tool, system, c) for c in chunk]
        state = luna_batch.submit(client, requests, state_path)
    else:
        state = json.loads(state_path.read_text())
        if not state.get("id"):
            raise RuntimeError("Ambiguous batch submission: inspect OpenAI Batches before retrying")
    names = {r["custom_id"] for r in state["requests"]}
    n = len(names)
    print(f"Chunk {chunk_num}/{total_chunks}: {n} repos, batch={state['id']}")
    items = luna_batch.collect(client, state, state_path, POLL_TIMEOUT, POLL_INTERVAL)
    if items is None:
        return None

    # Write results.
    done = 0
    for item in items:
        full_name = item.get("custom_id")
        if full_name not in names:
            print("  Unknown response id - skipping")
            continue
        response = item.get("response") or {}
        if item.get("error") or response.get("status_code") != 200:
            print(f"  {full_name}: provider error - skipping")
            continue
        labels = rules.parse_response(response.get("body") or {})
        if labels is None:
            print(f"  No complete classification for {full_name} - skipping")
            continue

        # Confident classifications skip human review: 'accepted' goes live via
        # update_stats.py. The rest stay 'classified' for an optional manual look.
        in_scope = labels["scope"] in ("in_scope", "builder_tool")
        if labels["confidence"] < AUTO_ACCEPT_CONFIDENCE:
            status = "classified"
        else:
            status = "accepted" if in_scope else "rejected"
        rejected = status == "rejected"
        decided_at = _today() if status != "classified" else None
        reason = labels["reason"] if in_scope else f"{labels['scope']}: {labels['reason']}"
        old_category, old_tags = rules.old_labels(labels, tax.sub_to_cat)

        db.execute(_UPDATE_CLASSIFICATION_SQL, [
            old_category,
            json.dumps(old_tags),
            json.dumps(labels["keywords"]),
            json.dumps(labels),
            labels["confidence"],
            reason,
            rejected, REVIEW_REJECTION_STARS, status,
            rejected, REVIEW_REJECTION_STARS, decided_at,
            full_name,
        ])
        # Does nothing unless this is a repo on the site that had no labels. It stays
        # there whatever the scope says; the log line is the prompt to look at it.
        db.execute(rules.LABEL_REPO_SQL, rules.label_repo_args(labels, full_name, _today()))
        done += 1
        print(f"  {status:<10} [{labels['confidence']:.2f}] {labels['scope']:<12} "
              f"{'/'.join([labels['category'], labels['subcategories'][0]]):<34} {full_name}")

    state_path.unlink()
    print(f"  → {done}/{n} classified")
    return done


def hold_fakes(db, chunk: list[dict]) -> list[dict]:
    """
    Hold candidates whose README looks fake and return the rest, without those whose
    README could not be checked. discover.py offers a
    held repo again after HOLD_DAYS, so this check then reads its README again. Repos
    already on the site are only reported: hiding one is a person's decision.
    """
    clean = []
    for cand in chunk:
        if cand["readme"] is None and cand.get("_needs_readme"):
            print(f"  {cand['full_name']}: README request failed - trying again next run")
            continue
        signals = "; ".join(readme_signals(cand["full_name"], cand["readme"]))
        if signals and not cand.get("on_site"):
            print(f"  held {cand['full_name']}: {signals}")
            db.execute(_HOLD_SQL, [signals, _today(), cand["full_name"]])
            continue
        if signals:
            print(f"  WARNING: {cand['full_name']} is on the site: {signals}")
        clean.append(cand)
    return clean


def unlabelled_repos(db) -> list[list]:
    """Repos on the site that still need labels, once the one-off import has finished."""
    db.execute("CREATE TABLE IF NOT EXISTS site_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    if not db.query("SELECT 1 FROM site_meta WHERE key = ?", [rules.IMPORT_DONE_KEY]):
        print("Not labelling repos already on the site: import_labels.py has not finished.")
        return []
    return db.query(_SELECT_UNLABELLED_SQL, [MAX_UNLABELLED_REPOS])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None,
                        help="Max repos to classify this run")
    parser.add_argument("--chunk-size", type=int, default=CHUNK_SIZE,
                        help=f"Repos per batch (default {CHUNK_SIZE})")
    parser.add_argument("--state-dir", type=Path, default=Path("outputs/classifier-state"),
                        help="Saved batch state; retain between runs")
    args = parser.parse_args()
    if args.chunk_size < 1 or (args.limit is not None and args.limit < 1):
        parser.error("limit and chunk-size must be positive")
    args.state_dir.mkdir(parents=True, exist_ok=True)
    (args.state_dir / ".keep").touch()
    state_path = args.state_dir / "batch.json"

    try:
        from dotenv import load_dotenv
        load_dotenv(Path(__file__).parent / ".env")
    except ImportError:
        pass

    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("Error: set OPENAI_API_KEY")

    turso_url = os.getenv("TURSO_DATABASE_URL")
    turso_token = os.getenv("TURSO_AUTH_TOKEN")
    if not (turso_url and turso_token):
        sys.exit("Error: set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN")
    db = TursoClient(turso_url, turso_token)

    tax = load_taxonomy()
    keywords = rules.load_keywords()
    system = rules.build_system_prompt(keywords)
    tool = rules.build_tool(keywords)
    rules.ensure_columns(db)
    client = luna_batch.client()

    if state_path.exists():
        done = _run_chunk([], 1, 1, tool, system, tax, db, client, state_path)
        if done is None:
            return

    gh_token = github_token()
    if not gh_token:
        print("Warning: no GitHub token — classifying without README context.")

    sql = _SELECT_NEW_SQL
    if args.limit:
        sql += f"\nLIMIT {int(args.limit)}"
    rows = db.query(sql)
    # A name may appear only once in a batch.
    waiting = {row[0].lower() for row in rows}
    site = unlabelled_repos(db)
    on_site = {row[0].lower() for row in site}
    rows += [row for row in site if row[0].lower() not in waiting]
    rows = rows[: args.limit]
    if not rows:
        print("Nothing to classify.")
        return

    # Build candidate list (READMEs fetched per-chunk below).
    candidates = [
        {
            "full_name": full_name,
            "description": description,
            "topics": json.loads(topics_json) if topics_json else [],
            "language": language,
            "stars": stars or 0,
            "readme": None,
            "_needs_readme": bool(gh_token),
            "on_site": full_name.lower() in on_site,
        }
        for full_name, description, topics_json, language, stars in rows
    ]

    chunk_size = args.chunk_size
    chunks = [candidates[i:i + chunk_size]
              for i in range(0, len(candidates), chunk_size)]
    total_chunks = len(chunks)

    print(f"{len(candidates)} repos  •  {total_chunks} chunk(s) of ≤{chunk_size}  •  model={MODEL}")

    total_done = 0
    for i, chunk in enumerate(chunks, 1):
        done = _run_chunk(chunk, i, total_chunks, tool, system, tax, db, client, state_path)
        if done is None:
            break
        total_done += done

    print(f"\n{'═'*60}")
    print(f"Done. Classified {total_done}/{len(candidates)} repos total.")


if __name__ == "__main__":
    main()
