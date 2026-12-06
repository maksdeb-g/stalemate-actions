# stalemate-actions

A GitHub Action wrapper for the [StaleMate core](https://github.com/maksdeb-g/StaleMate), which detects potentially stale documentation in pull requests.

The Action delegates all analysis to the published `stalemate-docs` Python package. It does not duplicate the core's extraction, retrieval, or decision logic.

## Action interface

The proposed inputs, outputs, defaults, validation rules, and failure policy are documented in [docs/action-interface.md](docs/action-interface.md).

> **Status:** The public interface is being defined. The Action runtime and `action.yml` will be implemented in subsequent issues; the example in the interface document is not yet runnable.

## Core project

See the [StaleMate core repository](https://github.com/maksdeb-g/StaleMate) for supported source formats, report semantics, and current limitations.
