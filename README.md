# Stellaris: Far Orbits

An unofficial add-on for [Stellaris](https://github.com/st0x0ef/stellaris-2.0) that adds more destinations, for Minecraft 26.1.2 on NeoForge.

| Destination | Gravity (m/s²) | Day / night (°C) |
| --- | --- | --- |
| Ceres | 0.28 | -38 / -143 |
| Ganymede | 1.43 | -113 / -203 |
| Io | 1.80 | -143 / -183 |
| Enceladus | 0.11 | -198 / -240 |
| Titan | 1.35 | -179 / -179 |
| Pluto | 0.62 | -223 / -240 |
| Barnarda C | 8.20 | 12 / -25 |

None of them has breathable air. Each has an orbit like Stellaris's Earth orbit, where space stations are allowed. The planets come from GregTech Odyssey: the moons' surfaces are covered in their own stone and regolith, Io has seas of lava, and Barnarda C has purple forests. Water evaporates on every surface except Barnarda C.

Far Orbits only adds the places. It doesn't decide how players reach them: Stellaris's rockets can fly to every destination. Modpacks can add their own travel rules.

## Building

With JDK 25, run `./gradlew build`. The jar goes to `build/libs/`. `./gradlew runClient` starts a development client with Stellaris and its libraries.

The data is generated. Edit the scripts and run them again rather than editing the output:

- `scripts/port_gto_worlds.py <GTOCore checkout>` converts GregTech Odyssey's dimensions, biomes and terrain from [GTOCore](https://github.com/GregTech-Odyssey/GTOCore) at `3121e23`.
- `scripts/generate_resources.py` writes the Stellaris planet records, the Sky Aesthetics configs, the block models, loot tables, tags and translations.
- `scripts/make_textures.py <Stellaris jar>` recolours Stellaris's textures into the block textures. It needs Pillow.

## License

Far Orbits' own work is LGPL-3.0. It may contain files from other projects under other licenses that allow redistribution, and these keep their licenses; at present, the textures are under Stellaris's MIT License. [NOTICE.md](NOTICE.md) lists every such file. If a noncommercial license ever applies to a file, Far Orbits may only be distributed noncommercially.
