# Releasing

How a version of Tern is cut, and what a release contains.

- Versions are `X.Y.Z` in `VERSION`, tags are `vX.Y.Z`. The image is named after the version, and `install/apply` writes it to `/usr/share/tern/version` and os-release.
- **release-please** reads the Conventional Commits on `main` and keeps a release PR open with the next version: `feat` raises Y, `fix` raises Z, a `!` or `BREAKING CHANGE` raises X. Put `Release-As: x.y.z` in a commit body to choose the version.
- **Merging the release PR** tags the version and publishes the GitHub release. The same workflow then builds the USB image and attaches it with its SHA-256 sum.
- **Tablets on the stable channel** see the new tag within an hour (the bar's arrow) and install it with `tern update`.

The release image is built on a GitHub runner from scratch: SwayFX and fuzzel are compiled and Debian is bootstrapped, which takes most of an hour. To rebuild the image for an existing release, run the release workflow by hand with the tag.

Before merging a release PR: build the image locally, install it in the VM, and update an older install to it (docs/testing.md). Updating is the path existing users take, so it gets tested every release.
