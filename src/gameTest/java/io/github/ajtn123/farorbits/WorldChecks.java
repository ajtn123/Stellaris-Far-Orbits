// SPDX-License-Identifier: LGPL-3.0-only
package io.github.ajtn123.farorbits;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.FixedBiomeSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;
import org.exodusstudio.stellaris.common.data.Planet;
import org.exodusstudio.stellaris.common.data.PlanetsData;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Checks shared by the GameTests and the dedicated-server verification. Each returns its failures. */
final class WorldChecks {

    static final List<String> SURFACES = List.of("ceres", "ganymede", "io", "enceladus", "titan", "pluto", "barnarda_c");

    private WorldChecks() {}

    /** The block each surface's terrain is made of. Looked up late: blocks register after the test classes load. */
    static Map<String, Block> stones() {
        Map<String, Block> stones = new LinkedHashMap<>();
        stones.put("ceres", FarOrbitsBlocks.CERES_STONE.get());
        stones.put("ganymede", FarOrbitsBlocks.GANYMEDE_STONE.get());
        stones.put("io", FarOrbitsBlocks.IO_STONE.get());
        stones.put("enceladus", FarOrbitsBlocks.ENCELADUS_STONE.get());
        stones.put("titan", FarOrbitsBlocks.TITAN_STONE.get());
        stones.put("pluto", FarOrbitsBlocks.PLUTO_STONE.get());
        stones.put("barnarda_c", Blocks.STONE);
        return stones;
    }

    private static <T> ResourceKey<T> key(ResourceKey<? extends net.minecraft.core.Registry<T>> registry, String name) {
        return ResourceKey.create(registry, FarOrbits.id(name));
    }

    /** The data loaded, the planet records exist, and each surface's noise makes terrain from its stone. */
    static List<String> checkData(MinecraftServer server) {
        List<String> failures = new ArrayList<>();
        var access = server.registryAccess();
        HolderLookup.RegistryLookup<DimensionType> types = access.lookupOrThrow(Registries.DIMENSION_TYPE);
        HolderLookup.RegistryLookup<NoiseGeneratorSettings> settings = access.lookupOrThrow(Registries.NOISE_SETTINGS);
        HolderLookup.RegistryLookup<Biome> biomes = access.lookupOrThrow(Registries.BIOME);

        for (String surface : SURFACES) {
            for (String name : List.of(surface, surface + "_orbit")) {
                if (types.get(key(Registries.DIMENSION_TYPE, name)).isEmpty()) {
                    failures.add("No dimension type " + name);
                }
                ResourceKey<Level> dimension = key(Registries.DIMENSION, name);
                if (PlanetsData.getPlanet(dimension) == null) {
                    failures.add("Stellaris has no planet record for " + name);
                }
            }

            var settingsHolder = settings.get(key(Registries.NOISE_SETTINGS, surface));
            var biome = biomes.get(key(Registries.BIOME, surface + "_biome"));
            if (settingsHolder.isEmpty() || biome.isEmpty()) {
                failures.add("No noise settings or biome for " + surface);
                continue;
            }
            Holder<NoiseGeneratorSettings> noise = settingsHolder.get();
            var generator = new NoiseBasedChunkGenerator(new FixedBiomeSource(biome.get()), noise);
            RandomState random = RandomState.create(noise.value(), access.lookupOrThrow(Registries.NOISE), 1234L);
            var shape = noise.value().noiseSettings();
            LevelHeightAccessor height = LevelHeightAccessor.create(shape.minY(), shape.height());
            Block stone = noise.value().defaultBlock().getBlock();
            if (stone != stones().get(surface)) {
                failures.add(surface + " is made of " + BuiltInRegistries.BLOCK.getKey(stone));
            }
            int solid = 0;
            for (int x = 0; x < 256; x += 64) {
                NoiseColumn column = generator.getBaseColumn(x, x, height, random);
                for (int y = shape.minY(); y < shape.minY() + shape.height(); y++) {
                    if (column.getBlock(y).is(stone)) {
                        solid++;
                    }
                }
            }
            if (solid < 64) {
                failures.add(surface + "'s noise made only " + solid + " blocks of stone");
            }
        }
        return failures;
    }

