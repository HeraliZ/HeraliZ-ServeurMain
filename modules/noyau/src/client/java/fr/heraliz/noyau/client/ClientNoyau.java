package fr.heraliz.noyau.client;

import fr.heraliz.noyau.pont.Partie;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.eventbus.api.IEventBus;

/**
 * Partie client du noyau : indicateur « EN COMBAT », analyse du jeu ({@code /diagclient}, {@code /diag client}), dessin
 * commun des zones de la carte ({@link fr.heraliz.noyau.client.zones.ZoneDessin}), badge de rareté des infobulles
 * ({@link BadgeRarete}), effets à l'écran de jeu ({@link fr.heraliz.noyau.client.effets.EffetsHud}), pièces des écrans
 * en verre ({@link fr.heraliz.noyau.client.kit.EcranVerre}).
 */
public final class ClientNoyau implements Partie {
   @Override
   public void init(IEventBus busMod) {
      fr.heraliz.noyau.client.diag.DiagClient.init();
      // versions légères des objets de décor et des arbres vus de loin (24/12), réglages du joueur : heraliz_noyau-client.toml
      net.minecraftforge.fml.ModLoadingContext.get().registerConfig(net.minecraftforge.fml.config.ModConfig.Type.CLIENT,
            fr.heraliz.noyau.client.leger.ReglagesLegers.SPEC, "heraliz_noyau-client.toml");
      fr.heraliz.noyau.client.leger.Legers.brancher(busMod);
      // foule (24/12) : tenues, corps, noms et ombres en peu d'envois, les plus proches d'abord
      EnvoisGroupes.brancher(net.minecraftforge.common.MinecraftForge.EVENT_BUS);
      TexturesDAvance.enregistrer();   // tenues et armes : images décodées en fond, avant d'être vues (23/12)
      BadgeRarete.enregistrer(busMod);   // badge de rareté des infobulles, dessiné (14/11)
      fr.heraliz.noyau.client.kit.InfobulleVerre.enregistrer();   // infobulles en verre (14/11), partout (23/12)
      fr.heraliz.noyau.client.kit.OuvertureEcran.enregistrer();   // nos écrans s'ouvrent en fondu (23/12)
      fr.heraliz.noyau.client.effets.EffetsHud.enregistrer(busMod);   // effets à l'écran de jeu, V2 (14/11)
      // 18/11 : messages à l'écran dans le style commun (bandeaux à droite, et au-dessus de la barre : BarreActionMixin)
      fr.heraliz.noyau.net.NoyauNet.BANDEAU.brancher(p -> Bandeaux.ajouter(p.titre().getString(),
            p.texte() == null ? null : p.texte().getString(), p.couleur(), p.secondes()));
      busMod.addListener((RegisterGuiOverlaysEvent e) -> e.registerAboveAll("bandeaux", Bandeaux::rendu));
      net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(
            (net.minecraftforge.client.event.ClientPlayerNetworkEvent.LoggingOut e) -> {
               Bandeaux.vider();
               fr.heraliz.noyau.api.EtatClient.terrains(false);
            });
      busMod.addListener((RegisterGuiOverlaysEvent e) ->
            e.registerAbove(VanillaGuiOverlay.HOTBAR.id(), "combat", (gui, g, partial, w, h) -> HudCombat.dessiner(g, w, h)));
   }
}
