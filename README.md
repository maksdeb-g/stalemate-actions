# stalemate-actions

A GitHub Action wrapper for the [StaleMate core](https://github.com/maksdeb-g/StaleMate), which detects potentially stale documentation in pull requests.

The Action delegates all analysis to the published `stalemate-docs` Python package. It does not duplicate the core's extraction, retrieval, or decision logic.

## Action interface

The public inputs, outputs, defaults, validation rules, and failure policy are documented in [docs/action-interface.md](docs/action-interface.md).

## Implementation status

The composite Action validates its configuration, resolves the exact base and head commits for `pull_request` events, and prepares isolated source snapshots from those commits. It fetches the base commit by SHA and obtains the proposed revision through GitHub's read-only `refs/pull/<number>/head` ref, supporting fork-based pull requests without requiring access to the contributor's fork.

Snapshots are extracted with `git archive` into a private temporary directory under `RUNNER_TEMP`. The consumer's checked-out working tree is not changed, and the configured documentation directory is resolved inside the head snapshot. Snapshot paths are available to subsequent composite steps.

The snapshot directory is intentionally retained for the later core invocation. The final `always()` cleanup step will be added alongside core execution so the snapshots remain available through analysis and are removed on both success and failure. Core installation/execution, result mapping, and comments remain in subsequent issues. The Action is not yet ready for consumer workflows.

## Core project

See the [StaleMate core repository](https://github.com/maksdeb-g/StaleMate) for supported source formats, report semantics, and current limitations.
