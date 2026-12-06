# stalemate-actions

A GitHub Action wrapper for the [StaleMate core](https://github.com/maksdeb-g/StaleMate), which detects potentially stale documentation in pull requests.

The Action delegates all analysis to the published `stalemate-docs` Python package. It does not duplicate the core's extraction, retrieval, or decision logic.

## Action interface

The public inputs, outputs, defaults, validation rules, and failure policy are documented in [docs/action-interface.md](docs/action-interface.md).

## Implementation status

The composite Action validates its configuration, resolves the exact base and head commits for `pull_request` events, and prepares isolated source snapshots from those commits. It fetches the base commit by SHA and obtains the proposed revision through GitHub's read-only `refs/pull/<number>/head` ref, supporting fork-based pull requests without requiring access to the contributor's fork.

Snapshots are extracted with `git archive` into a private temporary directory under `RUNNER_TEMP`. The consumer's checked-out working tree is not changed, and the configured documentation directory is resolved inside the head snapshot.

Optional pull request feedback is disabled by default. When `comment: true` is set on a `pull_request` workflow, the Action publishes or updates a single marker-managed summary comment; insufficient comment permissions produce a warning without discarding the analysis outputs.\n\nThe Action installs the exact selected `stalemate-docs` release, verifies the installed package version, and invokes the core CLI. It validates the generated schema-version-1 evidence report, maps its classifications to `result`, `stale-count`, `review-count`, and `finding-count` outputs, and exposes the complete report as `report-json` plus its runner-local `report-path`. A concise Markdown summary is also written to the workflow summary. Findings remain advisory outputs; `fail-on` enforcement, snapshot cleanup is still pending. The Action is not yet ready for a stable consumer release.

## Core project

See the [StaleMate core repository](https://github.com/maksdeb-g/StaleMate) for supported source formats, report semantics, and current limitations.
