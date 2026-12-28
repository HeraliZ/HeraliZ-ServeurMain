package com.caracrea.perso2;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Scar;
import com.caracrea.character.Trait;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.geom.AffineTransform;
import java.awt.geom.Path2D;
import java.awt.image.BufferedImage;
import java.awt.image.DataBufferInt;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Fabrique le personnage version 2 d'une apparence : son image (toutes les pièces rangées sur une seule image carrée), ses volumes prêts à
 * dessiner et sa peau « à plat » au format de Minecraft (liste des joueurs, bras à la première personne, autres mods). Tout se passe sur un fil
 * d'arrière-plan, une fois quand le personnage change ; rien ici ne tourne pendant qu'on joue.
 *
 * <p>Aucune classe de Minecraft : l'atelier s'essaie hors du jeu ({@code modules/voix/outils/perso_28dec/essai}).
 */
public final class Atelier2 {
    public static final int OS = 6;
    /** Familles de volumes, cachées selon l'équipement : mêmes numéros que generer.py. */
    public static final int CORPS = 0, CHEVEUX = 1, RELIEF = 2, ACC_HAUT = 3, ACC_BAS = 4, BOUT = 5, FAMILLES = 6;
    public static final int MAIN_REPOS = 0, MAIN_PRISE = 1, MAIN_INDEX = 2, POSES = 3;
    private static final String[] NOMS_POSES = {"main/repos", "main/prise", "main/index"};
    /** Nombres par face d'une {@link Maille} : quatre coins (x, y, z, u, v) puis la normale. */
    public static final int PAS = 23;
    /** Vide laissé autour de chaque image (rempli de la couleur de son bord : rien ne bave de loin). */
    private static final int MARGE = 2;
    /** Taille, en points à pleine finesse, des quatre images de la tête composées ici : devant, tour, dessus, dessous. */
    private static final int[][] TETE = {{384, 384}, {576, 144}, {112, 112}, {8, 8}};
    private static final float[][] UNITES_TETE = {{128, 128}, {32, 8}, {8, 8}, {1, 1}};
    private static final int PEAU = 256;

    private Atelier2() {
    }

    /** Les volumes d'un personnage, prêts à dessiner : par os et par famille, et les deux mains dans chaque pose. */
    public static final class Maille {
        public final float[][] faces = new float[OS * FAMILLES][];
        /** pose * 2 + (0 : main droite, 1 : main gauche). */
        public final float[][] mains = new float[POSES * 2][];
        /** Des images à bords découpés (cheveux, cols) sont dessinées : le mélange des transparences est demandé. */
        public boolean ajoure;
        public int nombre;
    }

    public static final class Resultat {
        public int taille;
        /** L'image, en ARGB (transparence non multipliée). */
        public int[] atlas;
        public Maille maille;
        /** La peau à plat (256 x 256, ARGB), null pour un personnage sans apparence. */
        public int[] peau;
        public int visageX, visageY, visagePx;
        public long micros;
    }

    /** Les bandes du visage qui changent quand le personnage cligne des yeux ou parle, à téléverser telles quelles. */
    public static final class Visages {
        /** Position des deux bandes sur l'image du personnage. */
        public int yeuxX, yeuxY, yeuxW, yeuxH, boucheX, boucheY, boucheW, boucheH;
        /** Par état des yeux (0 fermés, 1 mi-clos, 2 ouverts), par niveau de réduction : les points (ARGB). */
        public final int[][][] yeux = new int[3][][];
        /** Par forme de bouche (FaceState). */
        public final int[][][] bouches = new int[8][][];
    }

    // --------------------------------------------------------------------------------------------- garde des images peintes

    private record Cle(int dessin, int w, int h, int couleurs) {
    }

    /** Place de la garde, en octets : petite pendant le jeu, plus grande tant que le créateur est ouvert ({@link #garde}). */
    private static int gardeMax = 4 << 20;
    private static int gardeOctets;
    /** Les dernières images peintes (points multipliés par leur transparence) : dans le créateur, changer un choix ne repeint que ce qui change. */
    private static final LinkedHashMap<Cle, int[]> GARDE = new LinkedHashMap<>(64, 0.75F, true);

    private static int[] garde(Cle cle) {
        synchronized (GARDE) {
            return GARDE.get(cle);
        }
    }

    private static void garder(Cle cle, int[] points) {
        synchronized (GARDE) {
            if (GARDE.put(cle, points) == null) {
                gardeOctets += points.length * 4;
            }
            var it = GARDE.entrySet().iterator();
            while (gardeOctets > gardeMax && it.hasNext()) {
                gardeOctets -= it.next().getValue().length * 4;
                it.remove();
            }
        }
    }

    /** Règle la place de la garde et la vide (ouverture et fermeture du créateur : elle sert surtout à sa réactivité). */
    public static void garde(int octets) {
        synchronized (GARDE) {
            gardeMax = octets;
            GARDE.clear();
            gardeOctets = 0;
        }
    }

    /**
     * Le vécu du survivant (28/12, « trop propre, on n'est pas dans un truc de DayZ ») : peau marquée, cernes, terre, cheveux en bataille,
     * vêtements délavés, tachés et recousus, grain de la matière, couleurs plus sourdes. Faux seulement pour la planche de contrôle
     * avant / après du générateur : le jeu ne l'éteint jamais.
     */
    public static volatile boolean vecu = true;
    private static final int M_PEAU = 1, M_TISSU = 2, M_BAS = 3, M_CHAUSSURE = 4, M_POIL = 5, M_VISAGE = 6;
    private static final String[] VECUS = {null, "vecu/peau/", "vecu/tissu/", "vecu/bas/", "vecu/chauss/", "vecu/cheveux/", "vecu/visage/"};

    /** Le niveau de vécu d'une apparence : 0 (le plus propre qu'on puisse choisir, déjà marqué), 1 poussiéreux, 2 sale ; les PNJ : 1. */
    static int niveau(Appearance a) {
        if (a == null) {
            return 1;
        }
        String usure = Catalog.optionId(a, Trait.WEAR);
        return "clean".equals(usure) ? 0 : "dusty".equals(usure) ? 1 : 2;
    }

    /** Range les images d'une pièce par matière, d'après ce que le générateur en dit (« genres » : une matière par image, pour les PNJ) ou son nom. */
    private static void genres(Chantier c, String nom, Recette2.Piece piece) {
        com.google.gson.JsonElement carte = piece.infos().get("genres");
        if (carte != null && carte.isJsonObject()) {
            for (Map.Entry<String, com.google.gson.JsonElement> e : carte.getAsJsonObject().entrySet()) {
                c.genres.putIfAbsent(Integer.parseInt(e.getKey()), e.getValue().getAsInt());
            }
            return;
        }
        int g = nom.startsWith("torse/") || nom.startsWith("bras/") ? M_TISSU : nom.startsWith("bas/") ? M_BAS : nom.startsWith("chauss/") ? M_CHAUSSURE
                : nom.startsWith("coupe/") ? M_POIL : nom.startsWith("main/") ? M_PEAU : 0;
        if (g == 0) {
            return;
        }
        float[] f = piece.faces();
        int bras = piece.image("bras"), peau = piece.image("peau");
        for (int q = 0; q < f.length; q += Recette2.PAS) {
            int image = (int) f[q + 2];
            c.genres.putIfAbsent(image, image == bras || image == peau ? M_PEAU : g);
        }
    }

