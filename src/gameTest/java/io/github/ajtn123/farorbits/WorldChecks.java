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
import net.minecraft.server.level.TicketType;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.level.ChunkPos;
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
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.Supplier;

/** Checks shared by the GameTests and the dedicated-server verification. Each returns its failures. */
final class WorldChecks {

    /** How a destination's terrain is laid out. */
    enum Shape {
        /** Land and sea on a bedrock floor, like the overworld. */
        PLANET,
        /** Floating rock between y 96 and the top, with empty space between. */
        ASTEROIDS,
        /** A sea of the default fluid up to sea level, with nothing solid. */
        FLUID_SEA
    }

    /**
     * @param name       the dimension, noise settings and planet record's path
     * @param stone      the block the terrain is made of: the noise settings' default block
     * @param biome      a biome the destination uses, for sampling its noise
     * @param evaporates whether water evaporates there
     * @param orbit      whether it has an orbit dimension
     * @param oxygen     whether its air is breathable
     */
    record Destination(String name, Supplier<Block> stone, String biome, Shape shape, boolean evaporates, boolean orbit,
                       boolean oxygen) {}

    /** Looked up late: blocks register after the test classes load. */
    static final List<Destination> DESTINATIONS = List.of(
            planet("ceres", FarOrbitsBlocks.CERES_STONE::get),
            planet("ganymede", FarOrbitsBlocks.GANYMEDE_STONE::get),
            planet("io", FarOrbitsBlocks.IO_STONE::get),
            planet("enceladus", FarOrbitsBlocks.ENCELADUS_STONE::get),
            planet("titan", FarOrbitsBlocks.TITAN_STONE::get),
            planet("pluto", FarOrbitsBlocks.PLUTO_STONE::get),
            new Destination("barnarda_c", () -> Blocks.STONE, "barnarda_c_biome", Shape.PLANET, false, true, false),
            new Destination("saturn_ring", FarOrbitsBlocks.SATURN_RING_STONE::get, "saturn_ring_biome", Shape.ASTEROIDS, false, false, false),
            new Destination("solar_surface", () -> Blocks.LAVA, "solar_surface_biome", Shape.FLUID_SEA, true, true, false),
            new Destination("glacio", FarOrbitsBlocks.GLACIO_STONE::get, "glacio_snowy_barrens", Shape.PLANET, false, true, true),
            new Destination("venus", FarOrbitsBlocks.VENUS_STONE::get, "venus_wastelands", Shape.PLANET, true, true, false),
            new Destination("mercury", FarOrbitsBlocks.MERCURY_STONE::get, "mercury_deltas", Shape.PLANET, true, true, false));

    /** Destinations with ores of their own, which the sampled columns should cut through. */
    private static final java.util.Set<String> HAS_ORES = java.util.Set.of("glacio", "venus", "mercury");

    private WorldChecks() {}

    private static Destination planet(String name, Supplier<Block> stone) {
        return new Destination(name, stone, name + "_biome", Shape.PLANET, true, true, false);
    }

    private static <T> ResourceKey<T> key(ResourceKey<? extends net.minecraft.core.Registry<T>> registry, String name) {
        return ResourceKey.create(registry, FarOrbits.id(name));
    }

    private static String id(Block block) {
        return BuiltInRegistries.BLOCK.getKey(block).toString();
    }

    /** The data loaded, the planet records exist, and each destination's noise makes terrain from its stone. */
    static List<String> checkData(MinecraftServer server) {
        List<String> failures = new ArrayList<>();
        var access = server.registryAccess();
        HolderLookup.RegistryLookup<DimensionType> types = access.lookupOrThrow(Registries.DIMENSION_TYPE);
        HolderLookup.RegistryLookup<NoiseGeneratorSettings> settings = access.lookupOrThrow(Registries.NOISE_SETTINGS);
        HolderLookup.RegistryLookup<Biome> biomes = access.lookupOrThrow(Registries.BIOME);

        for (Destination destination : DESTINATIONS) {
            String surface = destination.name();
            List<String> names = destination.orbit() ? List.of(surface, surface + "_orbit") : List.of(surface);
            for (String name : names) {
                if (types.get(key(Registries.DIMENSION_TYPE, name)).isEmpty()) {
                    failures.add("No dimension type " + name);
                }
                if (PlanetsData.getPlanet(key(Registries.DIMENSION, name)) == null) {
                    failures.add("Stellaris has no planet record for " + name);
                }
            }
            if (!destination.orbit() && PlanetsData.getPlanet(key(Registries.DIMENSION, surface + "_orbit")) != null) {
                failures.add(surface + " should have no orbit");
            }

            var settingsHolder = settings.get(key(Registries.NOISE_SETTINGS, surface));
            var biome = biomes.get(key(Registries.BIOME, destination.biome()));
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
            if (stone != destination.stone().get()) {
                failures.add(surface + " is made of " + id(stone));
            }
            // Asteroids are sparse, so sample more columns there.
            int step = destination.shape() == Shape.ASTEROIDS ? 16 : 64;
            int solid = 0;
            for (int x = 0; x < 256; x += step) {
                for (int z = 0; z < 256; z += step) {
                    NoiseColumn column = generator.getBaseColumn(x, z, height, random);
                    for (int y = shape.minY(); y < shape.minY() + shape.height(); y++) {
                        if (column.getBlock(y).is(stone)) {
                            solid++;
                        }
                    }
                }
            }
            if (solid < 64) {
                failures.add(surface + "'s noise made only " + solid + " blocks of " + id(stone));
            }
        }
        return failures;
    }

