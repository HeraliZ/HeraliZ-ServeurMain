package fr.heralisz.camo.client.kit;

import fr.heraliz.noyau.client.BadgeRarete;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.FormattedCharSequence;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.registries.RegistryObject;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Charte des interfaces (copie du kit de heralisz_clans) : police DM Sans (assets/heralisz_camo/font, licence OFL),
 * couleurs sobres, capitales espacees, filets, infobulles maison, panneaux « verre », pastilles, barres, tuiles.
 * Pas de cadres ni de boutons vanilla. Accent = couleur principale de la banniere du clan (neutre sans clan).
 */
public final class Ui {
    private Ui() {
    }

    /** DM Sans Medium (texte courant), Bold (titres, boutons), Medium petit corps (legendes). */
    public static final ResourceLocation FONT = new ResourceLocation("heralisz_camo", "ui"), BOLD = new ResourceLocation("heralisz_camo", "ui_bold"), SMALL = new ResourceLocation("heralisz_camo", "ui_small");

    public static final int TEXT = 0xECEEF2, MUTED = 0xA3A9B5, FAINT = 0x7E8591, DANGER = 0xFF6B6B, OK = 0x5FD08A;
    public static final int ACCENT_NEUTRE = 0x6FA8FF, OR = 0xE8C36A, AMBRE = 0xE8B34A;
    /** Fond des panneaux verre et son opacite. */
    public static final int VERRE = 0x0D0F14, VERRE_ALPHA = 200;
    /** Marges et espacements de la charte. */
    public static final int MARGE = 16, ESPACE = 8, ESPACE_L = 12;

    /** Police du mod economie (glyphe « jeton » U+E000) ; utilisee seulement si le mod est charge. */
    public static final ResourceLocation FONT_ECONOMIE = new ResourceLocation("heralisz_economie", "ui");
    public static final String GLYPHE_JETON = "";
    private static Boolean economie;

    /** Accent impose par un ecran ou un mode, -1 = aucun. */
    private static int accentForce = -1;
    /** Lecture de l'accent du clan par reflexion (pas de dependance au mod clans) ; null = pas encore cherche. */
    private static java.lang.reflect.Method accentClan;
    private static boolean accentClanAbsent;

    /**
     * Couleur d'accent courante : l'accent force s'il y en a un ({@link #forcerAccent}), sinon celle du clan du joueur
     * (mod heralisz_clans, lu par reflexion), neutre sinon.
     */
    public static int accent() {
        if (accentForce >= 0) return accentForce;
        if (!accentClanAbsent) {
            try {
                if (accentClan == null) accentClan = Class.forName("fr.heralisz.clans.client.ClientClans").getMethod("accent");
                return ((Number) accentClan.invoke(null)).intValue() & 0xFFFFFF;
            } catch (ReflectiveOperationException | LinkageError | RuntimeException ex) {
                accentClanAbsent = true;
            }
        }
        return ACCENT_NEUTRE;
    }

    /** Impose l'accent (RGB) ; -1 rend l'accent du clan. A remettre a -1 en fermant l'ecran. */
    public static void forcerAccent(int rgb) {
        accentForce = rgb < 0 ? -1 : rgb & 0xFFFFFF;
    }

