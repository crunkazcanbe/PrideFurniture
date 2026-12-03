package com.dogpound.furniture;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.TreeMap;

import com.dogpound.furniture.Defs.Def;
import com.dogpound.furniture.Defs.Kind;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.block.Block;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.entity.item.EntityItem;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.init.MobEffects;
import net.minecraft.init.PotionTypes;
import net.minecraft.init.SoundEvents;
import net.minecraft.inventory.InventoryHelper;
import net.minecraft.item.EnumDyeColor;
import net.minecraft.item.Item;
import net.minecraft.item.ItemRecord;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.nbt.NBTTagList;
import net.minecraft.potion.PotionEffect;
import net.minecraft.potion.PotionUtils;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.EnumParticleTypes;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.SoundEvent;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.text.ITextComponent;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.world.World;
import net.minecraft.world.WorldServer;
import net.minecraftforge.items.ItemStackHandler;

import static com.dogpound.furniture.BlockFurniture.DIM;
import static com.dogpound.furniture.BlockFurniture.FACING;
import static com.dogpound.furniture.BlockFurniture.ON;

/**
 * Batch 3 — Decocraft-style deco that works (tools/batch3deco.py makes the models and table rows).
 * BLIND: ON = raised, DIM = slats tilted. FAN: ON = spinning, DIM = its light. GROWPOT: stage = ON + 2·DIM.
 */
public final class Deco {
    private Deco() {}

    public static final EnumSet<Kind> MINE = EnumSet.of(Kind.BLIND, Kind.FAN, Kind.LIGHT, Kind.RADIO, Kind.DISPENSER, Kind.VENDOR, Kind.MAILBOX,
            Kind.PLUSH, Kind.BOUNCE, Kind.GYM, Kind.BAG, Kind.GROWPOT, Kind.XTREE, Kind.PRESENT, Kind.HEAL, Kind.BOARD, Kind.DIGICLOCK, Kind.REGISTER);
    static final int[] DIMMER = {15, 11, 8, 4};
    static final int HEAL_COOLDOWN = 20 * 120;

    public static boolean startsOn(Kind k) { return k == Kind.LIGHT || k == Kind.VENDOR || k == Kind.BLIND || k == Kind.XTREE; }
    static boolean hasLight(Def d) { return d.id.startsWith("ceiling_fan"); }

    // ------------------------------------------------------------------ light + opacity
    public static int light(Def d, IBlockState s, net.minecraft.world.IBlockAccess w, BlockPos p) {
        switch (d.kind) {
            case LIGHT: {
                if (!s.getValue(ON)) return 0;
                net.minecraft.tileentity.TileEntity te = w.getTileEntity(p);
                if (te instanceof TileDeco) {
                    TileDeco t = (TileDeco) te;
                    return t.power > 0 ? t.power : DIMMER[t.level & 3];
                }
                return 15;
            }
            case FAN: return s.getValue(DIM) ? 14 : 0;
            case RADIO: return s.getValue(ON) && d.id.equals("jukebox_retro") ? 7 : 0;
            case XTREE: return s.getValue(ON) ? 10 : 0;
            case VENDOR: return s.getValue(ON) && !d.id.equals("gumball_machine") ? 8 : 0;
            case SCREEN: return 0;
            default: return 0;
        }
    }

    /** stacked blinds: which piece of the stack this is (the COUNTER property is free on blinds): alone, bottom, top, middle */
    public static BlockFurniture.Counter role(Block b, IBlockState s, net.minecraft.world.IBlockAccess w, BlockPos pos) {
        IBlockState up = w.getBlockState(pos.up()), dn = w.getBlockState(pos.down());
        EnumFacing f = s.getValue(FACING);
        boolean above = up.getBlock() == b && up.getValue(FACING) == f, below = dn.getBlock() == b && dn.getValue(FACING) == f;
        return above && below ? BlockFurniture.Counter.BUTCHER : above ? BlockFurniture.Counter.GRANITE : below ? BlockFurniture.Counter.MARBLE : BlockFurniture.Counter.NONE;
    }

    /** blinds: raised lets all light through, tilted slats some, closed none */
    public static int opacity(IBlockState s) { return s.getValue(ON) ? 0 : s.getValue(DIM) ? 4 : 15; }

