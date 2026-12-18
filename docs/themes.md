# Themes

How a palette becomes the colours of every app, and how to add one.

- A theme is a folder with `theme.toml`: a name, `mode` (dark or light), `radius`, and colours. `bg`, `bg2` and `bg3` are surfaces from back to front, `line` is borders, `fg` and `dim` are text, `accent` is the accent as text and borders, `sel` and `selfg` are filled selections, `sea` and `warm` are extra hues, and the sixteen terminal colours follow.
- Built-in themes are in `rootfs/usr/share/tern/themes`; people add their own in `~/.config/tern/themes`. The wallpaper is `wallpaper.png` next to `theme.toml`; the built-in ones are drawn by `builder/pixels.py`.
- `tern theme NAME` fills every file in `rootfs/usr/share/tern/templates` with the palette and writes the result to `~/.config/tern/current`, where each app's config includes it. It also renders a GTK theme and the icon set in the palette's colours.

## Template syntax

| Write | Gets |
|---|---|
| `{{accent}}` | `#ff6b52` |
| `{{accent:hex}}` | `ff6b52` |
| `{{bg:rgba0.9}}` | `rgba(21, 24, 26, 0.9)` |
| `{{fg:rgb}}` | `233;238;238`, for 24-bit terminal colours |
| `{{fg:six}}` | sixel colour percentages |
| `{{sea~bg@0.4}}` | `sea` mixed 40% of the way to `bg` |
| `{{radius}}`, `{{radius_s}}`, `{{radius_l}}`, `{{radius_xl}}` | the corner radius and its smaller and larger steps |

## Live switching

Running apps pick the new theme up without restarting. The GTK theme and the icon theme alternate between two names (`Tern-a`, `Tern-b`), because GTK only reloads when the name changes. Firefox reloads `firefox.css` through its autoconfig file. Sway, waybar, mako and the touch keyboard reload, and open terminals are recoloured in place.
