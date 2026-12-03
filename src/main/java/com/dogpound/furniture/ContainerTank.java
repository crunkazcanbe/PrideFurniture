package com.dogpound.furniture;

import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.entity.player.InventoryPlayer;
import net.minecraft.inventory.Container;
import net.minecraft.inventory.Slot;
import net.minecraft.item.ItemStack;
import net.minecraftforge.items.SlotItemHandler;

/** The tank menu's slots: 3 decorations + your inventory. Everything else in that menu is buttons (TankMsg). */
public class ContainerTank extends Container {
    public static final int W = 256, DECO_Y = 160, INV_Y = 196;
    public final TileTank tile;

    public ContainerTank(InventoryPlayer pinv, TileTank tile) {
        this.tile = tile;
        for (int i = 0; i < tile.deco.getSlots(); i++) addSlotToContainer(new SlotItemHandler(tile.deco, i, 52 + i * 20, DECO_Y));
        int x = (W - 162) / 2;
        for (int r = 0; r < 3; r++) for (int c = 0; c < 9; c++) addSlotToContainer(new Slot(pinv, c + r * 9 + 9, x + c * 18, INV_Y + r * 18));
        for (int c = 0; c < 9; c++) addSlotToContainer(new Slot(pinv, c, x + c * 18, INV_Y + 58));
    }

    @Override public boolean canInteractWith(EntityPlayer p) {
        return !tile.isInvalid() && p.getDistanceSq(tile.getPos().add(0.5, 0.5, 0.5)) <= 64;
    }

    @Override public ItemStack transferStackInSlot(EntityPlayer p, int index) {
        Slot s = inventorySlots.get(index);
        if (s == null || !s.getHasStack()) return ItemStack.EMPTY;
        ItemStack st = s.getStack(), copy = st.copy();
        int n = tile.deco.getSlots();
        if (index < n) { if (!mergeItemStack(st, n, inventorySlots.size(), true)) return ItemStack.EMPTY; }
        else if (!TileTank.isDecor(st) || !mergeItemStack(st, 0, n, false)) return ItemStack.EMPTY;
        if (st.isEmpty()) s.putStack(ItemStack.EMPTY); else s.onSlotChanged();
        return copy;
    }
}
