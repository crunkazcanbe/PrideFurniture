package com.dogpound.furniture;

import io.netty.buffer.ByteBuf;
import net.minecraft.entity.player.EntityPlayerMP;
import net.minecraft.init.SoundEvents;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.text.TextComponentString;
import net.minecraftforge.fml.common.network.ByteBufUtils;
import net.minecraftforge.fml.common.network.simpleimpl.IMessage;
import net.minecraftforge.fml.common.network.simpleimpl.IMessageHandler;
import net.minecraftforge.fml.common.network.simpleimpl.MessageContext;

/** client → server for bedroom / office pieces: switch drawer tab, label a drawer, try / set a safe combination. */
public class HomeMsg implements IMessage {
    public static final int SWITCH = 0, LABEL = 1, SAFE_TRY = 2, SAFE_SET = 3;
    long pos; int action, value; String text = "";

    public HomeMsg() {}
    public HomeMsg(BlockPos pos, int action, int value, String text) { this.pos = pos.toLong(); this.action = action; this.value = value; this.text = text == null ? "" : text; }

    @Override public void fromBytes(ByteBuf b) { pos = b.readLong(); action = b.readByte(); value = b.readInt(); text = ByteBufUtils.readUTF8String(b); }
    @Override public void toBytes(ByteBuf b) { b.writeLong(pos); b.writeByte(action); b.writeInt(value); ByteBufUtils.writeUTF8String(b, text); }

    public static class Handler implements IMessageHandler<HomeMsg, IMessage> {
        @Override public IMessage onMessage(HomeMsg m, MessageContext ctx) {
            EntityPlayerMP p = ctx.getServerHandler().player;
            p.getServerWorld().addScheduledTask(() -> handle(p, m));
            return null;
        }
    }

    static void handle(EntityPlayerMP p, HomeMsg m) {
        BlockPos pos = BlockPos.fromLong(m.pos);
        if (!p.world.isBlockLoaded(pos) || p.getDistanceSq(pos.add(0.5, 0.5, 0.5)) > 64) return;
        TileEntity te = p.world.getTileEntity(pos);
        if (!(te instanceof TileHome)) return;
        TileHome t = (TileHome) te;
        HomeLayout L = t.layout();
        if (L == null) return;
        switch (m.action) {
            case SWITCH:
                if (m.value < 0 || m.value >= L.comps.size()) return;
                if (t.isSafe() && !(p.openContainer instanceof ContainerHome && ((ContainerHome) p.openContainer).tile == t)) return;   // no tab-hopping into a locked safe
                BlockHome.open(p.world, pos, p, t, L, m.value);
                return;
            case LABEL:
                if (m.value < 0 || m.value >= t.labels.length) return;
                String s = m.text.trim();
                t.labels[m.value] = s.isEmpty() ? null : s.substring(0, Math.min(24, s.length()));
                t.sync();
                return;
            case SAFE_TRY:
                if (!t.isSafe() || t.code < 0) return;
                long now = p.world.getTotalWorldTime();
                if (now < t.lockedUntil) {
                    p.sendStatusMessage(new TextComponentString("§c🔒 Locked out. Try again in " + (t.lockedUntil - now) / 20 + "s."), true);
                    return;
                }
                if (m.value == t.code) {
                    t.fails = 0;
                    p.world.playSound(null, pos, SoundEvents.BLOCK_IRON_DOOR_OPEN, SoundCategory.BLOCKS, 0.7F, 1.3F);
                    BlockHome.open(p.world, pos, p, t, L, 0);
                } else {
                    t.fails++;
                    p.world.playSound(null, pos, SoundEvents.BLOCK_NOTE_BASS, SoundCategory.BLOCKS, 1F, 0.5F);
                    if (t.fails >= 3) {
                        t.fails = 0;
                        t.lockedUntil = now + 20 * 30;
                        for (int i = 0; i < 3; i++) p.world.playSound(null, pos, SoundEvents.BLOCK_NOTE_PLING, SoundCategory.BLOCKS, 1.5F, 2F - i * 0.3F);
                        p.sendStatusMessage(new TextComponentString("§c🚨 Wrong combination three times: the safe locks for 30 seconds."), true);
                    } else p.sendStatusMessage(new TextComponentString("§c✖ Wrong combination."), true);
                }
                return;
            case SAFE_SET: {
                if (!t.isSafe() || m.value < 0 || m.value > 999999) return;
                boolean fresh = t.code < 0 && (t.owner == null || t.owner.equals(p.getUniqueID()));
                boolean inside = p.openContainer instanceof ContainerHome && ((ContainerHome) p.openContainer).tile == t;
                if (!fresh && !inside) return;
                t.code = m.value;
                if (t.owner == null) t.owner = p.getUniqueID();
                t.sync();
                p.sendStatusMessage(new TextComponentString(String.format("§a🔐 Combination set: %02d-%02d-%02d. Don't forget it!", m.value / 10000, m.value / 100 % 100, m.value % 100)), false);
                p.world.playSound(null, pos, SoundEvents.BLOCK_IRON_TRAPDOOR_CLOSE, SoundCategory.BLOCKS, 0.7F, 1.6F);
                BlockHome.open(p.world, pos, p, t, L, 0);
                return;
            }
            default:
        }
    }
}
