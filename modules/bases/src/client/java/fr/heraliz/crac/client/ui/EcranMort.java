package fr.heraliz.crac.client.ui;

import fr.heraliz.crac.client.group.EcranGroupe;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.crac.network.C2SReapparition;
import fr.heraliz.crac.network.NetworkHandler;
import fr.heraliz.crac.network.S2CReapparition;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.lang.reflect.Field;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.DeathScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;

import static fr.heraliz.crac.client.kit.Dessin.*;

/**
 * Écran de mort HeraliZ (25/10, demande du propriétaire), à la place de celui de Minecraft : deux choix clairs,
 * « Au camp » (toujours : la réapparition habituelle, au spawn) et « À la base » (devant l'armoire de la base de son clan,
 * si le serveur l'a permis : base posée, droit du clan, délai partagé avec /home fini). Le serveur a envoyé l'état à la
 * mort ({@link S2CReapparition}) et revérifie le choix à la réapparition ; si le délai finit pendant que l'écran est
 * ouvert, « À la base » s'allume. Boutons actifs après 1 s (comme Minecraft, contre un clic de trop). Au style des écrans
 * de clan. Retours du propriétaire (25/10, premier essai) : ni croix (on la prenait pour un bouton de fermeture) ni bouton
 * « Quitter le serveur » ; sans base (ou tant que le serveur n'a pas répondu), « Au camp » prend toute la largeur et la
 * carte « À la base » n'apparaît pas.
 */
public final class EcranMort extends EcranGroupe {
    private static int raison = -1;
    private static long resteMs, recuA;
    private static Field champCause, champHardcore;

    private final Component cause;
    private int ticks;
    private boolean envoye;

    private EcranMort(Component cause) {
        super(Component.translatable("crac.mort.titre"));
        this.cause = cause;
    }

