# SPDX-License-Identifier: MIT
"""Build Far Orbits' blocks, item, sky bodies and altitude bars.

Usage: python scripts/make_textures.py <stellaris jar>

Needs Pillow and Node.js 22.2+. Terrain is recoloured from Stellaris (MIT, Copyright (c) 2026 st0x0ef).
Ores are a planet's stone with the specks of Stellaris's moon iron ore, recoloured for each mineral.
The independent draw_skies.mjs generator draws the sky bodies and altitude bars from original pixel grids.
"""
import io
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

NS = "stellaris_far_orbits"
ASSETS = Path(__file__).resolve().parent.parent / "src" / "main" / "resources" / "assets" / NS / "textures"
OUT = ASSETS / "block"
BASE = "assets/stellaris/textures/block/"

STONE = BASE + "moon_stone.png"
SAND = BASE + "moon_sand.png"
LOG = BASE + "lunar_forest/lunar_log.png"
LOG_TOP = BASE + "lunar_forest/lunar_log_top.png"
LEAVES = BASE + "lunar_forest/lunar_leaves.png"
ORE = BASE + "moon_stone_iron_ore.png"

# texture: (source, colour)
TEXTURES = {
    "ceres_stone": (STONE, (0x6E, 0x6A, 0x66)),
    "ceres_grunt": (SAND, (0x8A, 0x82, 0x78)),
    "ganymede_stone": (STONE, (0x7A, 0x70, 0x64)),
    "ganymede_grunt": (SAND, (0x9C, 0x8F, 0x7E)),
    "io_stone": (STONE, (0xB8, 0xA0, 0x40)),
    "io_ash": (SAND, (0x5A, 0x50, 0x48)),
    "enceladus_stone": (STONE, (0xC8, 0xD4, 0xDC)),
    "titan_stone": (STONE, (0x8A, 0x6A, 0x3A)),
    "titan_grunt": (SAND, (0xB0, 0x80, 0x40)),
    "pluto_stone": (STONE, (0xA8, 0x90, 0x80)),
    "pluto_grunt": (SAND, (0xC4, 0xA0, 0x88)),
    "barnarda_c_log": (LOG, (0x5A, 0x2A, 0x7A)),
    "barnarda_c_log_top": (LOG_TOP, (0x6A, 0x3A, 0x8A)),
    "barnarda_c_leaves": (LEAVES, (0x9A, 0x30, 0xD0)),
    "saturn_ring_stone": (STONE, (0xB4, 0xA8, 0x8C)),
    "saturn_ring_grunt": (SAND, (0xD2, 0xC4, 0xA4)),
    "sky_stone": (STONE, (0x9C, 0xA4, 0xB4)),
    "glacio_stone": (STONE, (0x8C, 0xA0, 0xB8)),
    "permafrost": (SAND, (0x6E, 0x9C, 0xC8)),
    "venus_stone": (STONE, (0xB0, 0x78, 0x48)),
    "venus_sand": (SAND, (0xD0, 0x98, 0x5C)),
    "venus_sandstone": (STONE, (0xC4, 0x8C, 0x58)),
    "mercury_stone": (STONE, (0x7A, 0x62, 0x78)),
}

# ore: (stone texture, mineral colour)
ORES = {
    "glacio_coal_ore": ("glacio_stone", (0x2C, 0x2C, 0x2C)),
    "glacio_copper_ore": ("glacio_stone", (0xD0, 0x78, 0x48)),
    "glacio_iron_ore": ("glacio_stone", (0xD8, 0xAE, 0x92)),
    "glacio_lapis_ore": ("glacio_stone", (0x24, 0x4C, 0xC0)),
    "venus_coal_ore": ("venus_stone", (0x2C, 0x2C, 0x2C)),
    "venus_gold_ore": ("venus_stone", (0xFC, 0xE8, 0x48)),
    "venus_diamond_ore": ("venus_stone", (0x5C, 0xEC, 0xF4)),
    "mercury_iron_ore": ("mercury_stone", (0xD8, 0xAE, 0x92)),
}


