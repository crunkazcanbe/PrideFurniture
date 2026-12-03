package com.dogpound.furniture;

import java.util.List;

import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.world.World;

/** A plain item with a how-to line from the lang file (tip.pridefurniture.<id>): fish food, gravel vacuum, tank decorations. */
public class ItemTip extends Item {
    @Override public void addInformation(ItemStack stack, World w, List<String> tip, net.minecraft.client.util.ITooltipFlag flag) {
        String k = "tip.pridefurniture." + getRegistryName().getResourcePath();
        if (net.minecraft.client.resources.I18n.hasKey(k)) tip.add("§7" + net.minecraft.client.resources.I18n.format(k));
    }
}