    /** Branché par la partie client : remplace l'écran de mort de Minecraft. */
    public static void brancher() {
        MinecraftForge.EVENT_BUS.addListener(EcranMort::ouverture);
        // état d'une mort d'une autre session oublié : à la connexion suivante, le serveur renvoie celui du moment
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.client.event.ClientPlayerNetworkEvent.LoggingOut e) -> raison = -1);
        // mort : plus de mains ni d'arme à l'écran (25/10 : « je me vois debout alors que je suis mort »)
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.client.event.RenderHandEvent e) -> {
            net.minecraft.client.player.LocalPlayer p = net.minecraft.client.Minecraft.getInstance().player;
            if (p != null && p.isDeadOrDying()) e.setCanceled(true);
        });
    }

    /** État envoyé par le serveur à la mort. */
    public static void recevoir(S2CReapparition m) {
        raison = m.raison();
        resteMs = m.resteMs();
        recuA = System.currentTimeMillis();
    }

    /**
     * Cause de la mort en cours, et le joueur mort (un autre objet après la réapparition). HeraliZ (23/12, vu en vrai jeu) :
     * Minecraft rouvre l'écran de mort sans la cause quand un coffre ouvert se ferme : la ligne restait vide.
     */
    private static Component derniereCause = Component.empty();
    private static java.lang.ref.WeakReference<Object> mort = new java.lang.ref.WeakReference<>(null);

    private static void ouverture(ScreenEvent.Opening e) {
        if (!(e.getNewScreen() instanceof DeathScreen ds)) {
            return;
        }
        Component c = Component.empty();
        try {
            if (champHardcore == null) {
                champHardcore = ObfuscationReflectionHelper.findField(DeathScreen.class, "f_95908_");
                champCause = ObfuscationReflectionHelper.findField(DeathScreen.class, "f_95907_");
            }
            if (champHardcore.getBoolean(ds)) {
                return;
            }
            Object o = champCause.get(ds), moi = net.minecraft.client.Minecraft.getInstance().player;
            if (o instanceof Component cc) {
                c = cc;
                derniereCause = cc;
                mort = new java.lang.ref.WeakReference<>(moi);
            } else if (moi != null && mort.get() == moi) {
                c = derniereCause;
            }
        } catch (RuntimeException | IllegalAccessException ex) {
            return;
        }
        e.setNewScreen(new EcranMort(c));
    }

    private static long reste() {
        return Math.max(0, resteMs - (System.currentTimeMillis() - recuA));
    }

    /** « À la base » est possible maintenant. */
    private static boolean baseOuverte() {
        return (raison == 0 || raison == 4) && reste() <= 0;
    }

    @Override
    protected void initCanevas() {
        Textes.oublier();
        placer(avecBase() ? L_2 : L_1, H);
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return false;
    }

    @Override
    public void tick() {
        this.ticks++;
        // réapparu : l'écran se ferme, et l'état de cette mort est oublié (la prochaine attend le sien)
        if (this.minecraft.player != null && this.minecraft.player.isAlive()) {
            raison = -1;
            this.minecraft.setScreen(null);
        }
    }

    /** La carte « À la base » est montrée : le serveur a répondu, et le clan du joueur a une base (raison 1 : aucune). */
    private static boolean avecBase() {
        return raison >= 0 && raison != 1;
    }

    private boolean actifs() {
        return this.ticks >= 20 && !this.envoye;
    }

    private void reapparaitre(boolean base) {
        if (!actifs() || this.minecraft.player == null) {
            return;
        }
        this.envoye = true;
        NetworkHandler.CHANNEL.sendToServer(new C2SReapparition(base));
        this.minecraft.player.respawn();
    }

    // ------------------------------------------------------------------ dessin
    /*
     * 23/12 (charte des interfaces) : le titre des autres écrans, ce qui a tué le joueur en clair, puis une carte par choix, à
     * la taille de son contenu (une seule carte : panneau plus étroit). Un seul bouton plein, en or : la base si elle est
     * possible, sinon le camp. Une carte refusée est grisée et dit pourquoi, ou dans combien de temps.
     */
    private static final float MARGE = 14, ECART = 8, CARTE_H = 78, CARTES_Y = 66, H = CARTES_Y + CARTE_H + MARGE, L_1 = 236, L_2 = 356;
    private final Anim.Horloge horloge = new Anim.Horloge();
    /** Largeur affichée (elle suit la réponse du serveur, qui arrive juste après l'ouverture), -1 : à poser tout de suite. */
    private float large = -1;

    private float carteX(int i) {
        return this.x0 + MARGE + i * (this.carteW() + ECART);
    }

    private float carteW() {
        return avecBase() ? (this.pw - 2 * MARGE - ECART) / 2 : this.pw - 2 * MARGE;
    }

    private float carteY() {
        return this.y0 + CARTES_Y;
    }

    @Override
    protected void rendu(GuiGraphics g, float mx, float my, float pt) {
        float cible = avecBase() ? L_2 : L_1, dt = this.horloge.dt();
        this.large = this.large < 0 || Math.abs(this.large - cible) < 0.5F ? cible : Anim.lisser(this.large, cible, dt, 24F);
        placer(this.large, H);
        fond(g);
        panneau(g, ROUGE);
        float x = this.x0 + MARGE, place = this.pw - 2 * MARGE;
        Textes.ecrire(g, Textes.TITRE, Component.translatable("crac.mort.titre").getString(), x, this.y0 + 18, a(BLANC, 255), Textes.GAUCHE);
        String quoi = this.cause.getString();
        if (!quoi.isEmpty()) {
            if (Textes.largeur(Textes.TEXTE_9, quoi) <= place) {
                Textes.ecrire(g, Textes.TEXTE_9, quoi, x, this.y0 + 34, a(TEXTE, 255), Textes.GAUCHE);
            } else {
                // 24/12 : le nom du tueur est à la fin du message : trop long, il passe sur deux lignes au lieu d'être coupé
                List<FormattedCharSequence> l = Textes.lignes(Textes.TEXTE_9, quoi, place);
                for (int i = 0; i < Math.min(2, l.size()); i++) {
                    Textes.ligne(g, Textes.TEXTE_9, l.get(i), x, this.y0 + 29 + 9 * i, a(TEXTE, 255), Textes.GAUCHE);
                }
            }
        }
        Textes.caps(g, Textes.GRAS_6, Component.translatable("crac.mort.ou").getString(), 0.8F, x, this.y0 + 55, a(ATTENUE, 255), Textes.GAUCHE);
        g.flush();
        rect(g, x, this.y0 + 44, x + place, this.y0 + 44 + this.px, a(BLANC, 26));
        boolean base = avecBase(), ouverte = base && baseOuverte();
        this.carte(g, mx, my, 0, true, !ouverte, "crac.mort.camp", Component.translatable("crac.mort.camp_aide").getString(), ATTENUE, "crac.mort.camp_bouton");
        if (base) {
            String etat;
            int couleur;
            if (ouverte) {
                etat = Component.translatable("crac.mort.base_aide").getString();
                couleur = ATTENUE;
            } else if (raison == 0 || raison == 4) {
                long s = (reste() + 999) / 1000;
                etat = Component.translatable("crac.mort.base_attente", String.format("%d:%02d", s / 60, s % 60)).getString();
                couleur = OR;
            } else {
                etat = Component.translatable("crac.mort.raison." + raison).getString();
                couleur = ROUGE_PALE;
            }
            this.carte(g, mx, my, 1, ouverte, ouverte, "crac.mort.base", etat, couleur, "crac.mort.base_bouton");
        }
    }

    /** Un choix : son dessin, son nom, où l'on arrive (ou pourquoi c'est refusé) et son bouton. Toute la carte se clique. */
    private void carte(GuiGraphics g, float mx, float my, int i, boolean possible, boolean principal, String titre, String etat, int couleur, String bouton) {
        float x = carteX(i), y = carteY(), w = carteW();
        boolean survol = possible && actifs() && dans(mx, my, x, y, w, CARTE_H);
        int teinte = i == 0 ? VERT : OR;
        rect(g, x, y, x + w, y + CARTE_H, a(BLANC, survol ? 20 : possible ? 12 : 6));
        contour(g, x, y, w, CARTE_H, this.px, a(BLANC, survol ? 90 : 26));
        rect(g, x, y, x + 2, y + CARTE_H, a(possible ? teinte : PALE, possible ? 255 : 120));
        VertexConsumer vc = Formes.tampon(g);
        int c = a(possible ? teinte : PALE, possible ? 255 : 150);
        if (i == 0) {
            Pictogrammes.centrer(vc, g.pose().last().pose(), Pictogrammes.MEMBRES, x + 19, y + 21, 19, c);
        } else {
            Pictogrammes.centrer(vc, g.pose().last().pose(), Pictogrammes.PORTE, x + 19, y + 21, 18, c);
        }
        g.flush();
        float tx = x + 35, tw = w - 35 - 8;
        Textes.ecrire(g, Textes.GRAS_11, Textes.couper(Textes.GRAS_11, Component.translatable(titre).getString(), tw), tx, y + 15, a(possible ? BLANC : GRIS, 255), Textes.GAUCHE);
        Textes.Police pe = Textes.largeur(Textes.TEXTE_9, etat) <= tw ? Textes.TEXTE_9 : Textes.TEXTE_7;
        Textes.ecrire(g, pe, Textes.couper(pe, etat, tw), tx, y + 28, a(couleur, 255), Textes.GAUCHE);
        g.flush();
        float bx = x + 9, by = y + CARTE_H - 27, bw = w - 17, bh = 19;
        boolean vif = possible && actifs();
        if (principal) {
            degradeV(g, bx, by, bx + bw, by + bh, a(OR, vif ? survol ? 120 : 84 : 40), a(OR, vif ? survol ? 84 : 52 : 24));
            contour(g, bx, by, bw, bh, this.px, a(OR, vif ? 255 : 120));
        } else {
            rect(g, bx, by, bx + bw, by + bh, a(BLANC, survol ? 30 : 12));
            contour(g, bx, by, bw, bh, this.px, a(BLANC, vif ? survol ? 150 : 80 : 30));
        }
        String t = Component.translatable(bouton).getString();
        Textes.Police p = Textes.largeurCaps(Textes.GRAS_7, t, 0.7F) <= bw - 8 ? Textes.GRAS_7 : Textes.GRAS_6;
        Textes.caps(g, p, t, p == Textes.GRAS_7 ? 0.7F : 0.3F, bx + bw / 2, by + bh / 2, a(vif ? BLANC : GRIS, 255), Textes.CENTRE);
        g.flush();
    }

    @Override
    protected boolean clic(double mx, double my, int bouton) {
        if (bouton != 0) {
            return false;
        }
        if (dans(mx, my, carteX(0), carteY(), carteW(), CARTE_H)) {
            reapparaitre(false);
            return true;
        }
        if (avecBase() && baseOuverte() && dans(mx, my, carteX(1), carteY(), carteW(), CARTE_H)) {
            reapparaitre(true);
            return true;
        }
        return false;
    }
}