    // ------------------------------------------------------------------ right-click
    public static boolean use(BlockFurniture b, World w, BlockPos pos, IBlockState s, EntityPlayer p, ItemStack held, EnumFacing side, float hy) {
        Def d = b.def;
        net.minecraft.tileentity.TileEntity te0 = w.getTileEntity(pos);
        if (!(te0 instanceof TileDeco)) { te0 = new TileDeco(); w.setTileEntity(pos, te0); }
        TileDeco t = (TileDeco) te0;
        boolean sneak = p.isSneaking(), empty = held.isEmpty();
        if (w.isRemote) return true;
        switch (d.kind) {
            case BLIND: {
                boolean on = s.getValue(ON), dim = s.getValue(DIM);
                boolean venetian = d.id.startsWith("blinds_");
                if (sneak && venetian) { if (on) { on = false; dim = true; } else dim = !dim; }
                else on = !on;
                List<BlockPos> g = group(w, pos, b, s.getValue(FACING));
                roll(w, g, b, on, dim);
                String what = d.id.startsWith("curtains") ? (on ? "Curtains open" : "Curtains drawn") : on ? "Raised" : venetian && dim ? "Lowered, slats open" : "Lowered, closed";
                msg(p, "§b" + what + (g.size() > 1 ? " §7(" + g.size() + " joined)" : ""));
                w.playSound(null, pos, d.id.startsWith("curtains") ? SoundEvents.BLOCK_CLOTH_STEP : SoundEvents.BLOCK_WOOD_BUTTON_CLICK_ON, SoundCategory.BLOCKS, 0.6F, on ? 1.3F : 0.9F);
                return true;
            }
            case FAN:
                if (sneak && hasLight(d)) w.setBlockState(pos, s.withProperty(DIM, !s.getValue(DIM)), 3);
                else { w.setBlockState(pos, s.withProperty(ON, !s.getValue(ON)), 3); msg(p, s.getValue(ON) ? "§7Fan off" : "§bFan on 🌀"); }
                w.playSound(null, pos, SoundEvents.BLOCK_LEVER_CLICK, SoundCategory.BLOCKS, 0.4F, 1.4F);
                return true;
            case LIGHT:
                if (sneak) {
                    t.level = (t.level + 1) & 3; t.power = 0;
                    w.setBlockState(pos, s.withProperty(ON, true), 3);
                    msg(p, "§eDimmer: " + (100 - t.level * 25) + "%");
                } else w.setBlockState(pos, s.withProperty(ON, !s.getValue(ON)), 3);
                t.sync(); w.checkLight(pos);
                w.playSound(null, pos, SoundEvents.BLOCK_LEVER_CLICK, SoundCategory.BLOCKS, 0.4F, sneak ? 1.6F : 1.0F);
                return true;
            case RADIO: return radio(w, pos, s, t, p, held);
            case DISPENSER:
                if (held.getItem() == Items.BUCKET) { held.shrink(1); give(p, new ItemStack(Items.WATER_BUCKET)); }
                else if (held.getItem() == Items.GLASS_BOTTLE) { held.shrink(1); give(p, PotionUtils.addPotionToItemStack(new ItemStack(Items.POTIONITEM), PotionTypes.WATER)); }
                else if (empty) {
                    p.extinguish();
                    p.removePotionEffect(MobEffects.SLOWNESS); p.removePotionEffect(MobEffects.HUNGER); p.removePotionEffect(MobEffects.NAUSEA);
                    msg(p, d.id.equals("bird_bath") ? "§bYou splash your face. The birds judge you. 🐦" : "§bAhh, nice and cold. 💧");
                    w.playSound(null, pos, SoundEvents.ENTITY_GENERIC_DRINK, SoundCategory.BLOCKS, 0.6F, 1.2F);
                    return true;
                } else return false;
                w.playSound(null, pos, SoundEvents.ITEM_BUCKET_FILL, SoundCategory.BLOCKS, 0.8F, 1.2F);
                return true;
            case VENDOR: return vend(w, pos, d, p, held);
            case MAILBOX:
                if (t.owner.isEmpty()) t.owner = p.getName();
                if (s.getValue(ON)) msg(p, "§dYou've got mail! 💌");
                w.playSound(null, pos, SoundEvents.BLOCK_IRON_TRAPDOOR_OPEN, SoundCategory.BLOCKS, 0.5F, 1.5F);
                open(w, pos, p);
                return true;
            case PLUSH: return plush(w, pos, d, t, p, sneak, empty);
            case GYM:
                if (d.id.equals("treadmill")) {
                    w.setBlockState(pos, s.withProperty(ON, !s.getValue(ON)), 3);
                    msg(p, s.getValue(ON) ? "§7Treadmill stopped." : "§aTreadmill on: walk forward to keep up! 🏃");
                    w.playSound(null, pos, SoundEvents.BLOCK_NOTE_PLING, SoundCategory.BLOCKS, 0.5F, s.getValue(ON) ? 0.8F : 1.6F);
                } else {
                    EntitySeat.sit(w, pos, p, 0.62);
                    msg(p, "§aPedal away! Stay on for a workout buff.");
                }
                return true;
            case BAG: msg(p, "§7Punch it! (left-click)"); return true;
            case GROWPOT: return growUse(w, pos, s, d, p, held);
            case XTREE:
                if (empty && !sneak) {
                    w.setBlockState(pos, s.withProperty(ON, !s.getValue(ON)), 3);
                    w.playSound(null, pos, SoundEvents.BLOCK_NOTE_CHIME, SoundCategory.BLOCKS, 0.6F, s.getValue(ON) ? 0.7F : 1.4F);
                } else open(w, pos, p);
                return true;
            case PRESENT: case REGISTER:
                if (d.kind == Kind.REGISTER) {
                    w.playSound(null, pos, SoundEvents.BLOCK_NOTE_BELL, SoundCategory.BLOCKS, 0.7F, 2F);
                    w.playSound(null, pos, SoundEvents.ENTITY_EXPERIENCE_ORB_PICKUP, SoundCategory.BLOCKS, 0.5F, 1.4F);
                } else w.playSound(null, pos, SoundEvents.BLOCK_CLOTH_PLACE, SoundCategory.BLOCKS, 0.7F, 1.4F);
                open(w, pos, p);
                return true;
            case HEAL: return heal(w, pos, d, p);
            case BOARD:
                if (held.getItem() == Items.WRITABLE_BOOK || held.getItem() == Items.WRITTEN_BOOK) {
                    t.text = firstPage(held);
                    t.sync();
                    msg(p, "§fYou copy it onto the board in chalk.");
                    w.playSound(null, pos, SoundEvents.BLOCK_GRAVEL_HIT, SoundCategory.BLOCKS, 0.4F, 1.8F);
                } else if (sneak && empty) {
                    t.text = ""; t.sync();
                    msg(p, "§7Wiped clean.");
                    w.playSound(null, pos, SoundEvents.BLOCK_CLOTH_STEP, SoundCategory.BLOCKS, 0.6F, 1.4F);
                } else msg(p, "§7Right-click with a Book & Quill to write on it.");
                return true;
            case DIGICLOCK:
                if (sneak) { t.h24 = !t.h24; t.sync(); }
                msg(p, "§c⏰ " + time(w, t.h24) + " §7(day " + (w.getWorldTime() / 24000 + 1) + ")");
                w.playSound(null, pos, SoundEvents.BLOCK_NOTE_HAT, SoundCategory.BLOCKS, 0.4F, 2F);
                return true;
            default: return false;
        }
    }

