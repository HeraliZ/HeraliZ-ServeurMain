package com.dayzhotbar.client;

import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.client.gui.overlay.IGuiOverlay;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Vie, nourriture, armure et air : deux barres ({@link Barres}, depuis le 28/12), ou, avec {@code gaugeStyle = "COEURS"}, en vrais pixels de Minecraft (24/12, choix du propriétaire : « garder un UI un peu Minecraft, genre avec les cœurs »), à la
 * place exacte de ceux du jeu, avec le nombre au bout de chaque rangée : un cœur vaut 10 points de vie, le nombre dit le reste.
 * <ul>
 *     <li>Dix cœurs, dix boîtes de conserve, demi-signes ; l'armure au-dessus de la vie, les bulles au-dessus de la nourriture.</li>
 *     <li>Coup reçu : contours blancs qui clignotent, vie perdue en pâle pendant une seconde. Très bas : la rangée tremble, le nombre passe au rouge.</li>
 *     <li>Couleur des cœurs : poison, flétri, gelé, saignement (avec ses gouttes) ; vie en plus : cœurs dorés au-dessus.</li>
 *     <li>Mêmes hauteurs que Minecraft ({@code leftHeight}, {@code rightHeight}) : ce que d'autres mods empilent au-dessus reste à sa place.</li>
 * </ul>
 * Dessinés seulement quand Minecraft allait dessiner les siens (écran plein, créatif, cinématique : rien). Un seul envoi à la carte graphique, plus les
 * nombres ; aucun objet créé à chaque image. L'expérience ne sert à rien sur le serveur : sa barre n'est pas montrée.
 */
public final class Coeurs implements IGuiOverlay {
    private static final int POISON = 1, FLETRI = 2, GELE = 3, SAIGNE = 4, OR = 5, PERDU = 6;
    /** Colonnes de l'image : boîte, boîte malade, gilet. */
    private static final int BOITE = 7, MALADE = 8, GILET = 9;
    private static final int BLANC = 0xFFFFFFFF, ROUGE = 0xFFFF5555;
    private static final ResourceLocation SAIGNEMENT = new ResourceLocation("geckolib", "bleeding");
    private static final long PERTE_MS = 1000, SOIN_MS = 500, BATTEMENT_MS = 150;

    /** Hauteur de chaque rangée demandée à cette image, -1 si Minecraft ne l'allait pas dessiner. */
    private int yVie = -1, yOr = -1, yArmure = -1, yFaim = -1, yAir = -1;
    private float vie = -1f;
    /** Demi-cœurs d'avant le coup, encore montrés en pâle ; fin du clignotement ; dernier changement. */
    private int avant;
    private long clignote, change;
    private MobEffect saignement;
    private boolean saignementCherche;

    /** Vrai si cet élément de Minecraft est remplacé par le nôtre (à annuler) ; prend sa place dans la pile. */
    boolean remplace(RenderGuiOverlayEvent.Pre e, ForgeGui gui) {
        ResourceLocation id = e.getOverlay().id();
        if (id.equals(VanillaGuiOverlay.EXPERIENCE_BAR.id())) return true;
        boolean vieId = id.equals(VanillaGuiOverlay.PLAYER_HEALTH.id()), armureId = id.equals(VanillaGuiOverlay.ARMOR_LEVEL.id()), faimId = id.equals(VanillaGuiOverlay.FOOD_LEVEL.id());
        if (!vieId && !armureId && !faimId && !id.equals(VanillaGuiOverlay.AIR_LEVEL.id())) return false;
        if (!gui.shouldDrawSurvivalElements() || !(gui.getMinecraft().getCameraEntity() instanceof Player p)) return true;
        int h = e.getWindow().getGuiScaledHeight();
        if (vieId) {
            yVie = h - gui.leftHeight;
            gui.leftHeight += 10;
            if (p.getAbsorptionAmount() > 0f) {
                yOr = h - gui.leftHeight;
                gui.leftHeight += 10;
            }
        } else if (armureId) {
            if (p.getArmorValue() <= 0) return true;
            yArmure = h - gui.leftHeight;
            gui.leftHeight += 10;
        } else if (faimId) {
            yFaim = h - gui.rightHeight;
            gui.rightHeight += 10;
        } else if (p.isEyeInFluid(FluidTags.WATER) || p.getAirSupply() < p.getMaxAirSupply()) {
            yAir = h - gui.rightHeight;
            gui.rightHeight += 10;
        }
        return true;
    }