    /** Joue un son d'interface maison (source UI), rien si le son n'est pas enregistre. */
    public static void son(RegistryObject<SoundEvent> son, float volume) {
        if (son != null && son.isPresent()) Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(son.get(), volume));
    }

    /** Vrai si le mod HeraliZ Economie est charge (son glyphe « jeton » est alors disponible). */
    public static boolean economiePresente() {
        if (economie == null) {
            try {
                economie = ModList.get() != null && ModList.get().isLoaded("heralisz_economie");
            } catch (Exception ex) {
                economie = false;
            }
        }
        return economie;
    }

    /** Mot de la monnaie : « jeton » / « jetons » (cles gui.jeton / gui.jetons). */
    public static String motJetons(long v) {
        return Component.translatable(Math.abs(v) == 1 ? "gui.jeton" : "gui.jetons").getString();
    }

    /** « 12 450 jetons » en texte brut (infobulles, capitales espacees). */
    public static String jetonsTexte(long v) {
        return nombre(v) + " " + motJetons(v);
    }

    /** « +1 200 jetons » / « -300 jetons » en texte brut. */
    public static String jetonsSigneTexte(long v) {
        return (v >= 0 ? "+" : "-") + nombre(Math.abs(v)) + " " + motJetons(v);
    }

    /**
     * Montant en jetons pour l'affichage : le nombre dans la police demandee suivi du glyphe « jeton » (police du mod
     * economie) si ce mod est present, sinon du mot « jetons ».
     */
    public static MutableComponent jetons(long v, ResourceLocation font) {
        MutableComponent c = lit(nombre(v), font);
        if (economiePresente()) c.append(lit(" " + GLYPHE_JETON, FONT_ECONOMIE));
        else c.append(lit(" " + motJetons(v), font));
        return c;
    }

    /** Montant signe en jetons (journal de la banque). */
    public static MutableComponent jetonsSigne(long v, ResourceLocation font) {
        MutableComponent c = lit((v >= 0 ? "+" : "-") + nombre(Math.abs(v)), font);
        if (economiePresente()) c.append(lit(" " + GLYPHE_JETON, FONT_ECONOMIE));
        else c.append(lit(" " + motJetons(v), font));
        return c;
    }

    /** Date courte d'un instant (ms epoch) : « 12:34 » aujourd'hui, « 28/09 » sinon. */
    public static String dateCourte(long epochMs, long maintenantMs) {
        ZoneId z = ZoneId.systemDefault();
        LocalDateTime d = LocalDateTime.ofInstant(Instant.ofEpochMilli(epochMs), z);
        LocalDate auj = LocalDateTime.ofInstant(Instant.ofEpochMilli(maintenantMs), z).toLocalDate();
        if (d.toLocalDate().equals(auj)) return String.format(Locale.ROOT, "%02d:%02d", d.getHour(), d.getMinute());
        return String.format(Locale.ROOT, "%02d/%02d", d.getDayOfMonth(), d.getMonthValue());
    }

    /** Petite pastille ronde-carree (interrupteur) : pleine a l'accent si active, creuse sinon. */
    public static void pastille(GuiGraphics g, int x, int y, int taille, int rgb, boolean active, boolean hover) {
        if (active) {
            soft(g, x, y, taille, taille, argb(rgb, hover ? 255 : 215));
            softOutline(g, x + 1, y + 1, taille - 2, taille - 2, argb(mix(rgb, 0xFFFFFF, 0.35f), 200));
        } else {
            soft(g, x, y, taille, taille, argb(0xFFFFFF, hover ? 22 : 10));
            softOutline(g, x + 1, y + 1, taille - 2, taille - 2, argb(0xFFFFFF, hover ? 90 : 40));
        }
    }

    /** Point d'etat (en ligne / hors ligne) de 5 px. */
    public static void point(GuiGraphics g, int x, int y, int rgb, int alpha) {
        g.fill(x + 1, y, x + 4, y + 5, argb(rgb, alpha));
        g.fill(x, y + 1, x + 5, y + 4, argb(rgb, alpha));
    }

    public static boolean french() {
        String code = Minecraft.getInstance().getLanguageManager().getSelected();
        return code != null && code.startsWith("fr");
    }

    public static MutableComponent lit(String s, ResourceLocation font) {
        return Component.literal(s).withStyle(st -> st.withFont(font));
    }

    public static MutableComponent tr(ResourceLocation font, String key, Object... args) {
        return Component.translatable(key, args).withStyle(st -> st.withFont(font));
    }

    /** Le composant dans une police (ses morceaux sans police propre en heritent). */
    public static MutableComponent in(Component c, ResourceLocation font) {
        return Component.empty().withStyle(st -> st.withFont(font)).append(c);
    }

    public static int argb(int rgb, int alpha) {
        return (Math.max(0, Math.min(255, alpha)) << 24) | (rgb & 0xFFFFFF);
    }

    public static int mix(int a, int b, float t) {
        int r = (int) (((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int g = (int) (((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = (int) ((a & 255) * (1 - t) + (b & 255) * t);
        return (r << 16) | (g << 8) | bl;
    }

    // ------------------------------------------------------------------ capitales espacees
    public static float spacedWidth(Font font, String s, ResourceLocation f, float spacing) {
        float w = 0;
        for (int i = 0; i < s.length(); i = s.offsetByCodePoints(i, 1)) {
            String ch = new String(Character.toChars(s.codePointAt(i)));
            w += font.getSplitter().stringWidth(lit(ch, f)) + spacing;
        }
        return Math.max(0, w - spacing);
    }

    /** Texte en capitales espacees ; x = bord gauche. */
    public static void spaced(GuiGraphics g, Font font, String s, ResourceLocation f, float x, float y, int argb, float spacing) {
        String up = s.toUpperCase(Locale.ROOT);
        float cx = x;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            String ch = new String(Character.toChars(up.codePointAt(i)));
            MutableComponent c = lit(ch, f);
            g.pose().pushPose();
            // Minecraft compte deux fois l'approche gauche d'une lettre TTF : on la retire une fois (espacement régulier)
            placer(g, cx - Encre.approche(up.codePointAt(i), f), y);
            // HeraliZ (opti) : lettres envoyées au tampon, dessinées en une fois après la boucle (g.drawString vidait le
            // tampon à chaque lettre : un appel de dessin par lettre, à chaque image)
            font.drawInBatch(c, 0, 0, argb, false, g.pose().last().pose(), g.bufferSource(), Font.DisplayMode.NORMAL, 0, 15728880);
            g.pose().popPose();
            cx += font.getSplitter().stringWidth(c) + spacing;
        }
        g.flush();
    }

    public static void spacedCentered(GuiGraphics g, Font font, String s, ResourceLocation f, float cx, float y, int argb, float spacing) {
        float w = spacedWidth(font, s.toUpperCase(Locale.ROOT), f, spacing);
        spaced(g, font, s, f, cx - w / 2f, y, argb, spacing);
    }

    /** Texte en capitales espacees aligne a droite (x = bord droit). */
    public static void spacedRight(GuiGraphics g, Font font, String s, ResourceLocation f, float xRight, float y, int argb, float spacing) {
        float w = spacedWidth(font, s.toUpperCase(Locale.ROOT), f, spacing);
        spaced(g, font, s, f, xRight - w, y, argb, spacing);
    }

    /**
     * Place le texte sur le point d'écran le plus proche (repris du kit des Caisses 2.18.0) : nos lettres sont lissées
     * (heraliz_interface, PolicesNettes) ; à cheval sur deux points de l'écran elles sont floues, sur un point entier
     * elles sont nettes comme dans le créateur de personnage. Tient compte de la pose en cours.
     */
    public static void placer(GuiGraphics g, float x, float y) {
        org.joml.Matrix4f m = g.pose().last().pose();
        double s = Minecraft.getInstance().getWindow().getGuiScale();
        float ex = m.m00() * x + m.m30(), ey = m.m11() * y + m.m31();
        float rx = (float) (Math.round(ex * s) / s), ry = (float) (Math.round(ey * s) / s);
        float kx = m.m00() == 0 ? 1 : m.m00(), ky = m.m11() == 0 ? 1 : m.m11();
        g.pose().translate(x + (rx - ex) / kx, y + (ry - ey) / ky, 0);
    }

    // ------------------------------------------------------------------ centrage optique (Tactique 2.35.1)
    /** Polices du kit à leur vraie taille : gras 16 (titres, chiffres), gras 14 (noms), 8 (petites légendes). */
    public static final ResourceLocation GROS = new ResourceLocation("heralisz_camo", "ui_gros"), NOM = new ResourceLocation("heralisz_camo", "ui_nom"),
        MINI = new ResourceLocation("heralisz_camo", "ui_mini");

    /**
     * Milieu des capitales sous le point de dessin, en points d'interface. Minecraft 1.20.1 pose une lettre TTF à
     * y + ascendante + 2 × décalage du JSON − 3 (TrueTypeGlyphProvider : le décalage Y compte deux fois, dans la boîte
     * du glyphe de stb et dans bearingY = ascendante − haut + shift ; BakedGlyph : up − 3) ; DM Sans : ascendante 992 et
     * capitales 700 sur 1302 unités de hauteur, décalage 1, d'où taille × 0,49309 − 1. Vérifié par
     * outils/apercu_table_armurier.py (mêmes polices, même calcul).
     */
    public static float milieu(ResourceLocation f) {
        if (!"heralisz_camo".equals(f.getNamespace())) return 3.5f;
        return switch (f.getPath()) {
            case "ui", "ui_bold" -> 4.424f;
            case "ui_small" -> 3.438f;
            case "ui_gros" -> 6.889f;
            case "ui_nom" -> 5.903f;
            case "ui_mini" -> 2.945f;
            default -> 3.5f;
        };
    }

    /** Hauteur des capitales en points d'interface (DM Sans : taille × 0,53763). */
    public static float capitales(ResourceLocation f) {
        if (!"heralisz_camo".equals(f.getNamespace())) return 7f;
        return switch (f.getPath()) {
            case "ui", "ui_bold" -> 5.914f;
            case "ui_small" -> 4.839f;
            case "ui_gros" -> 8.602f;
            case "ui_nom" -> 7.527f;
            case "ui_mini" -> 4.301f;
            default -> 7f;
        };
    }

    /** Largeur exacte (en flottant, sans l'arrondi de Font.width). */
    public static float largeur(Font font, Component c) {
        return font.getSplitter().stringWidth(c);
    }

    /** Texte : bord gauche en x, milieu des capitales sur cy (police f), posé au point d'écran. */
    public static void gauche(GuiGraphics g, Font font, Component c, ResourceLocation f, float x, float cy, int argb) {
        g.pose().pushPose();
        placer(g, x, cy - milieu(f));
        g.drawString(font, c, 0, 0, argb, false);
        g.pose().popPose();
    }

    /** Texte centré sur (cx, cy) : ENCRE centrée (largeur exacte moins les approches des lettres), milieu des capitales. */
    public static void centre(GuiGraphics g, Font font, Component c, ResourceLocation f, float cx, float cy, int argb) {
        float[] e = Encre.de(c.getString(), f);
        gauche(g, font, c, f, cx - (largeur(font, c) + e[0] - e[1]) / 2f, cy, argb);
    }

    /** Texte : bord droit en xDroite, milieu des capitales sur cy. */
    public static void droite(GuiGraphics g, Font font, Component c, ResourceLocation f, float xDroite, float cy, int argb) {
        gauche(g, font, c, f, xDroite - largeur(font, c), cy, argb);
    }

    /** Capitales espacées : bord gauche en x, milieu des capitales sur cy. */
    public static void spacedMilieu(GuiGraphics g, Font font, String s, ResourceLocation f, float x, float cy, int argb, float spacing) {
        spaced(g, font, s, f, x, cy - milieu(f), argb, spacing);
    }

    /**
     * Capitales espacées centrées sur (cx, cy) : l'ENCRE est centrée (approches des lettres, {@link Encre}). Chaque lettre
     * est posée au point d'écran le plus proche : la 1re et la dernière peuvent sauter d'un point ensemble. On choisit
     * donc, parmi de petits décalages (au huitième de point d'écran) et de petites retouches de l'espacement (un
     * centième de point d'interface par intervalle, invisible), celui qui centre le mieux l'encre après la pose.
     * Même calcul dans outils/apercu_table_armurier.py (x_caps_centre).
     */
    public static void spacedCentre(GuiGraphics g, Font font, String s, ResourceLocation f, float cx, float cy, int argb, float spacing) {
        String up = s.toUpperCase(Locale.ROOT);
        int n = up.codePointCount(0, up.length());
        if (n == 0) return;
        float w = spacedWidth(font, up, f, spacing);
        float[] e = Encre.deCapitales(up, f);
        float av = font.getSplitter().stringWidth(lit(new String(Character.toChars(up.codePointBefore(up.length()))), f));
        double ech = Minecraft.getInstance().getWindow().getGuiScale();
        float lf = Encre.approche(up.codePointAt(0), f), ll = Encre.approche(up.codePointBefore(up.length()), f);
        float meilleurX = cx - (w + e[0] - e[1]) / 2f, meilleurEsp = spacing, ecart = Float.MAX_VALUE;
        for (int j : RETOUCHES) {
            float esp = spacing + j * 0.01f;
            float wj = w + (n - 1) * j * 0.01f, dern = wj - av;
            float x0 = cx - (wj + e[0] - e[1]) / 2f;
            for (int i : DECALAGES) {
                float xc = (float) (x0 + i / (8 * ech));
                float milieu = (point(xc - lf, ech) + lf + e[0] + point(xc + dern - ll, ech) + ll + av - e[1]) / 2f;
                float d = Math.abs(milieu - cx);
                if (d < ecart - 1e-4f) {
                    ecart = d;
                    meilleurX = xc;
                    meilleurEsp = esp;
                }
            }
        }
        spacedMilieu(g, font, s, f, meilleurX, cy, argb, meilleurEsp);
    }

    /** Ordre d'essai : sans retouche d'abord, puis de plus en plus loin. */
    private static final int[] RETOUCHES = {0, 1, -1, 2, -2, 3, -3}, DECALAGES = {0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7, 8, -8};

    /** Position posée au point d'écran (pose sans échelle). */
    private static float point(float v, double ech) {
        return (float) (Math.round(v * ech) / ech);
    }

    /** Texte centre sur cx (position arrondie au point d'ecran : net). */
    public static void centered(GuiGraphics g, Font font, Component c, float cx, float y, int argb) {
        g.pose().pushPose();
        placer(g, cx - font.width(c) / 2f, y);
        g.drawString(font, c, 0, 0, argb, false);
        g.pose().popPose();
    }

    public static void right(GuiGraphics g, Font font, Component c, float xRight, float y, int argb) {
        g.pose().pushPose();
        placer(g, xRight - font.width(c), y);
        g.drawString(font, c, 0, 0, argb, false);
        g.pose().popPose();
    }

    /** Texte coupe avec « … » s'il depasse la largeur. */
    public static String ellipsis(Font font, String s, ResourceLocation f, int maxWidth) {
        if (font.width(lit(s, f)) <= maxWidth) return s;
        String dots = "…";
        int dw = font.width(lit(dots, f));
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < s.length(); i = s.offsetByCodePoints(i, 1)) {
            String ch = new String(Character.toChars(s.codePointAt(i)));
            if (font.width(lit(sb + ch, f)) + dw > maxWidth) break;
            sb.append(ch);
        }
        return sb.toString().trim() + dots;
    }

    // ------------------------------------------------------------------ formes
    // <cadres> (bloc identique dans toutes les copies du kit : outils/copier_kit_ui.py --cadres ; ne pas le modifier ailleurs)
    /**
     * Cadres nets (28/12, « encadres pas propres ») : avant, le fond perdait une unite a chaque coin et le contour s'arretait
     * deux unites avant, donc en 1080p des traits de 3 points d'ecran separes par des trous de 3 a 6 points. Maintenant un
     * seul trait d'un point d'ecran (deux a partir de l'echelle 4,5), coins fermes, et le fond s'arrete exactement au
     * trait : les deux sont poses sur les memes points de l'ecran.
     * <p>Points d'ecran par unite ; 0 hors de l'ecran (texture d'un mur, monde, dessin tourne) : trait d'une unite.
     */
    private static float pointsParUnite(org.joml.Matrix4f m) {
        if (m.m01() != 0f || m.m10() != 0f || m.m00() <= 0f || m.m11() <= 0f) return 0f;
        float s = (float) net.minecraft.client.Minecraft.getInstance().getWindow().getGuiScale();
        org.joml.Matrix4f p = com.mojang.blaze3d.systems.RenderSystem.getProjectionMatrix();
        float reel = p.m00() * 0.5f * com.mojang.blaze3d.platform.GlStateManager.Viewport.width();
        return p.m33() == 1f && Math.abs(reel - s) <= 0.02f * s ? s : 0f;
    }

    /** Coordonnee posee sur un point entier de l'ecran ({@code k}, {@code t} : echelle et decalage de la pose). */
    private static float caler(float v, float k, float t, float s) {
        return s <= 0f ? v : (Math.round((k * v + t) * s) / s - t) / k;
    }

    /** Epaisseur d'un trait, en unites. */
    private static float epaisseur(float k, float s) {
        return s <= 0f ? 1f : Math.max(1, Math.round(s / 3f)) / (s * k);
    }

    /** Un trait fin se voit moins qu'un trait d'une unite : opacite relevee (10 % devient 19 %, 100 % reste 100 %). */
    private static int traitFin(int argb, float s) {
        if (s <= 0f) return argb;
        int a = argb >>> 24;
        return (a + a * (255 - a) / 255) << 24 | argb & 0xFFFFFF;
    }

    private static void plein(com.mojang.blaze3d.vertex.VertexConsumer vc, org.joml.Matrix4f m, float x0, float y0, float x1, float y1, int c) {
        int a = c >>> 24, r = c >> 16 & 255, v = c >> 8 & 255, b = c & 255;
        vc.vertex(m, x0, y0, 0f).color(r, v, b, a).endVertex();
        vc.vertex(m, x0, y1, 0f).color(r, v, b, a).endVertex();
        vc.vertex(m, x1, y1, 0f).color(r, v, b, a).endVertex();
        vc.vertex(m, x1, y0, 0f).color(r, v, b, a).endVertex();
    }

    /** Fond d'un cadre : rectangle plein, bords poses sur les points de l'ecran (les memes que {@link #softOutline}). */
    public static void soft(GuiGraphics g, int x, int y, int w, int h, int argb) {
        if (w <= 0 || h <= 0 || argb >>> 24 == 0) return;
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m);
        plein(g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui()), m, caler(x, m.m00(), m.m30(), s), caler(y, m.m11(), m.m31(), s),
                caler(x + w, m.m00(), m.m30(), s), caler(y + h, m.m11(), m.m31(), s), argb);
        g.flush();
    }

    /**
     * Contour ferme, un seul trait fin, au bord exterieur du rectangle (x - 1, y - 1, w + 2, h + 2) : pour un fond
     * {@code soft(x, y, w, h)}, appeler {@code softOutline(x + 1, y + 1, w - 2, h - 2)}.
     */
    public static void softOutline(GuiGraphics g, int x, int y, int w, int h, int argb) {
        if (w <= 0 || h <= 0 || argb >>> 24 == 0) return;
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m), ex = epaisseur(m.m00(), s), ey = epaisseur(m.m11(), s);
        float x0 = caler(x - 1, m.m00(), m.m30(), s), y0 = caler(y - 1, m.m11(), m.m31(), s);
        float x1 = caler(x + w + 1, m.m00(), m.m30(), s), y1 = caler(y + h + 1, m.m11(), m.m31(), s);
        int c = traitFin(argb, s);
        com.mojang.blaze3d.vertex.VertexConsumer vc = g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui());
        plein(vc, m, x0, y0, x1, y0 + ey, c);
        plein(vc, m, x0, y1 - ey, x1, y1, c);
        plein(vc, m, x0, y0 + ey, x0 + ex, y1 - ey, c);
        plein(vc, m, x1 - ex, y0 + ey, x1, y1 - ey, c);
        g.flush();
    }

    /** Eclat du bord haut d'un cadre (x, y, w) : pose sur son trait du haut, jamais un deuxieme trait en dessous. */
    public static void lisere(GuiGraphics g, int x, int y, int w, int argb) {
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m), y0 = caler(y, m.m11(), m.m31(), s);
        plein(g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui()), m, caler(x, m.m00(), m.m30(), s), y0,
                caler(x + w, m.m00(), m.m30(), s), y0 + epaisseur(m.m11(), s), argb);
        g.flush();
    }

    /** Filet horizontal, aussi fin que les cadres, qui s'efface vers les deux bouts (ou vers un seul) ; un seul dessin. */
    public static void hairline(GuiGraphics g, int x0, int x1, int y, int rgb, int alpha, boolean fadeLeft, boolean fadeRight) {
        if (x1 <= x0 || alpha <= 0) return;
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m), y0 = caler(y, m.m11(), m.m31(), s), y1 = y0 + epaisseur(m.m11(), s);
        int plein = traitFin(argb(rgb, alpha), s), a = plein >>> 24, r = rgb >> 16 & 255, v = rgb >> 8 & 255, b = rgb & 255;
        com.mojang.blaze3d.vertex.VertexConsumer vc = g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui());
        int n = fadeLeft || fadeRight ? 16 : 1, aa = fadeLeft ? 0 : a;
        float xa = x0;
        for (int i = 1; i <= n; i++) {
            float t = i / (float) n, k = fadeLeft && fadeRight ? 1 - Math.abs(t * 2 - 1) : fadeLeft ? t : fadeRight ? 1 - t : 1;
            int ab = Math.round(a * k * k * (3 - 2 * k));
            float xb = x0 + (x1 - x0) * t;
            vc.vertex(m, xa, y0, 0f).color(r, v, b, aa).endVertex();
            vc.vertex(m, xa, y1, 0f).color(r, v, b, aa).endVertex();
            vc.vertex(m, xb, y1, 0f).color(r, v, b, ab).endVertex();
            vc.vertex(m, xb, y0, 0f).color(r, v, b, ab).endVertex();
            xa = xb;
            aa = ab;
        }
        g.flush();
    }
    // </cadres>

    /**
     * Panneau « verre » : fond 0x0D0F14 a ~78 %, contour 1 px blanc a 10 %, lisere haut blanc a 16 %, coins adoucis.
     * (x, y, w, h) = rectangle exterieur.
     */
    public static void glass(GuiGraphics g, int x, int y, int w, int h) {
        glass(g, x, y, w, h, VERRE_ALPHA);
    }

    public static void glass(GuiGraphics g, int x, int y, int w, int h, int alpha) {
        soft(g, x, y, w, h, argb(VERRE, alpha));
        softOutline(g, x + 1, y + 1, w - 2, h - 2, argb(0xFFFFFF, 26));
        lisere(g, x, y, w, argb(0xFFFFFF, 41));
    }

    /** Fond plein ecran : degrade diagonal 0x8C000000 -> 0xB4000000 (le monde reste lisible). */
    public static void fond(GuiGraphics g, int w, int h) {
        int bands = 24;
        for (int i = 0; i < bands; i++) {
            int x0 = w * i / bands, x1 = w * (i + 1) / bands;
            float t = (i + 0.5f) / bands;
            int top = argb(0, (int) (0x8C + (0xB4 - 0x8C) * t * 0.5f)), bottom = argb(0, (int) (0x8C + (0xB4 - 0x8C) * (0.5f + t * 0.5f)));
            g.fillGradient(x0, 0, x1, h, top, bottom);
        }
    }

    /**
     * Pastille (etiquette) : texte en petites capitales espacees sur un fond teinte. Rend la largeur dessinee.
     */
    public static int chip(GuiGraphics g, Font font, String texte, int x, int y, int rgb) {
        int w = (int) spacedWidth(font, texte.toUpperCase(Locale.ROOT), SMALL, 0.6f) + 10, h = 11;
        soft(g, x, y, w, h, argb(rgb, 34));
        softOutline(g, x + 1, y + 1, w - 2, h - 2, argb(rgb, 90));
        // centré dans la pastille, à la largeur exacte et au milieu des capitales (Tactique 2.35.1)
        spacedCentre(g, font, texte, SMALL, x + w / 2f, y + h / 2f, argb(mix(rgb, 0xFFFFFF, 0.3f), 255), 0.6f);
        return w;
    }

    /** Barre de progression fine : piste blanche a 10 %, remplissage de la couleur. ratio 0..1. */
    public static void bar(GuiGraphics g, int x, int y, int w, int h, float ratio, int rgb) {
        g.fill(x, y, x + w, y + h, argb(0xFFFFFF, 22));
        int fw = Math.round(w * Math.max(0, Math.min(1, ratio)));
        if (fw > 0) g.fill(x, y, x + fw, y + h, argb(rgb, 235));
    }

    /** Tuile de statistique : gros chiffre en gras + legende en petites capitales espacees atténuees, sur verre leger. */
    public static void tile(GuiGraphics g, Font font, int x, int y, int w, int h, String valeur, String legende) {
        tile(g, font, x, y, w, h, lit(valeur, BOLD), legende);
    }

    /** Tuile dont la valeur est un composant (montant avec glyphe, par exemple). */
    public static void tile(GuiGraphics g, Font font, int x, int y, int w, int h, Component valeur, String legende) {
        soft(g, x, y, w, h, argb(0xFFFFFF, 8));
        softOutline(g, x + 1, y + 1, w - 2, h - 2, argb(0xFFFFFF, 14));
        g.pose().pushPose();
        g.pose().translate(x + 10, y + 8, 0);
        g.pose().scale(1.5f, 1.5f, 1);
        g.drawString(font, valeur, 0, 0, argb(TEXT, 255), false);
        g.pose().popPose();
        spaced(g, font, legende, SMALL, x + 10, y + h - 13, argb(MUTED, 255), 0.8f);
    }

    /** Texte en gras agrandi (gros chiffres). */
    public static void gros(GuiGraphics g, Font font, Component c, float x, float y, float echelle, int argb) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(echelle, echelle, 1);
        g.drawString(font, c, 0, 0, argb, false);
        g.pose().popPose();
    }

    /** Fond leger pour les petits ecrans (panneau du drapeau) : voile diagonal plus doux, le monde reste net. */
    public static void fondLeger(GuiGraphics g, int w, int h) {
        int bands = 16;
        for (int i = 0; i < bands; i++) {
            int x0 = w * i / bands, x1 = w * (i + 1) / bands;
            float t = (i + 0.5f) / bands;
            int top = argb(0, (int) (0x3C + (0x6E - 0x3C) * t * 0.5f)), bottom = argb(0, (int) (0x3C + (0x6E - 0x3C) * (0.5f + t * 0.5f)));
            g.fillGradient(x0, 0, x1, h, top, bottom);
        }
    }

    /** Titre de section en capitales espacees avec un filet qui s'efface a droite. */
    public static void section(GuiGraphics g, Font font, String titre, int x, int y, int w) {
        spaced(g, font, titre, SMALL, x, y, argb(MUTED, 255), 1.0f);
        int tw = (int) spacedWidth(font, titre.toUpperCase(Locale.ROOT), SMALL, 1.0f);
        hairline(g, x + tw + 8, x + w, y + Math.round(milieu(SMALL)), 0xFFFFFF, 40, false, true);
    }

    // ------------------------------------------------------------------ filets
    /** Bande horizontale qui s'efface vers ses deux bouts sur fade pixels. */
    public static void band(GuiGraphics g, int x0, int y0, int x1, int y1, int rgb, int alpha, int fade) {
        g.fill(x0 + fade, y0, x1 - fade, y1, argb(rgb, alpha));
        int steps = Math.max(1, fade / 2);
        for (int i = 0; i < steps; i++) {
            float t = (i + 0.5f) / steps;
            int a = (int) (alpha * t * t * (3 - 2 * t));
            int w0 = i * fade / steps, w1 = (i + 1) * fade / steps;
            g.fill(x0 + w0, y0, x0 + w1, y1, argb(rgb, a));
            g.fill(x1 - w1, y0, x1 - w0, y1, argb(rgb, a));
        }
    }

    // ------------------------------------------------------------------ infobulle
    /**
     * Infobulle sobre : fond sombre, lisere a la couleur d'accent, premiere ligne en titre. La ligne de rarete d'un objet
     * (marqueur de HeraliZ Loot) est dessinee en badge par le noyau (BadgeRarete, 14/11), comme dans l'inventaire.
     */
    public static void tooltip(GuiGraphics g, Font font, List<Component> lines, int mouseX, int mouseY, int accent) {
        if (lines.isEmpty()) return;
        // lignes trop longues coupees (au plus INFOBULLE_MAX, jamais plus large que l'ecran) ; le titre garde son ecart
        int max = Math.max(60, Math.min(INFOBULLE_MAX, g.guiWidth() - 24));
        List<FormattedCharSequence> vues = new ArrayList<>();
        int titre = 1;
        for (int i = 0; i < lines.size(); i++) {
            int badge = i == 0 ? -1 : BadgeRarete.rangSeul(lines.get(i));
            List<FormattedCharSequence> morceaux = badge >= 0 ? List.of(BadgeRarete.sequence(badge))
                    : font.split(lines.get(i), max);
            if (morceaux.isEmpty()) morceaux = List.of(FormattedCharSequence.EMPTY);
            vues.addAll(morceaux);
            if (i == 0) titre = morceaux.size();
        }
        int w = 0;
        for (FormattedCharSequence l : vues) w = Math.max(w, BadgeRarete.largeur(font, l));
        int n = vues.size();
        int h = 9 + (n - 1) * 10 + (n > titre ? 2 : 0);
        int x = mouseX + 12, y = mouseY - 10;
        if (x + w + 8 > g.guiWidth()) x = mouseX - w - 14;
        x = Math.max(6, x); // retournee a gauche du curseur, jamais hors de l'ecran
        y = Math.max(6, Math.min(y, g.guiHeight() - h - 6));
        g.pose().pushPose();
        g.pose().translate(0, 0, 500);
        g.fill(x - 6, y - 5, x + w + 6, y + h + 3, 0xF20B0C0F);
        g.fill(x - 6, y - 5, x + w + 6, y - 4, argb(accent, 200));
        g.fill(x - 6, y - 4, x - 5, y + h + 3, argb(0xFFFFFF, 18));
        g.fill(x + w + 5, y - 4, x + w + 6, y + h + 3, argb(0xFFFFFF, 18));
        g.fill(x - 6, y + h + 2, x + w + 6, y + h + 3, argb(0xFFFFFF, 18));
        int ly = y;
        for (int i = 0; i < n; i++) {
            if (!BadgeRarete.dessiner(g, vues.get(i), x, ly)) {
                g.drawString(font, vues.get(i), x, ly, 0xFFFFFFFF, false);
            }
            ly += i == titre - 1 ? 12 : 10;
        }
        g.pose().popPose();
    }

    /** Largeur maximale d'une ligne d'infobulle. */
    private static final int INFOBULLE_MAX = 260;

    // ------------------------------------------------------------------ formats
    /** Nombre avec separateur de milliers (espace fine en francais, virgule en anglais) : 12 450. */
    public static String nombre(long v) {
        String s = String.format(Locale.ROOT, "%,d", v);
        return french() ? s.replace(',', ' ') : s;
    }

    /** Montant avec symbole : « 12 450 $ ». */
    public static String montant(long v, String symbole) {
        return nombre(v) + " " + symbole;
    }

    /** Montant signe : +1 200 $ / -300 $. */
    public static String montantSigne(long v, String symbole) {
        return (v >= 0 ? "+" : "-") + nombre(Math.abs(v)) + " " + symbole;
    }

    /** Ratio a 2 decimales (virgule en francais) : 2,31. */
    public static String ratio(double v) {
        String s = String.format(Locale.ROOT, "%.2f", v);
        return french() ? s.replace('.', ',') : s;
    }

    /** Pourcentage lisible : 50, 12,5, 3,33, 0,25, 0,005 (virgule en francais). */
    public static String pct(double v) {
        String s;
        if (v <= 0) s = "0";
        else if (v >= 10) s = String.format(Locale.ROOT, "%.1f", v);
        else if (v >= 0.01) s = String.format(Locale.ROOT, "%.2f", v);
        else s = String.format(Locale.ROOT, "%.3f", v);
        if (s.contains(".")) {
            s = s.replaceAll("0+$", "");
            if (s.endsWith(".")) s = s.substring(0, s.length() - 1);
        }
        if (french()) s = s.replace('.', ',');
        return s + " %";
    }

    /** Duree courte : « 2 j 3 h », « 7 h 12 », « 3 min », « 12 s » (cles gui.duree.*). */
    public static String duree(long ms) {
        long s = Math.max(0, ms / 1000), min = s / 60, h = min / 60, j = h / 24;
        if (j >= 1) return j + Component.translatable("gui.duree.j").getString() + " " + (h % 24) + Component.translatable("gui.duree.h").getString();
        if (h >= 1) return h + Component.translatable("gui.duree.h").getString() + " " + String.format(Locale.ROOT, "%02d", min % 60);
        if (min >= 1) return min + Component.translatable("gui.duree.min").getString();
        return s + Component.translatable("gui.duree.s").getString();
    }

    /** « il y a 12 min » / « il y a 3 h » (cle gui.il_y_a). */
    public static String ilYA(long ms) {
        return Component.translatable("gui.il_y_a", duree(ms)).getString();
    }

    /** Temps de jeu en ticks -> « 34 h » / « 2 j 3 h ». */
    public static String tempsJeu(long ticks) {
        return duree(ticks * 50L);
    }

    // ------------------------------------------------------------------ en-tete commun (charte du 23/12)
    /** Titre d'ecran : DM Sans gras 14, une seule police (celle du noyau) pour tous nos mods. */
    public static final ResourceLocation TITRE = new ResourceLocation("heraliz_noyau", "ui_titre");
    /** Cote de la croix de fermeture, en unites d'interface. */
    public static final int CROIX = 14;

    /** Titre d'un ecran : meme police, meme taille, meme couleur partout. */
    public static void titre(GuiGraphics g, Font font, String texte, int x, int y) {
        g.drawString(font, lit(texte, TITRE), x, y, argb(TEXT, 255), false);
    }

    /** Croix de fermeture ({@link #CROIX} de cote), la meme partout ; s'eclaire au survol. */
    public static void croix(GuiGraphics g, Font font, int x, int y, boolean survol) {
        soft(g, x, y, CROIX, CROIX, argb(0xFFFFFF, survol ? 30 : 10));
        softOutline(g, x + 1, y + 1, CROIX - 2, CROIX - 2, argb(0xFFFFFF, survol ? 130 : 40));
        Component c = lit("\u00D7", TITRE);
        g.pose().pushPose();
        g.pose().translate(x + CROIX / 2f - 3.11f, y + CROIX / 2f - 6.55f, 0);
        g.drawString(font, c, 0, 0, argb(survol ? 0xFFFFFF : MUTED, 255), false);
        g.pose().popPose();
    }

    /** La souris est-elle sur la croix posee en (x, y) ? Un pixel de marge : facile a viser. */
    public static boolean surCroix(double mx, double my, int x, int y) {
        return mx >= x - 1 && mx < x + CROIX + 1 && my >= y - 1 && my < y + CROIX + 1;
    }
}