    // ------------------------------------------------------------------ blinds: joined groups roll one row at a time
    static List<BlockPos> group(World w, BlockPos start, Block b, EnumFacing f) {
        List<BlockPos> out = new ArrayList<>();
        Set<BlockPos> seen = new HashSet<>();
        ArrayDeque<BlockPos> q = new ArrayDeque<>();
        q.add(start); seen.add(start);
        EnumFacing[] dirs = {EnumFacing.UP, EnumFacing.DOWN, f.rotateY(), f.rotateYCCW()};
        while (!q.isEmpty() && out.size() < 64) {
            BlockPos at = q.poll();
            out.add(at);
            for (EnumFacing d : dirs) {
                BlockPos n = at.offset(d);
                if (seen.add(n)) {
                    IBlockState ns = w.getBlockState(n);
                    if (ns.getBlock() == b && ns.getValue(FACING) == f) q.add(n);
                }
            }
        }
        return out;
    }

    static void roll(World w, List<BlockPos> g, Block b, boolean on, boolean dim) {
        int top = Integer.MIN_VALUE, bot = Integer.MAX_VALUE;
        for (BlockPos p : g) { top = Math.max(top, p.getY()); bot = Math.min(bot, p.getY()); }
        for (BlockPos p : g) {
            int delay = (on ? p.getY() - bot : top - p.getY()) * 4;        // raising rolls up from the bottom, lowering from the top
            if (delay == 0) set(w, p, on, dim);
            else {
                net.minecraft.tileentity.TileEntity te = w.getTileEntity(p);
                if (te instanceof TileDeco) { ((TileDeco) te).pending = (on ? 1 : 0) | (dim ? 2 : 0) | 4; te.markDirty(); }
                w.scheduleUpdate(p, b, delay);
            }
        }
    }

    static void set(World w, BlockPos p, boolean on, boolean dim) {
        IBlockState s = w.getBlockState(p);
        if (!(s.getBlock() instanceof BlockFurniture)) return;
        if (s.getValue(ON) != on || s.getValue(DIM) != dim) w.setBlockState(p, s.withProperty(ON, on).withProperty(DIM, dim), 3);
    }

    // ------------------------------------------------------------------ scheduled / random ticks
    public static void updateTick(BlockFurniture b, World w, BlockPos pos, IBlockState s, Random r) {
        if (w.isRemote) return;
        if (b.def.kind == Kind.BLIND) {
            net.minecraft.tileentity.TileEntity te = w.getTileEntity(pos);
            if (te instanceof TileDeco && (((TileDeco) te).pending & 4) != 0) {
                int pd = ((TileDeco) te).pending;
                ((TileDeco) te).pending = 0;
                set(w, pos, (pd & 1) != 0, (pd & 2) != 0);
                w.playSound(null, pos, SoundEvents.BLOCK_WOOD_BUTTON_CLICK_OFF, SoundCategory.BLOCKS, 0.25F, 1.6F);
            }
        } else if (b.def.kind == Kind.GROWPOT && stage(s) < 3 && r.nextInt(2) == 0) {
            w.setBlockState(pos, stage(s, stage(s) + 1), 2);
        }
    }

    static int stage(IBlockState s) { return (s.getValue(ON) ? 1 : 0) + (s.getValue(DIM) ? 2 : 0); }
    static IBlockState stage(IBlockState s, int n) { return s.withProperty(ON, (n & 1) != 0).withProperty(DIM, (n & 2) != 0); }

