#!/usr/bin/env python3
"""Validate required composite-action metadata and referenced local files."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTION = ROOT / "action.yml"

REQUIRED_INPUTS = {"core-version", "docs-path", "threshold", "fail-on", "comment"}
REQUIRED_OUTPUTS = {
    "result", "stale-count", "review-count", "finding-count",
    "report-path", "report-json", "base-sha", "head-sha",
}
REQUIRED_FILES = {
    "scripts/validate-inputs.sh",
    "scripts/resolve-pr-revisions.sh",
    "scripts/prepare-snapshots.sh",
    "scripts/run-core.sh",
    "scripts/map-results.py",
    "scripts/cleanup-snapshots.sh",
    "scripts/publish-pr-comment.js",
}

def fail(message: str) -> None:
    print(f"::error::{message}", file=sys.stderr)
    raise SystemExit(1)

def main() -> int:
    if not ACTION.is_file():
        fail("action.yml is missing from the repository root.")
    content = ACTION.read_text(encoding="utf-8")
    for section in ("inputs:", "outputs:", "runs:", "using: \"composite\""):
        if section not in content:
            fail(f"action.yml is missing required composite metadata: {section}")

    inputs_block = content.split("inputs:", 1)[1].split("outputs:", 1)[0]
    outputs_block = content.split("outputs:", 1)[1].split("runs:", 1)[0]
    declared_inputs = set(re.findall(r"^  ([a-z][a-z0-9-]+):$", inputs_block, re.M))
    declared_outputs = set(re.findall(r"^  ([a-z][a-z0-9-]+):$", outputs_block, re.M))
    missing_inputs = REQUIRED_INPUTS - declared_inputs
    missing_outputs = REQUIRED_OUTPUTS - declared_outputs
    if missing_inputs:
        fail(f"action.yml is missing inputs: {', '.join(sorted(missing_inputs))}")
    if missing_outputs:
        fail(f"action.yml is missing outputs: {', '.join(sorted(missing_outputs))}")

    missing_files = sorted(path for path in REQUIRED_FILES if not (ROOT / path).is_file())
    if missing_files:
        fail(f"Required Action implementation files are missing: {', '.join(missing_files)}")

    for path in REQUIRED_FILES:
        if (ROOT / path).stat().st_size == 0:
            fail(f"Required Action implementation file is empty: {path}")

    print("Action metadata declarations and required implementation files are valid.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
