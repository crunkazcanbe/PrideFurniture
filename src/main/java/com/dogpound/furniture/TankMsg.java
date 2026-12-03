package com.dogpound.furniture;

import io.netty.buffer.ByteBuf;
import net.minecraft.entity.player.EntityPlayerMP;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.math.BlockPos;
import net.minecraftforge.fml.common.network.simpleimpl.IMessage;
import net.minecraftforge.fml.common.network.simpleimpl.IMessageHandler;
import net.minecraftforge.fml.common.network.simpleimpl.MessageContext;

/** client → server: a button in the tank menu (see {@link TileTank#action}); the server checks you're next to the tank */
public class TankMsg implements IMessage {
    long pos; int action, value;

    public TankMsg() {}
    public TankMsg(BlockPos pos, int action, int value) { this.pos = pos.toLong(); this.action = action; this.value = value; }

    @Override public void fromBytes(ByteBuf b) { pos = b.readLong(); action = b.readByte(); value = b.readInt(); }
    @Override public void toBytes(ByteBuf b) { b.writeLong(pos); b.writeByte(action); b.writeInt(value); }

    public static class Handler implements IMessageHandler<TankMsg, IMessage> {
        @Override public IMessage onMessage(TankMsg m, MessageContext ctx) {
            EntityPlayerMP p = ctx.getServerHandler().player;
            p.getServerWorld().addScheduledTask(() -> {
                BlockPos pos = BlockPos.fromLong(m.pos);
                if (p.getDistanceSq(pos.add(0.5, 0.5, 0.5)) > 64 || !p.world.isBlockLoaded(pos)) return;
                TileEntity t = p.world.getTileEntity(pos);
                if (t instanceof TileTank) ((TileTank) t).action(p, m.action, m.value);
            });
            return null;
        }
    }
}
