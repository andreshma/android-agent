# 0006. Keep the historical co-author trailers

- Status: Accepted
- Date: 2026-11-30
- Owner: [@andreshma](https://github.com/andreshma)
- Review date: 2027-05-31

## Context and problem statement

The maintainer's convention is that commit messages carry no `Co-authored-by`
trailer. The history does not follow it: when this record was written, 35 commits
dated 2026-11-02 to 2026-11-09 carried such trailers (49 lines in total) naming
an AI assistant. Should the history be rewritten to remove them?

## Decision drivers

- Release tags and protected branches should stay stable.
- Existing clones and links to commits should keep working.
- Deviations from a convention should be explicit, with an owner and a review
  date.

## Considered options

- Keep the history and apply the convention to new commits.
- Rewrite the history to remove the trailers.

## Decision

Keep the history. New commits must not carry `Co-authored-by` trailers.

Rewriting would mean force-pushing `main` and `develop` and moving the release
tags, while the original commits could remain reachable through pull request
references on GitHub. The change would be cosmetic.

## Consequences

- Positive: commit hashes, tags and releases stay as published.
- Negative / trade-offs: the older commits keep showing the assistant as a
  co-author, so the history does not match the convention.
- Nothing in CI enforces the convention; it relies on contributor tooling and
  review.
