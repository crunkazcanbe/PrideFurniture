package com.dogpound.furniture;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.Map;
import java.util.function.IntPredicate;

import com.dogpound.furniture.Defs.Def;
import com.dogpound.furniture.Defs.Kind;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.block.state.IBlockState;
import net.minecraft.enchantment.EnchantmentHelper;
import net.minecraft.entity.EntityLiving;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.init.SoundEvents;
import net.minecraft.inventory.EntityEquipmentSlot;
import net.minecraft.inventory.InventoryHelper;
import net.minecraft.item.Item;
import net.minecraft.item.ItemArmor;
import net.minecraft.item.ItemRecord;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.EnumHand;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvent;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.world.IBlockAccess;
import net.minecraft.world.World;
import net.minecraftforge.items.ItemStackHandler;
import net.minecraftforge.oredict.OreDictionary;

/**
 * Batch 2 A+B (shelves, display, living room, dining): where each piece shows its items (assets/pridefurniture/displays.json,
 * written by tools/batch2a.py) and what a right-click does. All positions are pixels of the north-facing model.
 */
public final class Displays {
    private Displays() {}

    public static final EnumSet<Kind> MINE = EnumSet.of(Kind.SHELF, Kind.CASE, Kind.CUBBY, Kind.LIBRARY, Kind.RECORDS, Kind.TURNTABLE,
            Kind.MANNEQUIN, Kind.PLANTER, Kind.TABLE, Kind.HUTCH, Kind.SIDEBOARD, Kind.RECLINER, Kind.ROCKER, Kind.GRANDFATHER, Kind.PIANO, Kind.HALLTREE);
    static final EnumSet<Kind> TICKING = EnumSet.of(Kind.PLANTER, Kind.TURNTABLE, Kind.GRANDFATHER, Kind.ROCKER);
    /** piano voices: note-block sounds */
    public static final SoundEvent[] VOICES = {SoundEvents.BLOCK_NOTE_HARP, SoundEvents.BLOCK_NOTE_BELL, SoundEvents.BLOCK_NOTE_CHIME,
            SoundEvents.BLOCK_NOTE_FLUTE, SoundEvents.BLOCK_NOTE_GUITAR, SoundEvents.BLOCK_NOTE_BASS, SoundEvents.BLOCK_NOTE_XYLOPHONE,
            SoundEvents.BLOCK_NOTE_PLING, SoundEvents.BLOCK_NOTE_BASEDRUM, SoundEvents.BLOCK_NOTE_SNARE, SoundEvents.BLOCK_NOTE_HAT};
    public static final int GUI_SPOTS = 299, GUI_SECTION = 300;   // (100-199 belong to batch 2 C+D)

    // ------------------------------------------------------------------ layout table
    public static final class Layout {
        public float[][] spots, spotsOn, lights;
        public int[][] sec;               // first slot, size
        public String[] secName;
        public float[][] zone;            // x0 y0 z0 x1 y1 z1 or null
        public int[] leaf = new int[0];
        public float cell;
        public float[] clock;
        public float[][] spots(boolean on) { return on && spotsOn != null ? spotsOn : spots; }
    }

    private static Map<String, Layout> all;
    private static final Layout EMPTY = new Layout();
    static { EMPTY.spots = new float[0][]; EMPTY.sec = new int[0][]; EMPTY.secName = new String[0]; EMPTY.zone = new float[0][]; }

    public static Layout layout(String id) {
        if (all == null) load();
        Layout l = all.get(id);
        return l == null ? EMPTY : l;
    }

    private static float[][] arr(JsonElement e) {
        if (e == null || !e.isJsonArray()) return null;
        JsonArray a = e.getAsJsonArray();
        float[][] out = new float[a.size()][];
        for (int i = 0; i < a.size(); i++) {
            JsonArray r = a.get(i).getAsJsonArray();
            out[i] = new float[r.size()];
            for (int j = 0; j < r.size(); j++) out[i][j] = r.get(j).getAsFloat();
        }
        return out;
    }

