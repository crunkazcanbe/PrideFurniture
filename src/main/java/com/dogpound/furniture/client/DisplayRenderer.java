package com.dogpound.furniture.client;

import java.util.Map;
import java.util.WeakHashMap;

import org.lwjgl.opengl.GL11;

import com.dogpound.furniture.BlockFurniture;
import com.dogpound.furniture.Defs.Def;
import com.dogpound.furniture.Displays;
import com.dogpound.furniture.PrideFurniture;
import com.dogpound.furniture.TileDisplay;
import net.minecraft.block.state.IBlockState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BufferBuilder;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.client.renderer.OpenGlHelper;
import net.minecraft.client.renderer.RenderItem;
import net.minecraft.client.renderer.Tessellator;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.IBakedModel;
import net.minecraft.client.renderer.block.model.ItemCameraTransforms;
import net.minecraft.client.renderer.block.model.ModelResourceLocation;
import net.minecraft.client.renderer.texture.TextureMap;
import net.minecraft.client.renderer.tileentity.TileEntitySpecialRenderer;
import net.minecraft.client.renderer.vertex.DefaultVertexFormats;
import net.minecraft.entity.item.EntityArmorStand;
import net.minecraft.init.Items;
import net.minecraft.inventory.EntityEquipmentSlot;
import net.minecraft.item.Item;
import net.minecraft.item.ItemRecord;
import net.minecraft.item.ItemStack;
import net.minecraft.util.EnumFacing;
import net.minecraftforge.client.model.pipeline.LightUtil;
import net.minecraftforge.items.ItemStackHandler;

/**
 * Draws what's ON the furniture: items in their spots, book and record spines, fabric bins, the library's top tier and
 * rolling ladder, the spinning record + moving tonearm, armour on the mannequin, clock hands + pendulum, a rocking chair
 * while someone sits in it, and the LED strips of lit cases. Works in the north-facing model's pixel space.
 */
public class DisplayRenderer extends TileEntitySpecialRenderer<TileDisplay> {
    private static final Map<TileDisplay, EntityArmorStand> STANDS = new WeakHashMap<>();
    private static final int[] SPINE = {0xB0302A, 0x2E5E8E, 0x3C7A46, 0xC9A24A, 0x6A3D8A, 0x8A5A34, 0x1F4F5A, 0xA8486A, 0x2B2B33, 0xD8CDB2};