    // ------------------------------------------------------------------ redstone
    public static void neighbor(BlockFurniture b, IBlockState s, World w, BlockPos pos) {
        if (w.isRemote) return;
        net.minecraft.tileentity.TileEntity te = w.getTileEntity(pos);
        if (!(te instanceof TileDeco)) return;
        TileDeco t = (TileDeco) te;
        int strength = w.isBlockIndirectlyGettingPowered(pos);
        boolean powered = strength > 0;
        switch (b.def.kind) {
            case BLIND:
                if (powered != t.powered) { t.powered = powered; t.markDirty(); roll(w, group(w, pos, b, s.getValue(FACING)), b, powered, s.getValue(DIM)); }
                break;
            case FAN:
                if (powered != t.powered) { t.powered = powered; t.markDirty(); w.setBlockState(pos, s.withProperty(ON, powered), 3); }
                break;
            case LIGHT:
                if (powered != t.powered || powered && strength != t.power) {
                    t.powered = powered; t.power = powered ? strength : 0;
                    w.setBlockState(pos, s.withProperty(ON, powered), 3);
                    t.sync(); w.checkLight(pos);
                }
                break;
            default:
        }
    }

    // ------------------------------------------------------------------ ticking (both sides)
    static void tick(TileDeco t, Def d, IBlockState s) {
        World w = t.getWorld();
        BlockPos pos = t.getPos();
        switch (d.kind) {
            case FAN:
                if (!s.getValue(ON)) return;
                if (d.id.equals("baby_mobile")) { if (!w.isRemote && t.tick % 9 == 0) lullaby(w, pos, t.tick / 9); return; }
                if (d.id.startsWith("ceiling_fan")) {
                    if (!w.isRemote && t.tick % 20 == 0)
                        for (EntityPlayer p : w.getEntitiesWithinAABB(EntityPlayer.class, new AxisAlignedBB(pos).expand(0, -3, 0).grow(1, 0, 1))) p.extinguish();
                    return;
                }
                blow(w, pos, s.getValue(FACING));
                return;
            case GYM:
                if (d.id.equals("treadmill")) { if (s.getValue(ON)) treadmill(t, w, pos, s.getValue(FACING)); }
                else bike(t, w, pos);
                return;
            case MAILBOX:
                if (w.isRemote || t.tick % 20 != 0) return;
                boolean any = false;
                ItemStackHandler inv = t.inv();
                for (int i = 0; i < inv.getSlots(); i++) any |= !inv.getStackInSlot(i).isEmpty();
                if (any != s.getValue(ON)) {
                    w.setBlockState(pos, s.withProperty(ON, any), 3);
                    if (any) w.playSound(null, pos, SoundEvents.BLOCK_NOTE_BELL, SoundCategory.BLOCKS, 0.5F, 1.8F);
                    mail(w, pos, t, any);
                }
                return;
            default:
        }
    }

    /** desk / box fans push things in front of them (up to 5 blocks) */
    private static void blow(World w, BlockPos pos, EnumFacing f) {
        double dx = f.getFrontOffsetX(), dz = f.getFrontOffsetZ();
        AxisAlignedBB box = new AxisAlignedBB(pos).union(new AxisAlignedBB(pos.offset(f, 5))).grow(f.getAxis() == EnumFacing.Axis.X ? 0 : 0.6, 0.5, f.getAxis() == EnumFacing.Axis.Z ? 0 : 0.6);
        for (Entity e : w.getEntitiesWithinAABB(Entity.class, box)) {
            boolean player = e instanceof EntityPlayer;
            if (player != w.isRemote) continue;                        // players move client-side, everything else server-side
            if (!(e instanceof EntityLivingBase || e instanceof EntityItem)) continue;
            double dist = Math.max(1, Math.abs((e.posX - pos.getX() - 0.5) * dx + (e.posZ - pos.getZ() - 0.5) * dz));
            double push = (e instanceof EntityItem ? 0.05 : 0.025) / dist * 2;
            e.motionX += dx * push; e.motionZ += dz * push;
            if (!w.isRemote) e.velocityChanged = true;
        }
    }

    private static void treadmill(TileDeco t, World w, BlockPos pos, EnumFacing f) {
        AxisAlignedBB on = new AxisAlignedBB(pos.getX() + 0.1, pos.getY() + 0.1, pos.getZ() + 0.1, pos.getX() + 0.9, pos.getY() + 1.2, pos.getZ() + 0.9);
        boolean anyone = false;
        for (Entity e : w.getEntitiesWithinAABB(Entity.class, on)) {
            boolean player = e instanceof EntityPlayer;
            if (player != w.isRemote) { if (player) anyone = true; continue; }
            e.motionX += f.getFrontOffsetX() * 0.06; e.motionZ += f.getFrontOffsetZ() * 0.06;
            if (player) anyone = true;
        }
        if (w.isRemote) return;
        if (t.tick % 10 == 0) w.playSound(null, pos, SoundEvents.BLOCK_WOOD_BUTTON_CLICK_ON, SoundCategory.BLOCKS, 0.15F, 0.6F);
        workout(t, w, pos, anyone, w.getEntitiesWithinAABB(EntityPlayer.class, on));
    }

    private static void bike(TileDeco t, World w, BlockPos pos) {
        if (w.isRemote) return;
        List<EntityPlayer> riders = new ArrayList<>();
        for (EntityPlayer p : w.getEntitiesWithinAABB(EntityPlayer.class, new AxisAlignedBB(pos).grow(1)))
            if (p.getRidingEntity() instanceof EntitySeat && ((EntitySeat) p.getRidingEntity()).seatPos().equals(pos)) riders.add(p);
        if (!riders.isEmpty() && t.tick % 8 == 0) w.playSound(null, pos, SoundEvents.BLOCK_WOOD_BUTTON_CLICK_OFF, SoundCategory.BLOCKS, 0.2F, 0.7F + (t.tick % 16) / 40F);
        workout(t, w, pos, !riders.isEmpty(), riders);
    }

