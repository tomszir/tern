"""Pixel art for Tern: the bird, the wordmark, the clock digits and the wallpapers.

Art is drawn on a W x H grid and scaled up by a whole number, so one art pixel is always a whole
number of screen pixels. Small art is a grid: a list of equal-length strings, one character per
art pixel, where "." is empty and letters name colours (W text, S shade, R accent, D dark accent).

Every wallpaper is drawn from fixed random seeds, and the order of the random draws is part of the
picture: reorder them and the committed wallpapers change.
"""

import io
import subprocess

import numpy as np
from PIL import Image

W, H = 342, 192
SCALE = 4  # 4x4 screen pixels each, which fills 1366x768 exactly

# Left half of the mark, the bird seen from below; the right half is its mirror image.
HALF = [
    "WWW........",
    "SWWWW......",
    ".SWWWWW....",
    "...SWWWW...",
    "....SWWWW..",
    ".....SWWWWW",
    "......SWWWW",
    ".......SWWW",
    "........SWW",
    ".........RR",
    ".........RR",
    "..........R",
]


def mirrored(rows):
    """Each row followed by its own mirror image, sharing the middle column."""
    return [row + row[-2::-1] for row in rows]


MARK = mirrored(HALF)
# For the bar, 2 px per art pixel.
SMALL = mirrored(["WW....", "WWWW..", ".WWWW.", "..WWWW", "...WWW", "....WW", ".....W"])

# The clock digits and the letters of the name, for the Tern Pixel font.
FONT = {
    letter: rows.split()
    for letter, rows in {
        "T": "######## ######## ...##... ...##... ...##... ...##... ...##... ...##... ...##... ...##...",
        "E": "####### ####### ##..... ##..... ######. ######. ##..... ##..... ####### #######",
        "R": "######. ####### ##...## ##...## ####### ######. ##.###. ##..##. ##...## ##...##",
        "N": "###...## ###...## ####..## ####..## ##.##.## ##.##.## ##..#### ##..#### ##...### ##...###",
        "0": ".#####. ####### ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.",
        "1": "..###.. .####.. .####.. ...##.. ...##.. ...##.. ...##.. ...##.. .###### .######",
        "2": ".#####. ####### ##...## .....## ...#### ..####. ###.... ##..... ####### #######",
        "3": "######. ####### .....## .....## ..##### ..##### .....## .....## ####### ######.",
        "4": "##...## ##...## ##...## ##...## ####### ####### .....## .....## .....## .....##",
        "5": "####### ####### ##..... ##..... ######. ####### .....## ##...## ####### .#####.",
        "6": ".#####. ####### ##..... ##..... ######. ####### ##...## ##...## ####### .#####.",
        "7": "####### ####### .....## ....### ...###. ...##.. ..###.. ..##... ..##... ..##...",
        "8": ".#####. ####### ##...## ##...## .#####. ####### ##...## ##...## ####### .#####.",
        "9": ".#####. ####### ##...## ##...## ####### .###### .....## .....## ####### .#####.",
        ":": ".. .. ## ## .. .. ## ## .. ..",
    }.items()
}


def _bold_n():
    """The wordmark's N: two uprights joined by a diagonal that steps one column every three rows."""
    rows = []
    for y in range(12):
        row = ["W"] * 3 + ["."] * 4 + ["W"] * 3
        if 1 <= y <= 10:
            column = 3 + (y - 1) // 3
            row[column] = row[column + 1] = "W"
        rows.append("".join(row))
    return rows


