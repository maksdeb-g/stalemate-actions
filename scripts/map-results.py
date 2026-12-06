#!/usr/bin/env python3
"""Map a StaleMate evidence report to stable GitHub Actions outputs."""
from __future__ import annotations
import json
import os
import secrets
from pathlib import Path

def fail(message: str) -> None:
    print(f"::error::{message}")
    raise SystemExit(1)

def main() -> int:
    report_path = Path(os.environ.get("REPORT_JSON_PATH", ""))
    output_path = os.environ.get("GITHUB_OUTPUT")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    fail_on = os.environ.get("FAIL_ON", "never").strip().lower()
    if fail_on not in {"never", "stale", "review"}:
        fail(f"Invalid fail-on policy: {fail_on!r}.")
    if not report_path.is_file():
        fail(f"Evidence report does not exist: {report_path}")
    if not output_path:
        fail("GITHUB_OUTPUT is unavailable.")
    if not summary_path:
        fail("GITHUB_STEP_SUMMARY is unavailable.")
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"Could not read StaleMate evidence report: {exc}")
    if not isinstance(report, dict) or report.get("schema_version") != 1:
        fail("Unsupported or invalid StaleMate evidence report schema.")
    summary, decisions = report.get("summary"), report.get("decisions")
    if not isinstance(summary, dict) or not isinstance(decisions, list):
        fail("Evidence report must contain a summary object and decisions list.")
    counts = {"stale": 0, "review": 0, "not_stale": 0}
    for index, decision in enumerate(decisions):
        if not isinstance(decision, dict):
            fail(f"Invalid decision entry at index {index}.")
        classification = decision.get("classification")
        if classification not in counts:
            fail(f"Unknown classification in decision entry {index}: {classification!r}.")
        counts[classification] += 1
    expected = {
        "section_count": len(decisions),
        "stale_count": counts["stale"],
        "review_count": counts["review"],
        "not_stale_count": counts["not_stale"],
        "candidate_count": counts["stale"] + counts["review"],
    }
    for key, value in expected.items():
        if summary.get(key) != value:
            fail(f"Inconsistent report summary: {key} should be {value}.")
    result = "findings" if expected["candidate_count"] else "completed"
    policy_failed = (fail_on == "stale" and counts["stale"] > 0) or (
        fail_on == "review" and expected["candidate_count"] > 0
    )
    report_json = json.dumps(report, ensure_ascii=False, separators=(",", ":"))
    delimiter = "STALEMATE_" + secrets.token_hex(16)
    while delimiter in report_json:
        delimiter = "STALEMATE_" + secrets.token_hex(16)
    with open(output_path, "a", encoding="utf-8") as output:
        output.write(f"result={result}\n")
        output.write(f"stale-count={counts['stale']}\n")
        output.write(f"review-count={counts['review']}\n")
        output.write(f"finding-count={expected['candidate_count']}\n")
        output.write(f"policy-failed={str(policy_failed).lower()}\n")
        output.write(f"report-json<<{delimiter}\n{report_json}\n{delimiter}\n")
    lines = [
        "## StaleMate documentation analysis", "",
        f"- **Result:** {result}",
        f"- **Sections analyzed:** {expected['section_count']}",
        f"- **Stale:** {counts['stale']}",
        f"- **Review:** {counts['review']}",
        f"- **Not stale:** {counts['not_stale']}",
        f"- **Fail-on policy:** `{fail_on}`",
        f"- **Policy outcome:** {'will fail this job' if policy_failed else 'pass'}", "",
    ]
    candidates = [item for item in decisions if item["classification"] in {"stale", "review"}]
    if not candidates:
        lines.append("No stale sections or review candidates were identified.")
    else:
        lines.extend(["| Classification | Documentation section | Explanation |", "|---|---|---|"])
        for item in candidates:
            section = str(item.get("section_id", "Unknown section")).replace("|", "\\|").replace("\n", " ")
            explanation = str(item.get("explanation", "")).replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {item['classification']} | {section} | {explanation} |")
    with open(summary_path, "a", encoding="utf-8") as summary_file:
        summary_file.write("\n".join(lines) + "\n")
    print(f"StaleMate outputs: result={result}, stale={counts['stale']}, review={counts['review']}, findings={expected['candidate_count']}, policy_failed={str(policy_failed).lower()}")
    print(f"Full evidence report: {report_path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
