package com.dogpound.furniture.client;

import org.lwjgl.opengl.GL11;

import com.dogpound.furniture.BlockFurniture;
import com.dogpound.furniture.TileTank;
import net.minecraft.block.state.IBlockState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BufferBuilder;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.client.renderer.OpenGlHelper;
import net.minecraft.client.renderer.RenderItem;
import net.minecraft.client.renderer.Tessellator;
import net.minecraft.client.renderer.block.model.ItemCameraTransforms;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.renderer.texture.TextureMap;
import net.minecraft.client.renderer.tileentity.TileEntitySpecialRenderer;
import net.minecraft.client.renderer.vertex.DefaultVertexFormats;
import net.minecraft.item.ItemStack;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.math.MathHelper;

/**
 * The live part of a fish tank: decorations on the gravel, every fish (its own item model, swimming), air-pump bubbles,
 * food flakes, the hood light, and the water itself (animated surface, gets cloudy when the water is dirty).
 * Everything is drawn in the north-facing model's pixel space; the glass + stand come from the Blockbench model.
 */
public class TankRenderer extends TileEntitySpecialRenderer<TileTank> {
    /** where the 3 decorations sit, as a fraction of the water box (x, z) */
    private static final double[][] DECO = {{0.2, 0.62}, {0.52, 0.78}, {0.8, 0.58}};

    @Override
    public void render(TileTank te, double x, double y, double z, float pt, int destroy, float alpha) {
        IBlockState s = te.getWorld().getBlockState(te.getPos());
        if (!(s.getBlock() instanceof BlockFurniture)) return;
        TileTank.Size sz = te.size();
        double[] w = sz.water;
        int lit = !s.getValue(BlockFurniture.ON) ? TileTank.OFF : s.getValue(BlockFurniture.DIM) ? TileTank.MOON : TileTank.DAY;
        EnumFacing f = s.getValue(BlockFurniture.FACING);
        float yRot = f == EnumFacing.EAST ? 90 : f == EnumFacing.SOUTH ? 180 : f == EnumFacing.WEST ? 270 : 0;
        float t = te.getWorld().getTotalWorldTime() % 100000L + pt;
        double cx = (w[0] + w[3]) / 2, cz = (w[2] + w[5]) / 2;

        GlStateManager.pushMatrix();
        GlStateManager.translate(x + 0.5, y, z + 0.5);
        GlStateManager.rotate(-yRot, 0, 1, 0);
        GlStateManager.translate(-0.5, 0, -0.5);
        GlStateManager.scale(1 / 16F, 1 / 16F, 1 / 16F);              // from here on: model pixels
        GlStateManager.enableRescaleNormal();
        int sky = te.getWorld().getCombinedLight(te.getPos(), 0) >> 16 & 0xFFFF;
        if (lit != TileTank.OFF) OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, lit == TileTank.DAY ? 240 : 170, sky);
        GlStateManager.color(1, 1, 1, 1);

        // decorations + fish (item models)
        RenderItem ri = Minecraft.getMinecraft().getRenderItem();
        double treasureX = Double.NaN, treasureZ = 0;
        for (int i = 0; i < te.deco.getSlots(); i++) {
            ItemStack d = te.deco.getStackInSlot(i);
            if (d.isEmpty()) continue;
            double dx = w[0] + (w[3] - w[0]) * DECO[i][0], dz = w[2] + (w[5] - w[2]) * DECO[i][1];
            if (d.getItem().getRegistryName().getResourcePath().equals("deco_treasure")) { treasureX = dx; treasureZ = dz; }
            GlStateManager.pushMatrix();
            GlStateManager.translate(dx, w[1] + sz.decor * 0.5, dz);
            GlStateManager.rotate(i == 0 ? 20 : i == 2 ? -25 : 0, 0, 1, 0);
            GlStateManager.scale(sz.decor, sz.decor, sz.decor);
            ri.renderItem(d, ItemCameraTransforms.TransformType.NONE);
            GlStateManager.popMatrix();
        }
        for (int i = 0; i < te.fish.size(); i++) {
            TileTank.Fish fi = te.fish.get(i);
            if (fi.item.isEmpty() || !fi.placed) continue;
            double fx = fi.px + (fi.x - fi.px) * pt, fy = fi.py + (fi.y - fi.py) * pt, fz = fi.pz + (fi.z - fi.pz) * pt;
            float yaw = fi.pyaw + MathHelper.wrapDegrees(fi.yaw - fi.pyaw) * pt;
            GlStateManager.pushMatrix();
            GlStateManager.translate(fx, fy + (fi.dead ? 0 : Math.sin((t + i * 7) * 0.12) * 0.2), fz);
            GlStateManager.rotate(yaw + (fi.dead ? 0 : (float) Math.sin((t + i * 5) * 0.5) * 7), 0, 1, 0);   // heading + tail wiggle
            if (fi.dead) GlStateManager.rotate(180, 1, 0, 0);                                                // belly-up
            GlStateManager.scale(sz.fish, sz.fish, sz.fish);
            GlStateManager.rotate(135, 0, 0, 1);   // ponytail: item sprites drawn head bottom-left (vanilla fish); other mods' sprites may swim sideways
            ri.renderItem(fi.item, ItemCameraTransforms.TransformType.NONE);
            GlStateManager.popMatrix();
        }