    private static synchronized void load() {
        if (all != null) return;
        Map<String, Layout> m = new HashMap<>();
        try (Reader r = new InputStreamReader(PrideFurniture.class.getResourceAsStream("/assets/pridefurniture/displays.json"), StandardCharsets.UTF_8)) {
            for (Map.Entry<String, JsonElement> e : new JsonParser().parse(r).getAsJsonObject().entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                Layout l = new Layout();
                l.spots = arr(o.get("spots"));
                l.spotsOn = arr(o.get("spotsOn"));
                l.lights = arr(o.get("lights"));
                JsonArray sec = o.getAsJsonArray("sec");
                l.sec = new int[sec.size()][];
                l.secName = new String[sec.size()];
                l.zone = new float[sec.size()][];
                for (int i = 0; i < sec.size(); i++) {
                    JsonArray s = sec.get(i).getAsJsonArray();
                    l.sec[i] = new int[] {s.get(0).getAsInt(), s.get(1).getAsInt()};
                    l.secName[i] = s.get(2).getAsString();
                    if (s.size() > 3 && s.get(3).isJsonArray()) {
                        JsonArray z = s.get(3).getAsJsonArray();
                        l.zone[i] = new float[6];
                        for (int k = 0; k < 6; k++) l.zone[i][k] = z.get(k).getAsFloat();
                    }
                }
                if (o.has("leaf")) { JsonArray a = o.getAsJsonArray("leaf"); l.leaf = new int[a.size()]; for (int i = 0; i < a.size(); i++) l.leaf[i] = a.get(i).getAsInt(); }
                if (o.has("cell")) l.cell = o.get("cell").getAsFloat();
                if (o.has("clock")) { JsonArray a = o.getAsJsonArray("clock"); l.clock = new float[a.size()]; for (int i = 0; i < a.size(); i++) l.clock[i] = a.get(i).getAsFloat(); }
                m.put(e.getKey(), l);
            }
        } catch (Exception ex) {
            PrideFurniture.LOG.error("displays.json failed to load", ex);
        }
        all = m;
    }

    // ------------------------------------------------------------------ hooks called from BlockFurniture / BlockFiller
    public static boolean handles(Def d) { return MINE.contains(d.kind) || d.id.startsWith("loveseat_"); }

    /** everything in this batch is wood (or fabric over wood) except the metal carts, lights and the record player */
    public static boolean wood(Def d) {
        return (MINE.contains(d.kind) || d.id.startsWith("chair_") || d.id.startsWith("loveseat_") || d.id.startsWith("sectional_")
                || d.id.startsWith("piano_bench") || d.id.startsWith("dining_")) && d.kind != Kind.TURNTABLE;
    }

    public static TileEntity newTile(Def d) { return TICKING.contains(d.kind) ? new TileDisplay.Ticking() : new TileDisplay(); }

    public static boolean isLadder(IBlockAccess w, BlockPos pos) {
        TileEntity t = w.getTileEntity(pos);
        return t instanceof TileDisplay && ((TileDisplay) t).ladder;
    }

    /** a locked case can't be broken (or blown up) by anyone without its key */
    public static boolean lockedFor(IBlockAccess w, BlockPos pos, EntityPlayer p) {
        TileEntity t = w.getTileEntity(pos);
        if (!(t instanceof TileDisplay) || !((TileDisplay) t).locked) return false;
        return p == null || !p.capabilities.isCreativeMode && !hasKey(p, ((TileDisplay) t).lockId);
    }

    /** before the block's inventory is dropped: bins become items again (their contents drop with the rest), music stops */
    public static void broken(World w, BlockPos pos, TileEntity te, Def def) {
        if (!(te instanceof TileDisplay)) return;
        TileDisplay t = (TileDisplay) te;
        for (int i = 0; i < 16; i++)
            if ((t.bins & 1 << i) != 0) InventoryHelper.spawnItemStack(w, pos.getX(), pos.getY(), pos.getZ(), new ItemStack(PrideFurniture.ITEMS.get("fabric_bin")));
        if (def.kind == Kind.TURNTABLE) w.playEvent(1010, pos, 0);   // (t.def() is null here: the block is already air)
    }