# The wordmark's own letters: three pixels thick, twelve tall.
BOLD = {
    "T": ["WWWWWWWWW"] * 3 + ["...WWW..."] * 9,
    "E": ["WWWWWWWW"] * 3 + ["WWW....."] * 2 + ["WWWWWWW."] * 2 + ["WWW....."] * 2 + ["WWWWWWWW"] * 3,
    "R": [
        "WWWWWWWW.",
        "WWWWWWWWW",
        "WWW...WWW",
        "WWW...WWW",
        "WWW...WWW",
        "WWWWWWWWW",
        "WWWWWWWW.",
        "WWW.WWW..",
        "WWW..WWW.",
        "WWW..WWW.",
        "WWW...WWW",
        "WWW...WWW",
    ],
    "N": _bold_n(),
}
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def word(text="TERN", gap=2):
    """The wordmark: white melting into the accent like the sun on the wallpaper, cut by the same slits,
    with a dark drop shadow. W is the text colour, R the accent and D the darker accent."""
    rows = [""] * 12
    for i, letter in enumerate(text):
        for y in range(12):
            rows[y] += ("." * gap if i else "") + BOLD[letter][y]

    fade_top, fade_bottom = 4, 11  # the accent takes over between these rows

    def melt(x, y, cell):
        if cell != "W":
            return cell
        share = min(1, max(0, (y - fade_top) / (fade_bottom - fade_top)))
        return "R" if BAYER4[y % 4][x % 4] / 16 < share else "W"

    rows = ["".join(melt(x, y, cell) for x, cell in enumerate(row)) for y, row in enumerate(rows)]
    rows = ["." * len(row) if y in (8, 10) else row for y, row in enumerate(rows)]

    shadowed = [list(row + ".") for row in rows] + [list("." * (len(rows[0]) + 1))]
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            if cell != "." and shadowed[y + 1][x + 1] == ".":
                shadowed[y + 1][x + 1] = "D"
    return ["".join(row) for row in shadowed]


def rects(grid, colors, k=1.0, x=0.0, y=0.0):
    """Grid as SVG: one rectangle per run, so any size stays sharp. Each art pixel is k units, from (x, y)."""
    out = ""
    for r, row in enumerate(grid):
        start = 0
        while start < len(row):
            end = start
            while end < len(row) and row[end] == row[start]:
                end += 1
            if row[start] in colors:
                out += (
                    f'<rect x="{x + start * k:g}" y="{y + r * k:g}" width="{(end - start) * k:g}" height="{k:g}"'
                    f' fill="{colors[row[start]]}"/>'
                )
            start = end
    return f'<g shape-rendering="crispEdges">{out}</g>'


def image(grid, colors, k):
    """Grid as an RGBA image, k screen pixels to the art pixel."""
    im = Image.new("RGBA", (len(grid[0]), len(grid)))
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell in colors:
                im.putpixel((x, y), (*bytes.fromhex(colors[cell][1:]), 255))
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def _sgr(colours, keys):
    """The escape sequence that sets a (foreground, background) pair, or resets with (None, None)."""
    if colours == (None, None):
        return "\x1b[0m"
    fg, bg = colours
    out = "\x1b[0;38;2;{{" + keys[fg] + ":rgb}}"
    if bg:
        out += ";48;2;{{" + keys[bg] + ":rgb}}"
    return out + "m"


def text_art(grid, keys=None):
    """Half blocks for terminals, two art pixels to a character, with 24-bit colours left as theme placeholders."""
    keys = keys or {"W": "fg", "S": "dim", "R": "accent", "D": "sel"}
    if len(grid) % 2:
        grid = [*grid, "." * len(grid[0])]
    lines = []
    for upper_row, lower_row in zip(grid[::2], grid[1::2], strict=True):
        line, state = "", (None, None)
        for upper, lower in zip(upper_row, lower_row, strict=False):
            if upper == lower == ".":
                want, char = (None, None), " "
            elif upper == lower or lower == ".":
                want, char = (upper, None), "█" if upper == lower else "▀"
            elif upper == ".":
                want, char = (lower, None), "▄"
            else:
                want, char = (upper, lower), "▀"
            # A space shows only the background, so it needs no change while none is set.
            if want != state and not (char == " " and state[1] is None):
                line += _sgr(want, keys)
                state = want
            line += char
        lines.append(line.rstrip(" ") + "\x1b[0m")
    return "\n".join(lines) + "\n"


def flap(p):
    """The mark with its wings turned: p = 1 is the logo, -1 fully down."""
    if p > 0.97:
        return MARK + ["." * 21] * 7
    grid = [["."] * 21 for _ in range(19)]
    for column in range(11):
        if column >= 9:  # body and bill stay put
            cells = [(y, HALF[y][column]) for y in range(12) if HALF[y][column] != "."]
        else:
            reach = (9 - column) / 9  # 1 at the wing tip, 0 at the body
            top = round(5.2 - reach * (5.4 * p - 1.6 * (1 - p * p)) + 0.35 * reach * reach * (1 - p))
            depth = 3 if column < 6 else 4
            cells = [(top + i, "S" if i == depth - 1 else "W") for i in range(depth)]
        for y, cell in cells:
            if 0 <= y < 19:
                grid[y][column] = grid[y][20 - column] = cell
    return ["".join(row) for row in grid]


