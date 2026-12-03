package com.dogpound.furniture;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.init.Items;
import net.minecraft.init.SoundEvents;
import net.minecraft.inventory.InventoryHelper;
import net.minecraft.item.Item;
import net.minecraft.item.ItemBlock;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.nbt.NBTTagList;
import net.minecraft.network.NetworkManager;
import net.minecraft.network.play.server.SPacketUpdateTileEntity;
import net.minecraft.server.management.PlayerChunkMapEntry;
import net.minecraft.util.ITickable;
import net.minecraft.util.ResourceLocation;
import net.minecraft.util.SoundCategory;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.world.World;
import net.minecraft.world.WorldServer;
import net.minecraftforge.items.ItemStackHandler;
import net.minecraftforge.oredict.OreDictionary;

/**
 * A real aquarium. Fish you put in swim around (client side, see client/TankRenderer); the water lives on the server:
 * fish make ammonia, the filter turns it into nitrate, only a water change (Gravel Vacuum) takes nitrate out,
 * no filter = cloudy water. Fish want food and the right temperature; a long-neglected fish goes belly-up (config).
 */
public class TileTank extends TileFurniture implements ITickable {
    public static final int OFF = 0, DAY = 1, MOON = 2, AUTO = 3;
    public static final String[] LIGHTS = {"Off", "Day", "Moonlight", "Auto"};
    public static final int HUNGRY = 24000, SICK_LIMIT = 48000, FEED_TIME = 200;

    /** one tank size: fish room, water box (model pixels, north-facing), stand top / hood bottom (pixels), lamp {x0,z0,x1,z1,y}, fish + decor size (pixels) */
    public static final class Size {
        public final int cap; public final double stand, hood; public final double[] water, lamp; public final float fish, decor;
        Size(int cap, double stand, double hood, float fish, float decor, double[] lamp, double... water) {
            this.cap = cap; this.stand = stand; this.hood = hood; this.fish = fish; this.decor = decor; this.lamp = lamp; this.water = water;
        }
    }
    public static final Size NANO = new Size(6, 0, 10.8, 3.4F, 4.5F, new double[] {3, 5, 13, 11, 10.55}, 1.3, 2, 3.3, 14.7, 10.3, 12.7);
    public static final Size LIVING = new Size(12, 14.2, 28.8, 4.6F, 6.5F, new double[] {2, 4, 30, 11, 28.55}, 0.4, 16.4, 1.8, 31.6, 28.3, 14.2);
    public static final Size SHOW = new Size(20, 0, 30, 5.6F, 8.5F, new double[] {-12.5, 6, 28.5, 10, 31.05}, -15.6, 11, 1.8, 31.6, 29.5, 14.2);

    public Size size() {
        Defs.Def d = def();
        return d == null || d.id.equals("fish_tank") ? NANO : d.id.equals("fish_tank_living") ? LIVING : SHOW;
    }

    public static final class Fish {
        public ItemStack item = ItemStack.EMPTY;
        public float happy = 80;
        public int hunger, sick;
        public boolean dead;
        // client-side swimming (model pixels)
        public double x, y, z, px, py, pz, vx, vy, vz, tx, ty, tz;
        public float yaw, pyaw;
        public boolean placed;
    }

    public final List<Fish> fish = new ArrayList<>();
    public final ItemStackHandler deco = new ItemStackHandler(3) {
        @Override public int getSlotLimit(int slot) { return 1; }
        @Override public boolean isItemValid(int slot, ItemStack s) { return isDecor(s); }
        @Override protected void onContentsChanged(int slot) { changed(); }
    };
    public int light = DAY, target = 25, feed;
    public boolean filter = true, heater, pump = true;
    public float temp = 20, ammonia, nitrate, clarity = 100;
    private int tick;
    private final Random rnd = new Random();

