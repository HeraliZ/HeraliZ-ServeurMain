package fr.heraliz.casino.client;

import com.mojang.blaze3d.systems.RenderSystem;
import fr.heraliz.casino.client.screen.MachineScreen;
import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.casino.config.ClientConfig;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.machine.MachineType;
import fr.heraliz.grades.client.boutique.Trace;
import fr.heraliz.noyau.client.kit.Anim;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.client.gui.overlay.IGuiOverlay;

import java.util.Random;

/**
 * Annonce du resultat (24/12) : gagne en or, perdu en rouge, egalite en bleu, le montant en grand. Elle entre et sort en
 * douceur, en temps reel, au-dessus de la machine et jamais sur ce qui se joue (cartes, dalles, compteur, numeros : mesure
 * pour chaque plan de camera ; au plinko, dont la planche remplit la hauteur, elle se met a gauche). Elle ne bloque aucun
 * clic. Gros gain (10 fois la mise et plus) : quelques capsules tombent derriere elle.
 */
public final class WinOverlay implements IGuiOverlay {
    public static final WinOverlay INSTANCE = new WinOverlay();
    public static final int GAGNE = 0, PERDU = 1, EGALITE = 2;
    private static final int HAUT = 8, H = 50;
    private static final ResourceLocation[] CAPSULES = {new ResourceLocation("heralizcasino", "textures/item/jeton_10.png"),
            new ResourceLocation("heralizcasino", "textures/item/jeton_5.png")};
    /** Gains rapproches de la meme machine (deux mises encaissees ensemble) : une seule annonce, qui s'additionne. */
    private static final int ENSEMBLE_MS = 400;

    private static long depuis = -1, maj;
    private static int genre, machine;
    private static long montant, montre = -1, partiDe;
    private static float mult;
    private static String nom = "", sous = "", texte = "";
    private static final float[][] PLUIE = new float[22][4];
    private static final Random HASARD = new Random();

    private WinOverlay() {
    }

    /** Annonces allumees dans les reglages du joueur. */
    public static boolean actif() {
        return ClientConfig.WIN_OVERLAY.get();
    }

    /** Gain annonce par le serveur. */
    public static void show(long amount, float multiplier, int machine) {
        montrer(GAGNE, amount, multiplier, machine);
    }

    /** Montre un resultat ; faux si le joueur a coupe les annonces ou s'il n'y a rien a dire. */
    public static boolean montrer(int genre, long somme, float multiplicateur, int type) {
        if (!actif() || somme <= 0) return false;
        long t = Util.getMillis();
        boolean plinko = type == MachineType.PLINKO.ordinal();
        boolean suite = genre == GAGNE && WinOverlay.genre == GAGNE && machine == type && depuis >= 0
                && (t - maj < ENSEMBLE_MS || plinko && t - depuis < duree());
        partiDe = suite ? Math.max(0, montre) : 0;
        montant = suite ? montant + somme : somme;
        mult = suite ? Math.max(mult, multiplicateur) : multiplicateur;
        WinOverlay.genre = genre;
        machine = type;
        // une suite ne rejoue pas l'entree : le nombre repart d'ou il en etait
        depuis = suite ? t - 220 : t;
        maj = t;
        montre = -1;
        String m = type >= 0 && type < MachineType.values().length ? MachineType.values()[type].displayName().getString() : "";
        nom = I18n.get(genre == PERDU ? "overlay.heralizcasino.lose" : genre == EGALITE ? "overlay.heralizcasino.push"
                : mult >= 100 ? "overlay.heralizcasino.jackpot" : mult >= 10 ? "overlay.heralizcasino.big" : "overlay.heralizcasino.win");
        sous = genre == EGALITE ? I18n.get("overlay.heralizcasino.push_sub") : genre == GAGNE && mult > 0 ? MachineScreen.mult(mult) + (m.isEmpty() ? "" : " · " + m) : m;
        if (genre == GAGNE && mult >= 10) {
            for (float[] c : PLUIE) {
                c[0] = HASARD.nextFloat();
                c[1] = -HASARD.nextFloat() * 0.7f;
                c[2] = 0.4f + HASARD.nextFloat() * 0.5f;
                c[3] = HASARD.nextFloat() * 6.28f;
            }
        }
        return true;
    }

    private static int duree() {
        return genre == GAGNE ? mult >= 10 ? 3600 : 2700 : 1800;
    }

    /**
     * HUD : seulement quand aucun ecran de machine n'est ouvert. L'ecran ouvert dessine l'annonce lui-meme ({@link #dessiner}) :
     * HeraliZ Interface cache tout le HUD derriere nos ecrans, elle ne se voyait donc jamais en jouant (vu en vrai jeu, 24/12).
     */
    @Override
    public void render(ForgeGui gui, GuiGraphics g, float partialTick, int w, int h) {
        Minecraft mc = Minecraft.getInstance();
        if (!mc.options.hideGui && !(mc.screen instanceof MachineScreen<?>)) dessiner(g, w, h);
    }

