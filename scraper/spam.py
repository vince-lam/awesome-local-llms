"""
Pre-classifier spam signals for discovered repos.

Fake-star campaigns publish many plausible-looking repos, so the classifier
accepts them with high confidence. spam_signals() uses only GitHub metadata that
the search API already returns. readme_signals() runs in classify.py, which fetches
READMEs anyway. A match is suspicion, not proof: the repo is held and rechecked
later instead of rejected.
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

# Copies of real products from one network of accounts say this.
COPY_DESCRIPTION = "adapted from a trending project"

# Headings, links and badges that fake-repo generators leave in their READMEs. None
# matched an honest repo among 23,700 READMEs in January 2027.
README_TEMPLATES = {
    "numbered section links": re.compile(r"\(#readme-section-\d"),
    "Windows reference page": re.compile(r"badge/Type-Reference|reference page banner", re.I),
    "tutorial docs link": re.compile(r"Essential Tutorial Docs|t\.me/DHSpojia", re.I),
}
# An icon heading over a button that leads to the repo's own web page.
POWERSHELL_BUTTON = re.compile(
    r"^### [^\w\s]{1,4} PowerShell (Setup|Install|Installer|Command|Quick Install)( Button)?\s*$",
    re.I | re.M)


def readme_signals(full_name: str, readme: str | None) -> list[str]:
    """Reasons to distrust a repo from the start of its README; empty when none apply."""
    text = readme or ""
    signals = [f"fake-repo README: {name}" for name, pattern in README_TEMPLATES.items()
               if pattern.search(text)]
    owner = full_name.split("/")[0].lower()
    if POWERSHELL_BUTTON.search(text) and f"//{owner}.github.io/" in text.lower():
        signals.append("fake-repo README: PowerShell install button")
    # An installer to run and a script to paste, both from this repo's own releases.
    files = re.findall(
        rf"github\.com/{re.escape(full_name)}/releases/download/[^\s)\"]{{1,80}}", text, re.I)
    if (any(file.lower().endswith(".msi") for file in files)
            and any(file.lower().endswith("install.ps1") for file in files)):
        signals.append("README pushes a Windows installer and script")
    return signals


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


def spam_signals(repo: dict, owners: dict[str, set[str]], today: date,
                 fake_owners: frozenset[str] = frozenset()) -> list[str]:
    """Reasons to distrust a repo; empty when none apply."""
    signals = []
    if repo["repo"].split("/")[0].lower() in fake_owners:
        signals.append("owner has another repo hidden as fake")
    if COPY_DESCRIPTION in (repo["description"] or "").lower():
        signals.append(f"described as {COPY_DESCRIPTION}")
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
