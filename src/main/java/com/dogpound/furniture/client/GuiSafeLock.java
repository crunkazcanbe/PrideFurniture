package com.dogpound.furniture.client;

import java.io.IOException;

import org.lwjgl.input.Keyboard;
import org.lwjgl.input.Mouse;

import com.dogpound.furniture.HomeMsg;
import com.dogpound.furniture.PrideFurniture;
import net.minecraft.client.audio.PositionedSoundRecord;
import net.minecraft.client.gui.GuiScreen;
import net.minecraft.init.SoundEvents;
import net.minecraft.util.math.BlockPos;

/**
 * The safe's combination lock: three dials 00-99. Spin them with the arrows, the mouse wheel or by typing digits.
 * Set mode (a brand-new safe, or "Change code" from inside) stores the combination; otherwise it tries to open.
 */
public class GuiSafeLock extends GuiScreen {
    private final BlockPos pos;
    private final boolean set, inside;
    private final int[] dial = new int[3];
    private final float[] shown = new float[3];
    private int sel, typed = -1;
    private int px, py;
    private static final int PW = 200, PH = 132;

    public GuiSafeLock(BlockPos pos, boolean set, boolean inside) { this.pos = pos; this.set = set; this.inside = inside; }

    @Override public boolean doesGuiPauseGame() { return false; }
    @Override public void initGui() { px = (width - PW) / 2; py = (height - PH) / 2; }

    private int dx(int i) { return px + 24 + i * 56; }

    @Override public void updateScreen() {
        for (int i = 0; i < 3; i++) {                     // dials spin round to their number
            float d = dial[i] - shown[i];
            if (d > 50) d -= 100; if (d < -50) d += 100;
            shown[i] = (shown[i] + d * 0.45F + 100) % 100;
        }
    }

    @Override public void drawScreen(int mx, int my, float pt) {
        drawDefaultBackground();
        drawRect(px - 2, py - 2, px + PW + 2, py + PH + 2, 0xC0000000);
        drawGradientRect(px, py, px + PW, py + PH, GuiWorkbench.PANEL_TOP, GuiWorkbench.PANEL_BOT);
        int[] rb = GuiWorkbench.RAINBOW;
        for (int i = 0; i < rb.length; i++) drawRect(px + i * PW / rb.length, py, i == rb.length - 1 ? px + PW : px + (i + 1) * PW / rb.length, py + 3, rb[i]);
        fontRenderer.drawStringWithShadow(set ? "🔐 Set your combination" : "🔒 Combination Safe", px + 8, py + 8, 0xFFFFFF);
        fontRenderer.drawString(set ? "§7Three numbers you'll remember." : "§7Dial the three numbers.", px + 8, py + 19, 0xFFFFFF);
        for (int i = 0; i < 3; i++) {
            int x = dx(i), y = py + 36;
            boolean on = i == sel;
            drawRect(x - 1, y - 1, x + 41, y + 51, on ? GuiWorkbench.PINK : 0xFF120D1C);
            drawRect(x, y, x + 40, y + 50, 0xFF2A2338);
            button(x, y, 40, 11, "▲", mx, my);
            button(x, y + 39, 40, 11, "▼", mx, my);
            // the dial window: the number above and below roll past like a real wheel
            int cur = Math.round(shown[i]) % 100;
            drawRect(x + 2, y + 13, x + 38, y + 37, 0xFF0C0914);
            fontRenderer.drawString(String.format("%02d", (cur + 1) % 100), x + 14, y + 14, 0x5A5070);
            fontRenderer.drawStringWithShadow(String.format("%02d", cur), x + 14, y + 21, 0xFFFFFF);
            fontRenderer.drawString(String.format("%02d", (cur + 99) % 100), x + 14, y + 28, 0x5A5070);
            drawRect(x + 2, y + 20, x + 4, y + 30, GuiWorkbench.PINK);
            if (i < 2) fontRenderer.drawString("–", x + 46, y + 21, 0x9F96B8);
        }
        button(px + 24, py + PH - 26, 72, 16, set ? "Set code" : "Open", mx, my);
        button(px + PW - 96, py + PH - 26, 72, 16, "Cancel", mx, my);
        super.drawScreen(mx, my, pt);
    }

