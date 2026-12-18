<div align="center">
  <img src="assets/art/logo/tern-256.png" width="96" alt="">
  <h1>Tern</h1>
  <p>A small, unified Linux for the ASUS Transformer Book T100TA.<br>Debian 13 underneath, Sway on top, one pixel-art look everywhere.</p>

  [![check](https://github.com/tomszir/tern/actions/workflows/check.yml/badge.svg)](https://github.com/tomszir/tern/actions/workflows/check.yml)
  [![release](https://img.shields.io/github/v/release/tomszir/tern)](https://github.com/tomszir/tern/releases)
  [![license](https://img.shields.io/github/license/tomszir/tern)](LICENSE)
</div>

## What it does

- **One look:** four palettes colour everything, from the boot menu to Firefox. `tern theme` switches them live.
- **Made for the tablet:** a touch keyboard, edge swipes, rotation and tablet mode when you undock, battery warnings.
- **Panels under the bar:** Wi-Fi, Bluetooth, sound, display, battery, power and a calendar.
- **Apps that fit:** Firefox, Thunar, foot, and Lite XL as a VSCode-like editor (Super + Shift + N), all in the theme.
- **Light:** about 480 MB used after login, on a 2 GB tablet with a 1.3 GHz Atom.
- **Updates itself** from this repository: `tern update`, or the arrow that appears in the bar when a release is out.

## Put it on the tablet

1. Download the `.iso` from [Releases](https://github.com/tomszir/tern/releases) and write it to a USB stick of 2 GB or more. This erases the stick.
   Use balenaEtcher, Rufus (choose "DD mode"), or: `sudo dd if=tern-VERSION-t100ta.iso of=/dev/sdX bs=4M oflag=direct status=progress`
2. Plug the stick into the USB port on the dock. Hold **F2** while turning the tablet on to open its setup.
   Turn **Secure Boot** off (Security tab), then save.
3. Hold **Esc** while turning it on, and pick the USB stick.
4. Try things. Nothing is written to the tablet. `tern doctor` lists what works.
5. Choose **Install Tern** in the command bar. It erases the whole disk you pick, Windows included, and asks you to type ERASE first.

If it stops at "Loading initial ramdisk", turn it off, undock the keyboard, start again, and dock it once the bird shows up.

## Everyday keys

| Key | Does |
|---|---|
| Super, or Super + Space | Command bar: apps, Wi-Fi, theme, power, everything |
| Super + Enter | Terminal |
| Super + W | Close window |
| Super + 1 to 9 | Workspaces |
| Super + C, Super + V | Copy and paste, in any app (terminals too) |
| Super + Escape | Power panel |
| Super + Ctrl + T | Theme |
| Super + K | All shortcuts |

The top bar's icons open small panels below them. Esc or a tap anywhere else closes them. From a terminal: `tern panel wifi` and so on.

On the touchscreen: swipe up from the bottom edge for the keyboard, down from the top edge for the command bar, three fingers sideways for workspaces.
Undocking turns on tablet mode (rotation and the touch keyboard). Docking turns it off.

## Updates

`tern update` updates Tern to the newest release, then Debian and every app. When a release is out, an arrow shows in the top bar; click it to do the same. Tern's part works like Omarchy's: the tablet keeps a copy of this repository and moves it to the new release. See [docs/updates.md](docs/updates.md).

## Good to know on the T100TA

- **Random freezes** still happen on some Bay Trail tablets. `tern safe-mode on` prevents them and costs battery. The USB menu has the same choice.
- **Bluetooth** needs one Broadcom file that may not be redistributed. The Bluetooth panel fetches it from Microsoft and checks it (`tern bluetooth-firmware`).
- **Sleep** uses about 2.5% battery an hour. The chip has no deeper sleep on Linux.
- **Camera and light sensor** have no working Linux driver.
- **The dock's hard drive** (if yours has one): **Drives** in the command bar opens it, keeps it connected as a folder in Files, or erases it. Nothing is erased without typing ERASE first. The welcome screen offers it after installing.

## Make it yours

- Your Sway settings: `~/.config/sway/my.conf`
- Your own theme: copy a folder from `/usr/share/tern/themes` to `~/.config/tern/themes/NAME`, edit `theme.toml`, run `tern theme NAME`
- Your own wallpaper: `tern wallpaper PICTURE`
- Everything else: `tern help`

## Development

```sh
mise run setup        # git hooks
mise run check        # shellcheck, shfmt, ruff: what CI runs
./build.sh            # the USB image in out/ (needs only Docker)
./test.sh             # try it in a VM set up like the tablet
```

Start with [docs/README.md](docs/README.md). Contributions: [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

Debian, Sway, SwayFX and scenefx (MIT), fuzzel (MIT), Lite XL (MIT), Iosevka (OFL, the source of Tern Mono and Tern Sans), Lucide icons (ISC), adw-gtk3 (LGPL), Symbols Nerd Font (MIT). The T100TA notes owe a lot to the [Debian wiki](https://wiki.debian.org/InstallingDebianOn/Asus/T100TA).

## License

Tern's own code is [MIT](LICENSE). The fonts in `assets/fonts` are under the [SIL Open Font License](assets/fonts/OFL.txt).