        // bubbles, food flakes, the hood light (plain coloured boxes)
        GlStateManager.disableTexture2D();
        GlStateManager.disableLighting();
        GlStateManager.enableBlend();
        GlStateManager.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        GlStateManager.depthMask(false);
        BufferBuilder b = Tessellator.getInstance().getBuffer();
        b.begin(GL11.GL_QUADS, DefaultVertexFormats.POSITION_COLOR);
        float bub = sz.fish * 0.07F;
        if (te.pump) {
            stream(b, w[0] + 1.6, w[5] - 1.4, w[1] + 0.4, w[4], t, 9, 0.012F, bub, 0);
            if (sz == TileTank.SHOW) stream(b, cx - 6, w[5] - 1.4, w[1] + 1, w[4], t, 9, 0.011F, bub, 0.5F);
        }
        if (!Double.isNaN(treasureX) && t % 160 < 50) {                    // the treasure chest burps bubbles
            float c = t % 160 / 50F;
            for (int i = 0; i < 7; i++) {
                double by = w[1] + sz.decor * 0.4 + (c + i * 0.06) * (w[4] - w[1]) * 0.9;
                if (by < w[4]) cube(b, treasureX + Math.sin(i * 2.4 + t * 0.3) * 0.4, by, treasureZ + Math.cos(i * 1.9) * 0.3, bub * 1.3F, 0.85F, 0.95F, 1, 0.6F);
            }
        }
        if (te.feed > 0) {                                                 // flakes sinking from the surface
            float p = (TileTank.FEED_TIME - te.feed + pt) / TileTank.FEED_TIME;
            for (int i = 0; i < 12; i++) {
                double fy = w[4] - 0.3 - p * (w[4] - w[1]) * (0.2 + (i % 4) * 0.12);
                cube(b, cx + Math.sin(i * 2.3) * sz.fish * 1.4, fy, cz + Math.cos(i * 1.7) * sz.fish * 0.8, 0.18F, 0.85F, 0.5F, 0.2F, 1);
            }
        }
        if (lit != TileTank.OFF) {
            double[] l = sz.lamp;
            float r = lit == TileTank.DAY ? 1 : 0.45F, g = lit == TileTank.DAY ? 0.97F : 0.62F, bl = lit == TileTank.DAY ? 0.88F : 1;
            box(b, l[0], l[4] - 0.08, l[1], l[2], l[4], l[3], r, g, bl, 0.95F);            // the glowing strip
            box(b, l[0], w[4], l[1], l[2], l[4] - 0.1, l[3], r, g, bl, 0.07F);              // soft light under it
        }
        Tessellator.getInstance().draw();
        GlStateManager.enableTexture2D();

