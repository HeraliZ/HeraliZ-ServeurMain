package fr.heraliz.corps.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.corps.CorpsConfig;
import fr.heraliz.corps.client.kit.Ui;
import fr.heraliz.corps.entite.CorpsEntity;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import org.joml.Matrix4f;

import java.util.Locale;

/**
 * Petite carte sous le viseur quand on regarde un corps : « Corps de X », la cause (« Tué par Y »), le minuteur de
 * disparition (ou de protection), et un losange a la couleur du clan si le mort en etait. Les textes ne sont refaits que
 * quand la cible ou la seconde affichee change.
 * <p>23/12 : meme carte de verre que pour un joueur a terre (noyau, {@code CarteCible} de Reanimation) et meme fondu ; avant,
 * un gros panneau, le nom en capitales, et l'apparition d'un coup.
 */
final class HudCorps {
    private HudCorps() {
    }

    /** Sous le centre de l'ecran, marge interieure, milieu de la premiere ligne, pas entre deux lignes, place du losange. */
    private static final float DY = 14f, PAD = 7f, LIGNE_CY = 8.5f, PAS = 9.5f, LOSANGE = 9f;
    /** Largeur au plus de la cause de la mort. */
    private static final int CAUSE_MAX = 190;

    private static final Anim.Fondu FONDU = new Anim.Fondu();
    private static final TexteHud TITRE = new TexteHud(PoliceHud.TEXTE_GRAS), CAUSE = new TexteHud(PoliceHud.MINI), MINUTEUR = new TexteHud(PoliceHud.MINI);
    /** Ce que montre la carte (garde pendant sa sortie). */
    private static int cibleId = Integer.MIN_VALUE;
    private static long seconde = Long.MIN_VALUE;
    private static int couleurMinuteur;
    private static boolean clanAmi;

    static void rendre(ForgeGui gui, GuiGraphics g, float pt, int w, int h) {
        Minecraft mc = Minecraft.getInstance();
        CorpsEntity vise = CorpsConfig.hud && mc.screen == null && mc.level != null && mc.hitResult instanceof EntityHitResult r
                && r.getEntity() instanceof CorpsEntity c && !c.isRemoved() && mc.level.getGameTime() >= c.visibleDes() ? c : null;
        if (vise != null) lire(mc, vise);
        float a = FONDU.maj(vise != null);
        if (!FONDU.visible()) {
            cibleId = Integer.MIN_VALUE;
            return;
        }
        if (a <= 0f || mc.options.hideGui) return;
        boolean cause = !CAUSE.vide();
        float dx = clanAmi ? LOSANGE : 0f;
        float l = Math.max(TITRE.largeur() + dx, Math.max(cause ? CAUSE.largeur() : 0f, MINUTEUR.largeur())) + 2f * PAD;
        float ht = LIGNE_CY * 2f + (cause ? 2f : 1f) * PAS;
        float x = Formes.caler((w - l) / 2f), y = Formes.caler(h / 2f + DY), cy = y + LIGNE_CY;
        Matrix4f m = g.pose().last().pose();
        VertexConsumer vc = Formes.tampon(g);
        Formes.verre(vc, m, x, y, l, ht, Palette.VERRE_ALPHA, a);
        if (clanAmi) Formes.disque(vc, m, x + PAD + 2.5f, cy, 2.5f, Palette.argb(Ui.accent(), a), Formes.pixel());
        g.flush();
        TITRE.ajouter(g, x + PAD + dx, cy, Palette.argb(0xFFFFFF, a), TexteHud.GAUCHE, true);
        if (cause) CAUSE.ajouter(g, x + PAD, cy += PAS, Palette.argb(Palette.TEXTE, a), TexteHud.GAUCHE, true);
        MINUTEUR.ajouter(g, x + PAD, cy + PAS, Palette.argb(couleurMinuteur, a), TexteHud.GAUCHE, true);
        g.flush();
    }

    /** Textes de la carte pour ce corps (refaits seulement quand la cible ou la seconde change). */
    private static void lire(Minecraft mc, CorpsEntity c) {
        long maintenant = mc.level.getGameTime();
        boolean protege = c.protegeJusqua() > maintenant;
        long reste = Math.max(0, (protege ? c.protegeJusqua() : c.expire()) - maintenant) / 20;
        if (c.getId() == cibleId && reste == seconde) return;
        cibleId = c.getId();
        seconde = reste;
        clanAmi = c.clanAmi;
        TITRE.texte(Component.translatable("gui.heraliz_corps.titre", c.nom()).getString());
        CAUSE.texte(Ui.ellipsis(mc.font, c.cause().getString(), PoliceHud.MINI.id, CAUSE_MAX));
        String temps = String.format(Locale.ROOT, "%d:%02d", reste / 60, reste % 60);
        MINUTEUR.texte(Component.translatable(protege ? "hud.heraliz_corps.protege" : c.vide() ? "hud.heraliz_corps.vide" : "hud.heraliz_corps.disparait", temps).getString());
        couleurMinuteur = protege ? Palette.ALERTE : reste < 60 ? Palette.clair(Palette.DANGER, 0.45f) : Palette.ATTENUE;
    }
}
