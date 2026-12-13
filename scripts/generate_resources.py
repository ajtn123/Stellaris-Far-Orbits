# SPDX-License-Identifier: LGPL-3.0-only
"""Generate Far Orbits' planet records, skies, block assets, loot tables, tags and language files.

Usage: python scripts/generate_resources.py

Planet records use Stellaris 2.0.11's format. Gravity is in m/s^2 and temperatures in degrees Celsius, from published
values for each body; Barnarda C is fictional and its values are chosen for gameplay. Orbits follow Stellaris's Earth
orbit: 0.5 gravity, no oxygen, -270 degrees, space stations allowed, and the surface as the parent planet.
The sky configs follow the layout of Stellaris's own Sky Aesthetics configs (MIT).
"""
import json
from pathlib import Path

NS = "far_orbits"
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
    "barnarda_c": ("Barnarda C", "巴纳德C", 8.20, 12, -25, False, 0.3, (0.60, 0.40, 0.0), True),
}

# id: (English name, Chinese name from GTOCore's GTOBlocks, kind)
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
}

MINEABLE = {"stone": "pickaxe", "surface": "shovel", "log": "axe", "leaves": "axe"}


def write(path, data):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def planet_records():
    for order, (pid, (_, _, gravity, day, night, oxygen, _, _, _)) in enumerate(PLANETS.items()):
        write(f"data/{NS}/planets/{pid}.json", {
            "translation_key": f"planet.{NS}.{pid}",
            "dimension": f"{NS}:{pid}",
            "gravity": gravity,
            "has_oxygen": oxygen,
            "temperature": {"dayTimeTemperature": day, "nightTimeTemperature": night},
            "screen_order": 10.0 + order * 2,
        })
        write(f"data/{NS}/planets/{pid}_orbit.json", {
            "translation_key": f"planet.{NS}.{pid}_orbit",
            "dimension": f"{NS}:{pid}_orbit",
            "gravity": 0.5,
            "has_oxygen": False,
            "parent_planet": f"{NS}:{pid}",
            "allow_space_stations": True,
            "temperature": {"dayTimeTemperature": -270, "nightTimeTemperature": -270},
            "screen_order": 11.0 + order * 2,
        })


def sky(world, sky_rgb, sun_size, atmosphere):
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
        "sun": {"size": sun_size, "intensity": 1.0},
        "moon": {"show": False},
        "stars": {
            "vanilla": False,
            "moving_stars": True,
            "count": 2000 if atmosphere else 10000,
            "all_days_visible": not atmosphere,
            "scale": 0.12,
            "color": [220, 235, 255],
        },
        "sky_objects": [],
    }


def skies():
    for pid, (*_, distance, sky_rgb, atmosphere) in PLANETS.items():
        # Stellaris draws the Sun at 27 from Earth orbit; scale it with distance from the star.
        sun = round(max(1.0, min(30.0, 27.0 / distance)), 1)
        write(f"assets/{NS}/sky_aesthetics/{pid}.json", sky(f"{NS}:{pid}", sky_rgb, sun, atmosphere))
        write(f"assets/{NS}/sky_aesthetics/{pid}_orbit.json", sky(f"{NS}:{pid}_orbit", (0.0, 0.0, 0.0), sun, False))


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
            "pools": [{
                "rolls": 1.0,
                "bonus_rolls": 0.0,
                "entries": [{"type": "minecraft:item", "name": f"{NS}:{bid}"}],
                "conditions": [{"condition": "minecraft:survives_explosion"}],
            }],
        })
        tags.setdefault(MINEABLE[kind], []).append(f"{NS}:{bid}")
    for tool, values in tags.items():
        write(f"data/minecraft/tags/block/mineable/{tool}.json", {"replace": False, "values": values})


def languages():
    en = {"itemGroup.far_orbits": "Far Orbits"}
    zh = {"itemGroup.far_orbits": "远轨"}
    for bid, (en_name, zh_name, _) in BLOCKS.items():
        en[f"block.{NS}.{bid}"] = en_name
        zh[f"block.{NS}.{bid}"] = zh_name
    for pid, (en_name, zh_name, *_) in PLANETS.items():
        en[f"planet.{NS}.{pid}"] = en_name
        en[f"planet.{NS}.{pid}_orbit"] = f"{en_name} Orbit"
        zh[f"planet.{NS}.{pid}"] = zh_name
        zh[f"planet.{NS}.{pid}_orbit"] = f"{zh_name}轨道"
    write(f"assets/{NS}/lang/en_us.json", en)
    write(f"assets/{NS}/lang/zh_cn.json", zh)


def main():
    planet_records()
    skies()
    block_assets()
    languages()
    print(f"Wrote resources for {len(PLANETS)} planets and {len(BLOCKS)} blocks")


if __name__ == "__main__":
    main()
