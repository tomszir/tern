# Building

How `./build.sh` turns this repo into a USB image, and what to rerun after a change.

Everything runs in Docker; the host needs nothing else. Output lands in `out/tern-VERSION-t100ta.iso`, where VERSION comes from the `VERSION` file.

## Stages

| Stage | Does | Rerun after changing |
|---|---|---|
| `fx` | Compiles SwayFX and scenefx into `cache/swayfx` | `builder/build-swayfx.sh` |
| `bar` | Compiles fuzzel 1.14 (rounded selection) into `cache/fuzzel` | `builder/build-fuzzel.sh` |
| `font` | Builds Tern Mono and Tern Sans from Iosevka into `assets/fonts` (about an hour) | `fonts/private-build-plans.toml` |
| `art` | Draws the icon font, pixel font, icons, wallpapers, boot animation and boot menu into `assets/` | `builder/build-art.py`, `pixels.py`, `icons.py` |
| `system` | Bootstraps Debian, adds the image-only programs, runs `install/apply`, sets up services | `packages.txt`, `rootfs/`, `install/apply` |
| `image` | Packs the squashfs and the hybrid ISO with its boot menu | `builder/build-iso.sh` |

`./build.sh` with no stage runs `fx` and `bar` if their output is missing, then `system` and `image`. `font` and `art` only run when asked, because their output is committed (decisions/0002).

`SQUASH_LEVEL=3 ./build.sh image` packs faster for test builds; releases use the default 19.

## Cached and committed

- `cache/` (ignored): downloads with pinned checksums, compiled programs, the Iosevka checkout. Safe to delete; the next build fetches them again.
- Docker volume `tern-work`: the Debian bootstrap, reused until `packages.txt` changes or a week passes, and the assembled root.
- `assets/` (committed): fonts and art. The art stage is reproducible: running it twice gives identical files, so `git status` shows exactly what a change did.

## The usual loop

1. Edit `rootfs/` (or `builder/`, then `./build.sh art`).
2. `./build.sh system && SQUASH_LEVEL=3 ./build.sh image`
3. `./test.sh`, see testing.md.

For a script under `rootfs/usr/lib/tern`, copying it into a running test VM is faster than a rebuild (testing.md).
