from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "prepare-snapshots.sh"


class SnapshotPreparationTests(unittest.TestCase):
    def test_exports_exact_base_and_head_without_touching_workspace(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
            (repo / "docs").mkdir()
            (repo / "docs" / "guide.md").write_text("# Guide\n\n## Before\n", encoding="utf-8")
            (repo / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)
            base = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            (repo / "docs" / "guide.md").write_text("# Guide\n\n## After\n", encoding="utf-8")
            (repo / "app.py").write_text("VALUE = 2\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "head"], check=True)
            head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            workspace_before = (repo / "app.py").read_text(encoding="utf-8")
            output = Path(temp) / "github-output"
            env = os.environ | {
                "BASE_SHA": base, "HEAD_SHA": head, "DOCS_PATH": "docs",
                "GITHUB_OUTPUT": str(output), "RUNNER_TEMP": temp,
            }
            subprocess.run(["bash", str(SCRIPT)], cwd=repo, env=env, check=True, capture_output=True, text=True)
            values = dict(line.split("=", 1) for line in output.read_text().splitlines())
            self.assertEqual((Path(values["before-path"]) / "app.py").read_text(), "VALUE = 1\n")
            self.assertEqual((Path(values["after-path"]) / "app.py").read_text(), "VALUE = 2\n")
            self.assertTrue((Path(values["docs-path"]) / "guide.md").is_file())
            self.assertEqual((repo / "app.py").read_text(), workspace_before)
            self.assertNotIn(".git", [p.name for p in Path(values["before-path"]).iterdir()])


if __name__ == "__main__":
    unittest.main()
