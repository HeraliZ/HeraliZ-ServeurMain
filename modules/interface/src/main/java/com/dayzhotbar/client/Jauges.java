package com.dayzhotbar.client;

import fr.heraliz.noyau.AffichageConfig;
import fr.heraliz.noyau.client.kit.ImageGardee;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.client.gui.overlay.IGuiOverlay;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;

import java.util.Arrays;

/**
 * Vie, faim, armure et air au-dessus de la barre d'objets, à la place des cœurs, des gigots et de la barre d'expérience de
 * Minecraft (l'expérience ne sert à rien sur le serveur). 24/12, demande du propriétaire (« retravaille la barre de pv et de
 * bouffe ») : tracées à la craie comme les cases ({@link JaugeArt}), couleurs passées, cœur et boîte de conserve.
 * <ul>
 *     <li>vie à gauche, de 0 à 100, qui se vide vers la gauche ; ce qu'on vient de perdre reste clair un instant puis fond, et le
 *     cadre rougit ; sous 30, le cadre bat ; verte empoisonné, grise flétri, bleue gelé ; filet doré : vie en plus ;</li>
 *     <li>faim à droite, en miroir ; sous 30, le cadre bat ;</li>
 *     <li>filet gris bleu au-dessus de la vie : armure ; filet cyan au-dessus de la faim : air, sous l'eau seulement.</li>
 * </ul>
 * Dessinées seulement quand Minecraft allait dessiner ses cœurs (écran plein, machine du casino, créatif : rien). Mouvement en
 * temps réel, aucun objet créé à chaque image. Réglage : {@code gauges} de {@code config/dayzhotbar-client.toml}.
 * <p>24/12, images par seconde : tant que rien ne bouge, elles sont reprises d'une petite image ({@link ImageGardee}) au lieu d'être repeintes couche par
 * couche. Dès qu'une valeur ou une couleur bouge (coup reçu, soin, faim, cadre qui bat sous 30), elles sont dessinées directement : jamais en retard.
 * Retour au dessin direct : {@code jauges_gardees} de heraliz_affichage-server.toml.
 */
public final class Jauges implements IGuiOverlay {
    private static final int LARGEUR = 9 * 20, HAUT_BARRE = 22;
    private static final int FOND = 0x0E0F0F, TRAIT = 0x8F8B82, ALERTE = 0xE2574A, OS = 0xE9E4D6;
    private static final int VIE = 0xA8382E, FAIM = 0xB8883A, ARMURE = 0x8FA3B5, AIR = 0x5FB4CC, PERTE = 0xE8CDBD, OR = 0xE0B44A;
    private static final int POISON = 0x768F33, FLETRI = 0x5C5A5E, GEL = 0x8CBFD2, FAIM_MALADE = 0x84843A;
    /** Milieu des capitales sous le point de dessin (DM Sans gras 6,5 du noyau). */
    static final float MILIEU_TEXTE = 1.17f;
    static final Style POLICE = Style.EMPTY.withFont(new ResourceLocation("heraliz_noyau", "hud_mini_gras"));
    private static final FormattedCharSequence[] NOMBRES = new FormattedCharSequence[101];

    /** Minecraft allait dessiner ses cœurs à cette image. */
    private boolean demande;
    private long avant, perteDepuis;
    private float vie = -1f, trace, faim = -1f, armure, air = 1f, vueArmure, vueAir, choc;
    private final JaugeAtlas craie = new JaugeAtlas();

    /** Faux : dessin direct à chaque image (HeraliZ Capture compare les deux). */
    static boolean gardees = true;
    /** Place de l'image autour des jauges : à gauche et à droite, puis sa hauteur et son écart au-dessus d'elles. */
    private static final int COTE = 6, H_IMAGE = 16;
    private static final float DESSUS = 4.5f;
    /** Tout ce dont dépend le dessin, à l'image d'avant et à celle-ci. */
    private float[] dernier = new float[15], etat = new float[15];
    private Object cellules;
    private ImageGardee image;
    private int totalImage;
    private float inclinaison;
    private boolean aRefaire = true;

    /** Vrai si cet élément de Minecraft est remplacé par les jauges (à annuler) ; garde les places des autres affichages. */
    boolean remplace(RenderGuiOverlayEvent.Pre e, ForgeGui gui) {
        ResourceLocation id = e.getOverlay().id();
        if (id.equals(VanillaGuiOverlay.PLAYER_HEALTH.id())) {
            demande = gui.shouldDrawSurvivalElements();
            if (demande) gui.leftHeight += 11;
            return true;
        }
        if (id.equals(VanillaGuiOverlay.FOOD_LEVEL.id())) {
            if (gui.shouldDrawSurvivalElements()) gui.rightHeight += 11;
            return true;
        }
        if (id.equals(VanillaGuiOverlay.AIR_LEVEL.id())) {
            if (vueAir > 0.05f) gui.rightHeight += 6;
            return true;
        }
        return id.equals(VanillaGuiOverlay.ARMOR_LEVEL.id()) || id.equals(VanillaGuiOverlay.EXPERIENCE_BAR.id());
    }

