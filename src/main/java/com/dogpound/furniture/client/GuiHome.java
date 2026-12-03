package com.dogpound.furniture.client;

import java.io.IOException;

import org.lwjgl.input.Keyboard;

import com.dogpound.furniture.ContainerHome;
import com.dogpound.furniture.HomeLayout;
import com.dogpound.furniture.HomeMsg;
import com.dogpound.furniture.PrideFurniture;
import com.dogpound.furniture.TileHome;
import net.minecraft.client.audio.PositionedSoundRecord;
import net.minecraft.client.gui.GuiTextField;
import net.minecraft.client.gui.inventory.GuiContainer;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.init.SoundEvents;
import net.minecraft.inventory.Slot;
import net.minecraft.item.ItemStack;

/**
 * PrideFrame menu for one compartment (a drawer, the hanging rail, the safe…) with a tab per compartment down the
 * left and a label field, or the sewing table / BBQ machine view. Centred panel, rainbow bar.
 */
public class GuiHome extends GuiContainer {
    private static final int TAB_H = 15;
    private final ContainerHome c;
    private final TileHome t;
    private final HomeLayout L;
    private final String title;
    private GuiTextField label;
    private String sentLabel = "";

    public GuiHome(ContainerHome c) {
        super(c);
        this.c = c; this.t = c.tile; this.L = c.layout;
        title = new ItemStack(t.getBlockType()).getDisplayName();
        xSize = c.width;
        ySize = Math.max(c.height, c.comp >= 0 ? 24 + L.comps.size() * (TAB_H + 2) : 0);
    }

    @Override public void initGui() {
        super.initGui();
        Keyboard.enableRepeatEvents(true);
        if (c.comp >= 0) {
            label = new GuiTextField(0, fontRenderer, guiLeft + c.left + 44, guiTop + 17, 124, 11);
            label.setMaxStringLength(24);
            label.setEnableBackgroundDrawing(false);
            sentLabel = t.label(c.comp);
            label.setText(sentLabel);
        }
    }

    @Override public void onGuiClosed() {
        super.onGuiClosed();
        Keyboard.enableRepeatEvents(false);
        sendLabel();
    }

    private void sendLabel() {
        if (label == null || label.getText().equals(sentLabel)) return;
        sentLabel = label.getText();
        PrideFurniture.NET.sendToServer(new HomeMsg(t.getPos(), HomeMsg.LABEL, c.comp, sentLabel));
    }

    @Override public void updateScreen() { super.updateScreen(); if (label != null) label.updateCursorCounter(); }

    @Override public void drawScreen(int mx, int my, float pt) {
        drawDefaultBackground();
        super.drawScreen(mx, my, pt);
        renderHoveredToolTip(mx, my);
    }

    private boolean safeButton(int mx, int my) {
        return t.isSafe() && mx >= guiLeft + xSize - 70 && mx < guiLeft + xSize - 6 && my >= guiTop + 5 && my < guiTop + 16;
    }

    @Override protected void drawGuiContainerBackgroundLayer(float pt, int mx, int my) {
        int x = guiLeft, y = guiTop;
        drawRect(x - 2, y - 2, x + xSize + 2, y + ySize + 2, 0xC0000000);
        drawGradientRect(x, y, x + xSize, y + ySize, GuiWorkbench.PANEL_TOP, GuiWorkbench.PANEL_BOT);
        int[] rb = GuiWorkbench.RAINBOW;
        int seg = xSize / rb.length;
        for (int i = 0; i < rb.length; i++) drawRect(x + i * seg, y, i == rb.length - 1 ? x + xSize : x + (i + 1) * seg, y + 3, rb[i]);

        // compartment tabs
        if (c.comp >= 0 && L.comps.size() > 1) {
            drawRect(x + 4, y + 20, x + c.left - 4, y + ySize - 6, 0x50000000);
            for (int i = 0; i < L.comps.size(); i++) {
                int ty = y + 24 + i * (TAB_H + 2);
                boolean on = i == c.comp, hov = mx >= x + 6 && mx < x + c.left - 6 && my >= ty && my < ty + TAB_H;
                drawRect(x + 6, ty, x + c.left - 6, ty + TAB_H, on ? GuiWorkbench.TILE_HI : hov ? 0xFF453A5C : GuiWorkbench.TILE);
                if (on) drawRect(x + 6, ty, x + 8, ty + TAB_H, rb[i % rb.length]);
                String n = t.label(i).isEmpty() ? L.comps.get(i).name : "§d" + t.label(i);
                fontRenderer.drawString(fontRenderer.trimStringToWidth(n, c.left - 18), x + 11, ty + 4, on ? 0xFFFFFF : 0xC8C0DC);
            }
        }
        if (label != null) {                                               // label field
            drawRect(x + c.left + 42, y + 15, x + c.left + 170, y + 29, 0xFF120D1C);
            label.drawTextBox();
            if (label.getText().isEmpty() && !label.isFocused()) fontRenderer.drawString("§8click to name it…", x + c.left + 44, y + 17, 0xFFFFFF);
        }
        for (Slot s : inventorySlots.inventorySlots) {
            drawRect(x + s.xPos - 1, y + s.yPos - 1, x + s.xPos + 17, y + s.yPos + 17, 0xFF120D1C);
            drawRect(x + s.xPos, y + s.yPos, x + s.xPos + 16, y + s.yPos + 16, 0xFF3A3150);
        }
        drawRect(x + c.left + 4, y + c.invY - 6, x + xSize - 4, y + c.invY - 5, 0x40FFFFFF);
        if (c.comp < 0) machine(x + c.left, y + c.top);
        if (t.isSafe()) {
            boolean h = safeButton(mx, my);
            drawRect(x + xSize - 70, y + 5, x + xSize - 6, y + 16, h ? 0xFFF59BCD : GuiWorkbench.PINK);
            fontRenderer.drawStringWithShadow("Change code", x + xSize - 66, y + 7, 0xFFFFFF);
        }
        GlStateManager.color(1, 1, 1, 1);
    }

