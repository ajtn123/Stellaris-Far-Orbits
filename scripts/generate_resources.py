# SPDX-License-Identifier: LGPL-3.0-only
"""Generate Far Orbits' planet records, skies, block assets, loot tables, tags and language files.

Usage: python scripts/generate_resources.py

Planet records use Stellaris 2.0.12's format. Gravity is in m/s^2 and temperatures in degrees Celsius.

Real bodies use published surface gravity and day and night temperatures. The fictional Barnarda C and Glacio keep
GTO's and Ad Astra's values: GTO's planet records in GTOCore 3121e23 (LGPL-3.0, data/ad_astra/planets) and Ad Astra
1.15.21's (MIT data). Those give one temperature per planet, and Stellaris moves linearly between night and day, so
that value is the midpoint, the average over a day, spread like an Earth-like world with an atmosphere. Oxygen
follows GTO: only Barnarda C and Glacio have breathable air. GTO has no record for the Saturn Ring and the Solar Surface in a license Far
Orbits can use, so their values are chosen for gameplay: the Saturn Ring takes Stellaris's orbit gravity and the ring
particles' temperatures, and the Solar Surface, whose real gravity (274 m/s^2) would be unplayable, gets three times
Earth's. Orbits have no gravity, as in GTO, no oxygen, -270 degrees (400 near the Sun), space stations allowed, and the
surface as the parent planet. The Saturn Ring has no orbit of its own, as in GTO.
The sky configs follow the layout of Stellaris's own Sky Aesthetics configs (MIT).
"""
import json
from pathlib import Path

NS = "stellaris_far_orbits"
ROOT = Path(__file__).resolve().parent.parent / "src" / "main" / "resources"

# id: (English name, Chinese name, gravity, day temperature, night temperature, has oxygen, distance from its star in AU,
#      sky colour, atmosphere)
PLANETS = {
    "ceres": ("Ceres", "谷神星", 0.28, -38, -143, False, 2.77, (0.20, 0.20, 0.20), False),
    "ganymede": ("Ganymede", "木卫三", 1.43, -113, -203, False, 5.20, (0.20, 0.20, 0.20), False),
    "io": ("Io", "木卫一", 1.80, -143, -183, False, 5.20, (0.0, 0.0, 0.0), False),
    "enceladus": ("Enceladus", "土卫二", 0.11, -198, -240, False, 9.54, (0.0, 0.0, 0.0), False),
    "titan": ("Titan", "土卫六", 1.35, -179, -179, False, 9.54, (1.0, 0.60, 0.20), True),
    "pluto": ("Pluto", "冥王星", 0.62, -223, -240, False, 39.5, (0.20, 0.20, 0.20), False),
    "barnarda_c": ("Barnarda C", "巴纳德C", 8.722, 18, 2, True, 0.3, (0.47, 0.68, 0.94), True),
    "saturn_ring": ("Saturn Ring", "土星环", 0.5, -180, -200, False, 9.54, (0.0, 0.0, 0.0), False),
    # Distance 0: the Sun is underfoot, so no sun is drawn.
    "solar_surface": ("Solar Surface", "太阳表面", 29.4, 5500, 5500, False, 0.0, (0.35, 0.12, 0.02), True),
    # Glacio circles Proxima Centauri, a dim red dwarf: its sun is drawn as large as the Sun from Earth.
    "glacio": ("Glacio", "霜原星", 3.721, -12, -28, True, 1.0, (0.75, 0.85, 1.0), True),
    "venus": ("Venus", "金星", 8.87, 464, 464, False, 0.72, (0.85, 0.62, 0.32), True),
    "mercury": ("Mercury", "水星", 3.7, 430, -180, False, 0.39, (0.0, 0.0, 0.0), False),
}
NO_ORBIT = {"saturn_ring"}

# Bodies in each surface's night sky: (texture, size). Sizes follow Stellaris, which draws Earth from the Moon (about
# 2 degrees) at 50, scaled by apparent size and capped at 150.
SKY_OBJECTS = {
    "io": [("jupiter", 150.0)],
    "ganymede": [("jupiter", 150.0)],
    "enceladus": [("saturn", 150.0)],
    "titan": [("saturn", 140.0)],
    "pluto": [("charon", 90.0)],
    "saturn_ring": [("saturn", 150.0)],
}
ORBIT_TEMPERATURE = {"solar_surface": 400}

