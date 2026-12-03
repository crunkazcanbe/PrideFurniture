package com.dogpound.furniture;

import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.entity.player.InventoryPlayer;
import net.minecraft.inventory.ContainerWorkbench;
import net.minecraft.inventory.Slot;
import net.minecraft.item.ItemStack;
import net.minecraftforge.items.SlotItemHandler;

/** The workbench-with-vise menu: a real 3×3 crafting grid, the 12 pegboard hooks and the vise. */
public class ContainerVise extends ContainerWorkbench {
    public static final int W = 252, INV_Y = 96;
    public final TileHome tile;

    public ContainerVise(InventoryPlayer pinv, TileHome tile) {
        super(pinv, tile.getWorld(), tile.getPos());
        this.tile = tile;
        // re-lay the vanilla slots: result, grid, then the player's inventory centred under everything
        Slot result = inventorySlots.get(0);
        result.xPos = 104; result.yPos = 44;
        for (int i = 0; i < 9; i++) { Slot s = inventorySlots.get(1 + i); s.xPos = 12 + (i % 3) * 18; s.yPos = 26 + (i / 3) * 18; }
        int ix = (W - 162) / 2;
        for (int i = 0; i < 27; i++) { Slot s = inventorySlots.get(10 + i); s.xPos = ix + (i % 9) * 18; s.yPos = INV_Y + (i / 9) * 18; }
        for (int i = 0; i < 9; i++) { Slot s = inventorySlots.get(37 + i); s.xPos = ix + i * 18; s.yPos = INV_Y + 58; }
        for (int i = 0; i < 12; i++) addSlotToContainer(new SlotItemHandler(tile.inv(), i, 148 + (i % 4) * 18, 26 + (i / 4) * 18));
        addSlotToContainer(new SlotItemHandler(tile.inv(), 12, 228, 44));
    }

    @Override public boolean canInteractWith(EntityPlayer p) {
        return !tile.isInvalid() && p.getDistanceSq(tile.getPos().add(0.5, 0.5, 0.5)) <= 64;
    }

    @Override public ItemStack transferStackInSlot(EntityPlayer p, int index) {
        if (index < 46) {
            if (index == 0) return super.transferStackInSlot(p, index);      // crafting result: vanilla shift-craft
            Slot s = inventorySlots.get(index);
            if (s == null || !s.getHasStack()) return ItemStack.EMPTY;
            ItemStack st = s.getStack(), copy = st.copy();
            if (index >= 10 && st.getMaxStackSize() == 1) {                   // tools go up on the pegboard first
                if (!mergeItemStack(st, 46, 58, false) && !mergeItemStack(st, index < 37 ? 37 : 10, index < 37 ? 46 : 37, false)) return ItemStack.EMPTY;
            } else return super.transferStackInSlot(p, index);
            if (st.isEmpty()) s.putStack(ItemStack.EMPTY); else s.onSlotChanged();
            return copy;
        }
        Slot s = inventorySlots.get(index);
        if (s == null || !s.getHasStack()) return ItemStack.EMPTY;
        ItemStack st = s.getStack(), copy = st.copy();
        if (!mergeItemStack(st, 10, 46, true)) return ItemStack.EMPTY;
        if (st.isEmpty()) s.putStack(ItemStack.EMPTY); else s.onSlotChanged();
        return copy;
    }
}
