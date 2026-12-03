package com.dogpound.furniture;

import net.minecraft.block.Block;
import net.minecraft.block.material.Material;
import net.minecraft.block.properties.PropertyDirection;
import net.minecraft.block.state.BlockFaceShape;
import net.minecraft.block.state.BlockStateContainer;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraft.util.EnumBlockRenderType;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.EnumHand;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.RayTraceResult;
import net.minecraft.world.IBlockAccess;
import net.minecraft.world.World;

/** The invisible second half of a 2-tall (fridge, shower) or 2-long (bathtub) piece. Everything goes to the main block. */
public class BlockFiller extends Block {
    public static final PropertyDirection TO_MAIN = PropertyDirection.create("to_main");

    public BlockFiller() {
        super(Material.IRON);
        setRegistryName(PrideFurniture.ID, "filler");
        setUnlocalizedName(PrideFurniture.ID + ".filler");
        setHardness(1.5F);
    }

    BlockPos main(IBlockAccess w, BlockPos pos) { return follow(w, pos.offset(w.getBlockState(pos).getValue(TO_MAIN))); }

    /** helpers can chain (a top corner of a wide tank points down to the side helper, which points to the main block) */
    static BlockPos follow(IBlockAccess w, BlockPos p) {
        for (int i = 0; i < 3; i++) {
            IBlockState s = w.getBlockState(p);
            if (s.getBlock() != PrideFurniture.FILLER) break;
            p = p.offset(s.getValue(TO_MAIN));
        }
        return p;
    }

    private BlockFurniture mainBlock(IBlockAccess w, BlockPos pos) {
        Block b = w.getBlockState(main(w, pos)).getBlock();
        return b instanceof BlockFurniture ? (BlockFurniture) b : null;
    }

    @Override protected BlockStateContainer createBlockState() { return new BlockStateContainer(this, TO_MAIN); }
    @Override public IBlockState getStateFromMeta(int m) { return getDefaultState().withProperty(TO_MAIN, EnumFacing.getFront(m & 7)); }
    @Override public int getMetaFromState(IBlockState s) { return s.getValue(TO_MAIN).getIndex(); }

    @Override public EnumBlockRenderType getRenderType(IBlockState s) { return EnumBlockRenderType.INVISIBLE; }
    @Override public boolean isOpaqueCube(IBlockState s) { return false; }
    @Override public boolean isFullCube(IBlockState s) { return false; }
    @Override public BlockFaceShape getBlockFaceShape(IBlockAccess w, IBlockState s, BlockPos p, EnumFacing f) { return BlockFaceShape.UNDEFINED; }

    @Override public AxisAlignedBB getBoundingBox(IBlockState s, IBlockAccess w, BlockPos pos) {
        BlockFurniture m = mainBlock(w, pos);
        if (m == null) return FULL_BLOCK_AABB;
        AxisAlignedBB b = m.getBoundingBox(w.getBlockState(main(w, pos)), w, main(w, pos));
        if (s.getValue(TO_MAIN) == EnumFacing.DOWN) return new AxisAlignedBB(b.minX, 0, b.minZ, b.maxX, 1, b.maxZ);
        return new AxisAlignedBB(Math.min(b.minX, 0.0625), b.minY, Math.min(b.minZ, 0.0625), Math.max(b.maxX, 0.9375), b.maxY, Math.max(b.maxZ, 0.9375));
    }

    @Override public boolean onBlockActivated(World w, BlockPos pos, IBlockState s, EntityPlayer p, EnumHand hand, EnumFacing side, float hx, float hy, float hz) {
        BlockFurniture m = mainBlock(w, pos);
        BlockPos mp = main(w, pos);
        // hit position relative to the main block, so big pieces know which part you clicked (tank hood, stand…)
        return m != null && m.onBlockActivated(w, mp, w.getBlockState(mp), p, hand, side,
                hx + pos.getX() - mp.getX(), hy + pos.getY() - mp.getY(), hz + pos.getZ() - mp.getZ());
    }

    /** left-click on the top half of a punching bag still punches it (batch 3) */
    @Override public void onBlockClicked(World w, BlockPos pos, EntityPlayer p) {
        BlockFurniture m = mainBlock(w, pos);
        if (m != null) m.onBlockClicked(w, main(w, pos), p);
    }

    @Override public void breakBlock(World w, BlockPos pos, IBlockState s) {
        BlockPos mp = follow(w, pos.offset(s.getValue(TO_MAIN)));
        if (w.getBlockState(mp).getBlock() instanceof BlockFurniture) w.destroyBlock(mp, true);
        super.breakBlock(w, pos, s);
    }

    @Override public int quantityDropped(java.util.Random r) { return 0; }

    // batch 2 A+B: climb the library ladder all the way up; a locked case's upper half is as tough as the case
    @Override public boolean isLadder(IBlockState s, IBlockAccess w, BlockPos pos, net.minecraft.entity.EntityLivingBase e) {
        BlockPos mp = main(w, pos); IBlockState ms = w.getBlockState(mp);
        return ms.getBlock() instanceof BlockFurniture && ms.getBlock().isLadder(ms, w, mp, e);
    }
    @Override public float getPlayerRelativeBlockHardness(IBlockState s, EntityPlayer p, World w, BlockPos pos) {
        BlockPos mp = main(w, pos); IBlockState ms = w.getBlockState(mp);
        return ms.getBlock() instanceof BlockFurniture ? ms.getPlayerRelativeBlockHardness(p, w, mp) : super.getPlayerRelativeBlockHardness(s, p, w, pos);
    }

    // beds: the head end / second sleeper / top bunk is a helper block, so bed questions go to the main block
    @Override public boolean isBed(IBlockState s, IBlockAccess w, BlockPos pos, @javax.annotation.Nullable net.minecraft.entity.Entity e) {
        BlockFurniture m = mainBlock(w, pos);
        return m != null && m.isBed(w.getBlockState(main(w, pos)), w, main(w, pos), e);
    }
    @Override public EnumFacing getBedDirection(IBlockState s, IBlockAccess w, BlockPos pos) {
        BlockFurniture m = mainBlock(w, pos);
        return m == null ? EnumFacing.NORTH : m.getBedDirection(w.getBlockState(main(w, pos)), w, main(w, pos));
    }
    @Override public BlockPos getBedSpawnPosition(IBlockState s, IBlockAccess w, BlockPos pos, @javax.annotation.Nullable EntityPlayer p) {
        BlockFurniture m = mainBlock(w, pos);
        return m == null ? null : m.getBedSpawnPosition(w.getBlockState(main(w, pos)), w, main(w, pos), p);
    }
    @Override public void setBedOccupied(IBlockAccess w, BlockPos pos, EntityPlayer p, boolean occupied) {}
    @Override public boolean isBedFoot(IBlockAccess w, BlockPos pos) { return false; }

    @Override public ItemStack getPickBlock(IBlockState s, RayTraceResult t, World w, BlockPos pos, EntityPlayer p) {
        BlockFurniture m = mainBlock(w, pos);
        return m == null ? ItemStack.EMPTY : new ItemStack(m);
    }
}
