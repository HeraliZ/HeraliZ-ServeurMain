package fr.heraliz.noyau.client.leger;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraftforge.fml.ModList;

/**
 * Contrôle automatique, seulement dans le jeu des mesures (avec HeraliZ Capture, jamais livré) : un arbre est-il coupé à l'écran ? On retient ce que chaque
 * morceau de carte dessine vraiment de chaque arbre, au moment où un fil le construit, et à quelle image il l'affiche ({@link Moteur}). À chaque image, un
 * arbre dont aucune version n'est entière dans les morceaux que le moteur parcourt est compté. Le 24/12, des arbres perdaient ainsi leur tronc une
 * demi-seconde, et aucune photo ne le montrait. Compte écrit sur chaque ligne « mesure » ; 0 attendu.
 */
final class Temoin {
    private Temoin() {}

    static final boolean ACTIF = ModList.get() != null && ModList.get().isLoaded("heraliz_capture");

    /** Un morceau de carte : par pied d'arbre, versions entières (un bit chacune) dans ce qui se construit et dans ce qui est à l'écran. */
    private static final class Dessin {
        volatile Map<Long, Integer> construit = Map.of(), affiche;
        int faite = -1;
    }

    private static final Map<Long, Dessin> DESSINS = new ConcurrentHashMap<>();
    /** Par fil : morceau en construction et dernière case lue. Embeddium lit les cases dans l'ordre et ne construit jamais deux fois le même morceau à la fois. */
    private static final ThreadLocal<long[]> EN_COURS = ThreadLocal.withInitial(() -> new long[] {Long.MIN_VALUE, 0});

    private static long suivis, coupes;
    private static int images;
    private static String exemple = "";

    /** Fil de construction : cette case a des faces dans les versions {@code contenu} et dessine {@code versions}. */
    static void lire(BlockPos pos, long ici, long pied, int contenu, int versions) {
        Dessin d = DESSINS.computeIfAbsent(ici, k -> new Dessin());
        long[] c = EN_COURS.get();
        int n = (pos.getY() & 15) << 8 | (pos.getZ() & 15) << 4 | pos.getX() & 15;
        if (c[0] != ici || n <= c[1]) d.construit = new HashMap<>();
        c[0] = ici;
        c[1] = n;
        d.construit.merge(pied, ~(contenu & ~versions) & 7, (a, b) -> a & b);
    }

    /** Fil d'affichage, à la fin de chaque image. */
    static void image() {
        Object g = Moteur.gestion();
        if (g == null) return;
        boolean change = false;
        for (Iterator<Map.Entry<Long, Dessin>> i = DESSINS.entrySet().iterator(); i.hasNext(); ) {
            Map.Entry<Long, Dessin> e = i.next();
            Dessin d = e.getValue();
            Object s = Moteur.morceau(g, SectionPos.x(e.getKey()), SectionPos.y(e.getKey()), SectionPos.z(e.getKey()));
            if (s == null) {
                i.remove();
                continue;
            }
            int f = Moteur.faite(s);
            if (f == d.faite) continue;
            d.faite = f;
            d.affiche = f < 0 ? null : d.construit;
            change = true;
        }
        if (!change && ++images % 10 != 0) return;             // rien de neuf à l'écran : une image sur dix suffit (morceaux qui entrent dans l'image)
        Morceaux.arbres((pied, lieux) -> {
            int entieres = 7;
            boolean vu = false;
            for (long c : lieux) {
                Dessin d = DESSINS.get(c);
                Integer v = d == null || d.affiche == null ? null : d.affiche.get(pied);
                if (v == null) return;                         // pas encore chargé
                Object s = Moteur.morceau(g, SectionPos.x(c), SectionPos.y(c), SectionPos.z(c));
                if (s == null || !Moteur.visite(g, s)) continue;
                vu = true;
                entieres &= v;
            }
            if (!vu) return;
            suivis++;
            if (entieres != 0) return;
            if (coupes++ == 0) exemple = " (d'abord vers " + (SectionPos.x(pied) * 16 + 8) + " " + (SectionPos.y(pied) * 16 + 8) + " " + (SectionPos.z(pied) * 16 + 8) + ")";
        });
    }

    /** Depuis la dernière fois qu'on l'a demandé : images où un groupe d'arbres était coupé, sur celles où il se voyait. */
    static String bilan() {
        String r = " ; ARBRES COUPES " + coupes + " sur " + suivis + exemple;
        suivis = coupes = 0;
        exemple = "";
        return r;
    }

    static void oublier() {
        DESSINS.clear();
    }
}
