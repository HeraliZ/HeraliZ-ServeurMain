package com.caracrea.perso2;

import java.awt.AlphaComposite;
import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.LinearGradientPaint;
import java.awt.MultipleGradientPaint;
import java.awt.Paint;
import java.awt.RadialGradientPaint;
import java.awt.RenderingHints;
import java.awt.Shape;
import java.awt.geom.AffineTransform;
import java.awt.geom.Path2D;
import java.awt.geom.Point2D;
import java.awt.geom.Rectangle2D;
import java.awt.image.BufferedImage;
import java.awt.image.DataBufferInt;
import java.nio.ByteBuffer;
import java.util.ArrayDeque;

/**
 * Un dessin du personnage (version 2) : des tracés aux bords lissés, en groupes (découpe, masque, flou, opacité), écrits par
 * {@code modules/voix/outils/perso_28dec/dessin.py} et peints ici, hors de l'écran, sur un fil d'arrière-plan. Les couleurs sont des numéros :
 * le peintre donne la vraie couleur de chaque numéro pour le personnage en cours ({@link Couleurs2}).
 *
 * <p>Aucune classe de Minecraft ici : le peintre s'essaie hors du jeu (outils/perso_28dec/essai).
 */
public final class Dessin2 {
    private Dessin2() {
    }

    /** Ce qu'il faut pour peindre : les couleurs du personnage et des images de travail (une pile, rendues après usage). */
    public static final class Toile {
        final int[] couleurs;
        final int largeur;
        final int hauteur;
        private final ArrayDeque<BufferedImage> libres = new ArrayDeque<>();

        public Toile(int[] couleurs, int largeur, int hauteur) {
            this.couleurs = couleurs;
            this.largeur = largeur;
            this.hauteur = hauteur;
        }

        BufferedImage prendre() {
            BufferedImage image = libres.poll();
            if (image == null) {
                return new BufferedImage(largeur, hauteur, BufferedImage.TYPE_INT_ARGB_PRE);
            }
            java.util.Arrays.fill(((DataBufferInt) image.getRaster().getDataBuffer()).getData(), 0);
            return image;
        }

        void rendre(BufferedImage image) {
            libres.push(image);
        }
    }