def _bayer_matrix():
    """The 8x8 ordered-dithering matrix, values 0 to 63."""
    matrix = np.array([[0]])
    for _ in range(3):
        matrix = np.block([[4 * matrix, 4 * matrix + 2], [4 * matrix + 3, 4 * matrix + 1]])
    return matrix


# Whole-picture arrays: the dithering threshold of every pixel, and every pixel's row and column.
bayer = np.tile((_bayer_matrix() + 0.5) / 64, (H // 8 + 1, W // 8 + 1))[:H, :W]
yy, xx = np.mgrid[0:H, 0:W]


def rgb(color):
    return np.array(list(bytes.fromhex(color.lstrip("#"))), np.uint8)


def ramp(field, colors, soft=1.0):
    """Ordered dithering between neighbouring colours."""
    position = np.clip(field, 0, 0.9999) * (len(colors) - 1)
    index = np.floor(position).astype(int)
    fraction = (position - index - 0.5) / max(soft, 1e-3) + 0.5
    return np.stack([rgb(c) for c in colors])[np.minimum(index + (fraction > bayer), len(colors) - 1)]


def noise(seed, sx, sy, octaves=3):
    """Smooth value noise over the whole picture, 0 to 1; sx and sy set the size of the first octave's blobs."""
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W))
    amplitude = 1
    total = 0
    for _ in range(octaves):
        lattice = rng.random((int(H / sy) + 3, int(W / sx) + 3))
        y = yy / sy
        x = xx / sx
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = y - yi, x - xi
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        upper = lattice[yi, xi] * (1 - fx) + lattice[yi, xi + 1] * fx
        lower = lattice[yi + 1, xi] * (1 - fx) + lattice[yi + 1, xi + 1] * fx
        out += amplitude * (upper * (1 - fy) + lower * fy)
        total += amplitude
        amplitude *= 0.5
        sx /= 2
        sy /= 2
        sx, sy = max(sx, 1), max(sy, 1)
    return out / total


def put(im, mask, color):
    """Paint the masked pixels in one colour, or take them from a picture of the same size."""
    im[mask] = rgb(color) if isinstance(color, str) else color[mask]


