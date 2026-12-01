# 0007. CI installs from the lockfile

- Status: Accepted
- Date: 2026-11-30
- Owner: [@andreshma](https://github.com/andreshma)
- Review date: 2027-05-31

## Context and problem statement

Most CI jobs ran `pip install` without version or hash pinning, so two runs of
the same commit could install different code, and OpenSSF Scorecard reported the
commands as unpinned. The one job meant to guard `uv.lock` used
`uv sync --frozen`, which installs from the lock without checking that it still
matches `pyproject.toml`.

## Decision drivers

- Reproducible runs and hash-verified downloads.
- A stale lockfile must fail the build.
- Required check names in branch protection should not change.

## Considered options

- `uv sync --locked` everywhere, with CI tooling as dependency groups.
- Keep `pip` and install from exported requirement files with
  `--require-hashes`.
- Keep the test matrix on unpinned `pip` and accept the Scorecard finding.

## Decision

Every job that installs Python packages uses `uv sync --locked`. `pip-audit` and
the build tools are dependency groups, limited to Python 3.12 and later because
that is where their jobs run (resolving them for 3.10 pulled a release with
published advisories into the lock). Dependabot uses the `uv` ecosystem.

## Consequences

- Positive: one source of versions and hashes; a stale lockfile now fails.
- Negative / trade-offs: CI no longer tests, or audits, whatever a fresh
  `pip install` would resolve today. Users installing with `pip` can get newer
  versions than CI has seen until Dependabot's weekly update, plus its cooldown,
  brings them into the lock.
- The PyPI workflow builds with `--no-isolation` so the build backend also comes
  from the lock.
- Not covered: `apt` packages in workflows and in the container image, and the
  Cuttlefish images downloaded by the experimental workflow.
