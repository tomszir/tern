# 0002: generated fonts and art are committed

The output of `./build.sh font` and `./build.sh art` lives in `assets/` and is committed, not rebuilt by every build.

- **Status:** accepted
- **Date:** 2026-12-18

## Context

Updates come from git (0001), so anything an update should deliver has to be in the repository. The fonts take about an hour to build from Iosevka, and the art step needs downloads and Docker.

## Decision

`assets/` holds the generated files (about 11 MB). The generators stay in `builder/`. Changing a generator means rerunning its stage and committing the source and the output together. The art stage is reproducible (fixed font timestamps), so its output only changes when its source does.

## Consequences

- Builds and CI skip the slow stages, and updates deliver new icons, wallpapers and fonts.
- The repository grows with every art change; binary diffs don't review well, so describe visual changes in the PR.
- Forgetting to regenerate is possible. Reviewers check that a change to `builder/` comes with its `assets/`.
