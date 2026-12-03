package com.dogpound.furniture;

import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraftforge.fml.common.network.IGuiHandler;

public class GuiHandler implements IGuiHandler {
    @Override public Object getServerGuiElement(int id, EntityPlayer p, World w, int x, int y, int z) {
        TileEntity t = w.getTileEntity(new BlockPos(x, y, z));
        if (id >= BlockHome.GUI_MACHINE && id < BlockHome.GUI_MACHINE + 100) return homeServer(id, p, t);
        if (id >= Displays.GUI_SPOTS && t instanceof TileDisplay) return new ContainerSection(p.inventory, (TileDisplay) t, id - Displays.GUI_SECTION);   // batch 2 A+B
        if (id == 1) return t instanceof TileTank ? new ContainerTank(p.inventory, (TileTank) t) : null;
        return t instanceof TileFurniture && ((TileFurniture) t).def() != null ? new ContainerFurniture(p.inventory, (TileFurniture) t) : null;
    }

    @Override public Object getClientGuiElement(int id, EntityPlayer p, World w, int x, int y, int z) {
        TileEntity t = w.getTileEntity(new BlockPos(x, y, z));
        if (id >= BlockHome.GUI_MACHINE && id < BlockHome.GUI_MACHINE + 100) return com.dogpound.furniture.client.HomeClient.gui(id, p, t);
        if (id >= Displays.GUI_SPOTS && t instanceof TileDisplay) return new com.dogpound.furniture.client.GuiSection(p.inventory, (TileDisplay) t, id - Displays.GUI_SECTION);
        if (id == 1) return t instanceof TileTank ? new com.dogpound.furniture.client.GuiTank(p.inventory, (TileTank) t) : null;
        return t instanceof TileFurniture && ((TileFurniture) t).def() != null ? new GuiFurniture(p.inventory, (TileFurniture) t) : null;
    }

    /** batch 2 C+D: 100 = sewing table / BBQ, 101 = workbench with vise, 110+n = compartment n (one drawer / rail / safe) */
    static Object homeServer(int id, EntityPlayer p, TileEntity t) {
        if (!(t instanceof TileHome) || ((TileHome) t).layout() == null) return null;
        TileHome h = (TileHome) t;
        if (id == BlockHome.GUI_VISE) return new ContainerVise(p.inventory, h);
        if (id == BlockHome.GUI_MACHINE) return new ContainerHome(p.inventory, h, -1);
        int k = id - BlockHome.GUI_COMP;
        return k >= 0 && k < h.layout().comps.size() ? new ContainerHome(p.inventory, h, k) : null;
    }
}
