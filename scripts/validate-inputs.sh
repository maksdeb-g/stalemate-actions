#!/usr/bin/env bash
set -Eeuo pipefail

fail() {
  echo "::error::$1"
  exit 1
}

# Keep the package selector explicit so workflow runs are reproducible.
if [[ ! "${INPUT_CORE_VERSION}" =~ ^[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$ ]]; then
  fail "Invalid core-version '${INPUT_CORE_VERSION}'. Provide an exact version such as 0.1.1."
fi

if [[ -z "${INPUT_DOCS_PATH}" ]]; then
  fail "docs-path must not be empty."
fi

# The documentation directory is resolved from the checked-out repository root.
if [[ "${INPUT_DOCS_PATH}" = /* || "${INPUT_DOCS_PATH}" == ".." || "${INPUT_DOCS_PATH}" == ../* || "${INPUT_DOCS_PATH}" == */../* || "${INPUT_DOCS_PATH}" == */.. ]]; then
  fail "docs-path must be a repository-relative path without parent-directory traversal."
fi

if [[ ! -d "${INPUT_DOCS_PATH}" ]]; then
  fail "Documentation directory '${INPUT_DOCS_PATH}' does not exist. Check docs-path."
fi

if ! find "${INPUT_DOCS_PATH}" -type f -name '*.md' -print -quit | grep -q .; then
  fail "No Markdown (.md) files were found under '${INPUT_DOCS_PATH}'."
fi

if ! grep -R -E -q '^##[[:space:]]+' --include='*.md' "${INPUT_DOCS_PATH}"; then
  fail "No level-two Markdown headings (##) were found under '${INPUT_DOCS_PATH}'."
fi

if [[ ! "${INPUT_THRESHOLD}" =~ ^([0-9]+([.][0-9]*)?|[.][0-9]+)$ ]]; then
  fail "Invalid threshold '${INPUT_THRESHOLD}'. Provide a number from 0.0 through 1.0."
fi

if ! awk -v value="${INPUT_THRESHOLD}" 'BEGIN { exit !(value >= 0 && value <= 1) }'; then
  fail "threshold must be between 0.0 and 1.0 inclusive."
fi

case "${INPUT_FAIL_ON}" in
  never|stale|review) ;;
  *) fail "Invalid fail-on '${INPUT_FAIL_ON}'. Accepted values: never, stale, review." ;;
esac

case "${INPUT_COMMENT}" in
  true|false) ;;
  *) fail "Invalid comment '${INPUT_COMMENT}'. Use true or false." ;;
esac

echo "StaleMate configuration is valid."
echo "core-version=${INPUT_CORE_VERSION}"
echo "docs-path=${INPUT_DOCS_PATH}"
echo "threshold=${INPUT_THRESHOLD}"
echo "fail-on=${INPUT_FAIL_ON}"
echo "comment=${INPUT_COMMENT}"

# Public result outputs are populated by the analysis step in a later ticket.
{
  echo "result="
  echo "stale-count="
  echo "review-count="
  echo "report-path="
  echo "report-json="
} >> "${GITHUB_OUTPUT}"
