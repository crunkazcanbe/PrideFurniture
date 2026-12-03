package com.dogpound.furniture.client;

import java.io.IOException;

import org.lwjgl.input.Mouse;

import com.dogpound.furniture.DisplayMsg;
import com.dogpound.furniture.PrideFurniture;
import net.minecraft.client.gui.GuiScreen;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.item.ItemStack;
import net.minecraft.util.math.BlockPos;

/**
 * The piano: two octaves of keys (F#3..F#5, the note-block range) as a centred PrideFrame panel. Click keys or play
 * on your keyboard (white keys Z X C V B N M , . / Q W E R, black keys A S D F G H J K L ; '). Pick a voice with the arrows or the wheel.
 */
public class GuiPiano extends GuiScreen {
    static final int[] WHITES = {1, 3, 5, 6, 8, 10, 11, 13, 15, 17, 18, 20, 22, 23};
    static final int[] BLACKS = {0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24};
    static final String WKEYS = "zxcvbnm,./qwer", BKEYS = "asdfghjkl;'";
    static final String[] NAMES = {"F#", "G", "G#", "A", "A#", "B", "C", "C#", "D", "D#", "E", "F"};
    static final String[] VOICES = {"Grand Piano", "Bells", "Chimes", "Flute", "Guitar", "Bass", "Xylophone", "Electric Piano", "Bass Drum", "Snare", "Hi-Hat"};
    static int voice;

    private static final int WW = 18, WH = 70, BW = 11, BH = 42;
    private final BlockPos pos;
    private final String title;
    private final long[] lit = new long[25];
    private int px, py, pw, ph, kx, ky;
    private String last = "";

    public GuiPiano(BlockPos pos, String id) {
        this.pos = pos;
        net.minecraft.item.Item i = net.minecraft.item.Item.getByNameOrId(PrideFurniture.ID + ":" + id);
        title = i == null ? "Piano" : new ItemStack(i).getDisplayName();
    }

    @Override public boolean doesGuiPauseGame() { return false; }

    @Override public void initGui() {
        org.lwjgl.input.Keyboard.enableRepeatEvents(false);
        pw = WHITES.length * WW + 24; ph = 58 + WH + 30;
        px = (width - pw) / 2; py = (height - ph) / 2;
        kx = px + 12; ky = py + 52;
    }

    static int octave(int n) { return n < 6 ? 3 : n < 18 ? 4 : 5; }
    static String name(int n) { return NAMES[n % 12] + octave(n); }

    private int blackX(int j) {
        int n = BLACKS[j], w = 0;
        while (w < WHITES.length && WHITES[w] < n) w++;
        return kx + w * WW - BW / 2;
    }

    /** which note is under the mouse (black keys sit on top) */
    private int noteAt(int mx, int my) {
        if (my < ky || my >= ky + WH) return -1;
        if (my < ky + BH) for (int j = 0; j < BLACKS.length; j++) {
            int x = blackX(j);
            if (mx >= Math.max(kx, x) && mx < Math.min(kx + WHITES.length * WW, x + BW)) return BLACKS[j];
        }
        int w = (mx - kx) / WW;
        return mx >= kx && w < WHITES.length ? WHITES[w] : -1;
    }

    private void play(int n) {
        PrideFurniture.NET.sendToServer(new DisplayMsg(pos, n, voice));
        lit[n] = System.currentTimeMillis();
        last = name(n);
    }

