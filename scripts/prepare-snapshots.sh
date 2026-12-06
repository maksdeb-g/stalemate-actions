#!/usr/bin/env bash
set -Eeuo pipefail

fail() {
  echo "::error::$1"
  exit 1
}

command -v git >/dev/null 2>&1 || fail "Git is required to prepare source snapshots."
command -v tar >/dev/null 2>&1 || fail "tar is required to extract source snapshots."

: "${BASE_SHA:?Resolved base SHA is required.}"
: "${HEAD_SHA:?Resolved head SHA is required.}"
: "${DOCS_PATH:?Configured documentation path is required.}"
: "${GITHUB_OUTPUT:?GitHub Actions output file is unavailable.}"

for label in BASE_SHA HEAD_SHA; do
  value="${!label}"
  [[ "${value}" =~ ^[0-9a-fA-F]{40}$ ]] || fail "${label} is not a valid commit SHA."
done

# Recheck path safety at the point where it is used, rather than trusting
# only the earlier input-validation step.
if [[ -z "${DOCS_PATH}" || "${DOCS_PATH}" = /* || "${DOCS_PATH}" == ".." || "${DOCS_PATH}" == ../* || "${DOCS_PATH}" == */../* || "${DOCS_PATH}" == */.. ]]; then
  fail "docs-path must be a non-empty repository-relative path without parent-directory traversal."
fi

git rev-parse --show-toplevel >/dev/null 2>&1 ||
  fail "The workspace is not a Git repository. Add actions/checkout before StaleMate."

git cat-file -e "${BASE_SHA}^{commit}" 2>/dev/null ||
  fail "Base commit ${BASE_SHA} is unavailable. Run revision resolution first."
git cat-file -e "${HEAD_SHA}^{commit}" 2>/dev/null ||
  fail "Head commit ${HEAD_SHA} is unavailable. Run revision resolution first."

TEMP_PARENT="${RUNNER_TEMP:-${TMPDIR:-/tmp}}"
mkdir -p "${TEMP_PARENT}"
SNAPSHOT_ROOT="$(mktemp -d "${TEMP_PARENT%/}/stalemate-snapshots.XXXXXX")"
chmod 700 "${SNAPSHOT_ROOT}"

cleanup_on_error() {
  status=$?
  if [[ "${status}" -ne 0 ]]; then
    rm -rf -- "${SNAPSHOT_ROOT}"
  fi
  exit "${status}"
}
trap cleanup_on_error EXIT

BEFORE_PATH="${SNAPSHOT_ROOT}/before"
AFTER_PATH="${SNAPSHOT_ROOT}/after"
mkdir -p "${BEFORE_PATH}" "${AFTER_PATH}"

# git archive exports only tracked files at each exact commit. It does not
# check out either revision into, or otherwise modify, the consumer workspace.
git archive --format=tar "${BASE_SHA}" | tar -xf - -C "${BEFORE_PATH}" ||
  fail "Could not create the base source snapshot."
git archive --format=tar "${HEAD_SHA}" | tar -xf - -C "${AFTER_PATH}" ||
  fail "Could not create the head source snapshot."

DOCS_ABSOLUTE="${AFTER_PATH}/${DOCS_PATH}"
if [[ ! -d "${DOCS_ABSOLUTE}" ]]; then
  fail "Documentation directory '${DOCS_PATH}' does not exist in the pull request head revision."
fi
if ! find "${DOCS_ABSOLUTE}" -type f -name '*.md' -print -quit | grep -q .; then
  fail "No Markdown (.md) files were found in head snapshot at '${DOCS_PATH}'."
fi

{
  echo "snapshot-root=${SNAPSHOT_ROOT}"
  echo "before-path=${BEFORE_PATH}"
  echo "after-path=${AFTER_PATH}"
  echo "docs-path=${DOCS_ABSOLUTE}"
} >> "${GITHUB_OUTPUT}"

trap - EXIT
echo "Prepared isolated base and head snapshots."
echo "Base snapshot: ${BEFORE_PATH}"
echo "Head snapshot: ${AFTER_PATH}"
echo "Documentation: ${DOCS_ABSOLUTE}"
echo "Snapshot root is retained for subsequent analysis steps and must be removed by the final cleanup step."
