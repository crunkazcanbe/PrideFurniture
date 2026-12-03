package com.dogpound.furniture;

import com.dogpound.furniture.Defs.Def;
import com.dogpound.furniture.Defs.Kind;
import net.minecraft.block.Block;
import net.minecraft.block.BlockBush;
import net.minecraft.block.IGrowable;
import net.minecraft.block.state.IBlockState;
import net.minecraft.init.SoundEvents;
import net.minecraft.item.Item;
import net.minecraft.item.ItemBlock;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.network.NetworkManager;
import net.minecraft.network.play.server.SPacketUpdateTileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.ITickable;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraftforge.common.IPlantable;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.items.CapabilityItemHandler;
import net.minecraftforge.items.ItemStackHandler;

/**
 * Shelves, cases, cubbies, the library, tables, hutches, the clock, the record player… Its inventory goes to the client
 * too (the renderer draws every item where it sits). Display spots come first in the inventory, then each storage section.
 */
public class TileDisplay extends TileFurniture {
    public int bins;                    // cube storage: which cubbies hold a fabric bin
    public long lockId, playStart, ladderAt;
    public boolean locked, chimes = true, ladder;
    public float ladderFrom;
    public final int[] grow = new int[16];
    private int lastHour = -1, chimeTick = -1, strikes;

    public Displays.Layout layout() { Def d = def(); return Displays.layout(d == null ? "" : d.id); }

    public int spotCount() { return layout().spots.length; }

    /** cubbies with a bin and the extendable table's leaf (while it's out) don't show anything */
    public boolean spotActive(int i, boolean on) {
        Def d = def();
        if (i >= spotCount()) return false;
        if (d != null && d.kind == Kind.CUBBY) return (bins & 1 << i) == 0;
        for (int l : layout().leaf) if (l == i) return on;
        return true;
    }

    @Override public void markDirty() {
        super.markDirty();
        if (world != null && !world.isRemote) { IBlockState s = world.getBlockState(pos); world.notifyBlockUpdate(pos, s, s, 2); }
    }

    // ------------------------------------------------------------------ ticking pieces
    public static class Ticking extends TileDisplay implements ITickable {
        @Override public void update() { if (!world.isRemote) tick(); }
    }

    private int ticks;

    void tick() {
        Def d = def();
        if (d == null) return;
        ticks++;
        switch (d.kind) {
            case PLANTER: if (ticks % 20 == 0) grow(); break;
            case TURNTABLE:
                if (playStart > 0 && ticks % 20 == 0 && world.getTotalWorldTime() - playStart > Displays.length(inv().getStackInSlot(0)) * 20L + 40) {
                    playStart = -1;          // the song ended: arm back on its rest, disc stays on
                    sync();
                }
                break;
            case GRANDFATHER: clock(); break;
            case ROCKER:
                if (ticks % 5 == 0) {
                    boolean sat = false;
                    for (EntitySeat s : world.getEntitiesWithinAABB(EntitySeat.class, new AxisAlignedBB(pos))) sat |= !s.getPassengers().isEmpty();
                    IBlockState st = world.getBlockState(pos);
                    if (st.getBlock() instanceof BlockFurniture && st.getValue(BlockFurniture.ON) != sat) world.setBlockState(pos, st.withProperty(BlockFurniture.ON, sat), 3);
                }
                break;
            default:
        }
    }

    static boolean plant(ItemStack s) {
        Item i = s.getItem();
        if (i instanceof IPlantable) return true;
        if (!(i instanceof ItemBlock)) return false;
        Block b = ((ItemBlock) i).getBlock();
        return b instanceof IPlantable || b instanceof BlockBush || b instanceof IGrowable;
    }

    /** plants on a stand grow a stage now and then (about 1½ min per stage); a full-grown one makes another of itself */
    private void grow() {
        ItemStackHandler inv = inv();
        boolean changed = false;
        for (int i = 0; i < Math.min(spotCount(), grow.length); i++) {
            ItemStack s = inv.getStackInSlot(i);
            if (s.isEmpty() || !plant(s) || world.rand.nextInt(90) != 0) continue;
            if (++grow[i] >= 4) {
                grow[i] = 0;
                if (s.getCount() < Math.min(16, s.getMaxStackSize())) { s.grow(1); world.playSound(null, pos, SoundEvents.BLOCK_GRASS_PLACE, SoundCategory.BLOCKS, 0.5F, 1.2F); }
            }
            changed = true;
        }
        if (changed) markDirty();
    }

