// SPDX-License-Identifier: LGPL-3.0-only
package cc.aoii.farorbits;

import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;

/** Stellaris: Far Orbits. Adds destinations to Stellaris; the dimensions themselves are data. */
@Mod(FarOrbits.MOD_ID)
public final class FarOrbits {

    public static final String MOD_ID = "stellaris_far_orbits";

    public FarOrbits(IEventBus modBus) {
        FarOrbitsBlocks.BLOCKS.register(modBus);
        FarOrbitsBlocks.ITEMS.register(modBus);
        FarOrbitsBlocks.TABS.register(modBus);
        modBus.addListener(BarnardaTerrain::add);
    }

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MOD_ID, path);
    }
}
