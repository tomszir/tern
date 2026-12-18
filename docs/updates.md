# Updates

How an installed Tern updates itself from this repository, and how to ship a change to systems that already exist.

## What `tern update` does

1. **Tern** (as root, `/usr/lib/tern/update-system`):
   - fetches this repo into `/opt/tern`, the git clone every image carries;
   - picks the target: the newest `vX.Y.Z` tag on the `stable` channel, or `main` on `edge`;
   - shows the `feat`, `fix` and `perf` commit subjects since the installed version and asks;
   - checks the target out, installs packages that `packages.txt` gained, runs `install/apply /`, and runs pending system migrations.
2. **Debian:** `apt-get full-upgrade`, then `install/apply --menus` because package updates bring back menu entries Tern hides.
3. **Your account** (as you): `tern migrate` runs pending user migrations, `tern theme render` rewrites the theme files, and Sway and the bar reload.

The bar's arrow comes from `tern update --status`, which waybar runs hourly. It asks GitHub for the newest tag with `git ls-remote`, downloads nothing and changes nothing. The first time it sees a new version it also sends a notification.

Settings are in `/etc/tern/update.conf`: `REPO` and `CHANNEL` (`stable` or `edge`). Updates keep the file as you edited it. The USB session refuses to update, since it forgets everything at shutdown.

## What an update can change

- **Yes:** everything in `rootfs/` and `assets/`, packages added to `packages.txt`, and whatever a migration does.
- **Not by itself:** the compiled SwayFX and fuzzel, the adw-gtk3 theme and the Symbols Nerd Font (image-only, `image_only` in `builder/build-rootfs.sh`). A release that changes them needs a migration that fetches them, or a new image.
- **Never:** files listed in `own_files` in `install/apply` (the keyboard layout, the update settings), and anything in a home folder unless a user migration changes it.

`install/apply` only rebuilds what changed: initramfs and Plymouth when boot files changed, GRUB when its theme or defaults did, and the font, icon and schema caches.

## Migrations

One-time changes for systems and accounts that already exist, like Omarchy's.

- `migrations/system/NAME.sh` runs once per system, as root, during `tern update`. Done ones are recorded in `/var/lib/tern/migrations`.
- `migrations/user/NAME.sh` runs once per account, as that user in their home folder, at login and after `tern update`. Done ones are recorded in `~/.local/state/tern/migrations`.
- Name them `YYYYMMDD-what-it-does.sh`; they run in name order. Start them with `# shellcheck shell=bash` so the check gate knows what they are. They run with `bash -euo pipefail`. A failure stops the run, and the migration is tried again next time.
- New systems and new accounts start with every existing migration marked done: the image already contains the result, and `/etc/skel` carries the user marks.
- Write them to be safe to run on a system that already has the change.

A user migration is needed whenever a default in `rootfs/etc/skel` changes in a way existing accounts should get. For example, a new bar module:

```sh
# migrations/user/20270110-bar-update-arrow.sh
# shellcheck shell=bash
# The bar gets the update arrow.
config=~/.config/waybar/config.jsonc
[[ -e $config ]] || exit 0
grep -q custom/update "$config" && exit 0
sed -i 's/"battery", "custom\/power"/"battery", "custom\/update", "custom\/power"/' "$config"
```
