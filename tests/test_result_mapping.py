from __future__ import annotations

import json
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
    def run_mapper(self, fixture: str):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output.txt"
            summary = Path(directory) / "summary.md"
            env = os.environ | {
                "REPORT_JSON_PATH": str(FIXTURES / fixture),
                "GITHUB_OUTPUT": str(output),
                "GITHUB_STEP_SUMMARY": str(summary),
            }
            result = subprocess.run([sys.executable, str(MAPPER)], env=env, text=True, capture_output=True)
            return result, output.read_text() if output.exists() else "", summary.read_text() if summary.exists() else ""

    def test_empty_findings(self):
        result, output, summary = self.run_mapper("empty-report.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("result=completed", output)
        self.assertIn("stale-count=0", output)
        self.assertIn("finding-count=0", output)
        self.assertIn("No stale sections", summary)

    def test_findings(self):
        result, output, summary = self.run_mapper("findings-report.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("result=findings", output)
        self.assertIn("stale-count=1", output)
        self.assertIn("review-count=1", output)
        self.assertIn("finding-count=2", output)
        self.assertIn("api.md::calculate_total", summary)

    def test_inconsistent_report_fails(self):
        result, _, _ = self.run_mapper("invalid-report.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Inconsistent report summary", result.stdout)


if __name__ == "__main__":
    unittest.main()
