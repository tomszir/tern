# Contributing

How to set up, check and commit changes to Tern.

```sh
mise install          # shellcheck, shfmt, ruff, lefthook at the pinned versions
mise run setup        # git hooks: formatting and the commit-message check
mise run check        # the gate CI runs
```

Building the image needs Docker; trying it needs QEMU with KVM. See [docs/building.md](docs/building.md) and [docs/testing.md](docs/testing.md).

## Commits and PRs

- **Conventional Commits:** `type(scope): summary`, with type one of `feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `build`, `ci`, `chore`, `revert`.
- **Summary:** lowercase, imperative, no full stop, header at most 72 characters. Say what changes for the person using the tablet: `fix(bar): line the volume icon up with the numbers`, not `fix: change glyph offset`.
- **No AI attribution:** no `Co-Authored-By` trailers for AI tools and no "generated with" lines.
- **PRs are squash-merged,** so the PR title becomes the commit on `main` and must follow the same format. CI checks it.
- Branches: `type/short-topic`, for example `feat/update-panel`.

`scripts/check-commit-msg.py` holds the exact rules.

## Releases

release-please keeps a release PR open on `main`. Merging it tags `vX.Y.Z`, creates the GitHub release and builds the USB image for it. Tablets on the stable channel pick the release up with `tern update`. To force a version, put `Release-As: x.y.z` in a commit body. Details: [docs/releasing.md](docs/releasing.md).
