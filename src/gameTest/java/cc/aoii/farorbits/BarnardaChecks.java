// SPDX-License-Identifier: MIT
package cc.aoii.farorbits;

import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** The flat GameTest preset omits planetary levels. Decode the actual dimension with the loaded registries. */
final class BarnardaChecks {
    private static final Set<String> BIOMES = Set.of("yosemite_lowlands", "warm_river", "blooming_valley",
            "cloud_forest", "orchid_swamp", "beach", "lukewarm_ocean", "deep_lukewarm_ocean");

    static void check(MinecraftServer server, List<String> failures) {
        var access = server.registryAccess();
        var id = FarOrbits.id("barnarda_c");
        LevelStem stem;
        try (var reader = server.getResourceManager().openAsReader(id.withPrefix("dimension/").withSuffix(".json"))) {
            stem = LevelStem.CODEC.parse(access.createSerializationContext(JsonOps.INSTANCE),
                    JsonParser.parseReader(reader)).getOrThrow();
        } catch (IOException ex) {
            throw new UncheckedIOException(ex);
        }
        var settings = access.lookupOrThrow(Registries.NOISE_SETTINGS)
                .getOrThrow(ResourceKey.create(Registries.NOISE_SETTINGS, id)).value();
        if (settings.oreVeinsEnabled() || settings.seaLevel() != 63) failures.add("Barnarda C geology");
        var generator = stem.generator();
        var state = RandomState.create(settings, access.lookupOrThrow(Registries.NOISE), 271828L);
        if (!generator.createState(access.lookupOrThrow(Registries.STRUCTURE_SET), state, 271828L)
                .possibleStructureSets().isEmpty()) failures.add("Structures enabled on Barnarda C");
        var missing = new HashSet<>(BIOMES);
        for (var biome : generator.getBiomeSource().possibleBiomes()) {
            var key = biome.unwrapKey().orElseThrow().identifier();
            String name = key.getPath().substring(key.getPath().lastIndexOf('/') + 1);
            if (!key.equals(id.withSuffix("/" + name)) || !missing.remove(name)) failures.add("Unexpected biome " + key);
            var features = biome.value().getGenerationSettings().features().stream().flatMap(set -> set.stream())
                    .map(holder -> holder.unwrapKey().orElseThrow().identifier().toString()).toList();
            if (features.contains(id + "/oaks") != name.equals("yosemite_lowlands") ||
                    features.contains("terralith:yosemite/oaks")) failures.add("Wrong oak selector in " + key);
            if (features.stream().anyMatch(path -> path.startsWith("minecraft:ore_") || path.contains("monster_room")
                    || path.contains("fossil_") || path.equals("minecraft:amethyst_geode"))) {
                failures.add("Overworld deposits or dungeons in " + key);
            }
        }
        if (!missing.isEmpty()) failures.add("Missing Barnarda C biomes " + missing);
        var trees = access.lookupOrThrow(Registries.CONFIGURED_FEATURE);
        var random = RandomSource.create(271828L);
        for (String tree : List.of("oak", "oak_mega")) {
            for (boolean local : List.of(false, true)) {
                var key = local ? id.withSuffix("/" + tree) : Identifier.parse("terralith:yosemite/" + tree);
                var entry = trees.getOrThrow(ResourceKey.create(Registries.CONFIGURED_FEATURE, key)).value();
                var config = (TreeConfiguration) entry.config();
                if (!config.trunkProvider.getState(server.overworld(), random, BlockPos.ZERO)
                        .is(local ? FarOrbitsBlocks.BARNARDA_C_LOG.get() : Blocks.OAK_LOG) ||
                        !config.foliageProvider.getState(server.overworld(), random, BlockPos.ZERO)
                                .is(local ? FarOrbitsBlocks.BARNARDA_C_LEAVES.get() : Blocks.OAK_LEAVES)) {
                    failures.add("Wrong tree palette for " + key);
                }
            }
        }
    }
}
