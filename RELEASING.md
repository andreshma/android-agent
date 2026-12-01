# Releasing

## GitHub releases (current)

A release is a version tag + GitHub release. Cutting one does **not** publish to
PyPI — that is deliberately a separate, opt-in step (below).

## PyPI publishing (optional — deferred to a future phase)

> **Status: not published to PyPI yet, and not automatic.** Installing from a
> clone (`pip install -e .`) is the supported path for now. The pipeline below is
> ready whenever you decide to make `android-agent` installable via
> `pip install android-agent`.

[`.github/workflows/release.yml`](.github/workflows/release.yml) builds the
sdist + wheel and publishes them to [PyPI](https://pypi.org/p/android-agent) via
**Trusted Publishing** (OIDC) — no API token is stored in the repository. It is
**manual** (`workflow_dispatch`): it never runs on a tag by itself, so a GitHub
release can never trigger a PyPI publish by accident.

To publish when the time comes:

1. Complete the one-time PyPI setup below.
2. Trigger the workflow by hand from the **Actions** tab (select the tag/ref to
   publish), or `gh workflow run release.yml --ref vX.Y.Z`.
3. Watch the run; on success the version appears on PyPI.

## One-time PyPI setup (Trusted Publishing)

Do this once, before the first tag that should publish. It cannot be done from
CI — it is a manual step on PyPI by the project owner.

Because the project does not exist on PyPI yet, use a **pending** publisher:

1. Sign in to <https://pypi.org/> as the project owner (`andreshma`).
2. Go to **Account → Publishing** (<https://pypi.org/manage/account/publishing/>).
3. Under **Add a new pending publisher**, fill in:
   - **PyPI Project Name:** `android-agent`
   - **Owner:** `andreshma`
   - **Repository name:** `android-agent`
   - **Workflow name:** `release.yml`
   - **Environment name:** `pypi`
4. Save. PyPI will now trust the `pypi-publish` job in this repo's `release.yml`
   to publish `android-agent` — the project is created on the first successful
   publish.

(Optionally mirror the same for [TestPyPI](https://test.pypi.org/) to rehearse.)

## Cutting a release

1. Make sure `develop` is green (all CI jobs) and the working tree is clean,
   then branch `release/X.Y.Z` from it (see the branching model in
   [CONTRIBUTING.md](CONTRIBUTING.md#branching-model-gitflow)).
2. Bump `version` in [`pyproject.toml`](pyproject.toml) and regenerate the lock:
   ```bash
   uv lock
   ```
3. Move the `[Unreleased]` entries in [`CHANGELOG.md`](CHANGELOG.md) under a new
   `[X.Y.Z] - <date>` heading, add a fresh empty `[Unreleased]`, and update the
   compare links at the bottom.
4. Commit (`chore(release): bump version to X.Y.Z`), push the release branch and merge it into
   `main` through a pull request with green CI (`main` takes no direct pushes).
5. Create the GitHub release + tag on `main`. `--target main` matters: without
   it the tag lands on the default branch, `develop`.
   ```bash
   gh release create vX.Y.Z --target main --title "vX.Y.Z" --notes-file <(sed -n '/## \[X.Y.Z\]/,/## \[/p' CHANGELOG.md)
   ```
   or write the notes inline. This does **not** publish to PyPI.

   Publishing the release triggers
   [`release-sbom.yml`](.github/workflows/release-sbom.yml), which attaches
   `sbom-repository.cdx.json`, `sbom-image.cdx.json` and their signed provenance,
   `sbom-provenance.intoto.jsonl`, as release assets. Check that all three are
   there. To verify a downloaded SBOM:
   ```bash
   gh attestation verify sbom-image.cdx.json --repo andreshma/android-agent
   ```

   Then merge `main` back into `develop` through a pull request.
6. **(Optional, future phase)** To also publish to PyPI, run the manual workflow
   against the tag — only after the one-time PyPI setup above:
   ```bash
   gh workflow run release.yml --ref vX.Y.Z
   gh run watch   # on success the version appears on PyPI
   ```

## Verifying a build locally (optional)

```bash
python -m pip install --upgrade build twine
python -m build
twine check dist/*
```

This is exactly what the workflow does before publishing.
