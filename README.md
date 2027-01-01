# Stellaris: Far Orbits

This is an add-on by [GTOCEuM](https://github.com/ajtn123/GTOCEuM/).

## About

An unofficial [Stellaris](https://github.com/st0x0ef/stellaris-2.0) add-on for Minecraft 26.1.2 on NeoForge. Explore twelve destinations, from the lava seas of Io to the forests of Barnarda C, and build stations in orbit. Only Glacio and Barnarda C have breathable air.

Install Stellaris 2.0.12+, Terralith 2.6.2+ and Lithostitched 1.8.1+ on the client and server.
Far Orbits supplies the terrain, skies and 24 blocks. You can play it without GTOCEuM Core.

Barnarda C has five Terralith habitats and three Minecraft coastal and ocean biomes.
Its trees replace standing oaks and large oaks only in the local Yosemite Lowlands.
The planet has no generated structures. Its sea level is 63.
Barnarda C trees have brown bark, pale green heartwood and green leaves. One log crafts into four
planks. Leaves can be sheared, decay away from logs and drop saplings for replanting.
[GregTech Mineralogy](https://github.com/ajtn123/GregTech-Mineralogy) optionally adds GT8 veins and Moon Cheese.

See the [Stellaris and Far Orbits guide](https://github.com/ajtn123/GTOCEuM/blob/26.1.2/docs/forks/stellaris.md) for travel, world generation and development details.

## Barnarda C terrain

[barnarda_c.py](scripts/barnarda_c.py) defines the climate bands and surface materials.
[port_gto_worlds.py](scripts/port_gto_worlds.py) writes them to the dimension and noise settings.
[BarnardaTerrain](src/main/java/cc/aoii/farorbits/BarnardaTerrain.java) reads biome and tree data
from the installed mods at startup. The local copies use the `stellaris_far_orbits:barnarda_c/`
prefix and leave the Overworld's trees alone. Run `./gradlew runGameTestServer` to check them.

## Licensing & Credits

* Stellaris: Far Orbits by GTOCEuM contributors
  - [![License](https://img.shields.io/badge/License-LGPLv3-blue.svg)](LICENSE)
* [GTOCore](https://github.com/GregTech-Odyssey/GTOCore) terrain and world generation by GregTech Odyssey
  - [![License](https://img.shields.io/badge/License-LGPLv3-blue.svg)](LICENSE)
* [GTOCore-Main](https://github.com/GregTech-Odyssey/GTOCore-Main) Saturn Ring and Solar Surface data by GregTech Odyssey
  - [PolyForm Noncommercial 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt) and [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt)
* [Ad Astra](https://github.com/terrarium-earth/Ad-Astra) terrain data by Terrarium
  - [![License](https://img.shields.io/badge/License-MIT-red.svg)](LICENSES/Terrarium-License-Ad-Astra.md)
* [Stellaris](https://github.com/st0x0ef/stellaris-2.0) textures by st0x0ef
  - [![License](https://img.shields.io/badge/License-MIT-red.svg)](LICENSES/MIT-Stellaris.txt)

**Far Orbits may only be distributed noncommercially.** See [NOTICE.md](NOTICE.md) for the full list of adapted files and their terms.

Thanks to all of the [contributors](https://github.com/ajtn123/Stellaris-Far-Orbits/graphs/contributors)!
