// SPDX-License-Identifier: LGPL-3.0-only
// Block set and properties follow GregTech Odyssey's GTOCore (LGPL-3.0) at 3121e23:
// src/main/java/com/gtocore/common/data/GTOBlocks.java. Changes: registered under stellaris_far_orbits with NeoForge's
// DeferredRegister; stones copy vanilla stone and surface blocks copy vanilla sand without falling. The Saturn Ring's
// blocks follow GTOCore-Main's GTOBlocks in the same way. Sky Stone stands in for Ad Astra's block of that name (MIT
// code), which the Saturn Ring's terrain uses. The Glacio, Venus and Mercury terrain blocks follow Ad Astra 1.15.21
// (MIT code, Terrarium License v1) for their map colours and falling sand.
package cc.aoii.farorbits;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.ColorRGBA;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ColoredFallingBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.Function;
import java.util.function.Supplier;

public final class FarOrbitsBlocks {

    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(FarOrbits.MOD_ID);
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(FarOrbits.MOD_ID);
    static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, FarOrbits.MOD_ID);

    private static final List<DeferredItem<?>> TAB_ITEMS = new ArrayList<>();

    public static final DeferredBlock<Block> CERES_STONE = stone("ceres_stone");
    public static final DeferredBlock<Block> CERES_GRUNT = surface("ceres_grunt");
    public static final DeferredBlock<Block> GANYMEDE_STONE = stone("ganymede_stone");
    public static final DeferredBlock<Block> GANYMEDE_GRUNT = surface("ganymede_grunt");
    public static final DeferredBlock<Block> IO_STONE = stone("io_stone");
    public static final DeferredBlock<Block> IO_ASH = surface("io_ash");
    public static final DeferredBlock<Block> ENCELADUS_STONE = stone("enceladus_stone");
    public static final DeferredBlock<Block> TITAN_STONE = stone("titan_stone");
    public static final DeferredBlock<Block> TITAN_GRUNT = surface("titan_grunt");
    public static final DeferredBlock<Block> PLUTO_STONE = stone("pluto_stone");
    public static final DeferredBlock<Block> PLUTO_GRUNT = surface("pluto_grunt");
    public static final DeferredBlock<Block> SATURN_RING_STONE = stone("saturn_ring_stone");
    public static final DeferredBlock<Block> SATURN_RING_GRUNT = surface("saturn_ring_grunt");
    public static final DeferredBlock<Block> SKY_STONE = stone("sky_stone");

    public static final DeferredBlock<Block> GLACIO_STONE = stone("glacio_stone", MapColor.ICE);
    public static final DeferredBlock<Block> PERMAFROST = stone("permafrost", MapColor.COLOR_LIGHT_BLUE);
    public static final DeferredBlock<Block> VENUS_STONE = stone("venus_stone", MapColor.TERRACOTTA_ORANGE);
    public static final DeferredBlock<ColoredFallingBlock> VENUS_SAND = block("venus_sand",
            properties -> new ColoredFallingBlock(new ColorRGBA(0xFFD0985C), properties),
            () -> BlockBehaviour.Properties.ofFullCopy(Blocks.SAND).mapColor(MapColor.TERRACOTTA_ORANGE));
    public static final DeferredBlock<Block> VENUS_SANDSTONE = stone("venus_sandstone", MapColor.TERRACOTTA_ORANGE);
    public static final DeferredBlock<Block> MERCURY_STONE = stone("mercury_stone", MapColor.TERRACOTTA_PURPLE);

    private static final TreeGrower BARNARDA_C_TREE = new TreeGrower(FarOrbits.id("barnarda_c").toString(),
            Optional.empty(), Optional.of(ResourceKey.create(Registries.CONFIGURED_FEATURE,
                    FarOrbits.id("barnarda_c_biome_tree"))), Optional.empty());
    public static final DeferredBlock<RotatedPillarBlock> BARNARDA_C_LOG = block("barnarda_c_log", BarnardaWood.Log::new,
            () -> BlockBehaviour.Properties.ofFullCopy(Blocks.OAK_LOG));
    public static final DeferredBlock<Block> BARNARDA_C_LEAVES = block("barnarda_c_leaves", BarnardaWood.Leaves::new,
            () -> BlockBehaviour.Properties.ofFullCopy(Blocks.OAK_LEAVES));
    public static final DeferredBlock<SaplingBlock> BARNARDA_C_SAPLING = block("barnarda_c_sapling",
            p -> new SaplingBlock(BARNARDA_C_TREE, p), () -> BlockBehaviour.Properties.ofFullCopy(Blocks.OAK_SAPLING));
    public static final DeferredBlock<Block> BARNARDA_C_PLANKS = block("barnarda_c_planks", BarnardaWood.Planks::new,
            () -> BlockBehaviour.Properties.ofFullCopy(Blocks.OAK_PLANKS).mapColor(MapColor.GLOW_LICHEN));

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("stellaris_far_orbits", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.stellaris_far_orbits"))
            .icon(() -> new ItemStack(IO_STONE.get()))
            .displayItems((parameters, output) -> TAB_ITEMS.forEach(item -> output.accept(item.get())))
            .build());

    private FarOrbitsBlocks() {}

    private static DeferredBlock<Block> stone(String name) {
        return block(name, Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Blocks.STONE));
    }

    private static DeferredBlock<Block> stone(String name, MapColor colour) {
        return block(name, Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Blocks.STONE).mapColor(colour));
    }

    private static DeferredBlock<Block> surface(String name) {
        return block(name, Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Blocks.SAND));
    }

    private static <B extends Block> DeferredBlock<B> block(String name, Function<BlockBehaviour.Properties, B> factory,
                                                            Supplier<BlockBehaviour.Properties> properties) {
        DeferredBlock<B> block = BLOCKS.registerBlock(name, factory, properties);
        TAB_ITEMS.add(ITEMS.registerSimpleBlockItem(block));
        return block;
    }
}
