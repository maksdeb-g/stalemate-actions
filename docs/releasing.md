# Releasing stalemate-actions

This checklist describes how maintainers should publish the first stable v1 release and maintain the major-version tag. **Do not run these steps until the release has been explicitly approved.** Documentation and merged code changes do not themselves authorize publication.

## Before the first v1 release

- [ ] Confirm the consumer workflow and interface documentation match the implementation on `main`.
- [ ] Confirm the repository validation workflow passes on the release commit.
- [ ] Confirm the integration workflow passes, including the real-core CLI boundary test.
- [ ] Review known limitations in the README. In particular, `fail-on` enforcement and snapshot cleanup are not implemented yet.
- [ ] Confirm the pinned core package version (`0.1.1`) is published and installable.
- [ ] Decide whether the remaining limitations are acceptable for a v1 release.
- [ ] Obtain explicit maintainer approval to publish.

## Publish the first stable release

1. Select the reviewed commit on `main` and record its full commit SHA.
2. Create an annotated release tag such as `v1.0.0` pointing to that commit.
3. Publish GitHub Release notes describing the supported `pull_request` event, inputs/outputs, required permissions, core dependency, and known limitations.
4. Create or update the moving major tag `v1` to point to the same release commit.
5. Verify that both tags resolve to the intended commit and that a clean consumer test workflow can use `maksdeb-g/stalemate-actions@v1`.

Example commands (run only after approval):

```bash
git fetch origin main
git checkout <reviewed-release-commit>
git tag -a v1.0.0 -m "StaleMate GitHub Action v1.0.0"
git push origin v1.0.0

git tag -f v1 v1.0.0
git push origin refs/tags/v1 --force
```

Publish the GitHub Release for `v1.0.0` through the repository's Releases page or the approved release process. Do not force-update a published immutable version tag such as `v1.0.0`; only the major alias `v1` is expected to move as compatible v1 releases are published.

## Subsequent compatible v1 releases

For each compatible release, publish a new immutable patch/minor tag (for example, `v1.0.1`), create release notes, and move `v1` to the new release commit. Review compatibility before moving the major tag.

For a breaking change, publish a new major line (for example, `v2.0.0`) and introduce a separate `v2` tag. Do not silently change the behavior of an existing major release.

## Consumer pinning

- `@v1` is convenient and follows compatible updates in the v1 line.
- `@v1.0.0` pins a specific release tag.
- A full commit SHA is immutable and provides the strongest pinning for supply-chain-sensitive workflows.