    // ------------------------------------------------------------------ geometry
    /** the hit point in north-facing model pixels (fillers pass hits relative to the main block, so x can go past 16) */
    static float[] model(EnumFacing f, float hx, float hy, float hz) {
        float mx, mz;
        switch (f) {
            case EAST: mx = hz; mz = 1 - hx; break;
            case SOUTH: mx = 1 - hx; mz = 1 - hz; break;
            case WEST: mx = 1 - hz; mz = hx; break;
            default: mx = hx; mz = hz;
        }
        return new float[] {mx * 16, hy * 16, mz * 16};
    }

    /** where an item on this spot is, roughly (for picking the spot you clicked) */
    static float[] centre(float[] s) {
        float y = s[1];
        switch ((int) s[4]) {
            case 0: y += s[3] * 0.4F; break;
            case 2: y -= s[3] * 0.45F; break;
            case 5: y += s[3] * 0.3F; break;
            case 6: case 7: y += 4; break;
            default: break;
        }
        return new float[] {s[0], y, s[2]};
    }

    static int nearest(float[][] spots, float[] m, EnumFacing side, IntPredicate ok) {
        float wy = side == EnumFacing.UP || side == EnumFacing.DOWN ? 0.2F : 1, wz = side == EnumFacing.UP || side == EnumFacing.DOWN ? 1 : 0.15F;
        int best = -1;
        float bd = Float.MAX_VALUE;
        for (int i = 0; i < spots.length; i++) {
            if (!ok.test(i)) continue;
            float[] c = centre(spots[i]);
            float dx = c[0] - m[0], dy = c[1] - m[1], dz = c[2] - m[2], d = dx * dx + dy * dy * wy + dz * dz * wz;
            if (d < bd) { bd = d; best = i; }
        }
        return best;
    }

