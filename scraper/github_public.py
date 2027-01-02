"""Read public repos whose organisation refuses our GitHub token.

Some organisations refuse a token because of its lifetime or their sign-in rules.
Their public repos are still readable without one, within 60 requests an hour.
"""

import re
from typing import Optional

import requests

API = "https://api.github.com"


class PublicLimitReached(RuntimeError):
    """GitHub allows no more requests without a token for now."""


_limit_reached = False  # Lasts until the process ends, so no later read hits the same limit.


def refuses_token(resp: requests.Response) -> bool:
    """True when an organisation's rules refused the token, not a rate limit."""
    if resp.status_code != 403:
        return False
    if "X-GitHub-SSO" in resp.headers:
        return True
    text = (resp.text or "").lower()
    return "organization" in text and "rate limit" not in text


def get(url: str, **kwargs) -> requests.Response:
    """GET without a token, ignoring any login saved in ~/.netrc."""
    global _limit_reached
    if _limit_reached:
        raise PublicLimitReached("already at the limit without a token")
    with requests.Session() as session:
        session.trust_env = False
        resp = session.get(url, timeout=30, **kwargs)
    if resp.status_code == 429 or resp.status_code == 403 and (
        "Retry-After" in resp.headers
        or resp.headers.get("X-RateLimit-Remaining") == "0"
        or "rate limit" in (resp.text or "").lower()
    ):
        _limit_reached = True
        raise PublicLimitReached(f"HTTP {resp.status_code} without a token")
    return resp


def last_page(resp: requests.Response) -> Optional[int]:
    """The number of items, from the last page link of a one-item page."""
    match = re.search(r'[?&]page=(\d+)>;\s*rel="last"', resp.headers.get("Link", ""))
    return int(match.group(1)) if match else None


def _read(url: str, **kwargs) -> requests.Response:
    resp = get(url, **kwargs)
    resp.raise_for_status()
    return resp


def fetch_repo(full_name: str) -> Optional[dict]:
    """The fields of update_stats.REPO_FIELDS, or None when any could not be read."""
    try:
        data = _read(f"{API}/repos/{full_name}").json()
        full_name = data["full_name"]  # Search doesn't follow renames.
        # The repo endpoint counts pull requests as issues, so count issues by search.
        found = _read(f"{API}/search/issues", params={
            "q": f"repo:{full_name} is:issue is:open", "per_page": 1,
        }).json()
        releases = _read(f"{API}/repos/{full_name}/releases", params={"per_page": 1})
        if found.get("incomplete_results"):
            return None
        return {
            "nameWithOwner": full_name,
            "owner": {"__typename": data["owner"]["type"]},
            "createdAt": data["created_at"],
            "description": data["description"],
            "stargazerCount": data["stargazers_count"],
            "forkCount": data["forks_count"],
            "pushedAt": data["pushed_at"],
            "primaryLanguage": {"name": data["language"]} if data["language"] else None,
            "licenseInfo": {"name": data["license"]["name"]} if data["license"] else None,
            "openIssues": {"totalCount": found["total_count"]},
            "watchers": {"totalCount": data["subscribers_count"]},
            "releases": {"totalCount": last_page(releases) or len(releases.json())},
        }
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        print(f"  {full_name}: could not be read without a token: {exc}")
        return None