    /** Annonce du moment, s'il y en a une, sur un ecran de w x h points. */
    public static void dessiner(GuiGraphics g, int w, int h) {
        if (depuis < 0) return;
        long ms = Util.getMillis() - depuis;
        int duree = duree();
        if (ms > duree) {
            depuis = -1;
            return;
        }
        boolean gagne = genre == GAGNE, gros = gagne && mult >= 10;
        if (gros) pluie(g, ms, duree, w, h);
        // ---- nombre : il monte vers sa valeur, puis ne bouge plus
        long n = gagne ? partiDe + Math.round((montant - partiDe) * (double) Anim.sortie(ms / 650f)) : montant;
        if (n != montre) {
            montre = n;
            texte = (gagne ? "+" : genre == PERDU ? "−" : "") + Chips.format(n);
        }
        int c = gagne ? Pinceau.OR : genre == PERDU ? 0xF0524F : Pinceau.BLEU;
        Police grand = gagne ? Police.GAIN : Police.PERTE;
        float ic = gagne ? 18 : 14, wn = grand.largeur(texte);
        // au plinko, a gauche de la planche (centree, large de 0,75 fois la hauteur de la vue)
        boolean cote = machine == MachineType.PLINKO.ordinal();
        float place = cote ? w / 2f - h * 0.374f - 8 : w - 250;
        float lw = Math.max(cote ? 120 : 160, Math.max(wn + ic + 46, Police.TEXTE.largeur(sous) + 26));
        if (cote) lw = Math.min(lw, place);
        float entree = Anim.sortie(ms / 200f), sortie = Anim.douce((duree - ms) / 260f), al = Math.min(entree, sortie);
        float x = Math.round(cote ? 6 + (place - lw) / 2f : (w - lw) / 2f), y = (cote ? Math.round(h * 0.3f) : HAUT) - (1 - entree) * 12 - (1 - sortie) * 8;
        g.flush();
        RenderSystem.enableBlend();
        RenderSystem.setShaderColor(1, 1, 1, Math.max(0.02f, al));
        if (gagne) Pinceau.lueur(g, x + lw / 2f, y + H / 2f, lw / 2f + 52, H / 2f + 44, c, gros ? 200 : 130);
        Pinceau.verre(g, x, y, lw, H, 238);
        Pinceau.degradeV(g, x + 1, y + 1, x + lw - 1, y + H * 0.72f, Pinceau.a(c, gagne ? 46 : 32), Pinceau.a(c, 0));
        float mi = x + lw / 2f;
        Pinceau.degradeH(g, x + 8, y, mi, y + 1.33f, Pinceau.a(c, 0), Pinceau.a(c, 255));
        Pinceau.degradeH(g, mi, y, x + lw - 8, y + 1.33f, Pinceau.a(c, 255), Pinceau.a(c, 0));
        if (gagne) reflet(g, x, y, lw, ms);
        Pinceau.texte(g, nom, mi, y + 9.5f, Police.ANNONCE, Pinceau.a(Pinceau.mix(c, 0xFFFFFF, 0.25f), 255), Pinceau.CENTRE);
        float cy = y + 26, tx = mi - (wn + ic + 5) / 2f;
        Pinceau.texte(g, texte, tx + ic + 5, cy, grand, Pinceau.a(gagne ? 0xFFE9A8 : genre == PERDU ? 0xFF908C : 0xFFFFFF, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, Police.TEXTE.tenir(sous, lw - 14), mi, y + H - 7.5f, Police.TEXTE, Pinceau.a(gagne ? 0xD9DDE4 : Pinceau.GRIS, 255), Pinceau.CENTRE);
        g.flush();
        Trace.image(g, CAPSULES[0], tx, cy - ic / 2f, ic, ic, 1);
        RenderSystem.setShaderColor(1, 1, 1, 1);
        RenderSystem.enableBlend();
    }

    /** Reflet qui traverse le panneau une seule fois, a l'arrivee du gain. */
    private static void reflet(GuiGraphics g, float x, float y, float lw, long ms) {
        float t = (ms - 160) / 620f;
        if (t <= 0 || t >= 1) return;
        float cx = x - 24 + (lw + 48) * Anim.douce(t), a = Math.max(x + 1, cx - 24), b = Math.min(x + lw - 1, cx), d = Math.min(x + lw - 1, cx + 24);
        if (b > a) Pinceau.degradeH(g, a, y + 1, b, y + H - 1, Pinceau.a(0xFFFFFF, 0), Pinceau.a(0xFFFFFF, 34));
        float b2 = Math.max(x + 1, cx);
        if (d > b2) Pinceau.degradeH(g, b2, y + 1, d, y + H - 1, Pinceau.a(0xFFFFFF, 34), Pinceau.a(0xFFFFFF, 0));
    }

    /** Capsules qui tombent en tournoyant ; elles s'effacent avant le bas de l'ecran, ou sont les boutons. */
    private static void pluie(GuiGraphics g, long ms, int duree, int w, int h) {
        float t = ms / 1000f, fin = Math.min(1, (duree - ms) / 500f);
        for (int i = 0; i < PLUIE.length; i++) {
            float[] c = PLUIE[i];
            float y = c[1] + t * c[2];
            if (y < -0.05f || y > 0.8f) continue;
            float al = fin * Math.min(1, (0.8f - y) / 0.25f), l = 13 * Math.max(0.12f, (float) Math.abs(Math.cos(t * 5 + c[3])));
            Trace.image(g, CAPSULES[i % 4 == 0 ? 1 : 0], c[0] * w - l / 2f, y * h - 6.5f, l, 13, al);
        }
    }
}
