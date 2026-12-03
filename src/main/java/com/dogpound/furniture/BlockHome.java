package com.dogpound.furniture;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import javax.annotation.Nullable;

import com.dogpound.furniture.Defs.Def;
import com.dogpound.furniture.Defs.Kind;
import net.minecraft.block.Block;
import net.minecraft.block.properties.PropertyBool;
import net.minecraft.block.state.BlockStateContainer;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityLiving;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.init.Items;
import net.minecraft.init.SoundEvents;
import net.minecraft.inventory.EntityEquipmentSlot;
import net.minecraft.item.ItemStack;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.EnumHand;
import net.minecraft.util.EnumParticleTypes;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.world.IBlockAccess;
import net.minecraft.world.World;

/**
 * Bedroom / office / garage furniture (batch 2, C + D). Same look-and-place rules as {@link BlockFurniture}, plus:
 * real beds (sleep, spawn point, two sleepers in big beds and bunks), compartments you open by clicking the drawer
 * you mean, moving parts ({@link #OPEN} swaps the baked model for the animated one), lights, seats, a safe.
 */
public class BlockHome extends BlockFurniture {
    /** a drawer / door / lid is moving or open: the baked model leaves the moving parts to HomeRenderer */
    public static final PropertyBool OPEN = PropertyBool.create("open");
    public static final int GUI_MACHINE = 100, GUI_VISE = 101, GUI_COMP = 110;

    private HomeLayout layout;

    public BlockHome(Def def) {
        super(def);
        setDefaultState(getDefaultState().withProperty(OPEN, false));
        if (def.kind == Kind.SAFE) setHardness(25F).setResistance(6000F);
        if (def.kind == Kind.SCONCE) setHardness(0.6F);
        if (def.kind == Kind.BED || def.kind == Kind.LOUNGE || def.kind == Kind.CHEST || def.kind == Kind.CHEVAL || def.kind == Kind.RACK)
            setSoundType(net.minecraft.block.SoundType.WOOD);
    }

    public static boolean handles(Kind k) {
        switch (k) {
            case BED: case NIGHTSTAND: case CASEGOOD: case WARDROBE: case DRESSING: case LOUNGE: case CHEST: case CHEVAL: case RACK:
            case FILING: case ROLLTOP: case SAFE: case VISE: case SEWING: case PATIO: case GRILL: case SCONCE: return true;
            default: return false;
        }
    }

    public HomeLayout layout() {
        if (layout == null) layout = HomeLayout.get(def.id);
        return layout;
    }

    // ------------------------------------------------------------------ state
    @Override protected BlockStateContainer createBlockState() { return new BlockStateContainer(this, FACING, COUNTER, ON, DIM, OPEN); }

    @Override public IBlockState getActualState(IBlockState s, IBlockAccess w, BlockPos pos) {
        s = super.getActualState(s, w, pos);
        TileEntity te = w.getTileEntity(pos);
        return s.withProperty(OPEN, te instanceof TileHome && ((TileHome) te).showParts);
    }

    @Override public IBlockState getStateForPlacement(World w, BlockPos pos, EnumFacing side, float hx, float hy, float hz, int meta, EntityLivingBase placer) {
        return super.getStateForPlacement(w, pos, side, hx, hy, hz, meta, placer).withProperty(ON, false);
    }

    @Override public TileEntity createTileEntity(World w, IBlockState s) {
        HomeLayout L = layout();
        boolean ticks = L != null && (!L.parts.isEmpty() || L.machine != null || TileHome.hasDisplay(L));
        return ticks ? new TileHome.Ticking() : new TileHome();
    }

    @Override public int getLightValue(IBlockState s, IBlockAccess w, BlockPos p) {
        return s.getBlock() == this && s.getValue(ON) && layout() != null ? layout().light : 0;
    }

