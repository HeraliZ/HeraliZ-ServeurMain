package fr.heraliz.clashwar.tournoi.client;

import com.mojang.blaze3d.systems.RenderSystem;
import fr.heralisz.clans.model.Banniere;
import fr.heraliz.clashwar.HeralizClashWar;
import fr.heraliz.clashwar.client.kit.TexteNet;
import fr.heraliz.clashwar.tournoi.net.VueTableau;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import fr.heraliz.noyau.client.kit.Ui;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

import javax.annotation.Nullable;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.Locale;
import java.util.UUID;

/**
 * Mur-écran de la salle d'attente (MATCHS_SPEC §2.3), sur un canevas de {@value #L} x {@value #H} unités : en-tête
 * (édition, format, état), puis les rencontres ({@link PlanTableau}) ; entre deux éditions, l'accueil (prochaine date,
 * inscriptions, dernier champion). Appelé seulement au changement de la vue ({@link TextureTableau}), jamais à chaque
 * image. Les phrases de l'accueil et de l'état servent aussi à l'écran {@code /clashwar tableau} ({@link EcranTableau}).
 * <p>23/12 : canevas de 1024 x 512 ramené à {@value #L} x {@value #H}, donc tout est moitié plus grand sur le mur.
 */
public final class PeintreTableau {
    private PeintreTableau() {
    }

    /** Canevas de conception : trois pixels de la texture par unité, comme l'interface en 1080p. */
    public static final int L = 680, H = 340;
    private static final int MARGE = 18;

    /** Ce que dit le tableau entre deux tournois : une étiquette, le plus important en grand, une précision. */
    record Accueil(String titre, String grand, String ligne) {
    }

    /** L'étiquette d'état d'un tournoi (« En direct · Demi-finales », « Terminé ») et sa couleur. */
    record Etat(String texte, int couleur) {
    }

    /** Y a-t-il des rencontres à montrer (tournoi en cours ou fini) ? */
    static boolean rencontres(VueTableau v) {
        return !v.tours().isEmpty() && !v.equipes().isEmpty() && (v.etat() == VueTableau.Etat.EN_COURS || v.etat() == VueTableau.Etat.TERMINE);
    }

    static Accueil accueil(VueTableau v) {
        String prochain = v.prochaineMs() > 0 ? majuscule(date(v.prochaineMs())) : tr("clashwar.mur.par_staff");
        return switch (v.etat()) {
            case INSCRIPTION -> new Accueil(tr("clashwar.mur.inscriptions"), tr("clashwar.mur.cloture", heure(v.finInscriptionMs())), inscrits(v));
            case PREPARATION -> new Accueil(tr("clashwar.mur.preparation"), inscrits(v), "");
            case ANNULE -> new Accueil(tr("clashwar.mur.annulee"), v.prochaineMs() > 0 ? tr("clashwar.mur.etat.prochain", date(v.prochaineMs())) : prochain, "");
            default -> new Accueil(tr("clashwar.mur.prochain_titre"), prochain,
                    v.prochainFormat().isEmpty() ? "" : tr("clashwar.mur.format_prochain", v.prochainFormat()));
        };
    }

    private static String inscrits(VueTableau v) {
        return tr("clashwar.mur.inscrits", v.clansInscrits(), v.equipesInscrites());
    }

    private static String majuscule(String s) {
        return s.isEmpty() ? s : s.substring(0, 1).toUpperCase(Locale.ROOT) + s.substring(1);
    }

    static Etat etat(VueTableau v) {
        if (v.etat() == VueTableau.Etat.TERMINE) return new Etat(tr("clashwar.mur.etat.termine"), Ui.OR);
        return new Etat(tr("clashwar.mur.etat.direct", tr("clashwar.tour." + v.cleTour(Math.min(v.tourCourant(), v.tours().size() - 1)))), Ui.DANGER);
    }

    /** « ClashWar · Édition #4 · Format 3v3 ». */
    static String sousTitre(VueTableau v, String debut) {
        StringBuilder sb = new StringBuilder(debut);
        boolean en = v.etat() != VueTableau.Etat.AUCUN;
        if (en && v.edition() > 0) sb.append(" · ").append(tr("clashwar.mur.edition", v.edition()));
        if (en && !v.format().isEmpty()) sb.append(" · ").append(tr("clashwar.mur.format", v.format()));
        return sb.toString();
    }