def sprite(im, svg_body, box, x, y, w, h):
    """Draw SVG into the picture at (x, y), w by h art pixels, hard-edged."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" width="{w}" height="{h}"'
        f' shape-rendering="crispEdges">{svg_body}</svg>'
    )
    png = subprocess.run(["rsvg-convert"], input=svg.encode(), capture_output=True, check=True).stdout
    pixels = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))
    y0, x0 = max(y, 0), max(x, 0)
    pixels = pixels[y0 - y : H - y, x0 - x : W - x]
    solid = pixels[..., 3] > 127
    im[y0 : y0 + pixels.shape[0], x0 : x0 + pixels.shape[1]][solid] = pixels[..., :3][solid]


def stamp(im, rows, x, y, colors):
    """Copy a small grid into the picture, clipped to its edges."""
    for j, row in enumerate(rows):
        for i, cell in enumerate(row):
            if cell in colors and 0 <= y + j < H and 0 <= x + i < W:
                im[y + j, x + i] = rgb(colors[cell])


def big_tern(wing, shade, cap, bill):
    """The tern in flight on the sea wallpapers, as SVG paths in a 1190 x 820 box at (40, 100)."""
    paths = [
        ("M60 140Q430 120 660 400Q760 520 800 560L716 640Q600 500 470 380Q300 220 60 140Z", wing),
        ("M60 140Q300 220 470 380Q600 500 716 640L690 655Q540 520 420 415Q270 270 60 140Z", shade),
        ("M716 640Q700 520 800 450Q900 300 1210 120Q1010 330 930 520Q900 600 850 640Z", wing),
        ("M1210 120Q960 290 850 470Q820 530 850 640Q900 600 930 520Q1010 330 1210 120Z", shade),
        (
            "M716 640Q610 700 470 820Q600 760 690 742Q560 820 500 900Q660 800 770 740Q880 690 930 610"
            "Q960 540 905 505Q840 480 790 530Q750 570 716 640Z",
            wing,
        ),
        (
            "M690 742Q790 720 850 660Q900 610 915 560Q950 600 900 650Q850 710 770 740Q660 800 500 900Q560 820 690 742Z",
            shade,
        ),
        ("M905 505Q975 520 978 590Q940 575 895 585Q850 590 820 560Q840 490 905 505Z", cap),
        ("M970 556Q1040 580 1084 636Q1010 632 960 606Z", bill),
    ]
    return "".join(f'<path d="{d}" fill="{fill}"/>' for d, fill in paths)


GULLS = [["W...W", ".W.W.", "..W.."], ["WW...WW", "..W.W..", "...W..."], ["W.W", ".W."]]


def sea(im, horizon, colors, glint, seed, calm=1.0):
    """Water below the horizon, with broken lines of light that grow longer towards the viewer."""
    rng = np.random.default_rng(seed)
    depth = (yy - horizon) / (H - horizon)
    below = yy >= horizon
    put(im, below, ramp(depth * 0.9 + 0.12 * (noise(seed, 60, 5) - 0.5), colors, 0.8))
    for y in range(horizon + 1, H):
        t = (y - horizon) / (H - horizon)
        x = -int(rng.integers(0, 30))
        if y % (1 + int(t * 3.2)):
            continue
        while x < W:
            length = int(2 + t * 14 * rng.random() * calm + rng.integers(0, 3))
            color = glint[min(int(t * len(glint)), len(glint) - 1)]
            if rng.random() < 0.55:
                im[y, max(x, 0) : max(x + length, 0)] = rgb(color)
            x += length + int(4 + rng.random() * (12 + 26 * t))


def sun(im, cx, cy, rad, color, horizon, slits=True, rim=None):
    """A disc above the horizon, optionally cut by slits and lit on one edge."""
    disc = (xx - cx) ** 2 + (yy - cy) ** 2 <= rad * rad
    if slits:
        for y, h in ((cy + rad * 0.12, 1), (cy + rad * 0.32, 1), (cy + rad * 0.5, 2), (cy + rad * 0.68, 2)):
            disc &= ~((yy >= int(y)) & (yy < int(y) + h))
    disc &= yy < horizon
    put(im, disc, color)
    if rim:
        put(im, disc & ((xx - cx + 3) ** 2 + (yy - cy + 3) ** 2 > (rad - 1) ** 2) & (bayer > 0.45), rim)


def reflection(im, cx, rad, horizon, color, far, seed):
    """The sun's broken reflection on the water."""
    rng = np.random.default_rng(seed)
    for y in range(horizon + 1, H - 4):
        t = (y - horizon) / (H - horizon)
        if (y % 2 and rng.random() < 0.55) or rng.random() < t * 0.75:
            continue
        half_width = rad * (0.95 - 0.55 * t) * (0.45 + 0.75 * rng.random())
        x = cx + (rng.random() - 0.5) * rad * (0.25 + 0.6 * t)
        im[y, max(int(x - half_width), 0) : int(x + half_width)] = rgb(color if t < 0.45 else far)