# id: (English name, Chinese name from GTOCore's GTOBlocks, kind). src/localization/ names the others.
BLOCKS = {
    "ceres_stone": ("Ceres Stone", "谷神星岩石", "stone"),
    "ceres_grunt": ("Ceres Regolith", "谷神星表皮", "surface"),
    "ganymede_stone": ("Ganymede Stone", "木卫三岩石", "stone"),
    "ganymede_grunt": ("Ganymede Regolith", "木卫三表皮", "surface"),
    "io_stone": ("Io Stone", "木卫一岩石", "stone"),
    "io_ash": ("Io Ash", "木卫一灰烬", "surface"),
    "enceladus_stone": ("Enceladus Stone", "土卫二岩石", "stone"),
    "titan_stone": ("Titan Stone", "土卫六岩石", "stone"),
    "titan_grunt": ("Titan Regolith", "土卫六表皮", "surface"),
    "pluto_stone": ("Pluto Stone", "冥王星岩石", "stone"),
    "pluto_grunt": ("Pluto Regolith", "冥王星表皮", "surface"),
    "barnarda_c_log": ("Barnarda C Log", "巴纳德C原木", "log"),
    "barnarda_c_leaves": ("Barnarda C Leaves", "巴纳德C树叶", "leaves"),
    "barnarda_c_sapling": (None, None, "sapling"),
    "barnarda_c_planks": (None, None, "planks"),
    "saturn_ring_stone": ("Saturn Ring Stone", "土星环岩石", "stone"),
    "saturn_ring_grunt": ("Saturn Ring Regolith", "土星环碎岩", "surface"),
    "sky_stone": (None, None, "stone"),
    "glacio_stone": (None, None, "stone"),
    "permafrost": (None, None, "stone"),
    "venus_stone": (None, None, "stone"),
    "venus_sand": (None, None, "surface"),
    "venus_sandstone": (None, None, "stone"),
    "mercury_stone": (None, None, "stone"),
}

MINEABLE = {"stone": "pickaxe", "surface": "shovel", "log": "axe", "planks": "axe", "leaves": "hoe"}


def write(path, data):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def planet_records():
    for order, (pid, (_, _, gravity, day, night, oxygen, *_)) in enumerate(PLANETS.items()):
        write(f"data/{NS}/planets/{pid}.json", {
            "translation_key": f"planet.{NS}.{pid}",
            "dimension": f"{NS}:{pid}",
            "gravity": gravity,
            "has_oxygen": oxygen,
            "temperature": {"dayTimeTemperature": day, "nightTimeTemperature": night},
            "planet_bar": f"{NS}:textures/planet_bar/{pid}_planet_bar.png",
            "screen_order": 10.0 + order * 2,
        })
        if pid in NO_ORBIT:
            continue
        temperature = ORBIT_TEMPERATURE.get(pid, -270)
        write(f"data/{NS}/planets/{pid}_orbit.json", {
            "translation_key": f"planet.{NS}.{pid}_orbit",
            "dimension": f"{NS}:{pid}_orbit",
            "gravity": 0.0,
            "has_oxygen": False,
            "parent_planet": f"{NS}:{pid}",
            "allow_space_stations": True,
            "temperature": {"dayTimeTemperature": temperature, "nightTimeTemperature": temperature},
            "planet_bar": "stellaris:textures/planet_bar/orbit_planet_bar.png",
            "screen_order": 11.0 + order * 2,
        })


def sky_object(texture, size, below):
    """A body in the sky, laid out like Stellaris's: overhead at night, or filling the view below an orbit."""
    return {
        "texture": f"{NS}:{texture}",
        "blend": True,
        "size": size,
        "rotation": [0.0, 0.0, 180.0] if below else [20.0, 0.0, 0.0],
        "object_rotation": [0.0, 0.0, 0.0],
        "height": 100,
        "rotation_type": "DAY" if below else "NIGHT",
    }


def sky(world, sky_rgb, sun_size, atmosphere, objects=()):
    return {
        "world": world,
        "id": world,
        "weather": atmosphere,
        "cloud_settings": {"cloud": False},
        "fog_settings": {"fog": atmosphere},
        "sky_color": {
            "sky_color": [*sky_rgb, 1.0],
            "sunset_color": [0, 0, 0],
            "sunset_alpha_modifier": 0,
        },
        "sun": {"show": sun_size > 0, "size": sun_size, "intensity": 1.0},
        "moon": {"show": False},
        "stars": {
            "vanilla": False,
            "moving_stars": True,
            "count": 2000 if atmosphere else 10000,
            "all_days_visible": not atmosphere,
            "scale": 0.12,
            "color": [220, 235, 255],
        },
        "sky_objects": list(objects),
    }


def skies():
    for pid, (*_, distance, sky_rgb, atmosphere) in PLANETS.items():
        # Stellaris draws the Sun at 27 from Earth orbit; scale it with distance from the star.
        sun = round(max(1.0, min(30.0, 27.0 / distance)), 1) if distance else 0
        objects = [sky_object(texture, size, False) for texture, size in SKY_OBJECTS.get(pid, [])]
        write(f"assets/{NS}/sky_aesthetics/{pid}.json", sky(f"{NS}:{pid}", sky_rgb, sun, atmosphere, objects))
        if pid in NO_ORBIT:
            continue
        sun = sun or 30.0
        write(f"assets/{NS}/sky_aesthetics/{pid}_orbit.json", sky(f"{NS}:{pid}_orbit", (0.0, 0.0, 0.0), sun, False,
                                                                     [sky_object(pid, 200.0, True)]))


