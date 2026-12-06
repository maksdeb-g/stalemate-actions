#!/usr/bin/env bash
set -Eeuo pipefail

fail() {
  echo "::error::$1"
  exit 1
}

command -v python >/dev/null 2>&1 || fail "Python is required. The Action sets up Python 3.11 before this step."
: "${CORE_VERSION:?Selected core version is required.}"
: "${BEFORE_PATH:?Base snapshot path is required.}"
: "${AFTER_PATH:?Head snapshot path is required.}"
: "${DOCS_ABSOLUTE:?Documentation snapshot path is required.}"
: "${THRESHOLD:?TF-IDF threshold is required.}"
: "${SNAPSHOT_ROOT:?Snapshot root is required.}"
: "${GITHUB_OUTPUT:?GitHub Actions output file is unavailable.}"

if [[ ! "${CORE_VERSION}" =~ ^[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$ ]]; then
  fail "Invalid core version '${CORE_VERSION}'. Expected an exact version."
fi

for path in "${BEFORE_PATH}" "${AFTER_PATH}" "${DOCS_ABSOLUTE}"; do
  [[ -d "${path}" ]] || fail "Required snapshot directory does not exist: ${path}"
done

: "${RUNNER_TEMP:?Runner temporary directory is required.}"
REPORT_DIR="$(mktemp -d "${RUNNER_TEMP%/}/stalemate-reports.XXXXXX")"
chmod 700 "${REPORT_DIR}"
STDOUT_LOG="${REPORT_DIR}/core.stdout.log"
STDERR_LOG="${REPORT_DIR}/core.stderr.log"
REPORT_JSON="${REPORT_DIR}/evidence_report.json"
REPORT_TEXT="${REPORT_DIR}/evidence_report.txt"

CORE_REF="v${CORE_VERSION}"
CORE_REPOSITORY="git+https://github.com/maksdeb-g/StaleMate.git@${CORE_REF}"

echo "Installing stalemate-docs ${CORE_VERSION} from StaleMate tag ${CORE_REF}."
if ! python -m pip install --disable-pip-version-check "${CORE_REPOSITORY}"; then
  fail "Could not install stalemate-docs ${CORE_VERSION} from https://github.com/maksdeb-g/StaleMate. Confirm that tag ${CORE_REF} exists and is installable."
fi

# Capture the complete output before parsing it. Piping pip show to an early-exiting
# awk process can close stdout prematurely and make pip exit with a broken pipe.
PIP_SHOW_OUTPUT="$(python -m pip show stalemate-docs)" ||
  fail "Could not inspect the installed stalemate-docs package."
INSTALLED_VERSION="$(awk -F': ' '$1 == "Version" { print $2; exit }' <<< "${PIP_SHOW_OUTPUT}")"
[[ "${INSTALLED_VERSION}" == "${CORE_VERSION}" ]] ||
  fail "Installed stalemate-docs version '${INSTALLED_VERSION:-unknown}' does not match requested version '${CORE_VERSION}'."

echo "Installed stalemate-docs version: ${INSTALLED_VERSION}"
echo "Running StaleMate against the prepared snapshots."

set +e
stalemate check \
  --before "${BEFORE_PATH}" \
  --after "${AFTER_PATH}" \
  --docs "${DOCS_ABSOLUTE}" \
  --threshold "${THRESHOLD}" \
  --output-dir "${REPORT_DIR}" \
  >"${STDOUT_LOG}" 2>"${STDERR_LOG}"
CORE_STATUS=$?
set -e

if [[ -s "${STDOUT_LOG}" ]]; then
  cat "${STDOUT_LOG}"
fi
if [[ -s "${STDERR_LOG}" ]]; then
  cat "${STDERR_LOG}" >&2
fi

if [[ "${CORE_STATUS}" -ne 0 ]]; then
  echo "::error::StaleMate core execution failed with exit code ${CORE_STATUS}."
  exit "${CORE_STATUS}"
fi

[[ -s "${REPORT_JSON}" ]] ||
  fail "StaleMate completed without producing evidence_report.json."
[[ -s "${REPORT_TEXT}" ]] ||
  fail "StaleMate completed without producing evidence_report.txt."

{
  echo "installed-version=${INSTALLED_VERSION}"
  echo "report-path=${REPORT_JSON}"
  echo "stdout-path=${STDOUT_LOG}"
  echo "stderr-path=${STDERR_LOG}"
  echo "exit-code=${CORE_STATUS}"
} >> "${GITHUB_OUTPUT}"

echo "StaleMate analysis completed successfully."
echo "JSON report: ${REPORT_JSON}"
echo "Text report: ${REPORT_TEXT}"