    // ------------------------------------------------------------------ footprint: any mix of wide (w), long (l) and tall (t)
    @Override Map<BlockPos, EnumFacing> extras(BlockPos pos, IBlockState s) {
        Map<BlockPos, EnumFacing> m = new LinkedHashMap<>();
        EnumFacing f = s.getValue(FACING), right = f.rotateY(), back = f.getOpposite();
        int[] xs = def.has('W') ? new int[] {0, 1, -1} : def.has('w') ? new int[] {0, 1} : new int[] {0};
        int ls = def.has('l') ? 2 : 1, hs = def.has('t') ? 2 : 1;
        for (int y = 0; y < hs; y++) for (int l = 0; l < ls; l++) for (int x : xs) {
            if (x == 0 && l == 0 && y == 0) continue;
            BlockPos b = pos.offset(right, x).offset(back, l).up(y);
            m.put(b, y > 0 ? EnumFacing.DOWN : l > 0 ? f : x > 0 ? right.getOpposite() : right);   // each helper points one step toward the main block
        }
        return m;
    }

    @Override public void onBlockPlacedBy(World w, BlockPos pos, IBlockState s, EntityLivingBase placer, ItemStack stack) {
        super.onBlockPlacedBy(w, pos, s, placer, stack);
        TileEntity te = w.getTileEntity(pos);
        if (te instanceof TileHome && placer instanceof EntityPlayer && def.kind == Kind.SAFE) { ((TileHome) te).owner = placer.getUniqueID(); te.markDirty(); }
    }

    // ------------------------------------------------------------------ the safe is reinforced: only its owner can break it
    private boolean guarded(World w, BlockPos pos, EntityPlayer p) {
        if (def.kind != Kind.SAFE || p.capabilities.isCreativeMode) return false;
        TileEntity te = w.getTileEntity(pos);
        return te instanceof TileHome && ((TileHome) te).owner != null && !((TileHome) te).owner.equals(p.getUniqueID());
    }

    @Override public float getPlayerRelativeBlockHardness(IBlockState s, EntityPlayer p, World w, BlockPos pos) {
        return guarded(w, pos, p) ? 0 : super.getPlayerRelativeBlockHardness(s, p, w, pos);
    }

    @Override public boolean removedByPlayer(IBlockState s, World w, BlockPos pos, EntityPlayer p, boolean willHarvest) {
        if (guarded(w, pos, p)) {
            if (!w.isRemote) p.sendStatusMessage(new TextComponentString("§c🔒 This safe isn't yours. It won't budge."), true);
            return false;
        }
        return super.removedByPlayer(s, w, pos, p, willHarvest);
    }

    @Override public boolean canEntityDestroy(IBlockState s, IBlockAccess w, BlockPos pos, Entity e) {
        return def.kind != Kind.SAFE && super.canEntityDestroy(s, w, pos, e);        // not even a wither gets into a safe
    }

    // ------------------------------------------------------------------ beds
    @Override public boolean isBed(IBlockState s, IBlockAccess w, BlockPos pos, @Nullable Entity e) { return layout() != null && !layout().beds.isEmpty(); }
    @Override public EnumFacing getBedDirection(IBlockState s, IBlockAccess w, BlockPos pos) { return w.getBlockState(pos).getValue(FACING).getOpposite(); }
    @Override public boolean isBedFoot(IBlockAccess w, BlockPos pos) { return true; }
    @Override public void setBedOccupied(IBlockAccess w, BlockPos pos, EntityPlayer p, boolean occupied) {}

    /** where you stand up / respawn: a free 2-high spot with floor next to the bed (pos is the main block) */
    @Override @Nullable public BlockPos getBedSpawnPosition(IBlockState s, IBlockAccess w, BlockPos pos, @Nullable EntityPlayer p) {
        if (!(w instanceof World)) return null;
        World world = (World) w;
        EnumFacing f = w.getBlockState(pos).getBlock() == this ? w.getBlockState(pos).getValue(FACING) : EnumFacing.NORTH;
        BlockPos front = pos.offset(f);
        for (int r = 0; r <= 2; r++) for (int dy = 0; dy >= -1; dy--)
            for (BlockPos b : BlockPos.getAllInBox(front.add(-r, dy, -r), front.add(r, dy, r))) {
                if (r > 0 && Math.abs(b.getX() - front.getX()) < r && Math.abs(b.getZ() - front.getZ()) < r) continue;
                if (world.getBlockState(b.down()).isSideSolid(world, b.down(), EnumFacing.UP) && free(world, b) && free(world, b.up())) return b;
            }
        for (BlockPos b : BlockPos.getAllInBox(pos.add(-3, -1, -3), pos.add(3, 2, 3)))
            if (world.getBlockState(b.down()).isSideSolid(world, b.down(), EnumFacing.UP) && free(world, b) && free(world, b.up())) return b;
        return null;
    }