    @Override
    public void render(ForgeGui gui, GuiGraphics g, float partialTick, int width, int height) {
        int hVie = yVie, hOr = yOr, hArmure = yArmure, hFaim = yFaim, hAir = yAir;
        yVie = yOr = yArmure = yFaim = yAir = -1;
        if (hVie < 0 && hFaim < 0 && hArmure < 0 && hAir < 0) return;
        Minecraft mc = gui.getMinecraft();
        if (mc.options.hideGui || !(mc.getCameraEntity() instanceof Player p)) return;
        gui.setupOverlayRenderState(true, false);
        int gauche = width / 2 - 91, droite = width / 2 + 91, tick = p.tickCount;
        float max = Math.max(1f, p.getMaxHealth()), v = Mth.clamp(p.getHealth() / max, 0f, 1f);
        int faim = Mth.clamp(p.getFoodData().getFoodLevel(), 0, 20), coeurs = demis(v);
        long m = Util.getMillis();
        if (vie < 0f || m < change) avant = coeurs;
        else if (v < vie - 0.001f) {
            if (m - change > PERTE_MS) avant = demis(vie);
            clignote = m + PERTE_MS;
            change = m;
        } else if (v > vie + 0.001f) {
            clignote = Math.max(clignote, m + SOIN_MS);
            change = m;
        }
        if (m - change > PERTE_MS || avant < coeurs) avant = coeurs;
        vie = v;
        boolean blanc = m < clignote && (clignote - m) / BATTEMENT_MS % 2 == 1, bas = coeurs <= 4, affame = faim <= 3;
        int teinte = couleur(p);
        if (HotbarConfig.GAUGE_STYLE.get() == HotbarConfig.Style.BARRES) {
            int cases = height - 22;
            float air = hAir >= 0 ? Mth.clamp(p.getAirSupply() / (float) Math.max(1, p.getMaxAirSupply()), 0f, 1f) : -1f;
            float or = hOr >= 0 ? Math.min(1f, p.getAbsorptionAmount() / max) : 0f, part = v > 0f ? Math.max(0.01f, v) : 0f;
            Pixels.debut(g);
            Barres.dessiner(width / 2, cases, (float) Math.tan(Math.toRadians(HotbarConfig.SKEW.get())), hVie >= 0 ? part : -1f, avant > coeurs ? avant / 20f : 0f, or,
                    hFaim >= 0 ? faim / 20f : -1f, hArmure >= 0 ? Mth.clamp(p.getArmorValue(), 0, 20) / 20f : 0f, air, teinte, p.hasEffect(MobEffects.HUNGER), blanc);
            Pixels.fin();
            Barres.nombres(g, mc.font, width / 2, cases, hVie >= 0 ? (v > 0f ? Math.max(1, Math.round(v * 100f)) : 0) : -1, hFaim >= 0 ? faim * 5 : -1, bas ? ROUGE : BLANC, affame ? ROUGE : BLANC);
            g.flush();
            return;
        }

        Pixels.debut(g);
        if (hArmure >= 0) {
            int a = Mth.clamp(p.getArmorValue(), 0, 20);
            for (int i = 0; i < 10; i++) signe(gauche + i * 8, hArmure, 27, GILET, a - i * 2);
        }
        if (hVie >= 0) {
            int bond = p.hasEffect(MobEffects.REGENERATION) ? tick % 25 : -1;
            for (int i = 0; i < 10; i++) {
                int x = gauche + i * 8, y = hVie + (bas ? tremble(tick, i) : 0) - (i == bond ? 2 : 0);
                Pixels.poser(x, y, blanc ? 9 : 0, 0, 9, 9);
                if (avant > coeurs && avant > i * 2) Pixels.poser(x, y, PERDU * 9, avant == i * 2 + 1 ? 18 : 9, 9, 9);
                if (coeurs > i * 2) Pixels.poser(x, y, teinte * 9, coeurs == i * 2 + 1 ? 18 : 9, 9, 9);
            }
            if (teinte == SAIGNE) {
                Pixels.poser(gauche + 4, hVie + 7 + tick / 6 % 3, 90, 9, 2, 5);
                if (coeurs > 6) Pixels.poser(gauche + 28, hVie + 7 + (tick + 9) / 6 % 3, 90, 9, 2, 5);
            }
        }
        if (hOr >= 0) {
            int or = Math.max(1, demis(Math.min(1f, p.getAbsorptionAmount() / max)));
            for (int i = 0; i * 2 < or; i++) signe(gauche + i * 8, hOr, 0, OR, or - i * 2);
        }
        if (hFaim >= 0) {
            int boite = p.hasEffect(MobEffects.HUNGER) ? MALADE : BOITE;
            for (int i = 0; i < 10; i++) signe(droite - 9 - i * 8, hFaim + (affame ? tremble(tick, i + 20) : 0), 18, boite, faim - i * 2);
        }
        if (hAir >= 0) {
            int air = Math.max(0, p.getAirSupply()), plein = p.getMaxAirSupply(), bulles = Mth.ceil((air - 2) * 10f / plein), eclats = Mth.ceil(air * 10f / plein) - bulles;
            for (int i = 0; i < bulles + eclats; i++) Pixels.poser(droite - 9 - i * 8, hAir, i < bulles ? 36 : 45, 0, 9, 9);
        }
        Pixels.fin();

        Font font = mc.font;
        if (hVie >= 0) {
            FormattedCharSequence t = Nombres.texte(v > 0f ? Math.max(1, Math.round(v * 100f)) : 0);
            Nombres.ecrire(g, font, t, gauche - 3 - font.width(t), hVie + 1, bas ? ROUGE : BLANC);
        }
        if (hFaim >= 0) Nombres.ecrire(g, font, Nombres.texte(faim * 5), droite + 4, hFaim + 1, affame ? ROUGE : BLANC);
        if (hVie >= 0 || hFaim >= 0) g.flush();
    }

