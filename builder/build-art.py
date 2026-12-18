#!/usr/bin/env python3
"""Draws everything Tern shows that is not text: logo, wallpapers, icons, boot animation, boot menu.

Runs in the builder container with the repo at /t (see `./build.sh art`) and writes assets/.

    python3 /t/builder/build-art.py [STEP...]

With no steps it runs them all: logo, wallpapers, icon_font, pixel_font, icon_set, fetch_logo,
plymouth and grub.
"""

import json
import math
import pathlib
import re
import shutil
import subprocess
import sys

from PIL import Image

# The generators sit next to this file and ternlib in the tree; neither should leave bytecode behind.
sys.path[:0] = ["/t/builder", "/t/rootfs/usr/lib/tern"]
sys.dont_write_bytecode = True
import pixels as px  # noqa: E402 (needs the path above)
import ternlib  # noqa: E402 (needs the path above)

ROOT = pathlib.Path("/t")
ternlib.SYSTEM = ROOT / "rootfs/usr/share/tern"
CACHE = ROOT / "cache"
FONTS = ROOT / "assets/fonts"
OUT = ROOT / "assets/art"
LUCIDE = CACHE / "lucide/package"

# The default theme's colours.
BG = "#15181a"
BG2 = "#1d2225"
BG3 = "#2a3135"
LINE = "#394348"
FG = "#e9eeee"
DIM = "#8e9ba0"
ACC = "#ff6b52"
SEL = "#d63a26"
SEA = "#7db4cc"

COL = {"W": FG, "S": DIM, "R": ACC, "D": SEL}

STEPS = ["logo", "wallpapers", "icon_font", "pixel_font", "icon_set", "fetch_logo", "plymouth", "grub"]


def svg2png(svg, path, w, h=None):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    size = ["-w", str(w), *(["-h", str(h)] if h else [])]
    subprocess.run(["rsvg-convert", *size, "-o", str(path)], input=svg.encode(), check=True)


def svg(body, vb="0 0 100 86"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>'


def logo():
    folder = OUT / "logo"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "tern.svg").write_text(svg(px.rects(px.MARK, COL, 4, 8, 26), "0 0 100 100"))
    ink = {"W": "#16191b", "S": "#5c6a70", "R": SEL}
    (folder / "tern-ink.svg").write_text(svg(px.rects(px.MARK, ink, 4, 8, 26), "0 0 100 100"))
    tile = f'<rect x="3" y="3" width="58" height="58" rx="16" fill="{BG3}"/>' + px.rects(px.MARK, COL, 2, 11, 20)
    (folder / "tern-tile.svg").write_text(svg(tile, "0 0 64 64"))
    svg2png(svg(tile, "0 0 64 64"), folder / "tern-256.png", 256)


def wallpapers():
    px.wallpapers(OUT / "wallpapers")


# Launcher tiles for Tern's own commands: command -> Lucide glyph.
CMD = {
    "wifi": "wifi",
    "bluetooth": "bluetooth",
    "lock": "lock",
    "suspend": "moon",
    "power": "power",
    "restart": "rotate-ccw",
    "screenshot": "crop",
    "screen": "monitor",
    "nightlight": "sunset",
    "theme": "palette",
    "keyboard": "keyboard",
    "keys": "command",
    "tablet": "tablet",
    "rotate": "rotate-cw-square",
    "update": "refresh-cw",
    "install": "hard-drive-download",
    "clipboard": "clipboard-list",
    "sound": "sliders-horizontal",
    "welcome": "compass",
    "settings": "settings",
    "files": "folder",
    "editor": "file-pen-line",
    "terminal": "square-terminal",
    "logout": "log-out",
    "monitor": "activity",
    "wallpaper": "image",
    "safe": "shield",
}
# The bar's icon font: name in icons.json -> Lucide glyph.
BAR = {
    "wifi": "wifi",
    "wifi3": "wifi",
    "wifi2": "wifi-high",
    "wifi1": "wifi-low",
    "wifi0": "wifi-zero",
    "wifioff": "wifi-off",
    "ethernet": "ethernet-port",
    "bluetooth": "bluetooth",
    "btoff": "bluetooth-off",
    "bton": "bluetooth-connected",
    "vol2": "volume-2",
    "vol1": "volume-1",
    "vol0": "volume",
    "mute": "volume-x",
    "headphones": "headphones",
    "sun": "sun",
    "sundim": "sun-dim",
    "power": "power",
    "keyboard": "keyboard",
    "batfull": "battery-full",
    "batmid": "battery-medium",
    "batlow": "battery-low",
    "batempty": "battery",
    "batcharge": "battery-charging",
    "batwarn": "battery-warning",
    "lock": "lock",
    "moon": "moon",
    "restart": "rotate-ccw",
    "arrow": "arrow-right",
    "logout": "log-out",
    "back": "delete",
    "shift": "arrow-big-up",
    "enter": "corner-down-left",
    "eye": "eye",
    "tablet": "tablet",
    "search": "search",
    "check": "check",
    "user": "user",
    "chevron": "chevron-left",
    "bell": "bell",
    "record": "circle",
    "clipboard": "clipboard",
    "unlock": "lock-open",
    "globe": "globe",
    "hide": "keyboard-off",
    "update": "circle-arrow-down",
}


