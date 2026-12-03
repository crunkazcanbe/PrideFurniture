package com.dogpound.furniture;

import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.entity.player.InventoryPlayer;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.inventory.Container;
import net.minecraft.inventory.IContainerListener;
import net.minecraft.inventory.Slot;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.tileentity.TileEntityFurnace;
import net.minecraftforge.items.IItemHandler;
import net.minecraftforge.items.SlotItemHandler;

/**
 * One compartment of a bedroom / office piece (a single drawer, the hanging rail, the safe…) or its machine
 * (sewing table, BBQ). While it's open the matching drawer / lid stays open in the world.
 */
public class ContainerHome extends Container {
    public final TileHome tile;
    public final HomeLayout layout;
    /** compartment index, or -1 = the machine */
    public final int comp;
    public final int left, top, rows, invY, width, height;
    public final int[] progress = new int[6];
    private final String part;

    public ContainerHome(InventoryPlayer pinv, TileHome tile, int comp) {
        this.tile = tile;
        this.layout = tile.layout();
        this.comp = comp;
        IItemHandler inv = tile.inv();
        left = layout.comps.size() > 1 ? 84 : 0;
        top = 34;
        String m = layout.machine;
        if (comp < 0 && "sewing".equals(m)) {
            addSlotToContainer(new Filtered(inv, 0, left + 30, top + 6, 1));
            addSlotToContainer(new Filtered(inv, 1, left + 30, top + 30, 2));
            addSlotToContainer(new Filtered(inv, 2, left + 120, top + 18, 0));
            rows = 3;
            part = null;
        } else if (comp < 0 && "grill".equals(m)) {
            for (int l = 0; l < 4; l++) {
                addSlotToContainer(new Filtered(inv, l, left + 14 + l * 22, top + 4, 3));
                addSlotToContainer(new Filtered(inv, 4 + l, left + 14 + l * 22, top + 46, 0));
            }
            addSlotToContainer(new Filtered(inv, 8, left + 134, top + 46, 4));
            rows = 4;
            part = "lid";
        } else {
            HomeLayout.Comp c = layout.comps.get(comp);
            int kind = "armor".equals(c.filter) ? 5 : -1;
            int perRow = Math.min(9, c.slots), x0 = left + 8 + (9 - perRow) * 9;
            for (int i = 0; i < c.slots; i++) addSlotToContainer(new Filtered(inv, c.first + i, x0 + (i % 9) * 18, top + (i / 9) * 18, kind));
            rows = (c.slots + 8) / 9;
            part = c.part;
        }
        invY = top + rows * 18 + 16;
        width = left + 176;
        height = invY + 76 + 8;
        for (int r = 0; r < 3; r++) for (int c = 0; c < 9; c++) addSlotToContainer(new Slot(pinv, c + r * 9 + 9, left + 8 + c * 18, invY + r * 18));
        for (int c = 0; c < 9; c++) addSlotToContainer(new Slot(pinv, c, left + 8 + c * 18, invY + 58));
        if (!tile.getWorld().isRemote) tile.view(part, 1);
    }

    @Override public void onContainerClosed(EntityPlayer p) {
        super.onContainerClosed(p);
        if (!tile.getWorld().isRemote) tile.view(part, -1);
    }

    /** what each machine slot accepts: 0 nothing (output), 1 leather armour, 2 dye/string/wool, 3 grillable food, 4 fuel, 5 armour */
    static class Filtered extends SlotItemHandler {
        final int kind;
        Filtered(IItemHandler h, int i, int x, int y, int kind) { super(h, i, x, y); this.kind = kind; }
        @Override public boolean isItemValid(ItemStack s) {
            switch (kind) {
                case 0: return false;
                case 1: return TileHome.leather(s);
                case 2: return s.getItem() == Items.DYE || s.getItem() == Items.STRING || s.getItem() == Item.getItemFromBlock(Blocks.WOOL);
                case 3: return !TileHome.grillResult(s).isEmpty();
                case 4: return TileEntityFurnace.getItemBurnTime(s) > 0;
                case 5: return BlockHome.armor(s);
                default: return super.isItemValid(s);
            }
        }
        @Override public int getSlotStackLimit() { return kind == 5 ? 1 : super.getSlotStackLimit(); }
        @Override public int getItemStackLimit(ItemStack s) { return kind == 5 ? 1 : super.getItemStackLimit(s); }
    }

    public int homeSlots() { return inventorySlots.size() - 36; }

    @Override public boolean canInteractWith(EntityPlayer p) {
        return !tile.isInvalid() && p.getDistanceSq(tile.getPos().add(0.5, 0.5, 0.5)) <= 64;
    }

    @Override public ItemStack transferStackInSlot(EntityPlayer p, int index) {
        Slot s = inventorySlots.get(index);
        if (s == null || !s.getHasStack()) return ItemStack.EMPTY;
        ItemStack st = s.getStack(), copy = st.copy();
        int n = homeSlots();
        if (index < n) { if (!mergeItemStack(st, n, inventorySlots.size(), true)) return ItemStack.EMPTY; }
        else {
            boolean moved = false;                               // only into slots that take it (armour rail, fuel, food…)
            for (int i = 0; i < n && !st.isEmpty(); i++) {
                Slot t = inventorySlots.get(i);
                if (!t.isItemValid(st)) continue;
                moved |= mergeItemStack(st, i, i + 1, false);
            }
            if (!moved) return ItemStack.EMPTY;
        }
        if (st.isEmpty()) s.putStack(ItemStack.EMPTY); else s.onSlotChanged();
        return copy;
    }

    // machine progress → client (sewing: 0; grill: lanes 0-3, burn, burnMax)
    @Override public void detectAndSendChanges() {
        super.detectAndSendChanges();
        if (comp >= 0) return;
        int[] now = {tile.progress[0], tile.progress[1], tile.progress[2], tile.progress[3], tile.burn, tile.burnMax};
        for (int i = 0; i < 6; i++) if (progress[i] != now[i]) {
            progress[i] = now[i];
            for (IContainerListener l : listeners) l.sendWindowProperty(this, i, now[i]);
        }
    }

    @Override public void updateProgressBar(int id, int v) { if (id >= 0 && id < 6) progress[id] = v; }
}
