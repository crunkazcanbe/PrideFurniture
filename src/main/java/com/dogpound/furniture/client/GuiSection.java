package com.dogpound.furniture.client;

import com.dogpound.furniture.ContainerSection;
import com.dogpound.furniture.TileDisplay;
import net.minecraft.client.gui.inventory.GuiContainer;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.entity.player.InventoryPlayer;
import net.minecraft.inventory.Slot;
import net.minecraft.item.ItemStack;

/** One drawer / door / bin of a display piece, as a centred PrideFrame panel. */
public class GuiSection extends GuiContainer {
    private final ContainerSection c;
    private final String title, sub;

    public GuiSection(InventoryPlayer pinv, TileDisplay t, int section) {
        super(new ContainerSection(pinv, t, section));
        c = (ContainerSection) inventorySlots;
        title = new ItemStack(t.getBlockType()).getDisplayName();
        sub = c.name;
        xSize = 176;
        ySize = c.height + 14 + 76 + 8;
    }

    @Override public void drawScreen(int mx, int my, float pt) {
        drawDefaultBackground();
        super.drawScreen(mx, my, pt);
        renderHoveredToolTip(mx, my);
    }

    @Override protected void drawGuiContainerBackgroundLayer(float pt, int mx, int my) {
        int x = guiLeft, y = guiTop;
        drawRect(x - 2, y - 2, x + xSize + 2, y + ySize + 2, 0xC0000000);
        drawGradientRect(x, y, x + xSize, y + ySize, GuiWorkbench.PANEL_TOP, GuiWorkbench.PANEL_BOT);
        int seg = xSize / GuiWorkbench.RAINBOW.length;
        for (int i = 0; i < GuiWorkbench.RAINBOW.length; i++)
            drawRect(x + i * seg, y, i == GuiWorkbench.RAINBOW.length - 1 ? x + xSize : x + (i + 1) * seg, y + 3, GuiWorkbench.RAINBOW[i]);
        drawRect(x + 4, y + c.height + 9, x + xSize - 4, y + c.height + 10, 0x40FFFFFF);
        for (Slot s : inventorySlots.inventorySlots) {
            drawRect(x + s.xPos - 1, y + s.yPos - 1, x + s.xPos + 17, y + s.yPos + 17, 0xFF120D1C);
            drawRect(x + s.xPos, y + s.yPos, x + s.xPos + 16, y + s.yPos + 16, 0xFF3A3150);
        }
        GlStateManager.color(1, 1, 1, 1);
    }

    @Override protected void drawGuiContainerForegroundLayer(int mx, int my) {
        String t = fontRenderer.trimStringToWidth(title, xSize - 16 - (sub.isEmpty() ? 0 : fontRenderer.getStringWidth(sub) + 8));
        fontRenderer.drawStringWithShadow(t, 8, 7, 0xFFFFFF);
        if (!sub.isEmpty()) fontRenderer.drawString(sub, xSize - 8 - fontRenderer.getStringWidth(sub), 7, 0xEF7FBF);
        fontRenderer.drawString("Inventory", 8, c.height + 3, 0xB0A8C8);
    }
}
