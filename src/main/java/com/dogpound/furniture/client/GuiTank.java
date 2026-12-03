package com.dogpound.furniture.client;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

import com.dogpound.furniture.ContainerTank;
import com.dogpound.furniture.PrideFurniture;
import com.dogpound.furniture.TankMsg;
import com.dogpound.furniture.TileTank;
import net.minecraft.client.audio.PositionedSoundRecord;
import net.minecraft.client.gui.inventory.GuiContainer;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.client.renderer.RenderHelper;
import net.minecraft.entity.player.InventoryPlayer;
import net.minecraft.init.SoundEvents;
import net.minecraft.inventory.Slot;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;

/**
 * The aquarium menu (PrideFrame style): every fish with its mood (click one to net it out), live water readouts,
 * the equipment buttons (light, filter, heater + target temperature, air pump, feed) and 3 decoration slots.
 */
public class GuiTank extends GuiContainer {
    private static final int W = ContainerTank.W, BX = 132, BW = 116, BH = 14;
    private static final int GREEN = 0xFF5FD068, YELLOW = 0xFFF2C94C, RED = 0xFFE5534B, OFF = 0xFF2A2338, PINK = GuiWorkbench.PINK;
    private final TileTank t;
    private final String title;

    public GuiTank(InventoryPlayer pinv, TileTank t) {
        super(new ContainerTank(pinv, t));
        this.t = t;
        title = new ItemStack(t.getBlockType()).getDisplayName();
        xSize = W;
        ySize = ContainerTank.INV_Y + 76 + 6;
    }

    @Override public void drawScreen(int mx, int my, float pt) {
        drawDefaultBackground();
        super.drawScreen(mx, my, pt);
        int i = fishAt(mx, my);
        if (i >= 0) drawHoveringText(fishTip(t.fish.get(i)), mx, my);
        else renderHoveredToolTip(mx, my);
    }

    private int cell(int i) { return i % 10; }
    private int fishX(int i) { return guiLeft + 8 + cell(i) * 20; }
    private int fishY(int i) { return guiTop + 19 + i / 10 * 22; }

    private int fishAt(int mx, int my) {
        for (int i = 0; i < t.fish.size(); i++) if (mx >= fishX(i) && mx < fishX(i) + 18 && my >= fishY(i) && my < fishY(i) + 18) return i;
        return -1;
    }

    private List<String> fishTip(TileTank.Fish f) {
        List<String> l = new ArrayList<>();
        float[] r = TileTank.range(f.item);
        l.add(f.item.getDisplayName());
        if (f.dead) l.add("§cBelly-up 😢");
        else {
            l.add(color(f.happy, 60, 30) + "Happiness " + Math.round(f.happy) + "%");
            if (f.happy <= 0) l.add("§cSick! Fix the water, feed it.");
            l.add(f.hunger > TileTank.HUNGRY ? "§eHungry" : "§7Fed");
        }
        l.add(String.format("§7Likes %.0f–%.0f°C (%s)", r[0], r[1], r[0] < 20 ? "cold water" : "tropical"));
        l.add("§8Click to net it out");
        return l;
    }

    private static String color(float v, float good, float bad) { return v >= good ? "§a" : v >= bad ? "§e" : "§c"; }