    /** Étiquette d'état : point et texte dans un cadre de sa couleur, bord droit en {@code droite}. */
    static void etiquette(GuiGraphics g, Font font, Etat e, int droite, int y, int h) {
        String s = e.texte().toUpperCase(Locale.ROOT);
        int w = (int) Math.ceil(Ui.spacedWidth(font, s, Ui.SMALL, 0.8f)) + 22, x = droite - w;
        Ui.soft(g, x, y, w, h, Ui.argb(e.couleur(), 34));
        Ui.softOutline(g, x + 1, y + 1, w - 2, h - 2, Ui.argb(e.couleur(), 120));
        Ui.point(g, x + 7, y + h / 2 - 2, e.couleur(), 255);
        Ui.spaced(g, font, s, Ui.SMALL, x + 15, y + h / 2f - 3.44f, Ui.argb(Ui.mix(e.couleur(), 0xFFFFFF, 0.45f), 255), 0.8f);
    }

    // ================================================================== mur
    /**
     * Peint la vue dans (0, 0, L, H) (pose déjà mise à l'échelle par l'appelant).
     *
     * @param pxParUnite pixels physiques par unité du canevas (finesse des bannières)
     * @param moi        joueur local (son équipe est soulignée), ou null
     */
    public static void peindre(GuiGraphics g, VueTableau v, float pxParUnite, @Nullable UUID moi) {
        Font font = Minecraft.getInstance().font;
        fond(g);
        gras(27, "CLASHWAR").ajouter(g, MARGE, 21, 0xFFFFFFFF, TexteNet.GAUCHE, false);
        g.flush();
        Ui.spaced(g, font, sousTitre(v, "HeraliZ"), Ui.SMALL, MARGE, 34.5f, Ui.argb(Ui.MUTED, 255), 1.2f);
        Ui.hairline(g, MARGE, L - MARGE, 50, 0xFFFFFF, 60, false, true);
        if (rencontres(v)) {
            etiquette(g, font, etat(v), L - MARGE, 14, 18);
            new PlanTableau(v, moi, MARGE, 58, L - 2 * MARGE, H - 58 - 24).dessiner(g, pxParUnite);
        } else {
            accueil(g, v, pxParUnite);
        }
        Ui.spacedCentered(g, font, tr("clashwar.mur.signature"), Ui.SMALL, L / 2f, H - 13, Ui.argb(Ui.FAINT, 255), 1.2f);
    }

    private static void fond(GuiGraphics g) {
        // dégradé bleu nuit vers presque noir, lueur au centre qui s'efface vers les bords
        g.fillGradient(0, 0, L, H, 0xFF141A26, 0xFF07090E);
        for (int r = 0; r < 24; r++) {
            float t = (r + 0.5f) / 24f;
            Ui.band(g, 94, 80 + r * 8, L - 94, 88 + r * 8, Ui.ACCENT_NEUTRE, (int) (16 * Math.sin(Math.PI * t)), 172);
        }
        g.fill(0, 0, L, 1, Ui.argb(Ui.ACCENT_NEUTRE, 150));
    }

    private static void accueil(GuiGraphics g, VueTableau v, float px) {
        Accueil a = accueil(v);
        VueTableau.Equipe c = v.champion();
        float cx = c == null ? L / 2f : L / 2f - 130;
        Pictogrammes.dessiner(g, Pictogrammes.COUPE, cx - 22, 84, 44, Ui.argb(Ui.OR, 255));
        gras(17, a.titre()).ajouter(g, cx, 150, Ui.argb(Ui.MUTED, 255), TexteNet.CENTRE, false);
        gras(27, a.grand()).ajouter(g, cx, 176, 0xFFFFFFFF, TexteNet.CENTRE, false);
        TexteNet.ui(HeralizClashWar.id("ui_14"), 14).texte(a.ligne()).ajouter(g, cx, 200, Ui.argb(Ui.MUTED, 255), TexteNet.CENTRE, false);
        if (v.etat() == VueTableau.Etat.INSCRIPTION) {
            gras(14, tr("clashwar.mur.inviter")).ajouter(g, cx, 230, Ui.argb(Ui.OK, 255), TexteNet.CENTRE, false);
        }
        g.flush();
        if (c == null) return;
        int x = L / 2 + 70, y = 78, w = 190;
        float mx = x + w / 2f;
        Ui.soft(g, x, y, w, 190, Ui.argb(c.couleur(), 20));
        Ui.softOutline(g, x + 1, y + 1, w - 2, 188, Ui.argb(Ui.OR, 110));
        TexteNet.ui(Ui.SMALL, 9).texte(tr("clashwar.mur.dernier_champion", v.championEdition()).toUpperCase(Locale.ROOT)).ajouter(g, mx, y + 14, Ui.argb(Ui.OR, 255), 0, false);
        g.flush();
        banniere(g, c.banniere(), Math.round(mx) - 32, y + 26, 64, 96, px);
        gras(14, c.nomClan()).ajouter(g, mx, y + 138, Ui.argb(c.couleur(), 255), 0, false);
        TexteNet.ui(Ui.FONT, 11).texte(c.libelle()).ajouter(g, mx, y + 154, Ui.argb(Ui.TEXT, 255), 0, false);
        TexteNet.ui(Ui.SMALL, 9).texte(String.join(" · ", c.joueurs()), w - 16).ajouter(g, mx, y + 172, Ui.argb(Ui.MUTED, 255), 0, false);
        g.flush();
    }

