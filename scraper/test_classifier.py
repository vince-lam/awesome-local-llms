import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scraper import classifier
from scraper.classifier import Taxonomy, build_system_prompt, normalise_result


class FetchReadmeTest(unittest.TestCase):
    def fetch(self, *responses, anonymous=None):
        """The README, the seconds slept, and the calls made without a token."""
        made = [SimpleNamespace(status_code=code, headers=headers, ok=code < 400, text=text)
                for code, headers, text in responses]
        session = Mock(get=Mock(side_effect=made))
        public = SimpleNamespace(status_code=anonymous or 0, headers={}, ok=anonymous == 200, text="public")
        with patch.object(classifier.time, "sleep") as sleep, \
             patch.object(classifier.time, "time", return_value=1000), \
             patch.object(classifier.github_public, "get", return_value=public) as get, patch("builtins.print"):
            readme = classifier.fetch_readme(session, "acme/tool")
        return readme, [call.args[0] for call in sleep.call_args_list], get.call_args_list

    def test_a_repo_that_blocks_the_token_is_read_without_it(self):
        blocked = (403, {"X-GitHub-SSO": "required", "X-RateLimit-Remaining": "4000", "X-RateLimit-Reset": "4600"}, "")
        readme, slept, calls = self.fetch(blocked, anonymous=200)
        self.assertEqual((readme, slept, len(calls)), ("public", [], 1))
        for status in (403, 404):
            self.assertEqual(self.fetch(blocked, anonymous=status)[:2], (None, []))
        with patch.object(classifier.github_public, "_limit_reached", True):
            session = Mock(get=Mock(return_value=SimpleNamespace(status_code=403, headers=blocked[1], text="")))
            self.assertIsNone(classifier.fetch_readme(session, "acme/tool"))

    def test_waits_only_as_long_as_the_limit_needs(self):
        ok = (200, {}, "read")
        for headers, seconds in [
            ({"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "4600"}, 3605),
            ({"Retry-After": "30", "X-RateLimit-Remaining": "4000", "X-RateLimit-Reset": "4600"}, 30),
            ({"X-RateLimit-Remaining": "4000", "X-RateLimit-Reset": "4600"}, 60),
            ({"Retry-After": "Fri, 01 Jan 2027 12:00:00 GMT"}, 60),
        ]:
            with self.subTest(headers):
                self.assertEqual(self.fetch((403, headers, ""), ok), ("read", [seconds], []))


class AgentSkillsTaxonomyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data_dir = Path(__file__).parent / "data"
        categories = json.loads((data_dir / "categories.json").read_text())
        keywords = json.loads((data_dir / "keywords.json").read_text())
        cls.taxonomy = Taxonomy(categories, keywords)

    def test_agent_skills_is_an_ai_engineering_subcategory(self):
        self.assertEqual(
            self.taxonomy.sub_to_cat["agent-skills"],
            "ai-engineering",
        )

    def test_prompt_encodes_agent_skills_boundary_and_domain_distinction(self):
        prompt = build_system_prompt(self.taxonomy)

        self.assertIn("publishing installable Agent Skills", prompt)
        self.assertIn("Excludes tutorials and documentation", prompt)
        self.assertIn("link-only lists", prompt)
        self.assertIn("incidental skill support", prompt)
        self.assertIn("distinct from the Skill artifact kind", prompt)

    def test_agent_skills_can_coexist_with_other_subcategories(self):
        result = normalise_result(
            {
                "category_slug": "applications",
                "subcategory_slugs": ["coding", "agent-skills"],
                "keyword_slugs": [],
                "confidence": 1,
                "reason": "Publishes coding skills.",
            },
            self.taxonomy,
        )

        self.assertEqual(result["category"], "applications")
        self.assertEqual(result["subcategories"], ["coding", "agent-skills"])


if __name__ == "__main__":
    unittest.main()