    @Override protected void drawGuiContainerBackgroundLayer(float pt, int mx, int my) {
        int x = guiLeft, y = guiTop;
        drawRect(x - 2, y - 2, x + xSize + 2, y + ySize + 2, 0xC0000000);
        drawGradientRect(x, y, x + xSize, y + ySize, GuiWorkbench.PANEL_TOP, GuiWorkbench.PANEL_BOT);
        int seg = xSize / GuiWorkbench.RAINBOW.length;
        for (int i = 0; i < GuiWorkbench.RAINBOW.length; i++)
            drawRect(x + i * seg, y, i == GuiWorkbench.RAINBOW.length - 1 ? x + xSize : x + (i + 1) * seg, y + 3, GuiWorkbench.RAINBOW[i]);
        for (Slot s : inventorySlots.inventorySlots) {
            drawRect(x + s.xPos - 1, y + s.yPos - 1, x + s.xPos + 17, y + s.yPos + 17, 0xFF120D1C);
            drawRect(x + s.xPos, y + s.yPos, x + s.xPos + 16, y + s.yPos + 16, 0xFF3A3150);
        }
        drawRect(x + 4, y + ContainerTank.INV_Y - 15, x + xSize - 4, y + ContainerTank.INV_Y - 14, 0x40FFFFFF);

        // fish: one well per space in the tank, mood bar underneath
        int cap = t.size().cap;
        for (int i = 0; i < cap; i++) {
            int fx = fishX(i), fy = fishY(i);
            boolean hov = i < t.fish.size() && mx >= fx && mx < fx + 18 && my >= fy && my < fy + 18;
            drawRect(fx, fy, fx + 18, fy + 18, hov ? 0xFF54476F : 0xFF241C33);
            if (i >= t.fish.size()) continue;
            TileTank.Fish f = t.fish.get(i);
            int bw = f.dead ? 18 : Math.round(18 * f.happy / 100);
            drawRect(fx, fy + 19, fx + 18, fy + 21, 0xFF120D1C);
            drawRect(fx, fy + 19, fx + bw, fy + 21, f.dead ? 0xFF6F6F6F : f.happy >= 60 ? GREEN : f.happy >= 30 ? YELLOW : RED);
            if (f.dead) drawRect(fx, fy, fx + 18, fy + 18, 0x80701020);
        }
        RenderHelper.enableGUIStandardItemLighting();
        for (int i = 0; i < t.fish.size(); i++) itemRender.renderItemAndEffectIntoGUI(t.fish.get(i).item, fishX(i) + 1, fishY(i) + 1);
        RenderHelper.disableStandardItemLighting();

        // readouts
        float[] zone = zone();
        int ry = y + 64;
        bar(x + 8, ry, "Temperature", String.format("%.1f°C", t.temp), (t.temp - 8) / 28F,
                zone == null || t.temp >= zone[0] && t.temp <= zone[1] ? GREEN : RED);
        if (zone != null) {                                    // the fish's comfort band on the temperature bar
            int a = x + 8 + Math.round(116 * (zone[0] - 8) / 28F), b = x + 8 + Math.round(116 * (zone[1] - 8) / 28F);
            drawRect(a, ry + 13, b, ry + 14, 0xFF7FD6FF);
        }
        bar(x + 8, ry + 15, "Ammonia", String.format("%.2f ppm", t.ammonia), t.ammonia / 4, t.ammonia < 0.25F ? GREEN : t.ammonia < 1 ? YELLOW : RED);
        bar(x + 8, ry + 30, "Nitrate", String.format("%.0f ppm", t.nitrate), t.nitrate / 80, t.nitrate < 20 ? GREEN : t.nitrate < 40 ? YELLOW : RED);
        bar(x + 8, ry + 45, "Water clarity", String.format("%.0f%%", t.clarity), t.clarity / 100, t.clarity > 80 ? GREEN : t.clarity > 50 ? YELLOW : RED);
        float mood = t.mood();
        bar(x + 8, ry + 60, "Fish happiness", t.alive() == 0 ? "—" : Math.round(mood) + "%", mood / 100, mood >= 60 ? GREEN : mood >= 30 ? YELLOW : RED);

        // equipment
        button(x + BX, y + 64, BW, "Light: " + TileTank.LIGHTS[t.light], t.light != TileTank.OFF, mx, my);
        button(x + BX, y + 80, BW, "Filter: " + (t.filter ? "ON" : "OFF"), t.filter, mx, my);
        button(x + BX, y + 96, 58, "Heater: " + (t.heater ? "ON" : "OFF"), t.heater, mx, my);
        button(x + BX + 60, y + 96, 14, "-", true, mx, my);
        drawCenteredString(fontRenderer, t.target + "°C", x + BX + 87, y + 99, t.heater ? 0xFFFFFF : 0x8F86A8);
        button(x + BX + BW - 14, y + 96, 14, "+", true, mx, my);
        button(x + BX, y + 112, BW, "Air pump: " + (t.pump ? "ON" : "OFF"), t.pump, mx, my);
        button(x + BX, y + 128, BW, "Feed  §7(" + food() + " food)", t.alive() > 0, mx, my);
        GlStateManager.color(1, 1, 1, 1);
    }

    /** where every living fish is comfortable, or null (no fish / cold + tropical mixed) */
    private float[] zone() {
        float lo = -99, hi = 99;
        for (TileTank.Fish f : t.fish) if (!f.dead) { float[] r = TileTank.range(f.item); lo = Math.max(lo, r[0]); hi = Math.min(hi, r[1]); }
        return lo == -99 || lo > hi ? null : new float[] {lo, hi};
    }

    private int food() {
        Item food = PrideFurniture.ITEMS.get("fish_food");
        int n = 0;
        for (ItemStack s : mc.player.inventory.mainInventory) if (s.getItem() == food) n += s.getCount();
        return n;
    }