    private static void workout(TileDeco t, World w, BlockPos pos, boolean busy, List<EntityPlayer> who) {
        if (!busy) { t.work = 0; return; }
        t.work++;
        if (t.work % 20 == 0) for (EntityPlayer p : who) p.addExhaustion(0.4F);
        if (t.work == 200) for (EntityPlayer p : who) {
            p.addPotionEffect(new PotionEffect(MobEffects.SPEED, 20 * 180, 1));
            p.addPotionEffect(new PotionEffect(MobEffects.JUMP_BOOST, 20 * 180, 0));
            msg(p, "§a💪 Workout done! Speed II + Jump Boost for 3 minutes.");
            w.playSound(null, pos, SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.BLOCKS, 0.5F, 1.2F);
        }
    }

    private static final int[] TWINKLE = {6, 6, 13, 13, 15, 15, 13, -1, 11, 11, 10, 10, 8, 8, 6, -1, -1, -1};
    private static void lullaby(World w, BlockPos pos, int step) {
        int n = TWINKLE[step % TWINKLE.length];
        if (n >= 0) w.playSound(null, pos, SoundEvents.BLOCK_NOTE_BELL, SoundCategory.BLOCKS, 0.35F, (float) Math.pow(2, (n - 12) / 12.0));
    }

    // ------------------------------------------------------------------ the rest of the right-clicks
    private static boolean radio(World w, BlockPos pos, IBlockState s, TileDeco t, EntityPlayer p, ItemStack held) {
        ItemStackHandler inv = t.inv();
        ItemStack in = inv.getStackInSlot(0);
        if (!in.isEmpty()) {
            inv.setStackInSlot(0, ItemStack.EMPTY);
            give(p, in);
            w.playEvent(1010, pos, 0);
            w.setBlockState(pos, s.withProperty(ON, false), 3);
            if (!(held.getItem() instanceof ItemRecord)) { msg(p, "§7Music off."); return true; }
            held = p.getHeldItemMainhand();
        }
        if (held.getItem() instanceof ItemRecord) {
            ItemStack one = held.splitStack(1);
            inv.setStackInSlot(0, one);
            w.playEvent(null, 1010, pos, Item.getIdFromItem(one.getItem()));
            w.setBlockState(pos, w.getBlockState(pos).withProperty(ON, true), 3);
            msg(p, "§d♫ Now playing: " + ((ItemRecord) one.getItem()).getRecordNameLocal());
            return true;
        }
        msg(p, "§7Right-click with a music disc to play it.");
        return true;
    }

    static final String[] SNACKS = {"fries", "popcorn", "juice", "waffle"};
    private static boolean vend(World w, BlockPos pos, Def d, EntityPlayer p, ItemStack held) {
        Random r = w.rand;
        if (d.id.equals("gumball_machine")) {
            if (held.getItem() != Items.IRON_NUGGET) { msg(p, "§7Gumballs: 1 iron nugget."); return true; }
            pay(p, held);
            EnumDyeColor c = EnumDyeColor.values()[r.nextInt(16)];
            ItemStack g = new ItemStack(Items.DYE, 1, c.getDyeDamage());
            g.setStackDisplayName("§r" + cap(c.getName().replace('_', ' ')) + " Gumball");
            msg(p, "§d*clink* " + g.getDisplayName());
            give(p, g);
            w.playSound(null, pos, SoundEvents.BLOCK_DISPENSER_DISPENSE, SoundCategory.BLOCKS, 0.6F, 1.8F);
            return true;
        }
        if (d.id.equals("claw_machine")) {
            if (held.getItem() != Items.GOLD_NUGGET) { msg(p, "§7One try: 1 gold nugget. Win a plushie!"); return true; }
            pay(p, held);
            w.playSound(null, pos, SoundEvents.BLOCK_PISTON_EXTEND, SoundCategory.BLOCKS, 0.4F, 1.6F);
            if (r.nextInt(100) < 35) {
                String[] plush = {"plush_bear", "plush_bunny", "plush_cat", "plush_axolotl", "plush_dino", "plush_pride_bear", "rubber_duck"};
                give(p, new ItemStack(PrideFurniture.BLOCKS.get(plush[r.nextInt(plush.length)])));
                w.playSound(null, pos, SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.BLOCKS, 0.6F, 1.5F);
                msg(p, "§d🧸 You won!");
            } else msg(p, "§7The claw slips… so close! 😩");
            return true;
        }
        if (held.getItem() != Items.EMERALD && held.getItem() != Items.GOLD_NUGGET) { msg(p, "§7Snacks: 1 emerald or 1 gold nugget."); return true; }
        pay(p, held);
        ItemStack snack;
        switch (r.nextInt(7)) {
            case 0: case 1: case 2: case 3: snack = TileMachine.item(SNACKS[r.nextInt(SNACKS.length)]); break;
            case 4: snack = new ItemStack(Items.COOKIE, 3); break;
            case 5: snack = new ItemStack(Items.PUMPKIN_PIE); break;
            default: snack = new ItemStack(Items.APPLE, 2);
        }
        msg(p, "§e*clunk* " + snack.getDisplayName() + (snack.getCount() > 1 ? " x" + snack.getCount() : ""));
        give(p, snack);
        w.playSound(null, pos, SoundEvents.BLOCK_DISPENSER_DISPENSE, SoundCategory.BLOCKS, 0.7F, 1.0F);
        return true;
    }