def draw_square_run(pen, x0, x1, top, unit):
    """One run of pixels in a glyph: a rectangle from x0 to x1, one unit tall, hanging from top."""
    pen.moveTo((x0, top - unit))
    pen.lineTo((x0, top))
    pen.lineTo((x1, top))
    pen.lineTo((x1, top - unit))
    pen.closePath()


def icon_font():
    """Tern Icons: the bar's Lucide glyphs on private-use code points, plus the small bird."""
    from fontTools import subset
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

    css = (LUCIDE / "font/lucide.css").read_text()
    lucide_code = {
        m[0]: int(m[1], 16) for m in re.findall(r'\.icon-([a-z0-9-]+)::?before\s*\{\s*content:\s*"\\([0-9a-f]+)"', css)
    }
    missing = [glyph for glyph in BAR.values() if glyph not in lucide_code]
    if missing:
        sys.exit(f"missing lucide glyphs: {missing}")
    font = TTFont(LUCIDE / "font/lucide.ttf")
    for table in ("GSUB", "GPOS", "GDEF"):
        if table in font:
            del font[table]
    options = subset.Options()
    options.glyph_names = False
    options.notdef_outline = True
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes={lucide_code[glyph] for glyph in BAR.values()})
    subsetter.subset(font)

    old_cmap = font.getBestCmap()
    codepoints, cmap = {}, {}
    for i, (name, glyph) in enumerate(BAR.items()):
        codepoints[name] = 0x100000 + i
        cmap[codepoints[name]] = old_cmap[lucide_code[glyph]]

    upm, asc, desc = font["head"].unitsPerEm, font["hhea"].ascent, font["hhea"].descent
    pen = TTGlyphPen(None)
    unit = upm / 11
    top = round((asc + desc) / 2 / unit + 3.5) * unit  # drawn at 22 px, so two screen pixels each
    for r, row in enumerate(px.SMALL):
        for m in re.finditer("W+", row):
            draw_square_run(pen, m.start() * unit, m.end() * unit, top - r * unit, unit)
    font.setGlyphOrder([*font.getGlyphOrder(), "tern"])
    font["glyf"]["tern"] = pen.glyph()
    font["hmtx"]["tern"] = (upm, 0)
    codepoints["tern"] = 0x100000 + len(BAR)
    cmap[codepoints["tern"]] = "tern"

    # Lucide sits wholly above the baseline, so next to text its middle is far above the middle of the digits.
    # Move every icon down to the digits' middle (the bar draws icons at 118% of the text size), and keep the
    # line box balanced around the new middle so an icon on its own still centres.
    sans = TTFont(FONTS / "TernSans-Medium.ttf")
    mid = round(sans["OS/2"].sCapHeight / sans["head"].unitsPerEm * upm / 2 / 1.18)
    drop = round((asc + desc) / 2) - mid
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours > 0:
            glyph.coordinates.translate((0, -drop))
            glyph.recalcBounds(glyf)
    half = (asc - desc) // 2
    font["hhea"].ascent, font["hhea"].descent = mid + half, -(half - mid)
    os2 = font["OS/2"]
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = mid + half, -(half - mid), 0
    os2.usWinAscent, os2.usWinDescent = mid + half + 60, half - mid + 60

    subtable = CmapSubtable.newSubtable(12)
    subtable.platformID, subtable.platEncID, subtable.language = 3, 10, 0
    subtable.reserved, subtable.length, subtable.nGroups = 0, 0, 0
    subtable.cmap = cmap
    font["cmap"].tables = [subtable]
    for record in font["name"].names:
        if record.nameID in (1, 4, 16):
            record.string = "Tern Icons"
        if record.nameID == 6:
            record.string = "TernIcons"
    font.save(FONTS / "TernIcons.ttf")
    (OUT / "icons.json").write_text(json.dumps({name: chr(cp) for name, cp in codepoints.items()}))


