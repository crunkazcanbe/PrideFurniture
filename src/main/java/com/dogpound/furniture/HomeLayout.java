package com.dogpound.furniture;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

/**
 * How every bedroom / office / garage piece is used (assets/pridefurniture/home.json, written by tools/specs_cd.py):
 * its compartments (each drawer or door is its own storage, with the box you click on), its moving parts, beds,
 * seats, item display spots. All positions are pixels of the north-facing model.
 */
public final class HomeLayout {
    public static final class Comp {
        public String name; public int slots, first; public double[] hit;
        public String part, filter, needs, show; public double[] label;
        public double[][] spots;          // items: x y z yaw scale
        public Hang hang;
    }
    public static final class Hang { public double[][] rod; public double floor, shelf, yaw, scale; }
    public static final class Part {
        public String name, drive; public int index;
        public double[] slide;            // pixels at full open
        public char axis; public double angle; public double[] pivot;
    }
    public static final class Bed { public int col, up; }

    public final List<Comp> comps = new ArrayList<>();
    public final Map<String, Part> parts = new LinkedHashMap<>();
    public final List<Bed> beds = new ArrayList<>();
    public double seat = -1; public boolean sneakSeat, sneakGui, redstone;
    public String toggle, toggleName, machine, sneakToggle;
    public double[] toggleHit, mirror;
    public double[][] grillSpots;
    public int light, slots;

    private static Map<String, HomeLayout> all;

    public static HomeLayout get(String id) { return all().get(id); }

    public static synchronized Map<String, HomeLayout> all() {
        if (all != null) return all;
        all = new HashMap<>();
        try (Reader r = new InputStreamReader(PrideFurniture.class.getResourceAsStream("/assets/pridefurniture/home.json"), StandardCharsets.UTF_8)) {
            for (Map.Entry<String, JsonElement> e : new JsonParser().parse(r).getAsJsonObject().entrySet()) all.put(e.getKey(), parse(e.getValue().getAsJsonObject()));
        } catch (Exception ex) {
            PrideFurniture.LOG.error("home.json failed to load", ex);
        }
        return all;
    }

    private static double[] arr(JsonElement e) {
        if (e == null || !e.isJsonArray()) return null;
        JsonArray a = e.getAsJsonArray();
        double[] d = new double[a.size()];
        for (int i = 0; i < d.length; i++) d[i] = a.get(i).getAsDouble();
        return d;
    }

    private static double[][] arr2(JsonElement e) {
        if (e == null || !e.isJsonArray()) return null;
        JsonArray a = e.getAsJsonArray();
        double[][] d = new double[a.size()][];
        for (int i = 0; i < d.length; i++) d[i] = arr(a.get(i));
        return d;
    }

    private static String str(JsonObject o, String k) { return o.has(k) && !o.get(k).isJsonNull() ? o.get(k).getAsString() : null; }

    static HomeLayout parse(JsonObject o) {
        HomeLayout L = new HomeLayout();
        if (o.has("parts")) {
            int i = 0;
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("parts").entrySet()) {
                JsonObject p = e.getValue().getAsJsonObject();
                Part part = new Part();
                part.name = e.getKey(); part.index = i++; part.drive = str(p, "drive");
                part.slide = arr(p.get("slide"));
                if (p.has("rot")) {
                    JsonArray r = p.getAsJsonArray("rot");
                    part.axis = r.get(0).getAsString().charAt(0); part.angle = r.get(1).getAsDouble(); part.pivot = arr(r.get(2));
                }
                L.parts.put(part.name, part);
            }
        }
        if (o.has("comps")) for (JsonElement e : o.getAsJsonArray("comps")) {
            JsonObject c = e.getAsJsonObject();
            Comp k = new Comp();
            k.name = str(c, "name"); k.slots = c.get("slots").getAsInt(); k.first = L.slots; L.slots += k.slots;
            k.hit = arr(c.get("hit")); k.part = str(c, "part"); k.filter = str(c, "filter"); k.needs = str(c, "needs"); k.show = str(c, "show");
            k.label = arr(c.get("label")); k.spots = arr2(c.get("spots"));
            if (c.has("hang")) {
                JsonObject h = c.getAsJsonObject("hang");
                Hang hg = new Hang();
                hg.rod = arr2(h.get("rod")); hg.floor = h.get("floor").getAsDouble(); hg.shelf = h.get("shelf").getAsDouble();
                hg.yaw = h.get("yaw").getAsDouble(); hg.scale = h.get("scale").getAsDouble();
                k.hang = hg;
            }
            L.comps.add(k);
        }
        if (o.has("beds")) for (JsonElement e : o.getAsJsonArray("beds")) {
            Bed b = new Bed(); b.col = e.getAsJsonObject().get("col").getAsInt(); b.up = e.getAsJsonObject().get("up").getAsInt(); L.beds.add(b);
        }
        if (o.has("seat")) L.seat = o.get("seat").getAsDouble();
        L.sneakSeat = o.has("sneak_seat"); L.sneakGui = o.has("sneak_gui"); L.redstone = o.has("redstone");
        L.toggle = str(o, "toggle"); L.toggleName = str(o, "toggle_name"); L.machine = str(o, "machine"); L.sneakToggle = str(o, "sneak_toggle");
        L.toggleHit = arr(o.get("toggle_hit")); L.mirror = arr(o.get("mirror")); L.grillSpots = arr2(o.get("grill_spots"));
        L.light = o.has("light") ? o.get("light").getAsInt() : 0;
        if ("sewing".equals(L.machine)) L.slots = 3;
        if ("grill".equals(L.machine)) L.slots = 9;
        return L;
    }

    /** the compartment whose click box holds this model-pixel point (a little slack), or -1 */
    public int compAt(double x, double y, double z) {
        for (int i = 0; i < comps.size(); i++) {
            double[] h = comps.get(i).hit;
            if (h != null && x >= h[0] - 0.4 && x <= h[3] + 0.4 && y >= h[1] - 0.4 && y <= h[4] + 0.4 && z >= h[2] - 0.6 && z <= h[5] + 0.6) return i;
        }
        return -1;
    }

    public static boolean in(double[] b, double x, double y, double z) {
        return b != null && x >= b[0] && x <= b[3] && y >= b[1] && y <= b[4] && z >= b[2] && z <= b[5];
    }

    /** parts that open as one toggle (wardrobe doors, the roll-top, the grill lid) */
    public boolean hasToggleParts() { for (Part p : parts.values()) if ("toggle".equals(p.drive)) return true; return false; }
}