    private static boolean free(World w, BlockPos b) { IBlockState s = w.getBlockState(b); return s.getCollisionBoundingBox(w, b) == null && !s.getMaterial().isLiquid(); }

    private void sleep(World w, BlockPos pos, IBlockState s, EntityPlayer p, double mx, double my) {
        EnumFacing f = s.getValue(FACING);
        List<HomeLayout.Bed> beds = layout().beds;
        HomeLayout.Bed pick = beds.get(0);
        int col = mx >= 16 ? 1 : 0, up = my >= 16 ? 1 : 0;
        for (HomeLayout.Bed b : beds) if (b.col == col && b.up == up) pick = b;
        BlockPos head = pos.offset(f.getOpposite()).offset(f.rotateY(), pick.col).up(pick.up);
        for (HomeLayout.Bed b : beds) {                                // that side is taken → the other one
            if (!taken(w, head)) break;
            head = pos.offset(f.getOpposite()).offset(f.rotateY(), b.col).up(b.up);
        }
        if (taken(w, head)) { p.sendStatusMessage(new TextComponentString("§7This bed is occupied."), true); return; }
        EntityPlayer.SleepResult r = p.trySleep(head);
        switch (r) {
            case OK: return;
            case NOT_POSSIBLE_NOW:
                p.setSpawnPoint(head, false);
                p.sendStatusMessage(new TextComponentString("§d🛏 Spawn point set. §7You can only sleep at night or during thunderstorms."), true);
                return;
            case NOT_SAFE: p.sendStatusMessage(new TextComponentString("§cYou may not rest now; there are monsters nearby."), true); return;
            case TOO_FAR_AWAY: p.sendStatusMessage(new TextComponentString("§7You're too far away to get into bed."), true); return;
            case NOT_POSSIBLE_HERE: p.sendStatusMessage(new TextComponentString("§7You can't sleep in this dimension."), true); return;
            default: p.sendStatusMessage(new TextComponentString("§7You can't sleep right now."), true);
        }
    }

    private static boolean taken(World w, BlockPos head) {
        for (EntityPlayer o : w.playerEntities) if (o.isPlayerSleeping() && head.equals(o.bedLocation)) return true;
        return false;
    }

    // ------------------------------------------------------------------ redstone lights
    @Override public void neighborChanged(IBlockState s, World w, BlockPos pos, Block from, BlockPos fromPos) {
        super.neighborChanged(s, w, pos, from, fromPos);
        if (w.isRemote || layout() == null || !layout().redstone) return;
        TileEntity te = w.getTileEntity(pos);
        if (!(te instanceof TileHome)) return;
        TileHome t = (TileHome) te;
        boolean p = w.isBlockPowered(pos);
        if (p != t.powered) {
            t.powered = p;
            t.markDirty();
            if (s.getValue(ON) != p) w.setBlockState(pos, s.withProperty(ON, p), 3);
        }
    }

    // ------------------------------------------------------------------ using it
    /** the hit, in pixels of the north-facing model (hx/hy/hz are relative to the main block, in world axes) */
    static double[] local(EnumFacing f, float hx, float hy, float hz) {
        double x, z;
        switch (f) {
            case EAST: x = hz; z = 1 - hx; break;
            case SOUTH: x = 1 - hx; z = 1 - hz; break;
            case WEST: x = 1 - hz; z = hx; break;
            default: x = hx; z = hz;
        }
        return new double[] {x * 16, hy * 16, z * 16};
    }