    /** Un signe : son fond vide, puis ce qui reste (2 et plus : entier, 1 : moitié). */
    private static void signe(int x, int y, int fond, int colonne, int reste) {
        Pixels.poser(x, y, fond, 0, 9, 9);
        if (reste > 0) Pixels.poser(x, y, colonne * 9, reste == 1 ? 18 : 9, 9, 9);
    }

    private static int demis(float part) {
        return part <= 0f ? 0 : Math.max(1, Math.round(part * 20f));
    }

    /** 0 ou 1 pixel plus bas, au hasard à chaque tick. */
    private static int tremble(int tick, int i) {
        int n = tick * 374761393 + i * 668265263;
        n = (n ^ n >>> 13) * 1274126177;
        return n >>> 16 & 1;
    }

    private int couleur(Player p) {
        if (p.hasEffect(MobEffects.POISON)) return POISON;
        if (p.hasEffect(MobEffects.WITHER)) return FLETRI;
        if (p.isFullyFrozen()) return GELE;
        if (!saignementCherche) {
            saignementCherche = true;
            saignement = ForgeRegistries.MOB_EFFECTS.containsKey(SAIGNEMENT) ? ForgeRegistries.MOB_EFFECTS.getValue(SAIGNEMENT) : null;
        }
        return saignement != null && p.hasEffect(saignement) ? SAIGNE : 0;
    }
}
