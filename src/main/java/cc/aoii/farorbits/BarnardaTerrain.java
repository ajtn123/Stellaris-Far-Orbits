// SPDX-License-Identifier: MIT
package cc.aoii.farorbits;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.google.gson.JsonPrimitive;
import net.minecraft.SharedConstants;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackSelectionConfig;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.metadata.pack.PackMetadataSection;
import net.minecraft.server.packs.repository.BuiltInPackSource;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.server.packs.resources.IoSupplier;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.AddPackFindersEvent;
import net.neoforged.neoforge.resource.EmptyPackResources;
import org.jetbrains.annotations.Nullable;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;

/**
 * Read the installed biomes and tree definitions without shipping Terralith assets.
 * Local biome IDs deliberately inherit no Overworld structure or ore tags.
 */
final class BarnardaTerrain extends EmptyPackResources {
    private static final String LOCAL = FarOrbits.MOD_ID + ":barnarda_c/";
    private static final String FOREST = "terralith:yosemite/oaks";
    private static final List<String> LAND = List.of("yosemite_lowlands", "warm_river", "blooming_valley", "cloud_forest", "orchid_swamp");
    private static final List<String> COAST = List.of("beach", "lukewarm_ocean", "deep_lukewarm_ocean");
    private static final Set<String> OMIT = Set.of("minecraft:monster_room", "minecraft:monster_room_deep",
            "minecraft:fossil_upper", "minecraft:fossil_lower", "minecraft:amethyst_geode");
    private final Map<Identifier, byte[]> data = new HashMap<>();

    static void add(AddPackFindersEvent event) {
        if (event.getPackType() != PackType.SERVER_DATA) return;
        var info = new PackLocationInfo("mod/stellaris_far_orbits:barnarda_c", Component.translatable("pack.stellaris_far_orbits.barnarda_c"),
                PackSource.BUILT_IN, Optional.empty());
        var pack = Pack.readMetaAndCreate(info, BuiltInPackSource.fixedResources(new BarnardaTerrain(info)),
                PackType.SERVER_DATA, new PackSelectionConfig(true, Pack.Position.TOP, false));
        event.addRepositorySource(out -> out.accept(Objects.requireNonNull(pack)));
    }

    private BarnardaTerrain(PackLocationInfo info) {
        super(info, new PackMetadataSection(info.title(), SharedConstants.getCurrentVersion().packVersion(PackType.SERVER_DATA).minorRange()));
        try (var vanilla = ServerPacksSource.createVanillaPackSource()) {
            for (String name : LAND) {
                biome(name, terralith("worldgen/biome/" + name + ".json"));
            }
            for (String name : COAST) {
                var key = Identifier.withDefaultNamespace("worldgen/biome/" + name + ".json");
                biome(name, read(Objects.requireNonNull(vanilla.getResource(PackType.SERVER_DATA, key), key::toString)));
            }
        }
        lowlandTrees();
        if (ModList.get().isLoaded("apotheosis")) {
            // Apotheosis injects these into nearly every biome during the ADD phase.
            // Remove them from the local biomes only, after biome modifiers have run.
            var remove = new JsonObject();
            remove.addProperty("type", "neoforge:remove_features");
            var biomes = new JsonArray();
            for (String name : LAND) biomes.add(LOCAL + name);
            for (String name : COAST) biomes.add(LOCAL + name);
            remove.add("biomes", biomes);
            var features = new JsonArray();
            for (String feature : List.of("boss_dungeon", "boss_dungeon_2", "rogue_spawner")) {
                features.add("apotheosis:" + feature);
                features.add("apotheosis:" + feature + "_deep");
            }
            remove.add("features", features);
            put(FarOrbits.id("neoforge/biome_modifier/barnarda_c_no_dungeons.json"), remove);
        }
    }