    private void bar(int x, int y, String label, String value, float frac, int col) {
        fontRenderer.drawString(label, x, y, 0xC8C0DC);
        fontRenderer.drawString(value, x + 116 - fontRenderer.getStringWidth(value), y, 0xFFFFFF);
        drawRect(x, y + 9, x + 116, y + 12, 0xFF120D1C);
        drawRect(x, y + 9, x + Math.round(116 * Math.max(0, Math.min(1, frac))), y + 12, col);
    }

    private void button(int x, int y, int w, String label, boolean on, int mx, int my) {
        boolean hov = mx >= x && mx < x + w && my >= y && my < y + BH;
        drawRect(x, y, x + w, y + BH, on ? (hov ? 0xFFF59BCD : PINK) : hov ? 0xFF453A5C : OFF);
        fontRenderer.drawStringWithShadow(label, x + (w - fontRenderer.getStringWidth(label)) / 2F, y + 3, on ? 0xFFFFFF : 0xA89FC0);
    }

    @Override protected void drawGuiContainerForegroundLayer(int mx, int my) {
        fontRenderer.drawStringWithShadow(title, 8, 7, 0xFFFFFF);
        String n = t.fish.size() + "/" + t.size().cap + " fish";
        fontRenderer.drawString(n, xSize - 8 - fontRenderer.getStringWidth(n), 7, 0x9F96B8);
        fontRenderer.drawString(fontRenderer.trimStringToWidth(status(), xSize - 16), 8, 147, 0xFFFFFF);
        fontRenderer.drawString("Decor", 8, ContainerTank.DECO_Y + 4, 0xC8C0DC);
        fontRenderer.drawString("§8coral · plants · kelp · castle", 116, ContainerTank.DECO_Y + 4, 0xFFFFFF);
        fontRenderer.drawString("Inventory", 8, ContainerTank.INV_Y - 11, 0xB0A8C8);
    }

    /** the one thing most worth knowing right now */
    private String status() {
        if (t.fish.isEmpty()) return "§7Right-click the tank with a raw fish to add one.";
        if (t.dead() > 0) return "§c✖ A fish went belly-up. Sneak + right-click the tank (or click it above).";
        for (TileTank.Fish f : t.fish) if (!f.dead && f.happy <= 0) return "§c⚠ Your fish are sick! Clean water, right temperature, food.";
        if (t.ammonia > 1) return "§e⚠ Ammonia is high: filter ON and do a water change.";
        if (t.nitrate > 40) return "§e⚠ Nitrate is high: water change with a Gravel Vacuum.";
        for (TileTank.Fish f : t.fish) {
            if (f.dead) continue;
            float[] r = TileTank.range(f.item);
            if (t.temp < r[0]) return "§e⚠ Too cold for the " + f.item.getDisplayName() + " (" + Math.round(r[0]) + "°C+). Heater!";
            if (t.temp > r[1]) return "§e⚠ Too warm for the " + f.item.getDisplayName() + " (max " + Math.round(r[1]) + "°C).";
        }
        if (zone() == null) return "§e⚠ Cold-water and tropical fish can't both be comfortable.";
        for (TileTank.Fish f : t.fish) if (!f.dead && f.hunger > TileTank.HUNGRY) return "§e⚠ The fish are hungry. Feed them!";
        if (!t.filter) return "§7Filter is off: the water will go cloudy.";
        return "§a✔ Happy, healthy tank.";
    }

    @Override protected void mouseClicked(int mx, int my, int btn) throws IOException {
        super.mouseClicked(mx, my, btn);
        int x = guiLeft, y = guiTop;
        int f = fishAt(mx, my);
        if (f >= 0) { send(6, f); return; }
        if (mx < x + BX || mx >= x + BX + BW) return;
        int row = my - y - 64;
        if (row < 0 || row % 16 >= BH || row >= 5 * 16) return;
        switch (row / 16) {
            case 0: send(0, 0); break;
            case 1: send(1, 0); break;
            case 2:
                if (mx < x + BX + 58) send(2, 0);
                else if (mx >= x + BX + 60 && mx < x + BX + 74) send(3, -1);
                else if (mx >= x + BX + BW - 14) send(3, 1);
                break;
            case 3: send(4, 0); break;
            case 4: send(5, 0); break;
        }
    }

    private void send(int action, int value) {
        PrideFurniture.NET.sendToServer(new TankMsg(t.getPos(), action, value));
        mc.getSoundHandler().playSound(PositionedSoundRecord.getMasterRecord(SoundEvents.UI_BUTTON_CLICK, 1.0F));
    }
}
