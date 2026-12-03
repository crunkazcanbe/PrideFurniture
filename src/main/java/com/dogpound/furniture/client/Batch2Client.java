package com.dogpound.furniture.client;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

import com.dogpound.furniture.PrideFurniture;
import com.dogpound.furniture.TileDisplay;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.ModelBakery;
import net.minecraft.item.Item;
import net.minecraft.util.ResourceLocation;
import net.minecraft.util.math.BlockPos;
import net.minecraftforge.client.event.ModelBakeEvent;
import net.minecraftforge.client.event.ModelRegistryEvent;
import net.minecraftforge.fml.client.registry.ClientRegistry;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.relauncher.Side;

/** Batch 2 A+B client bits: the display renderer, the extra part models it draws, the piano screen. */
@Mod.EventBusSubscriber(value = Side.CLIENT, modid = PrideFurniture.ID)
public final class Batch2Client {
    private Batch2Client() {}

    @SubscribeEvent
    public static void models(ModelRegistryEvent e) {
        DisplayRenderer r = new DisplayRenderer();
        ClientRegistry.bindTileEntitySpecialRenderer(TileDisplay.class, r);
        ClientRegistry.bindTileEntitySpecialRenderer(TileDisplay.Ticking.class, new DisplayRenderer() {});
        ClientRegistry.bindTileEntitySpecialRenderer(com.dogpound.furniture.TileDeco.class, new DecoRenderer());   // batch 3
        // part models get baked by registering them as extra variants of the key item (models/item/part_<name>.json)
        Item key = PrideFurniture.ITEMS.get("furniture_key");
        if (key == null) return;
        List<ResourceLocation> names = new ArrayList<>();
        names.add(key.getRegistryName());
        try (BufferedReader in = new BufferedReader(new InputStreamReader(PrideFurniture.class.getResourceAsStream("/assets/pridefurniture/parts.txt"), StandardCharsets.UTF_8))) {
            for (String l; (l = in.readLine()) != null; ) if (!l.trim().isEmpty()) names.add(new ResourceLocation(PrideFurniture.ID, "part_" + l.trim()));
        } catch (Exception ex) { PrideFurniture.LOG.error("parts.txt", ex); }
        ModelBakery.registerItemVariants(key, names.toArray(new ResourceLocation[0]));
    }

    @SubscribeEvent public static void baked(ModelBakeEvent e) { DisplayRenderer.reset(); }

    public static void piano(BlockPos pos, String id) { Minecraft.getMinecraft().displayGuiScreen(new GuiPiano(pos, id)); }
}
