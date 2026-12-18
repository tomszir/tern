# Working in this repo

Tern is a Debian-based desktop for one tablet, the ASUS T100TA (2 GB, 1.3 GHz Atom, 1366×768, 32-bit UEFI). Start with docs/README.md.

## Layout

| Path | What |
|---|---|
| `rootfs/` | Files laid over Debian as they are. Tern's tools are in `rootfs/usr/lib/tern`, user defaults in `rootfs/etc/skel`. |
| `assets/` | Generated fonts and art, committed so updates can ship them. Never edit by hand. |
| `builder/` | The image build (runs in Docker) and the generators behind `assets/`. |
| `install/apply` | Puts `rootfs/` and `assets/` onto a system. The build and `tern update` both use it. |
| `migrations/` | One-time changes for systems and accounts that already exist. |
| `tests/`, `test.sh` | The VM that stands in for the tablet. |
| `scripts/` | Repo tooling: the check gate and the commit-message checker. |

## Rules

- **It runs on the tablet:** every resident process and every millisecond of start-up costs on a 1.3 GHz Atom with 2 GB. Measure before adding either, and say what you measured.
- **Existing installs only get what `install/apply` copies and what `migrations/` changes.** `/etc/skel` reaches new accounts only, so a change to a default in someone's home needs a user migration. See docs/updates.md.
- **Files listed in `own_files` in `install/apply` belong to the machine.** Updates never overwrite them.
- **`assets/` is output.** Change `builder/` or `fonts/`, run `./build.sh art` (or `font`), and commit both. The art step is byte-for-byte reproducible; a diff you didn't expect is a bug.
- **Shell:** bash with `set -euo pipefail` unless a script deliberately tolerates failures (say so in a comment). shellcheck and shfmt clean.
- **Python:** Debian's `python3` and Debian packages only, no pip. ruff clean. Runtime tools keep the `#!/usr/bin/python3 -I` shebang.
- **User-facing text** is plain and short, says what happened and what to do, and never blames the user.
- **Comments** say why, not what. No section-divider comments.
- **Commits:** Conventional Commits, lowercase, no AI attribution. Scopes are areas: `bar`, `panel`, `theme`, `art`, `update`, `installer`, `login`, `build`, `vm`.

## Done means

- `mise run check` passes, and you have shown its output.
- A change in behaviour was tried in the VM (docs/testing.md), and you said what you could not try there (battery, sensors, real Wi-Fi and Bluetooth hardware).
- The doc that covers the change is updated in the same commit.
- The change stays inside the task. Mention anything else you noticed instead of fixing it.

## Ask first

Before changing how the installer touches disks, deleting anything in a user's home, adding a package (it costs image size and memory), changing the update source or channel logic, or publishing a release.
