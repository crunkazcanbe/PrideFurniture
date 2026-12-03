package com.dogpound.furniture;

import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.UUID;

import net.minecraft.block.state.IBlockState;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.init.SoundEvents;
import net.minecraft.item.EnumDyeColor;
import net.minecraft.item.Item;
import net.minecraft.item.ItemArmor;
import net.minecraft.item.ItemFood;
import net.minecraft.item.ItemStack;
import net.minecraft.item.crafting.FurnaceRecipes;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.nbt.NBTTagList;
import net.minecraft.network.NetworkManager;
import net.minecraft.network.play.server.SPacketUpdateTileEntity;
import net.minecraft.tileentity.TileEntityFurnace;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.ITickable;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.fml.common.Loader;
import net.minecraftforge.items.ItemStackHandler;

/**
 * Bedroom / office / garage furniture: one inventory cut into compartments (each drawer its own storage, see
 * {@link HomeLayout}), which parts are open (drawers being looked into, doors / roll-top / lid toggled), drawer
 * labels, the mirror's tilt, the safe's combination, and the sewing table + BBQ machines.
 */
public class TileHome extends TileFurniture {
    public String[] labels = new String[0];
    public boolean toggled;                 // doors / tambour / lid held open
    public int openMask;                    // bit per part: open right now (synced)
    public int tilt;                        // standing mirror, degrees
    public boolean powered;                 // lights: last redstone state
    // safe
    public int code = -1; public UUID owner; int fails; long lockedUntil;
    public boolean hasCode;                 // client copy of code >= 0
    // machines
    public final int[] progress = new int[4];
    public int burn, burnMax;
    // client: what the renderer shows
    public float[] anim = new float[0], prevAnim = new float[0];
    public boolean showParts;
    public ItemStack[] shown = new ItemStack[0];
    private int[] viewers = new int[0];
    private int displayHash, tick;

    public HomeLayout layout() {
        Defs.Def d = def();
        return d == null ? null : HomeLayout.get(d.id);
    }

    private void fit(HomeLayout L) {
        int n = L.parts.size();
        if (viewers.length != n) { viewers = new int[n]; anim = new float[n]; prevAnim = new float[n]; }
        if (labels.length != L.comps.size()) labels = Arrays.copyOf(labels, L.comps.size());
    }

    public String label(int comp) { return comp >= 0 && comp < labels.length && labels[comp] != null ? labels[comp] : ""; }

    // ------------------------------------------------------------------ opening and closing
    /** a container on this part opened (+1) or closed (-1) */
    public void view(String part, int d) {
        HomeLayout L = layout();
        if (L == null || part == null || !L.parts.containsKey(part)) return;
        fit(L);
        int i = L.parts.get(part).index;
        int was = viewers[i];
        viewers[i] = Math.max(0, viewers[i] + d);
        if ((was > 0) != (viewers[i] > 0)) {
            boolean metal = getBlockType().getDefaultState().getMaterial() == net.minecraft.block.material.Material.IRON;
            world.playSound(null, pos, viewers[i] > 0 ? (metal ? SoundEvents.BLOCK_IRON_TRAPDOOR_OPEN : SoundEvents.BLOCK_WOODEN_TRAPDOOR_OPEN)
                    : (metal ? SoundEvents.BLOCK_IRON_TRAPDOOR_CLOSE : SoundEvents.BLOCK_WOODEN_TRAPDOOR_CLOSE), SoundCategory.BLOCKS, 0.5F, 1.3F + world.rand.nextFloat() * 0.2F);
        }
        refreshMask();
    }

    public void setToggled(boolean t) {
        if (toggled == t) return;
        toggled = t;
        world.playSound(null, pos, t ? SoundEvents.BLOCK_WOODEN_DOOR_OPEN : SoundEvents.BLOCK_WOODEN_DOOR_CLOSE, SoundCategory.BLOCKS, 0.6F, 1.1F);
        refreshMask();
        markDirty();
    }

    void refreshMask() {
        HomeLayout L = layout();
        if (L == null) return;
        fit(L);
        int m = 0;
        for (HomeLayout.Part p : L.parts.values())
            if (viewers[p.index] > 0 || "toggle".equals(p.drive) && toggled) m |= 1 << p.index;
        if (m != openMask) { openMask = m; sync(); }
    }

    public boolean isOpen(String part) {
        HomeLayout L = layout();
        HomeLayout.Part p = L == null ? null : L.parts.get(part);
        return p != null && (openMask >> p.index & 1) != 0;
    }

