#!/usr/bin/env bash
set -Eeuo pipefail

fail() {
  echo "::error::$1"
  exit 1
}

command -v git >/dev/null 2>&1 || fail "Git is required to resolve pull request revisions."
command -v python3 >/dev/null 2>&1 || fail "Python 3 is required to read the GitHub event payload."

if [[ -z "${GITHUB_EVENT_PATH:-}" || ! -f "${GITHUB_EVENT_PATH}" ]]; then
  fail "GitHub event payload is unavailable. Run StaleMate from a pull_request workflow."
fi

EVENT_VALUES="$(python3 - "${GITHUB_EVENT_PATH}" <<'PY'
import json
import re
import sys

try:
    with open(sys.argv[1], encoding="utf-8") as event_file:
        event = json.load(event_file)
    pull_request = event["pull_request"]
    base = pull_request["base"]
    head = pull_request["head"]
    number = event.get("number") or pull_request.get("number")
    base_sha = base["sha"]
    head_sha = head["sha"]
    base_ref = base["ref"]
    if not isinstance(number, int) or number <= 0:
        raise ValueError("missing or invalid pull request number")
    for label, sha in (("base", base_sha), ("head", head_sha)):
        if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", sha):
            raise ValueError(f"invalid {label} commit SHA")
    if not isinstance(base_ref, str) or not base_ref:
        raise ValueError("missing base branch name")
except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
    print(f"Cannot read pull request revisions from the event payload: {exc}", file=sys.stderr)
    sys.exit(1)

print(base_sha)
print(head_sha)
print(number)
print(base_ref)
PY
)" || fail "Could not parse pull request revision information."

mapfile -t EVENT_LINES <<< "${EVENT_VALUES}"
if [[ "${#EVENT_LINES[@]}" -ne 4 ]]; then
  fail "The pull request event did not provide all required revision fields."
fi

BASE_SHA="${EVENT_LINES[0]}"
HEAD_SHA="${EVENT_LINES[1]}"
PR_NUMBER="${EVENT_LINES[2]}"
BASE_REF="${EVENT_LINES[3]}"

if ! git rev-parse --show-toplevel >/dev/null 2>&1; then
  fail "The workspace is not a Git repository. Add actions/checkout before StaleMate."
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  fail "The checked-out repository has no 'origin' remote."
fi

# Fetch the exact target commit and the PR head through GitHub's read-only
# pull-request ref. This works for fork PRs without accessing the fork directly.
if ! git cat-file -e "${BASE_SHA}^{commit}" 2>/dev/null; then
  git fetch --no-tags --depth=1 origin "${BASE_SHA}" ||
    fail "Unable to fetch pull request base commit ${BASE_SHA}. Ensure checkout has repository read access."
fi

PR_REF="refs/pull/${PR_NUMBER}/head"
FETCHED_PR_REF="refs/remotes/origin/pull/${PR_NUMBER}/head"
git fetch --no-tags --depth=1 origin "+${PR_REF}:${FETCHED_PR_REF}" ||
  fail "Unable to fetch ${PR_REF}. Confirm this workflow is running for an open pull_request event."

FETCHED_HEAD_SHA="$(git rev-parse "${FETCHED_PR_REF}^{commit}")"
if [[ "${FETCHED_HEAD_SHA}" != "${HEAD_SHA}" ]]; then
  fail "The fetched pull request head (${FETCHED_HEAD_SHA}) does not match the event SHA (${HEAD_SHA}). The PR may have changed during this run; rerun the workflow."
fi

git cat-file -e "${BASE_SHA}^{commit}" 2>/dev/null ||
  fail "Pull request base commit ${BASE_SHA} is unavailable after fetching."
git cat-file -e "${HEAD_SHA}^{commit}" 2>/dev/null ||
  fail "Pull request head commit ${HEAD_SHA} is unavailable after fetching."

{
  echo "base-sha=${BASE_SHA}"
  echo "head-sha=${HEAD_SHA}"
  echo "base-ref=refs/commits/${BASE_SHA}"
  echo "head-ref=${FETCHED_PR_REF}"
} >> "${GITHUB_OUTPUT}"

echo "Resolved pull request #${PR_NUMBER} revisions."
echo "Base: ${BASE_SHA}"
echo "Head: ${HEAD_SHA}"