def pixel_font():
    """Tern Pixel: the clock digits and the letters of the name. 12 art pixels to the em."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    unit = 100
    names = {char: {":": "colon"}.get(char, f"g{char}") for char in px.FONT}
    glyphs = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}
    advances = {".notdef": (6 * unit, 0), "space": (6 * unit, 0)}
    for char, rows in px.FONT.items():
        pen = TTGlyphPen(None)
        for r, row in enumerate(rows):
            for m in re.finditer("#+", row):
                draw_square_run(pen, m.start() * unit, m.end() * unit, (10 - r) * unit, unit)
        glyphs[names[char]] = pen.glyph()
        advances[names[char]] = ((len(rows[0]) + 2) * unit, 0)
    builder = FontBuilder(12 * unit, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(
        {
            32: "space",
            **{ord(char): name for char, name in names.items()},
            **{ord(char.lower()): name for char, name in names.items() if char.isalpha()},
        }
    )
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics(advances)
    builder.setupHorizontalHeader(ascent=11 * unit, descent=-unit)
    builder.setupNameTable({"familyName": "Tern Pixel", "styleName": "Regular"})
    builder.setupOS2(sTypoAscender=11 * unit, sTypoDescender=-unit, usWinAscent=11 * unit, usWinDescent=unit)
    builder.setupPost()
    builder.save(FONTS / "TernPixel.ttf")


def icon_set():
    """Templates for `tern theme` (icon-set.json), the recolourable symbols, and the set in the default colours."""
    from icons import Maker
    from ternlib import palette, render, write_icons

    maker = Maker(CACHE)
    maker.check()
    themed = maker.themed()
    for command, glyph in CMD.items():
        themed[f"apps/tern-{command}"] = maker.tile(glyph, "{{bg3}}", "{{fg}}", 35)
    logo_tile = (OUT / "logo/tern-tile.svg").read_text()
    themed["apps/tern"] = logo_tile.replace(BG3, "{{bg3}}").replace(FG, "{{fg}}").replace(ACC, "{{accent}}")
    (OUT / "icon-set.json").write_text(json.dumps(themed, separators=(",", ":")))

    root = OUT / "icons/Tern"
    shutil.rmtree(OUT / "icons", ignore_errors=True)
    write_icons(root, palette("tern"), themed, "Tern", "Adwaita,hicolor", symbolic=True)
    symbolic = root / "symbolic"
    symbolic.mkdir(parents=True)
    for name, body in maker.symbolic().items():
        (symbolic / f"{name}-symbolic.svg").write_text(body)
    hicolor = OUT / "icons/hicolor/scalable/apps"
    hicolor.mkdir(parents=True)
    for name in [*(f"tern-{command}" for command in CMD), "tern"]:
        (hicolor / f"{name}.svg").write_text(render(themed[f"apps/{name}"], palette("tern")))
    print(len(themed), "themed icons,", len(maker.symbolic()), "symbols")


def centred(rows, width):
    """Pad every row with empty pixels on both sides to the given width."""
    pad = (width - len(rows[0])) // 2
    return ["." * pad + row + "." * (width - pad - len(row)) for row in rows]


def sixel(rows, keys, colours):
    """A grid as a sixel image. Colour i draws key i and its value is the theme placeholder for colour i."""
    width, height = len(rows[0]), len(rows)
    out = f'\x1bP0;1;0q"1;1;{width};{height}' + "".join(f"#{i};2;{{{{{name}:six}}}}" for i, name in enumerate(colours))
    for y in range(0, height, 6):
        band = rows[y : y + 6]
        for i, key in enumerate(keys):
            if not any(key in row for row in band):
                continue
            bits = [sum((row[x] == key) << n for n, row in enumerate(band)) for x in range(width)]
            run = ""
            x = 0
            while x < width:
                end = x
                while end < width and bits[end] == bits[x]:
                    end += 1
                char = chr(63 + bits[x])
                run += f"!{end - x}{char}" if end - x > 3 else char * (end - x)
                x = end
            out += f"#{i}" + re.sub(r"(!\d+)?\?+$", "", run) + "$"  # trailing blanks need not be drawn
        out += "-"
    return out.rstrip("-") + "\x1b\\"


def fetch_logo():
    """Sixel image whose colour table is filled in by `tern theme`, and plain versions for other terminals."""
    big = ["".join(c * 2 for c in row) for row in px.MARK for _ in (0, 1)]
    name = px.word()
    width = max(len(big[0]), len(name[0]))
    grid = centred(big, width) + ["." * width] * 4 + centred(name, width)
    scale = 4
    rows = ["".join(c * scale for c in row) for row in grid for _ in range(scale)]
    (OUT / "logo.six").write_text(sixel(rows, "WSRD", ("fg", "dim", "accent", "sel")))
    # Other terminals: the bird over the wordmark, and the wordmark alone for the welcome screen.
    width = len(name[0])
    small = centred(px.MARK, width)
    (OUT / "logo.ans").write_text(px.text_art(small + ["." * width] * 2 + name))
    (OUT / "word.ans").write_text(px.text_art(name))
    print("fetch logo", len(rows[0]), len(rows))


def plymouth():
    """The boot splash: the wordmark, a flying bird, the progress bar and the password entry."""
    folder = OUT / "plymouth"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    px.image(px.word(), COL, 5).save(folder / "word.png")
    frames = 12  # one full wing beat
    for i in range(frames):
        angle = i / frames * 2 * math.pi
        lift = round(1.3 - 1.2 * math.sin(angle))
        bird = px.flap(0.1 + 0.9 * math.cos(angle)) if i else px.flap(1)
        px.image((["." * 21] * lift + bird + ["." * 21] * 3)[:21], COL, 9).save(folder / f"bird-{i:02d}.png")

    def bar(w, h, color):
        return svg(f'<rect width="{w}" height="{h}" fill="{color}"/>', f"0 0 {w} {h}")

    svg2png(bar(216, 9, BG3), folder / "track.png", 216)
    svg2png(bar(216, 9, ACC), folder / "fill.png", 216)
    entry = f'<rect x="1" y="1" width="338" height="44" rx="11" fill="{BG2}" stroke="{ACC}" stroke-width="2"/>'
    svg2png(svg(entry, "0 0 340 46"), folder / "entry.png", 340)
    svg2png(svg(f'<circle cx="5" cy="5" r="5" fill="{FG}"/>', "0 0 10 10"), folder / "bullet.png", 10)


def grub():
    """The boot menu: background, fonts and the frame of the selected row."""
    folder = OUT / "grub"
    folder.mkdir(parents=True, exist_ok=True)
    background = Image.new("RGB", (1366, 768), BG)
    for grid, k, y in ((px.MARK, 10, 96), (px.word(), 4, 244)):
        art = px.image(grid, COL, k)
        background.paste(art, ((1366 - art.width) // 2, y), art)
    background.save(folder / "background.png", optimize=True)
    for family, style, size in [("Sans", "Regular", 16), ("Sans", "Medium", 20), ("Mono", "Regular", 16)]:
        out = f"tern-{family.lower()}-{style.lower()}-{size}.pf2".replace("mono-regular", "mono")
        font_name = f"Tern {family}" + (" Medium" if style == "Medium" else "")
        source = FONTS / f"Tern{family}-{style}.ttf"
        subprocess.run(
            ["grub-mkfont", "-s", str(size), "-n", font_name, "-o", str(folder / out), str(source)], check=True
        )

    # The selected row is a rounded rectangle cut into nine pieces, so GRUB can stretch it to any size.
    corner = 9
    svg2png(svg(f'<rect width="48" height="48" rx="9" fill="{SEL}"/>', "0 0 48 48"), folder / "_s.png", 48)
    selected = Image.open(folder / "_s.png")
    columns = {"w": (0, corner), "c": (corner, 48 - corner), "e": (48 - corner, 48)}
    lines = {"n": (0, corner), "c": (corner, 48 - corner), "s": (48 - corner, 48)}
    for y_key, (y0, y1) in lines.items():
        for x_key, (x0, x1) in columns.items():
            piece = {"nc": "n", "sc": "s", "cw": "w", "ce": "e", "cc": "c"}.get(y_key + x_key, y_key + x_key)
            selected.crop((x0, y0, x1, y1)).save(folder / f"select_{piece}.png")
            # GRUB lines text up inside a row's frame, so unselected rows get a clear frame of the same size.
            Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)).save(folder / f"item_{piece}.png")
    (folder / "_s.png").unlink()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for step in sys.argv[1:] or STEPS:
        globals()[step]()


if __name__ == "__main__":
    main()