    @Override
    public boolean onBlockActivated(World w, BlockPos pos, IBlockState s, EntityPlayer p, EnumHand hand, EnumFacing side, float hx, float hy, float hz) {
        if (hand != EnumHand.MAIN_HAND) return false;
        HomeLayout L = layout();
        TileEntity te = w.getTileEntity(pos);
        if (L == null || !(te instanceof TileHome)) return false;
        TileHome t = (TileHome) te;
        ItemStack held = p.getHeldItem(hand);
        double[] lp = local(s.getValue(FACING), hx, hy, hz);

        if ("safe".equals(L.machine)) {                                   // the dial menu is client-only; it asks the server to open up
            if (w.isRemote) com.dogpound.furniture.client.HomeClient.openSafe(pos, t.hasCode);
            return true;
        }
        if (w.isRemote) return true;

        // a named name tag labels the drawer you click
        int k = L.compAt(lp[0], lp[1], lp[2]);
        if (held.getItem() == Items.NAME_TAG && held.hasDisplayName() && k >= 0) {
            t.labels[k] = held.getDisplayName();
            t.sync();
            p.sendStatusMessage(new TextComponentString("§d🏷 Labelled \"" + held.getDisplayName() + "\"."), true);
            w.playSound(null, pos, SoundEvents.ENTITY_ITEMFRAME_ADD_ITEM, SoundCategory.BLOCKS, 0.6F, 1.4F);
            return true;
        }

        if (!L.beds.isEmpty()) {
            if (p.isSneaking()) {
                if ("on".equals(L.sneakToggle)) { flip(w, pos, s); return true; }
                if (!L.comps.isEmpty()) { open(w, pos, p, t, L, k >= 0 ? k : 0); return true; }
            }
            if (k >= 0) { open(w, pos, p, t, L, k); return true; }
            sleep(w, pos, s, p, lp[0], lp[1]);
            return true;
        }

        if (L.mirror != null) {                                           // the standing mirror tilts
            int d = p.isSneaking() ? -5 : 5;
            if (Math.abs(t.tilt + d) > 20) d = -d;
            t.tilt += d;
            t.sync();
            w.playSound(null, pos, SoundEvents.BLOCK_WOODEN_TRAPDOOR_CLOSE, SoundCategory.BLOCKS, 0.3F, 1.8F);
            p.sendStatusMessage(new TextComponentString("§7Mirror tilted to " + t.tilt + "°."), true);
            return true;
        }

        if ("sewing".equals(L.machine)) { p.openGui(PrideFurniture.INSTANCE, GUI_MACHINE, w, pos.getX(), pos.getY(), pos.getZ()); return true; }
        if ("grill".equals(L.machine)) {
            if (p.isSneaking() && held.isEmpty()) { t.setToggled(!t.toggled); return true; }
            p.openGui(PrideFurniture.INSTANCE, GUI_MACHINE, w, pos.getX(), pos.getY(), pos.getZ());
            return true;
        }
        if ("vise".equals(L.machine)) {
            if (k == 1 && !held.isEmpty() && t.inv().getStackInSlot(L.comps.get(1).first).isEmpty()) {   // clamp what you hold in the vise
                t.inv().setStackInSlot(L.comps.get(1).first, held.splitStack(1));
                w.playSound(null, pos, SoundEvents.BLOCK_ANVIL_PLACE, SoundCategory.BLOCKS, 0.3F, 1.7F);
                return true;
            }
            p.openGui(PrideFurniture.INSTANCE, GUI_VISE, w, pos.getX(), pos.getY(), pos.getZ());
            return true;
        }

        // hang armour straight onto a rail / rack
        if (k >= 0 && "hang".equals(L.comps.get(k).show) && armor(held) && (L.comps.get(k).needs == null || t.toggled)) {
            HomeLayout.Comp c = L.comps.get(k);
            for (int i = 0; i < c.slots; i++) if (t.inv().getStackInSlot(c.first + i).isEmpty()) {
                t.inv().setStackInSlot(c.first + i, held.splitStack(1));
                w.playSound(null, pos, SoundEvents.ITEM_ARMOR_EQUIP_LEATHER, SoundCategory.BLOCKS, 0.7F, 1.1F);
                return true;
            }
            p.sendStatusMessage(new TextComponentString("§7Every hanger is full."), true);
            return true;
        }

        if (L.seat >= 0) {
            boolean sit = L.sneakSeat ? p.isSneaking() : L.sneakGui ? !p.isSneaking() : true;
            if (sit || L.comps.isEmpty()) { EntitySeat.sit(w, pos, p, L.seat); return true; }
            open(w, pos, p, t, L, 0);
            return true;
        }

        if ("on".equals(L.toggle) && HomeLayout.in(L.toggleHit, lp[0], lp[1], lp[2])) { flip(w, pos, s); return true; }

        if (L.comps.isEmpty()) return false;
        if (p.isSneaking() && held.isEmpty() && L.hasToggleParts() && t.toggled) { t.setToggled(false); return true; }
        if (k < 0) {
            if (L.hasToggleParts() && !t.toggled) { t.setToggled(true); return true; }
            k = 0;
        }
        open(w, pos, p, t, L, k);
        return true;
    }

