// SPDX-License-Identifier: LGPL-3.0-only
// Block set and properties follow GregTech Odyssey's GTOCore (LGPL-3.0) at 3121e23:
// src/main/java/com/gtocore/common/data/GTOBlocks.java. Changes: registered under stellaris_far_orbits with NeoForge's
// DeferredRegister; stones copy vanilla stone and surface blocks copy vanilla sand without falling. The Saturn Ring's
// blocks follow GTOCore-Main's GTOBlocks in the same way. Sky Stone stands in for Ad Astra's block of that name (MIT
// code), which the Saturn Ring's terrain uses; like Ad Astra's, it copies vanilla stone.
package io.github.ajtn123.farorbits;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.List;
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

    public static final DeferredBlock<RotatedPillarBlock> BARNARDA_C_LOG = block("barnarda_c_log", RotatedPillarBlock::new,
            () -> BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_PURPLE).instrument(NoteBlockInstrument.BASS)
                    .strength(100).sound(SoundType.WOOD));
    // A plain block, as in GTOCore: Barnarda C's leaves do not decay.
    public static final DeferredBlock<Block> BARNARDA_C_LEAVES = block("barnarda_c_leaves", Block::new,
            () -> BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).strength(50).sound(SoundType.GRASS).noOcclusion());

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("stellaris_far_orbits", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.stellaris_far_orbits"))
            .icon(() -> new ItemStack(IO_STONE.get()))
            .displayItems((parameters, output) -> TAB_ITEMS.forEach(item -> output.accept(item.get())))
            .build());

    private FarOrbitsBlocks() {}

    private static DeferredBlock<Block> stone(String name) {
        return block(name, Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Blocks.STONE));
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