    // ------------------------------------------------------------------ ticking (only the subclass ticks)
    void tickHome() {
        HomeLayout L = layout();
        if (L == null) return;
        fit(L);
        if (world.isRemote) { animate(L); return; }
        tick++;
        if ("sewing".equals(L.machine)) sew();
        if ("grill".equals(L.machine)) grill();
        if (tick % 10 == 0 && hasDisplay(L)) {             // keep shown items (armour on hangers, tools, grill food) in sync
            int h = 1;
            for (int s : displaySlots(L)) { ItemStack st = inv().getStackInSlot(s); h = h * 31 + (st.isEmpty() ? 0 : Item.getIdFromItem(st.getItem()) * 97 + st.getMetadata() + (st.hasTagCompound() ? st.getTagCompound().hashCode() : 0)); }
            if (h != displayHash) { displayHash = h; sync(); }
        }
    }

    private void animate(HomeLayout L) {
        boolean any = false;
        for (HomeLayout.Part p : L.parts.values()) {
            int i = p.index;
            prevAnim[i] = anim[i];
            float target = "tilt".equals(p.drive) ? 1 : (openMask >> i & 1);
            anim[i] += Math.max(-0.16F, Math.min(0.16F, target - anim[i]));
            any |= anim[i] > 0.001F || target > 0;
        }
        if (any != showParts) { showParts = any; world.markBlockRangeForRenderUpdate(pos, pos); }
    }

    static boolean hasDisplay(HomeLayout L) {
        if (L.grillSpots != null) return true;
        for (HomeLayout.Comp c : L.comps) if (c.show != null) return true;
        return false;
    }

    static int[] displaySlots(HomeLayout L) {
        if (L.grillSpots != null) return new int[] {0, 1, 2, 3, 4, 5, 6, 7};
        int n = 0;
        for (HomeLayout.Comp c : L.comps) if (c.show != null) n += c.slots;
        int[] r = new int[n]; int k = 0;
        for (HomeLayout.Comp c : L.comps) if (c.show != null) for (int i = 0; i < c.slots; i++) r[k++] = c.first + i;
        return r;
    }

    // ------------------------------------------------------------------ sewing table: dye / repair leather armour
    public static boolean leather(ItemStack s) { return s.getItem() instanceof ItemArmor && ((ItemArmor) s.getItem()).getArmorMaterial() == ItemArmor.ArmorMaterial.LEATHER; }

    public static ItemStack sewResult(ItemStack in, ItemStack mat) {
        if (!leather(in) || mat.isEmpty()) return ItemStack.EMPTY;
        ItemArmor a = (ItemArmor) in.getItem();
        ItemStack out = in.copy(); out.setCount(1);
        if (mat.getItem() == Items.DYE) {
            int c = EnumDyeColor.byDyeDamage(mat.getMetadata()).getColorValue();
            if (a.hasColor(in)) {                       // mix with the colour it already has, like the crafting grid does
                int o = a.getColor(in);
                c = ((o >> 16 & 255) + (c >> 16 & 255)) / 2 << 16 | ((o >> 8 & 255) + (c >> 8 & 255)) / 2 << 8 | ((o & 255) + (c & 255)) / 2;
            }
            a.setColor(out, c);
            return out;
        }
        boolean string = mat.getItem() == Items.STRING, wool = mat.getItem() == Item.getItemFromBlock(Blocks.WOOL);
        if ((string || wool) && in.isItemDamaged()) {
            out.setItemDamage(Math.max(0, in.getItemDamage() - in.getMaxDamage() * (wool ? 50 : 25) / 100));
            return out;
        }
        return ItemStack.EMPTY;
    }

    public static final int SEW_TIME = 80, GRILL_TIME = 140;

    private void sew() {
        ItemStackHandler inv = inv();
        ItemStack out = sewResult(inv.getStackInSlot(0), inv.getStackInSlot(1));
        if (out.isEmpty() || !inv.getStackInSlot(2).isEmpty()) { progress[0] = 0; return; }
        if (++progress[0] % 8 == 0) world.playSound(null, pos, SoundEvents.BLOCK_NOTE_HAT, SoundCategory.BLOCKS, 0.25F, 1.8F + world.rand.nextFloat() * 0.2F);
        if (progress[0] < SEW_TIME) return;
        progress[0] = 0;
        inv.extractItem(0, 1, false);
        inv.extractItem(1, 1, false);
        inv.setStackInSlot(2, out);
        world.playSound(null, pos, SoundEvents.ENTITY_ITEM_PICKUP, SoundCategory.BLOCKS, 0.6F, 1.6F);
    }