    /** sewing: needle progress; grill: four lanes cooking down + the charcoal burning */
    private void machine(int x, int y) {
        if ("sewing".equals(L.machine)) {
            fontRenderer.drawString("Armour", x + 54, y + 10, 0xC8C0DC);
            fontRenderer.drawString("Dye / string / wool", x + 54, y + 34, 0xC8C0DC);
            int ax = x + 54, ay = y + 50, w = 60;
            drawRect(ax, ay, ax + w, ay + 4, 0xFF2A2338);
            drawRect(ax, ay, ax + c.progress[0] * w / TileHome.SEW_TIME, ay + 4, GuiWorkbench.PINK);
            fontRenderer.drawString("→", x + 106, y + 22, 0xEF7FBF);
        } else {
            for (int l = 0; l < 4; l++) {
                int lx = x + 14 + l * 22, ty = y + 24, h = 18;
                drawRect(lx + 6, ty, lx + 10, ty + h, 0xFF2A2338);
                drawRect(lx + 6, ty, lx + 10, ty + c.progress[l] * h / TileHome.GRILL_TIME, 0xFFFF8C3A);
            }
            int fx = x + 136, fy = y + 22, fh = 18, burn = c.progress[5] > 0 ? c.progress[4] * fh / c.progress[5] : 0;
            drawRect(fx + 2, fy, fx + 14, fy + fh, 0xFF2A2338);
            drawRect(fx + 2, fy + fh - burn, fx + 14, fy + fh, 0xFFFF6A2A);
            fontRenderer.drawString("Fuel", x + 132, y + 12, 0xC8C0DC);
        }
    }

    @Override protected void drawGuiContainerForegroundLayer(int mx, int my) {
        String sub = c.comp >= 0 ? " · " + L.comps.get(c.comp).name : "";
        fontRenderer.drawStringWithShadow(fontRenderer.trimStringToWidth(title + "§7" + sub, xSize - (t.isSafe() ? 84 : 16)), 8, 6, 0xFFFFFF);
        if (label != null) fontRenderer.drawString("Label:", c.left + 8, 18, 0xB0A8C8);
        fontRenderer.drawString("Inventory", c.left + 8, c.invY - 16 + 4, 0xB0A8C8);
        if (c.comp >= 0 && "hang".equals(L.comps.get(c.comp).show))
            fontRenderer.drawString("§8armour hangs on display", c.left + 80, c.invY - 12, 0xFFFFFF);
        if (c.comp < 0 && "grill".equals(L.machine)) fontRenderer.drawString("§8raw food on top, cooked below", c.left + 8, c.invY - 16 + 4 - 9, 0xFFFFFF);
    }

    @Override protected void keyTyped(char ch, int key) throws IOException {
        if (label != null && label.isFocused()) {
            if (key == Keyboard.KEY_RETURN || key == Keyboard.KEY_ESCAPE) { sendLabel(); label.setFocused(false); return; }
            label.textboxKeyTyped(ch, key);
            return;
        }
        super.keyTyped(ch, key);
    }

    @Override protected void mouseClicked(int mx, int my, int btn) throws IOException {
        if (label != null) label.mouseClicked(mx, my, btn);
        if (safeButton(mx, my)) { click(); mc.displayGuiScreen(new GuiSafeLock(t.getPos(), true, true)); return; }
        if (c.comp >= 0 && L.comps.size() > 1 && mx >= guiLeft + 6 && mx < guiLeft + c.left - 6) {
            int i = (my - guiTop - 24) / (TAB_H + 2);
            if (my >= guiTop + 24 && i >= 0 && i < L.comps.size() && i != c.comp) {
                sendLabel();
                click();
                PrideFurniture.NET.sendToServer(new HomeMsg(t.getPos(), HomeMsg.SWITCH, i, ""));
                return;
            }
        }
        super.mouseClicked(mx, my, btn);
    }

    private void click() { mc.getSoundHandler().playSound(PositionedSoundRecord.getMasterRecord(SoundEvents.UI_BUTTON_CLICK, 1.0F)); }
}