    private void biome(String name, JsonObject biome) {
        boolean lowlands = name.equals("yosemite_lowlands");
        boolean replaced = false;
        for (JsonElement step : biome.getAsJsonArray("features")) {
            var features = step.getAsJsonArray().asList();
            // Dungeons and fossils are features, so omitting structure tags alone is insufficient.
            features.removeIf(entry -> entry.isJsonPrimitive() && (OMIT.contains(entry.getAsString()) ||
                    entry.getAsString().startsWith("minecraft:ore_")));
            if (lowlands) {
                int forest = features.indexOf(new JsonPrimitive(FOREST));
                if (forest >= 0) {
                    features.set(forest, new JsonPrimitive(LOCAL + "oaks"));
                    replaced = true;
                }
            }
        }
        if (lowlands && !replaced) throw new IllegalStateException("Missing lowland tree selector " + FOREST);
        local("biome", name, biome);
    }

    private void lowlandTrees() {
        // Local copies preserve the height/foliage placers, selection odds and placement filters.
        // The spruce and birch branches, fallen tree and all other biomes keep their original IDs.
        for (String tree : List.of("oak", "oak_mega", "oaks")) {
            var placed = terralith("worldgen/placed_feature/yosemite/" + tree + ".json");
            placed.addProperty("feature", LOCAL + tree);
            local("placed_feature", tree, placed);
            var configured = terralith("worldgen/configured_feature/yosemite/" + tree + ".json");
            var config = configured.getAsJsonObject("config");
            if (tree.equals("oaks")) {
                if (!config.get("default").getAsString().equals("terralith:yosemite/oak"))
                    throw new IllegalStateException("Missing lowland oak in " + FOREST);
                config.addProperty("default", LOCAL + "oak");
                boolean largeOak = false;
                for (var option : config.getAsJsonArray("features")) {
                    var branch = option.getAsJsonObject();
                    if (branch.get("feature").getAsString().equals("terralith:yosemite/oak_mega")) {
                        branch.addProperty("feature", LOCAL + "oak_mega");
                        largeOak = true;
                    }
                }
                if (!largeOak) throw new IllegalStateException("Missing large oak in " + FOREST);
            } else {
                config.getAsJsonObject("trunk_provider").getAsJsonObject("state").addProperty("Name", FarOrbits.MOD_ID + ":barnarda_c_log");
                config.getAsJsonObject("foliage_provider").getAsJsonObject("state").addProperty("Name", FarOrbits.MOD_ID + ":barnarda_c_leaves");
            }
            local("configured_feature", tree, configured);
        }
    }

    private static JsonObject terralith(String name) {
        var contents = ModList.get().getModContainerById("terralith").orElseThrow().getModInfo().getOwningFile().getFile().getContents();
        String path = "data/terralith/" + name;
        return read(Objects.requireNonNull(contents.get(path), path)::open);
    }

    private static JsonObject read(IoSupplier<InputStream> stream) {
        try (var reader = new InputStreamReader(stream.get(), StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(reader).getAsJsonObject();
        } catch (IOException ex) {
            throw new UncheckedIOException(ex);
        }
    }

    private void local(String registry, String name, JsonObject object) {
        put(FarOrbits.id("worldgen/" + registry + "/barnarda_c/" + name + ".json"), object);
    }

    private void put(Identifier id, JsonObject object) {
        data.put(id, object.toString().getBytes(StandardCharsets.UTF_8));
    }

    @Override
    public Set<String> getNamespaces(PackType type) {
        return type == PackType.SERVER_DATA ? Set.of(FarOrbits.MOD_ID) : Set.of();
    }

    @Override
    public @Nullable IoSupplier<InputStream> getResource(PackType type, Identifier id) {
        byte[] bytes = data.get(id);
        return type == PackType.SERVER_DATA && bytes != null ? () -> new ByteArrayInputStream(bytes) : null;
    }

    @Override
    public void listResources(PackType type, String namespace, String path, ResourceOutput output) {
        if (type != PackType.SERVER_DATA) return;
        data.forEach((id, bytes) -> {
            if (id.getNamespace().equals(namespace) && (path.isEmpty() || id.getPath().startsWith(path + "/"))) {
                output.accept(id, () -> new ByteArrayInputStream(bytes));
            }
        });
    }
}
