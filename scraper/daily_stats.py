"""Checkpointed GitHub Actions entry points for daily repository metrics."""
import argparse
import hashlib
import json
import math
import os
import time
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from scraper import github_public
from scraper import update_stats as stats

SHARD_COUNT = 4
MIN_COVERAGE = 0.99
MAX_UNAVAILABLE = 0.10
MIN_SHARD_COVERAGE = 0.98
SHARD_BUDGET_SECONDS = 90 * 60
CONTRIBUTOR_BUDGET_SECONDS = 30 * 60


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path is not None else None


def save_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    temp.replace(path)


def manifest_digest(manifest):
    return hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()


def open_db():
    return stats.TursoClient(os.environ["TURSO_DATABASE_URL"], os.environ["TURSO_AUTH_TOKEN"])


def prepare(path, run_started):
    if path.exists():
        print("Reusing the original run manifest", flush=True)
        return
    db = open_db()
    taxonomy = stats.load_taxonomy()
    stats.promote_accepted_candidates(db)
    stats.backfill_missing_categories(db, taxonomy)
    entries = sorted(stats.load_repo_entries(db), key=lambda entry: entry["repo"])
    if not entries or len({entry["repo"] for entry in entries}) != len(entries):
        raise ValueError("Expected a nonempty, unique repository list")
    save_json(path, {"date": run_started[:10], "entries": entries})
    print(f"Prepared {len(entries)} repositories for UTC date {run_started[:10]}", flush=True)


def shard_entries(manifest, shard):
    return manifest["entries"][shard::SHARD_COUNT]


def newest_checkpoint(directory, shard):
    prefix = f"stats-shard-{shard}-"
    candidates = [
        path for path in directory.glob(f"{prefix}*/checkpoint.json")
        if path.parent.name.removeprefix(prefix).isdigit()
    ]
    return max(candidates, key=lambda path: int(path.parent.name.removeprefix(prefix)), default=None)


def checkpoint_results(manifest, shard, checkpoint):
    if not checkpoint:
        return {}
    if checkpoint["manifest"] != manifest_digest(manifest) or checkpoint["shard"] != shard:
        raise ValueError(f"Checkpoint does not match manifest for shard {shard}")
    results = checkpoint["results"]
    expected = {entry["repo"] for entry in shard_entries(manifest, shard)}
    if not results.keys() <= expected or any(
        row is not None and row["_requested_repo"] != name for name, row in results.items()
    ):
        raise ValueError(f"Invalid repository identities in shard {shard}")
    return results


def has_shard_coverage(results, expected):
    return len(results) >= math.ceil(expected * MIN_SHARD_COVERAGE)


def collect(manifest, shard, previous, output, session, taxonomy, *, budget=SHARD_BUDGET_SECONDS):
    results = checkpoint_results(manifest, shard, previous)
    checkpoint = {"manifest": manifest_digest(manifest), "shard": shard, "results": results}
    save_json(output, checkpoint)
    entries = shard_entries(manifest, shard)
    pending = [entry for entry in entries if entry["repo"] not in results]
    deadline = time.monotonic() + budget
    consecutive_failures = 0
    refused = []

    def fetch(batch):
        if time.monotonic() >= deadline:
            return False
        blocked = []
        rows = stats.fetch_batch(session, batch, taxonomy, blocked)
        if rows is None:
            return False
        refused.extend(blocked)
        waiting = {entry["repo"] for entry in blocked}
        by_name = {row["_requested_repo"]: row for row in rows}
        results.update(
            (entry["repo"], by_name.get(entry["repo"]))
            for entry in batch if entry["repo"] not in waiting
        )
        save_json(output, checkpoint)
        return True

    try:
        for offset in range(0, len(pending), stats.BATCH_SIZE):
            if time.monotonic() >= deadline:
                break
            batch = pending[offset:offset + stats.BATCH_SIZE]
            if fetch(batch):
                consecutive_failures = 0
            else:
                # Smaller queries may recover a batch that exceeded GitHub's
                # query timeout. Split once to keep request amplification bounded.
                mid = len(batch) // 2
                recovered = [fetch(part) for part in (batch[:mid], batch[mid:]) if part] if mid else []
                consecutive_failures = 0 if recovered and all(recovered) else consecutive_failures + 1
                if consecutive_failures >= 5:
                    print("Stopping after five successive incomplete batches", flush=True)
                    break
            time.sleep(0.5)
    except stats.GitHubRateLimited as exc:
        print(f"Stopping collection: {exc}", flush=True)
        refused.clear()  # A rerun resumes them from the checkpoint.

    # A repo that can't be read stays out of the results, so it counts as unresolved
    # rather than as gone from GitHub.
    for row in stats.fetch_refused(refused, taxonomy, deadline):
        results[row["_requested_repo"]] = row
        save_json(output, checkpoint)

    print(f"Shard {shard}: checked {len(results)}/{len(entries)} repositories", flush=True)
    return has_shard_coverage(results, len(entries))


def verified_rows(manifest, directory):
    rows = []
    unavailable = 0
    for shard in range(SHARD_COUNT):
        checkpoint = read_json(newest_checkpoint(directory, shard))
        results = checkpoint_results(manifest, shard, checkpoint)
        expected = len(shard_entries(manifest, shard))
        if checkpoint is None or not has_shard_coverage(results, expected):
            raise RuntimeError(f"Shard {shard} incomplete: {len(results)}/{expected} checked")
        rows.extend(row for row in results.values() if row is not None)
        unavailable += sum(row is None for row in results.values())
    tracked = len(manifest["entries"])
    if unavailable > tracked * MAX_UNAVAILABLE:
        raise RuntimeError(f"Too many repositories reported unavailable: {unavailable}/{tracked}")
    eligible = tracked - unavailable
    coverage = len(rows) / eligible
    if coverage < MIN_COVERAGE:
        raise RuntimeError(f"Repository coverage {coverage:.2%} is below {MIN_COVERAGE:.0%}")
    unresolved = eligible - len(rows)
    print(
        f"Verified coverage: {len(rows)}/{eligible} reachable or unresolved repositories "
        f"({unavailable} unavailable, {unresolved} unresolved)",
        flush=True,
    )
    return pd.DataFrame(rows).sort_values("_stars", ascending=False)


