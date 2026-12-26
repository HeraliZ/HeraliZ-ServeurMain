package fr.heraliz.evenements.cargo;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Réglages du cargo : {@code config/heraliz_evenements/cargo.json} (durées, caisses, gardes, butin) et {@code cargo_mouillages.json} (places et routes, écrites par
 * {@code outils/cargo/mouillages.py} d'après la carte). Relus par {@code /recharger evenements}. Fichier absent : copié du jar ; illisible : celui du jar sert.
 */
final class ReglagesCargo {
    /** Une place où jeter l'ancre : milieu du navire, cap, routes, et points de la plage la plus proche. */
    record Mouillage(String nom, int x, int z, int cap, int[] entree, int[] sortie, List<Vec3> plage) {
    }

    /** Une caisse à tenir : sa case (repère du navire), sa face avant, le conteneur, le temps à tenir, le rayon, sa source de points et si elle porte l'objet d'événement. */
    record Caisse(String nom, int x, int y, int z, String face, String conteneur, int secondes, double rayon, String points, boolean objet) {
    }

    /** Un conteneur ordinaire, ouvert à tous : case, face, nom exact ou palier (« t5 » : tiré au hasard). */
    record Loot(int x, int y, int z, String face, String conteneur) {
    }

    /** Un garde : à son poste, ou en ronde (plusieurs points) ; cap dans le repère du navire. */
    record Garde(List<Vec3> points, float cap, String role) {
    }

    record Groupe(String nom, AABB zone, List<Garde> gardes) {
    }

    int annonceMin = 4, escaleMin = 20, loinDesBases = 64, pointsGardesMax = 12;
    double vitesse = 7, recul = .5;
    int graceS = 6;
    boolean reserveAuCamp = true;
    String niveauGardes = "normal", butinGardes = "";
    /** 0 : portée de la difficulté (soldats.json). */
    double porteeGardes = 0;
    final List<Mouillage> mouillages = new ArrayList<>();
    final List<Caisse> caisses = new ArrayList<>();
    final List<Loot> loots = new ArrayList<>();
    final List<Groupe> groupes = new ArrayList<>();

    static ReglagesCargo lire() {
        ReglagesCargo r = new ReglagesCargo();
        try {
            r.general(fichier("cargo.json"));
        } catch (IOException | RuntimeException e) {
            HeralizEvenements.LOG.error("[cargo] cargo.json illisible : celui du jar", e);
            r = new ReglagesCargo();
            try {
                r.general(duJar("cargo.json"));
            } catch (IOException | RuntimeException e2) {
                HeralizEvenements.LOG.error("[cargo] cargo.json du jar illisible", e2);
            }
        }
        try {
            r.places(fichier("cargo_mouillages.json"));
        } catch (IOException | RuntimeException e) {
            HeralizEvenements.LOG.error("[cargo] cargo_mouillages.json illisible : aucun mouillage", e);
            r.mouillages.clear();
        }
        HeralizEvenements.LOG.info("[cargo] {} mouillage(s), {} caisse(s) a tenir, {} conteneur(s), {} groupe(s) de gardes", r.mouillages.size(), r.caisses.size(), r.loots.size(),
                r.groupes.size());
        return r;
    }

    private static JsonElement duJar(String nom) throws IOException {
        try (InputStream in = ReglagesCargo.class.getResourceAsStream("/heraliz_evenements/" + nom)) {
            if (in == null) throw new IOException(nom + " absent du jar");
            return JsonParser.parseString(new String(in.readAllBytes(), StandardCharsets.UTF_8));
        }
    }

    private static JsonElement fichier(String nom) throws IOException {
        Path f = FMLPaths.CONFIGDIR.get().resolve("heraliz_evenements").resolve(nom);
        if (!Files.exists(f)) {
            try (InputStream in = ReglagesCargo.class.getResourceAsStream("/heraliz_evenements/" + nom)) {
                if (in == null) throw new IOException(nom + " absent du jar");
                Files.createDirectories(f.getParent());
                Files.copy(in, f);
            }
        }
        return JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8));
    }

    private static Vec3 point(JsonElement e) {
        JsonArray a = e.getAsJsonArray();
        return new Vec3(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble());
    }

    private static int borne(JsonObject o, String cle, int defaut, int min, int max) {
        return o.has(cle) ? Math.max(min, Math.min(max, o.get(cle).getAsInt())) : defaut;
    }

    private static double borne(JsonObject o, String cle, double defaut, double min, double max) {
        return o.has(cle) ? Math.max(min, Math.min(max, o.get(cle).getAsDouble())) : defaut;
    }

    private void general(JsonElement e) {
        JsonObject o = e.getAsJsonObject();
        annonceMin = borne(o, "annonce_minutes", annonceMin, 0, 30);
        escaleMin = borne(o, "escale_minutes", escaleMin, 4, 90);
        vitesse = borne(o, "vitesse", vitesse, 1, 20);
        loinDesBases = borne(o, "loin_des_bases", loinDesBases, 0, 300);
        recul = borne(o, "recul", recul, 0, 5);
        graceS = borne(o, "grace_secondes", graceS, 0, 120);
        pointsGardesMax = borne(o, "gardes_comptes_max", pointsGardesMax, 0, 100);
        for (JsonElement x : o.getAsJsonArray("caisses")) {
            JsonObject c = x.getAsJsonObject();
            JsonArray l = c.getAsJsonArray("case");
            caisses.add(new Caisse(c.get("nom").getAsString(), l.get(0).getAsInt(), l.get(1).getAsInt(), l.get(2).getAsInt(), c.get("face").getAsString(), c.get("conteneur").getAsString(),
                    borne(c, "secondes", 90, 5, 1200), borne(c, "rayon", 5.0, 1, 20), c.has("points") ? c.get("points").getAsString() : "", c.has("objet") && c.get("objet").getAsBoolean()));
        }
        if (o.has("conteneurs")) {
            for (JsonElement x : o.getAsJsonArray("conteneurs")) {
                JsonObject c = x.getAsJsonObject();
                JsonArray l = c.getAsJsonArray("case");
                loots.add(new Loot(l.get(0).getAsInt(), l.get(1).getAsInt(), l.get(2).getAsInt(), c.get("face").getAsString(), c.get("conteneur").getAsString()));
            }
        }
        if (!o.has("gardes")) return;
        JsonObject g = o.getAsJsonObject("gardes");
        if (g.has("niveau")) niveauGardes = g.get("niveau").getAsString();
        if (g.has("butin")) butinGardes = g.get("butin").getAsString();
        porteeGardes = borne(g, "portee", porteeGardes, 0, 90);
        for (JsonElement x : g.getAsJsonArray("groupes")) {
            JsonObject c = x.getAsJsonObject();
            JsonArray z = c.getAsJsonArray("zone");
            List<Garde> l = new ArrayList<>();
            for (JsonElement y : c.getAsJsonArray("postes")) {
                JsonObject p = y.getAsJsonObject();
                List<Vec3> pts = new ArrayList<>();
                if (p.has("ronde")) for (JsonElement q : p.getAsJsonArray("ronde")) pts.add(point(q));
                else pts.add(point(p.get("place")));
                l.add(new Garde(pts, p.has("cap") ? p.get("cap").getAsFloat() : 0, p.has("role") ? p.get("role").getAsString() : "FUSILIER"));
            }
            groupes.add(new Groupe(c.get("nom").getAsString(), new AABB(z.get(0).getAsDouble(), z.get(1).getAsDouble(), z.get(2).getAsDouble(), z.get(3).getAsDouble(),
                    z.get(4).getAsDouble(), z.get(5).getAsDouble()), l));
        }
    }

    private void places(JsonElement e) {
        for (JsonElement x : e.getAsJsonArray()) {
            JsonObject o = x.getAsJsonObject();
            List<Vec3> plage = new ArrayList<>();
            for (JsonElement p : o.getAsJsonArray("plage")) plage.add(point(p));
            if (plage.isEmpty()) throw new IllegalArgumentException("mouillage sans plage : " + o.get("nom"));
            mouillages.add(new Mouillage(o.get("nom").getAsString(), o.get("x").getAsInt(), o.get("z").getAsInt(), o.get("cap").getAsInt(), route(o.getAsJsonArray("entree")),
                    route(o.getAsJsonArray("sortie")), plage));
        }
    }

    private static int[] route(JsonArray a) {
        int[] r = new int[a.size() * 2];
        for (int i = 0; i < a.size(); i++) {
            r[2 * i] = a.get(i).getAsJsonArray().get(0).getAsInt();
            r[2 * i + 1] = a.get(i).getAsJsonArray().get(1).getAsInt();
        }
        if (r.length < 4) throw new IllegalArgumentException("route trop courte");
        return r;
    }
}