    /**
     * Fabrique un PNJ écrit par le générateur (pièce « pnj/nom » : Varga, Mila, le Guide), avec les mains du joueur ; null s'il n'existe pas.
     * Ses objets tenus sont dans les familles {@link #ACC_HAUT} et {@link #ACC_BAS} : le rendu montre celui du geste en cours.
     */
    public static Resultat pnj(String nom, int taille) {
        Recette2 r = Recette2.lire();
        Recette2.Piece piece = r == null ? null : r.piece("pnj/" + nom);
        if (piece == null) {
            return null;
        }
        com.google.gson.JsonArray peau = piece.infos().getAsJsonArray("peau");
        float[][] bases = Couleurs2.pnj(new float[]{peau.get(0).getAsFloat(), peau.get(1).getAsFloat(), peau.get(2).getAsFloat()});
        return fabriquer(r, null, bases, List.of("pnj/" + nom), Arrays.asList(NOMS_POSES), taille);
    }

    /** Les couleurs franches des PNJ, écrites en dur par le générateur, passent ici : un peu passées, tirées vers la terre. */
    private static void terne(int[] atlas) {
        for (int i = 0; i < atlas.length; i++) {
            int p = atlas[i];
            if (p >>> 24 == 0) {
                continue;
            }
            int r = p >> 16 & 255, g = p >> 8 & 255, b = p & 255;
            int gris = (r * 77 + g * 151 + b * 28) >> 8;
            r = ((r * 208 + gris * 48 >> 8) * 236 + 112 * 20) >> 8;
            g = ((g * 208 + gris * 48 >> 8) * 236 + 96 * 20) >> 8;
            b = ((b * 208 + gris * 48 >> 8) * 236 + 76 * 20) >> 8;
            atlas[i] = p & 0xFF000000 | r << 16 | g << 8 | b;
        }
    }

    /**
     * Pose le vécu d'une matière sur une image, là où elle est peinte seulement. Une grande image (tour du torse, manche, jambe, tige) le
     * reçoit calé sur son bas (ourlet élimé, boue) ; une petite (poche, col, doigt) en reçoit un coin, à la même échelle.
     */
    private static void vecu(Chantier c, BufferedImage sur, Recette2.Image i, int image, int genre, boolean grande, int pw, int ph) {
        Recette2.Morceau m = c.r.morceau(VECUS[genre] + c.niveau);
        if (m == null || i.w() <= 1.01F && i.h() <= 1.01F) {
            return;
        }
        BufferedImage calque = new BufferedImage(pw, ph, BufferedImage.TYPE_INT_ARGB_PRE);
        Graphics2D g = calque.createGraphics();
        Dessin2.reglages(g);
        g.scale(pw / i.w(), ph / i.h());
        if (genre == M_VISAGE) {
            c.morceau(g, VECUS[genre] + c.niveau, i.w(), i.h(), new Dessin2.Toile(c.couleurs, pw, ph));     // le visage d'un PNJ : sur toute l'image
        } else if (grande) {
            float sy = Math.max(1, i.h() / m.h());
            g.translate(0, i.h() - m.h() * sy);
            c.morceau(g, VECUS[genre] + c.niveau, i.w(), m.h() * sy, new Dessin2.Toile(c.couleurs, pw, ph));
        } else {
            float e = Math.max(1, Math.max(i.w() / m.w(), i.h() / (m.h() * 0.6F)));
            float hx = image * 0.6180339F % 1, hy = image * 0.7548777F % 1;
            g.translate(-hx * (m.w() * e - i.w()), -m.h() * 0.15F * e - hy * (m.h() * 0.6F * e - i.h()));
            c.morceau(g, VECUS[genre] + c.niveau, m.w() * e, m.h() * e, new Dessin2.Toile(c.couleurs, pw, ph));
        }
        g.dispose();
        Graphics2D dessus = sur.createGraphics();
        dessus.setComposite(java.awt.AlphaComposite.SrcAtop);
        dessus.drawImage(calque, 0, 0, null);
        dessus.dispose();
    }