    @Override
    public void render(ForgeGui gui, GuiGraphics g, float partialTick, int width, int height) {
        if (!demande) return;
        demande = false;
        Minecraft mc = gui.getMinecraft();
        if (mc.options.hideGui || !(mc.getCameraEntity() instanceof Player p)) return;
        gui.setupOverlayRenderState(true, false);
        long m = Util.getMillis();
        float dt = Math.min(0.1f, (m - avant) / 1000f);
        avant = m;

        float max = Math.max(1f, p.getMaxHealth()), v = borne(p.getHealth() / max), f = borne(p.getFoodData().getFoodLevel() / 20f);
        if (vie < 0f || dt >= 0.1f && Math.abs(v - vie) > 0.5f) {      // première image, retour en jeu : la vraie valeur tout de suite
            vie = trace = v;
            faim = f;
        }
        if (v < vie - 0.004f) {
            perteDepuis = m;
            choc = 1f;
        }
        choc = vers(choc, 0f, dt, 6f);
        vie = vers(vie, v, dt, 18f);
        if (trace < vie) trace = vie;
        else if (m - perteDepuis > 350) trace = vers(trace, vie, dt, 5f);
        faim = vers(faim, f, dt, 8f);
        int a = p.getArmorValue();
        armure = vers(armure, borne(a / 20f), dt, 8f);
        vueArmure = vers(vueArmure, a > 0 ? 1f : 0f, dt, 8f);
        air = vers(air, borne(p.getAirSupply() / (float) Math.max(1, p.getMaxAirSupply())), dt, 12f);
        vueAir = vers(vueAir, p.isEyeInFluid(FluidTags.WATER) || p.getAirSupply() < p.getMaxAirSupply() ? 1f : 0f, dt, 10f);

        float k = (float) Math.tan(Math.toRadians(HotbarConfig.SKEW.get()));
        int total = LARGEUR + 8 * HotbarConfig.SPACING.get(), gauche = width / 2 - total / 2;
        float y = height - HAUT_BARRE - 4.5f - JaugeArt.HAUTEUR;
        float bat = 0.5f + 0.5f * (float) Math.sin(m / 170.0), alerteV = Math.max(v < 0.3f ? 0.35f + 0.65f * bat : 0f, choc), alerteF = f < 0.3f ? 0.35f + 0.65f * bat : 0f;
        int cv = p.hasEffect(MobEffects.POISON) ? POISON : p.hasEffect(MobEffects.WITHER) ? FLETRI : p.isFullyFrozen() ? GEL : VIE;
        int cf = p.hasEffect(MobEffects.HUNGER) ? FAIM_MALADE : FAIM;
        float plus = borne(p.getAbsorptionAmount() / max);
        float[] e = etat;
        e[0] = vie;
        e[1] = trace;
        e[2] = faim;
        e[3] = armure;
        e[4] = vueArmure;
        e[5] = air;
        e[6] = vueAir;
        e[7] = choc;
        e[8] = plus;
        e[9] = alerteV;
        e[10] = alerteF;
        e[11] = cv;
        e[12] = cf;
        e[13] = Math.max(v > 0f ? 1 : 0, Math.round(v * 100f));
        e[14] = Math.round(f * 100f);
        boolean pareil = cellules == craie.cellules() && k == inclinaison && Arrays.equals(e, dernier);
        etat = dernier;
        dernier = e;
        inclinaison = k;
        if (!pareil) aRefaire = true;
        if (image == null) {
            totalImage = total;
            image = new ImageGardee(total + 2 * COTE, H_IMAGE, q -> dessiner(q, Minecraft.getInstance(), COTE, DESSUS, totalImage));
        }
        if (!pareil || !gardees || !AffichageConfig.jaugesGardees || total != totalImage) {
            dessiner(g, mc, gauche, y, total);
        } else {
            if (aRefaire) image.refaire();
            aRefaire = false;
            image.poser(g, gauche - COTE, y - DESSUS, 1f);
        }
        cellules = craie.cellules();
    }

