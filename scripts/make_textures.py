# SPDX-License-Identifier: MIT
"""Tint Stellaris's block textures (MIT, Copyright (c) 2026 st0x0ef) into Far Orbits' planet blocks.

Usage: python scripts/make_textures.py <stellaris jar>

Needs Pillow. Each texture is a Stellaris texture reduced to its luminance and recoloured around a planet colour.
"""
import io
import sys
import zipfile
from pathlib import Path

from PIL import Image

NS = "stellaris_far_orbits"
OUT = Path(__file__).resolve().parent.parent / "src" / "main" / "resources" / "assets" / NS / "textures" / "block"
BASE = "assets/stellaris/textures/block/"

STONE = BASE + "moon_stone.png"
SAND = BASE + "moon_sand.png"
LOG = BASE + "lunar_forest/lunar_log.png"
LOG_TOP = BASE + "lunar_forest/lunar_log_top.png"
LEAVES = BASE + "lunar_forest/lunar_leaves.png"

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


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sys.argv[1]) as jar:
        for name, (source, colour) in TEXTURES.items():
            image = Image.open(io.BytesIO(jar.read(source)))
            tint(image, colour).save(OUT / f"{name}.png", optimize=True)
    print(f"Wrote {len(TEXTURES)} textures to {OUT}")


if __name__ == "__main__":
    main()