    public static void reglages(Graphics2D g) {
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_STROKE_CONTROL, RenderingHints.VALUE_STROKE_PURE);
        g.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY);
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);
    }

    public abstract static class Noeud {
        /** Les couleurs de base dont ce dessin dépend (un bit par couleur de {@link Couleurs2}). */
        public int variables;

        abstract void peindre(Graphics2D g, Toile toile);

        public void peindreSur(Graphics2D g, Toile toile) {
            peindre(g, toile);
        }
    }

    // ------------------------------------------------------------------------------------------- peintures

    private static final class Peinture {
        /** 1 : couleur ; 3 : dégradé droit ; 4 : dégradé rond. */
        int genre;
        /** Couleur fixe (0xRRGGBB) ou numéro de couleur du personnage (-1 - numéro). */
        int couleur;
        float opacite;
        boolean unites;
        float[] geo;
        float[] positions;
        int[] couleurs;
        float[] opacites;

        Paint pour(Toile toile, Shape forme) {
            if (genre == 1) {
                return teinte(toile, couleur, opacite);
            }
            Color[] teintes = new Color[couleurs.length];
            for (int i = 0; i < teintes.length; i++) {
                teintes[i] = teinte(toile, couleurs[i], opacites[i]);
            }
            float bx = 0, by = 0, bw = 1, bh = 1;
            if (!unites) {
                Rectangle2D b = forme.getBounds2D();
                bx = (float) b.getX();
                by = (float) b.getY();
                bw = (float) b.getWidth();
                bh = (float) b.getHeight();
            }
            if (genre == 3) {
                Point2D a = new Point2D.Float(bx + geo[0] * bw, by + geo[1] * bh);
                Point2D b = new Point2D.Float(bx + geo[2] * bw, by + geo[3] * bh);
                if (a.distance(b) < 1e-6) {
                    return teintes[teintes.length - 1];
                }
                return new LinearGradientPaint(a, b, positions, teintes, MultipleGradientPaint.CycleMethod.NO_CYCLE);
            }
            float rayon = geo[2] * Math.max(bw, bh);
            if (rayon < 1e-6) {
                return teintes[teintes.length - 1];
            }
            return new RadialGradientPaint(new Point2D.Float(bx + geo[0] * bw, by + geo[1] * bh), rayon, positions, teintes);
        }
    }

    private static Color teinte(Toile toile, int couleur, float opacite) {
        int rgb = couleur < 0 ? toile.couleurs[-1 - couleur] : couleur;
        int a = Math.max(0, Math.min(255, Math.round(opacite * 255)));
        return new Color((rgb & 0xFFFFFF) | a << 24, true);
    }

    // ------------------------------------------------------------------------------------------- tracés

    private static final class Trace extends Noeud {
        Path2D.Float forme;
        AffineTransform matrice;
        Peinture fond;
        Peinture trait;
        BasicStroke plume;

        @Override
        void peindre(Graphics2D g, Toile toile) {
            AffineTransform avant = null;
            if (matrice != null) {
                avant = g.getTransform();
                g.transform(matrice);
            }
            if (fond != null) {
                g.setPaint(fond.pour(toile, forme));
                g.fill(forme);
            }
            if (trait != null) {
                g.setPaint(trait.pour(toile, forme));
                g.setStroke(plume);
                g.draw(forme);
            }
            if (avant != null) {
                g.setTransform(avant);
            }
        }
    }

    // ------------------------------------------------------------------------------------------- groupes

    private static final class Groupe extends Noeud {
        AffineTransform matrice;
        float opacite = 1;
        Path2D.Float coupe;
        Noeud[] masque;
        float flou;
        float[] cadre;
        Noeud[] enfants;

        @Override
        void peindre(Graphics2D g, Toile toile) {
            AffineTransform avant = g.getTransform();
            Shape decoupe = null;
            if (matrice != null) {
                g.transform(matrice);
            }
            if (cadre != null) {
                decoupe = g.getClip();
                g.clip(new Rectangle2D.Float(cadre[0], cadre[1], cadre[2], cadre[3]));
            }
            if (opacite >= 1 && coupe == null && masque == null && flou <= 0) {
                for (Noeud enfant : enfants) {
                    enfant.peindre(g, toile);
                }
            } else {
                aPart(g, toile);
            }
            if (cadre != null) {
                g.setClip(decoupe);
            }
            g.setTransform(avant);
        }

        /** Le groupe est peint sur une image à part, puis découpé, masqué, flouté, et posé avec son opacité. */
        private void aPart(Graphics2D g, Toile toile) {
            BufferedImage image = toile.prendre();
            Graphics2D h = image.createGraphics();
            reglages(h);
            h.setTransform(g.getTransform());
            h.setClip(g.getClip());
            for (Noeud enfant : enfants) {
                enfant.peindre(h, toile);
            }
            if (coupe != null) {
                // découpe aux bords lissés : on ne garde que ce qui est sous la forme
                BufferedImage forme = toile.prendre();
                Graphics2D f = forme.createGraphics();
                reglages(f);
                f.setTransform(g.getTransform());
                f.setColor(Color.WHITE);
                f.fill(coupe);
                f.dispose();
                h.setTransform(new AffineTransform());
                h.setClip(null);
                h.setComposite(AlphaComposite.DstIn);
                h.drawImage(forme, 0, 0, null);
                toile.rendre(forme);
            }
            if (masque != null) {
                BufferedImage m = toile.prendre();
                Graphics2D f = m.createGraphics();
                reglages(f);
                f.setTransform(g.getTransform());
                for (Noeud noeud : masque) {
                    noeud.peindre(f, toile);
                }
                f.dispose();
                masquer(pixels(image), pixels(m));
                toile.rendre(m);
            }
            h.dispose();
            if (flou > 0) {
                AffineTransform t = g.getTransform();
                double echelle = Math.sqrt(Math.abs(t.getDeterminant()));
                flouter(pixels(image), toile.largeur, toile.hauteur, (float) (flou * echelle));
            }
            AffineTransform t = g.getTransform();
            java.awt.Composite c = g.getComposite();
            g.setTransform(new AffineTransform());
            if (opacite < 1) {
                g.setComposite(AlphaComposite.SrcOver.derive(Math.max(0, opacite)));
            }
            g.drawImage(image, 0, 0, null);
            g.setComposite(c);
            g.setTransform(t);
            toile.rendre(image);
        }
    }

    private static int[] pixels(BufferedImage image) {
        return ((DataBufferInt) image.getRaster().getDataBuffer()).getData();
    }

    /** Masque du SVG : la clarté du masque (blanc : on garde, noir ou rien : on enlève). Couleurs prémultipliées. */
    private static void masquer(int[] image, int[] masque) {
        for (int i = 0; i < image.length; i++) {
            int p = image[i];
            if (p == 0) {
                continue;
            }
            int m = masque[i];
            // clarté prémultipliée = clarté x opacité : exactement ce que demande le SVG
            int k = ((m >> 16 & 255) * 54 + (m >> 8 & 255) * 183 + (m & 255) * 19) >> 8;
            if (k >= 255) {
                continue;
            }
            image[i] = k <= 0 ? 0 : ((p >>> 24) * k / 255) << 24 | ((p >> 16 & 255) * k / 255) << 16 | ((p >> 8 & 255) * k / 255) << 8 | (p & 255) * k / 255;
        }
    }

    /** Flou doux : trois moyennes glissantes de suite, dans chaque sens (très proche d'un flou de Gauss). */
    private static void flouter(int[] p, int w, int h, float sigma) {
        if (sigma < 0.35F) {
            return;
        }
        int r = Math.max(1, Math.round(sigma * 0.94F));
        int[] ligne = new int[Math.max(w, h)];
        for (int canal = 0; canal < 32; canal += 8) {
            for (int passe = 0; passe < 3; passe++) {
                for (int y = 0; y < h; y++) {
                    glisser(p, y * w, 1, w, r, canal, ligne);
                }
                for (int x = 0; x < w; x++) {
                    glisser(p, x, w, h, r, canal, ligne);
                }
            }
        }
    }

    private static void glisser(int[] p, int debut, int pas, int n, int r, int canal, int[] ligne) {
        int somme = 0;
        int taille = 2 * r + 1;
        for (int i = 0; i < n; i++) {
            ligne[i] = p[debut + i * pas] >>> canal & 255;
        }
        for (int i = -r; i <= r; i++) {
            somme += ligne[Math.max(0, Math.min(n - 1, i))];
        }
        int masque = ~(255 << canal);
        for (int i = 0; i < n; i++) {
            int k = debut + i * pas;
            p[k] = p[k] & masque | (somme / taille) << canal;
            somme += ligne[Math.min(n - 1, i + r + 1)] - ligne[Math.max(0, i - r)];
        }
    }

    // ------------------------------------------------------------------------------------------- lecture

    /** Relit un dessin écrit par dessin.py ; {@code variables} : pour chaque numéro de couleur, les couleurs de base dont il dépend. */
    public static Noeud lire(ByteBuffer b, int[] variables) {
        int genre = b.get();
        int drapeaux = b.get() & 255;
        if (genre == 1) {
            Trace t = new Trace();
            if ((drapeaux & 1) != 0) {
                t.matrice = matrice(b);
            }
            t.forme = trace(b);
            t.fond = peinture(b, variables, t);
            if ((drapeaux & 2) != 0) {
                t.trait = peinture(b, variables, t);
                float epais = b.getFloat();
                float[] tirets = null;
                if ((drapeaux & 8) != 0) {
                    tirets = new float[b.get() & 255];
                    boolean nul = true;
                    for (int i = 0; i < tirets.length; i++) {
                        tirets[i] = Math.max(0, b.getFloat());
                        nul &= tirets[i] <= 0;
                    }
                    if (nul || tirets.length == 0) {
                        tirets = null;
                    }
                }
                boolean rond = (drapeaux & 4) != 0;
                t.plume = new BasicStroke(Math.max(0, epais), rond ? BasicStroke.CAP_ROUND : BasicStroke.CAP_BUTT, rond ? BasicStroke.JOIN_ROUND : BasicStroke.JOIN_MITER, 4, tirets, 0);
            }
            return t;
        }
        Groupe g = new Groupe();
        if ((drapeaux & 1) != 0) {
            g.matrice = matrice(b);
        }
        if ((drapeaux & 2) != 0) {
            g.opacite = b.getFloat();
        }
        if ((drapeaux & 4) != 0) {
            g.coupe = trace(b);
        }
        if ((drapeaux & 8) != 0) {
            g.masque = new Noeud[b.getInt()];
            for (int i = 0; i < g.masque.length; i++) {
                g.masque[i] = lire(b, variables);
                g.variables |= g.masque[i].variables;
            }
        }
        if ((drapeaux & 16) != 0) {
            g.flou = b.getFloat();
        }
        if ((drapeaux & 32) != 0) {
            g.cadre = new float[]{b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat()};
        }
        g.enfants = new Noeud[b.getInt()];
        for (int i = 0; i < g.enfants.length; i++) {
            g.enfants[i] = lire(b, variables);
            g.variables |= g.enfants[i].variables;
        }
        return g;
    }

    private static AffineTransform matrice(ByteBuffer b) {
        return new AffineTransform(b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat());
    }

    private static Path2D.Float trace(ByteBuffer b) {
        int n = b.getShort() & 0xFFFF;
        byte[] ordres = new byte[n];
        b.get(ordres);
        int m = b.getShort() & 0xFFFF;
        Path2D.Float forme = new Path2D.Float(Path2D.WIND_NON_ZERO, n + 2);
        for (byte ordre : ordres) {
            switch (ordre) {
                case 0 -> forme.moveTo(b.getFloat(), b.getFloat());
                case 1 -> forme.lineTo(b.getFloat(), b.getFloat());
                case 2 -> forme.curveTo(b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat());
                default -> forme.closePath();
            }
        }
        return forme;
    }

    private static int couleur(ByteBuffer b, int[] variables, Noeud noeud) {
        int genre = b.get();
        if (genre == 2) {
            int numero = b.getShort() & 0xFFFF;
            noeud.variables |= variables[numero];
            return -1 - numero;
        }
        return (b.get() & 255) << 16 | (b.get() & 255) << 8 | b.get() & 255;
    }

    private static Peinture peinture(ByteBuffer b, int[] variables, Noeud noeud) {
        b.mark();
        int genre = b.get();
        if (genre == 0) {
            return null;
        }
        Peinture p = new Peinture();
        if (genre <= 2) {
            b.reset();
            p.genre = 1;
            p.couleur = couleur(b, variables, noeud);
            p.opacite = b.getFloat();
            return p.opacite <= 0 ? null : p;
        }
        p.genre = genre;
        p.unites = b.get() != 0;
        p.geo = new float[genre == 3 ? 4 : 3];
        for (int i = 0; i < p.geo.length; i++) {
            p.geo[i] = b.getFloat();
        }
        int n = b.get() & 255;
        p.positions = new float[n];
        p.couleurs = new int[n];
        p.opacites = new float[n];
        for (int i = 0; i < n; i++) {
            float position = Math.max(0, Math.min(1, b.getFloat()));
            if (i > 0 && position <= p.positions[i - 1]) {
                position = p.positions[i - 1] + 1e-4F;      // Java veut des positions qui montent toujours
            }
            p.positions[i] = position;
            p.couleurs[i] = couleur(b, variables, noeud);
            p.opacites[i] = b.getFloat();
        }
        if (p.positions[n - 1] > 1) {
            float k = p.positions[n - 1];
            for (int i = 0; i < n; i++) {
                p.positions[i] /= k;
            }
        }
        if (n == 1) {
            p.genre = 1;
            p.couleur = p.couleurs[0];
            p.opacite = p.opacites[0];
        }
        return p;
    }
}
