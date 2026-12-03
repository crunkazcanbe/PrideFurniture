package com.dogpound.furniture;

import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.entity.player.InventoryPlayer;
import net.minecraft.inventory.Container;
import net.minecraft.inventory.Slot;
import net.minecraft.item.ItemStack;
import net.minecraftforge.items.SlotItemHandler;

/** One drawer / door / bin / the display spots of a {@link TileDisplay}: its own slots, then the player's inventory. */
public class ContainerSection extends Container {
    public final TileDisplay tile;
    public final int from, size, rows, height;
    public final String name;

    /** section < 0: the display spots */
    public ContainerSection(InventoryPlayer pinv, TileDisplay tile, int section) {
        this.tile = tile;
        Displays.Layout L = tile.layout();
        if (section >= 0 && section < L.sec.length) { from = L.sec[section][0]; size = L.sec[section][1]; name = L.secName[section]; }
        else { from = 0; size = L.spots.length; name = "On display"; }
        int n = Math.min(size, Math.max(0, tile.inv().getSlots() - from));
        rows = Math.max(1, (n + 8) / 9);
        for (int i = 0; i < n; i++) addSlotToContainer(new SlotItemHandler(tile.inv(), from + i, 8 + (i % 9) * 18, 20 + (i / 9) * 18));
        height = 20 + rows * 18 + 6;
        int py = height + 14;
        for (int r = 0; r < 3; r++) for (int c = 0; c < 9; c++) addSlotToContainer(new Slot(pinv, c + r * 9 + 9, 8 + c * 18, py + r * 18));
        for (int c = 0; c < 9; c++) addSlotToContainer(new Slot(pinv, c, 8 + c * 18, py + 58));
    }

    public int own() { return inventorySlots.size() - 36; }

    @Override public boolean canInteractWith(EntityPlayer p) {
        return !tile.isInvalid() && p.getDistanceSq(tile.getPos().add(0.5, 0.5, 0.5)) <= 64 && (!tile.locked || Displays.hasKey(p, tile.lockId));
    }

    @Override public ItemStack transferStackInSlot(EntityPlayer p, int index) {
        Slot s = inventorySlots.get(index);
        if (s == null || !s.getHasStack()) return ItemStack.EMPTY;
        ItemStack st = s.getStack(), copy = st.copy();
        int n = own();
        if (index < n) { if (!mergeItemStack(st, n, inventorySlots.size(), true)) return ItemStack.EMPTY; }
        else if (!mergeItemStack(st, 0, n, false)) return ItemStack.EMPTY;
        if (st.isEmpty()) s.putStack(ItemStack.EMPTY); else s.onSlotChanged();
        return copy;
    }
}