    @Override
    public void render(TileDisplay te, double x, double y, double z, float pt, int destroy, float alpha) {
        IBlockState s = te.getWorld().getBlockState(te.getPos());
        if (!(s.getBlock() instanceof BlockFurniture)) return;
        Def def = ((BlockFurniture) s.getBlock()).def;
        Displays.Layout L = Displays.layout(def.id);
        boolean on = s.getValue(BlockFurniture.ON);
        EnumFacing f = s.getValue(BlockFurniture.FACING);
        float yRot = f == EnumFacing.EAST ? 90 : f == EnumFacing.SOUTH ? 180 : f == EnumFacing.WEST ? 270 : 0;
        float t = te.getWorld().getTotalWorldTime() % 1000000L + pt;
        ItemStackHandler inv = te.inv();

        if (def.kind == com.dogpound.furniture.Defs.Kind.MANNEQUIN) { mannequin(te, inv, x, y, z, f); return; }

        GlStateManager.pushMatrix();
        GlStateManager.translate(x + 0.5, y, z + 0.5);
        GlStateManager.rotate(-yRot, 0, 1, 0);
        GlStateManager.translate(-0.5, 0, -0.5);
        GlStateManager.enableRescaleNormal();
        GlStateManager.color(1, 1, 1, 1);

        // ---- whole baked parts (block space)
        switch (def.kind) {
            case LIBRARY:
                GlStateManager.pushMatrix();
                GlStateManager.translate(0, 2, 0);
                part("library_top_" + def.id.substring(def.id.lastIndexOf('_') + 1));
                GlStateManager.popMatrix();
                if (te.ladder) {
                    float span = Math.abs(te.ladderFrom) * 6, k = span <= 0 ? 0 : Math.max(0, 1 - (te.getWorld().getTotalWorldTime() + pt - te.ladderAt) / span);
                    GlStateManager.pushMatrix();
                    GlStateManager.translate(te.ladderFrom * k, 0, 0);
                    GlStateManager.scale(2, 2, 2);
                    part("library_ladder");
                    GlStateManager.popMatrix();
                }
                break;
            case ROCKER:
                if (on) {
                    GlStateManager.pushMatrix();
                    GlStateManager.translate(0.5, 0.25, 0.5);
                    GlStateManager.rotate((float) Math.sin(t * 0.16) * 7F, 1, 0, 0);
                    GlStateManager.translate(-0.5, -0.25, -0.5);
                    part(def.id);
                    GlStateManager.popMatrix();
                }
                break;
            case GRANDFATHER:
                GlStateManager.pushMatrix();
                GlStateManager.translate(0.5, 21 / 16F, 0.5);
                GlStateManager.rotate((float) Math.sin(t * Math.PI / 20) * 9F, 0, 0, 1);
                GlStateManager.translate(-0.5, -21 / 16F, -0.5);
                part("clock_pendulum");
                GlStateManager.popMatrix();
                break;
            case TURNTABLE:
                GlStateManager.pushMatrix();
                GlStateManager.translate(13 / 16F, 0, 11 / 16F);
                GlStateManager.rotate(armAngle(te, inv, t), 0, 1, 0);
                GlStateManager.translate(-13 / 16F, 0, -11 / 16F);
                part("turntable_arm");
                GlStateManager.popMatrix();
                break;
            default:
        }

        // ---- items and coloured details (pixel space)
        GlStateManager.scale(1 / 16F, 1 / 16F, 1 / 16F);
        boolean lit = def.kind == com.dogpound.furniture.Defs.Kind.CASE && on;
        if (lit) OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, 240, 240);
        float[][] spots = L.spots(on);
        RenderItem ri = Minecraft.getMinecraft().getRenderItem();
        for (int i = 0; i < spots.length && i < inv.getSlots(); i++) {
            ItemStack st = inv.getStackInSlot(i);
            if (st.isEmpty() || !te.spotActive(i, on)) continue;
            float grow = def.kind == com.dogpound.furniture.Defs.Kind.PLANTER ? 0.62F + 0.12F * te.grow[Math.min(i, te.grow.length - 1)] : 1;
            spot(ri, st, spots[i], grow);
        }
        if (def.kind == com.dogpound.furniture.Defs.Kind.CUBBY) bins(te, L, ri);
        if (def.kind == com.dogpound.furniture.Defs.Kind.TURNTABLE && !inv.getStackInSlot(0).isEmpty()) record(te, inv.getStackInSlot(0), t);

