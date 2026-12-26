package fr.heraliz.airstrike.client.gpu;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.airstrike.client.model.GeoModel;
import fr.heraliz.airstrike.client.model.GeoPart;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Un modèle ({@link GeoModel}) envoyé une fois pour toutes à la carte graphique (26/12). Avant, chaque sommet repassait par le processeur à
 * chaque image : 30 000 sommets pour l'hélicoptère, 22 000 pour son épave, 13 000 pour l'avion. Ici, tout ce qui ne bouge pas est réuni en un
 * tampon par partie dessinée, et chaque pièce mobile a le sien ; à l'image, il ne reste qu'une matrice et une commande par pièce.
 */
public final class Maille {
    /** Une pièce : son tampon (null : rien à dessiner, seulement un pivot), sa place dans la pièce qui la porte, sa rotation du moment. */
    public static final class Piece {
        public final String chemin;
        private final Piece porteur;
        private final float x, y, z, rx, ry, rz;
        /** Rotation ajoutée à celle du modèle (radians), à remplir avant {@link Maille#placer}. */
        public float ax, ay, az;
        final Matrix4f matrice = new Matrix4f();
        VertexBuffer tampon;

        private Piece(String chemin, Piece porteur, GeoPart p) {
            this.chemin = chemin;
            this.porteur = porteur;
            this.x = p.x / 16f;
            this.y = p.y / 16f;
            this.z = p.z / 16f;
            this.rx = p.xRot;
            this.ry = p.yRot;
            this.rz = p.zRot;
        }

        public boolean vide() {
            return tampon == null;
        }

        /** Matrice de la pièce après {@link Maille#placer} (effets accrochés à une pièce). */
        public Matrix4f matrice() {
            return matrice;
        }
    }

    private final Map<String, Piece> parNom = new HashMap<>();
    private final List<Piece> pieces = new ArrayList<>();
    private int faces;

    private Maille() {
    }

    /** Fil d'affichage. {@code mobiles} : chemins des pièces qui tournent ; chaque partie du modèle a de toute façon la sienne. */
    public static Maille de(GeoModel m, Set<String> mobiles) {
        Maille r = new Maille();
        BufferBuilder bb = new BufferBuilder(1 << 18);
        for (String nom : m.meta.passes.keySet()) {
            GeoPart p = m.topLevel.get(nom);
            if (p != null) r.piece(nom, p, null, mobiles, bb);
        }
        return r;
    }

    private void piece(String chemin, GeoPart p, Piece porteur, Set<String> mobiles, BufferBuilder bb) {
        Piece q = new Piece(chemin, porteur, p);
        pieces.add(q);
        parNom.put(chemin, q);
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL);
        List<String> suite = new ArrayList<>();
        int n = p.emettre(new Matrix4f(), new Matrix3f(), bb, chemin, mobiles, suite);
        BufferBuilder.RenderedBuffer rendu = bb.end();
        if (n == 0) {
            rendu.release();
        } else {
            q.tampon = new VertexBuffer(VertexBuffer.Usage.STATIC);
            q.tampon.bind();
            q.tampon.upload(rendu);
            VertexBuffer.unbind();
            faces += n;
        }
        for (String s : suite) {
            GeoPart e = p;
            for (String mot : s.substring(chemin.length() + 1).split("/")) e = e.child(mot);
            piece(s, e, q, mobiles, bb);
        }
    }

    public Piece piece(String chemin) {
        return parNom.get(chemin);
    }

    public int faces() {
        return faces;
    }

    /** Place toutes les pièces pour ce dessin ({@code base} : matrice de l'appareil, repère du modèle). */
    public void placer(Matrix4f base) {
        for (int i = 0; i < pieces.size(); i++) {
            Piece p = pieces.get(i);
            p.matrice.set(p.porteur == null ? base : p.porteur.matrice).translate(p.x, p.y, p.z)
                    .rotateZ(p.rz + p.az).rotateY(p.ry + p.ay).rotateX(p.rx + p.ax);
        }
    }

    public void fermer() {
        for (Piece p : pieces) {
            if (p.tampon != null) p.tampon.close();
            p.tampon = null;
        }
    }
}
