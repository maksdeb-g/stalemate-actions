# StaleMate GitHub Action interface

This document defines the initial public configuration contract for the StaleMate GitHub Action wrapper.

The Action delegates analysis to the published `stalemate-docs` Python package from [`maksdeb-g/StaleMate`](https://github.com/maksdeb-g/StaleMate). It must not reimplement source extraction, identifier search, TF-IDF retrieval, hybrid decisions, or evidence generation.

## Invocation

The intended first release is for `pull_request` workflows:

```yaml
name: StaleMate Documentation Check

on:
  pull_request:

permissions:
  contents: read
  pull-requests: write # Needed only when PR comments are enabled.

jobs:
  stalemate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: maksdeb-g/stalemate-actions@v1
        with:
          docs-path: docs
```

The exact runtime and checkout/revision-handling implementation will be defined in later tickets. This example describes the intended consumer-facing interface, not a currently released Action.

## Inputs

| Input | Required | Default | Description |
|---|---:|---|---|
| `core-version` | No | `0.1.1` | Exact version of the `stalemate-docs` package to install. Use an explicit version; floating `latest` is not supported. |
| `docs-path` | No | `docs` | Path, relative to the repository root, containing Markdown documentation to analyze. |
| `threshold` | No | `0.15` | TF-IDF review threshold passed to the core. Must be a number from `0.0` through `1.0`. |
| `fail-on` | No | `never` | Whether findings should fail the workflow. Accepted values: `never`, `stale`, `review`. |
| `comment` | No | `false` | Whether to publish or update a summary comment on the pull request. Requires appropriate pull-request write permission and a token. |

### Input behavior

- `core-version` must be a valid, exact package version. The wrapper installs that version of `stalemate-docs`; it does not copy core code into this repository.
- `docs-path` must exist and contain Markdown files with level-two (`##`) headings supported by the current core.
- `threshold` must be numeric and within the inclusive range `0.0`–`1.0`.
- `fail-on` is case-sensitive and accepts only the values listed above.
- `comment` accepts a boolean value. It defaults to disabled so repositories can use the Action without write access.
- Invalid configuration, unavailable revisions, missing required directories, or core execution errors are execution errors and should fail the Action regardless of `fail-on`.

## Outputs

| Output | Description |
|---|---|
| `result` | Overall analysis result: `completed` when analysis ran successfully, or `findings` when the report contains at least one `stale` or `review` section. |
| `stale-count` | Number of documentation sections classified as `stale`. |
| `review-count` | Number of documentation sections classified as `review`. |
| `report-path` | Runner-local path to the generated `evidence_report.json` file. |
| `report-json` | Complete JSON evidence report serialized as a string for downstream workflow steps. |

The outputs describe analysis results; they do not imply that documentation is certainly incorrect. The core's classifications are advisory evidence for human review.

## Failure policy

The default `fail-on: never` keeps the workflow successful when analysis completes, even if the report contains `stale` or `review` findings.

- `never`: findings do not fail the workflow.
- `stale`: fail the workflow if at least one section is classified as `stale`.
- `review`: fail the workflow if at least one section is classified as either `stale` or `review`.

Execution/configuration errors are separate from findings and should always fail the Action with a clear diagnostic.

## Core compatibility contract

The current `stalemate-docs` CLI accepts complete before and after source snapshot directories and a documentation directory:

```bash
stalemate check \
  --before <before-snapshot> \
  --after <after-snapshot> \
  --docs <documentation-directory> \
  --threshold 0.15 \
  --output-dir <output-directory>
```

A successful run writes `evidence_report.json` and `evidence_report.txt` in the output directory. The Action wrapper is responsible for preparing the two snapshots and invoking this CLI. It must not use the core's testbed-specific `--after-overlay` mode for normal pull-request analysis.

The core currently supports Python and JSON source/configuration snapshots and Markdown documentation organized into level-two sections. Its report labels are `stale`, `review`, and `not_stale`.

## Versioning

- The Action will be consumed through a stable major tag such as `@v1` after its first release.
- `core-version` independently selects the exact Python package version.
- Changing or removing a published input/output is a breaking Action interface change and requires a new major Action version.
- This contract is being defined before the Action runtime exists; implementation details may be refined in subsequent tickets, but changes to this public contract should be deliberate and documented.
