package fr.heraliz.evenements.client.cargo;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.evenements.cargo.CargoMod;
import fr.heraliz.noyau.client.kit.Bandeau;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.util.Mth;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import org.joml.Matrix4f;

/**
 * À bord du cargo, en haut au milieu de l'écran : le temps avant son départ et le compte à rebours de chaque caisse verrouillée, visible de tous ceux qui sont à bord. Le verre des bandeaux
 * communs, une ligne par caisse : point de couleur (gris fermée, vert tenue par nous, orange tenue par d'autres, rouge contestée, or ouverte), son lieu, le temps, une barre fine. Le serveur
 * envoie l'état une fois par seconde ; rien n'est affiché sans lui depuis 3 s.
 */
final class HudCargo {
    private HudCargo() {
    }

    private static final int MAX = 6, AUTRE = 0xE8954A;
    private static final float LARGEUR = 118, MARGE = 4, HAUT = 5, LIGNE = 8.5f;
    private static final TexteHud TITRE = new TexteHud(PoliceHud.BANDEAU_TITRE), DEPART = new TexteHud(PoliceHud.MINI_GRAS);
    private static final TexteHud[] NOMS = new TexteHud[MAX], TEMPS = new TexteHud[MAX];
    private static final float[] PLEIN = new float[MAX];
    private static float apparition;
    private static long derniere;

    static {
        for (int i = 0; i < MAX; i++) {
            NOMS[i] = new TexteHud(PoliceHud.BANDEAU_TEXTE);
            TEMPS[i] = new TexteHud(PoliceHud.BANDEAU_TEXTE);
        }
    }

    static void rendre(ForgeGui gui, GuiGraphics g, float partiel, int w, int h) {
        CargoMod.Caisses c = CargoClient.caisses;
        if (c == null) {
            apparition = 0;
            return;
        }
        long nano = System.nanoTime();
        float dt = Math.min(.1f, (nano - derniere) / 1e9f);
        derniere = nano;
        Minecraft mc = Minecraft.getInstance();
        boolean la = nano - CargoClient.recues < 3_000_000_000L && CargoClient.trajet() != null;
        apparition = Mth.clamp(apparition + (la ? dt * 4 : -dt * 4), 0, 1);
        if (apparition <= 0) {
            if (!la) CargoClient.caisses = null;
            return;
        }
        if (mc.options.hideGui) return;
        float ease = 1 - (1 - apparition) * (1 - apparition);
        int n = Math.min(MAX, c.caisses().length);
        TITRE.texte(I18n.get("heraliz_evenements.cargo.nom"));
        DEPART.texte(I18n.get("heraliz_evenements.cargo.hud.depart", duree(c.depart())));
        float lw = Math.max(LARGEUR, TITRE.largeur() + DEPART.largeur() + 2 * MARGE + 8);
        for (int i = 0; i < n; i++) {
            CargoMod.Caisses.Caisse k = c.caisses()[i];
            NOMS[i].texte(I18n.get("heraliz_evenements.cargo.lieu." + k.nom()));
            TEMPS[i].texte(switch (k.etat()) {
                case CargoMod.Caisses.OUVERTE -> I18n.get("heraliz_evenements.cargo.hud.ouverte");
                case CargoMod.Caisses.CONTESTEE -> I18n.get("heraliz_evenements.cargo.hud.contestee", duree(k.reste()));
                default -> duree(k.reste());
            });
            lw = Math.max(lw, NOMS[i].largeur() + TEMPS[i].largeur() + 2 * MARGE + 16);
        }
        float lh = 11.5f + n * LIGNE, x = Formes.caler((w - lw) / 2f), y = Formes.caler(HAUT - (1 - ease) * 12);
        Matrix4f m = g.pose().last().pose();
        VertexConsumer vc = Formes.tampon(g);
        Formes.rect(vc, m, x, y, x + lw, y + lh, Palette.argb(Palette.VERRE, Math.round(205 * ease)));
        Formes.bord(vc, m, x, y, lw, lh, Formes.pixel(), Palette.argb(0xFFFFFF, Math.round(20 * ease)));
        for (int i = 0; i < n; i++) {
            CargoMod.Caisses.Caisse k = c.caisses()[i];
            int rgb = couleur(k);
            float ly = y + 11.5f + i * LIGNE, bx0 = x + MARGE + 5, bx1 = x + lw - MARGE;
            float f = k.etat() == CargoMod.Caisses.OUVERTE ? 1 : 1 - (float) k.reste() / Math.max(1, k.total());
            PLEIN[i] = Math.abs(f - PLEIN[i]) > .2f ? f : Mth.lerp(Math.min(1, dt * 5), PLEIN[i], f);
            Formes.disque(vc, m, x + MARGE + 1.5f, ly + 2.4f, 1.3f, Palette.argb(rgb, ease), Formes.pixel());
            Formes.rect(vc, m, bx0, ly + 5.75f, bx1, ly + 6.25f, Palette.argb(0xFFFFFF, Math.round(26 * ease)));
            if (PLEIN[i] > .002f) Formes.rect(vc, m, bx0, ly + 5.75f, bx0 + (bx1 - bx0) * PLEIN[i], ly + 6.25f, Palette.argb(rgb, ease));
        }
        g.flush();
        TITRE.ajouter(g, x + MARGE, y + 5.5f, Palette.argb(Bandeau.TEXTE, ease), TexteHud.GAUCHE, true);
        DEPART.ajouter(g, x + lw - MARGE, y + 5.5f, Palette.argb(c.depart() <= 180 ? Bandeau.ALERTE : Bandeau.ATTENUE, ease), TexteHud.DROITE, true);
        for (int i = 0; i < n; i++) {
            CargoMod.Caisses.Caisse k = c.caisses()[i];
            float ly = y + 11.5f + i * LIGNE + 2.4f;
            NOMS[i].ajouter(g, x + MARGE + 5, ly, Palette.argb(k.etat() == CargoMod.Caisses.FERMEE ? Bandeau.ATTENUE : Bandeau.TEXTE, ease), TexteHud.GAUCHE, true);
            TEMPS[i].ajouter(g, x + lw - MARGE, ly, Palette.argb(k.etat() == CargoMod.Caisses.FERMEE ? Bandeau.ATTENUE : couleur(k), ease), TexteHud.DROITE, true);
        }
        g.flush();
    }

    private static int couleur(CargoMod.Caisses.Caisse k) {
        return switch (k.etat()) {
            case CargoMod.Caisses.OUVERTE -> Bandeau.OR;
            case CargoMod.Caisses.CONTESTEE -> Bandeau.DANGER;
            case CargoMod.Caisses.TENUE -> k.mienne() ? Bandeau.OK : AUTRE;
            default -> Bandeau.FAIBLE;
        };
    }

    private static String duree(int s) {
        return s / 60 + ":" + (s % 60 < 10 ? "0" : "") + s % 60;
    }
}
