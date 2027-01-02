"""Fetch GitHub metrics for tracked repos → Turso database + README + CSV.

Turso is the single source of truth. The ``repos`` table IS the tracked list —
including each repo's category / subcategories / keywords and, for local-runtime
tools, its curated ``platforms`` / ``backends``. There is no repos.json.

Each run:
  • Promotes auto-accepted candidates (status='accepted') into the repos table,
    preserving any platforms/backends already stored (ON CONFLICT DO NOTHING)
  • Reads the tracked list from the repos table
  • Fetches metrics via the GitHub GraphQL API (batches of 50 repos per request)
  • Upserts daily snapshots into Turso (always)
  • Refreshes the README rankings between <!-- BEGIN_TABLE --> markers (weekly/manual)
  • Writes a timestamped CSV to outputs/ (local runs only — skipped in CI)

Environment variables:
  STATS_GH_PAT or GITHUB_TOKEN or GITHUB_API_TOKEN
  TURSO_DATABASE_URL   — libsql://... URL from Turso dashboard
  TURSO_AUTH_TOKEN     — Turso auth token
"""

import json
import os
import random
import re
import sys
import time
from datetime import date, datetime, timezone
from typing import Dict, Iterator, List, Optional

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from tabulate import tabulate
from urllib3.util.retry import Retry

try:
    import pycountry as _pycountry
except ImportError:
    _pycountry = None  # type: ignore[assignment]

try:
    from . import github_public
    from .labels import CATEGORIES, ensure_columns
except ImportError:
    import github_public
    from labels import CATEGORIES, ensure_columns

GRAPHQL_URL = "https://api.github.com/graphql"
BATCH_SIZE = 25
# Each read takes one of the 10 searches a minute GitHub allows without a token.
MAX_PUBLIC_READS = 10


class GitHubRateLimited(RuntimeError):
    """Stop the current collection pass without losing completed batches."""

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
TAXONOMY_FILE = os.path.join(DATA_DIR, "categories.json")
KEYWORDS_FILE = os.path.join(DATA_DIR, "keywords.json")
README_FILE = os.path.join(REPO_ROOT, "README.md")
OUTPUT_DIR = os.path.join(REPO_ROOT, "outputs")

BEGIN_TABLE_MARKER = "<!-- BEGIN_TABLE -->"
END_TABLE_MARKER = "<!-- END_TABLE -->"
REPO_COUNT_PATTERN = re.compile(r"(<!-- REPO_COUNT -->)[^<]*(<!-- /REPO_COUNT -->)")

# README ranking filters
MIN_STARS = 100
MAX_DAYS_SINCE_COMMIT = 60
README_OVERALL_N = 20
README_TRENDING_N = 20
README_CATEGORY_N = 3
CATEGORY_NAMES = {slug: name for slug, name, _, _ in CATEGORIES}

FULL_COLUMNS = [
    "Owner", "Repository Name", "Category", "Tags", "Keywords", "Platforms",
    "GPU Backends", "About", "Stars", "Forks", "Issues", "Contributors",
    "Releases", "Watchers", "Time Since Last Commit", "License", "Languages", "URL",
]

README_CAMPAIGN = "utm_source=github&utm_medium=readme&utm_campaign=readme_funnel"

REPO_FIELDS = """{
  nameWithOwner
  stargazerCount
  forkCount
  description
  createdAt
  pushedAt
  isArchived
  owner { __typename }
  primaryLanguage { name }
  licenseInfo { name }
  openIssues: issues(states: OPEN) { totalCount }
  watchers { totalCount }
  releases { totalCount }
}"""


# ---------------------------------------------------------------------------
# Turso HTTP client
# ---------------------------------------------------------------------------

def _arg(v) -> dict:
    if v is None:
        return {"type": "null"}
    if isinstance(v, bool):
        return {"type": "integer", "value": str(int(v))}
    if isinstance(v, int):
        return {"type": "integer", "value": str(v)}
    if isinstance(v, float):
        # Turso expects f64 as a JSON number, not a string (unlike integers).
        return {"type": "float", "value": v}
    return {"type": "text", "value": str(v)}


class TursoClient:
    def __init__(self, url: str, token: str) -> None:
        self.base_url = url.replace("libsql://", "https://").rstrip("/")
        self._headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

    def _pipeline(self, stmts: list) -> list:
        payload = {
            "requests": [{"type": "execute", "stmt": s} for s in stmts]
            + [{"type": "close"}]
        }
        r = requests.post(
            f"{self.base_url}/v2/pipeline",
            json=payload,
            headers=self._headers,
            timeout=30,
        )
        r.raise_for_status()
        results = r.json().get("results", [])
        for res in results:
            if res.get("type") == "error":
                raise RuntimeError(f"Turso: {res['error']['message']}")
        return results

    def execute(self, sql: str, args: Optional[list] = None) -> dict:
        stmt: dict = {"sql": sql}
        if args:
            stmt["args"] = [_arg(a) for a in args]
        return self._pipeline([stmt])[0]

    def executemany(self, statements: list) -> list:
        stmts = []
        for sql, args in statements:
            stmt: dict = {"sql": sql}
            if args:
                stmt["args"] = [_arg(a) for a in args]
            stmts.append(stmt)
        return self._pipeline(stmts)

    def transaction(self, statements: list) -> None:
        """Execute an atomic Hrana batch; rollback if any step fails."""
        steps = [{"stmt": {"sql": "BEGIN IMMEDIATE"}}]
        for sql, args in statements + [("COMMIT", [])]:
            steps.append({
                "condition": {"type": "ok", "step": len(steps) - 1},
                "stmt": {"sql": sql, "args": [_arg(a) for a in args]},
            })
        steps.append({
            "condition": {"type": "not", "cond": {"type": "ok", "step": len(steps) - 1}},
            "stmt": {"sql": "ROLLBACK"},
        })
        response = requests.post(
            f"{self.base_url}/v2/pipeline",
            json={"requests": [{"type": "batch", "batch": {"steps": steps}}, {"type": "close"}]},
            headers=self._headers, timeout=30,
        )
        response.raise_for_status()
        result = response.json()["results"][0]
        if result["type"] == "error":
            raise RuntimeError(f"Turso: {result['error']['message']}")
        for error in result["response"]["result"]["step_errors"]:
            if error:
                raise RuntimeError(f"Turso transaction: {error['message']}")

    def query(self, sql: str, args: Optional[list] = None) -> list:
        res = self.execute(sql, args)
        raw_rows = res.get("response", {}).get("result", {}).get("rows", [])
        def _val(v: dict):
            if v["type"] == "null": return None
            if v["type"] == "integer": return int(v["value"])
            if v["type"] == "float": return float(v["value"])
            return v["value"]
        return [[_val(cell) for cell in row] for row in raw_rows]