    // ------------------------------------------------------------------ right-click
    public static boolean use(BlockFurniture b, World w, BlockPos pos, IBlockState s, EntityPlayer p, EnumHand hand, EnumFacing side, float hx, float hy, float hz) {
        if (hand != EnumHand.MAIN_HAND) return false;
        Def def = b.def;
        if (w.isRemote) {
            if (def.kind == Kind.PIANO && !p.isSneaking()) com.dogpound.furniture.client.Batch2Client.piano(pos, def.id);
            return true;
        }
        TileEntity te = w.getTileEntity(pos);
        if (def.id.startsWith("loveseat_")) {                     // either cushion: sit where you clicked
            float[] m = model(s.getValue(BlockFurniture.FACING), hx, hy, hz);
            EntitySeat.sit(w, m[0] >= 16 ? pos.offset(s.getValue(BlockFurniture.FACING).rotateY()) : pos, p, 0.42);
            return true;
        }
        if (!(te instanceof TileDisplay)) { te = newTile(def); w.setTileEntity(pos, te); }
        TileDisplay t = (TileDisplay) te;
        Layout L = layout(def.id);
        ItemStack held = p.getHeldItem(hand);
        EnumFacing f = s.getValue(BlockFurniture.FACING);
        float[] m = model(f, hx, hy, hz);
        boolean sneak = p.isSneaking(), empty = held.isEmpty(), on = s.getValue(BlockFurniture.ON);

        switch (def.kind) {
            case CASE:
                if (held.getItem() == PrideFurniture.ITEMS.get("furniture_key")) { key(w, pos, t, p, held); return true; }
                if (t.locked && !hasKey(p, t.lockId)) {
                    w.playSound(null, pos, SoundEvents.BLOCK_IRON_TRAPDOOR_CLOSE, SoundCategory.BLOCKS, 0.5F, 1.8F);
                    msg(p, "§c🔒 Locked. Only the key holder can open it.");
                    return true;
                }
                if (sneak && empty) {
                    w.setBlockState(pos, s.withProperty(BlockFurniture.ON, !on), 3);
                    w.playSound(null, pos, SoundEvents.BLOCK_STONE_BUTTON_CLICK_ON, SoundCategory.BLOCKS, 0.4F, on ? 0.7F : 1.6F);
                    msg(p, on ? "§7LED lights off." : "§eLED lights on. ✨");
                    return true;
                }
                if (zoned(w, pos, p, L, m)) return true;
                return placeOrTake(w, pos, t, L, false, p, held, m, side, sneak);
            case SHELF: case PLANTER: case RECORDS:
                if (sneak && empty) { gui(w, pos, p, GUI_SPOTS); return true; }
                if (def.kind == Kind.RECORDS && !empty && !(held.getItem() instanceof ItemRecord)) { msg(p, "§7Only music discs go in here."); return true; }
                return placeOrTake(w, pos, t, L, false, p, held, m, side, sneak);
            case TABLE:
                if (def.has('W')) {                                // the extendable table's leaf (planks on its side, not the top)
                    if (!on && side != EnumFacing.UP && isPlanks(held)) {
                        if (!p.capabilities.isCreativeMode) held.shrink(1);
                        w.setBlockState(pos, s.withProperty(BlockFurniture.ON, true), 3);
                        w.playSound(null, pos, SoundEvents.BLOCK_WOOD_PLACE, SoundCategory.BLOCKS, 0.9F, 0.8F);
                        msg(p, "§eYou pull the table apart and drop the leaf in. Room for two more!");
                        return true;
                    }
                    if (on && sneak && empty) {
                        for (int i : L.leaf) give(p, t.inv().extractItem(i, 64, false));
                        give(p, new ItemStack(Blocks.PLANKS));
                        w.setBlockState(pos, s.withProperty(BlockFurniture.ON, false), 3);
                        w.playSound(null, pos, SoundEvents.BLOCK_WOOD_BREAK, SoundCategory.BLOCKS, 0.9F, 1.1F);
                        msg(p, "§7Leaf out, table closed.");
                        return true;
                    }
                }
                if (sneak && empty) { gui(w, pos, p, GUI_SPOTS); return true; }
                return placeOrTake(w, pos, t, L, on, p, held, m, side, sneak);
            case CUBBY: return cubby(w, pos, t, L, p, held, m, side, sneak);
            case LIBRARY:
                if (sneak && empty) { ladder(w, pos, f, t, p); return true; }
                return placeOrTake(w, pos, t, L, false, p, held, m, side, sneak);
            case TURNTABLE: return turntable(w, pos, t, p, held);
            case MANNEQUIN: return mannequin(w, pos, t, p, held, sneak);
            case HUTCH:
                if (m[1] < 15.5F && zoned(w, pos, p, L, m)) return true;
                return placeOrTake(w, pos, t, L, false, p, held, m, side, sneak);
            case SIDEBOARD:
                if (side != EnumFacing.UP && m[1] < 13F && zoned(w, pos, p, L, m)) return true;
                return placeOrTake(w, pos, t, L, false, p, held, m, side, sneak);
            case HALLTREE:
                if (m[1] < 9.5F) {
                    if (sneak) gui(w, pos, p, GUI_SECTION);
                    else EntitySeat.sit(w, pos, p, 0.5);
                    return true;
                }
                if (m[1] >= 20 && (!empty || nearest(L.spots, m, side, i -> !t.inv().getStackInSlot(i).isEmpty()) >= 0))
                    return placeOrTake(w, pos, t, L, false, p, held, m, side, sneak);
                Needs n = Needs.of(p);
                msg(p, n == null || n.hygiene > 60 ? "§dLooking good, gorgeous. 💅" : n.hygiene > 25 ? "§eCould use a shower soon…" : "§cYikes. Shower. Now. 🚿");
                return true;
            case GRANDFATHER:
                if (sneak && empty) {
                    t.chimes = !t.chimes;
                    if (t.chimes) t.chime(0);                       // a little taste of the Westminster quarters
                    t.sync();
                    msg(p, t.chimes ? "§eChimes on: it rings on the hour. 🔔" : "§7Chimes off (it still keeps time).");
                    return true;
                }
                msg(p, timeText(w));
                w.playSound(null, pos, SoundEvents.BLOCK_WOODEN_DOOR_OPEN, SoundCategory.BLOCKS, 0.5F, 1.4F);
                gui(w, pos, p, GUI_SECTION);
                return true;
            case RECLINER:
                if (p.getRidingEntity() instanceof EntitySeat && ((EntitySeat) p.getRidingEntity()).seatPos().equals(pos)) {
                    w.setBlockState(pos, s.withProperty(BlockFurniture.ON, !on), 3);
                    w.playSound(null, pos, SoundEvents.BLOCK_PISTON_CONTRACT, SoundCategory.BLOCKS, 0.3F, on ? 1.4F : 0.9F);
                    msg(p, on ? "§7You sit up." : "§dAhh… feet up. 😌");
                } else EntitySeat.sit(w, pos, p, on ? 0.38 : 0.45);
                return true;
            case ROCKER: EntitySeat.sit(w, pos, p, 0.45); return true;
            case PIANO: return true;
            default: return false;
        }
    }

