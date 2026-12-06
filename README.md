# stalemate-actions

A GitHub Action wrapper for the [StaleMate core](https://github.com/maksdeb-g/StaleMate), which detects potentially stale documentation in pull requests.

The Action delegates all analysis to the published `stalemate-docs` Python package. It does not duplicate the core's extraction, retrieval, or decision logic.

## Action interface

The public inputs, outputs, defaults, validation rules, and failure policy are documented in [docs/action-interface.md](docs/action-interface.md).

## Implementation status

The repository now contains the composite Action metadata (`action.yml`) and an input-validation entrypoint. The current step validates configuration and the documentation directory; pull-request revision handling, snapshot preparation, core installation/execution, result mapping, and comments are implemented in subsequent issues. The Action is not yet ready for consumer workflows.

## Core project

See the [StaleMate core repository](https://github.com/maksdeb-g/StaleMate) for supported source formats, report semantics, and current limitations.
