package com.dogpound.furniture.client;

import java.util.HashMap;
import java.util.Map;

import org.lwjgl.opengl.GL11;

import com.dogpound.furniture.BlockFurniture;
import com.dogpound.furniture.BlockHome;
import com.dogpound.furniture.HomeLayout;
import com.dogpound.furniture.TileHome;
import net.minecraft.block.state.IBlockState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.entity.EntityPlayerSP;
import net.minecraft.client.gui.FontRenderer;
import net.minecraft.client.renderer.BufferBuilder;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.client.renderer.OpenGlHelper;
import net.minecraft.client.renderer.RenderHelper;
import net.minecraft.client.renderer.Tessellator;
import net.minecraft.client.renderer.block.model.IBakedModel;
import net.minecraft.client.renderer.block.model.ItemCameraTransforms;
import net.minecraft.client.renderer.entity.Render;
import net.minecraft.client.renderer.texture.TextureMap;
import net.minecraft.client.renderer.tileentity.TileEntitySpecialRenderer;
import net.minecraft.client.renderer.vertex.DefaultVertexFormats;
import net.minecraft.entity.EntityLiving;
import net.minecraft.entity.item.EntityArmorStand;
import net.minecraft.inventory.EntityEquipmentSlot;
import net.minecraft.item.ItemStack;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.math.BlockPos;

/**
 * The live part of bedroom / office furniture, drawn in the north-facing model's pixel space:
 * drawers sliding, doors / lids / the roll-top swinging (baked part models from {@link HomeClient}), armour hanging
 * in wardrobes and on garment racks (worn by an invisible armour stand, so it looks like real clothes), tools on the
 * pegboard, things in the cubbies and on the grill, drawer labels, and your reflection in the standing mirror.
 */
public class HomeRenderer extends TileEntitySpecialRenderer<TileHome> {
    static final Map<String, IBakedModel> PARTS = new HashMap<>();
    private EntityArmorStand stand;

    @Override
    public void render(TileHome te, double x, double y, double z, float pt, int destroy, float alpha) {
        IBlockState s = te.getWorld().getBlockState(te.getPos());
        if (!(s.getBlock() instanceof BlockHome)) return;
        HomeLayout L = te.layout();
        if (L == null) return;
        String id = ((BlockFurniture) s.getBlock()).def.id;
        EnumFacing f = s.getValue(BlockFurniture.FACING);
        float yRot = f == EnumFacing.EAST ? 90 : f == EnumFacing.SOUTH ? 180 : f == EnumFacing.WEST ? 270 : 0;
        BlockPos pos = te.getPos();

        GlStateManager.pushMatrix();
        GlStateManager.translate(x + 0.5, y, z + 0.5);
        GlStateManager.rotate(-yRot, 0, 1, 0);
        GlStateManager.translate(-0.5, 0, -0.5);

        if (te.showParts && !L.parts.isEmpty()) {
            bindTexture(TextureMap.LOCATION_BLOCKS_TEXTURE);
            RenderHelper.disableStandardItemLighting();
            GlStateManager.shadeModel(Minecraft.isAmbientOcclusionEnabled() ? GL11.GL_SMOOTH : GL11.GL_FLAT);
            GlStateManager.enableBlend();
            GlStateManager.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
            for (HomeLayout.Part p : L.parts.values()) {
                IBakedModel m = PARTS.get(id + "__" + p.name);
                if (m == null) continue;
                GlStateManager.pushMatrix();
                motion(te, p, pt);
                GlStateManager.translate(-pos.getX(), -pos.getY(), -pos.getZ());
                BufferBuilder b = Tessellator.getInstance().getBuffer();
                b.begin(GL11.GL_QUADS, DefaultVertexFormats.BLOCK);
                Minecraft.getMinecraft().getBlockRendererDispatcher().getBlockModelRenderer().renderModel(te.getWorld(), m, s, pos, b, false);
                Tessellator.getInstance().draw();
                GlStateManager.popMatrix();
            }
            GlStateManager.disableBlend();
            GlStateManager.shadeModel(GL11.GL_FLAT);
            RenderHelper.enableStandardItemLighting();
        }

        int light = te.getWorld().getCombinedLight(pos.up(L.mirror != null ? 1 : 0), 0);
        OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, light & 0xFFFF, light >> 16 & 0xFFFF);
        GlStateManager.color(1, 1, 1, 1);
        GlStateManager.scale(1 / 16F, 1 / 16F, 1 / 16F);                     // from here on: model pixels
        GlStateManager.enableRescaleNormal();