    // ------------------------------------------------------------------ what goes in
    private static final String[] NOT_FISH = {"cooked", "rod", "food", "fillet", "bone", "stick", "scale", "net", "trap", "sandwich", "soup", "stew",
            "taco", "sushi", "oil", "hook", "bait", "bucket", "tank", "spawn_egg", "meal", "jerky", "pie", "roll", "cake", "finder", "sword", "smoked"};
    private static final String[] COLD = {"cod", "salmon", "trout", "bass", "carp", "perch", "pike", "catfish", "minnow", "bluegill", "herring", "goldfish", "koi", "sturgeon"};
    private static final String[] DECOR = {"kelp", "seagrass", "sea_grass", "coral", "sea_pickle", "anemone", "seaweed", "algae", "shell", "waterlily",
            "sponge", "prismarine", "sea_lantern", "pebble", "driftwood"};

    /** vanilla raw fish (all 4), anything ore-dict'd as raw fish (Aquaculture, Pam's), anything named *fish*, and every Pride Reef item */
    public static boolean isFish(ItemStack s) {
        if (s.isEmpty()) return false;
        Item i = s.getItem();
        if (i == Items.FISH) return true;
        if (i == Items.COOKED_FISH) return false;
        if (s.hasTagCompound() && s.getTagCompound().getBoolean("AquariumFish")) return true;          // NBT hint (Pride Reef, datapacks…)
        for (Class<?> c : i.getClass().getInterfaces()) if (c.getSimpleName().equals("IAquariumFish")) return true;
        ResourceLocation id = i.getRegistryName();
        if (id == null) return false;
        String path = id.getResourcePath().toLowerCase();
        for (String no : NOT_FISH) if (path.contains(no)) return false;
        if (id.getResourceDomain().equals("pridereef")) return true;                                      // no compile-time dependency
        for (int o : OreDictionary.getOreIDs(s)) {
            String n = OreDictionary.getOreName(o);
            if (n.equals("listAllfishraw") || n.equals("fishRaw")) return true;
        }
        return path.contains("fish") && !(i instanceof ItemBlock);
    }

    public static boolean isDecor(ItemStack s) {
        if (s.isEmpty() || isFish(s)) return false;
        ResourceLocation id = s.getItem().getRegistryName();
        if (id == null) return false;
        if (id.getResourceDomain().equals(PrideFurniture.ID)) return id.getResourcePath().startsWith("deco_");
        for (String k : DECOR) if (id.getResourcePath().contains(k)) return true;
        return false;
    }

    /** {lowest, highest} comfortable °C: cold-water fish (cod, salmon, trout…) or tropical (everything else) */
    public static float[] range(ItemStack s) {
        boolean cold = s.getItem() == Items.FISH ? s.getMetadata() < 2 : false;
        if (s.getItem() != Items.FISH) {
            String n = s.getItem().getRegistryName() + " " + s.getDisplayName().toLowerCase();
            for (String c : COLD) if (n.contains(c)) { cold = true; break; }
        }
        return cold ? new float[] {14, 21} : new float[] {23, 28};
    }

    public int alive() { int n = 0; for (Fish f : fish) if (!f.dead) n++; return n; }
    public int dead() { return fish.size() - alive(); }
    public float mood() { float h = 0; int n = 0; for (Fish f : fish) if (!f.dead) { h += f.happy; n++; } return n == 0 ? 0 : h / n; }
    public float room() {
        float t = world.getBiome(pos).getTemperature(pos);
        return MathHelper.clamp(8 + t * 14, 2, 36);
    }