    private static boolean plush(World w, BlockPos pos, Def d, TileDeco t, EntityPlayer p, boolean sneak, boolean empty) {
        if (d.id.equals("snowman")) {
            give(p, new ItemStack(Items.SNOWBALL, 2));
            w.playSound(null, pos, SoundEvents.ENTITY_SNOWMAN_AMBIENT, SoundCategory.BLOCKS, 0.8F, 1.2F);
            return true;
        }
        if (sneak && empty) {
            long now = w.getTotalWorldTime();
            if (now - t.hugAt > 20 * 30) { t.hugAt = now; t.markDirty(); p.addPotionEffect(new PotionEffect(MobEffects.REGENERATION, 20 * 6, 0)); }
            ((WorldServer) w).spawnParticle(EnumParticleTypes.HEART, pos.getX() + 0.5, pos.getY() + 0.8, pos.getZ() + 0.5, 5, 0.3, 0.2, 0.3, 0);
            msg(p, "§d🤗 *hug*");
            w.playSound(null, pos, SoundEvents.BLOCK_CLOTH_STEP, SoundCategory.BLOCKS, 0.8F, 1.3F);
            return true;
        }
        SoundEvent snd = d.id.equals("rubber_duck") ? SoundEvents.ENTITY_CHICKEN_AMBIENT : d.id.equals("plush_cat") ? SoundEvents.ENTITY_CAT_PURREOW
                : d.id.equals("plush_bunny") ? SoundEvents.ENTITY_RABBIT_AMBIENT : d.id.equals("lawn_flamingo") ? SoundEvents.ENTITY_PARROT_AMBIENT
                : d.id.equals("garden_gnome") ? SoundEvents.ENTITY_VILLAGER_AMBIENT : SoundEvents.ENTITY_BAT_AMBIENT;
        w.playSound(null, pos, snd, SoundCategory.BLOCKS, 0.6F, 1.5F + w.rand.nextFloat() * 0.4F);
        ((WorldServer) w).spawnParticle(EnumParticleTypes.NOTE, pos.getX() + 0.5, pos.getY() + 0.9, pos.getZ() + 0.5, 1, 0, 0, 0, w.rand.nextInt(24) / 24.0);
        return true;
    }

    private static boolean growUse(World w, BlockPos pos, IBlockState s, Def d, EntityPlayer p, ItemStack held) {
        int st = stage(s);
        if (held.getItem() == Items.DYE && held.getMetadata() == EnumDyeColor.WHITE.getDyeDamage() && st < 3) {
            if (!p.capabilities.isCreativeMode) held.shrink(1);
            w.setBlockState(pos, stage(s, st + 1), 3);
            ((WorldServer) w).spawnParticle(EnumParticleTypes.VILLAGER_HAPPY, pos.getX() + 0.5, pos.getY() + 0.7, pos.getZ() + 0.5, 8, 0.3, 0.3, 0.3, 0);
            return true;
        }
        if (st < 3) { msg(p, "§aGrowing… stage " + (st + 1) + "/4"); return true; }
        Random r = w.rand;
        List<ItemStack> crop = new ArrayList<>();
        if (d.id.equals("pot_tomato")) { ItemStack s2 = TileMachine.item("tomato"); s2.setCount(2 + r.nextInt(2)); crop.add(s2); }
        else if (d.id.equals("pot_strawberry")) { ItemStack s2 = TileMachine.item("strawberry"); s2.setCount(2 + r.nextInt(3)); crop.add(s2); }
        else for (int i = 0; i < 2; i++) crop.add(r.nextInt(4) == 0 ? new ItemStack(Blocks.YELLOW_FLOWER) : new ItemStack(Blocks.RED_FLOWER, 1, r.nextInt(9)));
        for (ItemStack c : crop) give(p, c);
        w.setBlockState(pos, stage(s, 1), 3);
        w.playSound(null, pos, SoundEvents.BLOCK_GRASS_BREAK, SoundCategory.BLOCKS, 0.7F, 1.2F);
        return true;
    }

    private static boolean heal(World w, BlockPos pos, Def d, EntityPlayer p) {
        NBTTagCompound pd = p.getEntityData();
        String key = "pfHealAt_" + d.id;
        long now = w.getTotalWorldTime(), at = pd.getLong(key);
        if (at > 0 && now - at < HEAL_COOLDOWN && now >= at) { msg(p, "§7Not yet: " + (HEAL_COOLDOWN - (now - at)) / 20 + "s"); return true; }
        pd.setLong(key, now);
        if (d.id.equals("iv_stand")) { p.addPotionEffect(new PotionEffect(MobEffects.REGENERATION, 20 * 10, 1)); msg(p, "§b💧 The drip kicks in."); }
        else {
            p.heal(8);
            p.removePotionEffect(MobEffects.POISON); p.removePotionEffect(MobEffects.WITHER);
            msg(p, "§c✚ §fPatched up!");
        }
        w.playSound(null, pos, SoundEvents.BLOCK_BREWING_STAND_BREW, SoundCategory.BLOCKS, 0.5F, 1.6F);
        return true;
    }

