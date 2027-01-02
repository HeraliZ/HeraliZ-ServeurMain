package fr.heraliz.capture.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.logging.LogUtils;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.DisconnectedScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.network.protocol.game.ClientboundSetChunkCacheRadiusPacket;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.ClientChatReceivedEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.CompletableFuture;

/**
 * Lecteur du script {@code <jeu>/capture/script.json} : {@code {"depart": ticks après l'entrée dans le monde, "etapes": [...]}}.
 * Une étape par objet, jouée une fois par tick (les attentes comptent en ticks). Étapes :
 * <ul>
 *     <li>{@code {"commande": "boutique"}} : commande envoyée au serveur (sans « / ») ; {@code {"chat": "texte"}} ;</li>
 *     <li>{@code {"touche": "key.heraliz_quetes.journal"}} : un appui sur une touche des options ;
 *     {@code {"maintenir": "key.use", "ticks": 40}} : touche tenue ; {@code {"appui": "key.tacz.reload.desc", "ticks": 2}} :
 *     vrai appui du clavier ou de la souris (événements d'entrée compris : TaCZ, voix, roues) ;</li>
 *     <li>{@code {"ecran": "classe.Complete"}} : écran ouvert chez le joueur (constructeur sans argument ou avec l'écran
 *     parent) ;</li>
 *     <li>{@code {"entite": "heraliz_quetes:pnj", "nom": "Mila"}} : clic droit sur l'entité de ce type la plus proche (8 blocs,
 *     nom qui contient le texte, facultatif) ; {@code {"bloc": [x, y, z]}} : clic droit sur ce bloc ;</li>
 *     <li>{@code {"regard": [lacet, tangage]}} ; {@code {"echelle": 3}} : taille de l'interface ;</li>
 *     <li>{@code {"maintenir": ["key.forward", "key.jump"], "ticks": 20}} : une ou plusieurs touches tenues ;
 *     {@code {"position": "nom"}} : position, pose et appui du joueur dans le journal ; {@code {"plan": "ramp",
 *     "rotation": 0}} : pièce choisie dans la roue du plan de construction ;</li>
 *     <li>(26/12) {@code {"attendre_niveau": 3, "max": 1200}} : jusqu'à ce que le niveau d'expérience du joueur atteigne ce nombre (0 : revienne à zéro) ; le banc
 *     ({@code /bots zombies jouer}) s'en sert pour dire à celui qui filme où en est l'essai ;</li>
 *     <li>(26/12) {@code {"redemander": "event convoi essai patrouille 19 train", "toutes_les": 600, "jusqua": "^chat< .*est entrée", "max": 12000}} : commande de la
 *     console (comme « console »), tapée de nouveau toutes les 600 ticks jusqu'à ce qu'une ligne du journal du joueur, venue après elle, réponde au motif ; au bout de
 *     {@code max}, une ligne « redemande en vain » et le script continue ;</li>
 *     <li>{@code {"attendre": 40}} ; {@code {"attendre_ecran": "EcranBoutique", "max": 100}} : jusqu'à ce que l'écran ouvert
 *     ait ce nom de classe ;</li>
 *     <li>(23/12, vrai jeu automatique de GitHub : {@code outils/jeu_essai.py}) {@code {"console": "tp @j 0 80 0"}} : commande
 *     tapée dans la console du serveur d'essai ({@code @j} = le joueur) par l'outil, qui lit cette ligne du journal ;
 *     {@code {"cacher_hud": true}} ; {@code {"case": 2}} : case de la barre d'objets (0 à 8) ; {@code {"fov": 70}} ;
 *     {@code {"profil": "qualite"}} : profil graphique de HeraliZ Interface ; {@code {"lumiere_douce": true}} : occlusion ambiante ; {@code {"packs": ["file/essai"]}} : packs de
 *     ressources ajoutés (liste vide : ceux de départ) ; {@code {"langue": "ru_ru"}} : langue du jeu, comme dans les options ;
 *     {@code {"vise": "nom"}} : ce que vise le joueur ; {@code {"lire":
 *     [x, y, z]}} : bloc vu par le joueur à cet endroit ; {@code {"ips": "nom"}} : images par seconde ;
 *     {@code {"mesurer": "nom", "secondes": 10}} : durée de chaque image pendant ce temps, faces et pixels calculés ({@link Mesure}) ;
 *     {@code {"decouper": "nom", "images": 15}} : ce que peint et coûte chaque morceau d'une image, interface comprise ({@link Decoupe}) ;
 *     {@code {"comparer": "nom", "avant": ["ordre"]}} : la même image dessinée des deux façons, comparées point par point ({@link Comparer}) ;
 *     {@code {"peindre": false}} : plus rien n'est peint, il reste le travail du fil de rendu ({@link SansPeinture}) ; {@code {"acoups": "nom", "secondes": 60}} : les
 *     images trop longues et leur cause ({@link Acoups}) ; {@code {"creations": "nom", "secondes": 15}} : qui crée de la mémoire ({@link Creations}) ;
 *     {@code {"verifier": "nom", "secondes": 4, "avant": ["caches"], "tourner": true}} : chaque image dessinée des deux façons et comparée ({@link Verifier}) ;
 *     {@code {"caches_allumes": true}} : murs qui cachent, quel que soit le réglage du serveur ; {@code {"exiger_caches": 20}} : arrête tout s'ils cachent moins de morceaux ;
 *     {@code {"caches": "nom"}} : morceaux de carte laissés de côté derrière des murs, et durée du dernier calcul ;
 *     {@code {"illimite": true}} : sans la limite d'images par seconde du profil graphique ;
 *     {@code {"envois": "nom"}} : ce qu'une image envoie à la carte graphique, et pour quoi ({@link Envois}) ; {@code {"fenetre": [960, 540]}} : taille de la
 *     fenêtre ; {@code {"legers": "nom"}} : quels objets font les faces autour du joueur, par version (noyau) ;
 *     {@code {"embarquer": true}} : trois passants de la foule dans le véhicule le plus proche ; {@code "balles": 30} avec « comparer » : balles traçantes des
 *     passants armés, en vol au moment de l'image ;
 *     {@code {"boites": true}} : boîtes de collision des entités dessinées (F3 + B) ;
 *     {@code {"joueurs": "nom"}} : les autres joueurs : envoyés ou non par le serveur, nom dessiné ou non ({@link NomsVus}) ; {@code {"regle_noms":
 *     "CLAN"}} : le réglage {@code noms_carte}, comme si le serveur l'avait envoyé ;
 *     {@code {"noms": true}} : noms de la foule toujours affichés, et dans le journal ce que le jeu en décidait ;
 *     {@code {"foule": 60, "rayon": 14}} : des joueurs fictifs qui marchent devant celui qui regarde, 0 : ils partent ({@link Foule}) ;
 *     {@code {"basculer": ["ordre"]}} : interrupteurs de {@link Cacher} qui changent tout de suite, sans refaire la carte (liste vide : le jeu normal) ;
 *     {@code {"cacher": ["feuilles"]}} : choses à ne plus dessiner, pour savoir ce que chacune coûte ({@link Cacher}) ;
 *     {@code {"vue": 8}} : distance de vue, y compris celle qu'annonce le serveur ; à jouer loin de l'endroit filmé, avant d'y aller : les morceaux de
 *     carte trop lointains, jetés à leur arrivée, ne sont renvoyés qu'à un joueur qui revient ;
 *     {@code {"widgets": true}} : boutons et champs de l'écran ouvert dans le journal ; {@code {"bouton": "Créer"}} : clic sur
 *     le bouton qui porte ce texte ; {@code {"champ": 0, "valeur": "TST"}} : texte tapé dans le n-ième champ de saisie ;
 *     {@code {"profil_cpu": "nom", "secondes": 30}} : où passe le temps du fil de rendu ({@link Profileur}) ;
 *     {@code {"tir_cible": "HzBot001", ...}} : tirs réels sur un joueur qui court, touches comptées ({@link TirCible}) ;
 *     {@code {"conduire": "N1", "points": [[x, y, z, gauche, droite], ...], "secondes": 50}} : au volant, suit une ligne avec les vraies touches du
 *     véhicule ; positions, vitesse, hauteur des roues et secousses dans le journal ({@link Conduire}) ;
 *     {@code {"plein": 100}} puis {@code {"monter": "fourgon", "cote": "gauche"}}, {@code {"descendre": true}} : réservoir, vrai clic droit sur la
 *     carrosserie, vraie touche pour sortir ; « RÉUSSI » ou « RATÉ » à chaque fois, la partie échoue si une rate ({@link ABord}) ;
 *     {@code {"reseau": [60, 5]}} : ping simulé entre le jeu et le serveur ;</li>
 *     <li>(23/12, bases) {@code {"viser": [x, y, z]}} : regarde ce point du monde ; {@code {"roue": "tenir"}} puis
 *     {@code {"roue": 0}} : la roue du plan ou du marteau (CRac) reste ouverte, puis son n-ième choix (0 = en haut, puis dans le
 *     sens des aiguilles) ; {@code {"pieces": "nom"}} : pièces de base vues par le jeu et verdict du plan, dans le journal ;</li>
 *     <li>(23/12, écrans) {@code {"clics": 300, "nom": "clan", "ouvrir": {"commande": "clan"}, "eviter": ["dissoudre"]}} : gestes au
 *     hasard dans un écran, erreurs dans le journal ({@link Martelage}) ;</li>
 *     <li>(24/12, personnages) {@code {"perso": "hair_style=crew shirt_style=hoodie"}} : apparence du joueur ;
 *     {@code {"persos": ["...", "..."], "distance": 5}} : une rangée de personnages immobiles devant lui ({@link Persos}) ;</li>
 *     <li>(24/12, film) {@code {"travelling": "nom", "points": [[x, y, z, lacet, tangage], ...], "secondes": 8}} : la caméra suit une courbe douce, chaque
 *     image est enregistrée ({@link Travelling}) ;</li>
 *     <li>(24/12, première heure d'un joueur, {@link Vie}) {@code {"etat": "nom"}} : vie, faim, combat et inventaire en toutes lettres ;
 *     {@code {"contenu": "nom"}} et {@code {"prendre": 3, "objet": "tacz:"}} : ce que contient le coffre ouvert, et le prendre ({@code "poser": true} :
 *     l'inverse) ; {@code {"viser_bloc": "heraliz_loot:t2_.*", "rayon": 5}}, {@code {"viser_loin": "heralizcrates:"}} (le regard d'ici le plus loin du
 *     centre du bloc annoncé, et combien le sont trop), {@code {"viser_entite": "heraliz_quetes:pnj", "nom": "Mila"}} : regarde le
 *     plus proche ; {@code {"entites": "nom", "rayon": 32}} ; {@code {"releve": "nom", "zone": [x0, y0, z0, x1, y1, z1]}} : deux fois, dit ce qui a changé
 *     entre les deux ; {@code {"repondre": "visiter"}} : réponse à un PNJ ; {@code {"reconnecter": 60}} : quitte et revient
 *     ({@code "tuer": true} : le serveur est tué net pendant ce temps, puis redémarre) ; {@code {"arbres": "nom", "rayon": 32}} : arbres et souches autour ; bandeaux, radio et suivi des quêtes sont écrits dans le journal
 *     (« bandeau< », « barre< », « radio< », « suivi< », « dialogue< ») ;</li>
 *     <li>(24/12, carte du monde, {@link CarteM}) {@code {"carte_vue": [x, z, 0.5]}} : place la carte ouverte ; {@code {"memoire": "nom"}} : mémoire du jeu ;</li>
 *     <li>(02/01) {@code {"grande_image": "nom"}} : place qui reste dans la grande image des blocs ({@link GrandeImage}) ;</li>
 *     <li>(28/12) {@code {"onglet_creatif": "cfm:creative_tab"}}, {@code "compter"}, {@code "liste"} : menu créatif ;</li>
 *     <li>{@code {"capture": "nom"}} : image {@code screenshots/nom.png} et une ligne dans {@code capture/journal.txt} (classe
 *     de l'écran ouvert) ; {@code {"fermer": true}} ; {@code {"fin": true}} : le jeu se ferme.</li>
 * </ul>
 */
