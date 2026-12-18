# 0001: updates come from a git clone, like Omarchy

Installed systems update Tern by moving a clone of this repository to the newest release tag and running `install/apply`, not from a Debian package repository.

- **Status:** accepted
- **Date:** 2026-12-18

## Context

Debian packages already update through apt, but Tern's own files (tools, templates, art, defaults) were baked into the image with no way to change them afterwards. Two ways were considered: package Tern as a `.deb` in a signed apt repository on GitHub Pages, or keep a git clone on each system and pull releases, as Omarchy does.

## Decision

Every image carries a shallow clone in `/opt/tern`. `tern update` fetches tags, checks out the newest `vX.Y.Z` (or `main` on the edge channel), runs `install/apply /`, installs packages added to `packages.txt`, and runs migrations from `migrations/`. The image build uses the same `install/apply`, so a fresh install and an updated one get Tern's files the same way.

## Consequences

- One mechanism for the build and for updates; no package building, repository hosting or signing keys.
- The changelog shown before updating comes straight from Conventional Commit subjects.
- Changes to people's own settings need explicit migrations, and files the machine owns must be listed so updates leave them alone.
- Compiled programs (SwayFX, fuzzel) don't travel through git. Changing them needs a migration that fetches them, or a new image.
- Trust rests on GitHub and HTTPS rather than on a signature we control.