    /** Generates each destination in a running server and checks its terrain, rules and planet record. */
    static List<String> checkWorlds(MinecraftServer server, List<String> report) {
        List<String> failures = new ArrayList<>();
        for (Map.Entry<String, Block> entry : stones().entrySet()) {
            String name = entry.getKey();
            ServerLevel level = server.getLevel(key(Registries.DIMENSION, name));
            if (level == null) {
                failures.add("Dimension " + name + " did not load");
                continue;
            }
            // Sample chunks across a few hundred blocks, so the check sees both sea and land.
            Map<String, Integer> surfaceBlocks = new java.util.TreeMap<>();
            int land = 0;
            int highest = level.getMinY();
            boolean stone = false;
            boolean bedrock = false;
            for (int cx = -24; cx <= 24; cx += 12) {
                for (int cz = -24; cz <= 24; cz += 12) {
                    ChunkAccess chunk = level.getChunk(cx, cz, ChunkStatus.FULL, true);
                    for (int x = 0; x < 16; x += 5) {
                        for (int z = 0; z < 16; z += 5) {
                            int top = chunk.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
                            if (top <= level.getMinY() + 5) {
                                failures.add(name + " has no terrain in chunk " + cx + ", " + cz);
                                continue;
                            }
                            highest = Math.max(highest, top);
                            if (top > level.getSeaLevel()) {
                                land++;
                            }
                            BlockPos surface = new BlockPos(chunk.getPos().getMinBlockX() + x, top, chunk.getPos().getMinBlockZ() + z);
                            surfaceBlocks.merge(BuiltInRegistries.BLOCK.getKey(chunk.getBlockState(surface).getBlock()).getPath(), 1, Integer::sum);
                            for (int y = level.getMinY(); y <= top; y++) {
                                Block block = chunk.getBlockState(new BlockPos(surface.getX(), y, surface.getZ())).getBlock();
                                stone |= block == entry.getValue();
                                bedrock |= block == Blocks.BEDROCK;
                            }
                        }
                    }
                }
            }
            report.add(name + ": " + land + " of 400 columns above sea level, highest " + highest + ", tops " + surfaceBlocks);
            if (land == 0) {
                failures.add(name + " has no land in the sampled area");
            }
            if (!stone) {
                failures.add(name + " has no " + BuiltInRegistries.BLOCK.getKey(entry.getValue()));
            }
            if (!bedrock) {
                failures.add(name + " has no bedrock floor");
            }
            boolean evaporates = level.environmentAttributes().getValue(EnvironmentAttributes.WATER_EVAPORATES, new BlockPos(8, 64, 8));
            if (evaporates == name.equals("barnarda_c")) {
                failures.add(name + " water evaporation is " + evaporates);
            }
            Planet planet = PlanetsData.getPlanet(level.dimension());
            if (planet == null || planet.hasOxygen()) {
                failures.add(name + " needs a planet record without oxygen");
            }

            ServerLevel orbit = server.getLevel(key(Registries.DIMENSION, name + "_orbit"));
            if (orbit == null) {
                failures.add("Dimension " + name + "_orbit did not load");
                continue;
            }
            ChunkAccess space = orbit.getChunk(0, 0, ChunkStatus.FULL, true);
            if (space.getHeight(Heightmap.Types.WORLD_SURFACE, 8, 8) > orbit.getMinY()) {
                failures.add(name + "_orbit is not empty space");
            }
            Planet orbitPlanet = PlanetsData.getPlanet(orbit.dimension());
            if (orbitPlanet == null || !orbitPlanet.allowSpaceStation()
                    || !orbitPlanet.parentPlanet().map(level.dimension()::equals).orElse(false)) {
                failures.add(name + "_orbit needs a planet record with stations and " + name + " as its parent");
            }
        }
        return failures;
    }
}
