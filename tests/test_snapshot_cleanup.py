from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "cleanup-snapshots.sh"


class SnapshotCleanupTests(unittest.TestCase):
    def test_removes_snapshot_root_under_runner_temp(self):
        with tempfile.TemporaryDirectory() as temp:
            snapshot = Path(temp) / "stalemate-snapshots.test"
            snapshot.mkdir()
            (snapshot / "before").mkdir()
            env = os.environ | {"RUNNER_TEMP": temp, "SNAPSHOT_ROOT": str(snapshot)}
            result = subprocess.run(["bash", str(SCRIPT)], env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(snapshot.exists())

    def test_no_snapshot_is_a_noop(self):
        with tempfile.TemporaryDirectory() as temp:
            env = os.environ | {"RUNNER_TEMP": temp, "SNAPSHOT_ROOT": ""}
            result = subprocess.run(["bash", str(SCRIPT)], env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_refuses_path_outside_runner_temp(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "keep-me"
            target.mkdir()
            env = os.environ | {"RUNNER_TEMP": temp, "SNAPSHOT_ROOT": str(target)}
            result = subprocess.run(["bash", str(SCRIPT)], env=env, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(target.is_dir())


if __name__ == "__main__":
    unittest.main()