    /**
     * Le grain de la matière : chaque point un peu plus clair ou plus sombre que son voisin, pour qu'aucun aplat ne soit lisse. Calculé d'après
     * la place du point sur l'image du personnage ({@code ax}, {@code ay}) : une bande du visage refaite (clin d'œil) retombe sur le même grain.
     */
    private static void grain(int[] points, int w, int h, int ax, int ay, int taille) {
        int pas = taille / 512;
        if (!vecu || pas == 0) {
            return;
        }
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = points[y * w + x];
                if (p >>> 24 == 0) {
                    continue;
                }
                int gx = (ax + x) / pas, gy = (ay + y) / pas;
                int n = ((hache(gx, gy) & 255) * 5 + (hache(gx / 3 + 977, gy / 3) & 255) * 3 >> 3) - 128;         // -128 à 127
                int k = 256 + n * 18 / 128;                                                                         // plus ou moins 7 %
                points[y * w + x] = p & 0xFF000000 | Math.min(255, (p >> 16 & 255) * k >> 8) << 16 | Math.min(255, (p >> 8 & 255) * k >> 8) << 8 | Math.min(255, (p & 255) * k >> 8);
            }
        }
    }

    private static int hache(int x, int y) {
        int v = x * 0x9E3779B1 ^ y * 0x85EBCA77;
        v ^= v >>> 15;
        v *= 0x2C1B3C6D;
        return v ^ v >>> 12;
    }

    // --------------------------------------------------------------------------------------------- chantier

    /** Un personnage en cours de fabrication. */
    private static final class Chantier {
        final Recette2 r;
        final Appearance a;
        final float[][] bases;
        final int[] couleurs;
        /** Empreinte des couleurs de base, par couleur : deux personnages aux mêmes couleurs partagent leurs images gardées. */
        final int[] empreintes = new int[Couleurs2.NOMBRE];
        float echelle;
        /** Vécu : la matière de chaque image (peau, tissu...) et le niveau de saleté du personnage (0 à 2). */
        final Map<Integer, Integer> genres = new HashMap<>();
        int niveau;

        Chantier(Recette2 r, Appearance a, float[][] bases) {
            this.r = r;
            this.a = a;
            this.bases = bases;
            this.couleurs = r.couleurs(bases);
            for (int i = 0; i < empreintes.length; i++) {
                empreintes[i] = Arrays.hashCode(bases[i]);
            }
        }

        String id(Trait trait) {
            return Catalog.optionId(a, trait);
        }

        int empreinte(int variables) {
            int h = 17;
            for (int i = 0; i < empreintes.length; i++) {
                if ((variables & 1 << i) != 0) {
                    h = h * 31 + empreintes[i] + i;
                }
            }
            return h;
        }

        /** Un dessin peint à cette taille (points multipliés par leur transparence), repris de la garde s'il y est. */
        int[] peint(int dessin, float w, float h, int pw, int ph) {
            Dessin2.Noeud noeud = r.dessin(dessin);
            Cle cle = new Cle(dessin, pw, ph, empreinte(noeud.variables));
            int[] points = garde(cle);
            if (points == null) {
                BufferedImage image = new BufferedImage(pw, ph, BufferedImage.TYPE_INT_ARGB_PRE);
                Graphics2D g = image.createGraphics();
                Dessin2.reglages(g);
                g.scale(pw / w, ph / h);
                noeud.peindreSur(g, new Dessin2.Toile(couleurs, pw, ph));
                g.dispose();
                points = points(image);
                garder(cle, points);
            }
            return points;
        }

        /**
         * Dessine un gros morceau qui ne change pas d'un état du visage à l'autre (le vécu de la peau), peint une fois à la taille de l'image
         * en cours puis gardé : le visage est refait onze fois par joueur (clins d'œil, formes de bouche).
         */
        void garde_(Graphics2D g, String nom, float w, float h) {
            Recette2.Morceau m = r.morceau(nom);
            if (m == null) {
                return;
            }
            AffineTransform avant = g.getTransform();
            int pw = Math.max(1, Math.round((float) (w * avant.getScaleX()))), ph = Math.max(1, Math.round((float) (h * avant.getScaleY())));
            int[] points = peint(m.dessin(), m.w(), m.h(), pw, ph);
            g.setTransform(new AffineTransform());
            g.drawImage(image(points, pw, ph), 0, 0, null);
            g.setTransform(avant);
        }

        /** Dessine un morceau (visage, crâne, usure...) dans le repère en cours, étiré de sa taille à (w, h). */
        void morceau(Graphics2D g, String nom, float w, float h, Dessin2.Toile toile) {
            Recette2.Morceau m = r.morceau(nom);
            if (m == null) {
                return;
            }
            AffineTransform avant = g.getTransform();
            g.scale(w / m.w(), h / m.h());
            r.dessin(m.dessin()).peindreSur(g, toile);
            g.setTransform(avant);
        }
    }

    private static int[] points(BufferedImage image) {
        return ((DataBufferInt) image.getRaster().getDataBuffer()).getData();
    }

    private static BufferedImage image(int[] points, int w, int h) {
        BufferedImage image = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB_PRE);
        System.arraycopy(points, 0, points(image), 0, w * h);
        return image;
    }

    // --------------------------------------------------------------------------------------------- pièces d'une apparence

    private static String existe(Recette2 r, String famille, String id, String sinon) {
        return r.piece(famille + id) != null ? id : sinon;
    }

    /** Les pièces portées par une apparence (sans les mains). */
    static List<String> pieces(Recette2 r, Appearance a) {
        List<String> noms = new ArrayList<>();
        noms.add("tete");
        noms.add("nez/" + existe(r, "nez/", Catalog.optionId(a, Trait.NOSE_STYLE), "medium"));
        String coupe = "coupe/" + Catalog.hair(a).id();
        Recette2.Piece cheveux = r.piece(coupe);
        if (cheveux == null || !cheveux.infos().has("oreilles") || cheveux.infos().get("oreilles").getAsBoolean()) {
            noms.add("oreilles");
        }
        if (cheveux != null) {
            noms.add(coupe);
        }
        if ("full_beard".equals(Catalog.optionId(a, Trait.FACIAL_HAIR))) {
            noms.add("barbe/full_beard");
        }
        String haut = existe(r, "torse/", Catalog.optionId(a, Trait.SHIRT_STYLE), "tshirt");
        noms.add("torse/" + haut);
        noms.add("bras/" + haut);
        String chaussures = existe(r, "chauss/", Catalog.optionId(a, Trait.SHOES_STYLE), "sneakers");
        int hauteur = r.piece("chauss/" + chaussures).infos().get("hauteur").getAsInt();
        String bas = Catalog.optionId(a, Trait.PANTS_STYLE);
        if (r.piece("bas/" + bas + "/" + hauteur) == null) {
            bas = "jeans";
        }
        noms.add("bas/" + bas + "/" + hauteur);
        noms.add("chauss/" + chaussures);
        return noms;
    }

    // --------------------------------------------------------------------------------------------- fabrication

    /** Fabrique le personnage d'une apparence sur une image de {@code taille} points de côté (1024 : pleine finesse, 512 : légère). */
    public static Resultat fabriquer(Appearance a, int taille) {
        Recette2 r = Recette2.lire();
        if (r == null) {
            return null;
        }
        return fabriquer(r, a, Couleurs2.bases(a), pieces(r, a), Arrays.asList(NOMS_POSES), taille);
    }

    /**
     * Fabrique un personnage à partir d'une liste de pièces (les PNJ ont les leurs). {@code a} : l'apparence dont la tête est composée ici,
     * null si les pièces apportent leur propre tête. {@code mains} : les pièces des mains, une par pose (null : aucune).
     */
    public static Resultat fabriquer(Recette2 r, Appearance a, float[][] bases, List<String> noms, List<String> mains, int taille) {
        long debut = System.nanoTime();
        Chantier c = new Chantier(r, a, bases);
        List<Recette2.Piece> pieces = new ArrayList<>();
        c.niveau = niveau(a);
        for (String nom : noms) {
            Recette2.Piece piece = r.piece(nom);
            if (piece != null) {
                pieces.add(piece);
                genres(c, nom, piece);
            }
        }
        List<Recette2.Piece> poses = new ArrayList<>();
        if (mains != null) {
            for (String nom : mains) {
                Recette2.Piece piece = r.piece(nom);
                poses.add(piece);
                if (piece != null) {
                    genres(c, nom, piece);
                }
            }
        }
        // les images dont le personnage a besoin
        LinkedHashMap<Integer, int[]> places = new LinkedHashMap<>();       // image -> {x, y, w, h}
        if (a != null) {
            for (int i = -1; i >= -4; i--) {
                places.put(i, null);
            }
        }
        for (Recette2.Piece piece : pieces) {
            images(piece, places);
        }
        for (Recette2.Piece piece : poses) {
            if (piece != null) {
                images(piece, places);
            }
        }
        // rangement : à pleine finesse si tout tient, sinon un peu réduit
        float echelle = taille / 1024F;
        while (!ranger(r, places, taille, echelle)) {
            echelle *= 0.94F;
        }
        c.echelle = echelle;
        Resultat res = new Resultat();
        res.taille = taille;
        res.atlas = new int[taille * taille];
        Map<Integer, int[]> peintes = new HashMap<>();
        for (Map.Entry<Integer, int[]> e : places.entrySet()) {
            int[] p = e.getValue();
            int[] points = e.getKey() < 0 ? tete(c, -1 - e.getKey(), p[2], p[3], 2, 0) : piece(c, e.getKey(), p[2], p[3], pieces);
            peintes.put(e.getKey(), points);
            poser(res.atlas, taille, points, p[0], p[1], p[2], p[3]);
        }
        if (vecu && a == null) {
            terne(res.atlas);
        }
        grain(res.atlas, taille, taille, 0, 0, taille);
        boolean troue = deborder(res.atlas, taille);
        int[] visage = places.get(-1);
        if (visage != null) {
            res.visageX = visage[0];
            res.visageY = visage[1];
            res.visagePx = visage[2];
        }
        res.maille = maille(pieces, poses, places, taille);
        res.maille.ajoure = troue;
        if (a != null) {
            res.peau = peau(c, pieces, places, peintes);
        }
        res.micros = (System.nanoTime() - debut) / 1000;
        return res;
    }

    private static void images(Recette2.Piece piece, Map<Integer, int[]> places) {
        float[] f = piece.faces();
        for (int q = 0; q < f.length; q += Recette2.PAS) {
            places.putIfAbsent((int) f[q + 2], null);
        }
    }

    private static int[] taille(Recette2 r, int image, float echelle) {
        if (image < 0) {
            int[] t = TETE[-1 - image];
            if (image == -1) {
                int cote = Math.max(8, Math.round(t[0] * echelle / 8) * 8);     // multiple de 8 : les bandes animées tombent juste à chaque réduction
                return new int[]{cote, cote};
            }
            return new int[]{Math.max(2, Math.round(t[0] * echelle)), Math.max(2, Math.round(t[1] * echelle))};
        }
        Recette2.Image i = r.images[image];
        return new int[]{Math.max(2, Math.round(i.pw() * echelle)), Math.max(2, Math.round(i.ph() * echelle))};
    }

    /** Range les images en étagères, de la plus haute à la plus basse ; faux si elles ne tiennent pas à cette échelle. */
    private static boolean ranger(Recette2 r, LinkedHashMap<Integer, int[]> places, int taille, float echelle) {
        List<int[]> boites = new ArrayList<>();
        for (int image : places.keySet()) {
            int[] t = taille(r, image, echelle);
            boites.add(new int[]{image, t[0], t[1]});
        }
        boites.sort((x, y) -> x[0] == -1 ? -1 : y[0] == -1 ? 1 : y[2] != x[2] ? y[2] - x[2] : y[1] - x[1]);
        int x = 8;
        int y = 8;
        int rang = 0;
        for (int[] b : boites) {
            if (b[1] + 2 * MARGE > taille) {
                return false;
            }
            if (x + b[1] + MARGE > taille) {
                x = MARGE;
                y += rang + 2 * MARGE;
                rang = 0;
            }
            if (y + b[2] + MARGE > taille) {
                return false;
            }
            places.put(b[0], new int[]{x, y, b[1], b[2]});
            x += b[1] + 2 * MARGE;
            rang = Math.max(rang, b[2]);
        }
        return true;
    }

    /** L'image d'une pièce, avec le vécu de sa matière, le sang choisi par le joueur et ses cicatrices là où elles vont. */
    private static int[] piece(Chantier c, int image, int pw, int ph, List<Recette2.Piece> pieces) {
        Recette2.Image i = c.r.images[image];
        int[] points = c.peint(i.dessin(), i.w(), i.h(), pw, ph);
        boolean sang = false, grande = false;
        int peauBras = -1;
        int peauJambe = -1;
        float hauteurBras = 0;
        for (Recette2.Piece piece : pieces) {
            boolean tissu = piece.image("tour") == image || piece.image("manche") == image || piece.image("jambe") == image;
            sang |= tissu;
            grande |= tissu || piece.image("tige") == image || piece.image("coque") == image;
            if (piece.image("bras") == image) {
                peauBras = image;
                hauteurBras = piece.hauteur("bras");
                grande = true;
            }
            if (piece.image("peau") == image) {
                peauJambe = image;
                grande = true;
            }
        }
        int genre = vecu ? c.genres.getOrDefault(image, 0) : 0;
        sang &= c.a != null && "bloody".equals(Catalog.optionId(c.a, Trait.WEAR)) && c.r.morceau("usure/bloody") != null;
        List<Scar> cicatrices = c.a != null && (peauBras >= 0 || peauJambe >= 0) ? Scar.of(c.a) : List.of();
        if (genre == 0 && !sang && cicatrices.isEmpty()) {
            return points;
        }
        BufferedImage copie = image(points, pw, ph);
        if (genre != 0) {
            vecu(c, copie, i, image, genre, grande, pw, ph);
        }
        Graphics2D g = copie.createGraphics();
        Dessin2.reglages(g);
        g.scale(pw / i.w(), ph / i.h());
        if (sang) {
            c.morceau(g, "usure/bloody", i.w(), i.h(), new Dessin2.Toile(c.couleurs, pw, ph));
        }
        for (Scar s : cicatrices) {
            boolean bras = s.zone().part == Scar.Part.RIGHT_ARM || s.zone().part == Scar.Part.LEFT_ARM;
            boolean jambe = s.zone().part == Scar.Part.RIGHT_LEG || s.zone().part == Scar.Part.LEFT_LEG;
            float x = (s.zone().back ? 12 : 4) + s.u() * 4;
            if (bras && peauBras >= 0) {
                // l'image de la peau du bras va de (9,15 - sa hauteur) à 8,38 sous l'épaule
                float haut = 9.15F - hauteurBras;
                cicatrice(g, c, x, (s.v() * 12 - haut) * hauteurBras / (8.38F - haut), s, 1);
            } else if (jambe && peauJambe >= 0) {
                cicatrice(g, c, x, s.v() * 12 - 6.3F, s, 1);
            }
        }
        g.dispose();
        return points(copie);
    }

    /** Une cicatrice : un trait sombre, un filet clair dedans. {@code unite} : taille d'une unité du modèle dans le repère en cours. */
    private static void cicatrice(Graphics2D g, Chantier c, float x, float y, Scar s, float unite) {
        Path2D.Float trait = new Path2D.Float();
        int n = Scar.SEGMENTS;
        float pas = s.length() * unite / n;
        float[] xs = new float[n + 1];
        float[] ys = new float[n + 1];
        xs[n / 2] = x;
        ys[n / 2] = y;
        for (int k = n / 2 + 1; k <= n; k++) {
            double angle = s.angle() + s.bend() * ((k - 0.5F) / n - 0.5F);
            xs[k] = xs[k - 1] + (float) Math.cos(angle) * pas;
            ys[k] = ys[k - 1] + (float) Math.sin(angle) * pas;
        }
        for (int k = n / 2 - 1; k >= 0; k--) {
            double angle = s.angle() + s.bend() * ((k + 0.5F) / n - 0.5F);
            xs[k] = xs[k + 1] - (float) Math.cos(angle) * pas;
            ys[k] = ys[k + 1] - (float) Math.sin(angle) * pas;
        }
        trait.moveTo(xs[0], ys[0]);
        for (int k = 1; k <= n; k++) {
            trait.lineTo(xs[k], ys[k]);
        }
        float[] peau = c.bases[Couleurs2.PEAU];
        g.setColor(new Color(Couleurs2.rgb(peau[0] * 0.70F, peau[1] * 0.53F, peau[2] * 0.50F)));
        g.setStroke(new BasicStroke(0.20F * unite, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND));
        g.draw(trait);
        g.setColor(new Color(Couleurs2.rgb(peau[0] + (255 - peau[0]) * 0.36F, peau[1] + (255 - peau[1]) * 0.30F, peau[2] + (255 - peau[2]) * 0.24F)));
        g.setStroke(new BasicStroke(0.08F * unite, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND));
        g.draw(trait);
    }

    // --------------------------------------------------------------------------------------------- tête

    /** Une des quatre images de la tête (0 devant, 1 tour, 2 dessus, 3 dessous), composée selon les choix du joueur. */
    private static int[] tete(Chantier c, int quoi, int pw, int ph, int yeux, int bouche) {
        float w = UNITES_TETE[quoi][0];
        float h = UNITES_TETE[quoi][1];
        String coupe = "crane/" + Catalog.hair(c.a).id() + "/";
        String barbe = Catalog.optionId(c.a, Trait.FACIAL_HAIR);
        Recette2.Morceau fond = c.r.morceau(quoi == 0 ? "visage/fond" : quoi == 1 ? "tete/tour" : quoi == 2 ? "tete/dessus" : "tete/dessous");
        BufferedImage image = image(c.peint(fond.dessin(), fond.w(), fond.h(), pw, ph), pw, ph);
        if (quoi == 3) {
            return points(image);
        }
        Graphics2D g = image.createGraphics();
        Dessin2.reglages(g);
        g.scale(pw / w, ph / h);
        Dessin2.Toile toile = new Dessin2.Toile(c.couleurs, pw, ph);
        if (quoi == 2) {
            if (vecu) {
                c.morceau(g, "vecu/peau/" + c.niveau, w, h, toile);
            }
            c.morceau(g, coupe + "dessus", w, h, toile);
        } else if (quoi == 1) {
            if (vecu) {
                c.morceau(g, "vecu/tete/" + c.niveau, w, h, toile);
            }
            c.morceau(g, "tete/barbe/" + barbe, w, h, toile);
            c.morceau(g, coupe + "tour", w, h, toile);
            for (Scar s : Scar.of(c.a)) {
                if (s.zone() == Scar.Zone.HEAD_BACK) {
                    cicatrice(g, c, 24 + s.u() * 8, s.v() * 8, s, 1);
                }
            }
        } else {
            visage(g, c, toile, coupe, barbe, yeux, bouche);
        }
        g.dispose();
        return points(image);
    }

    private static float ecartYeux(Appearance a) {
        return 26.5F + (a.get(Trait.EYE_SPACING) - 2) * 2.2F;
    }

    private static float hauteurYeux(Appearance a) {
        return 66 + (a.get(Trait.EYE_HEIGHT) - 2) * 2.4F;
    }

    private static float tailleYeux(Appearance a) {
        return 0.88F + 0.06F * a.get(Trait.EYE_SIZE);
    }

    private static float largeurBouche(Appearance a) {
        return 0.84F + 0.08F * a.get(Trait.MOUTH_WIDTH);
    }

    /** Le devant de la tête, dans son repère de 128 x 128. yeux : 0 fermés, 1 mi-clos, 2 ouverts ; bouche : forme de FaceState (0 : au repos). */
    private static void visage(Graphics2D g, Chantier c, Dessin2.Toile toile, String coupe, String barbe, int yeux, int bouche) {
        Appearance a = c.a;
        if (vecu) {
            c.garde_(g, "vecu/visage/" + c.niveau, 128, 128);
        }
        if (a.hasMark(Catalog.MARK_FRECKLES)) {
            c.morceau(g, "visage/marque/freckles", 128, 128, toile);
        }
        float ex = ecartYeux(a);
        float ey = hauteurYeux(a);
        float k = tailleYeux(a);
        String forme = c.id(Trait.EYE_SHAPE);
        int iris = Math.max(0, Math.min(4, a.get(Trait.IRIS_SIZE)));
        String sourcils = c.id(Trait.BROW_STYLE);
        for (int s = -1; s <= 1; s += 2) {
            String cote = s < 0 ? "/d" : "/g";
            AffineTransform avant = g.getTransform();
            g.translate(64 + s * ex, ey);
            g.scale(k, k);
            if (vecu) {
                c.morceau(g, "vecu/cerne" + cote, 128, 128, toile);
            }
            c.morceau(g, yeux == 2 ? "visage/oeil/" + forme + "/" + iris + cote : yeux == 1 ? "visage/oeil_mi/" + forme + "/" + iris + cote : "visage/oeil_ferme/" + forme + cote,
                    128, 128, toile);
            g.setTransform(avant);
            g.translate(64 + s * (ex + 0.5F), ey - 20.5F - (k - 1) * 10);
            c.morceau(g, "visage/sourcil/" + sourcils + cote, 128, 128, toile);
            g.setTransform(avant);
        }
        AffineTransform avant = g.getTransform();
        float lb = largeurBouche(a);
        g.translate(64, 0);
        g.scale(lb, 1);
        g.translate(-64, 0);
        c.morceau(g, bouche == 0 ? "visage/bouche/" + c.id(Trait.MOUTH_STYLE) : "visage/parle/" + bouche, 128, 128, toile);
        g.setTransform(avant);
        c.morceau(g, "visage/barbe/" + barbe, 128, 128, toile);
        if (a.hasMark(Catalog.MARK_SCAR_LEFT)) {
            c.morceau(g, "visage/marque/scar_left", 128, 128, toile);
        }
        if (a.hasMark(Catalog.MARK_SCAR_RIGHT)) {
            c.morceau(g, "visage/marque/scar_right", 128, 128, toile);
        }
        if (a.hasMark(Catalog.MARK_SCAR_BROW)) {
            c.morceau(g, "visage/marque/scar_brow", 128, 128, toile);
        }
        if (a.hasMark(Catalog.MARK_MOLE)) {
            c.morceau(g, "visage/marque/mole", 128, 128, toile);
        }
        for (Scar s : Scar.of(a)) {
            if (s.zone() == Scar.Zone.HEAD_FRONT) {
                cicatrice(g, c, s.u() * 128, s.v() * 128, s, 16);
            }
        }
        c.morceau(g, coupe + "devant", 128, 128, toile);
        if (a.hasMark(Catalog.MARK_DIRT)) {
            c.morceau(g, "visage/marque/dirt", 128, 128, toile);
        }
        if (a.hasMark(Catalog.MARK_BLOOD)) {
            c.morceau(g, "visage/marque/blood", 128, 128, toile);
        }
    }

    /**
     * Les bandes du visage dans tous leurs états (yeux fermés, mi-clos, ouverts ; huit formes de bouche), pour un personnage déjà fabriqué :
     * à faire seulement pour les joueurs assez proches pour qu'on les voie cligner ou parler.
     */
    public static Visages visages(Appearance a, Resultat res) {
        Recette2 r = Recette2.lire();
        if (r == null || res.visagePx < 8) {
            return null;
        }
        Chantier c = new Chantier(r, a, Couleurs2.bases(a));
        c.niveau = niveau(a);
        int px = res.visagePx;
        float e = px / 128F;
        Visages v = new Visages();
        float ey = hauteurYeux(a);
        float k = tailleYeux(a);
        int y0 = huit((ey - 22 * k) * e, false, px);
        int y1 = huit((ey + 15 * k) * e, true, px);
        v.yeuxX = res.visageX;
        v.yeuxY = res.visageY + y0;
        v.yeuxW = px;
        v.yeuxH = y1 - y0;
        float demi = 24 * Math.max(1, largeurBouche(a)) + 3;
        int x0 = huit((64 - demi) * e, false, px);
        int x1 = huit((64 + demi) * e, true, px);
        int b0 = huit(91 * e, false, px);
        int b1 = huit(127 * e, true, px);
        v.boucheX = res.visageX + x0;
        v.boucheY = res.visageY + b0;
        v.boucheW = x1 - x0;
        v.boucheH = b1 - b0;
        for (int etat = 0; etat < 3; etat++) {
            v.yeux[etat] = niveaux(bande(tete(c, 0, px, px, etat, 0), px, 0, y0, px, y1 - y0, res), px, y1 - y0);
        }
        for (int forme = 0; forme < 8; forme++) {
            v.bouches[forme] = niveaux(bande(tete(c, 0, px, px, 2, forme), px, x0, b0, x1 - x0, b1 - b0, res), x1 - x0, b1 - b0);
        }
        return v;
    }

    private static int huit(float v, boolean haut, int max) {
        int i = haut ? (int) Math.ceil(v / 8) * 8 : (int) Math.floor(v / 8) * 8;
        return Math.max(0, Math.min(max, i));
    }

    /** Une bande du visage, avec le même grain que sur l'image entière. */
    private static int[] bande(int[] visage, int largeur, int x, int y, int w, int h, Resultat res) {
        int[] out = droit(visage, largeur, x, y, w, h);
        grain(out, w, h, res.visageX + x, res.visageY + y, res.taille);
        return out;
    }

    /** Un rectangle d'une image, en ARGB non multiplié (le visage est opaque). */
    private static int[] droit(int[] points, int largeur, int x, int y, int w, int h) {
        int[] out = new int[w * h];
        for (int j = 0; j < h; j++) {
            System.arraycopy(points, (y + j) * largeur + x, out, j * w, w);
        }
        for (int i = 0; i < out.length; i++) {
            out[i] |= 0xFF000000;
        }
        return out;
    }

    /** L'image et ses trois réductions de moitié (les mêmes que celles de l'image entière, côté carte graphique). */
    public static int[][] niveaux(int[] points, int w, int h) {
        int[][] out = new int[4][];
        out[0] = points;
        for (int n = 1; n < 4; n++) {
            int pw = w >> n - 1;
            int nw = w >> n;
            int nh = h >> n;
            int[] p = out[n - 1];
            int[] q = new int[Math.max(1, nw * nh)];
            for (int y = 0; y < nh; y++) {
                for (int x = 0; x < nw; x++) {
                    int i = 2 * y * pw + 2 * x;
                    int a = p[i], b = p[i + 1], d = p[i + pw], f = p[i + pw + 1];
                    q[y * nw + x] = moyenne(a, b, d, f, 24) | moyenne(a, b, d, f, 16) | moyenne(a, b, d, f, 8) | moyenne(a, b, d, f, 0);
                }
            }
            out[n] = q;
        }
        return out;
    }

    private static int moyenne(int a, int b, int c, int d, int canal) {
        return ((a >>> canal & 255) + (b >>> canal & 255) + (c >>> canal & 255) + (d >>> canal & 255) + 2 >> 2) << canal;
    }

    // --------------------------------------------------------------------------------------------- image

    /** Pose une image (points multipliés) sur l'atlas (non multipliés), et répète son bord dans la marge. */
    private static void poser(int[] atlas, int taille, int[] points, int x, int y, int w, int h) {
        for (int j = -MARGE; j < h + MARGE; j++) {
            int sj = Math.max(0, Math.min(h - 1, j));
            int ligne = (y + j) * taille + x;
            if (y + j < 0 || y + j >= taille) {
                continue;
            }
            for (int i = -MARGE; i < w + MARGE; i++) {
                if (x + i < 0 || x + i >= taille) {
                    continue;
                }
                int p = points[sj * w + Math.max(0, Math.min(w - 1, i))];
                int a = p >>> 24;
                if (a == 0) {
                    atlas[ligne + i] = 0;
                } else if (a == 255) {
                    atlas[ligne + i] = p;
                } else {
                    atlas[ligne + i] = a << 24 | Math.min(255, (p >> 16 & 255) * 255 / a) << 16 | Math.min(255, (p >> 8 & 255) * 255 / a) << 8 | Math.min(255, (p & 255) * 255 / a);
                }
            }
        }
    }

    /**
     * Donne aux points vides qui touchent un point peint la couleur de ce voisin (toujours vides) : sans ça, le lissage de la carte graphique
     * mêle du noir au bord des mèches et des cols. Vrai si l'image a des points à demi transparents (cheveux, cols découpés).
     */
    private static boolean deborder(int[] atlas, int taille) {
        boolean troue = false;
        // un aller (voisins de gauche et du dessus), un retour (de droite et du dessous)
        for (int i = taille + 1; i < atlas.length - taille - 1; i++) {
            int p = atlas[i];
            if (p >>> 24 != 0) {
                troue |= p >>> 24 < 250;
            } else if (p == 0) {
                int v = atlas[i - 1] != 0 ? atlas[i - 1] : atlas[i - taille];
                if (v != 0) {
                    atlas[i] = Math.max(1, v & 0x00FFFFFF);
                }
            }
        }
        for (int i = atlas.length - taille - 2; i > taille; i--) {
            if (atlas[i] == 0) {
                int v = atlas[i + 1] != 0 ? atlas[i + 1] : atlas[i + taille];
                if (v != 0) {
                    atlas[i] = Math.max(1, v & 0x00FFFFFF);
                }
            }
        }
        return troue;
    }

    // --------------------------------------------------------------------------------------------- volumes

    private static Maille maille(List<Recette2.Piece> pieces, List<Recette2.Piece> poses, Map<Integer, int[]> places, int taille) {
        Maille m = new Maille();
        int[] compte = new int[OS * FAMILLES];
        for (Recette2.Piece piece : pieces) {
            float[] f = piece.faces();
            for (int q = 0; q < f.length; q += Recette2.PAS) {
                compte[(int) f[q] * FAMILLES + (int) f[q + 1]]++;
            }
        }
        int[] rempli = new int[OS * FAMILLES];
        for (int i = 0; i < compte.length; i++) {
            if (compte[i] > 0) {
                m.faces[i] = new float[compte[i] * PAS];
                m.nombre += compte[i];
            }
        }
        for (Recette2.Piece piece : pieces) {
            float[] f = piece.faces();
            for (int q = 0; q < f.length; q += Recette2.PAS) {
                int ou = (int) f[q] * FAMILLES + (int) f[q + 1];
                face(f, q, m.faces[ou], rempli[ou]++ * PAS, places, taille);
            }
        }
        for (int pose = 0; pose < poses.size() && pose < POSES; pose++) {
            Recette2.Piece piece = poses.get(pose);
            if (piece == null) {
                continue;
            }
            float[] f = piece.faces();
            int[] n = new int[2];
            for (int q = 0; q < f.length; q += Recette2.PAS) {
                n[(int) f[q] == 3 ? 1 : 0]++;
            }
            for (int cote = 0; cote < 2; cote++) {
                float[] out = new float[n[cote] * PAS];
                int k = 0;
                for (int q = 0; q < f.length; q += Recette2.PAS) {
                    if (((int) f[q] == 3 ? 1 : 0) == cote) {
                        face(f, q, out, k++ * PAS, places, taille);
                    }
                }
                m.mains[pose * 2 + cote] = out;
            }
            if (pose == 0) {
                m.nombre += n[0] + n[1];
            }
        }
        return m;
    }

    /** Recopie une face de la recette, ses coordonnées d'image placées sur l'atlas (un demi-point en retrait du bord). */
    private static void face(float[] f, int q, float[] out, int o, Map<Integer, int[]> places, int taille) {
        int[] p = places.get((int) f[q + 2]);
        for (int coin = 0; coin < 4; coin++) {
            out[o + coin * 5] = f[q + 3 + coin * 3];
            out[o + coin * 5 + 1] = f[q + 4 + coin * 3];
            out[o + coin * 5 + 2] = f[q + 5 + coin * 3];
            out[o + coin * 5 + 3] = (p[0] + 0.5F + f[q + 18 + coin * 2] * (p[2] - 1)) / taille;
            out[o + coin * 5 + 4] = (p[1] + 0.5F + f[q + 19 + coin * 2] * (p[3] - 1)) / taille;
        }
        out[o + 20] = f[q + 15];
        out[o + 21] = f[q + 16];
        out[o + 22] = f[q + 17];
    }

    // --------------------------------------------------------------------------------------------- peau à plat

    /** Une image déjà peinte dont on recopie des morceaux, réduits, sur la peau à plat. */
    private record Source(int[] points, int w, int h, float unitesW, float unitesH) {
    }

    private static Source source(Chantier c, Map<Integer, int[]> places, Map<Integer, int[]> peintes, int image) {
        int[] p = places.get(image);
        if (p == null) {
            return null;
        }
        float w = image < 0 ? UNITES_TETE[-1 - image][0] : c.r.images[image].w();
        float h = image < 0 ? UNITES_TETE[-1 - image][1] : c.r.images[image].h();
        return new Source(peintes.get(image), p[2], p[3], w, h);
    }

    /**
     * Recopie le rectangle (x, y, w, h en unités de l'image) d'une source dans le rectangle (u, v, lu, lv en points de peau de Minecraft, 64 x 64)
     * de la peau, en moyenne (image nette même très réduite), par-dessus ce qui s'y trouve.
     */
    private static void plat(int[] peau, Source s, float x, float y, float w, float h, float u, float v, float lu, float lv) {
        if (s == null || w <= 0 || h <= 0 || lu <= 0 || lv <= 0) {
            return;
        }
        int e = PEAU / 64;
        int dx0 = Math.round(u * e), dy0 = Math.round(v * e), dx1 = Math.round((u + lu) * e), dy1 = Math.round((v + lv) * e);
        float fx = s.w / s.unitesW, fy = s.h / s.unitesH;
        for (int dy = dy0; dy < dy1; dy++) {
            int sy0 = Math.max(0, Math.min(s.h - 1, (int) ((y + h * (dy - dy0) / (dy1 - dy0)) * fy)));
            int sy1 = Math.max(sy0 + 1, Math.min(s.h, (int) Math.ceil((y + h * (dy - dy0 + 1) / (dy1 - dy0)) * fy)));
            for (int dx = dx0; dx < dx1; dx++) {
                int sx0 = Math.max(0, Math.min(s.w - 1, (int) ((x + w * (dx - dx0) / (dx1 - dx0)) * fx)));
                int sx1 = Math.max(sx0 + 1, Math.min(s.w, (int) Math.ceil((x + w * (dx - dx0 + 1) / (dx1 - dx0)) * fx)));
                int a = 0, r = 0, g = 0, b = 0, n = 0;
                for (int sy = sy0; sy < sy1; sy++) {
                    for (int sx = sx0; sx < sx1; sx++) {
                        int p = s.points[sy * s.w + sx];
                        a += p >>> 24;
                        r += p >> 16 & 255;
                        g += p >> 8 & 255;
                        b += p & 255;
                        n++;
                    }
                }
                a /= n;
                if (a == 0) {
                    continue;
                }
                int i = dy * PEAU + dx;
                int d = peau[i];
                int reste = 255 - a;
                peau[i] = Math.min(255, a + (d >>> 24) * reste / 255) << 24 | Math.min(255, r / n + (d >> 16 & 255) * reste / 255) << 16
                        | Math.min(255, g / n + (d >> 8 & 255) * reste / 255) << 8 | Math.min(255, b / n + (d & 255) * reste / 255);
            }
        }
    }

    private static void aplat(int[] peau, float[] couleur, float u, float v, float lu, float lv) {
        int e = PEAU / 64;
        int rgb = 0xFF000000 | Couleurs2.rgb(couleur[0], couleur[1], couleur[2]);
        for (int y = Math.round(v * e); y < Math.round((v + lv) * e); y++) {
            Arrays.fill(peau, y * PEAU + Math.round(u * e), y * PEAU + Math.round((u + lu) * e), rgb);
        }
    }

    /** Les quatre côtés d'un membre de Minecraft (colonnes de 4, à partir de (u, v)), pris dans une image qui fait le tour du membre. */
    private static void tour(int[] peau, Source s, float u, float v, float y0, float y1) {
        if (s == null || y1 <= y0) {
            return;
        }
        float de = Math.max(0, y0);
        float a = Math.min(12, y1);
        // la partie de l'image qui tombe entre de et a
        float sy = (de - y0) / (y1 - y0) * s.unitesH;
        float sh = (a - de) / (y1 - y0) * s.unitesH;
        for (int k = 0; k < 4; k++) {
            plat(peau, s, k * s.unitesW / 4, sy, s.unitesW / 4, sh, u + 4 * k, v + de, 4, a - de);
        }
    }

    /** La peau au format de Minecraft, composée avec les images du personnage : ce que montrent la liste des joueurs et les bras à la première personne. */
    private static int[] peau(Chantier c, List<Recette2.Piece> pieces, Map<Integer, int[]> places, Map<Integer, int[]> peintes) {
        int[] peau = new int[PEAU * PEAU];
        float[] p = c.bases[Couleurs2.PEAU];
        // tête
        Source tour = source(c, places, peintes, -2);
        plat(peau, tour, 0, 0, 8, 8, 0, 8, 8, 8);
        plat(peau, source(c, places, peintes, -1), 0, 0, 128, 128, 8, 8, 8, 8);
        plat(peau, tour, 16, 0, 8, 8, 16, 8, 8, 8);
        plat(peau, tour, 24, 0, 8, 8, 24, 8, 8, 8);
        plat(peau, source(c, places, peintes, -3), 0, 0, 8, 8, 8, 0, 8, 8);
        plat(peau, source(c, places, peintes, -4), 0, 0, 1, 1, 16, 0, 8, 8);
        Recette2.Piece torse = null, bras = null, bas = null, chaussures = null, coupe = null;
        for (Recette2.Piece piece : pieces) {
            if (piece.image("tour") >= 0) {
                torse = piece;
            } else if (piece.infos().has("manche") || piece.infos().has("bras")) {
                bras = piece;
            } else if (piece.image("jambe") >= 0) {
                bas = piece;
            } else if (piece.image("tige") >= 0) {
                chaussures = piece;
            } else if (piece.infos().has("oreilles")) {
                coupe = piece;
            }
        }
        // cheveux : sur la couche du chapeau
        if (coupe != null && coupe.image("coque") >= 0) {
            Source s = source(c, places, peintes, coupe.image("coque"));
            float h = Math.min(8, coupe.hauteur("coque"));
            for (int k = 0; k < 4; k++) {
                plat(peau, s, k * s.unitesW / 4, 0, s.unitesW / 4, h, 32 + 8 * k, 8, 8, h);
            }
        }
        if (coupe != null && coupe.image("calotte") >= 0) {
            Source s = source(c, places, peintes, coupe.image("calotte"));
            plat(peau, s, 0, 0, s.unitesW, s.unitesH, 40, 0, 8, 8);
        }
        // torse : le tour de la maquette (côté 4,4, devant 8,1) ramené aux côtés de Minecraft (4 et 8)
        if (torse != null) {
            Source s = source(c, places, peintes, torse.image("tour"));
            float cote = s.unitesW * 4.4F / 25, face = s.unitesW * 8.1F / 25;
            plat(peau, s, 0, 0, cote, s.unitesH, 16, 20, 4, 12);
            plat(peau, s, cote, 0, face, s.unitesH, 20, 20, 8, 12);
            plat(peau, s, cote + face, 0, cote, s.unitesH, 28, 20, 4, 12);
            plat(peau, s, 2 * cote + face, 0, face, s.unitesH, 32, 20, 8, 12);
            aplat(peau, c.bases[Couleurs2.C1], 20, 16, 16, 4);
        }
        // bras : la peau, la manche par-dessus, la main peinte au bout
        float[] epaule = bras != null && bras.image("manche") >= 0 ? c.bases[Couleurs2.C1] : p;
        Dessin2.Toile toile = new Dessin2.Toile(c.couleurs, 32, 32);
        Source[] main = new Source[5];
        String[] noms = {"dos", "avant", "paume", "arriere", "bout"};
        for (int k = 0; k < 5; k++) {
            Recette2.Morceau m = c.r.morceau("main_plate/" + noms[k]);
            if (m != null) {
                int pw = k == 4 ? 16 : 32;
                main[k] = new Source(c.peint(m.dessin(), m.w(), m.h(), pw, pw), pw, pw, 1, 1);
            }
        }
        for (int cote = 0; cote < 2; cote++) {
            int u = cote == 0 ? 40 : 32;
            int v = cote == 0 ? 16 : 48;
            aplat(peau, epaule, u + 4, v, 4, 4);
            aplat(peau, p, u, v + 4, 16, 12);
            if (bras != null) {
                float h = bras.hauteur("bras");
                tour(peau, source(c, places, peintes, bras.image("bras")), u, v + 4, 9.15F - h, 8.38F);
                tour(peau, source(c, places, peintes, bras.image("manche")), u, v + 4, 0, bras.hauteur("manche"));
            }
            // la main : dos vers l'extérieur, paume vers le corps
            int[] ordre = cote == 0 ? new int[]{0, 1, 2, 3} : new int[]{2, 1, 0, 3};
            for (int k = 0; k < 4; k++) {
                plat(peau, main[ordre[k]], 0, 0, 1, 1, u + 4 * k, v + 4 + 8.38F, 4, 3.62F);
            }
            plat(peau, main[4], 0, 0, 1, 1, u + 8, v, 4, 4);
        }
        // jambes : la peau (short), le bas, la tige de la chaussure
        for (int cote = 0; cote < 2; cote++) {
            int u = cote == 0 ? 0 : 16;
            int v = cote == 0 ? 16 : 48;
            aplat(peau, c.bases[Couleurs2.C3], u + 4, v, 4, 4);
            aplat(peau, Couleurs2.sombre(c.bases[Couleurs2.C4], 0.5F), u + 8, v, 4, 4);
            aplat(peau, p, u, v + 4, 16, 12);
            float tige = chaussures != null ? chaussures.hauteur("tige") : 0;
            if (bas != null) {
                if (bas.image("peau") >= 0) {
                    tour(peau, source(c, places, peintes, bas.image("peau")), u, v + 4, 6.3F, 6.3F + bas.hauteur("peau"));
                }
                tour(peau, source(c, places, peintes, bas.image("jambe")), u, v + 4, 0, bas.hauteur("jambe"));
            }
            if (chaussures != null) {
                tour(peau, source(c, places, peintes, chaussures.image("tige")), u, v + 4, 12 - tige, 12);
            }
        }
        // points non multipliés, comme Minecraft les attend
        for (int i = 0; i < peau.length; i++) {
            int q = peau[i];
            int a = q >>> 24;
            if (a != 0 && a != 255) {
                peau[i] = a << 24 | Math.min(255, (q >> 16 & 255) * 255 / a) << 16 | Math.min(255, (q >> 8 & 255) * 255 / a) << 8 | Math.min(255, (q & 255) * 255 / a);
            }
        }
        return peau;
    }
}
