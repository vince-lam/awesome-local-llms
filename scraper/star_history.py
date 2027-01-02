"""Rebuild the days before we started tracking a repo from GitHub's star history.

GitHub gives new stars per day, not totals, and leaves out stars that were later
removed. So we count back from our own first count, and the result is an estimate.
`repos.tracked_since` holds the date of that first count: earlier snapshots are
estimates. NULL means the repo has not been rebuilt yet.

  python -m scraper.star_history --limit 1000          # show what would change
  python -m scraper.star_history --limit 1000 --apply  # save it
"""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

import requests

from scraper import github_public
from scraper import update_stats as stats
from scraper.labels import ensure_columns

DAYS = 30  # Enough for the 30-day growth column.
SCRAPE_HOUR = 8  # Daily counts are taken at about 08:00 UTC.
WORKERS = 6
REPOS_PER_SAVE = 50

_PENDING_SQL = """
SELECT id, full_name, repo_created_at, first_day,
       (SELECT stars FROM snapshots WHERE repo_id = pending.id AND scraped_date = first_day)
FROM (
  SELECT r.id, r.full_name, r.repo_created_at, r.latest_stars,
         (SELECT MIN(scraped_date) FROM snapshots WHERE repo_id = r.id) AS first_day
  FROM repos r
  WHERE r.tracked_since IS NULL AND r.delta_30d IS NULL AND r.hidden_reason IS NULL
    AND r.latest_scraped_date IS NOT NULL
) AS pending
ORDER BY latest_stars DESC, id LIMIT ?
"""


def fetch_daily_stars(session, full_name):
    """New stars per UTC day for about the last 30 weeks, or None if unavailable."""
    url = f"https://api.github.com/repos/{full_name}/stargazers/history"
    try:
        resp = session.get(url, timeout=15)
        if github_public.refuses_token(resp):
            resp = github_public.get(url)
        elif resp.status_code in (403, 429) or int(resp.headers.get("X-RateLimit-Remaining", 1000)) < 100:
            raise stats.GitHubRateLimited("Star history limit reached")
        if resp.status_code != 200:
            print(f"  {full_name}: no star history (HTTP {resp.status_code})", flush=True)
            return None
        return {
            datetime.fromtimestamp(week["week"], timezone.utc).date() + timedelta(days=i): int(count)
            for week in resp.json() for i, count in enumerate(week["days"])
        }
    except stats.GitHubRateLimited:
        raise
    except (requests.RequestException, github_public.PublicLimitReached, ValueError, KeyError, TypeError) as exc:
        print(f"  {full_name}: no star history ({exc})", flush=True)
        return None


def estimate(daily, first_day, first_stars, created=None, now=None):
    """Estimated (day, stars) for up to DAYS days before our first count, oldest first."""
    now = now or datetime.now(timezone.utc)
    # The first day's stars arrived partly after our count. If that day is today,
    # GitHub's number covers only the hours so far.
    midnight = datetime(first_day.year, first_day.month, first_day.day, tzinfo=timezone.utc)
    hours = min(24, max(SCRAPE_HOUR, (now - midnight).total_seconds() / 3600))
    stars = first_stars - daily.get(first_day, 0) * SCRAPE_HOUR / hours
    oldest = first_day - timedelta(days=DAYS)
    if created:
        oldest = max(oldest, created)
    rows = []
    day = first_day - timedelta(days=1)
    while day >= oldest:
        gained = daily.get(day, 0)
        # Our count that morning came after a third of the day's new stars.
        rows.append((day, max(0, round(stars - gained * (1 - SCRAPE_HOUR / 24)))))
        stars -= gained
        day -= timedelta(days=1)
    return rows[::-1]


def save_statements(repo_id, first_day, rows):
    statements = []
    if rows:
        # Our own counts always win over an estimate.
        values = ", ".join("(?, ?, ?)" for _ in rows)
        statements.append((
            f"INSERT INTO snapshots (repo_id, scraped_date, stars) VALUES {values} ON CONFLICT(repo_id, scraped_date) DO NOTHING",
            [value for day, stars in rows for value in (repo_id, day.isoformat(), stars)],
        ))
    statements.append(("UPDATE repos SET tracked_since = ? WHERE id = ?", [first_day.isoformat(), repo_id]))
    return statements


def rebuild(db, session, limit, *, apply=False, now=None):
    """Rebuild up to `limit` repos, most starred first. Each group is saved as it finishes."""
    repos = db.query(_PENDING_SQL, [limit])
    done = days = 0
    stopped = False

    def one(repo):
        try:
            return repo, fetch_daily_stars(session, repo[1])
        except stats.GitHubRateLimited as exc:
            return repo, exc

    with ThreadPoolExecutor(WORKERS) as pool:
        for start in range(0, len(repos), REPOS_PER_SAVE):
            statements = []
            for (repo_id, name, created, first, stars), daily in pool.map(one, repos[start:start + REPOS_PER_SAVE]):
                if isinstance(daily, stats.GitHubRateLimited):
                    stopped = True
                    continue
                if daily is None:
                    continue
                first_day = date.fromisoformat(first)
                rows = estimate(daily, first_day, stars, date.fromisoformat(created[:10]) if created else None, now)
                statements += save_statements(repo_id, first_day, rows)
                done += 1
                days += len(rows)
            if apply and statements:
                db.transaction(statements)
            if stopped:
                print("Stopping: GitHub limit reached. Run again after it resets.", flush=True)
                break
    print(f"{'Rebuilt' if apply else 'Would rebuild'} {days} days for {done}/{len(repos)} repos", flush=True)
    return done


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, default=1000)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    session = stats.make_session(stats.get_token())
    db = stats.TursoClient(os.environ["TURSO_DATABASE_URL"], os.environ["TURSO_AUTH_TOKEN"])
    if args.apply:
        ensure_columns(db)
    if rebuild(db, session, args.limit, apply=args.apply) and args.apply:
        stats.refresh_denormalized_columns(db)
        stats.invalidate_website_cache()


if __name__ == "__main__":
    main()
