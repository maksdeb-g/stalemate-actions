# stalemate-actions

A GitHub Action wrapper for the [StaleMate core](https://github.com/maksdeb-g/StaleMate), which detects potentially stale documentation in pull requests.

The Action delegates all analysis to the published `stalemate-docs` Python package. It does not duplicate the core's extraction, retrieval, or decision logic.

## Action interface

The public inputs, outputs, defaults, validation rules, and failure policy are documented in [docs/action-interface.md](docs/action-interface.md).

## Implementation status

The composite Action now validates its configuration and resolves the exact base and head commits for `pull_request` events. It fetches the base commit by SHA and obtains the proposed revision through GitHub's read-only `refs/pull/<number>/head` ref, which supports fork-based pull requests without requiring access to the contributor's fork. Snapshot preparation, core installation/execution, result mapping, and comments remain in subsequent issues. The Action is not yet ready for consumer workflows.

## Core project

See the [StaleMate core repository](https://github.com/maksdeb-g/StaleMate) for supported source formats, report semantics, and current limitations.
