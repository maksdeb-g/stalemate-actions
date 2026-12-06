from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


@unittest.skipUnless(os.environ.get("RUN_CORE_INTEGRATION") == "1", "enabled in CI after installing pinned StaleMate core")
class CoreBoundaryTests(unittest.TestCase):
    def test_real_cli_accepts_prepared_fixture_snapshots_and_writes_reports(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "reports"
            result = subprocess.run([
                "stalemate", "check",
                "--before", str(FIXTURES / "before"),
                "--after", str(FIXTURES / "after"),
                "--docs", str(FIXTURES / "docs"),
                "--threshold", "0.15",
                "--output-dir", str(output),
            ], text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((output / "evidence_report.json").is_file())
            self.assertTrue((output / "evidence_report.txt").is_file())


if __name__ == "__main__":
    unittest.main()
