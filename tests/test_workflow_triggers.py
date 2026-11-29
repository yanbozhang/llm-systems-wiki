from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class WorkflowTriggerTests(unittest.TestCase):
    def test_source_discovery_has_only_an_explicit_manual_trigger(self):
        workflow = (ROOT / ".github/workflows/daily.yml").read_text()
        trigger = re.search(r"^on:\n((?:[ \t]+[^\n]*\n)+)", workflow, re.M)
        self.assertIsNotNone(trigger)
        events = re.findall(r"^  ([a-z_]+):", trigger.group(1), re.M)
        self.assertEqual(events, ["workflow_dispatch"])
        self.assertNotIn("cron:", workflow)
        self.assertIn("push origin HEAD:refs/heads/updates/candidates", workflow)

    def test_pages_and_pull_request_checks_remain_enabled(self):
        pages = (ROOT / ".github/workflows/pages.yml").read_text()
        checks = (ROOT / ".github/workflows/check.yml").read_text()
        self.assertRegex(pages, r"on:\s+push:\s+branches: \[main\]")
        self.assertIn("uses: ./.github/workflows/check.yml", pages)
        self.assertIn("pull_request:", checks)
        self.assertIn("workflow_call:", checks)


if __name__ == "__main__":
    unittest.main()