# Promote auto-accepted candidates into the repos registry. New rows take
# platforms/backends from their column defaults ('[]'); existing rows are left
# untouched (DO NOTHING) so curated platforms/backends are never clobbered.
_PROMOTE_ACCEPTED_SQL = """
INSERT INTO repos (full_name, owner, name, url, category, tags, keywords,
                   primary_category, subcategories, formats, fields, labels_version, labelled_at)
SELECT full_name,
       substr(full_name, 1, instr(full_name, '/') - 1),
       substr(full_name, instr(full_name, '/') + 1),
       'https://github.com/' || full_name,
       suggested_category,
       COALESCE(suggested_subcategory, '[]'),
       COALESCE(suggested_keywords, '[]'),
       json_extract(labels, '$.category'),
       COALESCE(json_extract(labels, '$.subcategories'), '[]'),
       COALESCE(json_extract(labels, '$.formats'), '[]'),
       COALESCE(json_extract(labels, '$.fields'), '[]'),
       json_extract(labels, '$.version'),
       CASE WHEN labels IS NOT NULL THEN date('now') END
FROM   candidates
WHERE  status = 'accepted'
ON CONFLICT(full_name) DO NOTHING
"""

_SELECT_MISSING_CATEGORY_SQL = """
SELECT full_name, tags FROM repos WHERE category IS NULL OR category = ''
"""

_SET_CATEGORY_SQL = """
UPDATE repos SET category = ?
WHERE full_name = ? AND (category IS NULL OR category = '')
"""

_UPDATE_DESC_SQL = "UPDATE repos SET description = ? WHERE full_name = ? AND description IS NOT ?"
_UPDATE_OWNER_TYPE_SQL = "UPDATE repos SET owner_type = ? WHERE full_name = ? AND owner_type IS NOT ?"
_UPDATE_CREATED_AT_SQL = "UPDATE repos SET repo_created_at = ? WHERE full_name = ? AND repo_created_at IS NULL"

_UPSERT_SNAPSHOT_SQL = """
INSERT INTO snapshots
  (repo_id, scraped_date, stars, forks, issues, releases,
   watchers, days_since_commit, license, primary_language, contributors)
SELECT id, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
FROM   repos WHERE full_name = ?
ON CONFLICT(repo_id, scraped_date) DO UPDATE SET
  stars             = excluded.stars,
  forks             = excluded.forks,
  issues            = excluded.issues,
  releases          = excluded.releases,
  watchers          = excluded.watchers,
  days_since_commit = excluded.days_since_commit,
  license           = excluded.license,
  primary_language  = excluded.primary_language,
  contributors      = excluded.contributors
WHERE snapshots.stars IS NOT excluded.stars
   OR snapshots.forks IS NOT excluded.forks
   OR snapshots.issues IS NOT excluded.issues
   OR snapshots.releases IS NOT excluded.releases
   OR snapshots.watchers IS NOT excluded.watchers
   OR snapshots.days_since_commit IS NOT excluded.days_since_commit
   OR snapshots.license IS NOT excluded.license
   OR snapshots.primary_language IS NOT excluded.primary_language
   OR snapshots.contributors IS NOT excluded.contributors
"""


# Compute from all stored history, including repos missed by a partial scrape.
# Compare NULL safely and write each changed repo once; identical reruns write zero.
_REFRESH_REPOS_SQL = """
WITH latest AS MATERIALIZED (
  SELECT r.id,
         (SELECT COUNT(*) FROM snapshots WHERE repo_id = r.id) AS snapshot_count,
         (SELECT scraped_date FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_scraped_date,
         (SELECT stars FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_stars,
         (SELECT forks FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_forks,
         (SELECT issues FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_issues,
         (SELECT watchers FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_watchers,
         (SELECT contributors FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_contributors,
         (SELECT days_since_commit FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_days_since_commit,
         (SELECT license FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_license,
         (SELECT primary_language FROM snapshots WHERE repo_id = r.id ORDER BY scraped_date DESC LIMIT 1) AS latest_language
  FROM repos r
), refreshed AS MATERIALIZED (
  SELECT latest.*,
    latest_stars - (SELECT stars FROM snapshots WHERE repo_id = latest.id AND scraped_date <= date(latest_scraped_date, '-1 days') ORDER BY scraped_date DESC LIMIT 1) AS delta_1d,
    latest_stars - (SELECT stars FROM snapshots WHERE repo_id = latest.id AND scraped_date <= date(latest_scraped_date, '-7 days') ORDER BY scraped_date DESC LIMIT 1) AS delta_7d,
    latest_stars - (SELECT stars FROM snapshots WHERE repo_id = latest.id AND scraped_date <= date(latest_scraped_date, '-30 days') ORDER BY scraped_date DESC LIMIT 1) AS delta_30d
  FROM latest
)
UPDATE repos SET
  snapshot_count = refreshed.snapshot_count,
  latest_scraped_date = refreshed.latest_scraped_date,
  latest_stars = refreshed.latest_stars,
  latest_forks = refreshed.latest_forks,
  latest_issues = refreshed.latest_issues,
  latest_watchers = refreshed.latest_watchers,
  latest_contributors = refreshed.latest_contributors,
  latest_days_since_commit = refreshed.latest_days_since_commit,
  latest_license = refreshed.latest_license,
  latest_language = refreshed.latest_language,
  delta_1d = refreshed.delta_1d,
  delta_7d = refreshed.delta_7d,
  delta_30d = refreshed.delta_30d
FROM refreshed
WHERE repos.id = refreshed.id
  AND (repos.snapshot_count, repos.latest_scraped_date, repos.latest_stars, repos.latest_forks, repos.latest_issues, repos.latest_watchers, repos.latest_contributors, repos.latest_days_since_commit, repos.latest_license, repos.latest_language, repos.delta_1d, repos.delta_7d, repos.delta_30d)
      IS NOT (refreshed.snapshot_count, refreshed.latest_scraped_date, refreshed.latest_stars, refreshed.latest_forks, refreshed.latest_issues, refreshed.latest_watchers, refreshed.latest_contributors, refreshed.latest_days_since_commit, refreshed.latest_license, refreshed.latest_language, refreshed.delta_1d, refreshed.delta_7d, refreshed.delta_30d)
"""