    // ------------------------------------------------------------------ using it (server)
    /** right-click; hy = how high on the whole piece the click was, in blocks */
    public boolean use(EntityPlayer p, ItemStack held, float hy) {
        Size z = size();
        if (isFish(held)) { addFish(p, held); return true; }
        if (held.getItem() == PrideFurniture.ITEMS.get("fish_food")) { feed(p); return true; }
        if (held.getItem() == PrideFurniture.ITEMS.get("gravel_vacuum")) { waterChange(p, held); return true; }
        if (isDecor(held)) {
            ItemStack one = held.copy(); one.setCount(1);
            for (int i = 0; i < deco.getSlots(); i++) if (deco.getStackInSlot(i).isEmpty()) {
                deco.setStackInSlot(i, one);
                if (!p.capabilities.isCreativeMode) held.shrink(1);
                world.playSound(null, pos, SoundEvents.ENTITY_GENERIC_SPLASH, SoundCategory.BLOCKS, 0.4F, 1.4F);
                p.sendStatusMessage(new TextComponentString("§b" + one.getDisplayName() + " sinks onto the gravel."), true);
                return true;
            }
            p.sendStatusMessage(new TextComponentString("§7No room for more decorations (3). Take one out in the tank menu."), true);
            return true;
        }
        if (held.isEmpty() && p.isSneaking()) { take(p, -1); return true; }
        if (held.isEmpty() && hy * 16 >= z.hood) { setLight((light + 1) % 4); p.sendStatusMessage(new TextComponentString("§eTank light: " + LIGHTS[light]), true); return true; }
        p.openGui(PrideFurniture.INSTANCE, z.stand > 0 && hy * 16 < z.stand ? 0 : 1, world, pos.getX(), pos.getY(), pos.getZ());
        if (z.stand > 0 && hy * 16 < z.stand) world.playSound(null, pos, SoundEvents.BLOCK_WOODEN_TRAPDOOR_OPEN, SoundCategory.BLOCKS, 0.5F, 1.3F);
        return true;
    }

    private void addFish(EntityPlayer p, ItemStack held) {
        if (fish.size() >= size().cap) { p.sendStatusMessage(new TextComponentString("§7The tank is full (" + size().cap + " fish)."), true); return; }
        Fish f = new Fish();
        f.item = held.copy();
        f.item.setCount(1);
        f.happy = 70;
        fish.add(f);
        if (!p.capabilities.isCreativeMode) held.shrink(1);
        world.playSound(null, pos, SoundEvents.ENTITY_GENERIC_SPLASH, SoundCategory.BLOCKS, 0.6F, 1.2F);
        float[] r = range(f.item);
        p.sendStatusMessage(new TextComponentString(String.format("§b%s is swimming in your tank! §7(%d/%d · likes %.0f–%.0f°C)",
                f.item.getDisplayName(), fish.size(), size().cap, r[0], r[1])), true);
        changed();
    }

    /** takes fish i out (-1 = a belly-up one first, else the newest) */
    public void take(EntityPlayer p, int i) {
        if (fish.isEmpty()) { p.sendStatusMessage(new TextComponentString("§7There are no fish in here."), true); return; }
        if (i < 0) { i = fish.size() - 1; for (int k = 0; k < fish.size(); k++) if (fish.get(k).dead) { i = k; break; } }
        if (i >= fish.size()) return;
        Fish f = fish.remove(i);
        ItemStack s = f.item.copy();
        if (!p.addItemStackToInventory(s)) p.dropItem(s, false);
        world.playSound(null, pos, SoundEvents.ENTITY_GENERIC_SWIM, SoundCategory.BLOCKS, 0.5F, 1.4F);
        p.sendStatusMessage(new TextComponentString(f.dead ? "§7You net out the poor " + s.getDisplayName() + ". Rest in peace. 🕊" : "§bYou net out the " + s.getDisplayName() + "."), true);
        changed();
    }

    public void feed(EntityPlayer p) {
        if (alive() == 0) { p.sendStatusMessage(new TextComponentString("§7Nobody alive in here to feed."), true); return; }
        Item food = PrideFurniture.ITEMS.get("fish_food");
        if (!p.capabilities.isCreativeMode) {
            int slot = -1;
            for (int k = 0; k < p.inventory.getSizeInventory(); k++) if (p.inventory.getStackInSlot(k).getItem() == food) { slot = k; break; }
            if (slot < 0) { p.sendStatusMessage(new TextComponentString("§cYou need Fish Food (seeds + raw fish)."), true); return; }
            p.inventory.decrStackSize(slot, 1);
        }
        boolean over = true;
        for (Fish f : fish) if (!f.dead && f.hunger >= HUNGRY / 4) over = false;
        for (Fish f : fish) if (!f.dead) { f.hunger = 0; f.happy = Math.min(100, f.happy + 5); }
        feed = FEED_TIME;
        if (over) {
            ammonia += 0.4F;
            p.sendStatusMessage(new TextComponentString("§eThey weren't hungry yet. The leftover food will dirty the water."), true);
        } else p.sendStatusMessage(new TextComponentString("§bFeeding time! The fish rush up to the food. 🐟"), true);
        world.playSound(null, pos, SoundEvents.ENTITY_GENERIC_SPLASH, SoundCategory.BLOCKS, 0.3F, 1.8F);
        changed();
    }

