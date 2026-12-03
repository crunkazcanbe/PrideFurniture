package com.dogpound.furniture;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import net.minecraftforge.fml.common.Loader;
import net.minecraftforge.oredict.OreDictionary;

/**
 * realisticParts: with IR Extras installed, the Furniture Workbench wants the furniture factory's parts (boards, door
 * panels, hinges, knobs, metal shells, countertop slabs, porcelain, cushions, glass, control boards, motors...) instead of
 * raw planks, chests and iron. Matched by ore name only (pfPart*), so any mod's part works; Pride Furniture never needs
 * IR Extras. A recipe keeps its raw ingredients when IR Extras is absent, the switch is off, or a part has no item.
 * The same table as IR Extras' furn10b.PartsMap (the Final Assembly Line builds from it too).
 */
final class RealisticParts {
    private RealisticParts() {}

    static boolean on() { return PrideFurniture.Settings.realisticParts && Loader.isModLoaded("irextras"); }

    static final String[] COUNTERS = {"granite", "marble", "quartz", "butcher", "black", "white", "concrete"};

    static int half(int n) { return Math.max(1, (n + 1) / 2); }
    static int third(int n) { return Math.max(1, (n + 2) / 3); }
    static boolean has(String id, String... w) { for (String x : w) if (id.contains(x)) return true; return false; }

    static String key(WorkbenchRecipes.Ing i) {
        if (i.ore != null) return "ore:" + i.ore;
        return i.item == null || i.item.getRegistryName() == null ? "" : i.item.getRegistryName().toString();
    }

    /** the parts version of a workbench recipe (the raw list back when any part is missing from the game) */
    static List<WorkbenchRecipes.Ing> convert(String id, String category, List<WorkbenchRecipes.Ing> raw) {
        id = id.toLowerCase(java.util.Locale.ROOT);
        Map<String, Integer> parts = new LinkedHashMap<>();
        List<WorkbenchRecipes.Ing> keep = new ArrayList<>();
        if (id.startsWith("countertop_")) {
            String k = id.substring(11), ore = "pfPartCountertop";
            for (String c : COUNTERS) if (c.equals(k)) ore += Character.toUpperCase(c.charAt(0)) + c.substring(1);
            parts.put(ore, 1);
        } else {
            boolean drawer = has(id, "drawer", "dresser"), screen = has(id, "tv", "computer", "smart", "scale", "monitor", "laptop") && !has(id, "tv_stand", "stand");
            boolean mirror = has(id, "mirror", "medicine"), spins = has(id, "dishwasher", "washing", "blender", "dryer", "compactor", "fan", "mixer");
            boolean bath = category != null && category.toLowerCase(java.util.Locale.ROOT).contains("bath");
            boolean metal = false, screenDone = false, foam = false;
            for (WorkbenchRecipes.Ing i : raw) metal |= "minecraft:iron_ingot".equals(key(i));
            for (WorkbenchRecipes.Ing i : raw) {
                int n = i.count;
                switch (key(i)) {
                    case "ore:plankWood": case "minecraft:planks": add(parts, "pfPartBoard", half(n)); break;
                    case "minecraft:log": case "minecraft:log2": case "ore:logWood": add(parts, "pfPartLumber", n); break;
                    case "minecraft:stick": case "ore:stickWood": add(parts, "pfPartSpindle", half(n)); break;
                    case "minecraft:chest":
                        if (drawer) { add(parts, "pfPartDrawerBox", n); add(parts, "pfPartSlide", 2 * n); }
                        else if (metal) add(parts, "pfPartHinge", 2 * n);
                        else { add(parts, "pfPartDoorPanel", n); add(parts, "pfPartHinge", 2 * n); }
                        add(parts, "pfPartKnob", n);
                        break;
                    case "minecraft:dye": add(parts, "pfPartFinish", 1); break;
                    case "minecraft:iron_ingot": add(parts, "pfPartMetalShell", third(n)); break;
                    case "minecraft:iron_nugget": case "minecraft:gold_nugget": add(parts, "pfPartKnob", 1); break;
                    case "minecraft:redstone": add(parts, "pfPartBoardPCB", n); break;
                    case "minecraft:furnace": add(parts, "pfPartHeatingElement", n); break;
                    case "minecraft:snow": case "minecraft:snowball": case "minecraft:ice": case "minecraft:packed_ice": add(parts, "pfPartCompressor", 1); break;
                    case "minecraft:piston": add(parts, "pfPartMotor", n); break;
                    case "minecraft:cauldron": add(parts, "pfPartPorcelainSink", n); break;
                    case "minecraft:wool": case "minecraft:leather": add(parts, "pfPartCushion", half(n)); if (!foam) { add(parts, "pfPartFoam", 1); foam = true; } break;
                    case "minecraft:bed": add(parts, "pfPartMattress", n); break;
                    case "minecraft:glass_pane":
                        if (screen && !screenDone) { add(parts, "pfPartScreen", 1); screenDone = true; }
                        else if (mirror) add(parts, "pfPartMirror", 1);
                        else add(parts, "pfPartGlassPanel", half(n));
                        break;
                    case "minecraft:glass": add(parts, mirror ? "pfPartMirror" : "pfPartTemperedGlass", half(n)); break;
                    case "minecraft:quartz_block":
                        if (has(id, "toilet")) add(parts, "pfPartPorcelainToilet", 1);
                        else if (has(id, "tub", "bath_")) add(parts, "pfPartPorcelainTub", 1);
                        else if (bath) add(parts, "pfPartTile", half(n));
                        else add(parts, "pfPartCountertop", third(n));
                        break;
                    default: keep.add(i);
                }
            }
            if (spins && !parts.containsKey("pfPartMotor")) add(parts, "pfPartMotor", 1);
            if (has(id, "bed") && !has(id, "bedside") && !parts.containsKey("pfPartMattress")) add(parts, "pfPartMattress", 1);
        }
        List<WorkbenchRecipes.Ing> out = new ArrayList<>();
        for (Map.Entry<String, Integer> e : parts.entrySet()) {
            if (OreDictionary.getOres(e.getKey(), false).isEmpty()) return raw;   // a part nobody makes: keep the raw recipe
            out.add(new WorkbenchRecipes.Ing(null, -1, e.getKey(), e.getValue()));
        }
        out.addAll(keep);
        return out;
    }

    static void add(Map<String, Integer> m, String ore, int n) { m.merge(ore, n, Integer::sum); }
}
