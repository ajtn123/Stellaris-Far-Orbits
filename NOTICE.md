# Notices

Stellaris: Far Orbits' own work is by GTOCEuM and licensed under LGPL-3.0 (`LICENSE`, in JARs `LICENSES/LGPL-3.0.txt`), which adds permissions to [GPL-3.0](LICENSES/GPL-3.0.txt). It also contains files from other projects under other licenses that allow redistribution. Those files keep their licenses and are listed below, and their license texts are in `LICENSES/`. Each source file states its license. The source of a JAR is the commit it was built from in the [repository](https://github.com/ajtn123/Stellaris-Far-Orbits).

## Viridia

The climate and surface generator in `scripts/viridia.py`, `ViridiaTerrain.java` and the
terrain checks in `ViridiaChecks.java` build on GTOCEuM Core's MIT-licensed work
(copyright 2026 aoi). See [the MIT license](LICENSES/MIT-GTOCEuM.txt).
Far Orbits reads Minecraft and Terralith biomes and tree definitions from the installed
game at runtime. The distribution contains no copies of those definitions.

## Far Orbits artwork

The 14 sky bodies in `assets/stellaris_far_orbits/textures/environment/celestial/` and the 12 surface altitude bars in `assets/stellaris_far_orbits/textures/planet_bar/` are original pixel art under the GNU Lesser General Public License 3.0. Their colour charts and drawing code are in [draw_skies.mjs](scripts/draw_skies.mjs). The generator takes no source images. Stellaris supplies the moving rocket and the shared orbit bar at runtime.

Run `node scripts/draw_skies.mjs` with Node.js 22.2 or newer to regenerate this artwork. Add `--check` to verify the PNGs and all references from the sky and planet records without writing files.

## GregTech Odyssey's GTOCore

Copyright GregTech Odyssey (https://github.com/GregTech-Odyssey)

Licensed under the GNU Lesser General Public License 3.0. Source: <https://github.com/GregTech-Odyssey/GTOCore>, revision `3121e23`. That repository is licensed under the LGPL as a whole.

Adapted from it, with the changes listed in `scripts/port_gto_worlds.py` and in each Java file:

- the dimensions, dimension types, biomes, noise settings and Viridia's tree feature under `data/stellaris_far_orbits/`, converted by `scripts/port_gto_worlds.py`. GTOCore calls Viridia Barnarda C;
- the original set of planet blocks and their Chinese names (`FarOrbitsBlocks`). Viridia's wood and foliage now use oak-like block behaviour. Far Orbits adds planks, saplings and their drops.
- Viridia's gravity, temperature and oxygen, the other destinations' oxygen, and the orbits' gravity in the planet records, from GTOCore's `data/ad_astra/planets` (`scripts/generate_resources.py`).

## GregTech Odyssey's GTOCore-Main

Required Notice: Copyright GregTech Odyssey (https://github.com/GregTech-Odyssey)

Source: <https://github.com/GregTech-Odyssey/GTOCore-Main>, revision `c63ceb70`. GTOCore-Main licenses its code under the PolyForm Noncommercial License 1.0.0 (`LICENSES/PolyForm-Noncommercial-1.0.0.txt`) and its non-code assets under Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (`LICENSES/CC-BY-NC-SA-4.0.txt`). It does not say which of the two covers data files, so the files below, including Far Orbits' changes to them, are used and offered under both. They may be used for noncommercial purposes only, so Far Orbits as a whole may only be distributed noncommercially.

Adapted from it, with the changes listed in `scripts/port_gto_worlds.py`:

- the Saturn Ring, Lumen and Lumen orbit dimensions and dimension types, the `saturn_ring_biome`, `lumen_biome` and `lumen_tartarite_biome` biomes, the `saturn_ring` and `lumen` noise settings, and the `asteroids` and `lumen_biomes` noises, under `data/stellaris_far_orbits/`. GTOCore-Main calls Lumen the Solar Surface, and its files start with `solar_surface`;
- the Saturn Ring's blocks and their Chinese names (`FarOrbitsBlocks`, `scripts/generate_resources.py`).

## Ad Astra

Ad Astra by Terrarium. Source: <https://github.com/terrarium-earth/Ad-Astra>, version 1.15.21 (revision `5a98666`). Ad Astra is under the Terrarium License v1 (`LICENSES/Terrarium-License-Ad-Astra.md`): its data files, under `resources/data/`, and its source code are licensed under the MIT License, and everything else, including its textures, models and translations, is All Rights Reserved. Far Orbits uses only MIT-licensed files.

Adapted from it, under the MIT License, with the changes listed in `scripts/port_ad_astra_worlds.py`:

- Glacio's, Venus's and Mercury's dimensions, dimension types, biomes, noise settings and density functions under `data/stellaris_far_orbits/`, with ore features omitted.
- The map colours and falling sand behaviour of those terrain blocks in `FarOrbitsBlocks`.
- Glacio's gravity, oxygen and temperature in its planet record.

## Stellaris

Copyright (c) 2026 st0x0ef. Licensed under the MIT License (`LICENSES/MIT-Stellaris.txt`). Source: <https://github.com/st0x0ef/stellaris-2.0>.

- The block textures under `assets/stellaris_far_orbits/textures/block/` are Stellaris textures recoloured by `scripts/make_textures.py` and `scripts/DrawWood.java`. The latter maps the lunar forest palette to separate colours for bark, wood and leaves. These adapted block textures remain under the MIT License.
- The Sky Aesthetics configs under `assets/stellaris_far_orbits/sky_aesthetics/` follow the layout of Stellaris's own configs.