    public static void punch(World w, BlockPos pos, EntityPlayer p) {
        if (w.isRemote) return;
        net.minecraft.tileentity.TileEntity te = w.getTileEntity(pos);
        if (!(te instanceof TileDeco)) return;
        TileDeco t = (TileDeco) te;
        long now = w.getTotalWorldTime();
        t.hits = now - t.hitAt > 200 ? 1 : t.hits + 1;
        t.hitAt = now;
        w.addBlockEvent(pos, w.getBlockState(pos).getBlock(), 1, (int) (MathHelperYaw(p.rotationYaw) * 10));
        w.playSound(null, pos, SoundEvents.ENTITY_PLAYER_ATTACK_STRONG, SoundCategory.BLOCKS, 0.7F, 0.8F + w.rand.nextFloat() * 0.3F);
        if (t.hits == 5) {
            p.addPotionEffect(new PotionEffect(MobEffects.STRENGTH, 20 * 60, 0));
            msg(p, "§c🥊 Strength for a minute!");
        }
    }

    // ------------------------------------------------------------------ placing / breaking
    public static void placed(World w, BlockPos pos, EntityLivingBase placer, ItemStack stack) {
        net.minecraft.tileentity.TileEntity te = w.getTileEntity(pos);
        if (!(te instanceof TileDeco)) return;
        TileDeco t = (TileDeco) te;
        if (placer instanceof EntityPlayer) t.owner = placer.getName();
        if (stack.hasTagCompound() && stack.getTagCompound().hasKey("Gift")) {
            ItemStackHandler inv = t.inv();
            NBTTagList l = stack.getTagCompound().getTagList("Gift", 10);
            for (int i = 0; i < l.tagCount() && i < inv.getSlots(); i++) inv.setStackInSlot(i, new ItemStack(l.getCompoundTagAt(i)));
        }
        if (t.def() != null && t.def().kind == Kind.MAILBOX) mail(w, pos, t, false);
        t.markDirty();
    }

    /** before the generic drop: music stops, presents keep what's inside (returns the wrapped present to drop) */
    public static void broken(World w, BlockPos pos, net.minecraft.tileentity.TileEntity te, Def d) {
        if (!(te instanceof TileDeco)) return;
        TileDeco t = (TileDeco) te;             // (the block is already air here, so the def comes from the block, not the tile)
        if (d.kind == Kind.RADIO) w.playEvent(1010, pos, 0);
        if (d.kind == Kind.MAILBOX) { MAIL.remove(key(w, pos)); writeMail(w); }
        if (d.kind == Kind.PRESENT) {
            ItemStackHandler inv = t.inv;
            ItemStack gift = new ItemStack(PrideFurniture.BLOCKS.get(d.id));
            NBTTagList l = new NBTTagList();
            boolean any = false;
            for (int i = 0; i < inv.getSlots(); i++) { ItemStack s = inv.getStackInSlot(i); l.appendTag(s.writeToNBT(new NBTTagCompound())); any |= !s.isEmpty(); inv.setStackInSlot(i, ItemStack.EMPTY); }
            if (any) { gift.setTagInfo("Gift", l); gift.setStackDisplayName("§d🎁 " + gift.getDisplayName() + " (wrapped)"); }
            InventoryHelper.spawnItemStack(w, pos.getX(), pos.getY(), pos.getZ(), gift);
        }
    }

    // ------------------------------------------------------------------ mailbox web hook (outbox only): <world>/pride-web/pridefurniture/mailboxes.json
    private static final Map<String, JsonObject> MAIL = new TreeMap<>();
    private static String key(World w, BlockPos p) { return w.provider.getDimension() + ":" + p.getX() + "," + p.getY() + "," + p.getZ(); }

    static void loaded(TileDeco t) { if (t.def() != null && t.def().kind == Kind.MAILBOX) mail(t.getWorld(), t.getPos(), t, t.getWorld().getBlockState(t.getPos()).getValue(ON)); }

    static void mail(World w, BlockPos pos, TileDeco t, boolean flag) {
        JsonObject o = new JsonObject();
        o.addProperty("dim", w.provider.getDimension());
        o.addProperty("x", pos.getX()); o.addProperty("y", pos.getY()); o.addProperty("z", pos.getZ());
        o.addProperty("owner", t.owner);
        int n = 0;
        ItemStackHandler inv = t.inv();
        for (int i = 0; i < inv.getSlots(); i++) n += inv.getStackInSlot(i).getCount();
        o.addProperty("items", n);
        o.addProperty("flag", flag);
        MAIL.put(key(w, pos), o);
        writeMail(w);
    }