    // ------------------------------------------------------------------ shelves: put one / take
    static boolean placeOrTake(World w, BlockPos pos, TileDisplay t, Layout L, boolean on, EntityPlayer p, ItemStack held, float[] m, EnumFacing side, boolean sneak) {
        ItemStackHandler inv = t.inv();
        float[][] spots = L.spots(on);
        IntPredicate active = i -> i < inv.getSlots() && t.spotActive(i, on);
        if (held.isEmpty()) {
            int i = nearest(spots, m, side, k -> active.test(k) && !inv.getStackInSlot(k).isEmpty());
            if (i < 0) return false;
            give(p, inv.extractItem(i, 64, false));
            t.grow[Math.min(i, t.grow.length - 1)] = 0;
            w.playSound(null, pos, SoundEvents.ENTITY_ITEM_PICKUP, SoundCategory.BLOCKS, 0.5F, 1.3F);
            return true;
        }
        int want = nearest(spots, m, side, active);
        int i = want >= 0 && fits(inv, want, held) ? want : nearest(spots, m, side, k -> active.test(k) && fits(inv, k, held));
        if (i < 0) { msg(p, "§7No room left on here."); return true; }
        // the first click puts one on show; clicking the same item again stocks the rest of your stack behind it
        boolean more = ItemStack.areItemsEqual(inv.getStackInSlot(i), held) && ItemStack.areItemStackTagsEqual(inv.getStackInSlot(i), held);
        ItemStack put = held.copy();
        put.setCount(more ? held.getCount() : 1);
        ItemStack rest = inv.insertItem(i, put, false);
        if (!p.capabilities.isCreativeMode) held.shrink(put.getCount() - rest.getCount());
        w.playSound(null, pos, SoundEvents.ENTITY_ITEMFRAME_ADD_ITEM, SoundCategory.BLOCKS, 0.6F, 1.1F);
        return true;
    }

    static boolean fits(ItemStackHandler inv, int i, ItemStack s) {
        ItemStack c = s.copy(); c.setCount(1);
        return inv.insertItem(i, c, true).isEmpty();
    }