    private void button(int x, int y, int w, int h, String label, int mx, int my) {
        boolean hov = mx >= x && mx < x + w && my >= y && my < y + h;
        drawRect(x, y, x + w, y + h, hov ? 0xFFF59BCD : label.equals("Cancel") || label.length() == 1 ? 0xFF3A3150 : GuiWorkbench.PINK);
        fontRenderer.drawStringWithShadow(label, x + (w - fontRenderer.getStringWidth(label)) / 2F, y + (h - 8) / 2F + 1, 0xFFFFFF);
    }

    private static boolean in(int mx, int my, int x, int y, int w, int h) { return mx >= x && mx < x + w && my >= y && my < y + h; }

    private void spin(int i, int d) { dial[i] = (dial[i] + d + 100) % 100; mc.getSoundHandler().playSound(PositionedSoundRecord.getMasterRecord(SoundEvents.BLOCK_TRIPWIRE_CLICK_ON, 2.0F)); }

    @Override protected void mouseClicked(int mx, int my, int btn) throws IOException {
        for (int i = 0; i < 3; i++) {
            int x = dx(i), y = py + 36;
            if (in(mx, my, x, y, 40, 11)) { sel = i; spin(i, 1); return; }
            if (in(mx, my, x, y + 39, 40, 11)) { sel = i; spin(i, -1); return; }
            if (in(mx, my, x, y, 40, 50)) { sel = i; typed = -1; return; }
        }
        if (in(mx, my, px + 24, py + PH - 26, 72, 16)) { submit(); return; }
        if (in(mx, my, px + PW - 96, py + PH - 26, 72, 16)) { cancel(); }
    }

    @Override public void handleMouseInput() throws IOException {
        super.handleMouseInput();
        int w = Mouse.getEventDWheel();
        if (w != 0) spin(sel, w > 0 ? 1 : -1);
    }

    @Override protected void keyTyped(char ch, int key) throws IOException {
        if (key == Keyboard.KEY_ESCAPE) { cancel(); return; }
        if (key == Keyboard.KEY_RETURN) { submit(); return; }
        if (key == Keyboard.KEY_LEFT || key == Keyboard.KEY_TAB && isShiftKeyDown()) { sel = (sel + 2) % 3; typed = -1; return; }
        if (key == Keyboard.KEY_RIGHT || key == Keyboard.KEY_TAB) { sel = (sel + 1) % 3; typed = -1; return; }
        if (key == Keyboard.KEY_UP) { spin(sel, 1); return; }
        if (key == Keyboard.KEY_DOWN) { spin(sel, -1); return; }
        if (ch >= '0' && ch <= '9') {                      // type two digits per dial, then it moves on
            int d = ch - '0';
            if (typed < 0) { dial[sel] = d; typed = d; }
            else { dial[sel] = typed * 10 + d; typed = -1; sel = Math.min(2, sel + 1); }
            mc.getSoundHandler().playSound(PositionedSoundRecord.getMasterRecord(SoundEvents.BLOCK_TRIPWIRE_CLICK_ON, 2.0F));
        }
    }

    private void submit() {
        int code = dial[0] * 10000 + dial[1] * 100 + dial[2];
        PrideFurniture.NET.sendToServer(new HomeMsg(pos, set ? HomeMsg.SAFE_SET : HomeMsg.SAFE_TRY, code, ""));
        mc.getSoundHandler().playSound(PositionedSoundRecord.getMasterRecord(SoundEvents.BLOCK_IRON_TRAPDOOR_OPEN, 1.0F));
        mc.displayGuiScreen(null);
    }

    private void cancel() {
        if (inside) mc.player.closeScreen(); else mc.displayGuiScreen(null);
    }
}