    static boolean armor(ItemStack s) {
        return !s.isEmpty() && EntityLiving.getSlotForItemStack(s).getSlotType() == EntityEquipmentSlot.Type.ARMOR;
    }

    private void flip(World w, BlockPos pos, IBlockState s) {
        w.setBlockState(pos, s.withProperty(ON, !s.getValue(ON)), 3);
        w.playSound(null, pos, def.kind == Kind.BED || def.kind == Kind.PATIO ? SoundEvents.BLOCK_CLOTH_PLACE : SoundEvents.BLOCK_LEVER_CLICK,
                SoundCategory.BLOCKS, 0.5F, s.getValue(ON) ? 0.7F : 1.0F);
    }

    /** open compartment k (rolls the tambour / opens the doors first if they're shut) */
    static void open(World w, BlockPos pos, EntityPlayer p, TileHome t, HomeLayout L, int k) {
        HomeLayout.Comp c = L.comps.get(k);
        if (c.needs != null && !t.toggled) { t.setToggled(true); return; }
        p.openGui(PrideFurniture.INSTANCE, GUI_COMP + k, w, pos.getX(), pos.getY(), pos.getZ());
    }

    // ------------------------------------------------------------------ looks alive
    @Override public void randomDisplayTick(IBlockState s, World w, BlockPos pos, Random r) {
        if (def.kind == Kind.GRILL && s.getValue(ON)) {
            for (int i = 0; i < 3; i++)
                w.spawnParticle(r.nextInt(3) == 0 ? EnumParticleTypes.SMOKE_LARGE : EnumParticleTypes.SMOKE_NORMAL,
                        pos.getX() + 0.3 + r.nextDouble() * 0.4, pos.getY() + 1.05, pos.getZ() + 0.3 + r.nextDouble() * 0.4, 0, 0.04, 0);
            if (r.nextInt(4) == 0) w.spawnParticle(EnumParticleTypes.LAVA, pos.getX() + 0.5, pos.getY() + 0.75, pos.getZ() + 0.5, 0, 0, 0);
            if (r.nextInt(5) == 0) w.playSound(pos.getX() + 0.5, pos.getY() + 0.8, pos.getZ() + 0.5, SoundEvents.BLOCK_FURNACE_FIRE_CRACKLE, SoundCategory.BLOCKS, 0.5F, 1.4F, false);
        }
        if (def.kind == Kind.SCONCE && s.getValue(ON) && def.id.contains("brass") && r.nextInt(4) == 0) {
            EnumFacing f = s.getValue(FACING);
            for (double lx : new double[] {3.5 / 16, 12.5 / 16}) {
                double[] p = world(f, lx, 15.2 / 16, 11 / 16.0);
                w.spawnParticle(EnumParticleTypes.SMOKE_NORMAL, pos.getX() + p[0], pos.getY() + p[1], pos.getZ() + p[2], 0, 0.01, 0);
            }
        }
    }

    /** model point (block units) → world offset inside the block for this facing */
    public static double[] world(EnumFacing f, double x, double y, double z) {
        switch (f) {
            case EAST: return new double[] {1 - z, y, x};
            case SOUTH: return new double[] {1 - x, y, 1 - z};
            case WEST: return new double[] {z, y, 1 - x};
            default: return new double[] {x, y, z};
        }
    }

    @Override public void addInformation(ItemStack stack, World w, List<String> tip, net.minecraft.client.util.ITooltipFlag flag) {
        super.addInformation(stack, w, tip, flag);
        HomeLayout L = layout();
        if (L != null && L.comps.size() > 1) tip.add("§8" + L.comps.size() + " compartments, " + L.slots + " slots");
    }
}