    private void waterChange(EntityPlayer p, ItemStack vac) {
        ammonia *= 0.3F;
        nitrate *= 0.3F;
        clarity = Math.min(100, clarity + 40);
        temp += (room() - temp) * 0.3F;                       // fresh water is room temperature
        vac.damageItem(1, p);
        world.playSound(null, pos, SoundEvents.ITEM_BUCKET_FILL, SoundCategory.BLOCKS, 0.8F, 1.2F);
        p.sendStatusMessage(new TextComponentString(String.format("§bWater change done. §7Ammonia %.2f ppm · nitrate %.0f ppm · clarity %.0f%%", ammonia, nitrate, clarity)), true);
        changed();
    }

    /** a button in the tank menu (TankMsg) */
    public void action(EntityPlayer p, int a, int v) {
        switch (a) {
            case 0: setLight((light + 1) % 4); break;
            case 1: filter = !filter; break;
            case 2: heater = !heater; break;
            case 3: target = MathHelper.clamp(target + Integer.signum(v), 10, 32); break;
            case 4: pump = !pump; break;
            case 5: feed(p); return;
            case 6: take(p, v); return;
            default: return;
        }
        world.playSound(null, pos, SoundEvents.BLOCK_STONE_BUTTON_CLICK_ON, SoundCategory.BLOCKS, 0.4F, 1.6F);
        changed();
    }

    /** what the light is doing right now: OFF, DAY or MOON (AUTO follows the sun) */
    public int lit() { return light == AUTO ? (world.isDaytime() ? DAY : MOON) : light; }

    private void setLight(int mode) { light = mode; applyLight(); changed(); }

    /** block light: ON + DIM live in the block state so the light engine never has to look at the tile entity */
    private void applyLight() {
        IBlockState s = world.getBlockState(pos);
        if (!(s.getBlock() instanceof BlockFurniture)) return;
        int l = lit();
        IBlockState n = s.withProperty(BlockFurniture.ON, l != OFF).withProperty(BlockFurniture.DIM, l == MOON);
        if (n != s) world.setBlockState(pos, n, 3);
    }

    // ------------------------------------------------------------------ the water (server) + swimming (client)
    @Override
    public void update() {
        if (world.isRemote) { swim(); return; }
        if (feed > 0) feed--;
        if (++tick % 20 != 0) return;
        simulate();
        if (light == AUTO) applyLight();
        changed();
    }

    private void simulate() {
        float dt = (float) PrideFurniture.Settings.tankSimSpeed;
        int alive = alive(), dead = fish.size() - alive;
        ammonia += (alive * 0.0003F + dead * 0.003F) * dt;
        if (filter) { float c = Math.min(ammonia, 0.01F * dt); ammonia -= c; nitrate += c * 5; }
        ammonia = MathHelper.clamp(ammonia, 0, 8);
        nitrate = MathHelper.clamp(nitrate, 0, 200);
        float room = room(), goal = heater ? Math.max(room, target) : room;
        temp += MathHelper.clamp(goal - temp, -0.02F * dt, (heater ? 0.04F : 0.02F) * dt);
        float clear = MathHelper.clamp(100 - ammonia * 12 - Math.max(0, nitrate - 25) * 0.6F - (filter ? 0 : 35), 5, 100);
        clarity += MathHelper.clamp(clear - clarity, -0.03F * dt, 0.08F * dt);
        int decor = 0;
        for (int i = 0; i < deco.getSlots(); i++) if (!deco.getStackInSlot(i).isEmpty()) decor++;
        for (Fish f : fish) {
            if (f.dead) continue;
            f.hunger += (int) (20 * dt);
            float[] r = range(f.item);
            float stress = 0;
            if (temp < r[0]) stress += (r[0] - temp) * 0.01F;
            else if (temp > r[1]) stress += (temp - r[1]) * 0.01F;
            if (ammonia > 0.5F) stress += (ammonia - 0.5F) * 0.05F;
            if (nitrate > 40) stress += 0.02F;
            if (f.hunger > HUNGRY) stress += 0.02F;
            f.happy = MathHelper.clamp(f.happy + (stress > 0 ? -stress : 0.05F + decor * 0.01F) * dt, 0, 100);
            if (f.happy <= 0 && PrideFurniture.Settings.tankFishCanDie) {
                f.sick += (int) (20 * dt);
                if (f.sick >= SICK_LIMIT) die(f);
            } else f.sick = Math.max(0, f.sick - 40);
        }
    }

