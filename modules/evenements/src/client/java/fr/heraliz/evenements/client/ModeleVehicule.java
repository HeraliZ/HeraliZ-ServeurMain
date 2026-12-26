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
 * Groupes : caisse, tourelle (tourne autour de son pivot), roue (une seule, au centre), phare, feu, verre (vitres, en dernier).
 */
final class ModeleVehicule {
    record Groupe(String nom, float px, float py, float pz, VertexBuffer tampon) {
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