def refresh_denormalized_columns(db: TursoClient) -> None:
    """Refresh latest fields and rolling deltas without rewriting unchanged rows."""
    db.execute(_REFRESH_REPOS_SQL)
    print("Refreshed changed denormalized repository fields")


# The website shows "Updated Xh ago" from this. Snapshot dates carry no time,
# and runs finish hours after their cron slot, so record the real finish time.
_CREATE_SITE_META_SQL = """
CREATE TABLE IF NOT EXISTS site_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""
_UPSERT_STATS_UPDATED_AT_SQL = """
INSERT INTO site_meta (key, value) VALUES ('stats_updated_at', strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
ON CONFLICT(key) DO UPDATE SET value = excluded.value
"""


def record_stats_updated_at(db: TursoClient) -> None:
    db.execute(_CREATE_SITE_META_SQL)
    db.execute(_UPSERT_STATS_UPDATED_AT_SQL)
    print("Recorded stats_updated_at in site_meta")


def _json_list(value) -> List[str]:
    """Parse a JSON-array TEXT column into a list (tolerates a bare slug)."""
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else [parsed]
    except (json.JSONDecodeError, TypeError):
        return [value]


def promote_accepted_candidates(db: TursoClient) -> None:
    """Insert any status='accepted' candidates missing from the repos registry.

    Curated platforms/backends on existing rows are preserved (DO NOTHING);
    freshly-promoted rows start with empty platforms/backends.
    """
    ensure_columns(db)
    before = db.query("SELECT COUNT(*) FROM repos")[0][0]
    db.execute(_PROMOTE_ACCEPTED_SQL)
    after = db.query("SELECT COUNT(*) FROM repos")[0][0]
    print(f"Promoted {after - before} newly-accepted candidate(s) into repos "
          f"({after} tracked). platforms/backends preserved.")


def backfill_missing_categories(db: TursoClient, taxonomy: Dict) -> None:
    """Fill a missing primary category only when its tags agree on one parent.

    A row can land without one (a candidate classified before the category
    column existed, a hand-inserted row, a promotion whose suggested_category
    was NULL). Cross-category or unknown tags require manual review; choosing
    the first tag could silently assign the wrong primary category.
    """
    rows = db.query(_SELECT_MISSING_CATEGORY_SQL)
    if not rows:
        return

    sub_to_cat = taxonomy["sub_to_category_slug"]
    stmts, unresolved = [], []
    for full_name, tags in rows:
        subcategories = _json_list(tags)
        if not subcategories or any(
            not isinstance(sub, str) or sub not in sub_to_cat
            for sub in subcategories
        ):
            unresolved.append(full_name)
            continue

        categories = {sub_to_cat[sub] for sub in subcategories}
        if len(categories) != 1:
            unresolved.append(full_name)
            continue
        stmts.append((_SET_CATEGORY_SQL, [categories.pop(), full_name]))

    if unresolved:
        shown = ", ".join(unresolved[:10])
        more = f" ... and {len(unresolved) - 10} more" if len(unresolved) > 10 else ""
        raise ValueError(
            f"{len(unresolved)} repo(s) have no category and cannot be "
            f"classified unambiguously from their tags: {shown}{more}"
        )

    for i in range(0, len(stmts), 100):
        db.executemany(stmts[i:i + 100])
    if stmts:
        print(f"Backfilled category on {len(stmts)} repo(s) that had none.")


def load_repo_entries(db: TursoClient) -> List[Dict]:
    """The tracked list, read straight from the Turso repos table."""
    rows = db.query(
        "SELECT full_name, category, tags, keywords, platforms, backends FROM repos"
    )
    entries = []
    for full_name, category, tags, keywords, platforms, backends in rows:
        entries.append({
            "repo": full_name,
            "category": category,
            "subcategories": _json_list(tags),
            "keywords": _json_list(keywords),
            "platforms": _json_list(platforms),
            "backends": _json_list(backends),
        })
    return entries


def reconcile_repository_names(db: TursoClient, df: pd.DataFrame) -> pd.DataFrame:
    """Merge only identities confirmed by GitHub, never name/star heuristics.

    Keep the canonical row when present. Its snapshot wins on overlapping dates;
    copy all other history and union curated tags before retiring the alias.
    """
    ensure_columns(db)
    for _, row in df.iterrows():
        old = row.get("_requested_repo")
        canonical = f"{row['Owner']}/{row['Repository Name']}"
        if not old or old == canonical:
            continue
        records = db.query(
            "SELECT id, full_name, category, tags, keywords, platforms, backends FROM repos WHERE full_name IN (?, ?)",
            [old, canonical],
        )
        source = next((r for r in records if r[1] == old), None)
        target = next((r for r in records if r[1] == canonical), None)
        if source is None:
            continue
        owner, name = canonical.split("/", 1)
        statements = []
        if target is None:
            statements.append((
                "UPDATE repos SET full_name = ?, owner = ?, name = ?, url = ?, owner_country = NULL WHERE id = ?",
                [canonical, owner, name, f"https://github.com/{canonical}", source[0]],
            ))
        else:
            merged = [json.dumps(list(dict.fromkeys(_json_list(target[i]) + _json_list(source[i])))) for i in range(3, 7)]
            statements.extend([
                ("UPDATE repos SET category = COALESCE(NULLIF(category, ''), ?), tags = ?, keywords = ?, platforms = ?, backends = ?, added_at = MIN(added_at, (SELECT added_at FROM repos WHERE id = ?)) WHERE id = ?",
                 [source[2], *merged, source[0], target[0]]),
                ("UPDATE repos SET (primary_category, subcategories, formats, fields, labels_version, labelled_at) = (SELECT primary_category, subcategories, formats, fields, labels_version, labelled_at FROM repos WHERE id = ?) WHERE id = ? AND primary_category IS NULL",
                 [source[0], target[0]]),
                # A redirect proves the repo is on GitHub, so that reason doesn't carry over.
                ("UPDATE repos SET hidden_reason = (SELECT NULLIF(hidden_reason, 'not_on_github') FROM repos WHERE id = ?) WHERE id = ? AND hidden_reason IS NULL",
                 [source[0], target[0]]),
                # Keep only our own counts; star_history.py estimates any missing days again.
                ("DELETE FROM snapshots WHERE repo_id IN (?, ?) AND scraped_date < (SELECT tracked_since FROM repos WHERE id = repo_id)", [source[0], target[0]]),
                ("UPDATE repos SET tracked_since = NULL WHERE id = ?", [target[0]]),
                ("INSERT INTO snapshots (repo_id, scraped_date, stars, forks, issues, releases, watchers, days_since_commit, license, primary_language, contributors) SELECT ?, scraped_date, stars, forks, issues, releases, watchers, days_since_commit, license, primary_language, contributors FROM snapshots WHERE repo_id = ? AND true ON CONFLICT(repo_id, scraped_date) DO NOTHING", [target[0], source[0]]),
                ("DELETE FROM snapshots WHERE repo_id = ?", [source[0]]),
                ("DELETE FROM repos WHERE id = ?", [source[0]]),
            ])
        # Prevent accepted aliases being promoted again on tomorrow's run.
        statements.append(("UPDATE candidates SET status = 'duplicate', decided_at = date('now') WHERE full_name = ?", [old]))
        db.transaction(statements)
        print(f"  reconciled: {old} -> {canonical}")
    return df.drop_duplicates(subset=["Owner", "Repository Name"], keep="last")


# Turso commits every statement sent outside a transaction on its own, which is slow.
REPOS_PER_TRANSACTION = 100


def write_snapshots_to_db(
    db: TursoClient,
    df: pd.DataFrame,
    contributor_counts: Dict[str, int],
    *,
    snapshot_date: str | None = None,
) -> None:
    today = snapshot_date or date.today().isoformat()
    stmts = []

    for count, (_, row) in enumerate(df.iterrows(), 1):
        full_name = f"{row['Owner']}/{row['Repository Name']}"
        description = row.get("About")
        if description == "No description available":
            description = None
        license_val = row.get("License")
        if license_val == "No license":
            license_val = None

        stmts.append((_UPDATE_DESC_SQL, [description, full_name, description]))
        owner_type = row.get("owner_type")
        if owner_type:
            stmts.append((_UPDATE_OWNER_TYPE_SQL, [owner_type, full_name, owner_type]))
        repo_created_at = row.get("repo_created_at")
        if repo_created_at:
            stmts.append((_UPDATE_CREATED_AT_SQL, [repo_created_at, full_name]))
        stmts.append((_UPSERT_SNAPSHOT_SQL, [
            today,
            int(row["Stars"]), int(row["Forks"]), int(row["Issues"]),
            int(row.get("Releases", 0)),
            int(row.get("Watchers", 0)),
            int(row["_days"]),
            license_val,
            row.get("Languages") or None,
            contributor_counts.get(full_name),
            full_name,
        ]))

        if count % REPOS_PER_TRANSACTION == 0:
            db.transaction(stmts)
            stmts = []

    if stmts:
        db.transaction(stmts)
    print(f"Wrote {len(df)} snapshots to Turso")


# ---------------------------------------------------------------------------
# Contributor counts (REST API — cheap, one call per repo)
# ---------------------------------------------------------------------------

def _fetch_one_contributor_count(
    session: requests.Session,
    full_name: str,
) -> tuple[str, Optional[int]]:
    url = f"https://api.github.com/repos/{full_name}/contributors"
    params = {"per_page": 1, "anon": 1}
    try:
        resp = session.get(url, params=params, timeout=15)
        if github_public.refuses_token(resp):
            # Its own small allowance says nothing about the token's, so skip that check.
            resp = github_public.get(url, params=params)
        elif resp.status_code in (403, 429) or int(resp.headers.get("X-RateLimit-Remaining", 1000)) < 100:
            raise GitHubRateLimited("Contributor API limit reached")

        # 204 means the repo is genuinely empty, so zero is the real count.
        # 404 (renamed, deleted, or gone private) tells us nothing about the
        # contributor count, so leave it unknown rather than claiming zero.
        if resp.status_code == 204:
            return full_name, 0
        if not resp.ok:
            return full_name, None

        count = github_public.last_page(resp)
        if count:
            return full_name, count
        body = resp.json()
        return full_name, len(body) if isinstance(body, list) else 0
    except GitHubRateLimited:
        raise
    except (requests.RequestException, ValueError) as exc:
        print(f"  contributor error {full_name}: {exc}")
        return full_name, None


_CREATE_CONTRIBUTOR_CACHE = """
CREATE TABLE IF NOT EXISTS contributor_refresh (
    full_name TEXT PRIMARY KEY,
    count INTEGER,
    attempted_date TEXT NOT NULL
)
"""


def load_contributor_counts(db: TursoClient) -> Dict[str, int]:
    db.execute(_CREATE_CONTRIBUTOR_CACHE)
    return dict(db.query("""
        SELECT r.full_name, COALESCE(c.count, r.latest_contributors, (
            SELECT s.contributors FROM snapshots s
            WHERE s.repo_id = r.id AND s.contributors IS NOT NULL
            ORDER BY s.scraped_date DESC LIMIT 1
        ))
        FROM repos r LEFT JOIN contributor_refresh c ON c.full_name = r.full_name
    """))


# ---------------------------------------------------------------------------
# Config / auth
# ---------------------------------------------------------------------------

def load_taxonomy() -> Dict[str, Dict[str, Dict]]:
    """Return slug→display-name lookups for categories, subcategories, keywords."""
    with open(TAXONOMY_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    subcategories: Dict[str, Dict[str, str]] = {}
    categories: Dict[str, str] = {}
    sub_to_category_slug: Dict[str, str] = {}
    for cat in data:
        categories[cat["slug"]] = cat["category"]
        for sub in cat["subcategories"]:
            subcategories[sub["slug"]] = {"name": sub["name"], "category": cat["category"]}
            sub_to_category_slug[sub["slug"]] = cat["slug"]

    keywords: Dict[str, str] = {}
    if os.path.exists(KEYWORDS_FILE):
        with open(KEYWORDS_FILE, "r", encoding="utf-8") as f:
            for kw in json.load(f):
                keywords[kw["slug"]] = kw["name"]

    return {"categories": categories, "subcategories": subcategories,
            "keywords": keywords, "sub_to_category_slug": sub_to_category_slug}


def get_token() -> str:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    token = (
        os.getenv("STATS_GH_PAT")
        or os.getenv("GITHUB_TOKEN")
        or os.getenv("GITHUB_API_TOKEN")
    )
    if not token:
        sys.exit(
            "Error: no GitHub token found. Set STATS_GH_PAT / GITHUB_TOKEN / "
            "GITHUB_API_TOKEN in your environment or .env file."
        )
    return token


def make_session(token: str) -> requests.Session:
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    })
    retry = Retry(
        total=1,
        backoff_factor=2,
        backoff_max=5,
        status_forcelist=[500, 502, 503, 504],
        allowed_methods=["POST"],
        respect_retry_after_header=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def _post(session: requests.Session, query: str) -> Optional[requests.Response]:
    """POST a GraphQL query. Returns None on failure so the caller can queue a retry."""
    try:
        return session.post(GRAPHQL_URL, json={"query": query}, timeout=30)
    except requests.exceptions.RequestException as exc:
        print(f"  API error (will retry later): {exc}")
        return None


# ---------------------------------------------------------------------------
# GraphQL helpers
# ---------------------------------------------------------------------------

def build_query(batch: List[Dict]) -> str:
    parts = []
    for i, entry in enumerate(batch):
        owner, name = entry["repo"].split("/", 1)
        owner = owner.replace('"', "")
        name = name.replace('"', "")
        parts.append(f'  r{i}: repository(owner: "{owner}", name: "{name}") {REPO_FIELDS}')
    return "query {\n" + "\n".join(parts) + "\n}"


def build_row(entry: Dict, node: Dict, taxonomy: Dict[str, Dict]) -> Dict:
    """One output row from a tracked entry and its GitHub fields."""
    repo = node.get("nameWithOwner") or entry["repo"]
    sub_lookup = taxonomy["subcategories"]
    cat_lookup = taxonomy["categories"]
    kw_lookup = taxonomy["keywords"]

    # Subcategories: new `subcategories` field, falling back to legacy `tags`.
    slugs: List[str] = entry.get("subcategories") or entry.get("tags", [])
    tag_names = [sub_lookup[s]["name"] for s in slugs if s in sub_lookup]

    # Category: explicit `category` slug; else derive from the subcategories.
    cat_slug = entry.get("category")
    if cat_slug and cat_slug in cat_lookup:
        cat_names = [cat_lookup[cat_slug]]
    else:
        cat_names = list(dict.fromkeys(
            sub_lookup[s]["category"] for s in slugs if s in sub_lookup
        ))

    keyword_slugs: List[str] = entry.get("keywords", [])
    keyword_names = [kw_lookup.get(k, k) for k in keyword_slugs]

    platforms: List[str] = entry.get("platforms", [])
    backends: List[str] = entry.get("backends", [])

    pushed = node.get("pushedAt") or ""
    days = hours = minutes = 0
    if pushed:
        dt = datetime.strptime(pushed, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        delta = datetime.now(timezone.utc) - dt
        days, rem = divmod(delta.total_seconds(), 86400)
        hours, rem = divmod(rem, 3600)
        minutes, _ = divmod(rem, 60)

    created_raw = node.get("createdAt") or ""
    repo_created_at = created_raw[:10] if created_raw else None  # YYYY-MM-DD

    row = {
        "_requested_repo": entry["repo"],
        "Owner": repo.split("/")[0],
        "Repository Name": repo.split("/")[1],
        "owner_type": (node.get("owner") or {}).get("__typename"),
        "repo_created_at": repo_created_at,
        "Category": cat_names[0] if cat_names else "",
        "Tags": ", ".join(tag_names),
        "Keywords": ", ".join(keyword_names),
        "Platforms": ", ".join(platforms),
        "GPU Backends": ", ".join(backends),
        "About": node.get("description") or "No description available",
        "Stars": node.get("stargazerCount", 0),
        "Forks": node.get("forkCount", 0),
        "Issues": (node.get("openIssues") or {}).get("totalCount", 0),
        "Contributors": 0,
        "Releases": (node.get("releases") or {}).get("totalCount", 0),
        "Watchers": (node.get("watchers") or {}).get("totalCount", 0),
        "Time Since Last Commit": (
            f"{int(days)} days, {int(hours)} hrs, {int(minutes)} mins"
        ),
        "License": (node.get("licenseInfo") or {}).get("name") or "No license",
        "Languages": (node.get("primaryLanguage") or {}).get("name") or "",
        "URL": f"https://github.com/{repo}",
        "_stars": node.get("stargazerCount", 0),
        "_days": int(days),
    }
    print(f"  ok: {repo} ({row['Stars']:,} ★)")
    return row


def fetch_batch(
    session: requests.Session,
    batch: List[Dict],
    taxonomy: Dict[str, Dict],
    refused: Optional[List[Dict]] = None,
) -> Optional[List[Dict]]:
    """Returns a list of rows on success, or None if the API was unreachable.

    Entries whose organisation refuses our token are added to `refused` and left out
    of the rows, so they don't fail the rest of the batch. Read them with fetch_refused.
    """
    query = build_query(batch)
    resp = _post(session, query)
    if resp is None:
        return None

    if resp.status_code in (403, 429):
        raise GitHubRateLimited(f"GraphQL returned HTTP {resp.status_code}")

    if not resp.ok:
        print(f"  HTTP {resp.status_code} — queuing for retry")
        return None

    try:
        payload = resp.json()
    except requests.exceptions.JSONDecodeError:
        print(f"  Empty/invalid JSON response (status {resp.status_code}) — queuing for retry")
        return None
    errors = payload.get("errors") or []
    for error in errors:
        print(f"  GraphQL error: {error.get('message', error)}")
        if error.get("type") == "RATE_LIMITED":
            raise GitHubRateLimited("GraphQL rate limit reached")
    # Only a repository-level NOT_FOUND is a verified omission. Partial errors
    # and missing aliases must go through retries and the publication gate.
    missing = {f"r{i}" for i in range(len(batch))}
    confirmed_missing = {
        error["path"][0] for error in errors
        if error.get("type") == "NOT_FOUND" and len(error.get("path") or []) == 1
    }
    refused_aliases = {
        error["path"][0] for error in errors
        if error.get("type") == "FORBIDDEN" and len(error.get("path") or []) == 1
    } if refused is not None else set()
    explained = confirmed_missing | refused_aliases
    data = payload.get("data") or {}
    if any(len(error.get("path") or []) != 1 or error["path"][0] not in explained for error in errors):
        return None
    if any(data.get(alias) is None and alias not in explained for alias in missing):
        return None
    rows = []

    for i, entry in enumerate(batch):
        node = data.get(f"r{i}")
        if f"r{i}" in refused_aliases:
            refused.append(entry)
            continue
        if node is None:
            print(f"  skip: {entry['repo']} — null (private/deleted/renamed?)")
            continue
        rows.append(build_row(entry, node, taxonomy))

    return rows


def fetch_refused(
    entries: List[Dict], taxonomy: Dict[str, Dict], deadline: float = float("inf"),
) -> Iterator[Dict]:
    """Yield rows for public repos that refuse our token. Unreadable ones are left out."""
    read = 0
    # A random order, so that repos over the cap are not the same ones every day.
    for entry in random.sample(entries, min(len(entries), MAX_PUBLIC_READS)):
        if time.monotonic() >= deadline:
            break
        try:
            node = github_public.fetch_repo(entry["repo"])
        except github_public.PublicLimitReached as exc:
            print(f"  Stopping reads without a token: {exc}")
            break
        if node is not None:
            read += 1
            yield build_row(entry, node, taxonomy)
    if read < len(entries):
        print(f"  {len(entries) - read} repo(s) refused our token and could not be read without it")


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def fetch_all(
    session: requests.Session,
    entries: List[Dict],
    taxonomy: Dict[str, Dict],
) -> pd.DataFrame:
    rows, refused = [], []
    for offset in range(0, len(entries), BATCH_SIZE):
        result = fetch_batch(session, entries[offset:offset + BATCH_SIZE], taxonomy, refused)
        if result is None:
            raise RuntimeError("Batch failed. Use the checkpointed daily workflow to resume.")
        rows.extend(result)
    rows.extend(fetch_refused(refused, taxonomy))
    if not rows:
        raise RuntimeError("No repository data fetched")
    return pd.DataFrame(rows).sort_values(by="_stars", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def format_numbers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ["Stars", "Forks", "Issues", "Contributors", "Releases", "Watchers"]:
        df[col] = df[col].apply(lambda x: f"{int(x):,}")
    return df


def write_csv(df: pd.DataFrame) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    path = os.path.join(OUTPUT_DIR, f"{stamp}_repo_stats.csv")
    df[FULL_COLUMNS].to_csv(path, index=False)
    print(f"Wrote {path}")
    return path


def attach_growth_metrics(db: TursoClient, df: pd.DataFrame) -> pd.DataFrame:
    """Attach the seven-day star change and site category. Drops repos hidden from the site."""
    rows = db.query("SELECT full_name, delta_7d, primary_category, hidden_reason FROM repos")
    known = {full_name: values for full_name, *values in rows}
    names = df["Owner"] + "/" + df["Repository Name"]
    values = [known.get(name, (None, None, None)) for name in names]
    result = df.copy()
    result["_delta_7d"] = [delta for delta, _, _ in values]
    result["_category"] = [category for _, category, _ in values]
    return result[[not hidden for _, _, hidden in values]]


def _markdown_cell(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).replace("|", r"\|").strip()


def _growth_label(stars: int, delta: object) -> str:
    if pd.isna(delta):
        return "n/a"
    delta = int(delta)
    previous = stars - delta
    percent = (delta / previous * 100) if previous > 0 else 0
    return f"+{delta:,} (+{percent:.1f}%)"


def _ranking_table(rows: pd.DataFrame, include_category: bool = True) -> str:
    records = []
    for rank, (_, row) in enumerate(rows.iterrows(), 1):
        record = {
            "#": rank,
            "Repo": f'[{_markdown_cell(row["Repository Name"])}]({row["URL"]})',
            "Stars": f'{int(row["_stars"]):,}',
            "7d growth": _growth_label(int(row["_stars"]), row["_delta_7d"]),
        }
        if include_category:
            record["Category"] = CATEGORY_NAMES.get(row["_category"], "")
        record["About"] = _markdown_cell(row["About"])
        records.append(record)
    return tabulate(records, headers="keys", tablefmt="github", showindex=False)


def build_markdown_table(df: pd.DataFrame) -> str:
    """Build stable leaders plus globally and categorically diverse movers.

    Every repo appears at most once. Weekly lists require a real seven-day
    baseline; newly tracked repos with unknown growth remain eligible for the
    established list but cannot appear as movers.
    """
    eligible = df[
        (df["_stars"] > MIN_STARS) & (df["_days"] <= MAX_DAYS_SINCE_COMMIT)
    ].copy()
    eligible = eligible.drop_duplicates(subset=["URL"])

    overall = eligible.sort_values(["_stars", "URL"], ascending=[False, True]).head(
        README_OVERALL_N
    )
    used = set(overall["URL"])

    movers = eligible[eligible["_delta_7d"].notna() & ~eligible["URL"].isin(used)].copy()
    movers = movers[movers["_delta_7d"] > 0]
    movers = movers.sort_values(
        ["_delta_7d", "_stars", "URL"], ascending=[False, False, True]
    )
    trending = movers.head(README_TRENDING_N)
    used.update(trending["URL"])

    sections = [
        "## Established leaders\n\n"
        "The 20 most-starred active projects.\n\n"
        + _ranking_table(overall),
        "## Trending this week\n\n"
        "The 20 largest seven-day star gains, excluding established leaders.\n\n"
        + _ranking_table(trending),
    ]

    category_sections = []
    for slug, name in CATEGORY_NAMES.items():
        candidates = movers[(movers["_category"] == slug) & ~movers["URL"].isin(used)]
        selected = candidates.head(README_CATEGORY_N)
        if selected.empty:
            continue
        used.update(selected["URL"])
        url = f"https://llmrepos.com/categories/{slug}?{README_CAMPAIGN}"
        category_sections.append(
            f"### [{name}]({url})\n\n" + _ranking_table(selected, include_category=False)
        )
    sections.append(
        "## Trending by category\n\n"
        "Up to three more weekly movers from each category. Projects already shown above are omitted.\n\n"
        + "\n\n".join(category_sections)
    )

    md = "\n\n".join(sections)
    md = re.sub(r" {3,}", "  ", md)
    md = re.sub(r"-{4,}", "----------", md)
    return md


def update_readme(markdown_table: str, repo_count: int) -> None:
    with open(README_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    today = datetime.now().strftime("%d/%m/%Y")
    content, replaced = re.subn(
        r"\*Last Updated:.*?\*",
        f"*Last Updated: {today}*",
        content,
        count=1,
    )
    if replaced != 1:
        sys.exit(
            "Error: README.md is missing the '*Last Updated: ...*' line that "
            "sits directly above the generated rankings."
        )

    # Rounded down, so the README never claims more repos than the site has.
    content = REPO_COUNT_PATTERN.sub(rf"\g<1>{repo_count // 1000 * 1000:,}+\g<2>", content)

    start = content.find(BEGIN_TABLE_MARKER)
    end = content.find(END_TABLE_MARKER)
    if start == -1 or end == -1 or end < start:
        sys.exit(
            f"Error: README.md is missing the {BEGIN_TABLE_MARKER} / "
            f"{END_TABLE_MARKER} markers, or they are out of order."
        )

    # Splice by index rather than re.sub: the table carries repo descriptions
    # verbatim, and a stray backslash in one of them is a replacement-string
    # escape to re.sub (`\U...` raises, `\1` silently expands to a group).
    content = (
        content[:start]
        + f"{BEGIN_TABLE_MARKER}\n{markdown_table}\n{END_TABLE_MARKER}"
        + content[end + len(END_TABLE_MARKER):]
    )

    with open(README_FILE, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Updated {README_FILE}")


# ---------------------------------------------------------------------------
# Owner country enrichment (one-time per owner; NULL = not yet fetched)
# ---------------------------------------------------------------------------

_COUNTRY_OVERRIDES: Dict[str, Optional[str]] = {
    "uk": "GB", "u.k.": "GB", "u.k": "GB", "great britain": "GB",
    "england": "GB", "scotland": "GB", "wales": "GB", "northern ireland": "GB",
    "usa": "US", "u.s.a.": "US", "u.s.": "US", "america": "US",
    "russia": "RU",
    "south korea": "KR", "korea": "KR",
    "taiwan": "TW", "republic of china": "TW",
    "hong kong": "HK",
    "iran": "IR",
    "vietnam": "VN",
    "czechia": "CZ", "czech republic": "CZ",
    "moldova": "MD",
    "earth": None, "planet earth": None, "remote": None, "worldwide": None,
    "internet": None, "the internet": None, "everywhere": None,
    "world": None, "global": None, "online": None,
}

_US_STATES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
    "DC", "PR",
}


def _location_to_country(location: str) -> Optional[str]:
    if not location or not location.strip():
        return None
    location = location.strip()
    loc_lower = location.lower()
    if loc_lower in _COUNTRY_OVERRIDES:
        return _COUNTRY_OVERRIDES[loc_lower]
    if _pycountry is None:
        return None
    parts = [p.strip() for p in location.split(",")]
    if len(parts) == 1:
        token = parts[0]
        if len(token) == 2:
            if token.upper() in _US_STATES:
                return None
            c = _pycountry.countries.get(alpha_2=token.upper())
            return c.alpha_2 if c else None
        try:
            matches = _pycountry.countries.search_fuzzy(token)
            return matches[0].alpha_2 if matches else None
        except LookupError:
            return None
    for part in reversed(parts):
        part = part.strip()
        if not part or len(part) <= 2:
            continue
        override = _COUNTRY_OVERRIDES.get(part.lower())
        if part.lower() in _COUNTRY_OVERRIDES:
            return override
        try:
            matches = _pycountry.countries.search_fuzzy(part)
            if matches:
                return matches[0].alpha_2
        except LookupError:
            pass
    return None


def owner_country_pass(
    db: TursoClient, session: requests.Session, *, limit: int = 100, budget: int = 120
) -> None:
    owners = db.query("""
        SELECT owner, MAX(owner_type) FROM repos WHERE owner_country IS NULL
        GROUP BY owner ORDER BY owner LIMIT ?
    """, [limit])
    deadline = time.monotonic() + budget
    updates = []
    for owner, owner_type in owners:
        if time.monotonic() >= deadline:
            break
        endpoint = "orgs" if owner_type == "Organization" else "users"
        try:
            url = f"https://api.github.com/{endpoint}/{owner}"
            response = session.get(url, timeout=15)
            if github_public.refuses_token(response):
                response = github_public.get(url)
                if response.status_code == 403:
                    continue
            if response.status_code in (403, 429):
                print("Stopping owner country lookup: GitHub limit reached")
                break
            if response.status_code == 404:
                country = ""
            elif response.ok:
                country = _location_to_country((response.json().get("location") or "").strip())
            else:
                continue
            updates.append((
                "UPDATE repos SET owner_country = ? WHERE owner = ? AND owner_country IS NULL",
                [country or "", owner],
            ))
        except (requests.RequestException, ValueError, github_public.PublicLimitReached) as exc:
            print(f"Owner country lookup failed for {owner}: {exc}")
        if len(updates) >= 25:
            db.executemany(updates)
            updates = []
        time.sleep(0.1)
    if updates:
        db.executemany(updates)


def invalidate_website_cache() -> None:
    """Optional, bounded callback. Cache expiry remains the fallback on failure."""
    url = os.getenv("WEB_REVALIDATE_URL")
    secret = os.getenv("WEB_REVALIDATE_SECRET")
    if not url or not secret:
        print("Website cache callback not configured; timed expiry remains active")
        return
    if not url.startswith("https://"):
        print("Warning: website cache callback requires HTTPS; using timed expiry")
        return
    try:
        response = requests.post(url, headers={"Authorization": f"Bearer {secret}"}, timeout=15, allow_redirects=False)
        response.raise_for_status()
        body = response.json()
        if response.status_code != 200 or not isinstance(body, dict) or body.get("revalidated") is not True:
            raise ValueError("Unexpected cache callback response")
        print("Website cache invalidated")
    except (requests.RequestException, ValueError):
        # Do not log the request/response: they may contain credentials.
        print("Warning: website cache callback failed; using timed expiry")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    start = time.time()
    token = get_token()
    session = make_session(token)

    turso_url = os.getenv("TURSO_DATABASE_URL")
    turso_token = os.getenv("TURSO_AUTH_TOKEN")
    if not (turso_url and turso_token):
        sys.exit("Error: set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN — "
                 "Turso is the source of truth for the tracked repo list.")
    db = TursoClient(turso_url, turso_token)

    taxonomy = load_taxonomy()

    # Turso is the single source of truth: fold in newly auto-accepted candidates,
    # then read the tracked list (incl. platforms/backends) from the repos table.
    promote_accepted_candidates(db)
    backfill_missing_categories(db, taxonomy)
    entries = load_repo_entries(db)

    print(f"Fetching {len(entries)} repos in batches of {BATCH_SIZE} "
          f"({-(-len(entries) // BATCH_SIZE)} GraphQL requests)...")

    df = fetch_all(session, entries, taxonomy)

    if len(df) / len(entries) < 0.99:
        raise RuntimeError("Repository coverage below 99%; skipping publication")
    df = reconcile_repository_names(db, df)
    contributor_counts = load_contributor_counts(db)

    write_snapshots_to_db(db, df, contributor_counts)
    refresh_denormalized_columns(db)
    record_stats_updated_at(db)
    invalidate_website_cache()
    owner_country_pass(db, session)

    # Skip CSV in CI — it's gitignored and not useful in the action runner
    if not os.getenv("CI"):
        write_csv(df)

    # README update: weekly in CI (controlled by UPDATE_README env var),
    # always when running locally
    if not os.getenv("CI") or os.getenv("UPDATE_README"):
        visible = attach_growth_metrics(db, df)
        update_readme(build_markdown_table(visible), len(visible))
    else:
        print("Skipping README update (daily CI run)")

    mins, secs = divmod(time.time() - start, 60)
    print(f"\nDone: {len(df)} repos in {int(mins)}m {int(secs)}s")


if __name__ == "__main__":
    main()
