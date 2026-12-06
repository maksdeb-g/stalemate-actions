from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPPER = ROOT / "scripts" / "map-results.py"
FIXTURES = ROOT / "tests" / "fixtures"


class ResultMappingTests(unittest.TestCase):
    def run_mapper(self, fixture: str, fail_on: str = "never"):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output.txt"
            summary = Path(directory) / "summary.md"
            env = os.environ | {
                "REPORT_JSON_PATH": str(FIXTURES / fixture),
                "GITHUB_OUTPUT": str(output),
                "GITHUB_STEP_SUMMARY": str(summary),
                "FAIL_ON": fail_on,
            }
            result = subprocess.run([sys.executable, str(MAPPER)], env=env, text=True, capture_output=True)
            return result, output.read_text() if output.exists() else "", summary.read_text() if summary.exists() else ""

    def test_empty_findings_pass_all_policies(self):
        for policy in ("never", "stale", "review"):
            with self.subTest(policy=policy):
                result, output, summary = self.run_mapper("empty-report.json", policy)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("result=completed", output)
                self.assertIn("policy-failed=false", output)
                self.assertIn(f"Fail-on policy:** `{policy}`", summary)

    def test_findings_never_policy_passes(self):
        result, output, _ = self.run_mapper("findings-report.json", "never")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("policy-failed=false", output)

    def test_stale_policy_fails_when_stale_exists(self):
        result, output, summary = self.run_mapper("findings-report.json", "stale")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("stale-count=1", output)
        self.assertIn("policy-failed=true", output)
        self.assertIn("will fail this job", summary)

    def test_review_policy_fails_for_review_or_stale(self):
        result, output, _ = self.run_mapper("findings-report.json", "review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("policy-failed=true", output)

    def test_invalid_policy_fails(self):
        result, _, _ = self.run_mapper("findings-report.json", "invalid")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid fail-on policy", result.stdout)

    def test_inconsistent_report_fails(self):
        result, _, _ = self.run_mapper("invalid-report.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Inconsistent report summary", result.stdout)


if __name__ == "__main__":
    unittest.main()