    // ------------------------------------------------------------------ BBQ grill: 4 lanes on charcoal / coal
    public static ItemStack grillResult(ItemStack in) {
        if (in.isEmpty()) return ItemStack.EMPTY;
        ItemStack r = FurnaceRecipes.instance().getSmeltingResult(in);
        return !r.isEmpty() && r.getItem() instanceof ItemFood ? r.copy() : ItemStack.EMPTY;
    }

    private void grill() {
        ItemStackHandler inv = inv();
        boolean want = false;
        for (int l = 0; l < 4; l++) {
            ItemStack r = grillResult(inv.getStackInSlot(l));
            if (!r.isEmpty() && inv.insertItem(4 + l, r, true).isEmpty()) want = true;
        }
        if (burn <= 0 && want) {
            ItemStack fuel = inv.getStackInSlot(8);
            int t = TileEntityFurnace.getItemBurnTime(fuel);
            if (t > 0) {
                burn = burnMax = t;
                ItemStack cont = fuel.getItem().getContainerItem(fuel);
                inv.extractItem(8, 1, false);
                if (!cont.isEmpty() && inv.getStackInSlot(8).isEmpty()) inv.setStackInSlot(8, cont);
                world.playSound(null, pos, SoundEvents.ITEM_FIRECHARGE_USE, SoundCategory.BLOCKS, 0.4F, 1.4F);
            }
        }
        boolean lit = burn > 0;
        if (lit) {
            burn--;
            for (int l = 0; l < 4; l++) {
                ItemStack r = grillResult(inv.getStackInSlot(l));
                if (r.isEmpty() || !inv.insertItem(4 + l, r, true).isEmpty()) { progress[l] = 0; continue; }
                if (++progress[l] < GRILL_TIME) continue;
                progress[l] = 0;
                inv.extractItem(l, 1, false);
                inv.insertItem(4 + l, r, false);
                world.playSound(null, pos, SoundEvents.BLOCK_FIRE_EXTINGUISH, SoundCategory.BLOCKS, 0.3F, 1.8F);
            }
            if (tick % 40 == 0) PrideAirHook.smoke(world, pos.up());
            if (tick % 30 == 0) world.playSound(null, pos, SoundEvents.BLOCK_FIRE_AMBIENT, SoundCategory.BLOCKS, 0.5F, 1.2F);
        } else Arrays.fill(progress, 0);
        IBlockState s = world.getBlockState(pos);
        if (s.getBlock() instanceof BlockFurniture && s.getValue(BlockFurniture.ON) != lit) world.setBlockState(pos, s.withProperty(BlockFurniture.ON, lit), 3);
    }

    /** Pride Air (optional): a little barbecue smoke into the room / outside air. Reflection only, never a hard dependency. */
    static final class PrideAirHook {
        private static Boolean ok;
        private static Object provider; private static Method emit, heat; private static Object[] pol;

        static void smoke(World w, BlockPos p) {
            if (ok == null) {
                ok = false;
                if (Loader.isModLoaded("prideair")) try {
                    Class<?> api = Class.forName("com.dogpound.prideair.api.PrideAirAPI");
                    Class<?> pc = Class.forName("com.dogpound.prideair.api.Pollutant");
                    Class<?> prov = Class.forName("com.dogpound.prideair.api.IAirProvider");
                    emit = prov.getMethod("emit", World.class, BlockPos.class, pc, double.class);
                    heat = prov.getMethod("emitHeat", World.class, BlockPos.class, double.class);
                    pol = new Object[] {pc.getField("SMOKE").get(null), pc.getField("PM25").get(null), pc.getField("CO").get(null), pc.getField("CO2").get(null)};
                    provider = api.getMethod("air").invoke(null);
                    ok = true;
                } catch (Throwable t) { PrideFurniture.LOG.warn("Pride Air is loaded but its API didn't match; BBQ smoke stays local ({})", t.toString()); }
            }
            if (!ok) return;
            try {
                provider = Class.forName("com.dogpound.prideair.api.PrideAirAPI").getMethod("air").invoke(null);   // core may install late
                double[] g = {0.35, 0.06, 0.04, 5.0};                                                         // grams per 2 s of grilling
                for (int i = 0; i < pol.length; i++) emit.invoke(provider, w, p, pol[i], g[i]);
                heat.invoke(provider, w, p, 3500.0);
            } catch (Throwable t) { ok = false; }
        }
    }

