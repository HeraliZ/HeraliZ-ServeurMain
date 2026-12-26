package fr.heraliz.evenements.client;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexBuffer;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.resources.ResourceLocation;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Modèle d'un véhicule : {@code vehicules/<nom>.bin}, écrit par {@code modules/evenements/outils/convoi/cuire.py}. « HZV1 »,
 * nombre de groupes, puis par groupe : nom, pivot (3 nombres), nombre de points, points de 24 octets (place, image, normale).
 * Groupes : caisse, tourelle (tourne autour de son pivot), roue (une seule, au centre), phare, feu, verre (vitres, en dernier), dedans (cabine),
 * et la version légère : loin, loin_tourelle, loin_roue. Un nom fini par « + » (tri de {@code dos.py}) : des faces dont on voit aussi le dos
 * (bâche, habitacle) ; les autres groupes de près sont dessinés d'un seul côté, ce qui coûte un quart de moins. Moins de 2 500 faces de près, 500 au plus de loin, roues comprises.
 */
final class ModeleVehicule {
    static final int CAISSE = 0, TOURELLE = 1, ROUE = 2, PHARE = 3, FEU = 4, VERRE = 5, DEDANS = 6;
    private static final List<String> NATURES = List.of("caisse", "tourelle", "roue", "phare", "feu", "verre", "dedans");

    static final class Groupe {
        final int nature;
        /** Version légère, dessinée de loin (ConvoiRendu.LOIN) (« loin », « loin_tourelle », « loin_roue »). */
        final boolean loin;
        /** Dessiné des deux côtés : version légère, roues, vitres, et faces dont le dos se voit. */
        final boolean deuxCotes;
        final float px, py, pz;
        final VertexBuffer tampon;

        Groupe(String nom, float px, float py, float pz, VertexBuffer tampon) {
            boolean dos = nom.endsWith("+");
            if (dos) nom = nom.substring(0, nom.length() - 1);
            this.loin = nom.startsWith("loin");
            this.nature = Math.max(0, NATURES.indexOf(loin ? nom.substring(Math.min(nom.length(), 5)) : nom));
            this.deuxCotes = dos || loin || nature == ROUE || nature == VERRE;
            this.px = px;
            this.py = py;
            this.pz = pz;
            this.tampon = tampon;
        }
    }

    final List<Groupe> groupes = new ArrayList<>();
    final ResourceLocation image;

    private static final Map<String, ModeleVehicule> TOUS = new HashMap<>();

    private ModeleVehicule(String nom) {
        image = Tampons.de("textures/vehicules/" + nom + ".png");
        ByteBuffer b = Tampons.lire(Tampons.de("vehicules/" + nom + ".bin"));
        if (b == null) {
            HeralizEvenements.LOG.error("[evenements] modele de vehicule absent : {}", nom);
            return;
        }
        if (b.getInt() != 0x31565A48) throw new IllegalStateException("pas un modele HZV1 : " + nom);
        int n = b.getInt();
        BufferBuilder t = new BufferBuilder(1 << 19);
        for (int i = 0; i < n; i++) {
            byte[] c = new byte[b.getShort() & 0xFFFF];
            b.get(c);
            float px = b.getFloat(), py = b.getFloat(), pz = b.getFloat();
            int points = b.getInt();
            Tampons.commencer(t);
            for (int k = 0; k < points; k++) {
                t.vertex(b.getFloat(), b.getFloat(), b.getFloat()).uv(b.getFloat(), b.getFloat()).normal(b.get() / 127f, b.get() / 127f, b.get() / 127f).endVertex();
                b.get();
            }
            groupes.add(new Groupe(new String(c, StandardCharsets.UTF_8), px, py, pz, Tampons.finir(t)));
        }
    }

    static ModeleVehicule de(String nom) {
        ModeleVehicule m = TOUS.get(nom);
        if (m == null) TOUS.put(nom, m = new ModeleVehicule(nom));
        return m;
    }

    static void vider() {
        for (ModeleVehicule m : TOUS.values()) for (Groupe g : m.groupes) g.tampon.close();
        TOUS.clear();
    }
}