        // the water: tinted, rippling on top, cloudier and greener the dirtier it gets
        Minecraft.getMinecraft().getTextureManager().bindTexture(TextureMap.LOCATION_BLOCKS_TEXTURE);
        TextureAtlasSprite sp = Minecraft.getMinecraft().getTextureMapBlocks().getAtlasSprite("minecraft:blocks/water_still");
        float k = 1 - MathHelper.clamp(te.clarity, 0, 100) / 100F;
        float r = 0.25F + 0.32F * k, g = 0.62F - 0.04F * k, bl = 0.95F - 0.62F * k, a = 0.30F + 0.55F * k;
        if (lit == TileTank.MOON) { r *= 0.4F; g *= 0.6F; } else if (lit == TileTank.OFF) { r *= 0.75F; g *= 0.75F; bl *= 0.8F; }
        b.begin(GL11.GL_QUADS, DefaultVertexFormats.POSITION_TEX_COLOR);
        double x0 = w[0], y0 = w[1], z0 = w[2], x1 = w[3], y1 = w[4], z1 = w[5];
        float u0 = sp.getMinU(), v0 = sp.getMinV(), u1 = sp.getMaxU(), v1 = sp.getMaxV();
        quad(b, u0, v0, u1, v1, r, g, bl, a, x1, y0, z0, x0, y0, z0, x0, y1, z0, x1, y1, z0);   // front (-z)
        quad(b, u0, v0, u1, v1, r, g, bl, a, x0, y0, z1, x1, y0, z1, x1, y1, z1, x0, y1, z1);   // back
        quad(b, u0, v0, u1, v1, r, g, bl, a, x0, y0, z0, x0, y0, z1, x0, y1, z1, x0, y1, z0);   // left (-x)
        quad(b, u0, v0, u1, v1, r, g, bl, a, x1, y0, z1, x1, y0, z0, x1, y1, z0, x1, y1, z1);   // right
        int nx = Math.max(2, (int) ((x1 - x0) / 2)), nz = Math.max(2, (int) ((z1 - z0) / 2));
        double amp = te.pump ? 0.14 : 0.07;
        for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++) {                          // rippling surface
            double xa = x0 + (x1 - x0) * i / nx, xb = x0 + (x1 - x0) * (i + 1) / nx, za = z0 + (z1 - z0) * j / nz, zb = z0 + (z1 - z0) * (j + 1) / nz;
            float ua = sp.getInterpolatedU(i % 4 * 4), ub = sp.getInterpolatedU(i % 4 * 4 + 4), va = sp.getInterpolatedV(j % 4 * 4), vb = sp.getInterpolatedV(j % 4 * 4 + 4);
            quad(b, ua, va, ub, vb, r * 1.1F, g * 1.1F, Math.min(1, bl * 1.1F), a * 0.8F,
                    xa, y1 + wave(xa, zb, t, amp), zb, xb, y1 + wave(xb, zb, t, amp), zb, xb, y1 + wave(xb, za, t, amp), za, xa, y1 + wave(xa, za, t, amp), za);
        }
        Tessellator.getInstance().draw();

        GlStateManager.depthMask(true);
        GlStateManager.disableBlend();
        GlStateManager.enableLighting();
        GlStateManager.disableRescaleNormal();
        GlStateManager.popMatrix();
    }

    private static double wave(double x, double z, float t, double amp) { return (Math.sin(t * 0.12 + x * 0.9) + Math.cos(t * 0.1 + z * 1.1)) * amp; }

    /** a rising column of bubbles that wobble a little */
    private static void stream(BufferBuilder b, double bx, double bz, double y0, double y1, float t, int n, float speed, float size, float seed) {
        for (int i = 0; i < n; i++) {
            float ph = (t * speed + (float) i / n + seed) % 1;
            cube(b, bx + Math.sin(t * 0.3 + i * 1.7) * 0.3, y0 + ph * (y1 - y0), bz + Math.cos(t * 0.25 + i) * 0.2, size * (0.6F + 0.5F * ph), 0.85F, 0.95F, 1, 0.55F);
        }
    }

    private static void cube(BufferBuilder b, double x, double y, double z, float r, float cr, float cg, float cb, float ca) {
        box(b, x - r, y - r, z - r, x + r, y + r, z + r, cr, cg, cb, ca);
    }

    /** a coloured box, every face wound counter-clockwise from outside (back faces get culled) */
    private static void box(BufferBuilder b, double x0, double y0, double z0, double x1, double y1, double z1, float r, float g, float bl, float a) {
        double[][] faces = {
            {x1, y0, z0, x0, y0, z0, x0, y1, z0, x1, y1, z0}, {x0, y0, z1, x1, y0, z1, x1, y1, z1, x0, y1, z1},
            {x0, y0, z0, x0, y0, z1, x0, y1, z1, x0, y1, z0}, {x1, y0, z1, x1, y0, z0, x1, y1, z0, x1, y1, z1},
            {x0, y1, z1, x1, y1, z1, x1, y1, z0, x0, y1, z0}, {x1, y0, z1, x0, y0, z1, x0, y0, z0, x1, y0, z0}};
        for (double[] q : faces) for (int i = 0; i < 12; i += 3) b.pos(q[i], q[i + 1], q[i + 2]).color(r, g, bl, a).endVertex();
    }

    private static void quad(BufferBuilder b, float u0, float v0, float u1, float v1, float r, float g, float bl, float a, double... p) {
        float[][] uv = {{u0, v1}, {u1, v1}, {u1, v0}, {u0, v0}};
        for (int i = 0; i < 4; i++) b.pos(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]).tex(uv[i][0], uv[i][1]).color(r, g, bl, a).endVertex();
    }

    @Override public boolean isGlobalRenderer(TileTank te) { return false; }
}