def leaf_drops(bid):
    intact = {"condition": "minecraft:any_of", "terms": [
        {"condition": "minecraft:match_tool", "predicate": {"items": "#c:tools/shear"}},
        {"condition": "minecraft:match_tool", "predicate": {"predicates": {
            "minecraft:enchantments": [{"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}},
    ]}

    def fortune(*chances):
        return {"condition": "minecraft:table_bonus", "enchantment": "minecraft:fortune", "chances": chances}

    return [
        {"rolls": 1, "entries": [{"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "name": f"{NS}:{bid}", "conditions": [intact]},
            {"type": "minecraft:item", "name": f"{NS}:barnarda_c_sapling", "conditions": [
                {"condition": "minecraft:survives_explosion"}, fortune(0.05, 0.0625, 1 / 12, 0.1)]},
        ]}]},
        {"rolls": 1, "conditions": [{"condition": "minecraft:inverted", "term": intact},
                                    fortune(0.02, 1 / 45, 0.025, 1 / 30, 0.1)],
         "entries": [{"type": "minecraft:item", "name": "minecraft:stick", "functions": [
             {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 2}},
             {"function": "minecraft:explosion_decay"},
         ]}]},
    ]


def wood_resources():
    for registry in ("block", "item"):
        for tag, part in (("leaves", "leaves"), ("planks", "planks"), ("saplings", "sapling"),
                          ("logs_that_burn", "log")):
            write(f"data/minecraft/tags/{registry}/{tag}.json", {"values": [f"{NS}:barnarda_c_{part}"]})
    write(f"data/{NS}/recipe/barnarda_c_planks.json", {
        "type": "minecraft:crafting_shapeless", "category": "building", "group": "planks",
        "ingredients": [f"{NS}:barnarda_c_log"], "result": {"id": f"{NS}:barnarda_c_planks", "count": 4},
    })
    write(f"assets/{NS}/textures/block/barnarda_c_leaves.png.mcmeta",
          {"texture": {"mipmap_strategy": "dark_cutout"}})


def block_assets():
    tags = {}
    for bid, (_, _, kind) in BLOCKS.items():
        model = f"{NS}:block/{bid}"
        if kind == "log":
            write(f"assets/{NS}/models/block/{bid}.json", {
                "parent": "minecraft:block/cube_column",
                "textures": {"side": model, "end": f"{model}_top"},
            })
            write(f"assets/{NS}/blockstates/{bid}.json", {"variants": {
                "axis=y": {"model": model},
                "axis=z": {"model": model, "x": 90},
                "axis=x": {"model": model, "x": 90, "y": 90},
            }})
        elif kind == "sapling":
            write(f"assets/{NS}/models/block/{bid}.json",
                  {"parent": "minecraft:block/cross", "textures": {"cross": model}})
            write(f"assets/{NS}/blockstates/{bid}.json", {"variants": {"": {"model": model}}})
            write(f"assets/{NS}/models/item/{bid}.json",
                  {"parent": "minecraft:item/generated", "textures": {"layer0": model}})
            model = f"{NS}:item/{bid}"
        else:
            write(f"assets/{NS}/models/block/{bid}.json", {
                "parent": "minecraft:block/cube_all",
                "textures": {"all": model},
            })
            write(f"assets/{NS}/blockstates/{bid}.json", {"variants": {"": {"model": model}}})
        write(f"assets/{NS}/items/{bid}.json", {"model": {"type": "minecraft:model", "model": model}})
        write(f"data/{NS}/loot_table/blocks/{bid}.json", {
            "type": "minecraft:block",
            "random_sequence": f"{NS}:blocks/{bid}",
            "pools": leaf_drops(bid) if kind == "leaves" else [{
                "rolls": 1.0,
                "bonus_rolls": 0.0,
                "entries": [{"type": "minecraft:item", "name": f"{NS}:{bid}"}],
                "conditions": [{"condition": "minecraft:survives_explosion"}],
            }],
        })
        if kind in MINEABLE:
            tags.setdefault(MINEABLE[kind], []).append(f"{NS}:{bid}")
    for tool, values in tags.items():
        write(f"data/minecraft/tags/block/mineable/{tool}.json", {"replace": False, "values": values})


def languages():
    en, zh = {}, {}
    for bid, (en_name, zh_name, _) in BLOCKS.items():
        if en_name:
            en[f"block.{NS}.{bid}"] = en_name
            zh[f"block.{NS}.{bid}"] = zh_name
    for pid, (en_name, zh_name, *_) in PLANETS.items():
        en[f"planet.{NS}.{pid}"] = en_name
        zh[f"planet.{NS}.{pid}"] = zh_name
        if pid not in NO_ORBIT:
            en[f"planet.{NS}.{pid}_orbit"] = f"{en_name} Orbit"
            zh[f"planet.{NS}.{pid}_orbit"] = f"{zh_name}轨道"
    write(f"assets/{NS}/lang/en_us.json", en)
    write(f"assets/{NS}/lang/zh_cn.json", zh)


def main():
    planet_records()
    skies()
    block_assets()
    wood_resources()
    languages()
    print(f"Wrote resources for {len(PLANETS)} planets and {len(BLOCKS)} blocks")


if __name__ == "__main__":
    main()
