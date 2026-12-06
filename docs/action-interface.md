# StaleMate GitHub Action interface

This document defines the public configuration contract for the StaleMate GitHub Action wrapper.

The Action delegates analysis to the published `stalemate-docs` Python package from [`maksdeb-g/StaleMate`](https://github.com/maksdeb-g/StaleMate). It must not reimplement source extraction, identifier search, TF-IDF retrieval, hybrid decisions, or evidence generation.

## Invocation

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

The first release is intended for `pull_request` workflows. The example describes the consumer-facing interface; use a published major tag when one is available.

## Inputs

| Input | Required | Default | Description |
|---|---:|---|---|
| `core-version` | No | `0.1.1` | Exact version of the `stalemate-docs` package to install. Floating `latest` is not supported. |
| `docs-path` | No | `docs` | Repository-relative directory containing Markdown documentation. |
| `threshold` | No | `0.15` | TF-IDF review threshold passed to the core; must be between `0.0` and `1.0`. |
| `fail-on` | No | `never` | Finding severity that should fail the workflow: `never`, `stale`, or `review`. |
| `comment` | No | `false` | Whether to publish or update a pull request summary comment. Requires pull-request write permission and a token. |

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

### Using outputs in later steps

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

When `comment: true`, the Action publishes or updates one StaleMate-managed pull request comment. The step runs only for `pull_request` events; it needs `pull-requests: write` (or `issues: write`) on the workflow token. If GitHub denies comment access, the Action emits a warning and keeps the analysis outputs/job summary available. Leave `comment: false` for report-only use without write permissions. The comment is updated on reruns using a stable hidden marker, rather than creating duplicates.\n\nThe full JSON can be consumed with `fromJSON(steps.stalemate.outputs.report-json)` in workflow expressions. For large reports, prefer reading the file at `report-path` within the same job rather than passing the entire JSON string between steps.

## Result and failure semantics

An empty findings result is represented by `result=completed` with zero stale and review counts. A successful report with one or more candidates is represented by `result=findings`. Execution errors (invalid inputs, unavailable revisions, core installation/execution failures, or malformed reports) fail the Action and do not produce a successful analysis result.

The `fail-on` input is part of the public contract; enforcement is implemented in a later ticket. Until then, findings are reported as outputs and do not change the job result.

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
