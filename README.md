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
| Glacio | 3.72 | -20 / -20 |
| Venus | 8.87 | 464 / 464 |
| Mercury | 3.70 | 430 / -180 |

Only Glacio has breathable air. Each destination except the Saturn Ring has an orbit like Stellaris's Earth orbit, where space stations are allowed.

The first nine come from GregTech Odyssey: the moons' surfaces are covered in their own stone and regolith, Io has seas of lava, Barnarda C has purple forests, the Saturn Ring is a field of floating rock, and the Solar Surface is a sea of lava. Glacio, Venus and Mercury come from Ad Astra's terrain: Glacio is a frozen world of snow and ice peaks, Venus has sand wastes and basalt barrens, and Mercury has lava deltas. Their ores yield coal, copper, iron, lapis lazuli, gold and diamonds, as vanilla's do. Ad Astra's mobs and structures are not included. Water evaporates everywhere except Barnarda C, the Saturn Ring and Glacio. Jupiter hangs in the sky over Io and Ganymede, Saturn over Enceladus, Titan and the Saturn Ring, and Charon over Pluto; from each orbit, the body below fills the view.

Far Orbits only adds the places. It doesn't decide how players reach them: Stellaris's rockets can fly to every destination. Modpacks can add their own travel rules.

## Building

With JDK 25, run `./gradlew build`. The jar goes to `build/libs/`. `./gradlew runClient` starts a development client with Stellaris and its libraries.

The data is generated. Edit the scripts and run them again rather than editing the output:

- `scripts/port_gto_worlds.py <GTOCore checkout> <GTOCore-Main checkout>` converts GregTech Odyssey's dimensions, biomes and terrain from [GTOCore](https://github.com/GregTech-Odyssey/GTOCore) at `3121e23` and [GTOCore-Main](https://github.com/GregTech-Odyssey/GTOCore-Main) at `c63ceb70`.
- `scripts/port_ad_astra_worlds.py <Ad Astra checkout>` converts Glacio, Venus and Mercury from [Ad Astra](https://github.com/terrarium-earth/Ad-Astra) 1.15.21's MIT-licensed data.
- `scripts/generate_resources.py` writes the Stellaris planet records, the Sky Aesthetics configs, the block models, loot tables, smelting recipes, tags and translations.
- `scripts/make_textures.py <Stellaris jar>` recolours Stellaris's textures into the block, sky and planet bar textures. It needs Pillow.

`./gradlew runGameTestServer` checks the data and each destination's terrain noise. `./gradlew runServer -Pverify` generates every destination on a development server, checks its terrain and rules, and stops.

## License

Far Orbits' own work is LGPL-3.0. It contains files from other projects under other licenses that allow redistribution, and these keep their licenses: the textures are under Stellaris's MIT License, Glacio's, Venus's and Mercury's data under Ad Astra's MIT License, and the Saturn Ring's and Solar Surface's data comes from GTOCore-Main under its noncommercial licenses. [NOTICE.md](NOTICE.md) lists every such file. Because of the noncommercial files, Far Orbits may only be distributed noncommercially.