    // Westminster quarters (note-block semitones above F#3) then one bong per hour
    private static final int[] MELODY = {14, 12, 10, 5, 10, 14, 12, 5, 10, 12, 14, 10, 14, 10, 12, 5};
    private static int at(int k) { return k * 10 + k / 4 * 14; }
    private static final int STRIKE0 = at(15) + 34;

    void chime(int hourStrikes) { chimeTick = 0; strikes = hourStrikes; }

    private void clock() {
        int hour = (int) ((world.getWorldTime() + 6000) % 24000 / 1000);
        if (lastHour < 0) lastHour = hour;
        else if (hour != lastHour) {
            lastHour = hour;
            if (chimes) chime(hour % 12 == 0 ? 12 : hour % 12);
        }
        if (chimeTick < 0) return;
        int c = chimeTick++;
        for (int k = 0; k < MELODY.length; k++) if (at(k) == c)
            world.playSound(null, pos.up(), SoundEvents.BLOCK_NOTE_BELL, SoundCategory.BLOCKS, 1.6F, (float) Math.pow(2, (MELODY[k] - 12) / 12.0));
        if (c >= STRIKE0 && (c - STRIKE0) % 36 == 0) {
            if ((c - STRIKE0) / 36 < strikes) {
                world.playSound(null, pos.up(), SoundEvents.BLOCK_NOTE_BELL, SoundCategory.BLOCKS, 2.0F, 0.5F);
                world.playSound(null, pos.up(), SoundEvents.BLOCK_NOTE_BASS, SoundCategory.BLOCKS, 1.6F, 0.5F);
            } else chimeTick = -1;
        }
    }

    // ------------------------------------------------------------------ saving + syncing (the client needs the items to draw them)
    @Override public void readFromNBT(NBTTagCompound t) {
        super.readFromNBT(t);
        bins = t.getInteger("bins");
        lockId = t.getLong("lockId");
        locked = t.getBoolean("locked");
        chimes = !t.hasKey("chimes") || t.getBoolean("chimes");
        ladder = t.getBoolean("ladder");
        ladderFrom = t.getFloat("ladderFrom");
        ladderAt = t.getLong("ladderAt");
        playStart = t.getLong("playStart");
        int[] g = t.getIntArray("grow");
        System.arraycopy(g, 0, grow, 0, Math.min(g.length, grow.length));
    }

    @Override public NBTTagCompound writeToNBT(NBTTagCompound t) {
        super.writeToNBT(t);
        t.setInteger("bins", bins);
        t.setLong("lockId", lockId);
        t.setBoolean("locked", locked);
        t.setBoolean("chimes", chimes);
        t.setBoolean("ladder", ladder);
        t.setFloat("ladderFrom", ladderFrom);
        t.setLong("ladderAt", ladderAt);
        t.setLong("playStart", playStart);
        t.setIntArray("grow", grow);
        return t;
    }

    @Override public NBTTagCompound getUpdateTag() { return writeToNBT(new NBTTagCompound()); }
    @Override public SPacketUpdateTileEntity getUpdatePacket() { return new SPacketUpdateTileEntity(pos, 0, getUpdateTag()); }
    @Override public void onDataPacket(NetworkManager net, SPacketUpdateTileEntity pkt) { readFromNBT(pkt.getNbtCompound()); }
    @Override public void handleUpdateTag(NBTTagCompound t) { readFromNBT(t); }

    /** a locked case keeps hoppers out too */
    @Override public boolean hasCapability(Capability<?> cap, EnumFacing f) {
        if (cap == CapabilityItemHandler.ITEM_HANDLER_CAPABILITY && locked) return false;
        return super.hasCapability(cap, f);
    }
    @Override public <T> T getCapability(Capability<T> cap, EnumFacing f) {
        if (cap == CapabilityItemHandler.ITEM_HANDLER_CAPABILITY && locked) return null;
        return super.getCapability(cap, f);
    }
}