    /** drawers / doors: open the section whose zone you clicked */
    static boolean zoned(World w, BlockPos pos, EntityPlayer p, Layout L, float[] m) {
        for (int i = 0; i < L.zone.length; i++) {
            float[] z = L.zone[i];
            if (z != null && m[0] >= z[0] && m[0] <= z[3] && m[1] >= z[1] && m[1] <= z[4]) {
                w.playSound(null, pos, SoundEvents.BLOCK_WOODEN_TRAPDOOR_OPEN, SoundCategory.BLOCKS, 0.5F, 1.3F);
                gui(w, pos, p, GUI_SECTION + i);
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ cube storage
    static boolean cubby(World w, BlockPos pos, TileDisplay t, Layout L, EntityPlayer p, ItemStack held, float[] m, EnumFacing side, boolean sneak) {
        int c = nearest(L.spots, m, EnumFacing.NORTH, i -> true);
        if (c < 0) return false;
        Item bin = PrideFurniture.ITEMS.get("fabric_bin");
        ItemStackHandler inv = t.inv();
        int first = L.sec[c][0], size = L.sec[c][1];
        boolean has = (t.bins & 1 << c) != 0;
        if (!has && held.getItem() == bin) {
            if (!inv.getStackInSlot(c).isEmpty()) give(p, inv.extractItem(c, 64, false));
            NBTTagCompound tag = held.getTagCompound();
            if (tag != null && tag.hasKey("bin")) {
                ItemStackHandler from = new ItemStackHandler(size);
                from.deserializeNBT(tag.getCompoundTag("bin"));
                for (int i = 0; i < size && i < from.getSlots(); i++) inv.setStackInSlot(first + i, from.getStackInSlot(i));
            }
            if (!p.capabilities.isCreativeMode) held.shrink(1);
            t.bins |= 1 << c;
            t.sync();
            w.playSound(null, pos, SoundEvents.BLOCK_CLOTH_PLACE, SoundCategory.BLOCKS, 0.8F, 1.0F);
            return true;
        }
        if (has && sneak && held.isEmpty()) {                     // pull the bin out, contents and all
            ItemStackHandler box = new ItemStackHandler(size);
            int n = 0;
            for (int i = 0; i < size; i++) { ItemStack s = inv.getStackInSlot(first + i); if (!s.isEmpty()) n++; box.setStackInSlot(i, s); inv.setStackInSlot(first + i, ItemStack.EMPTY); }
            ItemStack out = new ItemStack(bin);
            if (n > 0) { NBTTagCompound tag = new NBTTagCompound(); tag.setTag("bin", box.serializeNBT()); tag.setInteger("binCount", n); out.setTagCompound(tag); }
            t.bins &= ~(1 << c);
            t.sync();
            give(p, out);
            w.playSound(null, pos, SoundEvents.BLOCK_CLOTH_BREAK, SoundCategory.BLOCKS, 0.8F, 1.1F);
            return true;
        }
        if (has) {
            w.playSound(null, pos, SoundEvents.BLOCK_CLOTH_STEP, SoundCategory.BLOCKS, 0.6F, 1.2F);
            gui(w, pos, p, GUI_SECTION + c);
            return true;
        }
        if (sneak && held.isEmpty()) { gui(w, pos, p, GUI_SPOTS); return true; }
        placeOrTake(w, pos, t, L, false, p, held, centre(L.spots[c]), EnumFacing.NORTH, sneak);
        return true;
    }

    // ------------------------------------------------------------------ library ladder
    /** sections in a straight row (same height + facing) join up; the one ladder rolls to whichever you sneak-click */
    static void ladder(World w, BlockPos pos, EnumFacing f, TileDisplay t, EntityPlayer p) {
        if (t.ladder) { msg(p, "§7The ladder is already here. Climb it!"); return; }
        EnumFacing r = f.rotateY();
        for (int dir : new int[] {1, -1}) {
            for (int k = 1; k <= 24; k++) {
                BlockPos q = pos.offset(r, k * dir);
                IBlockState qs = w.getBlockState(q);
                if (!(qs.getBlock() instanceof BlockFurniture) || ((BlockFurniture) qs.getBlock()).def.kind != Kind.LIBRARY || qs.getValue(BlockFurniture.FACING) != f) break;
                TileEntity qt = w.getTileEntity(q);
                if (qt instanceof TileDisplay && ((TileDisplay) qt).ladder) {
                    ((TileDisplay) qt).ladder = false;
                    ((TileDisplay) qt).sync();
                    t.ladder = true;
                    t.ladderFrom = k * dir;
                    t.ladderAt = w.getTotalWorldTime();
                    t.sync();
                    w.playSound(null, pos, SoundEvents.ENTITY_MINECART_RIDING, SoundCategory.BLOCKS, 0.25F, 1.6F);
                    return;
                }
            }
        }
        t.ladder = true;                                          // no ladder in this row yet: hang one here
        t.ladderFrom = 0;
        t.sync();
        w.playSound(null, pos, SoundEvents.BLOCK_LADDER_PLACE, SoundCategory.BLOCKS, 0.8F, 1F);
        msg(p, "§eYou hook a rolling ladder onto the rail. Sneak-click another joined section to roll it there.");
    }

    // ------------------------------------------------------------------ record player
    static boolean turntable(World w, BlockPos pos, TileDisplay t, EntityPlayer p, ItemStack held) {
        ItemStackHandler inv = t.inv();
        ItemStack cur = inv.getStackInSlot(0);
        if (held.getItem() instanceof ItemRecord) {
            if (!cur.isEmpty()) give(p, inv.extractItem(0, 1, false));
            ItemStack one = held.copy(); one.setCount(1);
            inv.setStackInSlot(0, one);
            if (!p.capabilities.isCreativeMode) held.shrink(1);
            w.playEvent(null, 1010, pos, Item.getIdFromItem(one.getItem()));
            t.playStart = w.getTotalWorldTime();
            t.sync();
            msg(p, "§d♫ Now playing: §f" + ((ItemRecord) one.getItem()).getRecordNameLocal());
            return true;
        }
        if (held.isEmpty() && !cur.isEmpty()) {
            w.playEvent(1010, pos, 0);
            give(p, inv.extractItem(0, 1, false));
            t.playStart = 0;
            t.sync();
            return true;
        }
        if (cur.isEmpty()) msg(p, "§7Right-click with a music disc to play it.");
        return true;
    }

    /** seconds each vanilla disc lasts (modded discs: 3 minutes) */
    public static int length(ItemStack s) {
        String n = s.getItem().getRegistryName() == null ? "" : s.getItem().getRegistryName().toString();
        switch (n) {
            case "minecraft:record_13": return 178; case "minecraft:record_cat": return 185; case "minecraft:record_blocks": return 345;
            case "minecraft:record_chirp": return 185; case "minecraft:record_far": return 174; case "minecraft:record_mall": return 197;
            case "minecraft:record_mellohi": return 96; case "minecraft:record_stal": return 150; case "minecraft:record_strad": return 188;
            case "minecraft:record_ward": return 251; case "minecraft:record_11": return 71; case "minecraft:record_wait": return 238;
            default: return 180;
        }
    }

    // ------------------------------------------------------------------ mannequin
    static final EntityEquipmentSlot[] ARMOR = {EntityEquipmentSlot.HEAD, EntityEquipmentSlot.CHEST, EntityEquipmentSlot.LEGS, EntityEquipmentSlot.FEET};

    static boolean mannequin(World w, BlockPos pos, TileDisplay t, EntityPlayer p, ItemStack held, boolean sneak) {
        ItemStackHandler inv = t.inv();
        if (sneak && held.isEmpty()) { gui(w, pos, p, GUI_SECTION); return true; }
        if (!held.isEmpty()) {
            EntityEquipmentSlot es = EntityLiving.getSlotForItemStack(held);
            int i = es == EntityEquipmentSlot.HEAD ? 0 : es == EntityEquipmentSlot.CHEST ? 1 : es == EntityEquipmentSlot.LEGS ? 2 : es == EntityEquipmentSlot.FEET ? 3 : -1;
            if (i < 0) { msg(p, "§7Mannequins wear armour (or anything you can wear on your head)."); return true; }
            ItemStack old = inv.getStackInSlot(i);
            ItemStack one = held.copy(); one.setCount(1);
            inv.setStackInSlot(i, one);
            held.shrink(1);
            give(p, old);
        } else {                                                  // swap everything you're wearing
            for (int i = 0; i < 4; i++) {
                ItemStack mine = p.getItemStackFromSlot(ARMOR[i]);
                if (!mine.isEmpty() && EnchantmentHelper.hasBindingCurse(mine) && !p.capabilities.isCreativeMode) continue;
                ItemStack theirs = inv.getStackInSlot(i);
                inv.setStackInSlot(i, mine.copy());
                p.setItemStackToSlot(ARMOR[i], theirs.copy());
            }
            msg(p, "§dOutfit swapped. 👗");
        }
        w.playSound(null, pos, SoundEvents.ITEM_ARMOR_EQUIP_GENERIC, SoundCategory.BLOCKS, 0.8F, 1F);
        return true;
    }

    // ------------------------------------------------------------------ key locks
    public static long keyId(ItemStack s) { return s.hasTagCompound() ? s.getTagCompound().getLong("lock") : 0; }

    public static boolean hasKey(EntityPlayer p, long id) {
        if (id == 0) return true;
        Item key = PrideFurniture.ITEMS.get("furniture_key");
        for (ItemStack s : p.inventory.mainInventory) if (s.getItem() == key && keyId(s) == id) return true;
        for (ItemStack s : p.inventory.offHandInventory) if (s.getItem() == key && keyId(s) == id) return true;
        return false;
    }

    static void key(World w, BlockPos pos, TileDisplay t, EntityPlayer p, ItemStack held) {
        long k = keyId(held);
        if (k == 0) {
            if (t.lockId != 0) { msg(p, "§7This case already has its own key. Use that one."); return; }
            t.lockId = w.rand.nextLong() | 1;
            ItemStack cut = held.splitStack(1);
            NBTTagCompound tag = new NBTTagCompound();
            tag.setLong("lock", t.lockId);
            tag.setString("fits", new ItemStack(w.getBlockState(pos).getBlock()).getDisplayName() + " at " + pos.getX() + ", " + pos.getY() + ", " + pos.getZ());
            cut.setTagCompound(tag);
            give(p, cut);
            t.locked = true;
            t.sync();
            w.playSound(null, pos, SoundEvents.BLOCK_IRON_DOOR_CLOSE, SoundCategory.BLOCKS, 0.6F, 1.8F);
            msg(p, "§e🔑 Key cut and the case is locked. Only whoever carries this key can open it.");
        } else if (k == t.lockId) {
            t.locked = !t.locked;
            t.sync();
            w.playSound(null, pos, t.locked ? SoundEvents.BLOCK_IRON_DOOR_CLOSE : SoundEvents.BLOCK_IRON_DOOR_OPEN, SoundCategory.BLOCKS, 0.6F, 1.8F);
            msg(p, t.locked ? "§e🔒 Locked." : "§a🔓 Unlocked.");
        } else msg(p, "§cThis key doesn't fit.");
    }

    // ------------------------------------------------------------------ small helpers
    static boolean isPlanks(ItemStack s) {
        if (s.isEmpty()) return false;
        for (int id : OreDictionary.getOreIDs(s)) if (OreDictionary.getOreName(id).equals("plankWood")) return true;
        return false;
    }

    static String timeText(World w) {
        long time = (w.getWorldTime() + 6000) % 24000;
        int h = (int) (time / 1000), mi = (int) (time % 1000 * 60 / 1000);
        return String.format("§e🕰 %d:%02d %s §7(day %d)", h % 12 == 0 ? 12 : h % 12, mi, h < 12 ? "AM" : "PM", w.getWorldTime() / 24000 + 1);
    }

    static void gui(World w, BlockPos pos, EntityPlayer p, int id) { p.openGui(PrideFurniture.INSTANCE, id, w, pos.getX(), pos.getY(), pos.getZ()); }
    static void give(EntityPlayer p, ItemStack s) { if (!s.isEmpty() && !p.addItemStackToInventory(s)) p.dropItem(s, false); }
    static void msg(EntityPlayer p, String s) { p.sendStatusMessage(new TextComponentString(s), true); }
    static boolean isRecord(ItemStack s) { return s.getItem() instanceof ItemRecord; }
    static boolean isArmor(ItemStack s) { return s.getItem() instanceof ItemArmor || s.getItem() == Items.ELYTRA; }
}
