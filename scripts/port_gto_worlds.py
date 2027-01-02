# SPDX-License-Identifier: LGPL-3.0-only
"""Convert GregTech Odyssey's destination worldgen to Minecraft 26.1.2 data for Far Orbits.

Usage: python scripts/port_gto_worlds.py <GTOCore checkout> <GTOCore-Main checkout>

Reads data/gtocore and writes data/stellaris_far_orbits under src/main/resources:
- from the LGPL GTOCore repository (https://github.com/GregTech-Odyssey/GTOCore, revision 3121e23): the destinations
  in LGPL_SURFACES with their orbits, and Barnarda C's tree;
- from GTOCore-Main (https://github.com/GregTech-Odyssey/GTOCore-Main, revision c63ceb70, PolyForm Noncommercial
  1.0.0): the destinations in MAIN_DIMENSIONS and the noises they use. Only these files carry that license.

Conversions from Minecraft 1.20.1:
- Names: gtocore becomes stellaris_far_orbits, GTO's Barnarda C becomes Viridia and its Solar Surface becomes Lumen
  (NAMES). This script uses GTO's names for what it reads. Orbits use Stellaris's space noise settings and biome in place of
  Ad Astra's orbit.
- Noise settings move to their own files. The router's initial_density_without_jaggedness is replaced by
  preliminary_surface_level, built the way vanilla 26.1.2 builds it for the overworld (NoiseRouterData).
- Dimension types: ultrawarm, piglin_safe, respawn_anchor_works, bed_works, has_raids and natural become
  environment attributes. Custom dimension effects are dropped: Sky Aesthetics configs draw the skies.
  Surfaces and orbits run on the overworld clock and its timelines.
- Biomes: sky, fog and water fog colours and ambient particles become environment attributes. Carvers become a list.
- Blocks and features that need other mods: Ad Astra's sky stone becomes Far Orbits' sky stone, and Lumen's Blazing
  Pyrotheum (a GTOCEuM Core fluid) becomes lava. The Saturn Ring's meteorites (Ars Meteorites types) and Lumen's
  tartarite blobs (a GregTech ore) are left out; GTOCEuM Core adds them.
- Routers whose initial_density_without_jaggedness is a constant get a zero preliminary_surface_level, as vanilla's
  nether and end routers have.
- Biome music and mood sounds become audio environment attributes.
- Trees: dirt_provider and force_dirt give way to below_trunk_provider's default, which places dirt the same way.
  Viridia keeps the original sapling tree. Its eight biomes come from the installed Terralith and Minecraft
  resources at run time.
"""
import json
import sys
from pathlib import Path

import viridia

NS = "stellaris_far_orbits"
LGPL_SURFACES = ["ceres", "enceladus", "ganymede", "io", "pluto", "titan", "barnarda_c"]
LGPL_DIMENSIONS = LGPL_SURFACES + [p + "_orbit" for p in LGPL_SURFACES]
MAIN_DIMENSIONS = ["saturn_ring", "solar_surface", "solar_surface_orbit"]
MAIN_NOISES = ["asteroids", "solar_surface_biomes"]
TREES = ["barnarda_c_biome_tree"]

# GTO's names of the worlds that Far Orbits renames. Everything named after them starts with these.
NAMES = {"barnarda_c": "viridia", "solar_surface": "lumen"}

# Blocks from other mods, and what Far Orbits uses instead.
BLOCKS = {
    "ad_astra:sky_stone": NS + ":sky_stone",
    "gtocore:blazing_pyrotheum": "minecraft:lava",
}
# Placed features that need other mods. GTOCEuM Core adds them back.
DROPPED_FEATURES = {"gtocore:meteorite", "gtocore:solar_surface_tartarite_blob"}

OUT = Path(__file__).resolve().parent.parent / "src" / "main" / "resources" / "data" / NS


def ours(name):
    """Far Orbits' name for something that GTO names after a world."""
    for theirs, new in NAMES.items():
        if name.startswith(theirs):
            return new + name[len(theirs):]
    return name