def tint(image, colour):
    image = image.convert("RGBA")
    pixels = image.load()
    width, height = image.size
    lums = [
        (0.299 * r + 0.587 * g + 0.114 * b)
        for y in range(height) for x in range(width)
        for r, g, b, a in [pixels[x, y]] if a
    ]
    mean = sum(lums) / len(lums) if lums else 128
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if not a:
                continue
            # Keep the source's shading around the planet colour.
            factor = (0.299 * r + 0.587 * g + 0.114 * b) / mean
            pixels[x, y] = tuple(max(0, min(255, round(c * factor))) for c in colour) + (a,)
    return image


def ore(stone, source, plain, colour):
    """Paint the pixels where the source ore differs from its plain stone onto a planet's stone."""
    stone = stone.copy()
    source = source.convert("RGBA")
    plain = plain.convert("RGBA")
    width, height = source.size
    for y in range(height):
        for x in range(width):
            speck = source.getpixel((x, y))
            if sum(abs(a - b) for a, b in zip(speck[:3], plain.getpixel((x, y))[:3])) <= 40:
                continue
            factor = (0.299 * speck[0] + 0.587 * speck[1] + 0.114 * speck[2]) / 160
            stone.putpixel((x, y), tuple(max(0, min(255, round(c * factor))) for c in colour) + (255,))
    return stone


def cheese_textures(plain, specks):
    ore(plain.convert("RGBA"), specks, plain, (255, 191, 59)).save(OUT / "moon_cheese_ore.png", optimize=True)
    block = Image.new("RGB", (16, 16), "#edb545")
    draw = ImageDraw.Draw(block)
    for y in range(16):
        for x in range(16):
            delta = (x * 13 + y * 7 + x * y) % 13
            draw.point((x, y), (237 + delta, 181 + delta, 62 + delta))
    for x, y, size in ((1, 2, 3), (9, 1, 2), (6, 7, 2), (12, 6, 3), (2, 12, 2), (9, 11, 3)):
        draw.ellipse((x, y, x + size, y + size + 1), fill="#ffe38e")
        draw.ellipse((x, y, x + size, y + size), fill="#c67722")
        draw.point((x + 1, y), fill="#9e501d")
    block.save(OUT / "cheese_block.png", optimize=True)

    # A small wedge with a bright top and a darker rind.
    wedge = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(wedge)
    draw.polygon([(0, 8), (10, 2), (14, 4), (15, 7), (15, 12), (1, 14), (0, 13)], fill="#713e1c")
    draw.polygon([(1, 9), (10, 3), (13, 4), (14, 7)], fill="#ffe486")
    draw.polygon([(1, 9), (14, 7), (14, 11), (1, 13)], fill="#efa82e")
    draw.line([(1, 9), (14, 7)], fill="#fff0a8")
    for x, y in ((4, 10), (10, 9), (9, 5)):
        draw.rectangle((x, y, x + 1, y + 1), fill="#b5601c")
        draw.point((x, y + 1), fill="#d3821c")
    (ASSETS / "item").mkdir(exist_ok=True)
    wedge.save(ASSETS / "item/cheese.png", optimize=True)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sys.argv[1]) as jar:
        made = {}
        for name, (source, colour) in TEXTURES.items():
            image = Image.open(io.BytesIO(jar.read(source)))
            made[name] = tint(image, colour)
            made[name].save(OUT / f"{name}.png", optimize=True)
        specks = Image.open(io.BytesIO(jar.read(ORE)))
        plain = Image.open(io.BytesIO(jar.read(STONE)))
        for name, (stone, colour) in ORES.items():
            ore(made[stone], specks, plain, colour).save(OUT / f"{name}.png", optimize=True)
        cheese_textures(plain, specks)
    print(f"Wrote {len(TEXTURES) + len(ORES) + 2} block textures and one item texture", flush=True)
    subprocess.run(["node", Path(__file__).resolve().with_name("draw_skies.mjs")], check=True)


if __name__ == "__main__":
    main()
