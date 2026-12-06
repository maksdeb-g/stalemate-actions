# StaleMate GitHub Action interface

This document defines the consumer-facing configuration contract for the StaleMate GitHub Action wrapper.

The wrapper delegates source analysis to the published `stalemate-docs` Python package from [`maksdeb-g/StaleMate`](https://github.com/maksdeb-g/StaleMate). It must not duplicate source extraction, identifier search, TF-IDF retrieval, hybrid decisions, or evidence generation.

## Supported invocation

The Action currently supports `pull_request` events. The intended consumer workflow, once the v1 major tag is published, is:

```yaml
name: StaleMate Documentation Check

on:
  pull_request:

permissions:
  contents: read

jobs:
  stalemate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: maksdeb-g/stalemate-actions@v1
        with:
          docs-path: docs
```

For optional PR comments, set `comment: true` and grant `pull-requests: write`. Do not grant write permissions for report-only use.

## Inputs

| Input | Required | Default | Description |
|---|---:|---|---|
| `core-version` | No | `0.1.1` | Exact version of the `stalemate-docs` package to install. Floating `latest` is not supported. |
| `docs-path` | No | `docs` | Repository-relative directory containing Markdown documentation. |
| `threshold` | No | `0.15` | TF-IDF review threshold passed to the core; must be between `0.0` and `1.0`. |
| `fail-on` | No | `never` | `never` reports only; `stale` fails when at least one stale finding exists; `review` fails when at least one stale or review finding exists. |
| `comment` | No | `false` | Whether to publish or update a pull-request summary comment. Requires pull-request write permission and is only attempted for `pull_request` events. |

## Outputs

| Output | Description |
|---|---|
| `result` | `completed` when analysis succeeds with no findings; `findings` when at least one section is classified as `stale` or `review`. |
| `stale-count` | Number of documentation sections classified as `stale`. |
| `review-count` | Number of documentation sections classified as `review`. |
| `finding-count` | Combined number of `stale` and `review` sections. |
| `report-path` | Runner-local path to the generated `evidence_report.json` file. |
| `report-json` | Complete evidence report serialized as compact JSON for downstream workflow steps. |
| `base-sha` | Exact base commit SHA resolved from the pull-request event. |
| `head-sha` | Exact head commit SHA resolved from the pull-request event. |

The report JSON preserves the core's schema, summary, decisions, related source changes, rule evidence, retrieval evidence, and documentation evidence. The wrapper does not reinterpret the core's classifications.

### Consuming outputs

```yaml
- name: Run StaleMate
  id: stalemate
  uses: maksdeb-g/stalemate-actions@v1

- name: Use StaleMate result
  if: always()
  run: |
    echo "Result: ${{ steps.stalemate.outputs.result }}"
    echo "Findings: ${{ steps.stalemate.outputs.finding-count }}"
```

The full JSON can be consumed with `fromJSON(steps.stalemate.outputs.report-json)` in workflow expressions. For large reports, prefer reading the file at `report-path` within the same job rather than passing the entire JSON string between steps.

## Permissions

- Report-only workflow: `contents: read`.
- Optional PR summary comment: `contents: read` and `pull-requests: write`.

The comment step runs only for `pull_request` events. If GitHub denies comment access (including restricted fork-PR tokens), the Action warns and retains the analysis outputs and job summary. Leave `comment: false` to avoid requesting write permissions.

## Event support

The Action currently resolves revisions from the `pull_request` event payload and is intended to run from a `pull_request` workflow. Other events, including `push` and `workflow_dispatch`, are not supported as analysis triggers at this time.

## Result and failure semantics

An empty findings result is represented by `result=completed` with zero stale and review counts. A successful report with one or more candidates is represented by `result=findings`.

Execution errors (invalid inputs, unavailable revisions, core installation/execution failures, or malformed reports) fail the Action and do not produce a successful analysis result.

The `fail-on` policy is applied after the evidence report, Action outputs, and workflow summary have been written. `never` does not fail for findings; `stale` fails if the stale count is greater than zero; `review` fails if either the stale or review count is greater than zero. Invalid policy values are rejected during input validation.

## Core compatibility

The current core accepts complete before and after source snapshot directories and a documentation directory:

```bash
stalemate check \
  --before <before-snapshot> \
  --after <after-snapshot> \
  --docs <documentation-directory> \
  --threshold 0.15 \
  --output-dir <output-directory>
```

A successful run writes `evidence_report.json` and `evidence_report.txt`. The current report schema version is `1`, with top-level `summary` and `decisions` fields. Classifications are `stale`, `review`, and `not_stale`; these are advisory evidence for human review, not certainty that documentation is incorrect.

## Current limitations

- Only pull-request event workflows are supported as analysis triggers.
- The documentation directory is expected to contain Markdown files.
- Source snapshots are exported from tracked files using `git archive`; untracked files and submodule contents are not included.
- Findings remain evidence-based classifications rather than certainty that documentation is incorrect. The configured `fail-on` policy determines whether findings fail the workflow.
- Temporary before/after snapshots are removed after analysis, including when core execution or report mapping fails. The evidence report is stored in a separate runner-temporary directory and remains available to later steps in the same job.
- The complete JSON report can be large. Prefer `report-path` for same-job processing when appropriate.
