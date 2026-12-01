# Contributing to android-agent

Thanks for helping! This project is a safety-first agent for people's own
Android devices, so a few principles are non-negotiable — everything else is
open to discussion.

Have a question? See [SUPPORT](.github/SUPPORT.md). For how decisions are made
and how maintainers are added, see [GOVERNANCE](GOVERNANCE.md).

## Ground rules

1. **Own-device scope only.** Never add anything that bypasses lock screens,
   FRP, carrier locks, or the security of a device the operator doesn't own. PRs
   in that direction will be declined. Legitimate power-user operations on your
   own hardware (debloat, audit, flash a custom ROM, unlock your own bootloader)
   are exactly what this project is for.
2. **The LLM never runs shell.** All execution goes through
   `bridge.device.Bridge`, which validates every `argv` command against
   `bridge.allowlist`. If a feature needs a new command, add it to the allowlist
   *on purpose* with a comment — don't route around the boundary.
3. **Two-phase contract.** New capabilities propose a `Plan`; they don't act
   without confirmation. Mark destructive steps `RiskLevel.HIGH` and set
   `reversible=False`.
4. **Keep the consent gate.** Capabilities call `require_authorized()` before
   executing. Don't skip it.

## Good first contributions

See the open items in the latest [`audits/`](audits/) report and
[CHANGELOG.md](CHANGELOG.md). A good remaining candidate:

- **Real-device validation**: CI runs a read-only smoke test against an
  emulator. Work through the manual checklist in
  [docs/TESTING.md](docs/TESTING.md) on a spare physical device and automate
  what can be automated.

## Dev setup

```bash
pip install -e ".[dev,anthropic]"
ruff check .
mypy src
pytest
```

For a reproducible environment, use the committed lockfile with
[uv](https://docs.astral.sh/uv/):

```bash
uv sync --all-extras   # installs the exact versions from uv.lock
```

`pyproject.toml` stays the source of truth for dependency ranges; `uv.lock` pins
the exact resolved versions. Regenerate it with `uv lock` after changing deps.

## Branching model (Gitflow)

This repo follows Gitflow:

- **`main`** — always releasable. Protected: no direct pushes; changes land only
  through a pull request with green CI. Each release is tagged here (`vX.Y.Z`).
- **`develop`** — the integration branch where finished work accumulates between
  releases. Branch day-to-day work off `develop`.
- **`feature/<name>`** — a unit of work, branched from `develop`, merged back
  into `develop` via PR.
- **`release/<x.y.z>`** — cut from `develop` to stabilize a release; merged into
  `main` (tagged) and back into `develop`.
- **`hotfix/<x.y.z>`** — an urgent fix branched from `main`, merged into both
  `main` (tagged) and `develop`.

```bash
git checkout develop && git pull
git checkout -b feature/my-change      # work, commit
git push -u origin feature/my-change   # open a PR into develop
```

## Commit style

Conventional Commits (`feat:`, `fix:`, `docs:`…), without `Co-authored-by`
trailers (older commits are an exception, see
[ADR-0006](docs/adr/0006-keep-historical-coauthor-trailers.md)).

## Tests

New functionality comes with automated tests in the same pull request, and a bug
fix comes with a test that fails without it. This is mandatory for anything that
touches the allowlist or the consent gate.
