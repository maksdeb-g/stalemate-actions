#!/usr/bin/env bash
set -Eeuo pipefail
SNAPSHOT_ROOT="${SNAPSHOT_ROOT:-}"
if [[ -z "${SNAPSHOT_ROOT}" ]]; then
  echo "No snapshot directory was created; nothing to clean."
  exit 0
fi
: "${RUNNER_TEMP:?RUNNER_TEMP is required to validate the snapshot path.}"
EXPECTED_PREFIX="${RUNNER_TEMP%/}/stalemate-snapshots."
case "${SNAPSHOT_ROOT}" in
  "${EXPECTED_PREFIX}"*) ;;
  *) echo "::error::Refusing to remove snapshot path outside the StaleMate temporary directory."; exit 1 ;;
esac
if [[ "${SNAPSHOT_ROOT}" == "${EXPECTED_PREFIX}" || ! -d "${SNAPSHOT_ROOT}" || -L "${SNAPSHOT_ROOT}" ]]; then
  echo "::error::Snapshot path is not a valid StaleMate temporary directory."
  exit 1
fi
rm -rf -- "${SNAPSHOT_ROOT}"
echo "Removed temporary StaleMate snapshots."
