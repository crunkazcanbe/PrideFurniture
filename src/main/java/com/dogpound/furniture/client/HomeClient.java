package com.dogpound.furniture.client;

import java.util.Map;

import com.dogpound.furniture.BlockFiller;
import com.dogpound.furniture.BlockHome;
import com.dogpound.furniture.ContainerHome;
import com.dogpound.furniture.ContainerVise;
import com.dogpound.furniture.HomeLayout;
import com.dogpound.furniture.PrideFurniture;
import com.dogpound.furniture.TileHome;
import net.minecraft.block.Block;
import net.minecraft.block.state.IBlockState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.vertex.DefaultVertexFormats;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.ResourceLocation;
import net.minecraft.util.math.BlockPos;
import net.minecraftforge.client.event.ModelBakeEvent;
import net.minecraftforge.client.event.ModelRegistryEvent;
import net.minecraftforge.client.event.RenderPlayerEvent;
import net.minecraftforge.client.model.IModel;
import net.minecraftforge.client.model.ModelLoader;
import net.minecraftforge.client.model.ModelLoaderRegistry;
import net.minecraftforge.fml.client.registry.ClientRegistry;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.relauncher.Side;

/** Client wiring for the bedroom / office / garage furniture: part models, renderer, menus, lying in our beds. */
@Mod.EventBusSubscriber(value = Side.CLIENT, modid = PrideFurniture.ID)
public final class HomeClient {
    private HomeClient() {}

    @SubscribeEvent
    public static void models(ModelRegistryEvent e) {
        ClientRegistry.bindTileEntitySpecialRenderer(TileHome.Ticking.class, new HomeRenderer());
    }

    /** every moving part (one drawer, a door, a lid…) baked on its own so the renderer can move it */
    @SubscribeEvent
    public static void bake(ModelBakeEvent e) {
        HomeRenderer.PARTS.clear();
        for (Map.Entry<String, HomeLayout> en : HomeLayout.all().entrySet())
            for (String part : en.getValue().parts.keySet()) {
                String key = en.getKey() + "__" + part;
                try {
                    IModel m = ModelLoaderRegistry.getModel(new ResourceLocation(PrideFurniture.ID, "block/" + key));
                    HomeRenderer.PARTS.put(key, m.bake(m.getDefaultState(), DefaultVertexFormats.BLOCK, ModelLoader.defaultTextureGetter()));
                } catch (Exception ex) {
                    PrideFurniture.LOG.warn("part model {} failed: {}", key, ex.toString());
                }
            }
    }

    /** lying down: our beds aren't vanilla beds, so line the sleeper up with the pillow ourselves */
    @SubscribeEvent
    public static void sleeper(RenderPlayerEvent.Pre e) {
        EntityPlayer p = e.getEntityPlayer();
        if (!p.isPlayerSleeping() || p.bedLocation == null) return;
        BlockPos b = p.bedLocation;
        IBlockState s = p.world.getBlockState(b);
        Block blk = s.getBlock();
        if (!(blk instanceof BlockFiller) && !(blk instanceof BlockHome) || !blk.isBed(s, p.world, b, p)) return;
        EnumFacing dir = blk.getBedDirection(s, p.world, b);
        p.renderOffsetX = -1.45F * dir.getFrontOffsetX();
        p.renderOffsetZ = -1.45F * dir.getFrontOffsetZ();
        p.renderOffsetY = 0;
    }

    public static Object gui(int id, EntityPlayer p, TileEntity t) {
        if (!(t instanceof TileHome) || ((TileHome) t).layout() == null) return null;
        TileHome h = (TileHome) t;
        if (id == BlockHome.GUI_VISE) return new GuiVise(new ContainerVise(p.inventory, h));
        if (id == BlockHome.GUI_MACHINE) return new GuiHome(new ContainerHome(p.inventory, h, -1));
        int k = id - BlockHome.GUI_COMP;
        return k >= 0 && k < h.layout().comps.size() ? new GuiHome(new ContainerHome(p.inventory, h, k)) : null;
    }

    public static void openSafe(BlockPos pos, boolean hasCode) {
        Minecraft.getMinecraft().displayGuiScreen(new GuiSafeLock(pos, !hasCode, false));
    }
}
