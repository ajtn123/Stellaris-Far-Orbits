# SPDX-License-Identifier: LGPL-3.0-only
"""Convert Ad Astra's Glacio, Venus and Mercury worldgen to Minecraft 26.1.2 data for Far Orbits.

Usage: python scripts/port_ad_astra_worlds.py <Ad Astra checkout>

Reads Ad Astra 1.15.21 (https://github.com/terrarium-earth/Ad-Astra, revision 5a98666). Under Ad Astra's Terrarium
License v1, files under resources/data are MIT; this script reads nothing else. The output keeps that license.

Conversions, besides those in port_gto_worlds.py:
- Namespaces: ad_astra becomes stellaris_far_orbits. Orbits use Stellaris's space noise settings and biome.
- Left out because they need Ad Astra's items, mobs or art: calorite and ice shard ores, the mobs (spawners and spawn
  costs are emptied), and the structures. Infernal spire columns are a modified copy of vanilla's basalt columns, so vanilla's
  small and large basalt columns take their place.
- Ad Astra's routers have no slide in initial_density_without_jaggedness, and its depth and factor differ from
  vanilla's. preliminary_surface_level searches down from the top of the world rather than from vanilla's estimate.
- Water evaporates on Venus and Mercury, whose surfaces are hotter than boiling.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import port_gto_worlds as gto  # noqa: E402

NS = gto.NS
SURFACES = ["glacio", "venus", "mercury"]
HOT = {"venus", "mercury"}
DENSITY_FUNCTIONS = ["depth", "factor", "sloped_cheese", "base_3d_noise"]

DROPPED_FEATURES = {"ad_astra:venus_calorite_ore", "ad_astra:glacio_ice_shard_ore"}
REPLACED_FEATURES = {
    "ad_astra:small_infernal_spire_column": "minecraft:small_basalt_columns",
    "ad_astra:large_infernal_spire_column": "minecraft:large_basalt_columns",
}
# Ore features Far Orbits keeps, with their configured features.
ORES = [
    "glacio_coal_ore", "glacio_copper_ore", "glacio_iron_ore", "glacio_lapis_ore",
    "glacio_deepslate_coal_ore", "glacio_deepslate_copper_ore", "glacio_deepslate_iron_ore", "glacio_deepslate_lapis_ore",
    "venus_coal_ore", "venus_gold_ore", "venus_diamond_ore",
    "mercury_iron_ore",
]
REPLACEABLES = {
    "glacio_stone_replaceables": ["glacio_stone", "permafrost"],
    "venus_stone_replaceables": ["venus_stone"],
    "mercury_stone_replaceables": ["mercury_stone"],
}


def rename(value):
    """Point ad_astra references at Far Orbits, recursively. Tags keep their # prefix."""
    if isinstance(value, dict):
        return {k: rename(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rename(v) for v in value]
    if isinstance(value, str):
        for prefix in ("ad_astra:", "#ad_astra:"):
            if value.startswith(prefix):
                return value[: -len(value) + prefix.index("ad_astra")] + NS + ":" + value[len(prefix):]
    return value


def convert_noise_settings(settings):
    settings = rename(dict(settings))
    router = dict(settings["noise_router"])
    initial = router.pop("initial_density_without_jaggedness")
    noise = settings["noise"]
    level = {
        "type": "minecraft:find_top_surface",
        "density": gto.add(initial, -0.390625),
        "upper_bound": noise["min_y"] + noise["height"],
        "lower_bound": noise["min_y"],
        "cell_height": noise["size_vertical"] * 4,
    }
    converted = {}
    for key, value in router.items():
        converted[key] = value
        if key == "ridges":
            converted["preliminary_surface_level"] = level
    settings["noise_router"] = converted
    return settings


def convert_biome(source):
    source = dict(source)
    source["features"] = [
        [REPLACED_FEATURES.get(f, f) for f in step if f not in DROPPED_FEATURES] for step in source["features"]
    ]
    source["spawners"] = {category: [] for category in source["spawners"]}
    source["spawn_costs"] = {}
    return gto.convert_biome(rename(source))


def convert_dimension_type(name, source):
    result = gto.convert_dimension_type(source)
    if name in HOT:
        attributes = result.setdefault("attributes", {})
        attributes["minecraft:gameplay/water_evaporates"] = True
        # Keep the key order of the other dimension types: attributes before the clock.
        result = {k: v for k, v in result.items() if k not in ("timelines", "default_clock")} | {
            "timelines": result["timelines"], "default_clock": result["default_clock"]}
    return result


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]) / "common" / "src" / "main"
    sources = [root / "resources" / "data" / "ad_astra", root / "generated" / "resources" / "data" / "ad_astra"]
    if not sources[0].is_dir():
        sys.exit(f"Not an Ad Astra checkout: {sources[0]} does not exist")

    def read(path):
        for base in sources:
            if (base / path).is_file():
                return json.loads((base / path).read_text(encoding="utf-8"))
        raise FileNotFoundError(path)

    for name in SURFACES:
        dimension = read(f"dimension/{name}.json")
        generator = dict(dimension["generator"])
        gto.write(f"worldgen/noise_settings/{name}.json", convert_noise_settings(read(f"worldgen/noise_settings/{name}.json")))
        generator["settings"] = f"{NS}:{name}"
        generator["biome_source"] = rename(generator["biome_source"])
        gto.write(f"dimension/{name}.json", {"type": f"{NS}:{name}", "generator": generator})
        gto.write(f"dimension_type/{name}.json", convert_dimension_type(name, read(f"dimension_type/{name}.json")))
        for biome in gto.biomes_of(dimension):
            path = biome.split(":", 1)[1]
            gto.write(f"worldgen/biome/{path}.json", convert_biome(read(f"worldgen/biome/{path}.json")))

        orbit = f"{name}_orbit"
        gto.write(f"dimension/{orbit}.json", {"type": f"{NS}:{orbit}", "generator": {
            "type": "minecraft:noise",
            "settings": "stellaris:space",
            "biome_source": {"type": "minecraft:fixed", "biome": "stellaris:space"},
        }})
        gto.write(f"dimension_type/{orbit}.json", convert_dimension_type(orbit, read(f"dimension_type/{orbit}.json")))

    for function in DENSITY_FUNCTIONS:
        gto.write(f"worldgen/density_function/{function}.json", rename(read(f"worldgen/density_function/{function}.json")))
    for ore in ORES:
        gto.write(f"worldgen/configured_feature/{ore}.json", rename(read(f"worldgen/configured_feature/{ore}.json")))
        gto.write(f"worldgen/placed_feature/{ore}.json", rename(read(f"worldgen/placed_feature/{ore}.json")))
    for tag, blocks in REPLACEABLES.items():
        gto.write(f"tags/block/{tag}.json", {"values": [f"{NS}:{b}" for b in blocks]})
    print(f"Wrote {len(SURFACES)} destinations and their orbits to {gto.OUT}")


if __name__ == "__main__":
    main()
