package com.dogpound.furniture.client;

import java.util.List;

import com.dogpound.furniture.BlockFurniture;
import com.dogpound.furniture.Deco;
import com.dogpound.furniture.Defs.Def;
import com.dogpound.furniture.TileDeco;
import net.minecraft.block.state.IBlockState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.FontRenderer;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.client.renderer.OpenGlHelper;
import net.minecraft.client.renderer.tileentity.TileEntitySpecialRenderer;
import net.minecraft.util.EnumFacing;
import net.minecraft.world.World;

/** Batch 3: spinning fan blades / mobile / disco ball, the swinging punching bag, the chalkboard and the digital clock face. */
public class DecoRenderer extends TileEntitySpecialRenderer<TileDeco> {
    @Override
    public void render(TileDeco te, double x, double y, double z, float pt, int destroy, float alpha) {
        World w = te.getWorld();
        IBlockState s = w.getBlockState(te.getPos());
        if (!(s.getBlock() instanceof BlockFurniture)) return;
        Def d = ((BlockFurniture) s.getBlock()).def;
        String spin = null;
        float px = 8, py = 8, pz = 8, rpm = 0;
        char axis = 'y';
        switch (d.kind) {
            case FAN:
                if (d.id.startsWith("ceiling_fan")) { spin = d.id + "_blades"; py = 11; rpm = 2.4F; }
                else if (d.id.equals("desk_fan")) { spin = "desk_fan_blades"; py = 8.1F; pz = 7.35F; axis = 'z'; rpm = 5F; }
                else if (d.id.equals("box_fan")) { spin = "box_fan_blades"; axis = 'z'; rpm = 5F; }
                else if (d.id.equals("baby_mobile")) { spin = "baby_mobile_spin"; rpm = 0.25F; }
                break;
            case LIGHT: if (d.id.equals("disco_ball")) { spin = "disco_ball_ball"; rpm = 0.5F; } break;
            case BAG: case BOARD: case DIGICLOCK: break;
            default: return;
        }
        boolean on = s.getValue(BlockFurniture.ON);
        EnumFacing f = s.getValue(BlockFurniture.FACING);
        float yRot = f == EnumFacing.EAST ? 90 : f == EnumFacing.SOUTH ? 180 : f == EnumFacing.WEST ? 270 : 0;
        GlStateManager.pushMatrix();
        GlStateManager.translate(x + 0.5, y, z + 0.5);
        GlStateManager.rotate(-yRot, 0, 1, 0);
        GlStateManager.translate(-0.5, 0, -0.5);
        GlStateManager.enableRescaleNormal();
        GlStateManager.color(1, 1, 1, 1);
        if (spin != null) {
            // ease the blades up to speed and back down (client side only, per frame)
            float target = on ? rpm : 0;
            te.speed += (target - te.speed) * 0.02F;
            te.angle = (te.angle + te.speed * 6F) % 360F;
            GlStateManager.pushMatrix();
            GlStateManager.translate(px / 16, py / 16, pz / 16);
            if (axis == 'y') GlStateManager.rotate(te.angle, 0, 1, 0); else GlStateManager.rotate(te.angle, 0, 0, 1);
            GlStateManager.translate(-px / 16, -py / 16, -pz / 16);
            DisplayRenderer.part(spin);
            GlStateManager.popMatrix();
        }
        switch (d.kind) {
            case BAG: {
                float since = w.getTotalWorldTime() + pt - te.swingAt;
                float swing = since < 60 ? (float) (Math.sin(since * 0.35) * 14 * Math.exp(-since / 18)) : 0;
                float yaw = te.swingYaw;                        // which way the punch came from (player yaw)
                GlStateManager.translate(0.5, 26 / 16F, 0.5);
                GlStateManager.rotate(yaw + yRot, 0, 1, 0);
                GlStateManager.rotate(swing, 1, 0, 0);
                GlStateManager.rotate(-(yaw + yRot), 0, 1, 0);
                GlStateManager.translate(-0.5, -26 / 16F, -0.5);
                DisplayRenderer.part("punching_bag_bag");
                break;
            }
            case BOARD: {
                String txt = te.text == null || te.text.isEmpty()
                        ? "Day " + (w.getWorldTime() / 24000 + 1) + "\n" + Deco.time(w, false) + "\n" + (w.isThundering() ? "Stormy ⛈" : w.isRaining() ? "Rainy ☔" : "Sunny ☀")
                        : te.text;
                text(txt, 31, 14.0F, 14.9F, 30, 0xF4F2EA, false);
                break;
            }
            case DIGICLOCK:
                text(Deco.time(w, te.h24), 11.8F, 3.6F, 5.75F, 7.6F, 0xFF3A3A, true);
                break;
            default:
        }
        GlStateManager.disableRescaleNormal();
        GlStateManager.popMatrix();
    }

    /** writes text on the north-facing plane z (pixels), starting at the viewer's top-left (x0 = the +x edge), wrapped to width px */
    private void text(String s, float x0, float yTop, float z, float width, int color, boolean centreOneLine) {
        FontRenderer fr = getFontRenderer();
        if (fr == null) fr = Minecraft.getMinecraft().fontRenderer;
        int fontW = centreOneLine ? fr.getStringWidth(s) + 2 : 180;
        float sc = width / 16F / fontW;
        GlStateManager.pushMatrix();
        GlStateManager.translate(x0 / 16, yTop / 16, z / 16);
        GlStateManager.rotate(180, 0, 1, 0);
        GlStateManager.scale(sc, -sc, sc);
        GlStateManager.disableLighting();
        GlStateManager.depthMask(false);
        OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, 240, 240);
        if (centreOneLine) fr.drawString(s, 1, 0, color);
        else {
            int line = 0;
            for (String para : s.split("\n")) {
                List<String> lines = fr.listFormattedStringToWidth(para, fontW);
                for (String l : lines) { if (line < 7) fr.drawString(l, (fontW - fr.getStringWidth(l)) / 2, line * 10, color); line++; }
            }
        }
        GlStateManager.depthMask(true);
        GlStateManager.enableLighting();
        GlStateManager.popMatrix();
    }

    @Override public boolean isGlobalRenderer(TileDeco te) { return false; }
}