    private static void writeMail(World w) {
        if (w.isRemote || w.getSaveHandler() == null) return;
        try {
            File dir = new File(w.getSaveHandler().getWorldDirectory(), "pride-web/pridefurniture");
            if (!dir.isDirectory() && !dir.mkdirs()) return;
            JsonObject root = new JsonObject();
            root.addProperty("mod", PrideFurniture.ID);
            root.addProperty("version", "0.1.0");
            root.addProperty("written", System.currentTimeMillis());
            JsonArray a = new JsonArray();
            for (JsonObject o : MAIL.values()) a.add(o);
            JsonObject data = new JsonObject();
            data.add("mailboxes", a);
            root.add("data", data);
            File tmp = new File(dir, "mailboxes.json.tmp"), out = new File(dir, "mailboxes.json");
            Files.write(tmp.toPath(), root.toString().getBytes(StandardCharsets.UTF_8));
            Files.move(tmp.toPath(), out.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (Exception e) { PrideFurniture.LOG.warn("mailbox web hook: {}", e.toString()); }
    }

    // ------------------------------------------------------------------ looks alive (client)
    public static void particles(Def d, IBlockState s, World w, BlockPos pos, Random r) {
        double x = pos.getX() + 0.5, y = pos.getY(), z = pos.getZ() + 0.5;
        switch (d.kind) {
            case RADIO:
                if (s.getValue(ON) && r.nextInt(3) == 0) w.spawnParticle(EnumParticleTypes.NOTE, x + (r.nextDouble() - 0.5) * 0.6, y + 0.9, z + (r.nextDouble() - 0.5) * 0.6, r.nextInt(24) / 24.0, 0, 0);
                break;
            case LIGHT:
                if (s.getValue(ON) && d.id.equals("disco_ball"))
                    for (int i = 0; i < 6; i++) {
                        float[] c = {r.nextFloat(), r.nextFloat(), r.nextFloat()};
                        w.spawnParticle(EnumParticleTypes.REDSTONE, x + (r.nextDouble() - 0.5) * 7, y - r.nextDouble() * 3, z + (r.nextDouble() - 0.5) * 7, Math.max(0.01, c[0]), c[1], c[2]);
                    }
                if (s.getValue(ON) && d.id.startsWith("lava_lamp") && r.nextInt(2) == 0)
                    w.spawnParticle(EnumParticleTypes.REDSTONE, x + (r.nextDouble() - 0.5) * 0.2, y + 0.3 + r.nextDouble() * 0.35, z + (r.nextDouble() - 0.5) * 0.2,
                            d.id.endsWith("pink") ? 1 : 0.01, d.id.endsWith("pink") ? 0.3 : 0.4, d.id.endsWith("pink") ? 0.7 : 1);
                break;
            case XTREE:
                if (s.getValue(ON))
                    for (int i = 0; i < 2; i++) {
                        double a = r.nextDouble() * Math.PI * 2, h = r.nextDouble() * 1.6, rad = 0.45 * (1 - h / 1.9);
                        w.spawnParticle(EnumParticleTypes.REDSTONE, x + Math.cos(a) * rad, y + 0.35 + h, z + Math.sin(a) * rad, r.nextBoolean() ? 1 : 0.01, r.nextFloat(), r.nextFloat());
                    }
                break;
            case DISPENSER:
                if (d.id.equals("bird_bath") && r.nextInt(4) == 0) w.spawnParticle(EnumParticleTypes.WATER_SPLASH, x + (r.nextDouble() - 0.5) * 0.7, y + 0.72, z + (r.nextDouble() - 0.5) * 0.7, 0, 0.05, 0);
                break;
            case FAN:
                if (s.getValue(ON) && d.id.equals("baby_mobile") && r.nextInt(3) == 0) w.spawnParticle(EnumParticleTypes.NOTE, x, y + 0.2, z, r.nextInt(24) / 24.0, 0, 0);
                break;
            default:
        }
    }

    // ------------------------------------------------------------------ bits
    public static String time(World w, boolean h24) {
        long t = (w.getWorldTime() + 6000) % 24000;
        int h = (int) (t / 1000), m = (int) (t % 1000 * 60 / 1000);
        return h24 ? String.format("%02d:%02d", h, m) : String.format("%d:%02d %s", h % 12 == 0 ? 12 : h % 12, m, h < 12 ? "AM" : "PM");
    }

    static String firstPage(ItemStack book) {
        if (!book.hasTagCompound()) return "";
        NBTTagList pages = book.getTagCompound().getTagList("pages", 8);
        if (pages.tagCount() == 0) return "";
        String raw = pages.getStringTagAt(0);
        if (book.getItem() == Items.WRITTEN_BOOK) {
            try { ITextComponent c = ITextComponent.Serializer.jsonToComponent(raw); if (c != null) raw = c.getUnformattedText(); } catch (Exception ignored) {}
        }
        return raw.length() > 400 ? raw.substring(0, 400) : raw;
    }

    private static float MathHelperYaw(float y) { return ((y % 360) + 360) % 360; }
    private static void pay(EntityPlayer p, ItemStack held) { if (!p.capabilities.isCreativeMode) held.shrink(1); }
    private static String cap(String s) { return s.isEmpty() ? s : Character.toUpperCase(s.charAt(0)) + s.substring(1); }
    private static void open(World w, BlockPos pos, EntityPlayer p) { p.openGui(PrideFurniture.INSTANCE, 0, w, pos.getX(), pos.getY(), pos.getZ()); }
    private static void give(EntityPlayer p, ItemStack s) { if (!s.isEmpty() && !p.addItemStackToInventory(s)) p.dropItem(s, false); }
    static void msg(EntityPlayer p, String s) { p.sendStatusMessage(new TextComponentString(s), true); }
}
