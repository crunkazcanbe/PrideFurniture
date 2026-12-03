package com.dogpound.furniture;

import io.netty.buffer.ByteBuf;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.player.EntityPlayerMP;
import net.minecraft.util.EnumParticleTypes;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.math.BlockPos;
import net.minecraftforge.fml.common.network.simpleimpl.IMessage;
import net.minecraftforge.fml.common.network.simpleimpl.IMessageHandler;
import net.minecraftforge.fml.common.network.simpleimpl.MessageContext;

/** client → server: a piano key (note 0-24 = F#3..F#5, voice = {@link Displays#VOICES}). The server plays it for everyone nearby. */
public class DisplayMsg implements IMessage {
    long pos; int note, voice;

    public DisplayMsg() {}
    public DisplayMsg(BlockPos pos, int note, int voice) { this.pos = pos.toLong(); this.note = note; this.voice = voice; }

    @Override public void fromBytes(ByteBuf b) { pos = b.readLong(); note = b.readByte(); voice = b.readByte(); }
    @Override public void toBytes(ByteBuf b) { b.writeLong(pos); b.writeByte(note); b.writeByte(voice); }

    public static class Handler implements IMessageHandler<DisplayMsg, IMessage> {
        @Override public IMessage onMessage(DisplayMsg m, MessageContext ctx) {
            EntityPlayerMP p = ctx.getServerHandler().player;
            p.getServerWorld().addScheduledTask(() -> {
                BlockPos pos = BlockPos.fromLong(m.pos);
                if (p.getDistanceSq(pos.add(0.5, 0.5, 0.5)) > 100 || !p.world.isBlockLoaded(pos)) return;
                IBlockState s = p.world.getBlockState(pos);
                if (!(s.getBlock() instanceof BlockFurniture) || ((BlockFurniture) s.getBlock()).def.kind != Defs.Kind.PIANO) return;
                int note = Math.max(0, Math.min(24, m.note));
                p.world.playSound(null, pos, Displays.VOICES[Math.floorMod(m.voice, Displays.VOICES.length)], SoundCategory.RECORDS, 3.0F,
                        (float) Math.pow(2.0, (note - 12) / 12.0));
                p.getServerWorld().spawnParticle(EnumParticleTypes.NOTE, pos.getX() + 0.5, pos.getY() + 1.3, pos.getZ() + 0.5, 0, note / 24.0, 0, 0, 1.0);
            });
            return null;
        }
    }
}