def rename(value):
    """Point gtocore references at stellaris_far_orbits, recursively."""
    if isinstance(value, dict):
        return {k: rename(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rename(v) for v in value]
    if isinstance(value, str) and value in BLOCKS:
        return BLOCKS[value]
    if isinstance(value, str) and value.startswith("gtocore:"):
        return NS + ":" + ours(value[len("gtocore:"):])
    return value


def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def rgb(value):
    return "#%06x" % (value & 0xFFFFFF)


def add(a, b):
    return {"type": "minecraft:add", "argument1": a, "argument2": b}


def mul(a, b):
    return {"type": "minecraft:mul", "argument1": a, "argument2": b}


def preliminary_surface_level(initial_density, noise):
    """Vanilla 26.1.2's overworld preliminary_surface_level (NoiseRouterData.preliminarySurfaceLevel).

    GTOCore's routers are vanilla 1.20.1's overworld router, inlined. Its initial_density_without_jaggedness is the
    slid gradient density that vanilla 26.1.2 searches, less the 0.390625 that 26.1.2 subtracts.
    """
    min_y = noise["min_y"]
    max_y = min_y + noise["height"]
    factor = {"type": "minecraft:cache_2d", "argument": "minecraft:overworld/factor"}
    offset = {"type": "minecraft:cache_2d", "argument": "minecraft:overworld/offset"}
    # remap(x, 1.5, -1.5, min_y, max_y) = x * scale + shift
    scale = (max_y - min_y) / (-1.5 - 1.5)
    shift = min_y - 1.5 * scale
    estimate = add(mul(0.2734375, {"type": "minecraft:invert", "argument": factor}), mul(-1.0, offset))
    upper_bound = {"type": "minecraft:clamp", "input": add(mul(estimate, scale), shift), "min": -40.0, "max": float(max_y)}
    return {
        "type": "minecraft:find_top_surface",
        "density": add(initial_density, -0.390625),
        "upper_bound": upper_bound,
        "lower_bound": min_y,
        "cell_height": noise["size_vertical"] * 4,
    }


def convert_noise_settings(settings):
    settings = rename(dict(settings))
    settings.pop("name", None)
    router = dict(settings["noise_router"])
    initial = router.pop("initial_density_without_jaggedness")
    level = 0 if isinstance(initial, (int, float)) else preliminary_surface_level(initial, settings["noise"])
    converted = {}
    for key, value in router.items():
        converted[key] = value
        if key == "ridges":
            converted["preliminary_surface_level"] = level
    settings["noise_router"] = converted
    return settings


def convert_dimension(name, source):
    generator = dict(source["generator"])
    if name.endswith("_orbit"):
        generator = {
            "type": "minecraft:noise",
            "settings": "stellaris:space",
            "biome_source": {"type": "minecraft:fixed", "biome": "stellaris:space"},
        }
    else:
        settings = convert_noise_settings(generator["settings"])
        if name == "viridia":
            settings["ore_veins_enabled"] = False
            # Keep the bedrock rule. Replace the old single-biome grass check.
            settings["surface_rule"]["sequence"][1] = viridia.surface()
            generator["biome_source"] = viridia.climate()
        else:
            generator["biome_source"] = rename(generator["biome_source"])
        write(f"worldgen/noise_settings/{name}.json", settings)
        generator["settings"] = f"{NS}:{name}"
    return {"type": f"{NS}:{name}", "generator": generator}


def convert_dimension_type(source):
    attributes = {}
    if source.get("ultrawarm"):
        attributes["minecraft:gameplay/water_evaporates"] = True
        attributes["minecraft:gameplay/fast_lava"] = True
    if source.get("piglin_safe"):
        attributes["minecraft:gameplay/piglins_zombify"] = False
    if source.get("respawn_anchor_works"):
        attributes["minecraft:gameplay/respawn_anchor_works"] = True
    if not source.get("bed_works", True):
        attributes["minecraft:gameplay/bed_rule"] = {"can_sleep": "never", "can_set_spawn": "never", "explodes": True}
    if not source.get("has_raids", True):
        attributes["minecraft:gameplay/can_start_raid"] = False
    if source.get("natural"):
        attributes["minecraft:gameplay/nether_portal_spawns_piglin"] = True

    light = source["monster_spawn_light_level"]
    if isinstance(light, dict) and "value" in light:
        light = {"type": light["type"], **light["value"]}

    result = {
        "has_skylight": source["has_skylight"],
        "has_ceiling": source["has_ceiling"],
        "has_ender_dragon_fight": False,
        "coordinate_scale": source["coordinate_scale"],
        "min_y": source["min_y"],
        "height": source["height"],
        "logical_height": source["logical_height"],
        "infiniburn": source["infiniburn"],
        "ambient_light": source["ambient_light"],
        "monster_spawn_light_level": light,
        "monster_spawn_block_light_limit": source["monster_spawn_block_light_limit"],
    }
    if attributes:
        result["attributes"] = attributes
    result["timelines"] = "#minecraft:in_overworld"
    result["default_clock"] = "minecraft:overworld"
    return result


def convert_biome(source):
    source = dict(source)
    source["features"] = [[f for f in step if f not in DROPPED_FEATURES] for step in source["features"]]
    source = rename(source)
    effects = source["effects"]
    attributes = {}
    for key, attribute in (("sky_color", "sky_color"), ("fog_color", "fog_color"), ("water_fog_color", "water_fog_color")):
        if key in effects:
            attributes["minecraft:visual/" + attribute] = rgb(effects[key])
    particle = effects.get("particle")
    if particle:
        options = dict(particle["options"])
        kind = options["type"]
        options["type"] = kind if ":" in kind else "minecraft:" + kind
        attributes["minecraft:visual/ambient_particles"] = [{"particle": options, "probability": particle["probability"]}]
    if "music" in effects:
        attributes["minecraft:audio/background_music"] = {"default": effects["music"]}
    if "mood_sound" in effects:
        attributes["minecraft:audio/ambient_sounds"] = {"mood": effects["mood_sound"]}

    new_effects = {"water_color": rgb(effects["water_color"])}
    for key in ("foliage_color", "grass_color"):
        if key in effects:
            new_effects[key] = rgb(effects[key])

    carvers = source.get("carvers", [])
    if isinstance(carvers, dict):
        carvers = [c for step in carvers.values() for c in (step if isinstance(step, list) else [step])]

    result = {
        "has_precipitation": source["has_precipitation"],
        "temperature": source["temperature"],
        "downfall": source["downfall"],
    }
    if attributes:
        result["attributes"] = attributes
    result["effects"] = new_effects
    result["spawners"] = source["spawners"]
    result["spawn_costs"] = source["spawn_costs"]
    result["carvers"] = carvers
    result["features"] = source["features"]
    return result


def convert_tree(source):
    source = rename(source)
    config = dict(source["config"])
    config.pop("dirt_provider", None)
    config.pop("force_dirt", None)
    source["config"] = config
    return source


def biomes_of(dimension):
    source = dimension["generator"].get("biome_source", {})
    if source.get("type") == "minecraft:fixed":
        return [source["biome"]]
    return [entry["biome"] for entry in source.get("biomes", [])]


def data_dir(checkout):
    data = Path(checkout) / "src" / "main" / "resources" / "data" / "gtocore"
    if not data.is_dir():
        sys.exit(f"Not a GTOCore checkout: {data} does not exist")
    return data


def port(data, dimensions):
    def read(path):
        return json.loads((data / path).read_text(encoding="utf-8"))

    for name in dimensions:
        source = read(f"dimension/{name}.json")
        write(f"dimension/{ours(name)}.json", convert_dimension(ours(name), source))
        write(f"dimension_type/{ours(name)}.json", convert_dimension_type(read(f"dimension_type/{name}.json")))
        if name != "barnarda_c" and not name.endswith("_orbit"):
            for biome in biomes_of(source):
                path = biome.split(":", 1)[1]
                biome_data = convert_biome(read(f"worldgen/biome/{path}.json"))
                write(f"worldgen/biome/{ours(path)}.json", biome_data)
    return read


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    read = port(data_dir(sys.argv[1]), LGPL_DIMENSIONS)
    for tree in TREES:
        write(f"worldgen/configured_feature/{ours(tree)}.json",
              convert_tree(read(f"worldgen/configured_feature/{tree}.json")))
    read = port(data_dir(sys.argv[2]), MAIN_DIMENSIONS)
    for noise in MAIN_NOISES:
        write(f"worldgen/noise/{ours(noise)}.json", read(f"worldgen/noise/{noise}.json"))
    print(f"Wrote {len(LGPL_DIMENSIONS) + len(MAIN_DIMENSIONS)} dimensions to {OUT}")


if __name__ == "__main__":
    main()