def coast(im, xs, ys, base, rock, seed, light=1):
    """Cliff silhouette with a lit and a dithered dark side. Returns its mask and its top edge."""
    top = np.interp(np.arange(W), xs, ys, left=999, right=999)
    rng = np.random.default_rng(seed)
    jag = np.repeat(rng.integers(-2, 3, W // 3 + 1), 3)[:W]
    top = np.where(top < 900, top + jag * (top < base - 3), 999)
    land = (yy >= top[None]) & (yy < base)
    slope = np.convolve(np.gradient(np.where(top < 900, top, base)), np.ones(7) / 7, "same")
    shade = 0.5 - light * 0.16 * slope[None] + 0.5 * (noise(seed, 7, 22) - 0.5) - 0.25 * (yy - top[None]) / 40
    put(im, land, ramp(shade, rock, 0.75))
    return land, top


def scene_sea(sky, sun_c, sun_rim, seas, glint, refl, far, rocks, birds, bird_shade, cap, bill, stars, clouds):
    """The default wallpaper: a setting sun over the sea, cliffs on both sides and a tern flying past."""
    horizon = 126
    im = np.zeros((H, W, 3), np.uint8)
    im[:] = ramp((yy / horizon) ** 1.15 + 0.10 * (noise(7, 90, 14) - 0.5), sky)
    if stars:
        rng = np.random.default_rng(5)
        for _ in range(60):
            # In this order: row, colour, column.
            y = int(rng.integers(2, 62))
            color = stars if rng.random() < 0.4 else sky[min(2, len(sky) - 1)]
            x = int(rng.integers(0, W))
            im[y, x] = rgb(color)
    sun(im, 252, 108, 40, sun_c, horizon, True, sun_rim)
    band = np.exp(-(((yy - 84) / 15) ** 2)) + 0.8 * np.exp(-(((yy - 40) / 9) ** 2))
    cloud = noise(21, 70, 7, 4) * band
    put(im, (cloud > 0.56) & (yy < horizon), clouds[0])
    put(im, (cloud > 0.61) & (yy < horizon) & (np.roll(cloud, 2, 0) > 0.56), clouds[1])
    sea(im, horizon, seas, glint, 11)
    reflection(im, 252, 40, horizon, refl, far, 9)
    coast(im, [296, 302, 309, 318, 326, 341], [126, 100, 92, 95, 78, 74], horizon + 3, rocks, 3, -1)
    coast(im, [279, 283, 288, 292], [127, 112, 110, 127], horizon + 2, rocks, 4, -1)
    coast(im, [0, 14, 30, 46, 60], [112, 110, 116, 119, 127], horizon + 2, rocks, 8, 1)
    rng = np.random.default_rng(2)
    for x0, x1, y0, y1 in ((303, 341, 84, 118), (280, 291, 114, 124)):  # birds nesting on the cliffs
        for _ in range(16):
            y = int(rng.integers(y0, y1))
            x = int(rng.integers(x0, x1))
            im[y, x] = rgb(birds)
    for x in range(279, W, 1):  # surf at the foot of the cliffs
        if rng.random() < 0.55:
            im[horizon + 2 + (x % 5 == 0), x] = rgb(glint[0])
    for x, y, kind in ((198, 34, 1), (214, 27, 0), (229, 39, 2), (184, 45, 2), (243, 22, 2), (206, 52, 2)):
        stamp(im, GULLS[kind], x, y, {"W": birds})
    sprite(im, big_tern(birds, bird_shade, cap, bill), "40 100 1190 820", 6, 10, 118, 81)
    return im


def lighthouse(im):
    """The lighthouse and its keeper's cottage on the skerry."""
    for y in range(62, 103):
        half = 4 + (y - 62) // 14
        im[y, 244 - half : 244 + half] = rgb("#dbe3dd")
        im[y, 244 + half - 3 : 244 + half] = rgb("#93a3a5")
        if (y - 66) // 9 % 2 == 0 and y > 66:  # red bands
            im[y, 244 - half : 244 + half] = rgb("#d0583f")
            im[y, 244 + half - 3 : 244 + half] = rgb("#96402f")
    im[60:62, 238:251] = rgb("#242c2f")
    im[53:60, 240:249] = rgb("#242c2f")
    im[54:60, 242:247] = rgb("#ffe6ae")
    im[50:53, 241:248] = rgb("#d0583f")
    im[48:50, 243:246] = rgb("#d0583f")
    im[94:103, 254:266] = rgb("#c5cfca")
    im[94:103, 262:266] = rgb("#93a3a5")
    im[90:94, 253:267] = rgb("#96402f")
    im[97:100, 257:259] = rgb("#ffe6ae")


def scene_skerry():
    """Night by the sea: a moon, a rocky skerry with a lighthouse, and its beam across the sky."""
    horizon = 130
    im = np.zeros((H, W, 3), np.uint8)
    sky = ["#1b2124", "#263033", "#35474b", "#506b6d", "#7b9a95", "#aebfae"]
    im[:] = ramp((yy / horizon) ** 1.3 + 0.12 * (noise(3, 110, 16) - 0.5), sky)
    rng = np.random.default_rng(8)
    for _ in range(70):
        # In this order: colour, row, column.
        color = "#93a3a5" if rng.random() < 0.6 else "#dbe3dd"
        y = int(rng.integers(1, 66))
        x = int(rng.integers(0, W))
        im[y, x] = rgb(color)
    sun(im, 50, 24, 17, "#e8e4d0", horizon, False, "#c4c9b4")
    for x, y, q in ((45, 19, 2), (55, 28, 3), (48, 32, 2), (58, 18, 1)):  # craters
        put(im, (xx - x) ** 2 + (yy - y) ** 2 <= q * q, "#cfd0bb")
    cloud = noise(14, 80, 6, 4) * np.exp(-(((yy - 92) / 17) ** 2))
    put(im, (cloud > 0.55) & (yy < horizon), "#506b6d")
    put(im, (cloud > 0.62) & (yy < horizon), "#7b9a95")
    beam = (xx < 241) & (np.abs(yy - 57) < (241 - xx) * 0.085 + 1)
    put(im, beam & (bayer < 0.34 * np.clip(1 - (241 - xx) / 230, 0, 1) + 0.06), "#f3d9a0")
    coast(im, [0, 40, 90, 130, 170], [124, 119, 122, 125, 131], horizon + 1, ["#35474b", "#41575a"], 6)
    sea(im, horizon, ["#4b6a6c", "#37504f", "#2a3c3f", "#20292c"], ["#9fd0c7", "#7fb8ae", "#5b8681"], 13)
    rock = ["#171c1e", "#242c2f", "#333f43", "#47565a", "#65767b"]
    skerry, top = coast(
        im,
        [168, 180, 196, 214, 232, 250, 262, 280, 296, 312, 330, 341],
        [152, 138, 128, 119, 104, 100, 110, 106, 120, 122, 134, 140],
        154,
        rock,
        12,
        1,
    )
    below_top = yy - top[None]
    put(im, skerry & (below_top < 7 * noise(31, 12, 60) + 1.2) & (noise(17, 9, 9) > 0.46), "#e9ab4a")  # lichen
    put(
        im,
        skerry & (below_top >= 2) & (below_top < 9 * noise(31, 12, 60)) & (noise(18, 7, 7) > 0.6),
        "#b0762c",
    )
    for x in range(164, W):  # foam around the skerry
        if rng.random() < 0.8:
            h = int(rng.integers(0, 3))
            im[153 - h : 155, x] = rgb("#dbe3dd" if rng.random() < 0.6 else "#9fd0c7")
    lighthouse(im)
    for x, y, kind in ((130, 62, 1), (146, 54, 0), (118, 72, 2), (160, 66, 2), (284, 60, 0), (300, 70, 2)):
        stamp(im, GULLS[kind], x, y, {"W": "#dbe3dd"})
    return im


DAMSON_BRANCH = (
    '<g fill="none" stroke-linecap="round" stroke="#2d1b2e">'
    '<path d="M350 8Q300 22 262 20T190 44" stroke-width="7"/>'
    '<path d="M276 20Q262 44 238 58" stroke-width="4"/>'
    '<path d="M316 16Q306 46 312 66" stroke-width="4"/>'
    '<path d="M226 30Q214 22 200 10" stroke-width="3"/></g>'
    '<g fill="none" stroke-linecap="round" stroke="#5f4160">'
    '<path d="M350 6Q300 20 262 18T194 41" stroke-width="2"/></g>'
)


def scene_damson():
    """Evening over an orchard, with a damson branch hanging into the picture."""
    im = np.zeros((H, W, 3), np.uint8)
    sky = ["#3b2340", "#5c3457", "#8d4d6b", "#c26d7c", "#e8979a", "#f6c3b2"]
    im[:] = ramp((yy / 150) ** 1.1 + 0.14 * (noise(5, 120, 20) - 0.5), sky)
    sun(im, 92, 96, 34, "#fbe3cf", 170, True, "#f6c3b2")
    cloud = noise(24, 90, 6, 4) * np.exp(-(((yy - 70) / 22) ** 2))
    put(im, cloud > 0.57, "#e8979a")
    put(im, cloud > 0.64, "#f6c3b2")
    hills = (
        (41, 128, 20, ["#7a4163", "#8d4d6b"]),
        (42, 146, 24, ["#4f2c4d", "#64395c"]),
        (43, 168, 22, ["#2d1b2e", "#3b2340"]),
    )
    for seed, y0, height, cols in hills:
        top = y0 - height * (noise(seed, 90, 400)[0] - 0.4)
        put(im, yy >= top[None], ramp(1 - (yy - top[None]) / 26, cols))
        rng = np.random.default_rng(seed)
        if seed > 41:
            for x in range(0, W, 5):  # orchard rows
                if rng.random() < 0.7:
                    q = int(rng.integers(2, 4 if seed == 42 else 6))
                    cy = int(top[x]) - q + 1
                    put(im, (xx - x) ** 2 + (yy - cy) ** 2 <= q * q, cols[0])
    sprite(im, DAMSON_BRANCH, "0 0 342 192", 0, 0, W, H)

    def leaf(x, y, dx, dy, light, dark):
        """A leaf from (x, y) to (x + dx, y + dy), its lower half darker."""
        body = (
            f'<path d="M{x} {y}Q{x + dx * 0.2 - dy * 0.45} {y + dy * 0.2 + dx * 0.45} {x + dx} {y + dy}'
            f'Q{x + dx * 0.6 + dy * 0.4} {y + dy * 0.6 - dx * 0.4} {x} {y}Z" fill="{light}"/>'
            f'<path d="M{x} {y}Q{x + dx * 0.6 + dy * 0.4} {y + dy * 0.6 - dx * 0.4} {x + dx} {y + dy}Z"'
            f' fill="{dark}"/>'
        )
        sprite(im, body, "0 0 342 192", 0, 0, W, H)

    leaves = (
        (262, 20, -22, -16),
        (238, 56, -26, 6),
        (312, 64, 22, 14),
        (200, 12, -22, -4),
        (196, 42, -24, 12),
        (300, 20, 16, -18),
        (252, 42, 24, 8),
        (322, 16, 14, 24),
        (222, 32, -10, 26),
    )
    for spot in leaves:
        leaf(*spot, "#a9c46c", "#7d9a4c")

    def plum(cx, cy, q):
        """A round plum of radius q: outlined, shaded from the top left, with a highlight and a stalk."""
        fruit = (xx - cx) ** 2 + ((yy - cy) * 0.92) ** 2 <= q * q
        light = 0.62 - ((xx - cx) * 0.35 + (yy - cy) * 0.55) / q * 0.55
        put(im, (xx - cx) ** 2 + ((yy - cy) * 0.92) ** 2 <= (q + 1) ** 2, "#241426")
        put(im, fruit, ramp(light, ["#3a1f45", "#532a5f", "#743d7c", "#9a5b9c", "#c58fc0"], 0.9))
        put(im, (xx - cx + q * 0.42) ** 2 * 1.6 + (yy - cy + q * 0.48) ** 2 <= (q * 0.16) ** 2 + 1, "#f3d3ea")
        im[int(cy - q - 5) : int(cy - q + 2), int(cx)] = rgb("#2d1b2e")

    for spot in ((262, 48, 15), (238, 82, 17), (284, 72, 14), (313, 92, 18), (206, 66, 13), (330, 52, 11)):
        plum(*spot)
    return im


def wallpapers(out):
    """Draw every wallpaper into the folder `out` as PNG, scaled to the screen."""
    out.mkdir(parents=True, exist_ok=True)
    scenes = {
        "tern": scene_sea(
            sky=["#0f1214", "#15181a", "#1f282c", "#2f3d43", "#54515a", "#8a5450", "#c05f4c"],
            sun_c="#ff6b52",
            sun_rim="#ffb199",
            seas=["#2b3a41", "#1f2a2f", "#171d20", "#111416"],
            glint=["#5f7c88", "#3f535c", "#2c3a41"],
            refl="#ff6b52",
            far="#a8402f",
            rocks=["#0d1011", "#171c1f", "#253036", "#394a52"],
            birds="#e9eeee",
            bird_shade="#8e9ba0",
            cap="#0d1011",
            bill="#e8492f",
            stars="#c9d3d6",
            clouds=("#3a3f48", "#6a4c50"),
        ),
        "tern-light": scene_sea(
            sky=["#8fabb6", "#a6bdc5", "#bfd0d5", "#d8e2e3", "#ecefe9", "#f8efdf"],
            sun_c="#fffdf3",
            sun_rim="#ffffff",
            seas=["#9db6be", "#86a3ae", "#6d8e9b", "#587a89"],
            glint=["#ffffff", "#d3e0e3", "#a9c0c8"],
            refl="#fffdf3",
            far="#dfe9ea",
            rocks=["#7b8f97", "#a3b2b6", "#ccd5d5", "#f2f3ee"],
            birds="#ffffff",
            bird_shade="#bccad0",
            cap="#16191b",
            bill="#d63a26",
            stars=None,
            clouds=("#dfe8e9", "#ffffff"),
        ),
        "skerry": scene_skerry(),
        "damson": scene_damson(),
    }
    for name, picture in scenes.items():
        scaled = Image.fromarray(picture).resize((W * SCALE, H * SCALE), Image.NEAREST)
        scaled.quantize(64, dither=Image.Dither.NONE).save(out / f"{name}.png", optimize=True)