    private void die(Fish f) {
        f.dead = true;
        world.playSound(null, pos, SoundEvents.ENTITY_GENERIC_SPLASH, SoundCategory.BLOCKS, 0.3F, 0.6F);
        for (EntityPlayer p : world.getEntitiesWithinAABB(EntityPlayer.class, new net.minecraft.util.math.AxisAlignedBB(pos).grow(16)))
            p.sendMessage(new TextComponentString("§7Your " + f.item.getDisplayName() + " went belly-up. 😢 Sneak + right-click the tank to net it out."));
    }

    /** smooth wandering inside the water box, away from the glass; everyone rushes up at feeding time; belly-up ones float */
    private void swim() {
        if (feed > 0) feed--;
        double[] w = size().water;
        double m = size().fish * 0.45;
        double x0 = w[0] + m, x1 = w[3] - m, y0 = w[1] + m * 0.6, y1 = w[4] - m * 0.5, z0 = w[2] + m, z1 = w[5] - m;
        double cx = (w[0] + w[3]) / 2, cz = (w[2] + w[5]) / 2;
        for (int i = 0; i < fish.size(); i++) {
            Fish f = fish.get(i);
            if (!f.placed) {                                   // dropped in at the top
                f.x = f.tx = cx + (rnd.nextDouble() - 0.5) * (x1 - x0) * 0.5; f.y = f.ty = y1; f.z = f.tz = cz;
                f.yaw = rnd.nextFloat() * 360; f.placed = true;
            }
            f.px = f.x; f.py = f.y; f.pz = f.z; f.pyaw = f.yaw;
            double speed;
            if (f.dead) { f.tx = f.x; f.ty = w[4] - m * 0.25; f.tz = f.z; speed = 0.03; }
            else if (feed > 0) { f.tx = cx + Math.sin(i * 2.1) * m * 2; f.ty = y1; f.tz = cz + Math.cos(i * 1.3) * m; speed = 0.35; }
            else {
                speed = 0.05 + 0.09 * f.happy / 100;
                double dx = f.tx - f.x, dy = f.ty - f.y, dz = f.tz - f.z;
                if (dx * dx + dy * dy + dz * dz < 1 || rnd.nextInt(240) == 0) {
                    f.tx = x0 + rnd.nextDouble() * (x1 - x0);
                    f.ty = f.happy < 30 ? y0 + rnd.nextDouble() * Math.min(2, y1 - y0) : y0 + rnd.nextDouble() * (y1 - y0);   // unhappy fish sulk at the bottom
                    f.tz = z0 + rnd.nextDouble() * (z1 - z0);
                }
            }
            double dx = f.tx - f.x, dy = f.ty - f.y, dz = f.tz - f.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
            if (d > 0.001) {
                double s = Math.min(speed, d * 0.2 + 0.01);
                f.vx += (dx / d * s - f.vx) * 0.08; f.vy += (dy / d * s * 0.6 - f.vy) * 0.08; f.vz += (dz / d * s - f.vz) * 0.08;
            }
            f.x += f.vx; f.y += f.vy; f.z += f.vz;
            if (f.x < x0 || f.x > x1) { f.x = MathHelper.clamp(f.x, x0, x1); f.vx *= -0.5; f.tx = cx; }   // nose off the glass
            if (f.z < z0 || f.z > z1) { f.z = MathHelper.clamp(f.z, z0, z1); f.vz *= -0.5; f.tz = cz; }
            f.y = MathHelper.clamp(f.y, y0, f.dead ? w[4] : y1);
            if (!f.dead && f.vx * f.vx + f.vz * f.vz > 0.0004) {
                float want = (float) Math.toDegrees(Math.atan2(-f.vz, f.vx));
                f.yaw += MathHelper.wrapDegrees(want - f.yaw) * 0.15F;
            }
        }
    }

