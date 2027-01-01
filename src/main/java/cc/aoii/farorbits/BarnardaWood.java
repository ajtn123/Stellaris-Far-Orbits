// SPDX-License-Identifier: LGPL-3.0-only
package cc.aoii.farorbits;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.UntintedParticleLeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.neoforged.neoforge.common.extensions.IBlockExtension;

/** Oak's physical properties are copied at registration. Fire uses a separate per-block lookup. */
interface BarnardaWood extends IBlockExtension {
    Block oak();

    @Override
    default int getFlammability(BlockState state, BlockGetter level, BlockPos pos, Direction face) {
        return state.getValueOrElse(BlockStateProperties.WATERLOGGED, false) ? 0
                : oak().defaultBlockState().getFlammability(level, pos, face);
    }

    @Override
    default int getFireSpreadSpeed(BlockState state, BlockGetter level, BlockPos pos, Direction face) {
        return state.getValueOrElse(BlockStateProperties.WATERLOGGED, false) ? 0
                : oak().defaultBlockState().getFireSpreadSpeed(level, pos, face);
    }

    final class Log extends RotatedPillarBlock implements BarnardaWood {
        Log(Properties properties) { super(properties); }
        @Override public Block oak() { return Blocks.OAK_LOG; }
    }

    final class Planks extends Block implements BarnardaWood {
        Planks(Properties properties) { super(properties); }
        @Override public Block oak() { return Blocks.OAK_PLANKS; }
    }

    final class Leaves extends UntintedParticleLeavesBlock implements BarnardaWood {
        Leaves(Properties properties) {
            super(0.01F, ColorParticleOption.create(ParticleTypes.TINTED_LEAVES, 0xFF589664), properties);
        }

        @Override public Block oak() { return Blocks.OAK_LEAVES; }
    }
}