    @Override public void drawScreen(int mx, int my, float pt) {
        drawDefaultBackground();
        drawRect(px - 2, py - 2, px + pw + 2, py + ph + 2, 0xC0000000);
        drawGradientRect(px, py, px + pw, py + ph, GuiWorkbench.PANEL_TOP, GuiWorkbench.PANEL_BOT);
        int seg = pw / GuiWorkbench.RAINBOW.length;
        for (int i = 0; i < GuiWorkbench.RAINBOW.length; i++)
            drawRect(px + i * seg, py, i == GuiWorkbench.RAINBOW.length - 1 ? px + pw : px + (i + 1) * seg, py + 3, GuiWorkbench.RAINBOW[i]);
        fontRenderer.drawStringWithShadow("🎹 " + title, px + 8, py + 8, 0xFFFFFF);
        String l = last.isEmpty() ? "" : "♪ " + last;
        fontRenderer.drawStringWithShadow(l, px + pw - 8 - fontRenderer.getStringWidth(l), py + 8, 0xEF7FBF);

        // voice picker
        int vy = py + 24;
        arrow(px + 8, vy, "◀", mx, my);
        String v = VOICES[voice];
        drawRect(px + 24, vy, px + pw - 24, vy + 16, 0xFF241C33);
        drawCenteredString(fontRenderer, "Voice: §d" + v, px + pw / 2, vy + 4, 0xFFFFFF);
        arrow(px + pw - 22, vy, "▶", mx, my);

        // the keyboard: a felt strip, white keys, black keys on top
        long now = System.currentTimeMillis();
        int hover = noteAt(mx, my);
        drawRect(kx - 4, ky - 6, kx + WHITES.length * WW + 4, ky + WH + 4, 0xFF120D1C);
        drawRect(kx - 4, ky - 6, kx + WHITES.length * WW + 4, ky - 3, 0xFF7A1A2A);
        for (int i = 0; i < WHITES.length; i++) {
            int n = WHITES[i], x = kx + i * WW;
            boolean on = now - lit[n] < 180;
            int col = on ? 0xFFEF7FBF : n == hover ? 0xFFE8E2F2 : 0xFFF8F6F0;
            drawRect(x + 1, ky, x + WW - 1, ky + WH, col);
            drawRect(x + 1, ky + WH - 4, x + WW - 1, ky + WH, on ? 0xFFC9649B : 0xFFD9D4CC);
            drawCenteredString(fontRenderer, String.valueOf(WKEYS.charAt(i)).toUpperCase(), x + WW / 2, ky + WH - 16, 0x8F86A8);
            if (n % 12 == 6) fontRenderer.drawString("C" + octave(n), x + 3, ky + WH - 26, 0xB0A8C8);
        }
        for (int j = 0; j < BLACKS.length; j++) {
            int n = BLACKS[j], x = blackX(j);
            int x0 = Math.max(kx, x), x1 = Math.min(kx + WHITES.length * WW, x + BW);
            boolean on = now - lit[n] < 180;
            drawRect(x0, ky, x1, ky + BH, on ? 0xFFEF7FBF : n == hover ? 0xFF4A4060 : 0xFF141217);
            drawRect(x0 + 1, ky + BH - 3, x1 - 1, ky + BH, on ? 0xFFC9649B : 0xFF2C2833);
            if (x1 - x0 > 6) drawCenteredString(fontRenderer, String.valueOf(BKEYS.charAt(j)).toUpperCase(), (x0 + x1) / 2, ky + BH - 12, 0x8F86A8);
        }
        fontRenderer.drawString("§7Click the keys or play on your keyboard · wheel: voice · Esc: close", px + 8, py + ph - 12, 0xFFFFFF);
        GlStateManager.color(1, 1, 1, 1);
        super.drawScreen(mx, my, pt);
    }

    private void arrow(int x, int y, String s, int mx, int my) {
        boolean hov = mx >= x && mx < x + 14 && my >= y && my < y + 16;
        drawRect(x, y, x + 14, y + 16, hov ? 0xFFF59BCD : GuiWorkbench.PINK);
        drawCenteredString(fontRenderer, s, x + 7, y + 4, 0xFFFFFF);
    }

    @Override protected void mouseClicked(int mx, int my, int btn) throws IOException {
        super.mouseClicked(mx, my, btn);
        int vy = py + 24;
        if (my >= vy && my < vy + 16) {
            if (mx >= px + 8 && mx < px + 22) { voice = Math.floorMod(voice - 1, VOICES.length); return; }
            if (mx >= px + pw - 22 && mx < px + pw - 8) { voice = (voice + 1) % VOICES.length; return; }
        }
        int n = noteAt(mx, my);
        if (n >= 0) play(n);
    }

    @Override public void handleMouseInput() throws IOException {
        super.handleMouseInput();
        int d = Mouse.getEventDWheel();
        if (d != 0) voice = Math.floorMod(voice + (d > 0 ? -1 : 1), VOICES.length);
    }

    @Override protected void keyTyped(char c, int code) throws IOException {
        char k = Character.toLowerCase(c);
        int w = WKEYS.indexOf(k), b = BKEYS.indexOf(k);
        if (w >= 0) { play(WHITES[w]); return; }
        if (b >= 0) { play(BLACKS[b]); return; }
        super.keyTyped(c, code);
    }
}
