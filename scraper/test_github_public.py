"""Public repos whose organisation refuses our token must not cost other repos their data."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scraper import daily_stats as daily
from scraper import github_public
from scraper import update_stats as stats

LIFETIME = ('{"message": "The \'acme\' organization forbids access via a fine-grained personal access '
            'tokens if the token\'s lifetime is greater than 90 days."}')
TAXONOMY = {"categories": {}, "subcategories": {}, "keywords": {}}


def reply(status=200, body=None, headers=None, text=""):
    return SimpleNamespace(status_code=status, ok=status < 400, headers=headers or {}, text=text,
                           json=lambda: body)


REFUSED = reply(403, headers={"X-RateLimit-Remaining": "4000"}, text=LIFETIME)


def public(url, **_):
    if url.endswith("/repos/acme/tool"):
        return reply(body={
            "full_name": "acme/tool", "owner": {"type": "Organization"}, "description": "A tool",
            "created_at": "2024-01-02T03:04:05Z", "pushed_at": "2026-12-01T00:00:00Z",
            "stargazers_count": 90, "forks_count": 8, "subscribers_count": 5, "open_issues_count": 99,
            "language": None, "license": None,
        })
    if url.endswith("/search/issues"):
        return reply(body={"total_count": 7, "incomplete_results": False})
    return reply(body=[{}], headers={"Link": '<https://api.github.com/x?per_page=1&page=12>; rel="last"'})


class RefusesTokenTest(unittest.TestCase):
    def test_tells_a_refusal_from_a_rate_limit(self):
        limit = '{"message": "You have exceeded a secondary rate limit for your organization."}'
        for response, expected in [
            (REFUSED, True),
            (reply(403, headers={"X-GitHub-SSO": "required"}), True),
            (reply(403, text=limit), False),
            (reply(403), False),
            (reply(429, text=LIFETIME), False),
        ]:
            self.assertEqual(github_public.refuses_token(response), expected)


class CollectTest(unittest.TestCase):
    def collect(self, get, entries=("a/one", "acme/tool", "a/gone")):
        manifest = {"date": "2027-01-02", "entries": [{"repo": name} for name in entries]}
        response = Mock(ok=True, status_code=200)
        response.json.return_value = {
            "data": {"r0": {"nameWithOwner": "a/one", "stargazerCount": 3}, "r1": None, "r2": None},
            "errors": [{"type": "FORBIDDEN", "path": ["r1"], "message": "forbids access"},
                       {"type": "NOT_FOUND", "path": ["r2"]}],
        }
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(daily, "shard_entries", return_value=manifest["entries"]), \
             patch.object(stats, "_post", return_value=response) as post, \
             patch.object(github_public, "get", side_effect=get), patch.object(daily.time, "sleep"):
            path = Path(directory) / "checkpoint.json"
            daily.collect(manifest, 0, None, path, None, TAXONOMY)
            self.assertEqual(post.call_count, 1)
            return daily.read_json(path)["results"]

    def test_a_refused_repo_is_read_without_the_token_beside_its_neighbours(self):
        results = self.collect(public)
        self.assertEqual(results["a/one"]["Stars"], 3)
        self.assertIsNone(results["a/gone"])
        row = results["acme/tool"]
        self.assertEqual(
            [row[key] for key in ("Stars", "Forks", "Issues", "Watchers", "Releases", "owner_type", "License")],
            [90, 8, 7, 5, 12, "Organization", "No license"],
        )

    def test_an_unreadable_repo_is_unresolved_and_not_reported_gone(self):
        for get in (lambda *_, **__: reply(403), Mock(side_effect=stats.requests.Timeout())):
            results = self.collect(get)
            self.assertNotIn("acme/tool", results)
            self.assertEqual(results["a/one"]["Stars"], 3)

    def test_reads_without_the_token_are_capped(self):
        with patch.object(github_public, "fetch_repo", return_value=None) as fetch:
            self.assertEqual(stats.fetch_refused([{"repo": f"a/{i}"} for i in range(40)], TAXONOMY), [])
        self.assertEqual(fetch.call_count, stats.MAX_PUBLIC_READS)


class ContributorCountTest(unittest.TestCase):
    def count(self, first, anonymous=None):
        with patch.object(github_public, "get", return_value=anonymous) as get:
            result = stats._fetch_one_contributor_count(Mock(get=Mock(return_value=first)), "acme/tool")
        return result[1], get.call_count

    def test_a_refused_repo_does_not_stop_the_refresh(self):
        pages = reply(body=[{}], headers={"Link": '<https://x?page=31>; rel="last"', "X-RateLimit-Remaining": "50"})
        self.assertEqual(self.count(REFUSED, pages), (31, 1))
        self.assertEqual(self.count(REFUSED, reply(403)), (None, 1))

    def test_a_real_limit_still_stops_it(self):
        with self.assertRaises(stats.GitHubRateLimited):
            self.count(reply(403, text="API rate limit exceeded"))


class OwnerCountryTest(unittest.TestCase):
    def test_a_refused_owner_is_read_without_the_token_and_the_rest_continue(self):
        db = Mock()
        db.query.return_value = [["acme", "Organization"], ["a", "User"]]
        session = Mock(get=Mock(side_effect=[REFUSED, reply(body={"location": "Japan"})]))
        for anonymous, expected in [(reply(body={"location": "France"}), ["FR", "JP"]), (reply(403), ["JP"])]:
            db.reset_mock()
            session.get.side_effect = [REFUSED, reply(body={"location": "Japan"})]
            with patch.object(github_public, "get", return_value=anonymous), patch.object(stats.time, "sleep"):
                stats.owner_country_pass(db, session)
            self.assertEqual([args[0] for _, args in db.executemany.call_args.args[0]], expected)


if __name__ == "__main__":
    unittest.main()
