package com.dogpound.furniture.client;

import com.dogpound.furniture.ContainerVise;
import net.minecraft.client.gui.inventory.GuiContainer;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.inventory.Slot;

/** Workbench with vise (PrideFrame): crafting grid → result, the pegboard's 12 hooks, the vise. */
public class GuiVise extends GuiContainer {
    public GuiVise(ContainerVise c) {
        super(c);
        xSize = ContainerVise.W;
        ySize = ContainerVise.INV_Y + 76 + 6;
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
        int[] rb = GuiWorkbench.RAINBOW;
        for (int i = 0; i < rb.length; i++) drawRect(x + i * xSize / rb.length, y, i == rb.length - 1 ? x + xSize : x + (i + 1) * xSize / rb.length, y + 3, rb[i]);
        drawRect(x + 142, y + 20, x + 220, y + 84, 0x40D9B98A);                 // pegboard backing
        for (Slot s : inventorySlots.inventorySlots) {
            boolean big = s.slotNumber == 0;
            int b = big ? 4 : 1;
            drawRect(x + s.xPos - b, y + s.yPos - b, x + s.xPos + 16 + b, y + s.yPos + 16 + b, 0xFF120D1C);
            drawRect(x + s.xPos, y + s.yPos, x + s.xPos + 16, y + s.yPos + 16, 0xFF3A3150);
        }
        drawRect(x + 72, y + 50, x + 92, y + 54, GuiWorkbench.PINK);              // arrow grid → result
        drawRect(x + 92, y + 47, x + 96, y + 57, GuiWorkbench.PINK);
        drawRect(x + 4, y + ContainerVise.INV_Y - 6, x + xSize - 4, y + ContainerVise.INV_Y - 5, 0x40FFFFFF);
        GlStateManager.color(1, 1, 1, 1);
    }

    @Override protected void drawGuiContainerForegroundLayer(int mx, int my) {
        fontRenderer.drawStringWithShadow("🔧 Workbench with Vise", 8, 7, 0xFFFFFF);
        fontRenderer.drawString("Crafting", 12, 16, 0xC8C0DC);
        fontRenderer.drawString("Pegboard", 148, 16, 0xC8C0DC);
        fontRenderer.drawString("Vise", 226, 32, 0xC8C0DC);
        fontRenderer.drawString("Inventory", (xSize - 162) / 2, ContainerVise.INV_Y - 14 + 3, 0xB0A8C8);
    }
}
