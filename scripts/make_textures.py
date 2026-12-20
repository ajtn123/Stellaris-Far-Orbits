# SPDX-License-Identifier: MIT
"""Tint Stellaris's block textures (MIT, Copyright (c) 2026 st0x0ef) into Far Orbits' planet blocks.

Usage: python scripts/make_textures.py <stellaris jar>

Needs Pillow. Each texture is a Stellaris texture reduced to its luminance and recoloured around a planet colour.
Ores are a planet's stone with the specks of Stellaris's moon iron ore, recoloured for each mineral.
Bodies in the sky are Stellaris's Earth or Mars recoloured, or, for the gas giants, bands drawn here on Mars's
shading. Planet bars are Stellaris's Moon bar with its ground recoloured.
"""
import io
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
EARTH = "assets/stellaris/textures/environment/celestial/earth.png"
MARS = "assets/stellaris/textures/environment/celestial/mars.png"
MOON_BAR = "assets/stellaris/textures/planet_bar/moon_planet_bar.png"
ORBIT_BAR = "assets/stellaris/textures/planet_bar/orbit_planet_bar.png"

# body: (source, colour, band colour for gas giants)
CELESTIAL = {
    "ceres": (MARS, (0x80, 0x7C, 0x78), None),
    "ganymede": (MARS, (0x9C, 0x90, 0x80), None),
    "io": (MARS, (0xD8, 0xC0, 0x50), None),
    "enceladus": (MARS, (0xE8, 0xF0, 0xF8), None),
    "titan": (MARS, (0xD0, 0x98, 0x48), None),
    "pluto": (MARS, (0xD0, 0xB0, 0x98), None),
    "charon": (MARS, (0x98, 0x90, 0x8C), None),
    "barnarda_c": (EARTH, (0x9A, 0x50, 0xC8), None),
    "glacio": (EARTH, (0xC8, 0xDC, 0xF0), None),
    "venus": (MARS, (0xE0, 0xC0, 0x80), None),
    "mercury": (MARS, (0x8C, 0x80, 0x88), None),
    "solar_surface": (MARS, (0xFF, 0xB0, 0x30), None),
    "jupiter": (MARS, (0xD8, 0xB8, 0x90), (0xA0, 0x68, 0x40)),
    "saturn": (MARS, (0xE8, 0xD4, 0xA0), (0xC0, 0xA0, 0x68)),
}

# Planet bar ground colours. Orbits use Stellaris's own orbit bar.
BARS = {
    "ceres": (0x8A, 0x82, 0x78),
    "ganymede": (0x9C, 0x8F, 0x7E),
    "io": (0xB8, 0xA0, 0x40),
    "enceladus": (0xC8, 0xD4, 0xDC),
    "titan": (0xB0, 0x80, 0x40),
    "pluto": (0xC4, 0xA0, 0x88),
    "barnarda_c": (0x7A, 0x40, 0xA0),
    "saturn_ring": (0xD2, 0xC4, 0xA4),
    "solar_surface": (0xF0, 0x80, 0x20),
    "glacio": (0xC8, 0xDC, 0xF0),
    "venus": (0xD0, 0x98, 0x5C),
    "mercury": (0x7A, 0x62, 0x78),
}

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


def bands(image, colour, band):
    """Horizontal bands of two colours, shaded like the source."""
    image = tint(image, colour)
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        if (y * 5 // height) % 2:
            for x in range(width):
                r, g, b, a = pixels[x, y]
                factor = (0.299 * r + 0.587 * g + 0.114 * b) / (0.299 * colour[0] + 0.587 * colour[1] + 0.114 * colour[2])
                pixels[x, y] = tuple(max(0, min(255, round(c * factor))) for c in band) + (a,)
    return image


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
        celestial = ASSETS / "environment" / "celestial"
        celestial.mkdir(parents=True, exist_ok=True)
        for name, (source, colour, band) in CELESTIAL.items():
            image = Image.open(io.BytesIO(jar.read(source)))
            (bands(image, colour, band) if band else tint(image, colour)).save(celestial / f"{name}.png", optimize=True)
        bars = ASSETS / "planet_bar"
        bars.mkdir(parents=True, exist_ok=True)
        moon_bar = Image.open(io.BytesIO(jar.read(MOON_BAR)))
        orbit_bar = Image.open(io.BytesIO(jar.read(ORBIT_BAR)))
        for name, colour in BARS.items():
            # The pixels where the Moon's bar differs from the orbit's are its ground: recolour only those.
            bar = moon_bar.convert("RGBA").copy()
            ground = tint(moon_bar, colour)
            for y in range(bar.height):
                for x in range(bar.width):
                    if sum(abs(a - b) for a, b in zip(bar.getpixel((x, y))[:3], orbit_bar.convert("RGBA").getpixel((x, y))[:3])) > 40:
                        bar.putpixel((x, y), ground.getpixel((x, y)))
            bar.save(bars / f"{name}_planet_bar.png", optimize=True)
    print(f"Wrote {len(TEXTURES) + len(ORES) + 2} block, one item, {len(CELESTIAL)} sky and {len(BARS)} planet bar textures")


if __name__ == "__main__":
    main()