        // things on show
        int k = 0;
        for (HomeLayout.Comp c : L.comps) {
            if (c.show != null) {
                boolean visible = c.needs == null || open(te, L, c.needs) > 0.35F;
                for (int i = 0; i < c.slots; i++, k++) {
                    ItemStack st = k < te.shown.length ? te.shown[k] : ItemStack.EMPTY;
                    if (!visible || st.isEmpty()) continue;
                    if ("hang".equals(c.show)) hang(te, c.hang, i, st);
                    else if (c.spots != null && i < c.spots.length) item(st, c.spots[i]);
                }
            }
        }
        if (L.grillSpots != null && open(te, L, "lid") > 0.3F)
            for (int i = 0; i < 4 && i < te.shown.length; i++) if (!te.shown[i].isEmpty()) item(te.shown[i], L.grillSpots[i]);

        // drawer labels (filing cabinets, or any drawer you labelled)
        FontRenderer fr = getFontRenderer();
        for (int i = 0; i < L.comps.size(); i++) {
            HomeLayout.Comp c = L.comps.get(i);
            String text = te.label(i);
            if (c.label == null || text.isEmpty() || fr == null) continue;
            HomeLayout.Part p = c.part == null ? null : L.parts.get(c.part);
            double out = p != null && p.slide != null && te.showParts ? lerp(te, p, pt) * p.slide[2] : 0;
            GlStateManager.pushMatrix();
            GlStateManager.translate(c.label[0], c.label[1], c.label[2] + out - 0.05);
            GlStateManager.rotate(180, 0, 1, 0);
            float sc = (float) Math.min(1.05 / 8, c.label[3] / Math.max(1, fr.getStringWidth(text)));
            GlStateManager.scale(sc, -sc, sc);
            GlStateManager.disableLighting();
            GlStateManager.depthMask(false);
            fr.drawString(text, -fr.getStringWidth(text) / 2, -4, 0x2A2238);
            GlStateManager.depthMask(true);
            GlStateManager.enableLighting();
            GlStateManager.popMatrix();
        }

        if (L.mirror != null) reflect(te, L, f, yRot, pt);

