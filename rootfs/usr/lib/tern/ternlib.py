"""Shared pieces of Tern's own tools: themes, templates and a tiny Sway IPC client.

A theme is a folder with a theme.toml (its palette); templates are files with {{key}} placeholders
that render() fills in from a palette. door, panel and the tern commands all import this, so it keeps
to the standard library.
"""

import json
import os
import pathlib
import re
import socket
import struct
import tomllib

SYSTEM = pathlib.Path("/usr/share/tern")
CONFIG = pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or pathlib.Path.home() / ".config") / "tern"
RUNTIME = pathlib.Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "tern"
DEFAULT = "tern"


def theme_dir(name):
    """The folder of the theme called name, your own before the built-in one, or None."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name or ""):
        return None
    for base in (CONFIG / "themes", SYSTEM / "themes"):
        if (base / name / "theme.toml").is_file():
            return base / name
    return None


def themes():
    """Every installed theme as {folder: display name}; your own themes win over built-in ones."""
    found = {}
    for base in (SYSTEM / "themes", CONFIG / "themes"):
        for file in sorted(base.glob("*/theme.toml")):
            try:
                found[file.parent.name] = tomllib.loads(file.read_text()).get("name", file.parent.name)
            except (OSError, tomllib.TOMLDecodeError):
                continue
    return dict(sorted(found.items(), key=lambda item: (not item[0].startswith(DEFAULT), item[0])))


def palette(name):
    """A theme's palette with the derived values filled in: id, the radius sizes and the wallpaper's path.
    An unknown name gives the default theme."""
    folder = theme_dir(name) or SYSTEM / "themes" / DEFAULT
    pal = tomllib.loads((folder / "theme.toml").read_text())
    radius = int(pal.get("radius", 10))
    pal.update(id=folder.name, radius=radius, radius_s=max(radius - 3, 0), radius_l=radius + 4, radius_xl=radius + 10)
    own_wallpapers = (folder / "wallpaper.jpg", folder / "wallpaper.png")
    default_wallpaper = SYSTEM / "themes" / DEFAULT / "wallpaper.png"
    pal["wallpaper"] = str(next((w for w in own_wallpapers if w.exists()), default_wallpaper))
    return pal


def _channels(color):
    """#rrggbb as [r, g, b]."""
    return [int(color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    """Colour a moved towards b by t (0 to 1)."""
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(_channels(a), _channels(b), strict=True))


def _format_colour(value, fmt):
    """A #rrggbb colour in one of render's formats: hex, six (sixel percentages), rgb or rgba<alpha>."""
    if fmt == "hex":
        return value.lstrip("#")
    r, g, b = _channels(value)
    if fmt == "six":
        return ";".join(str(round(v / 2.55)) for v in (r, g, b))
    if fmt == "rgb":
        return f"{r};{g};{b}"
    return f"rgba({r}, {g}, {b}, {fmt[4:]})"


def render(text, pal):
    """Fill in {{key}}. Also {{key:hex}}, {{key:rgba0.9}}, {{key:six}}, {{key:rgb}}
    and blends such as {{sea~bg@0.4}}."""
    seen = {}

    def substitute(match):
        placeholder, key, blend_with, blend_by, fmt = match[0], match[1], match[2], match[3], match[4]
        if placeholder in seen:
            return seen[placeholder]
        value = str(pal[key])
        if blend_with:
            value = mix(value, pal[blend_with], float(blend_by))
        out = _format_colour(value, fmt) if fmt else value
        seen[placeholder] = out
        return out

    return re.sub(r"\{\{(\w+)(?:~(\w+)@([\d.]+))?(?::([\w.]+))?\}\}", substitute, text)


def write_icons(root, pal, icons, name, inherits, symbolic=False):
    """Draw the icon set in a theme's colours."""
    root = pathlib.Path(root)
    kinds = sorted({path.split("/")[0] for path in icons})
    for kind in kinds:
        (root / "scalable" / kind).mkdir(parents=True, exist_ok=True)
    for path, svg in icons.items():
        (root / "scalable" / f"{path}.svg").write_text(render(svg, pal))
    dirs = [f"scalable/{kind}" for kind in kinds] + (["symbolic"] if symbolic else [])
    text = (
        f"[Icon Theme]\nName={name}\nComment=The Tern icons in the colours of the current theme\n"
        f"Inherits={inherits}\nDirectories={','.join(dirs)}\n"
    )
    contexts = {"apps": "Applications", "mimetypes": "MimeTypes", "symbolic": "Actions"}
    for folder in dirs:
        last = folder.split("/")[-1]
        context = contexts.get(last, last.capitalize())
        text += f"\n[{folder}]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext={context}\n"
    (root / "index.theme").write_text(text)


def write_gtk(root, pal, name):
    """A GTK 3 theme: adw-gtk3 with the palette on top."""
    root = pathlib.Path(root)
    (root / "gtk-3.0").mkdir(parents=True, exist_ok=True)
    base = "adw-gtk3-dark" if pal["mode"] == "dark" else "adw-gtk3"
    css = f'@import url("/usr/share/themes/{base}/gtk-3.0/gtk.css");\n'
    (root / "gtk-3.0/gtk.css").write_text(css + template("gtk.css", pal) + template("gtk3-extra.css", pal))
    (root / "index.theme").write_text(
        f"[Desktop Entry]\nType=X-GNOME-Metatheme\nName={name}\nEncoding=UTF-8\n\n"
        f"[X-GNOME-Metatheme]\nGtkTheme={name}\n"
    )


def template(name, pal):
    """One of Tern's templates, rendered with a palette."""
    return render((SYSTEM / "templates" / name).read_text(), pal)


class Sway:
    """Enough of the i3/Sway IPC protocol to send commands and listen for events."""

    MAGIC = b"i3-ipc"

    def __init__(self, path=None):
        self.path = path or os.environ["SWAYSOCK"]
        self.cmd = self._open()

    def _open(self):
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.connect(self.path)
        return sock

    @staticmethod
    def _exact(sock, size):
        buf = b""
        while len(buf) < size:
            part = sock.recv(size - len(buf))
            if not part:
                raise ConnectionError("Sway closed the connection")
            buf += part
        return buf

    @classmethod
    def _send(cls, sock, kind, payload=""):
        data = payload.encode()
        sock.sendall(cls.MAGIC + struct.pack("=II", len(data), kind) + data)

    @classmethod
    def read(cls, sock):
        """The next message on a socket, as (type, decoded JSON)."""
        head = cls._exact(sock, 14)
        size, kind = struct.unpack("=II", head[6:])
        return kind, json.loads(cls._exact(sock, size))

    def ask(self, kind, payload=""):
        self._send(self.cmd, kind, payload)
        return self.read(self.cmd)[1]

    def run(self, command):
        return self.ask(0, command)

    def outputs(self):
        return self.ask(3)

    def tree(self):
        return self.ask(4)

    def inputs(self):
        return self.ask(100)

    def subscribe(self, *events):
        """A new socket that receives the given events; read them with Sway.read."""
        sock = self._open()
        self._send(sock, 2, json.dumps(events))
        self.read(sock)
        return sock


def builtin_output(outputs):
    """The tablet's own screen, or the first active one."""
    live = [o for o in outputs if o.get("active")]
    return next((o for o in live if o["name"].startswith(("eDP", "DSI", "LVDS"))), live[0] if live else None)
