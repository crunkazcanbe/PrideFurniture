package com.dogpound.furniture;

import com.dogpound.furniture.Defs.Kind;
import net.minecraft.block.state.IBlockState;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.network.NetworkManager;
import net.minecraft.network.play.server.SPacketUpdateTileEntity;
import net.minecraft.util.ITickable;

/** Batch 3 (working deco): dimmer level, redstone memory, board text, fan spin, gym / bag counters, mailbox owner. */
public class TileDeco extends TileFurniture implements ITickable {
    /** LIGHT dimmer step 0..3 (100/75/50/25 %), redstone strength that drives it (0 = hand control) */
    public int level, power;
    public boolean powered, h24;
    public String text = "", owner = "";
    /** blinds rolling one row at a time: bit0 on, bit1 dim, bit2 pending */
    public int pending;
    public int hits, work, tick;
    public long hitAt, hugAt;
    /** client only: fan blade angle and speed (eases up and down) */
    public float angle, speed;
    /** client only: when the punching bag was last hit and from which way */
    public long swingAt;
    public float swingYaw;

    @Override public void update() {
        Defs.Def d = def();
        if (d == null) return;
        tick++;
        Deco.tick(this, d, world.getBlockState(pos));
    }

    @Override public void onLoad() { if (world != null && !world.isRemote) Deco.loaded(this); }

    @Override public void readFromNBT(NBTTagCompound t) {
        super.readFromNBT(t);
        level = t.getInteger("level"); power = t.getInteger("power"); powered = t.getBoolean("powered"); h24 = t.getBoolean("h24");
        text = t.getString("text"); owner = t.getString("owner"); pending = t.getInteger("pending"); hugAt = t.getLong("hugAt");
    }

    @Override public NBTTagCompound writeToNBT(NBTTagCompound t) {
        super.writeToNBT(t);
        t.setInteger("level", level); t.setInteger("power", power); t.setBoolean("powered", powered); t.setBoolean("h24", h24);
        t.setString("text", text); t.setString("owner", owner); t.setInteger("pending", pending); t.setLong("hugAt", hugAt);
        return t;
    }

    // client sync: what the renderer + light level need
    @Override public NBTTagCompound getUpdateTag() {
        NBTTagCompound t = super.getUpdateTag();
        t.setInteger("level", level); t.setInteger("power", power); t.setBoolean("h24", h24); t.setString("text", text);
        return t;
    }
    @Override public SPacketUpdateTileEntity getUpdatePacket() { return new SPacketUpdateTileEntity(pos, 0, getUpdateTag()); }
    @Override public void onDataPacket(NetworkManager net, SPacketUpdateTileEntity pkt) {
        super.onDataPacket(net, pkt);
        read(pkt.getNbtCompound());
        world.checkLight(pos);
    }
    @Override public void handleUpdateTag(NBTTagCompound t) { super.handleUpdateTag(t); read(t); }
    private void read(NBTTagCompound t) { level = t.getInteger("level"); power = t.getInteger("power"); h24 = t.getBoolean("h24"); text = t.getString("text"); }

    boolean is(Kind k) { Defs.Def d = def(); return d != null && d.kind == k; }
    IBlockState state() { return world.getBlockState(pos); }
}