    /**
     * Generates a chunk without blocking the server thread, which keeps ticking. Call it off the server thread. A
     * forced ticket holds the chunk until it has loaded; the default ticket can expire first.
     */
    private static ChunkAccess chunk(ServerLevel level, int x, int z) {
        MinecraftServer server = level.getServer();
        ChunkPos pos = new ChunkPos(x, z);
        var chunks = level.getChunkSource();
        server.submit(() -> chunks.addTicketAndLoadWithRadius(TicketType.FORCED, pos, 0)).join().join();
        ChunkAccess chunk = server.submit(() -> level.getChunk(x, z)).join();
        server.execute(() -> chunks.removeTicketWithRadius(TicketType.FORCED, pos, 0));
        return chunk;
    }

    /** Generates each destination in a running server and checks its terrain, rules and planet record. Runs off the server thread. */
    static List<String> checkWorlds(MinecraftServer server, List<String> report) {
        List<String> failures = new ArrayList<>();
        for (Destination destination : DESTINATIONS) {
            String name = destination.name();
            Block stoneBlock = destination.stone().get();
            ServerLevel level = server.getLevel(key(Registries.DIMENSION, name));
            if (level == null) {
                failures.add("Dimension " + name + " did not load");
                continue;
            }
            // Sample chunks across a few hundred blocks, so the check sees both sea and land.
            Map<String, Integer> surfaceBlocks = new TreeMap<>();
            int columns = 0;
            int land = 0;
            int empty = 0;
            int highest = level.getMinY();
            boolean stone = false;
            boolean bedrock = false;
            Map<String, Integer> ores = new TreeMap<>();
            for (int cx = -24; cx <= 24; cx += 12) {
                for (int cz = -24; cz <= 24; cz += 12) {
                    ChunkAccess chunk = chunk(level, cx, cz);
                    for (int x = 0; x < 16; x += 5) {
                        for (int z = 0; z < 16; z += 5) {
                            columns++;
                            int top = chunk.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
                            if (top <= level.getMinY()) {
                                empty++;
                                continue;
                            }
                            highest = Math.max(highest, top);
                            if (top >= level.getSeaLevel()) {
                                land++;
                            }
                            BlockPos surface = new BlockPos(chunk.getPos().getMinBlockX() + x, top, chunk.getPos().getMinBlockZ() + z);
                            surfaceBlocks.merge(BuiltInRegistries.BLOCK.getKey(chunk.getBlockState(surface).getBlock()).getPath(), 1, Integer::sum);
                            for (int y = level.getMinY(); y <= top; y++) {
                                Block block = chunk.getBlockState(new BlockPos(surface.getX(), y, surface.getZ())).getBlock();
                                stone |= block == stoneBlock;
                                bedrock |= block == Blocks.BEDROCK;
                                var blockId = BuiltInRegistries.BLOCK.getKey(block);
                                if (blockId.getNamespace().equals(FarOrbits.MOD_ID) && blockId.getPath().endsWith("_ore")) {
                                    ores.merge(blockId.getPath(), 1, Integer::sum);
                                }
                            }
                        }
                    }
                }
            }
            report.add(name + ": " + land + " of " + columns + " columns at or above sea level, " + empty + " empty, highest "
                    + highest + ", tops " + surfaceBlocks + (ores.isEmpty() ? "" : ", ores " + ores));
            if (HAS_ORES.contains(name) && ores.isEmpty()) {
                failures.add(name + " has none of its ores in the sampled columns");
            }
            if (!stone) {
                failures.add(name + " has no " + id(stoneBlock));
            }
            switch (destination.shape()) {
                case PLANET -> {
                    if (empty > 0) {
                        failures.add(name + " has " + empty + " columns without terrain");
                    }
                    if (land == 0) {
                        failures.add(name + " has no land in the sampled area");
                    }
                    if (!bedrock) {
                        failures.add(name + " has no bedrock floor");
                    }
                }
                case ASTEROIDS -> {
                    if (empty == 0 || empty == columns) {
                        failures.add(name + " should have rock with space between, but " + empty + " of " + columns + " columns are empty");
                    }
                    if (bedrock) {
                        failures.add(name + " has bedrock");
                    }
                }
                case FLUID_SEA -> {
                    if (empty > 0 || highest != level.getSeaLevel() - 1 || surfaceBlocks.size() != 1
                            || !surfaceBlocks.containsKey(BuiltInRegistries.BLOCK.getKey(stoneBlock).getPath())) {
                        failures.add(name + " should be a sea of " + id(stoneBlock) + " up to y " + (level.getSeaLevel() - 1));
                    }
                }
            }
            boolean evaporates = level.environmentAttributes().getValue(EnvironmentAttributes.WATER_EVAPORATES, new BlockPos(8, 64, 8));
            if (evaporates != destination.evaporates()) {
                failures.add(name + " water evaporation is " + evaporates);
            }
            Planet planet = PlanetsData.getPlanet(level.dimension());
            if (planet == null || planet.hasOxygen() != destination.oxygen()) {
                failures.add(name + " needs a planet record " + (destination.oxygen() ? "with" : "without") + " oxygen");
            }

            if (!destination.orbit()) {
                continue;
            }
            ServerLevel orbit = server.getLevel(key(Registries.DIMENSION, name + "_orbit"));
            if (orbit == null) {
                failures.add("Dimension " + name + "_orbit did not load");
                continue;
            }
            ChunkAccess space = chunk(orbit, 0, 0);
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
