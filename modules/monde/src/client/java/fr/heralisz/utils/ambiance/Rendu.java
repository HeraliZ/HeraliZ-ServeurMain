package fr.heralisz.utils.ambiance;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import fr.heralisz.utils.HeraliszUtils;
import fr.heraliz.noyau.AffichageConfig;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.Mth;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Lumière du terrain et des entités (26/12), sans passe ni calque de plus : faces éclairées selon l'heure ({@link TableFaces}), couleurs un peu plus franches,
 * vent dans les feuillages et les herbes, eau qui reflète le ciel ({@link EauTerrain}). Le dessin : {@link Terrain} (programme du terrain) et {@link ProgrammesEntites} (joueurs, zombies, objets).
 * <p>
 * Interrupteurs, un par effet : le serveur pour tout le monde ({@code faces_selon_heure}, {@code couleurs_franches}, {@code vent_feuillages}, {@code eau_vivante}, {@code ciel_du_soir}, {@code faces_pleines} de
 * heraliz_affichage-server.toml, reçus à la connexion ; false s'impose à tous) et le joueur chez lui ({@code /lumiere faces|couleurs|vent|eau|ciel|pleines|caches|tout oui|non}, gardé
 * d'une partie à l'autre). Tout change à l'image suivante sans refaire un morceau de carte, sauf {@link FacesPleines}. Les quatre premiers coupés, le terrain reprend le programme d'Embeddium.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class Rendu {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Couleurs plus franches en plein jour, à clarté égale : ni plus clair ni plus contrasté, sinon un joueur ressortirait davantage devant un mur. */
    static final float SATURATION = 0.16f;
    /** Vent par beau temps et sous la pluie : balancement du bout d'une feuille ou d'une herbe, en blocs. */
    static final float VENT_CALME = 0.030f, VENT_PLUIE = 0.055f;
    // ----------------------------------------------------------------------------------------------------------------

    static final TableFaces FACES = new TableFaces();
    /** Saturation du moment. */
    static float couleur;
    /** Où en sont les trois trains de vagues de l'eau (radians). */
    static final float[] VAGUES = new float[3];
    private static final double[] VITESSES = {1.1, 1.9, 2.5};
    /** Poussée du vent (est-ouest, nord-sud, en blocs) et temps des deux vagues, pour l'image en cours. */
    static final float[] VENT = new float[4];
    /** Change à chaque nouvelle valeur de FACES ou de couleur : les programmes savent s'ils sont à jour. */
    static int version = 1;

    private static boolean faces = true, couleurs = true, vent = true, eau = true, ciel = true;
    private static float ancienX = 9f, ancienY, ancienForce = -1f;

    private static int depuis;

    private Rendu() {}

    /** Au moins un effet demandé : le terrain prend notre programme. */
    static boolean demande() {
        return faces || couleurs || vent || eau;
    }

    /** Part de l'eau vivante à cette image, 0 à 1 : elle reflète notre ciel en dégradé, donc jamais sans lui ; la nuit, l'eau d'avant, à la même clarté. */
    static float eauVivante() {
        return eau && Ambiance.actif && Ciel.degradeActif() ? 1f - Ambiance.nuit : 0f;
    }

    private static void appliquer() {
        faces = AffichageConfig.facesSelonHeure() && AmbianceConfig.faces();
        couleurs = AffichageConfig.couleursFranches() && AmbianceConfig.couleurs();
        vent = AffichageConfig.ventFeuillages() && AmbianceConfig.vent();
        eau = AffichageConfig.eauVivante() && AmbianceConfig.eau();
        boolean pleines = AffichageConfig.facesPleines() && AmbianceConfig.pleines();
        if (pleines != FacesPleines.actif) {                             // seul réglage écrit dans les morceaux de carte : ils sont refaits
            FacesPleines.actif = pleines;
            if (Minecraft.getInstance().level != null) Minecraft.getInstance().levelRenderer.allChanged();
        }
        Caches.actif = AffichageConfig.morceauxCaches() && AmbianceConfig.caches();
        PaletteCiel.soirPermis = ciel = AffichageConfig.cielDuSoir() && AmbianceConfig.ciel();
        ancienX = 9f;                                                    // recalcul au prochain tick
    }

    @SubscribeEvent
    public static void connexion(ClientPlayerNetworkEvent.LoggingIn e) {
        appliquer();
    }

    /** Le soleil avance lentement : les facteurs ne sont refaits que s'il a assez bougé pour que ça se voie. */
    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent e) {
        Minecraft mc = Minecraft.getInstance();
        if (e.phase != TickEvent.Phase.END || mc.level == null) return;
        ProgrammesEntites.tick(mc);
        if (depuis < 200 && ++depuis == 200) {                           // mixins facultatifs : le journal dit une fois ce qui est vraiment en place
            HeraliszUtils.LOG.info("Lumière : programme du terrain {}, faces marquées {}, textes d'entités changés {} ; murs qui cachent : {}, {}", Terrain.pret() ? "en place" : "d'origine",
                    FacesTerrain.branche ? "oui" : "non", ProgrammesEntites.ajoutes(), Caches.actif ? "oui" : "non", Caches.juges());
        }
        float x = -Mth.sin(Ambiance.heure * Mth.TWO_PI), y = Ambiance.soleil;
        float force = !Ambiance.actif ? 0f : (1f - Ambiance.nuit) * (1f - 0.9f * Ambiance.nuages) * (1f - Ambiance.pluie);
        if (Math.abs(x - ancienX) + Math.abs(y - ancienY) < 0.01f && Math.abs(force - ancienForce) < 0.01f) return;
        ancienX = x;
        ancienY = y;
        ancienForce = force;
        FACES.calculer(x, y, Ambiance.actif && faces ? Ambiance.nuit : 1f, Ambiance.nuages, Ambiance.pluie);
        float jour = Ambiance.actif && couleurs ? (1f - Ambiance.nuit) * (1f - 0.5f * Ambiance.pluie) : 0f;
        couleur = SATURATION * jour;
        version++;
    }

    /** Le vent de l'image en cours : temps du monde, donc les mêmes vagues pour tous les joueurs ; à l'arrêt quand le jeu est en pause. */
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void image(TickEvent.RenderTickEvent e) {
        ClientLevel l = Minecraft.getInstance().level;
        if (e.phase != TickEvent.Phase.START || l == null) return;
        double t = (l.getGameTime() + (double) (Minecraft.getInstance().isPaused() ? 0f : e.renderTickTime)) / 20.0;
        for (int i = 0; i < 3; i++) VAGUES[i] = (float) (t * VITESSES[i] % (2 * Math.PI));
        if (!vent || !Ambiance.actif) {
            VENT[0] = VENT[1] = 0f;
            return;
        }
        float f = Mth.lerp(Ambiance.pluie, VENT_CALME, VENT_PLUIE) * (0.75f + 0.25f * (float) Math.sin(t * 0.21));
        VENT[0] = f * 0.9f;
        VENT[1] = f * 0.43f;
        VENT[2] = (float) (t * 0.24 % 1.0);
        VENT[3] = (float) (t * 0.43 % 1.0);
    }

    // ------------------------------------------------------------------------------------------------ commande du joueur

    @SubscribeEvent
    public static void commandes(RegisterClientCommandsEvent e) {
        LiteralArgumentBuilder<CommandSourceStack> c = Commands.literal("lumiere").executes(x -> dire(x.getSource()));
        for (String quoi : new String[]{"faces", "couleurs", "vent", "eau", "ciel", "pleines", "caches", "tout"}) {
            LiteralArgumentBuilder<CommandSourceStack> q = Commands.literal(quoi);
            for (boolean oui : new boolean[]{true, false}) {
                q.then(Commands.literal(oui ? "oui" : "non").executes(x -> {
                    AmbianceConfig.lumiere(quoi, oui);
                    appliquer();
                    return dire(x.getSource());
                }));
            }
            c.then(q);
        }
        e.getDispatcher().register(c);
    }

    private static int dire(CommandSourceStack s) {
        MutableComponent m = Component.translatableWithFallback("heralisz_utils.lumiere.etat", "Lumière : faces selon l'heure %s, couleurs franches %s, vent %s, eau vivante %s, ciel du soir %s, faces pleines à part %s, ce que les murs cachent laissé de côté %s.",
                etat(faces), etat(couleurs), etat(vent), etat(eau), etat(ciel), etat(FacesPleines.actif), etat(Caches.actif));
        if (!Terrain.pret()) m.append(" ").append(Component.translatableWithFallback("heralisz_utils.lumiere.origine", "Le terrain garde son dessin d'origine."));
        s.sendSuccess(() -> m, false);
        return 1;
    }

    private static Component etat(boolean oui) {
        return oui ? Component.translatableWithFallback("heralisz_utils.lumiere.oui", "oui") : Component.translatableWithFallback("heralisz_utils.lumiere.non", "non");
    }
}
