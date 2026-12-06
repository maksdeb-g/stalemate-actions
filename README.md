# StaleMate GitHub Action

[StaleMate](https://github.com/maksdeb-g/StaleMate) checks whether Markdown documentation may have become outdated after source-code changes in a pull request.

This repository is the **GitHub Action wrapper**. It handles pull-request revisions, isolated source snapshots, workflow inputs/outputs, and optional PR feedback. The analysis itself is performed by the separately maintained `stalemate-docs` package in the [StaleMate core repository](https://github.com/maksdeb-g/StaleMate).

> **Release status:** The consumer workflow below shows the intended stable reference, `@v1`. Do not use it until the maintainers publish the v1 major tag. Until then, test against a reviewed commit SHA or branch reference.

## Quick start

Add this workflow to your consumer repository at `.github/workflows/stalemate.yml`:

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
      - name: Check out repository
        uses: actions/checkout@v4

      - name: Check documentation
        uses: maksdeb-g/stalemate-actions@v1
```

The default configuration checks the `docs/` directory, installs core version `0.1.1`, and reports findings without failing the workflow. The `@v1` reference becomes usable only after the v1 release is published.

### Optional pull request comment

To let StaleMate create or update a summary comment on the pull request, enable the comment input and grant the additional permission:

```yaml
permissions:
  contents: read
  pull-requests: write

jobs:
  stalemate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: maksdeb-g/stalemate-actions@v1
        with:
          comment: true
```

Leave `comment: false` (the default) when you only need workflow outputs and the job summary. Commenting is only attempted for `pull_request` events.

## Configuration

| Input | Default | Description |
|---|---|---|
| `core-version` | `0.1.1` | Exact published `stalemate-docs` package version to install. |
| `docs-path` | `docs` | Repository-relative directory containing Markdown documentation. |
| `threshold` | `0.15` | TF-IDF review threshold, from `0.0` to `1.0`. |
| `fail-on` | `never` | `never` reports only; `stale` fails on stale findings; `review` fails on stale or review findings. |
| `comment` | `false` | Publish/update a PR summary comment when enabled. |

See [the full Action interface](docs/action-interface.md) for all outputs, validation, and failure behavior.

## Outputs

The Action exposes:

- `result`: `completed` or `findings`
- `stale-count`, `review-count`, and `finding-count`
- `report-path`: runner-local path to `evidence_report.json`
- `report-json`: complete report serialized as JSON
- `base-sha` and `head-sha`: exact revisions analyzed

Example of consuming an output in a later step:

```yaml
      - name: Check documentation
        id: stalemate
        uses: maksdeb-g/stalemate-actions@v1

      - name: Print result
        if: always()
        run: |
          echo "Result: ${{ steps.stalemate.outputs.result }}"
          echo "Findings: ${{ steps.stalemate.outputs.finding-count }}"
```

For large reports, use `report-path` within the same job rather than passing the full `report-json` string between steps.

## Supported events and permissions

- **Supported:** `pull_request` workflows.
- **Not currently supported as an analysis trigger:** `push`, `workflow_dispatch`, `merge_group`, and other event payloads. The Action resolves pull-request base/head revisions from the pull-request event.
- **Report-only use:** `contents: read` is sufficient for the workflow example.
- **PR comments:** add `pull-requests: write` when `comment: true`. GitHub may also accept `issues: write` for issue-comment APIs, but the example uses the pull-request-specific permission.
- Use the least-privilege token permissions required by your workflow. Fork-originated pull requests may have restricted write permissions; in that case comment publishing can warn and skip while analysis outputs remain available.

## How the wrapper and core work together

1. The wrapper reads the pull-request event and resolves the exact base and head commit SHAs.
2. It exports tracked source files from those revisions into isolated temporary snapshots. It does not rewrite the consumer repository's checked-out working tree.
3. It installs the exact `core-version` requested and verifies the installed package version.
4. It invokes the `stalemate` CLI against the before/after snapshots and documentation directory.
5. It validates the core's evidence report and maps the report into Action outputs and a workflow summary.
6. If enabled, it creates or updates one marker-managed pull-request comment.

The core owns source-change extraction, identifier search, TF-IDF retrieval, hybrid decisions, classifications, and evidence generation. See [maksdeb-g/StaleMate](https://github.com/maksdeb-g/StaleMate) for the analysis implementation and report semantics.

## Limitations and troubleshooting

- The current Action is designed for pull-request workflows; it expects a `pull_request` event payload.
- Documentation input is a repository-relative directory of Markdown files.
- Snapshots are based on tracked files exported by `git archive`; untracked files and submodule contents are not included.
- Findings are advisory. `stale`, `review`, and `not_stale` are evidence-based classifications, not guarantees that documentation is incorrect or correct.
- `fail-on` controls whether findings fail the job: `never` never fails for findings, `stale` fails when at least one stale finding exists, and `review` fails when at least one stale or review finding exists. The evidence report, mapped outputs, and job summary are generated before the policy failure is applied.
- Temporary source snapshots are removed after analysis, including failure paths. The evidence report is stored separately in the runner temporary directory and remains available to later steps in the same job.
- The JSON report follows schema version `1`. Large reports may exceed practical limits when passed through step outputs; prefer `report-path`.
- If core installation fails, verify that the selected exact core version is published and accessible.
- If no documentation is found, verify `docs-path` against the pull-request head revision and ensure it contains Markdown files.
- If PR commenting is skipped or warns about permissions, check the workflow's `pull-requests: write` permission and repository Actions token settings. Fork PRs can have restricted write access.
- If the report is malformed or revisions cannot be resolved, the Action fails rather than presenting a successful analysis result.

## Versioning and releases

Consumers should use the stable major tag after it is published:

- `@v1`: maintained v1 major-version reference, updated to point to the latest compatible v1 release.
- `@v1.0.0`: exact release tag for reproducible pinning.
- A full commit SHA is the strongest immutable reference and is recommended by GitHub for supply-chain-sensitive workflows.

Maintainers should follow [the release procedure](docs/releasing.md). The v1 tag is intentionally **not created as part of this documentation change**; publication requires explicit maintainer approval.

## Development and validation

Run the local checks from the repository root:

```bash
python scripts/validate-action.py
ruby -e "require 'yaml'; YAML.parse_file('action.yml')"
python -m unittest discover -s tests -p "test_*.py" -v
node --test tests/pr-comment.test.js
```

The repository validation workflow runs these checks and actionlint on pull requests and pushes to `main`. See [tests/README.md](tests/README.md) for the optional real-core integration test.