    // ------------------------------------------------------------------ saving + syncing
    void changed() {
        markDirty();
        if (world instanceof WorldServer) {
            PlayerChunkMapEntry e = ((WorldServer) world).getPlayerChunkMap().getEntry(pos.getX() >> 4, pos.getZ() >> 4);
            if (e != null) e.sendPacket(getUpdatePacket());           // just the tile data, no chunk re-render
        }
    }

    public void dropContents(World w, BlockPos p) {
        for (Fish f : fish) InventoryHelper.spawnItemStack(w, p.getX(), p.getY(), p.getZ(), f.item.copy());
        for (int i = 0; i < deco.getSlots(); i++) InventoryHelper.spawnItemStack(w, p.getX(), p.getY(), p.getZ(), deco.getStackInSlot(i));
        fish.clear();
    }

    private void writeTank(NBTTagCompound t) {
        NBTTagList l = new NBTTagList();
        for (Fish f : fish) {
            NBTTagCompound c = new NBTTagCompound();
            c.setTag("item", f.item.writeToNBT(new NBTTagCompound()));
            c.setFloat("happy", f.happy);
            c.setInteger("hunger", f.hunger);
            c.setInteger("sick", f.sick);
            c.setBoolean("dead", f.dead);
            l.appendTag(c);
        }
        t.setTag("fish", l);
        t.setTag("deco", deco.serializeNBT());
        t.setByte("light", (byte) light);
        t.setBoolean("filter", filter); t.setBoolean("heater", heater); t.setBoolean("pump", pump);
        t.setInteger("target", target); t.setInteger("feed", feed);
        t.setFloat("temp", temp); t.setFloat("ammonia", ammonia); t.setFloat("nitrate", nitrate); t.setFloat("clarity", clarity);
    }

    /** keeps existing Fish objects (and their swimming) when the client gets an update */
    private void readTank(NBTTagCompound t) {
        if (!t.hasKey("fish")) return;
        NBTTagList l = t.getTagList("fish", 10);
        while (fish.size() > l.tagCount()) fish.remove(fish.size() - 1);
        for (int i = 0; i < l.tagCount(); i++) {
            if (i >= fish.size()) fish.add(new Fish());
            Fish f = fish.get(i);
            NBTTagCompound c = l.getCompoundTagAt(i);
            f.item = new ItemStack(c.getCompoundTag("item"));
            f.happy = c.getFloat("happy"); f.hunger = c.getInteger("hunger"); f.sick = c.getInteger("sick"); f.dead = c.getBoolean("dead");
        }
        deco.deserializeNBT(t.getCompoundTag("deco"));
        light = t.getByte("light");
        filter = t.getBoolean("filter"); heater = t.getBoolean("heater"); pump = t.getBoolean("pump");
        target = t.getInteger("target"); feed = t.getInteger("feed");
        temp = t.getFloat("temp"); ammonia = t.getFloat("ammonia"); nitrate = t.getFloat("nitrate"); clarity = t.getFloat("clarity");
    }

    @Override public void readFromNBT(NBTTagCompound t) { super.readFromNBT(t); readTank(t); }
    @Override public NBTTagCompound writeToNBT(NBTTagCompound t) { super.writeToNBT(t); writeTank(t); return t; }
    @Override public NBTTagCompound getUpdateTag() { NBTTagCompound t = super.getUpdateTag(); writeTank(t); return t; }
    @Override public void onDataPacket(NetworkManager net, SPacketUpdateTileEntity pkt) { readTank(pkt.getNbtCompound()); }
    @Override public void handleUpdateTag(NBTTagCompound t) { super.handleUpdateTag(t); readTank(t); }
}
