package com.dayzhotbar.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.RenderType;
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
import org.joml.Matrix4f;

/**
 * Vie, faim, armure et air en jauges penchées, posées sur la barre d'objets (23/12, demande du propriétaire : interfaces plus
 * propres et plus fluides) à la place des cœurs, des gigots et de la barre d'expérience de Minecraft (l'expérience ne sert à
 * rien sur le serveur). Même largeur, même inclinaison que les cases.
 * <ul>
 *     <li>vie à gauche, de 0 à 100, qui se vide vers la gauche ; ce qu'on vient de perdre reste clair un instant puis fond ;
 *     sous 30, elle bat ; verte empoisonné, grise flétri, bleue gelé ; filet doré : vie en plus ;</li>
 *     <li>faim à droite, en miroir ; sous 30, elle bat ;</li>
 *     <li>filet gris bleu au-dessus de la vie : armure ; filet cyan au-dessus de la faim : air, sous l'eau seulement.</li>
 * </ul>
 * Dessinées seulement quand Minecraft allait dessiner ses cœurs (écran plein, machine du casino, créatif : rien). Mouvement en
 * temps réel, aucun objet créé à chaque image. Réglage : {@code gauges} de {@code config/dayzhotbar-client.toml}.
 */
public final class Jauges implements IGuiOverlay {
    private static final int LARGEUR = 9 * 20, HAUT_BARRE = 22, HAUTEUR = 6, MILIEU = 8;
    private static final int NOIR = 0x0B0C0E, VIE = 0xC23A2E, FAIM = 0xD2902A, ARMURE = 0x9DB4CC, AIR = 0x58C6E8, PERTE = 0xF3D6C6, OR = 0xF2C64B;
    private static final int POISON = 0x7C9C2E, FLETRI = 0x5C5A5E, GEL = 0x8CCFE6, FAIM_MALADE = 0x8A8A35;
    /** Milieu des capitales sous le point de dessin (DM Sans gras 6,5 du noyau). */
    private static final float MILIEU_TEXTE = 1.17f;
    private static final Style POLICE = Style.EMPTY.withFont(new ResourceLocation("heraliz_noyau", "hud_mini_gras"));
    private static final FormattedCharSequence[] NOMBRES = new FormattedCharSequence[101];

    /** Minecraft allait dessiner ses cœurs à cette image. */
    private boolean demande;
    private long avant, perteDepuis;
    private float vie = -1f, trace, faim = -1f, armure, air = 1f, vueArmure, vueAir;