def publish(manifest, directory, *, write_readme=False):
    df = verified_rows(manifest, directory)
    db = open_db()
    day = manifest["date"]
    latest = db.query("SELECT MAX(scraped_date) FROM snapshots")[0][0]
    if latest and latest > day:
        raise RuntimeError(f"Refusing to publish {day} over newer stats ({latest})")
    df = stats.reconcile_repository_names(db, df)
    stats.write_snapshots_to_db(db, df, stats.load_contributor_counts(db), snapshot_date=day)
    # Snapshot upserts are resumable. Publish the summary and freshness marker
    # together, after verifying the rows that should be visible for this date.
    written = {
        name for (name,) in db.query("""
            SELECT r.full_name FROM snapshots s JOIN repos r ON r.id = s.repo_id
            WHERE s.scraped_date = ?
        """, [day])
    }
    expected = set(df["Owner"] + "/" + df["Repository Name"])
    if not expected <= written:
        raise RuntimeError(f"Missing {len(expected - written)} snapshots after writing")
    db.execute(stats._CREATE_SITE_META_SQL)
    db.transaction([(stats._REFRESH_REPOS_SQL, []), (stats._UPSERT_STATS_UPDATED_AT_SQL, [])])
    print(f"Published {len(expected)} snapshots for {day}", flush=True)
    stats.invalidate_website_cache()
    if write_readme:
        df = stats.attach_growth_metrics(db, df)
        stats.update_readme(stats.build_markdown_table(df), len(df))


def refresh_contributors(db, session, day, *, budget=CONTRIBUTOR_BUDGET_SECONDS):
    """Rotate through about one seventh of the registry, oldest attempts first."""
    db.execute(stats._CREATE_CONTRIBUTOR_CACHE)
    total = db.query("SELECT COUNT(*) FROM repos")[0][0]
    already_attempted = db.query(
        "SELECT COUNT(*) FROM contributor_refresh WHERE attempted_date = ?", [day]
    )[0][0]
    limit = max(0, math.ceil(total / 7) - already_attempted)
    repos = db.query("""
        SELECT r.full_name FROM repos r
        LEFT JOIN contributor_refresh c ON c.full_name = r.full_name
        WHERE c.attempted_date IS NULL OR c.attempted_date < ?
        ORDER BY c.attempted_date, r.full_name LIMIT ?
    """, [day, limit])
    deadline = time.monotonic() + budget
    writes = []
    attempted = 0
    rate_limited = False
    upsert = """
        INSERT INTO contributor_refresh (full_name, count, attempted_date) VALUES (?, ?, ?)
        ON CONFLICT(full_name) DO UPDATE SET
            count = COALESCE(excluded.count, contributor_refresh.count),
            attempted_date = excluded.attempted_date
        WHERE excluded.attempted_date > contributor_refresh.attempted_date
    """
    try:
        for (name,) in repos:
            if time.monotonic() >= deadline:
                print("Contributor time budget reached", flush=True)
                break
            try:
                _, count = stats._fetch_one_contributor_count(session, name)
            except github_public.PublicLimitReached as exc:
                print(f"  {name}: left for the next run: {exc}", flush=True)
                continue
            writes.append((upsert, [name, count, day]))
            attempted += 1
            if len(writes) == 25:
                db.executemany(writes)
                writes = []
    except stats.GitHubRateLimited as exc:
        rate_limited = True
        print(f"Stopping contributor refresh: {exc}", flush=True)
    if writes:
        db.executemany(writes)
    print(f"Contributor refresh attempted {attempted}/{len(repos)} repositories for {day}", flush=True)
    return not rate_limited


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "collect", "publish", "contributors"])
    parser.add_argument("--manifest", type=Path, default=Path("stats-manifest/manifest.json"))
    parser.add_argument("--checkpoints", type=Path, default=Path("stats-checkpoints"))
    parser.add_argument("--output", type=Path, default=Path("stats-result/checkpoint.json"))
    parser.add_argument("--shard", type=int, choices=range(SHARD_COUNT))
    parser.add_argument("--run-started", default=datetime.now(timezone.utc).isoformat())
    parser.add_argument("--readme", action="store_true")
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare(args.manifest, args.run_started)
    elif args.phase == "collect":
        if args.shard is None:
            parser.error("collect requires --shard")
        previous = read_json(newest_checkpoint(args.checkpoints, args.shard))
        if not collect(read_json(args.manifest), args.shard, previous, args.output,
                       stats.make_session(stats.get_token()), stats.load_taxonomy()):
            raise SystemExit("Shard incomplete. Rerun failed jobs to resume its checkpoint.")
    elif args.phase == "publish":
        publish(read_json(args.manifest), args.checkpoints, write_readme=args.readme)
    else:
        day = date.fromisoformat(args.run_started[:10]).isoformat()
        db = open_db()
        session = stats.make_session(stats.get_token())
        if refresh_contributors(db, session, day):
            stats.owner_country_pass(db, session, limit=100, budget=120)


if __name__ == "__main__":
    main()