        GlStateManager.disableTexture2D();
        GlStateManager.disableLighting();
        BufferBuilder b = Tessellator.getInstance().getBuffer();
        b.begin(GL11.GL_QUADS, DefaultVertexFormats.POSITION_COLOR);
        for (int i = 0; i < spots.length && i < inv.getSlots(); i++) {
            ItemStack st = inv.getStackInSlot(i);
            if (st.isEmpty()) continue;
            int mode = (int) spots[i][4];
            if (mode == 6 && st.getItem() instanceof ItemRecord) recordSpine(b, spots[i], st);
            else if (mode == 7 && book(st)) books(b, spots[i], st, i);
        }
        if (def.kind == com.dogpound.furniture.Defs.Kind.GRANDFATHER && L.clock != null) hands(b, L.clock, te.getWorld().getWorldTime() + pt);
        GlStateManager.disableCull();
        Tessellator.getInstance().draw();
        GlStateManager.enableCull();
        if (lit && L.lights != null) {
            GlStateManager.enableBlend();
            GlStateManager.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
            b.begin(GL11.GL_QUADS, DefaultVertexFormats.POSITION_COLOR);
            for (float[] l : L.lights) {
                box(b, l[0], l[1], l[2], l[3], l[4], l[5], 1F, 0.95F, 0.82F, 0.95F);
                box(b, l[0], l[1] - 5, l[2], l[3], l[1], l[2] + 10, 1F, 0.93F, 0.75F, 0.05F);      // a soft glow falling on the shelf below
            }
            Tessellator.getInstance().draw();
            GlStateManager.disableBlend();
        }
        GlStateManager.enableLighting();
        GlStateManager.enableTexture2D();
        GlStateManager.disableRescaleNormal();
        GlStateManager.popMatrix();
    }

    // ------------------------------------------------------------------ items
    /** spot = x y z size mode yaw (see tools/batch2a.py) */
    static void spot(RenderItem ri, ItemStack st, float[] sp, float grow) {
        int mode = (int) sp[4];
        if (mode == 6 && st.getItem() instanceof ItemRecord || mode == 7 && book(st)) return;     // drawn as spines
        float s = sp[3] * grow;
        if (mode == 6) s = 3;
        IBakedModel model = ri.getItemModelWithOverrides(st, null, null);
        boolean cube = model.isGui3d();
        GlStateManager.pushMatrix();
        GlStateManager.translate(sp[0], sp[1], sp[2]);
        GlStateManager.rotate(sp[5], 0, 1, 0);
        switch (mode) {
            case 0: case 6: case 7: GlStateManager.translate(0, cube ? s * 0.25F : s * 0.42F, 0); break;
            case 1:
                if (cube) GlStateManager.translate(0, s * 0.25F, 0);
                else { GlStateManager.translate(0, 0.12F, 0); GlStateManager.rotate(90, 1, 0, 0); }
                break;
            case 2: GlStateManager.translate(0, -s * 0.42F, 0); GlStateManager.rotate(8, 1, 0, 0); break;
            case 4: if (!cube) GlStateManager.rotate(45, 0, 0, 1); break;
            case 5: GlStateManager.translate(0, s * 0.3F, 0); if (!cube) GlStateManager.rotate(-45, 0, 0, 1); break;
            default:
        }
        GlStateManager.scale(s, s, s);
        ri.renderItem(st, ItemCameraTransforms.TransformType.FIXED);
        GlStateManager.popMatrix();
    }

    static boolean book(ItemStack s) {
        Item i = s.getItem();
        return i == Items.BOOK || i == Items.WRITTEN_BOOK || i == Items.WRITABLE_BOOK || i == Items.ENCHANTED_BOOK
                || i.getRegistryName() != null && i.getRegistryName().getResourcePath().contains("book");
    }

    /** a row of spines: 1 book = 1 spine, a full stack fills the slot (7) */
    static void books(BufferBuilder b, float[] sp, ItemStack st, int slot) {
        int n = Math.max(1, Math.min(7, (int) Math.ceil(7 * Math.sqrt(st.getCount() / 64.0))));
        Item i = st.getItem();
        float x0 = sp[0] - 3.2F, y0 = sp[1], z0 = sp[2] - 3F, z1 = sp[2] + 3F;
        for (int k = 0; k < n; k++) {
            int h = (k * 7 + slot * 3) % 4;
            int c = i == Items.ENCHANTED_BOOK ? (k % 2 == 0 ? 0x6A3D8A : 0x8A4FB0) : i == Items.WRITTEN_BOOK ? 0x7A4A2A : SPINE[(k * 3 + slot) % SPINE.length];
            float bx = x0 + k * 0.92F, top = y0 + 4.6F + h * 0.45F;
            float r = (c >> 16 & 255) / 255F, g = (c >> 8 & 255) / 255F, bl = (c & 255) / 255F;
            box(b, bx, y0, z0 + (h % 2) * 0.3F, bx + 0.86F, top, z1, r, g, bl, 1);
            box(b, bx - 0.01F, top - 1.4F, z0 - 0.02F + (h % 2) * 0.3F, bx + 0.87F, top - 1.0F, z0 + 0.2F + (h % 2) * 0.3F, 0.85F, 0.7F, 0.3F, 1);   // gilt band
        }
    }

    static void recordSpine(BufferBuilder b, float[] sp, ItemStack st) {
        int c = SPINE[Math.floorMod(st.getItem().getRegistryName().hashCode(), SPINE.length)];
        float r = (c >> 16 & 255) / 255F, g = (c >> 8 & 255) / 255F, bl = (c & 255) / 255F;
        box(b, sp[0] - 0.33F, sp[1], 3.4F, sp[0] + 0.33F, sp[1] + 8.6F, 14.2F, r, g, bl, 1);
        box(b, sp[0] - 0.34F, sp[1] + 6.6F, 3.35F, sp[0] + 0.34F, sp[1] + 8F, 3.6F, 0.95F, 0.93F, 0.86F, 1);    // label
    }

    // ------------------------------------------------------------------ cubbies: fabric bins
    void bins(TileDisplay te, Displays.Layout L, RenderItem ri) {
        ItemStack bin = new ItemStack(PrideFurniture.ITEMS.get("fabric_bin"));
        float cell = L.cell > 0 ? L.cell : 6.5F;
        for (int i = 0; i < L.spots.length; i++) {
            if ((te.bins & 1 << i) == 0) continue;
            float[] sp = L.spots[i];
            float u = (cell - 0.4F) * 16 / 12F;                    // the bin model is 12 px wide inside its block
            GlStateManager.pushMatrix();
            GlStateManager.translate(sp[0], sp[1] + u * 0.5F, 8.0F);
            GlStateManager.scale(u, u, 13.5F * 16 / 12F);
            ri.renderItem(bin, ItemCameraTransforms.TransformType.NONE);
            GlStateManager.popMatrix();
        }
    }

    // ------------------------------------------------------------------ record player
    float armAngle(TileDisplay te, ItemStackHandler inv, float t) {
        if (te.playStart <= 0 || inv.getStackInSlot(0).isEmpty()) return 0;
        float el = te.getWorld().getTotalWorldTime() - te.playStart + (t % 1);
        float in = Math.min(1, el / 30F);                         // swings over in 1.5 s
        float prog = Math.min(1, el / (Displays.length(inv.getStackInSlot(0)) * 20F));
        return in * (25 + 22 * prog);
    }

    /** the disc: black vinyl with grooves, a two-tone label so you can see it spin */
    void record(TileDisplay te, ItemStack st, float t) {
        boolean spin = te.playStart > 0;
        float a = spin ? t * 12F : 0;                             // ~33 rpm
        int c = SPINE[Math.floorMod(st.getItem().getRegistryName().hashCode(), SPINE.length)];
        float r = (c >> 16 & 255) / 255F, g = (c >> 8 & 255) / 255F, bl = (c & 255) / 255F;
        GlStateManager.disableTexture2D();
        GlStateManager.disableLighting();
        GlStateManager.disableCull();
        GlStateManager.pushMatrix();
        GlStateManager.translate(7, 3.58F, 8);
        GlStateManager.rotate(a, 0, 1, 0);
        BufferBuilder b = Tessellator.getInstance().getBuffer();
        b.begin(GL11.GL_TRIANGLES, DefaultVertexFormats.POSITION_COLOR);
        ring(b, 0, 4.4F, 0, 0.06F, 0.06F, 0.07F, 0, 360);
        for (float gr : new float[] {3.6F, 2.7F}) ring(b, gr, gr + 0.12F, 0.002F, 0.2F, 0.2F, 0.22F, 0, 360);
        ring(b, 0, 1.5F, 0.004F, r, g, bl, 0, 180);
        ring(b, 0, 1.5F, 0.004F, r * 0.6F + 0.4F, g * 0.6F + 0.4F, bl * 0.6F + 0.4F, 180, 360);
        ring(b, 0, 0.18F, 0.006F, 0.85F, 0.85F, 0.88F, 0, 360);
        Tessellator.getInstance().draw();
        GlStateManager.popMatrix();
        GlStateManager.enableCull();
        GlStateManager.enableLighting();
        GlStateManager.enableTexture2D();
    }

    static void ring(BufferBuilder b, float r0, float r1, float y, float cr, float cg, float cb, float from, float to) {
        int n = 32;
        for (int i = 0; i < n; i++) {
            double a0 = Math.toRadians(from + (to - from) * i / n), a1 = Math.toRadians(from + (to - from) * (i + 1) / n);
            float c0 = (float) Math.cos(a0), s0 = (float) Math.sin(a0), c1 = (float) Math.cos(a1), s1 = (float) Math.sin(a1);
            b.pos(r1 * c0, y, r1 * s0).color(cr, cg, cb, 1).endVertex();
            b.pos(r1 * c1, y, r1 * s1).color(cr, cg, cb, 1).endVertex();
            b.pos(r0 * c1, y, r0 * s1).color(cr, cg, cb, 1).endVertex();
            if (r0 > 0) {
                b.pos(r1 * c0, y, r1 * s0).color(cr, cg, cb, 1).endVertex();
                b.pos(r0 * c1, y, r0 * s1).color(cr, cg, cb, 1).endVertex();
                b.pos(r0 * c0, y, r0 * s0).color(cr, cg, cb, 1).endVertex();
            }
        }
    }

    // ------------------------------------------------------------------ grandfather clock hands (real game time)
    static void hands(BufferBuilder b, float[] c, double worldTime) {
        double tod = (worldTime + 6000) % 24000;                  // 0 = midnight
        double hours = tod / 1000.0, minutes = (tod % 1000) * 60 / 1000.0;
        hand(b, c, (float) ((hours % 12) * 30), 2.1F, 0.32F);
        hand(b, c, (float) (minutes * 6), 3.1F, 0.22F);
        box(b, c[0] - 0.3F, c[1] - 0.3F, c[2] - 0.12F, c[0] + 0.3F, c[1] + 0.3F, c[2], 0.8F, 0.65F, 0.3F, 1);
    }

    /** a hand pointing `deg` clockwise from 12 as you look at the face (the face looks toward -z) */
    static void hand(BufferBuilder b, float[] c, float deg, float len, float w) {
        double a = Math.toRadians(deg);
        float dx = (float) -Math.sin(a), dy = (float) Math.cos(a);      // +x is the viewer's left
        float px = -dy * w, py = dx * w, z = c[2] - 0.06F;
        float tx = c[0] + dx * len, ty = c[1] + dy * len, bx = c[0] - dx * 0.5F, by = c[1] - dy * 0.5F;
        b.pos(bx + px, by + py, z).color(0.08F, 0.07F, 0.07F, 1).endVertex();
        b.pos(bx - px, by - py, z).color(0.08F, 0.07F, 0.07F, 1).endVertex();
        b.pos(tx - px * 0.4F, ty - py * 0.4F, z).color(0.08F, 0.07F, 0.07F, 1).endVertex();
        b.pos(tx + px * 0.4F, ty + py * 0.4F, z).color(0.08F, 0.07F, 0.07F, 1).endVertex();
    }

    // ------------------------------------------------------------------ mannequin: an invisible armour stand wearing its armour
    void mannequin(TileDisplay te, ItemStackHandler inv, double x, double y, double z, EnumFacing f) {
        EntityArmorStand st = STANDS.get(te);
        if (st == null || st.world != te.getWorld()) {
            st = new EntityArmorStand(te.getWorld());
            st.setInvisible(true);
            STANDS.put(te, st);
        }
        EntityEquipmentSlot[] slots = {EntityEquipmentSlot.HEAD, EntityEquipmentSlot.CHEST, EntityEquipmentSlot.LEGS, EntityEquipmentSlot.FEET};
        for (int i = 0; i < 4 && i < inv.getSlots(); i++) st.setItemStackToSlot(slots[i], inv.getStackInSlot(i));
        float yaw = f.getHorizontalAngle();
        st.setPosition(te.getPos().getX() + 0.5, te.getPos().getY(), te.getPos().getZ() + 0.5);
        st.rotationYaw = st.prevRotationYaw = st.renderYawOffset = st.prevRenderYawOffset = st.rotationYawHead = st.prevRotationYawHead = yaw;
        Minecraft.getMinecraft().getRenderManager().renderEntity(st, x + 0.5, y, z + 0.5, yaw, 0, false);
    }

    // ------------------------------------------------------------------ helpers
    private static final Map<String, IBakedModel> PARTS = new java.util.HashMap<>();

    /** draws one of the extra Blockbench models (models/item/part_<name>.json) in block space */
    static void part(String name) {
        Minecraft mc = Minecraft.getMinecraft();
        IBakedModel m = PARTS.computeIfAbsent(name, n -> mc.getRenderItem().getItemModelMesher().getModelManager()
                .getModel(new ModelResourceLocation(PrideFurniture.ID + ":part_" + n, "inventory")));
        mc.getTextureManager().bindTexture(TextureMap.LOCATION_BLOCKS_TEXTURE);
        BufferBuilder b = Tessellator.getInstance().getBuffer();
        b.begin(GL11.GL_QUADS, DefaultVertexFormats.ITEM);
        for (EnumFacing side : EnumFacing.values()) for (BakedQuad q : m.getQuads(null, side, 0)) LightUtil.renderQuadColor(b, q, -1);
        for (BakedQuad q : m.getQuads(null, null, 0)) LightUtil.renderQuadColor(b, q, -1);
        Tessellator.getInstance().draw();
    }

    /** clear the part cache when models reload (F3+T) */
    static void reset() { PARTS.clear(); }

    static void box(BufferBuilder b, float x0, float y0, float z0, float x1, float y1, float z1, float r, float g, float bl, float a) {
        float[][] faces = {
            {x1, y0, z0, x0, y0, z0, x0, y1, z0, x1, y1, z0}, {x0, y0, z1, x1, y0, z1, x1, y1, z1, x0, y1, z1},
            {x0, y0, z0, x0, y0, z1, x0, y1, z1, x0, y1, z0}, {x1, y0, z1, x1, y0, z0, x1, y1, z0, x1, y1, z1},
            {x0, y1, z1, x1, y1, z1, x1, y1, z0, x0, y1, z0}, {x1, y0, z1, x0, y0, z1, x0, y0, z0, x1, y0, z0}};
        float[] shade = {0.8F, 0.8F, 0.65F, 0.65F, 1F, 0.5F};
        for (int f = 0; f < 6; f++) {
            float[] q = faces[f];
            for (int i = 0; i < 12; i += 3) b.pos(q[i], q[i + 1], q[i + 2]).color(r * shade[f], g * shade[f], bl * shade[f], a).endVertex();
        }
    }

    @Override public boolean isGlobalRenderer(TileDisplay te) { return false; }
}