    /** Vrai si cet élément de Minecraft est remplacé par les jauges (à annuler) ; garde les places des autres affichages. */
    boolean remplace(RenderGuiOverlayEvent.Pre e, ForgeGui gui) {
        ResourceLocation id = e.getOverlay().id();
        if (id.equals(VanillaGuiOverlay.PLAYER_HEALTH.id())) {
            demande = gui.shouldDrawSurvivalElements();
            if (demande) gui.leftHeight += 10;
            return true;
        }
        if (id.equals(VanillaGuiOverlay.FOOD_LEVEL.id())) {
            if (gui.shouldDrawSurvivalElements()) gui.rightHeight += 10;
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
        if (v < vie - 0.004f) perteDepuis = m;
        vie = vers(vie, v, dt, 18f);
        if (trace < vie) trace = vie;
        else if (m - perteDepuis > 350) trace = vers(trace, vie, dt, 5f);
        faim = vers(faim, f, dt, 8f);
        int a = p.getArmorValue();
        armure = vers(armure, borne(a / 20f), dt, 8f);
        vueArmure = vers(vueArmure, a > 0 ? 1f : 0f, dt, 8f);
        air = vers(air, borne(p.getAirSupply() / (float) Math.max(1, p.getMaxAirSupply())), dt, 12f);
        vueAir = vers(vueAir, p.isEyeInFluid(FluidTags.WATER) || p.getAirSupply() < p.getMaxAirSupply() ? 1f : 0f, dt, 10f);

        float k = (float) Math.tan(Math.toRadians(HotbarConfig.SKEW.get())), axe = height - 12f;
        int total = LARGEUR + 8 * HotbarConfig.SPACING.get(), x0 = width / 2 - total / 2, x3 = x0 + total, moitie = (total - MILIEU) / 2;
        float y1 = height - HAUT_BARRE - 3f, y0 = y1 - HAUTEUR;
        float bat = 0.5f + 0.5f * (float) Math.sin(m / 170.0);

        int cv = p.hasEffect(MobEffects.POISON) ? POISON : p.hasEffect(MobEffects.WITHER) ? FLETRI : p.isFullyFrozen() ? GEL : VIE;
        int cf = p.hasEffect(MobEffects.HUNGER) ? FAIM_MALADE : FAIM;
        float alerteV = v < 0.3f ? bat : 0f, alerteF = f < 0.3f ? bat : 0f;

        // vie : de la gauche vers le milieu
        cadre(g, k, axe, x0, y0, x0 + moitie, y1, cv, alerteV);
        float w = moitie - 2f;
        if (trace > vie + 0.002f) boite(g, k, axe, x0 + 1 + w * vie, y0 + 1, x0 + 1 + w * trace, y1 - 1, argb(PERTE, 0.75f), argb(PERTE, 0.55f));
        plein(g, k, axe, x0 + 1, y0 + 1, x0 + 1 + w * vie, y1 - 1, cv, alerteV);
        float plus = borne(p.getAbsorptionAmount() / max);
        if (plus > 0f) boite(g, k, axe, x0 + 1, y0 + 1, x0 + 1 + w * plus, y0 + 2, argb(OR, 0.95f), argb(OR, 0.95f));
        // faim : en miroir
        cadre(g, k, axe, x3 - moitie, y0, x3, y1, cf, alerteF);
        plein(g, k, axe, x3 - 1 - w * faim, y0 + 1, x3 - 1, y1 - 1, cf, alerteF);
        // armure et air : filets au-dessus
        if (vueArmure > 0.03f) filet(g, k, axe, x0, y0 - 3f, x0 + moitie, x0 + moitie * armure, x0, ARMURE, vueArmure);
        if (vueAir > 0.03f) filet(g, k, axe, x3 - moitie, y0 - 3f, x3, x3, x3 - moitie * air, AIR, vueAir);
        // signes : croix de soin, fourchette
        float cy = (y0 + y1) / 2f, xv = pente(x0 + 4.5f, cy, k, axe), xf = pente(x3 - 4.5f, cy, k, axe);
        g.flush();
        signe(g, xv - 0.6f, cy - 1.8f, xv + 0.6f, cy + 1.8f);
        signe(g, xv - 1.8f, cy - 0.6f, xv + 1.8f, cy + 0.6f);
        for (int i = -1; i <= 1; i++) signe(g, xf + i * 1.25f - 0.35f, cy - 2f, xf + i * 1.25f + 0.35f, cy - 0.2f);
        signe(g, xf - 1.6f, cy - 0.5f, xf + 1.6f, cy + 0.2f);
        signe(g, xf - 0.35f, cy, xf + 0.35f, cy + 2.1f);
        g.flush();
        Font font = mc.font;
        FormattedCharSequence nv = nombre(Math.max(v > 0f ? 1 : 0, Math.round(v * 100f))), nf = nombre(Math.round(f * 100f));
        ecrire(g, font, nv, xv + 4f, cy);
        ecrire(g, font, nf, xf - 4f - font.width(nf), cy);
    }

    // ------------------------------------------------------------------ dessin (tout est penché autour du milieu de la barre d'objets)
    private static void cadre(GuiGraphics g, float k, float axe, float x0, float y0, float x1, float y1, int c, float alerte) {
        boite(g, k, axe, x0, y0, x1, y1, argb(NOIR, 0.62f), argb(NOIR, 0.72f));
        if (alerte > 0f) boite(g, k, axe, x0, y0, x1, y1, argb(c, 0.28f * alerte), argb(c, 0.28f * alerte));
        boite(g, k, axe, x0, y0, x1, y0 + 0.5f, argb(0xFFFFFF, 0.14f), argb(0xFFFFFF, 0.14f));
    }

    private static void plein(GuiGraphics g, float k, float axe, float x0, float y0, float x1, float y1, int c, float alerte) {
        if (x1 - x0 < 0.2f) return;
        boite(g, k, axe, x0, y0, x1, y1, argb(vif(c, 0.16f + 0.30f * alerte), 0.96f), argb(sombre(c, 0.74f), 0.96f));
        boite(g, k, axe, x0, y0, x1, y0 + 0.5f, argb(vif(c, 0.5f), 0.7f), argb(vif(c, 0.5f), 0.7f));
    }

    /** Filet de 2 : piste de x0 à x1, rempli de {@code de} à {@code a}. */
    private static void filet(GuiGraphics g, float k, float axe, float x0, float y, float x1, float a, float de, int c, float vue) {
        boite(g, k, axe, x0, y, x1, y + 2f, argb(NOIR, 0.55f * vue), argb(NOIR, 0.55f * vue));
        boite(g, k, axe, Math.min(a, de), y, Math.max(a, de), y + 2f, argb(vif(c, 0.15f), 0.95f * vue), argb(sombre(c, 0.8f), 0.95f * vue));
    }

    private static float pente(float x, float y, float k, float axe) {
        return x + k * (axe - y);
    }

    private static void boite(GuiGraphics g, float k, float axe, float x0, float y0, float x1, float y1, int haut, int bas) {
        VertexConsumer b = g.bufferSource().getBuffer(RenderType.gui());
        Matrix4f m = g.pose().last().pose();
        b.vertex(m, pente(x0, y0, k, axe), y0, 0).color(haut >> 16 & 0xFF, haut >> 8 & 0xFF, haut & 0xFF, haut >>> 24).endVertex();
        b.vertex(m, pente(x0, y1, k, axe), y1, 0).color(bas >> 16 & 0xFF, bas >> 8 & 0xFF, bas & 0xFF, bas >>> 24).endVertex();
        b.vertex(m, pente(x1, y1, k, axe), y1, 0).color(bas >> 16 & 0xFF, bas >> 8 & 0xFF, bas & 0xFF, bas >>> 24).endVertex();
        b.vertex(m, pente(x1, y0, k, axe), y0, 0).color(haut >> 16 & 0xFF, haut >> 8 & 0xFF, haut & 0xFF, haut >>> 24).endVertex();
    }

    private static void signe(GuiGraphics g, float x0, float y0, float x1, float y1) {
        boite(g, 0f, 0f, x0, y0, x1, y1, 0xF2FFFFFF, 0xF2FFFFFF);
    }

    private static void ecrire(GuiGraphics g, Font font, FormattedCharSequence t, float x, float cy) {
        float y = cy - MILIEU_TEXTE;
        g.drawString(font, t, x + 0.5f, y + 0.5f, 0xA0000000, false);
        g.drawString(font, t, x, y, 0xFFFFFFFF, false);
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

    private static int sombre(int rgb, float t) {
        return Math.round((rgb >> 16 & 0xFF) * t) << 16 | Math.round((rgb >> 8 & 0xFF) * t) << 8 | Math.round((rgb & 0xFF) * t);
    }
}