    /** Police grasse de {@code taille} du mod ({@code ui_bold_N}) : une par taille, jamais agrandie. */
    static ResourceLocation police(int taille) {
        return HeralizClashWar.id("ui_bold_" + taille);
    }

    static TexteNet gras(int taille, String s) {
        return TexteNet.ui(police(taille), taille).texte(s);
    }

    // ================================================================== aides
    /** Bannière nette : texture du mod clans à la résolution physique ({@code px} pixels par unité). */
    static void banniere(GuiGraphics g, Banniere b, int x, int y, int w, int h, float px) {
        banniere(g, b, x, y, w, h, px, 1f);
    }

    static void banniere(GuiGraphics g, Banniere b, int x, int y, int w, int h, float px, float alpha) {
        if (w <= 0 || h <= 0) return;
        int pw = Math.max(4, Math.round(w * px)), ph = Math.max(6, Math.round(h * px));
        ResourceLocation rl;
        try {
            rl = fr.heralisz.clans.client.gui.kit.BannerArt.texture(b, pw, ph);
        } catch (RuntimeException | LinkageError ex) {
            Ui.soft(g, x, y, w, h, Ui.argb(b.accent(), 200));
            return;
        }
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.setColor(1f, 1f, 1f, alpha);
        g.blit(rl, x, y, w, h, 0, 0, pw, ph, pw, ph);
        g.setColor(1f, 1f, 1f, 1f);
    }

    static String tr(String cle, Object... args) {
        return Component.translatable(cle, args).getString();
    }

    /**
     * Fuseau des heures du ClashWar (19/11, audit des bugs n° 11) : celui du serveur, envoyé avec la vue du tableau
     * (« Europe/Paris » par défaut), comme les heures du chat ; avant, celui de la machine du joueur (un joueur russe lisait
     * 22:30 sur le tableau et 20:30 dans le chat).
     */
    private static ZoneId zone() {
        String f = CwClient.vue().fuseau();
        if (!f.equals(zoneNom)) {
            ZoneId z;
            try {
                z = ZoneId.of(f);
            } catch (RuntimeException ex) {
                z = ZoneId.of(VueTableau.FUSEAU_DEFAUT);
            }
            zoneNom = f;
            zone = z;
        }
        return zone;
    }

    private static String zoneNom = "";
    private static ZoneId zone = ZoneId.of(VueTableau.FUSEAU_DEFAUT);

    /** « 20:30 » aujourd'hui, sinon « mer. 20:30 » (fuseau du serveur, comme le chat). */
    static String heure(long ms) {
        if (ms <= 0) return "--:--";
        ZoneId z = zone();
        ZonedDateTime d = Instant.ofEpochMilli(ms).atZone(z);
        String hm = String.format(Locale.ROOT, "%02d:%02d", d.getHour(), d.getMinute());
        if (d.toLocalDate().equals(LocalDate.now(z))) return hm;
        return tr("clashwar.jour.court." + d.getDayOfWeek().getValue()) + " " + hm;
    }

    /** « mercredi 20:30 » (ou « aujourd'hui 20:30 »), fuseau du serveur. */
    static String date(long ms) {
        ZoneId z = zone();
        ZonedDateTime d = Instant.ofEpochMilli(ms).atZone(z);
        String hm = String.format(Locale.ROOT, "%02d:%02d", d.getHour(), d.getMinute());
        if (d.toLocalDate().equals(LocalDate.now(z))) return tr("clashwar.jour.aujourdhui", hm);
        return tr("clashwar.jour.long." + d.getDayOfWeek().getValue()) + " " + hm;
    }
}