    // ------------------------------------------------------------------ safe
    public boolean isSafe() { HomeLayout L = layout(); return L != null && "safe".equals(L.machine); }

    // hoppers can't reach into a safe
    @Override public boolean hasCapability(Capability<?> cap, EnumFacing f) {
        if (cap == net.minecraftforge.items.CapabilityItemHandler.ITEM_HANDLER_CAPABILITY && isSafe()) return false;
        return super.hasCapability(cap, f);
    }
    @Override public <T> T getCapability(Capability<T> cap, EnumFacing f) {
        if (cap == net.minecraftforge.items.CapabilityItemHandler.ITEM_HANDLER_CAPABILITY && isSafe()) return null;
        return super.getCapability(cap, f);
    }

    // ------------------------------------------------------------------ save / sync
    @Override public void readFromNBT(NBTTagCompound t) {
        super.readFromNBT(t);
        readCommon(t);
        code = t.hasKey("code") ? t.getInteger("code") : -1;
        owner = t.hasUniqueId("owner") ? t.getUniqueId("owner") : null;
        burn = t.getInteger("burn"); burnMax = t.getInteger("burnMax");
        int[] p = t.getIntArray("progress");
        System.arraycopy(p, 0, progress, 0, Math.min(p.length, progress.length));
    }

    @Override public NBTTagCompound writeToNBT(NBTTagCompound t) {
        super.writeToNBT(t);
        writeCommon(t);
        t.setInteger("code", code);
        if (owner != null) t.setUniqueId("owner", owner);
        t.setInteger("burn", burn); t.setInteger("burnMax", burnMax);
        t.setIntArray("progress", progress);
        return t;
    }

    private void writeCommon(NBTTagCompound t) {
        t.setBoolean("toggled", toggled);
        t.setInteger("tilt", tilt);
        t.setBoolean("powered", powered);
        NBTTagList l = new NBTTagList();
        for (String s : labels) l.appendTag(new net.minecraft.nbt.NBTTagString(s == null ? "" : s));
        t.setTag("labels", l);
    }

    private void readCommon(NBTTagCompound t) {
        toggled = t.getBoolean("toggled");
        tilt = t.getInteger("tilt");
        powered = t.getBoolean("powered");
        NBTTagList l = t.getTagList("labels", 8);
        labels = new String[l.tagCount()];
        for (int i = 0; i < labels.length; i++) { String s = l.getStringTagAt(i); labels[i] = s.isEmpty() ? null : s; }
    }

    @Override public NBTTagCompound getUpdateTag() {
        NBTTagCompound t = super.getUpdateTag();
        writeCommon(t);
        t.setInteger("mask", openMask);
        t.setBoolean("hasCode", code >= 0);
        HomeLayout L = layout();
        if (L != null && hasDisplay(L)) {
            NBTTagList l = new NBTTagList();
            for (int s : displaySlots(L)) l.appendTag(inv().getStackInSlot(s).writeToNBT(new NBTTagCompound()));
            t.setTag("shown", l);
        }
        return t;
    }

    @Override public SPacketUpdateTileEntity getUpdatePacket() { return new SPacketUpdateTileEntity(pos, 0, getUpdateTag()); }

    @Override public void onDataPacket(NetworkManager net, SPacketUpdateTileEntity pkt) { handleUpdateTag(pkt.getNbtCompound()); world.markBlockRangeForRenderUpdate(pos, pos); }

    @Override public void handleUpdateTag(NBTTagCompound t) {
        super.handleUpdateTag(t);
        readCommon(t);
        openMask = t.getInteger("mask");
        hasCode = t.getBoolean("hasCode");
        NBTTagList l = t.getTagList("shown", 10);
        shown = new ItemStack[l.tagCount()];
        for (int i = 0; i < shown.length; i++) shown[i] = new ItemStack(l.getCompoundTagAt(i));
    }

    @Override public net.minecraft.util.math.AxisAlignedBB getRenderBoundingBox() { return new net.minecraft.util.math.AxisAlignedBB(pos.add(-2, -1, -2), pos.add(3, 3, 3)); }

    /** the ticking flavour: anything that moves, shows items or runs a machine */
    public static class Ticking extends TileHome implements ITickable {
        @Override public void update() { tickHome(); }
    }
}
