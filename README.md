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
| Saturn Ring | 0.5 | -180 / -200 |
| Solar Surface | 29.4 | 5500 / 5500 |

None of them has breathable air. Each except the Saturn Ring has an orbit like Stellaris's Earth orbit, where space stations are allowed. The destinations come from GregTech Odyssey: the moons' surfaces are covered in their own stone and regolith, Io has seas of lava, Barnarda C has purple forests, the Saturn Ring is a field of floating rock, and the Solar Surface is a sea of lava. Water evaporates everywhere except Barnarda C and the Saturn Ring.

Far Orbits only adds the places. It doesn't decide how players reach them: Stellaris's rockets can fly to every destination. Modpacks can add their own travel rules.

## Building

With JDK 25, run `./gradlew build`. The jar goes to `build/libs/`. `./gradlew runClient` starts a development client with Stellaris and its libraries.

The data is generated. Edit the scripts and run them again rather than editing the output:

- `scripts/port_gto_worlds.py <GTOCore checkout> <GTOCore-Main checkout>` converts GregTech Odyssey's dimensions, biomes and terrain from [GTOCore](https://github.com/GregTech-Odyssey/GTOCore) at `3121e23` and [GTOCore-Main](https://github.com/GregTech-Odyssey/GTOCore-Main) at `c63ceb70`.
- `scripts/generate_resources.py` writes the Stellaris planet records, the Sky Aesthetics configs, the block models, loot tables, tags and translations.
- `scripts/make_textures.py <Stellaris jar>` recolours Stellaris's textures into the block textures. It needs Pillow.

`./gradlew runGameTestServer` checks the data and each destination's terrain noise. `./gradlew runServer -Pverify` generates every destination on a development server, checks its terrain and rules, and stops.

## License

Far Orbits' own work is LGPL-3.0. It contains files from other projects under other licenses that allow redistribution, and these keep their licenses: the textures are under Stellaris's MIT License, and the Saturn Ring's and Solar Surface's data comes from GTOCore-Main under its noncommercial licenses. [NOTICE.md](NOTICE.md) lists every such file. Because of the noncommercial files, Far Orbits may only be distributed noncommercially.