        GlStateManager.disableRescaleNormal();
        GlStateManager.popMatrix();
    }

    private static float lerp(TileHome te, HomeLayout.Part p, float pt) {
        if (p.index >= te.anim.length) return 0;
        float a = te.prevAnim[p.index] + (te.anim[p.index] - te.prevAnim[p.index]) * pt;
        return a * a * (3 - 2 * a);                                     // ease in-out
    }

    private static float open(TileHome te, HomeLayout L, String part) {
        HomeLayout.Part p = L.parts.get(part);
        if (p == null) {                                                 // a toggle name ("doors") covers every toggle part
            for (HomeLayout.Part q : L.parts.values()) if ("toggle".equals(q.drive) && q.index < te.anim.length) return te.anim[q.index];
            return 1;
        }
        return p.index < te.anim.length ? te.anim[p.index] : 0;
    }

    /** move a part: slide out, or swing round its hinge (the mirror swings by its tilt) */
    private static void motion(TileHome te, HomeLayout.Part p, float pt) {
        float a = lerp(te, p, pt);
        if (p.slide != null) GlStateManager.translate(p.slide[0] * a / 16, p.slide[1] * a / 16, p.slide[2] * a / 16);
        if (p.pivot != null) {
            double ang = "tilt".equals(p.drive) ? te.tilt : p.angle * a;
            GlStateManager.translate(p.pivot[0] / 16, p.pivot[1] / 16, p.pivot[2] / 16);
            GlStateManager.rotate((float) ang, p.axis == 'x' ? 1 : 0, p.axis == 'y' ? 1 : 0, p.axis == 'z' ? 1 : 0);
            GlStateManager.translate(-p.pivot[0] / 16, -p.pivot[1] / 16, -p.pivot[2] / 16);
        }
    }

    /** an item shown at a spot: x y z (pixels), tilt about x (90 = lying flat), size */
    private static void item(ItemStack st, double[] sp) {
        GlStateManager.pushMatrix();
        GlStateManager.translate(sp[0], sp[1] + (sp[3] == 0 ? sp[4] * 8 : 0.1), sp[2]);
        if (sp[3] != 0) GlStateManager.rotate((float) sp[3], 1, 0, 0);
        GlStateManager.scale(sp[4] * 16, sp[4] * 16, sp[4] * 16);
        RenderHelper.enableStandardItemLighting();
        Minecraft.getMinecraft().getRenderItem().renderItem(st, ItemCameraTransforms.TransformType.FIXED);
        GlStateManager.popMatrix();
    }

    /** armour on a hanger: worn by an invisible armour stand, so it hangs like clothes (boots on the floor, hats on the shelf) */
    private void hang(TileHome te, HomeLayout.Hang h, int i, ItemStack st) {
        if (h == null || i >= h.rod.length) return;
        if (stand == null || stand.world != te.getWorld()) { stand = new EntityArmorStand(te.getWorld()); stand.setInvisible(true); }
        for (EntityEquipmentSlot e : EntityEquipmentSlot.values()) stand.setItemStackToSlot(e, ItemStack.EMPTY);
        EntityEquipmentSlot slot = EntityLiving.getSlotForItemStack(st);
        stand.setItemStackToSlot(slot, st);
        double s = slot == EntityEquipmentSlot.HEAD ? h.scale * 0.7 : h.scale;
        double[] r = h.rod[i];
        double feet = slot == EntityEquipmentSlot.CHEST ? r[1] - 24.6 * s : slot == EntityEquipmentSlot.LEGS ? r[1] - 13.5 * s
                : slot == EntityEquipmentSlot.FEET ? h.floor : h.shelf - 24 * s;
        stand.rotationYaw = stand.prevRotationYaw = 0;
        stand.renderYawOffset = stand.prevRenderYawOffset = (float) (180 + h.yaw);
        stand.rotationYawHead = stand.prevRotationYawHead = (float) (180 + h.yaw);
        GlStateManager.pushMatrix();
        GlStateManager.translate(r[0], feet, r[2]);
        GlStateManager.scale(s * 16, s * 16, s * 16);
        RenderHelper.enableStandardItemLighting();
        Render<EntityArmorStand> rr = Minecraft.getMinecraft().getRenderManager().getEntityRenderObject(stand);
        if (rr != null) rr.doRender(stand, 0, 0, 0, 0, 0);
        GlStateManager.popMatrix();
    }

    /** a simple reflection of you in the standing mirror (flattened onto the glass, mirrored, tilting with the frame) */
    private static void reflect(TileHome te, HomeLayout L, EnumFacing f, float yRot, float pt) {
        Minecraft mc = Minecraft.getMinecraft();
        EntityPlayerSP me = mc.player;
        if (me == null || me.isInvisible() || me.isPlayerSleeping()) return;
        BlockPos pos = te.getPos();
        double dx = me.posX - (pos.getX() + 0.5), dz = me.posZ - (pos.getZ() + 0.5);
        double front = dx * f.getFrontOffsetX() + dz * f.getFrontOffsetZ();       // how far in front of the glass you are
        if (front < 0.2 || dx * dx + dz * dz > 36 || Math.abs(me.posY - pos.getY()) > 2.5) return;
        double side = dx * f.rotateY().getFrontOffsetX() + dz * f.rotateY().getFrontOffsetZ();   // model +x
        double[] g = L.mirror;                                                   // x0 y0 x1 y1 z (pixels)
        double gw = g[2] - g[0], gh = g[3] - g[1];
        double s = Math.min(gh / 30.0, gw / 9.0) * Math.max(0.65, 1 - front * 0.05);
        double cx = (g[0] + g[2]) / 2 + Math.max(-gw * 0.3, Math.min(gw * 0.3, side * 16 * 0.25));
        Render<net.minecraft.client.entity.AbstractClientPlayer> r = mc.getRenderManager().getEntityRenderObject(me);
        if (r == null) return;
        HomeLayout.Part frame = L.parts.get("frame");
        float by = me.renderYawOffset, pby = me.prevRenderYawOffset, hy = me.rotationYawHead, phy = me.prevRotationYawHead;
        GlStateManager.pushMatrix();
        if (frame != null) {                                                     // tilt with the frame
            GlStateManager.translate(frame.pivot[0], frame.pivot[1], frame.pivot[2]);
            GlStateManager.rotate(te.tilt, 1, 0, 0);
            GlStateManager.translate(-frame.pivot[0], -frame.pivot[1], -frame.pivot[2]);
        }
        GlStateManager.translate(cx, g[1] + 0.2, g[4] - 0.2);
        GlStateManager.scale(s * 16, s * 16, s * 16 * 0.04);                      // flattened onto the glass
        GlStateManager.scale(1, 1, -1);                                          // the mirror flip
        me.renderYawOffset = by - yRot; me.prevRenderYawOffset = pby - yRot;
        me.rotationYawHead = hy - yRot; me.prevRotationYawHead = phy - yRot;
        RenderHelper.enableStandardItemLighting();
        try { r.doRender(me, 0, 0, 0, me.rotationYaw - yRot, pt); }
        finally {
            me.renderYawOffset = by; me.prevRenderYawOffset = pby; me.rotationYawHead = hy; me.prevRotationYawHead = phy;
            GlStateManager.popMatrix();
            GlStateManager.enableCull();
        }
    }

    @Override public boolean isGlobalRenderer(TileHome te) { return false; }
}
