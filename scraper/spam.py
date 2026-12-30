"""
Pre-classifier spam signals for discovered repos.

Fake-star campaigns publish many plausible-looking repos, so the classifier
accepts them with high confidence. These checks use only GitHub metadata that the
search API already returns. A match is suspicion, not proof: discover.py holds the
repo and rechecks it later instead of rejecting it.
"""

import re
from datetime import date

HOLD_DAYS = 14

# Real young repos rarely reach 100 stars without a single fork; bought stars do.
NO_FORK_MIN_STARS = 100
NO_FORK_MAX_AGE_DAYS = 60

# Clone campaigns reuse one description across many accounts. Short descriptions
# ("Agent skills") collide honestly. Older repos may be the original being copied.
# Rejected and deleted copies still count, so a known campaign stays recognisable.
CLONE_MIN_DESCRIPTION = 40
CLONE_MIN_OWNERS = 3
CLONE_MAX_AGE_DAYS = 365

# Impersonators tag the repo with search phrases built from its own name:
# "weaviate-tutorial", "weaviate-windows-11", "weaviate-review".
SEO_WORDS = {
    "alternative", "basics", "beginner", "beginners", "comparison", "desktop",
    "features", "install", "installation", "pc", "portable", "premium", "pricing",
    "release", "requirements", "review", "setup", "tips", "tutorial", "ultimate",
    "windows",
}
SEO_MIN_TOPICS = 2


def clone_key(description: str | None) -> str | None:
    """Comparable description, or None when too short to be evidence."""
    text = " ".join((description or "").split()).lower()
    return text if len(text) >= CLONE_MIN_DESCRIPTION else None


def owners_by_description(repos) -> dict[str, set[str]]:
    """Map each comparable description to its owners, from (full_name, description)."""
    owners: dict[str, set[str]] = {}
    for full_name, description in repos:
        key = clone_key(description)
        if key:
            owners.setdefault(key, set()).add(full_name.split("/")[0].lower())
    return owners


def spam_signals(repo: dict, owners: dict[str, set[str]], today: date) -> list[str]:
    """Reasons to distrust a repo; empty when none apply."""
    signals = []
    age = (today - date.fromisoformat(repo["created_at"][:10])).days

    if (repo["forks"] == 0 and repo["stars"] >= NO_FORK_MIN_STARS
            and age <= NO_FORK_MAX_AGE_DAYS):
        signals.append(f"{repo['stars']} stars, no forks, {age} days old")

    # Include this repo: its live description may be newer than the stored one.
    owner = repo["repo"].split("/")[0].lower()
    same = len(owners.get(clone_key(repo["description"]) or "", set()) | {owner})
    if same >= CLONE_MIN_OWNERS and age <= CLONE_MAX_AGE_DAYS:
        signals.append(f"description shared by {same} owners")

    # Topics allow only letters, digits and hyphens, so "llama.cpp" is "llama-cpp".
    prefix = re.sub(r"[^a-z0-9]+", "-", repo["repo"].split("/")[1].lower()).strip("-") + "-"
    seo = [t for t in repo["topics"]
           if t.startswith(prefix) and SEO_WORDS & set(t[len(prefix):].split("-"))]
    if len(seo) >= SEO_MIN_TOPICS:
        signals.append(f"search-bait topics: {', '.join(seo[:3])}")

    return signals