    /** Les jauges dans l'état {@link #dernier}, celle de la vie en ({@code gauche}, {@code y}). */
    private void dessiner(GuiGraphics g, Minecraft mc, float gauche, float y, int total) {
        float[] e = dernier;
        float vie = e[0], trace = e[1], faim = e[2], armure = e[3], vueArmure = e[4], air = e[5], vueAir = e[6], choc = e[7], plus = e[8], alerteV = e[9], alerteF = e[10];
        int cv = (int) e[11], cf = (int) e[12];
        float l = JaugeArt.LARGEUR, xv = gauche + 0.5f, xf = gauche + total - 0.5f - l;
        craie.commencer(g, (float) mc.getWindow().getGuiScale(), inclinaison);
        // vie : de la gauche vers le milieu
        craie.entiere(JaugeArt.FOND, xv, y, argb(FOND, 0.6f));
        if (trace > vie + 0.002f) craie.bande(JaugeArt.FOND, xv, y, l * vie, l * trace, -1f, JaugeArt.HAUTEUR + 1f, argb(PERTE, 0.8f));
        if (vie > 0f) remplir(JaugeArt.FOND, xv, y, -1f, l * vie, l * vie, vie < 0.995f, melange(cv, ALERTE, 0.25f * choc));
        if (plus > 0f) craie.bande(JaugeArt.FOND, xv, y, -1f, l * plus, 0f, 1.6f, argb(OR, 0.95f));
        craie.entiere(JaugeArt.CADRE, xv, y, argb(melange(TRAIT, ALERTE, alerteV), 0.95f));
        // faim : en miroir
        craie.entiere(JaugeArt.FOND + 1, xf, y, argb(FOND, 0.6f));
        if (faim > 0f) remplir(JaugeArt.FOND + 1, xf, y, l * (1f - faim), l + 1f, l * (1f - faim), faim < 0.995f, cf);
        craie.entiere(JaugeArt.CADRE + 1, xf, y, argb(melange(TRAIT, ALERTE, alerteF), 0.95f));
        // armure et air : filets au-dessus
        if (vueArmure > 0.03f) filet(JaugeArt.FOND, xv, y, 0f, l * armure, ARMURE, vueArmure);
        if (vueAir > 0.03f) filet(JaugeArt.FOND + 1, xf, y, l * (1f - air), l, AIR, vueAir);
        // signes
        craie.signe(JaugeArt.COEUR, xv + 6.5f, y, argb(OS, 0.96f));
        craie.signe(JaugeArt.BOITE, xf + l - 6.5f, y, argb(OS, 0.96f));
        craie.finir();
        Font font = mc.font;
        float cy = y + JaugeArt.HAUTEUR / 2f;
        FormattedCharSequence nv = nombre((int) e[13]), nf = nombre((int) e[14]);
        ecrire(g, font, nv, xv + 11.5f, cy);
        ecrire(g, font, nf, xf + l - 11.5f - font.width(nf), cy);
    }

    /** Remplissage de {@code de} à {@code a}, avec un trait de craie au bout {@code bout} s'il n'est pas contre le cadre. */
    private void remplir(int cellule, float x, float y, float de, float a, float bout, boolean trait, int c) {
        craie.bande(cellule, x, y, de, a, -1f, JaugeArt.HAUTEUR + 1f, argb(c, 0.94f));
        if (trait) craie.bande(JaugeArt.BOUT, x + bout, y, -2.5f, 2.5f, -1f, JaugeArt.HAUTEUR + 1f, argb(vif(c, 0.28f), 0.85f));
    }

    /** Filet d'un point et demi au-dessus d'une jauge : sa piste, puis sa part pleine. */
    private void filet(int cellule, float x, float y, float de, float a, int c, float vue) {
        craie.bande(cellule, x, y - 5.6f, 0f, JaugeArt.LARGEUR, 2f, 3.6f, argb(FOND, 0.55f * vue));
        craie.bande(cellule, x, y - 5.6f, de, a, 2f, 3.6f, argb(c, 0.95f * vue));
    }

    private static void ecrire(GuiGraphics g, Font font, FormattedCharSequence t, float x, float cy) {
        float y = cy - MILIEU_TEXTE;
        g.drawString(font, t, x + 0.5f, y + 0.5f, 0x9A000000, false);
        g.drawString(font, t, x, y, 0xFF000000 | OS, false);
    }

    private static FormattedCharSequence nombre(int n) {
        int i = Math.max(0, Math.min(100, n));
        FormattedCharSequence t = NOMBRES[i];
        return t != null ? t : (NOMBRES[i] = Component.literal(Integer.toString(i)).withStyle(POLICE).getVisualOrderText());
    }

    private static float borne(float v) {
        return v < 0f ? 0f : Math.min(v, 1f);
    }

    private static float vers(float v, float cible, float dt, float vitesse) {
        float r = v + (cible - v) * (1f - (float) Math.exp(-vitesse * dt));
        return Math.abs(r - cible) < 0.002f ? cible : r;
    }

    private static int argb(int rgb, float alpha) {
        return Math.max(0, Math.min(255, Math.round(alpha * 255f))) << 24 | rgb & 0xFFFFFF;
    }

    private static int vif(int rgb, float t) {
        int r = rgb >> 16 & 0xFF, v = rgb >> 8 & 0xFF, b = rgb & 0xFF;
        return Math.round(r + (255 - r) * t) << 16 | Math.round(v + (255 - v) * t) << 8 | Math.round(b + (255 - b) * t);
    }

    private static int melange(int a, int b, float t) {
        return Math.round((a >> 16 & 0xFF) * (1f - t) + (b >> 16 & 0xFF) * t) << 16 | Math.round((a >> 8 & 0xFF) * (1f - t) + (b >> 8 & 0xFF) * t) << 8
                | Math.round((a & 0xFF) * (1f - t) + (b & 0xFF) * t);
    }
}