public final class Script {
    private Script() {
    }

    private static final Logger LOG = LogUtils.getLogger();
    private static List<JsonObject> etapes;
    private static boolean charge;
    private static int index, attente, depart = 200, dansLeMonde;
    private static final List<KeyMapping> tenues = new ArrayList<>();
    private static int tenueTicks;
    /** Vrais appuis en cours (étape « appui ») : touche ou bouton de souris, ticks restants. */
    private static final List<InputConstants.Key> appuis = new ArrayList<>();
    private static int appuiTicks;
    private static java.lang.reflect.Method souris;
    private static String ecranAttendu;
    private static int niveauAttendu = -1;
    /** Étape « redemander » : commande tapée de nouveau de temps en temps tant que {@code jusqua} n'est pas venu dans le journal. */
    private static String redemande;
    private static java.util.regex.Pattern jusqua;
    private static boolean jusquaVu;
    private static int redemandeTous, redemandeDans;
    private static CompletableFuture<Void> rechargement;
    private static List<String> packsDepart;
    private static boolean tirs, conduite, gestes;

    static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        if (!charge) charger(mc);
        if (etapes != null && index < etapes.size() && mc.level == null && mc.screen instanceof DisconnectedScreen d) {
            // mis dehors par le serveur (23/12) : la raison dans le journal, et le jeu se ferme au lieu d'attendre pour rien
            index = etapes.size();
            journal(mc, "deconnecte> " + d.getNarrationMessage().getString().replace('\n', ' '));
            mc.stop();
            return;
        }
        if (etapes != null && mc.level == null && Vie.revenir(mc)) return;     // étape « reconnecter »
        if (etapes == null || index >= etapes.size() || mc.player == null || mc.level == null) return;
        if (mc.getOverlay() != null) return;   // écran de chargement (textures refaites après un changement de profil) : les gestes seraient perdus
        if (++dansLeMonde < depart) return;
        if (dansLeMonde % 10 == 0) Vie.ecouter(l -> journal(mc, l));
        if (rechargement != null) {
            // textures en cours de rechargement (étape « packs »)
            if (!rechargement.isDone() || mc.getOverlay() != null) return;
            rechargement = null;
        }
        if (!tenues.isEmpty() && --tenueTicks <= 0) {
            for (KeyMapping k : tenues) k.setDown(false);
            tenues.clear();
        }
        if (!appuis.isEmpty() && --appuiTicks <= 0) relacher(mc);
        if (Martelage.actif()) {   // clics au hasard en cours (étape « clics »)
            Martelage.tick(mc);
            return;
        }
        if (ecranAttendu != null) {
            boolean ok = mc.screen != null && mc.screen.getClass().getSimpleName().contains(ecranAttendu);
            if (!ok && attente-- > 0) return;
            if (!ok) journal(mc, "ecran attendu absent : " + ecranAttendu + " (ouvert : " + nomEcran(mc.screen) + ")");
            ecranAttendu = null;
            attente = 0;
        }
        if (niveauAttendu >= 0) {
            int n = mc.player.experienceLevel;
            boolean la = niveauAttendu == 0 ? n == 0 : n >= niveauAttendu;
            if (!la && attente-- > 0) return;
            if (!la) journal(mc, "niveau attendu jamais vu : " + niveauAttendu + " (niveau " + n + ")");
            niveauAttendu = -1;
            attente = 0;
        }
        if (jusqua != null) {
            if (!jusquaVu && attente-- > 0) {
                if (redemandeDans-- <= 0) {
                    redemandeDans = redemandeTous;
                    journal(mc, "console> " + redemande);
                }
                return;
            }
            if (!jusquaVu) journal(mc, "redemande en vain : " + redemande + " (jamais vu : " + jusqua + ")");
            jusqua = null;
            attente = 0;
        }
        if (attente > 0) {
            attente--;
            return;
        }
        if (tirs && TirCible.actif()) return;   // essai de tir en cours (étape « tir_cible »)
        tirs = false;
        if (conduite && Conduire.actif()) return;   // le joueur est au volant (étape « conduire »)
        conduite = false;
        if (gestes && ABord.actif()) {   // plein, montée ou sortie du véhicule en cours
            ABord.tick(mc);
            return;
        }
        gestes = false;
        if (Mesure.active() || Decoupe.active() || Comparer.actif() || Envois.actif()) return;   // étapes « mesurer », « decouper » et « comparer »
        if (Travelling.actif()) return;         // film en cours (étape « travelling »)
        JsonObject o = etapes.get(index);
        if (Verifier.actif() && (o.has("fin") || o.has("verifier") || o.has("mesurer"))) return;   // une comparaison en cours va jusqu'au bout avant la suivante, une mesure ou la fin
        index++;
        try {
            jouer(mc, o);
        } catch (RuntimeException ex) {
            journal(mc, "etape " + index + " en erreur (" + o + ") : " + ex);
        }
    }

    private static List<String> textes(JsonArray l) {
        List<String> r = new ArrayList<>();
        for (JsonElement e : l) r.add(e.getAsString());
        return r;
    }

    private static void jouer(Minecraft mc, JsonObject o) {
        if (o.has("commande")) {
            mc.player.connection.sendCommand(o.get("commande").getAsString());
        } else if (o.has("chat")) {
            mc.player.connection.sendChat(o.get("chat").getAsString());
        } else if (o.has("touche")) {
            KeyMapping k = touche(mc, o.get("touche").getAsString());
            if (k != null) KeyMapping.click(k.getKey());
            else journal(mc, "touche inconnue : " + o.get("touche").getAsString());
        } else if (o.has("clic")) {
            // clic dans l'écran ouvert, en pixels de la fenêtre (comme sur les captures) ; troisième nombre : bouton (1 = droit)
            JsonArray a = o.getAsJsonArray("clic");
            if (mc.screen != null) {
                double k = (double) mc.getWindow().getGuiScaledWidth() / mc.getWindow().getWidth();
                double x = a.get(0).getAsDouble() * k, y = a.get(1).getAsDouble() * k;
                mc.screen.mouseMoved(x, y);
                int bouton = a.size() > 2 ? a.get(2).getAsInt() : 0;
                mc.screen.mouseClicked(x, y, bouton);
                if (mc.screen != null) mc.screen.mouseReleased(x, y, bouton);
            }
        } else if (o.has("texte")) {
            if (mc.screen != null) for (char c : o.get("texte").getAsString().toCharArray()) mc.screen.charTyped(c, 0);
        } else if (o.has("touche_ecran")) {
            // code GLFW : 257 Entrée, 258 Tab, 256 Échap, 259 Retour arrière, 262/263 flèches droite/gauche
            if (mc.screen != null) mc.screen.keyPressed(o.get("touche_ecran").getAsInt(), 0, 0);
        } else if (o.has("souris")) {
            // survol (bulles d'aide) en pixels de la fenêtre
            JsonArray a = o.getAsJsonArray("souris");
            double k = (double) mc.getWindow().getGuiScaledWidth() / mc.getWindow().getWidth();
            org.lwjgl.glfw.GLFW.glfwSetCursorPos(mc.getWindow().getWindow(), a.get(0).getAsDouble(), a.get(1).getAsDouble());
            if ((Object) mc.mouseHandler instanceof fr.heraliz.capture.client.mixin.SourisAcces m) {
                m.heraliz$x(a.get(0).getAsDouble() * mc.getWindow().getScreenWidth() / mc.getWindow().getWidth());
                m.heraliz$y(a.get(1).getAsDouble() * mc.getWindow().getScreenHeight() / mc.getWindow().getHeight());
            }
            if (mc.screen != null) mc.screen.mouseMoved(a.get(0).getAsDouble() * k, a.get(1).getAsDouble() * k);
        } else if (o.has("reapparaitre")) {
            mc.player.respawn();
            mc.setScreen(null);
        } else if (o.has("maintenir")) {
            // une touche ou plusieurs à la fois : {"maintenir": ["key.forward", "key.jump"], "ticks": 20}
            JsonElement m = o.get("maintenir");
            List<String> noms = new ArrayList<>();
            if (m.isJsonArray()) for (JsonElement el : m.getAsJsonArray()) noms.add(el.getAsString());
            else noms.add(m.getAsString());
            for (KeyMapping k : tenues) k.setDown(false);
            tenues.clear();
            for (String n : noms) {
                KeyMapping k = touche(mc, n);
                if (k == null) {
                    journal(mc, "touche inconnue : " + n);
                    continue;
                }
                k.setDown(true);
                KeyMapping.click(k.getKey());
                tenues.add(k);
            }
            tenueTicks = o.has("ticks") ? o.get("ticks").getAsInt() : 20;
        } else if (o.has("appui")) {
            appui(mc, o.get("appui"), o.has("ticks") ? o.get("ticks").getAsInt() : 2);
        } else if (o.has("position")) {
            // {"position": "nom"} : position, pose et appui au sol du joueur dans le journal
            journal(mc, String.format(Locale.ROOT, "position %s : %.3f %.3f %.3f pose=%s sol=%s accroupi=%s a_bord=%s tick=%d", o.get("position").getAsString(),
                mc.player.getX(), mc.player.getY(), mc.player.getZ(), mc.player.getPose(), mc.player.onGround(), mc.player.isShiftKeyDown(),
                mc.player.getVehicle() == null ? "non" : mc.player.getVehicle().getDisplayName().getString(), mc.player.tickCount));
        } else if (o.has("plan")) {
            // {"plan": "triangle_floor", "rotation": 0} : pièce choisie dans la roue du plan de construction (CRac)
            try {
                Class<?> kind = Class.forName("fr.heraliz.crac.build.model.PieceKind");
                Object k = kind.getMethod("byId", String.class).invoke(null, o.get("plan").getAsString());
                Class<?> etat = Class.forName("fr.heraliz.crac.build.client.PlanState");
                etat.getMethod("select", kind).invoke(null, k);
                int r = o.has("rotation") ? o.get("rotation").getAsInt() : 0;
                for (int i = 0; i < r; i++) etat.getMethod("rotate").invoke(null);
            } catch (ReflectiveOperationException ex) {
                journal(mc, "plan impossible : " + ex);
            }
        } else if (o.has("ecran")) {
            mc.setScreen(ecran(mc, o.get("ecran").getAsString()));
        } else if (o.has("entite")) {
            entite(mc, o.get("entite").getAsString(), o.has("nom") ? o.get("nom").getAsString() : "");
        } else if (o.has("bloc") && !o.has("marquer")) {
            JsonArray a = o.getAsJsonArray("bloc");
            BlockPos ici = mc.player.blockPosition();
            BlockPos p = new BlockPos(coord(a.get(0), ici.getX()), coord(a.get(1), ici.getY()), coord(a.get(2), ici.getZ()));
            mc.gameMode.useItemOn(mc.player, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(p), Direction.UP, p, false));
        } else if (o.has("regard") && !o.has("aller_marque")) {
            JsonArray a = o.getAsJsonArray("regard");
            mc.player.setYRot(a.get(0).getAsFloat());
            mc.player.setXRot(a.get(1).getAsFloat());
        } else if (o.has("viser")) {
            JsonArray a = o.getAsJsonArray("viser");
            Vec3 v = new Vec3(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble()).subtract(mc.player.getEyePosition());
            mc.player.setYRot((float) Math.toDegrees(Math.atan2(-v.x, v.z)));
            mc.player.setXRot((float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z))));
        } else if (o.has("carte_vue")) {
            JsonArray a = o.getAsJsonArray("carte_vue");
            journal(mc, CarteM.essayer("carte_vue", () -> CarteM.vue(mc, a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsFloat())));
        } else if (o.has("memoire")) {
            journal(mc, CarteM.essayer("memoire", () -> CarteM.memoire(o.get("memoire").getAsString())));
        } else if (o.has("roue")) {
            roue(mc, o.get("roue").getAsString());
        } else if (o.has("pieces")) {
            pieces(mc, o.get("pieces").getAsString());
        } else if (o.has("echelle")) {
            mc.options.guiScale().set(o.get("echelle").getAsInt());
            mc.resizeDisplay();
        } else if (o.has("attendre")) {
            attente = o.get("attendre").getAsInt();
        } else if (o.has("attendre_niveau")) {
            niveauAttendu = o.get("attendre_niveau").getAsInt();
            attente = o.has("max") ? o.get("max").getAsInt() : 1200;
        } else if (o.has("redemander")) {
            redemande = o.get("redemander").getAsString();
            redemandeTous = o.has("toutes_les") ? o.get("toutes_les").getAsInt() : 600;
            redemandeDans = 0;
            jusquaVu = false;
            attente = o.has("max") ? o.get("max").getAsInt() : 12_000;
            jusqua = java.util.regex.Pattern.compile(o.get("jusqua").getAsString());
        } else if (o.has("attendre_ecran")) {
            ecranAttendu = o.get("attendre_ecran").getAsString();
            attente = o.has("max") ? o.get("max").getAsInt() : 100;
        } else if (o.has("capture")) {
            String nom = o.get("capture").getAsString().replaceAll("[^a-zA-Z0-9_-]", "_");
            Screenshot.grab(mc.gameDirectory, nom + ".png", mc.getMainRenderTarget(), c -> { });
            journal(mc, "capture " + nom + " : " + nomEcran(mc.screen));
        } else if (o.has("console")) {
            journal(mc, "console> " + o.get("console").getAsString());
        } else if (o.has("cacher_hud")) {
            mc.options.hideGui = o.get("cacher_hud").getAsBoolean();
        } else if (o.has("case")) {
            mc.player.getInventory().selected = Math.floorMod(o.get("case").getAsInt(), 9);
        } else if (o.has("fov")) {
            mc.options.fov().set(o.get("fov").getAsInt());
        } else if (o.has("profil")) {
            profil(mc, o.get("profil").getAsString());
        } else if (o.has("lumiere_douce")) {
            mc.options.ambientOcclusion().set(o.get("lumiere_douce").getAsBoolean());      // son rappel reconstruit les tronçons
        } else if (o.has("packs")) {
            packs(mc, o.getAsJsonArray("packs"));
        } else if (o.has("langue")) {
            mc.options.languageCode = o.get("langue").getAsString();
            mc.getLanguageManager().setSelected(mc.options.languageCode);
            rechargement = mc.reloadResourcePacks();
        } else if (o.has("vise")) {
            journal(mc, "vise " + o.get("vise").getAsString() + " : " + vise(mc));
        } else if (o.has("lire")) {
            JsonArray a = o.getAsJsonArray("lire");
            BlockPos ici = mc.player.blockPosition();
            BlockPos p = new BlockPos(coord(a.get(0), ici.getX()), coord(a.get(1), ici.getY()), coord(a.get(2), ici.getZ()));
            journal(mc, "bloc " + p.toShortString() + " : " + mc.level.getBlockState(p));
        } else if (o.has("mesurer")) {
            Mesure.lancer(o.get("mesurer").getAsString(), o.has("secondes") ? o.get("secondes").getAsInt() : 10, s -> journal(mc, s));
        } else if (o.has("decouper")) {
            Decoupe.lancer(o.get("decouper").getAsString(), o.has("images") ? o.get("images").getAsInt() : 15, s -> journal(mc, s));
        } else if (o.has("foule")) {
            if (o.has("distances")) {
                List<Double> d = new ArrayList<>();
                for (JsonElement e : o.getAsJsonArray("distances")) d.add(e.getAsDouble());
                Foule.aligner(mc, d);
            } else Foule.poser(mc, o.get("foule").getAsInt(), o.has("rayon") ? o.get("rayon").getAsDouble() : 14, o.has("sans") ? textes(o.getAsJsonArray("sans")) : List.of(), o.has("complet"), o.has("situations"));
        } else if (o.has("boites")) {
            mc.getEntityRenderDispatcher().setRenderHitBoxes(o.get("boites").getAsBoolean());
        } else if (o.has("joueurs")) {
            NomsVus.dire(mc, o, s -> journal(mc, s));
        } else if (o.has("regle_noms")) {
            regleNoms(o.get("regle_noms").getAsString());
        } else if (o.has("embarquer")) {
            journal(mc, "embarquer : " + Foule.embarquer(mc));
        } else if (o.has("noms")) {
            // noms des joueurs de la foule toujours affichés, ou comme le jeu le décide ; dit ce qu'il en décidait
            Foule.nomsForces = o.get("noms").getAsBoolean();
            journal(mc, "noms : " + Foule.constat);
            Foule.constat = null;
        } else if (o.has("peindre")) {
            SansPeinture.regler(mc, !o.get("peindre").getAsBoolean());
        } else if (o.has("illimite")) {
            // sans la limite d'images par seconde du profil graphique, puis avec
            mc.getWindow().setFramerateLimit(o.get("illimite").getAsBoolean() ? 260 : mc.options.framerateLimit().get());
        } else if (o.has("creations")) {
            // le script continue pendant la mesure (faire suivre d'une attente)
            Creations.lancer(mc, o.get("creations").getAsString(), o.has("secondes") ? o.get("secondes").getAsInt() : 15, s -> journal(mc, s));
        } else if (o.has("acoups")) {
            // le script continue pendant la mesure (faire suivre d'une course, puis d'une attente)
            Acoups.lancer(mc, o.get("acoups").getAsString(), o.has("secondes") ? o.get("secondes").getAsInt() : 30, s -> journal(mc, s));
        } else if (o.has("verifier")) {
            // le script continue pendant la comparaison (faire suivre d'une course, ou d'une attente)
            Verifier.lancer(o.get("verifier").getAsString().replaceAll("[^a-zA-Z0-9_-]", "_"), textes(o.getAsJsonArray("avant")), o.has("secondes") ? o.get("secondes").getAsInt() : 4,
                    o.has("tourner") && o.get("tourner").getAsBoolean(), o.has("neuf_dabord") && o.get("neuf_dabord").getAsBoolean(),
                    o.has("routes_libres") && o.get("routes_libres").getAsBoolean(), s -> journal(mc, s));
        } else if (o.has("caches_allumes")) {
            // murs qui cachent, quel que soit le réglage du serveur ; ensuite « basculer » : ["caches"] les coupe
            Cacher.caches = o.get("caches_allumes").getAsBoolean();
            Cacher.bascules(List.of());
        } else if (o.has("exiger_caches")) {
            int n = Verifier.caches("ecartes");
            journal(mc, "exiger_caches : " + n + " morceaux du champ laissés de côté, " + o.get("exiger_caches").getAsInt() + " attendus au moins");
            if (n < o.get("exiger_caches").getAsInt()) {
                // la suite ne prouverait rien : on s'arrête tout de suite
                try {
                    journal(mc, "ECHEC, script arrete : " + Class.forName("fr.heralisz.utils.ambiance.Caches").getMethod("etat").invoke(null));
                } catch (ReflectiveOperationException | LinkageError ex) {
                    journal(mc, "ECHEC, script arrete : " + ex);
                }
                index = etapes.size();
                mc.stop();
                return;
            }
        } else if (o.has("caches")) {
            try {
                journal(mc, "caches " + o.get("caches").getAsString() + " : " + Class.forName("fr.heralisz.utils.ambiance.Caches").getMethod("etat").invoke(null));
            } catch (ReflectiveOperationException | LinkageError ex) {
                journal(mc, "caches : " + ex);
            }
        } else if (o.has("grande_image")) {
            GrandeImage.relever(mc, o, s -> journal(mc, s));
        } else if (o.has("envois")) {
            Envois.lancer(o.get("envois").getAsString(), s -> journal(mc, s));
        } else if (o.has("fenetre")) {
            JsonArray a = o.getAsJsonArray("fenetre");
            mc.getWindow().setWindowed(a.get(0).getAsInt(), a.get(1).getAsInt());
        } else if (o.has("legers")) {
            try {
                journal(mc, "legers " + o.get("legers").getAsString() + " : " + Class.forName("fr.heraliz.noyau.client.leger.Legers").getMethod("detail").invoke(null));
            } catch (ReflectiveOperationException | LinkageError ex) {
                journal(mc, "legers : " + ex);
            }
        } else if (o.has("basculer")) {
            Cacher.bascules(textes(o.getAsJsonArray("basculer")));
        } else if (o.has("comparer")) {
            List<String> avant = textes(o.getAsJsonArray("avant"));
            if (o.has("balles")) Foule.tirer(mc, o.get("balles").getAsInt());
            Comparer.lancer(o.get("comparer").getAsString().replaceAll("[^a-zA-Z0-9_-]", "_"), avant, o.has("interface"), s -> journal(mc, s));
        } else if (o.has("vue") && !o.has("travelling")) {
            // réglage du joueur, et vue annoncée par le serveur : Mohist annonce celle de server.properties, plus courte que ce qu'il envoie
            mc.options.renderDistance().set(o.get("vue").getAsInt());
            mc.getConnection().handleSetChunkCacheRadius(new ClientboundSetChunkCacheRadiusPacket(o.get("vue").getAsInt()));
        } else if (o.has("travelling")) {
            Travelling.lancer(mc, o, l -> journal(mc, l));
        } else if (o.has("cacher")) {
            Cacher.appliquer(mc, o.getAsJsonArray("cacher"));
        } else if (o.has("profil_cpu")) {
            // le script continue pendant la mesure (faire suivre d'une attente)
            new Profileur(mc.gameDirectory.toPath().resolve("capture"), o.get("profil_cpu").getAsString(), o.has("secondes") ? o.get("secondes").getAsInt() : 30).start();
        } else if (o.has("tir_cible")) {
            tirs = true;
            TirCible.lancer(mc, o, l -> journal(mc, l));
        } else if (o.has("conduire")) {
            conduite = true;
            Conduire.lancer(mc, o, s -> journal(mc, s));
        } else if (o.has("reglage_recu")) {
            // {"reglage_recu": "monterArmeEnMain", "valeur": true} : réglage vrai/faux de heraliz_affichage-server.toml, comme si le serveur l'avait envoyé à ce joueur
            try {
                Class.forName("fr.heraliz.noyau.AffichageConfig").getField(o.get("reglage_recu").getAsString()).setBoolean(null, o.get("valeur").getAsBoolean());
            } catch (ReflectiveOperationException ex) {
                journal(mc, "réglage impossible : " + ex);
            }
        } else if (o.has("ghillies")) {
            // {"ghillies": [false, false]} : intégrale par-dessus le casque et le gilet, mèches qui balancent (heraliz_armory-common.toml), comme si le serveur l'avait envoyé
            JsonArray a = o.getAsJsonArray("ghillies");
            try {
                Class.forName("fr.heraliz.armory.armor.ReglagesArmurerie").getMethod("definirGhillies", boolean.class, boolean.class).invoke(null, a.get(0).getAsBoolean(), a.get(1).getAsBoolean());
                journal(mc, "ghillies : " + a);
            } catch (ReflectiveOperationException ex) {
                journal(mc, "réglage impossible : " + ex);
            }
        } else if (o.has("monter") || o.has("plein") || o.has("descendre")) {
            gestes = true;
            ABord.lancer(o, s -> journal(mc, s), (k, action) -> entree(mc, k.getKey(), action));
        } else if (o.has("reseau")) {
            // {"reseau": [60, 5]} : ping simulé et irrégularité (ms), réglés par outils/jeu_essai.py, qui lit cette ligne
            JsonArray a = o.getAsJsonArray("reseau");
            journal(mc, "reseau> " + a.get(0).getAsInt() + " " + (a.size() > 1 ? a.get(1).getAsInt() : 0));
        } else if (o.has("clics")) {
            Martelage.lancer(o, e -> jouer(mc, e), l -> journal(mc, l));
        } else if (o.has("bouton")) {
            bouton(mc, o.get("bouton").getAsString());
        } else if (o.has("onglet_creatif")) {
            ongletCreatif(mc, o.get("onglet_creatif").getAsString());
        } else if (o.has("onglet")) {
            onglet(mc, o.get("onglet").getAsString());
        } else if (o.has("champ")) {
            champ(mc, o.get("champ").getAsInt(), o.has("valeur") ? o.get("valeur").getAsString() : "");
        } else if (o.has("etat")) {
            Vie.etat(mc, o.get("etat").getAsString(), l -> journal(mc, l));
        } else if (o.has("contenu")) {
            Vie.contenu(mc, o.get("contenu").getAsString(), l -> journal(mc, l));
        } else if (o.has("prendre")) {
            Vie.prendre(mc, o, l -> journal(mc, l));
        } else if (o.has("viser_bloc")) {
            Vie.viserBloc(mc, o, l -> journal(mc, l));
        } else if (o.has("viser_entite")) {
            Vie.viserEntite(mc, o, l -> journal(mc, l));
        } else if (o.has("entites")) {
            Vie.entites(mc, o, l -> journal(mc, l));
        } else if (o.has("releve")) {
            Vie.releve(mc, o, l -> journal(mc, l));
        } else if (o.has("marquer")) {
            Vie.marquer(mc, o, l -> journal(mc, l));
        } else if (o.has("viser_loin")) {
            Vie.viserLoin(mc, o, l -> journal(mc, l));
        } else if (o.has("viser_marque")) {
            Vie.viserMarque(mc, o, l -> journal(mc, l));
        } else if (o.has("aller_marque")) {
            Vie.allerMarque(mc, o, l -> journal(mc, l));
        } else if (o.has("repondre")) {
            Vie.repondre(mc, o.get("repondre").getAsString(), l -> journal(mc, l));
        } else if (o.has("reconnecter")) {
            Vie.partir(mc, o.get("reconnecter").getAsInt(), o.has("tuer") && o.get("tuer").getAsBoolean(), l -> journal(mc, l));
        } else if (o.has("arbres")) {
            Vie.arbres(mc, o, l -> journal(mc, l));
        } else if (o.has("widgets")) {
            if (mc.screen == null) journal(mc, "widgets : aucun écran");
            else for (AbstractWidget w : widgets(mc.screen)) {
                journal(mc, "widget " + w.getClass().getSimpleName() + " [" + w.getMessage().getString() + "] " + w.getX() + "," + w.getY()
                    + " " + w.getWidth() + "x" + w.getHeight() + (w.active ? "" : " inactif") + (w.visible ? "" : " caché"));
            }
        } else if (o.has("perso") || o.has("persos")) {
            // personnages choisis pour les photos (24/12), chez le client seulement
            try {
                if (o.has("perso")) Persos.joueur(mc, o.get("perso").getAsString());
                else Persos.rangee(mc, o);
            } catch (ReflectiveOperationException | LinkageError ex) {
                journal(mc, "perso impossible : " + ex);
            }
        } else if (o.has("ips")) {
            journal(mc, "ips " + o.get("ips").getAsString() + " : " + mc.fpsString);
        } else if (o.has("fermer")) {
            if (mc.screen instanceof AbstractContainerScreen<?>) mc.player.closeContainer();
            else mc.setScreen(null);
        } else if (o.has("fin")) {
            journal(mc, "fin du script");
            mc.stop();
        }
    }

    /**
     * Vrai appui, comme avec le clavier ou la souris : passe par les événements d'entrée de Forge (TaCZ, voix, roues… ne
     * regardent pas l'état des touches de Minecraft) ; relâché après {@code ticks}. Une touche ou plusieurs.
     */
    private static void appui(Minecraft mc, JsonElement noms, int ticks) {
        relacher(mc);
        List<String> l = new ArrayList<>();
        if (noms.isJsonArray()) for (JsonElement el : noms.getAsJsonArray()) l.add(el.getAsString());
        else l.add(noms.getAsString());
        for (String n : l) {
            KeyMapping k = touche(mc, n);
            if (k == null || k.isUnbound()) {
                journal(mc, "touche inconnue ou sans réglage : " + n);
                continue;
            }
            appuis.add(k.getKey());
            entree(mc, k.getKey(), 1);
        }
        appuiTicks = ticks;
    }

    private static void relacher(Minecraft mc) {
        for (InputConstants.Key k : appuis) entree(mc, k, 0);
        appuis.clear();
    }

    /** {@code action} de GLFW : 1 enfoncé, 0 relâché. */
    static void entree(Minecraft mc, InputConstants.Key k, int action) {
        long fenetre = mc.getWindow().getWindow();
        if (k.getType() != InputConstants.Type.MOUSE) {
            mc.keyboardHandler.keyPress(fenetre, k.getValue(), 0, action, 0);
            return;
        }
        try {
            if (souris == null) {
                // MouseHandler.onPress(fenêtre, bouton, action, modificateurs), privé
                souris = ObfuscationReflectionHelper.findMethod(net.minecraft.client.MouseHandler.class, "m_91530_",
                    long.class, int.class, int.class, int.class);
            }
            souris.invoke(mc.mouseHandler, fenetre, k.getValue(), action, 0);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            journal(mc, "clic de souris impossible : " + ex);
        }
    }

    /** Messages du chat reçus (refus, réponses des commandes) : dans le journal de la capture. */
    static void chat(ClientChatReceivedEvent e) {
        Minecraft mc = Minecraft.getInstance();
        if (etapes != null) journal(mc, "chat< " + e.getMessage().getString().replace('\n', ' '));
    }

    /** Bandeau montré au joueur (à droite, ou au-dessus de la barre d'objets), noté par {@code BandeauMixin}. */
    public static void bandeau(String ou, String texte) {
        if (etapes != null && !texte.isBlank()) journal(Minecraft.getInstance(), ou + "< " + texte.replace('\n', ' '));
    }

    /** Profil graphique de HeraliZ Interface (performance, equilibre, qualite), mipmaps comprises. */
    private static void profil(Minecraft mc, String nom) {
        try {
            Class<?> q = Class.forName("fr.heraliz.interfaces.client.Qualite");
            Class<?> p = Class.forName("fr.heraliz.interfaces.client.Qualite$Profil");
            for (Object x : p.getEnumConstants()) {
                if (((Enum<?>) x).name().equalsIgnoreCase(nom)) {
                    q.getMethod("appliquer", p).invoke(null, x);
                    q.getMethod("appliquerMipmaps").invoke(null);
                    return;
                }
            }
            journal(mc, "profil inconnu : " + nom);
        } catch (ReflectiveOperationException ex) {
            journal(mc, "profil impossible : " + ex);
        }
    }

    /** Packs de ressources du dossier resourcepacks/ ajoutés par-dessus ceux de départ ; l'étape suivante attend la fin. */
    private static void packs(Minecraft mc, JsonArray noms) {
        PackRepository depot = mc.getResourcePackRepository();
        if (packsDepart == null) packsDepart = new ArrayList<>(depot.getSelectedIds());
        depot.reload();
        List<String> ids = new ArrayList<>(packsDepart);
        for (JsonElement el : noms) {
            if (depot.isAvailable(el.getAsString())) ids.add(el.getAsString());
            else journal(mc, "pack absent : " + el.getAsString() + " (vus : " + depot.getAvailableIds() + ")");
        }
        depot.setSelected(ids);
        journal(mc, "packs : " + depot.getSelectedIds());
        rechargement = mc.reloadResourcePacks();
    }

    static List<AbstractWidget> widgets(Screen s) {
        List<AbstractWidget> l = new ArrayList<>();
        for (GuiEventListener g : s.children()) if (g instanceof AbstractWidget w) l.add(w);
        return l;
    }

    private static void cliquer(Screen s, AbstractWidget w) {
        double x = w.getX() + w.getWidth() / 2.0, y = w.getY() + w.getHeight() / 2.0;
        s.mouseMoved(x, y);
        s.mouseClicked(x, y, 0);
        s.mouseReleased(x, y, 0);
    }

    /** Clic sur le premier bouton visible et actif de l'écran dont le texte contient celui-ci. */
    private static void bouton(Minecraft mc, String texte) {
        if (mc.screen != null) {
            for (AbstractWidget w : widgets(mc.screen)) {
                if (w.visible && w.active && w.getMessage().getString().toLowerCase(Locale.ROOT).contains(texte.toLowerCase(Locale.ROOT))) {
                    cliquer(mc.screen, w);
                    return;
                }
            }
        }
        journal(mc, "bouton introuvable : " + texte + " (écran " + nomEcran(mc.screen) + ")");
    }

    /**
     * {@code {"onglet_creatif": "cfm:creative_tab"}} : ouvre le menu créatif sur cet onglet ; {@code "compter"} : combien d'objets l'onglet ouvert montre à cet
     * instant, et combien sortent en cube violet et noir (à jouer une étape plus tard : certains mods remplissent leur onglet à l'image suivante) ; {@code "liste"} :
     * les identifiants des onglets.
     */
    private static void ongletCreatif(Minecraft mc, String nom) {
        var registre = net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB;
        if (nom.equals("liste")) {
            registre.forEach(t -> journal(mc, "onglet_creatif> " + registre.getKey(t) + " « " + t.getDisplayName().getString() + " »"));
            return;
        }
        if (nom.equals("compter")) {
            if (!(mc.screen instanceof net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen s)) {
                journal(mc, "onglet_creatif> pas de menu créatif ouvert");
                return;
            }
            var absent = mc.getModelManager().getMissingModel();
            StringBuilder b = new StringBuilder();
            int n = 0;
            for (var pile : s.getMenu().items) {
                if (pile.isEmpty() || mc.getItemRenderer().getItemModelShaper().getItemModel(pile) != absent) continue;
                if (n++ < 12) b.append(' ').append(ForgeRegistries.ITEMS.getKey(pile.getItem()));
            }
            journal(mc, "onglet_creatif> " + s.getMenu().items.size() + " objets, " + n + " sans image" + b);
            return;
        }
        var t = registre.get(new net.minecraft.resources.ResourceLocation(nom));
        if (t == null || mc.player == null) {
            journal(mc, "onglet_creatif> introuvable : " + nom);
            return;
        }
        var s = new net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen(mc.player, mc.player.connection.enabledFeatures(), true);
        mc.setScreen(s);
        try {
            ObfuscationReflectionHelper.findMethod(net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen.class, "m_98560_",
                    net.minecraft.world.item.CreativeModeTab.class).invoke(s, t);
        } catch (ReflectiveOperationException ex) {
            journal(mc, "onglet_creatif> impossible : " + ex);
        }
    }

    /** {@code {"onglet": "MEMBRES"}} : onglet d'un écran qui a une méthode {@code onglet(<énumération>)} (écran de clan). */
    private static void onglet(Minecraft mc, String nom) {
        if (mc.screen != null) {
            for (java.lang.reflect.Method m : mc.screen.getClass().getMethods()) {
                if (!m.getName().equals("onglet") || m.getParameterCount() != 1 || !m.getParameterTypes()[0].isEnum()) continue;
                for (Object v : m.getParameterTypes()[0].getEnumConstants()) {
                    if (!((Enum<?>) v).name().equalsIgnoreCase(nom)) continue;
                    try {
                        m.invoke(mc.screen, v);
                    } catch (ReflectiveOperationException ex) {
                        journal(mc, "onglet impossible : " + nom + " (" + ex + ")");
                    }
                    return;
                }
            }
        }
        journal(mc, "onglet introuvable : " + nom + " (écran " + nomEcran(mc.screen) + ")");
    }

    /** Clic dans le n-ième champ de saisie de l'écran (0 = le premier), puis texte tapé. */
    private static void champ(Minecraft mc, int n, String valeur) {
        if (mc.screen != null) {
            for (AbstractWidget w : widgets(mc.screen)) {
                boolean saisie = false;
                for (Class<?> c = w.getClass(); c != null; c = c.getSuperclass()) {
                    String nom = c.getSimpleName();
                    saisie |= nom.contains("EditBox") || nom.contains("Field") || nom.contains("Champ");
                }
                if (saisie && n-- == 0) {
                    cliquer(mc.screen, w);
                    for (char c : valeur.toCharArray()) mc.screen.charTyped(c, 0);
                    return;
                }
            }
        }
        journal(mc, "champ de saisie introuvable (écran " + nomEcran(mc.screen) + ")");
    }

    /** Roue du plan ou du marteau (CRac) : « tenir » la garde ouverte sans bouton tenu, un nombre prend ce choix. */
    private static void roue(Minecraft mc, String quoi) {
        try {
            Class<?> c = Class.forName("fr.heraliz.crac.build.client.RadialMenuScreen");
            if (quoi.equals("tenir")) {
                c.getField("benchHold").setBoolean(null, true);
                return;
            }
            if (!c.isInstance(mc.screen)) {
                journal(mc, "roue " + quoi + " : aucune roue ouverte (écran " + nomEcran(mc.screen) + ")");
                return;
            }
            Screen s = mc.screen;
            var choix = c.getDeclaredField("hovered");
            choix.setAccessible(true);
            choix.setInt(s, Integer.parseInt(quoi));
            var prendre = c.getDeclaredMethod("commit");
            prendre.setAccessible(true);
            prendre.invoke(s);
        } catch (ReflectiveOperationException ex) {
            journal(mc, "roue impossible : " + ex);
        }
    }

    /** Pièces de base connues du jeu (reçues du serveur), et ce que le plan en main dit de l'endroit visé. */
    private static void pieces(Minecraft mc, String nom) {
        try {
            Object vue = Class.forName("fr.heraliz.crac.build.world.ClientMirror").getMethod("view").invoke(null);
            java.util.TreeMap<String, Integer> n = new java.util.TreeMap<>();
            for (Object p : (java.util.Collection<?>) vue.getClass().getMethod("allPieces").invoke(vue)) {
                n.merge(p.getClass().getMethod("kind").invoke(p) + " " + p.getClass().getField("tier").get(p), 1, Integer::sum);
            }
            Class<?> plan = Class.forName("fr.heraliz.crac.build.client.PlanController");
            Object verdict = plan.getMethod("status").invoke(null);
            String dit = verdict == null ? "pas de plan en main" : verdict.getClass().getMethod("severity").invoke(verdict) + " « "
                + ((net.minecraft.network.chat.Component) verdict.getClass().getMethod("message").invoke(verdict)).getString() + " »";
            Object marteau = Class.forName("fr.heraliz.crac.build.client.HammerController").getMethod("target").invoke(null);
            journal(mc, "pieces " + nom + " : " + n + " ; plan : " + dit + " ; fantôme : " + plan.getMethod("ghost").invoke(null)
                + " ; marteau : " + (marteau == null ? "rien" : marteau.getClass().getField("tier").get(marteau) + " " + marteau.getClass().getField("hp").get(marteau) + "/"
                + marteau.getClass().getField("maxHp").get(marteau) + " PV, " + marteau.getClass().getField("id").get(marteau) + " " + marteau.getClass().getMethod("key").invoke(marteau)));
        } catch (ReflectiveOperationException ex) {
            journal(mc, "pieces impossible : " + ex);
        }
    }

    private static String vise(Minecraft mc) {
        HitResult h = mc.hitResult;
        if (h instanceof BlockHitResult b && h.getType() == HitResult.Type.BLOCK) {
            return "bloc " + b.getBlockPos().toShortString() + " face " + b.getDirection() + " " + mc.level.getBlockState(b.getBlockPos());
        }
        if (h instanceof EntityHitResult en) return "entite " + ForgeRegistries.ENTITY_TYPES.getKey(en.getEntity().getType());
        return "rien";
    }

    /** Coordonnée absolue (nombre) ou relative au joueur (« ~2 »). */
    private static int coord(JsonElement e, int ici) {
        String s = e.getAsString();
        return s.startsWith("~") ? ici + (s.length() > 1 ? Integer.parseInt(s.substring(1)) : 0) : Integer.parseInt(s);
    }

    private static KeyMapping touche(Minecraft mc, String nom) {
        for (KeyMapping k : mc.options.keyMappings) if (k.getName().equals(nom)) return k;
        return null;
    }

    private static Screen ecran(Minecraft mc, String classe) {
        try {
            Class<?> c = Class.forName(classe);
            try {
                return (Screen) c.getConstructor(Screen.class).newInstance(mc.screen);
            } catch (NoSuchMethodException ex) {
                var k = c.getDeclaredConstructor();
                k.setAccessible(true);
                return (Screen) k.newInstance();
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            journal(mc, "ecran impossible : " + classe + " (" + ex + ")");
            return null;
        }
    }

    private static void entite(Minecraft mc, String type, String nom) {
        ResourceLocation rl = ResourceLocation.tryParse(type);
        Entity meilleur = null;
        double d = 8 * 8;
        for (Entity en : mc.level.entitiesForRendering()) {
            if (en == mc.player || rl == null || !rl.equals(ForgeRegistries.ENTITY_TYPES.getKey(en.getType()))) continue;
            if (!nom.isEmpty() && !en.getDisplayName().getString().toLowerCase(Locale.ROOT).contains(nom.toLowerCase(Locale.ROOT))) continue;
            double dd = en.distanceToSqr(mc.player);
            if (dd < d) {
                d = dd;
                meilleur = en;
            }
        }
        if (meilleur == null) {
            journal(mc, "entite introuvable : " + type + " " + nom);
            return;
        }
        mc.gameMode.interact(mc.player, meilleur, InteractionHand.MAIN_HAND);
    }

    private static String nomEcran(Screen s) {
        return s == null ? "aucun" : s.getClass().getName();
    }

    private static void charger(Minecraft mc) {
        charge = true;
        Path f = mc.gameDirectory.toPath().resolve("capture").resolve("script.json");
        if (!Files.exists(f)) return;
        try {
            JsonObject o = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
            if (o.has("depart")) depart = o.get("depart").getAsInt();
            etapes = new ArrayList<>();
            for (JsonElement el : o.getAsJsonArray("etapes")) etapes.add(el.getAsJsonObject());
            LOG.info("[capture] script : {} etapes", etapes.size());
        } catch (IOException | RuntimeException ex) {
            LOG.error("[capture] script illisible", ex);
        }
    }

    /** Réglage {@code noms_carte} changé chez ce joueur seulement, comme si le serveur l'avait envoyé. */
    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void regleNoms(String regle) {
        try {
            java.lang.reflect.Field f = Class.forName("fr.heraliz.noyau.AffichageConfig").getField("nomsCarte");
            f.set(null, Enum.valueOf((Class) f.getType(), regle));
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("reglage noms_carte", e);
        }
    }

    private static void journal(Minecraft mc, String ligne) {
        LOG.info("[capture] {}", ligne);
        if (jusqua != null && !ligne.startsWith("console> ") && jusqua.matcher(ligne).find()) jusquaVu = true;
        try {
            Path f = mc.gameDirectory.toPath().resolve("capture").resolve("journal.txt");
            Files.createDirectories(f.getParent());
            Files.writeString(f, ligne + "\n", StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException ignore) {
            // le journal du jeu suffit
        }
    }
}
