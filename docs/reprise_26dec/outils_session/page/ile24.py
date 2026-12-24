"""Partie « La nouvelle île » de la page : python ile24.py <dossier des photos, ex. jeu65> <carte avec les noms.jpg>
Images réduites dans site/img/ile_*.jpg ; listes ILE_VILLES, ILE_LIEUX, ILE_DEDANS, ILE_NATURE, ILE_ROUTES dans ile24.js (reprises par donnees24.py)."""
import glob, json, sys
from pathlib import Path
from PIL import Image
S = Path("@ATELIER@"); P = S / "page2"; J = S / sys.argv[1]; I = P / "site/img"
G = {
 "ILE_VILLES": [
  ("vertigny_grue_vue_du_quai", "Vertigny", "La ville envahie par les arbres. La grue est tombée dans l’immeuble d’en face : on passe dessus."),
  ("vertigny_avenue_sous_la_tour", "Vertigny, l’avenue", "Un immeuble entier couché contre son voisin."),
  ("vertigny_rue_des_tilleuls", "Vertigny, rue des Tilleuls", "Un chêne a cassé l’immeuble de brique et rejoint celui d’en face."),
  ("vertigny_vue_sur_la_riviere", "Vertigny, la rivière", "Seize immeubles reliés par le haut : on les traverse sans toucher le sol."),
  ("vertigny_bibliotheque", "Vertigny, la bibliothèque", "Trois étages de livres, et un bouleau qui a poussé au milieu."),
  ("tcherno_arbre_tombe", "Bellerive, l’arbre tombé", "Il a crevé un immeuble et rejoint celui d’en face : on marche dessus."),
  ("tcherno_pont_des_tours", "Bellerive", "Une passerelle de planches et de lianes entre deux tours, à 36 blocs du sol."),
  ("valmont_montee_nord", "Valmont", "Le vieux bourg : pierre, enduits clairs et colombages."),
  ("valmont_mairie", "Valmont, la mairie", "Sa place, son monument, ses grands arbres."),
  ("clairval_quai", "Clairval", "La ville du centre, sa halle et ses quais."),
  ("belcourt_grand_hotel", "Belcourt", "La station de montagne, son hôtel et son téléphérique."),
  ("belcourt_escalier_de_la_gare", "Belcourt, la montée de la gare", "Sous la neige."),
  ("mirage_porte_ouest", "Mirage", "La ville du désert, derrière ses remparts."),
  ("mirage_caravanserail", "Mirage, le caravansérail", "Souk, palais, fort, hammam : on passe d’un toit à l’autre."),
  ("marbois_eglise", "Marbois", "Le village des bûcherons, dans les sapins."),
  ("port_quais_quai_ouest", "Port-Margot", "Le port, ses grues et ses conteneurs."),
  ("hameaux_les_etangs", "Les Étangs", "Un des douze hameaux entre les villes."),
  ("hameaux_montoire", "Montoire", "Un autre hameau, son potager et ses jardins."),
  ("mirage_place_du_puits", "Mirage, la place du puits", "Sous les palmiers."),
 ],
 "ILE_LIEUX": [
  ("chateau_chateau_cour", "Le château en ruine", "Sa cour, son donjon, sa chapelle et ses cachots, au sud-ouest."),
  ("avion_ecrase_cabine_eventree", "L’avion écrasé", "Coupé en trois sur le plateau de l’ouest. On entre dans la cabine et dans la soute."),
  ("camping_lac", "Le camping du lac", "Tentes, caravanes, plage et ponton."),
  ("oasis_mare", "L’oasis", "Une bergerie, un campement et un camion ensablé, en plein désert."),
  ("maritime_plateforme_arrivee", "Plateforme pétrolière", "En pleine mer, à l’ouest."),
  ("maritime_labo_bassin", "Labo sous-marin", "Son bassin et son sous-marin, au fond de l’eau."),
  ("silo_puits_bord", "Silo", "Le puits de la fusée, ouvert en pleine forêt."),
  ("silo_fusee_dessous", "Silo, en bas", "Le pied de la fusée, à moitié noyé."),
  ("radio_grande_roue", "Radio", "La zone morte et son parc abandonné."),
  ("radio_tour_effondree", "Radio, la centrale", "Une des tours s’est écroulée."),
  ("routes_vues_prison_entree", "Prison", "Sur son îlot, au bout d’un pont suspendu."),
  ("arctique_labo_de_glace", "Base arctique", "Un mammouth pris dans la glace."),
  ("aerodrome_evacuation", "Aérodrome", "Une évacuation qui a mal tourné."),
  ("base_sentinelle_garage", "Base Sentinelle", "La base militaire du désert."),
  ("bunkers_pic_aire", "Bunker du Pic", "L’entrée sous la falaise."),
  ("bunkers_mine_fond_recette", "Mine", "Au fond du puits."),
  ("gaz_spheres", "Gaz", "L’usine au bord de la mer."),
  ("barrage_barrage_pied", "Barrage", "Le lac au-dessus, l’usine en bas."),
  ("casse_allee_epaves", "Casse", "Les épaves, la grue et le magasin de pièces."),
  ("maritime_cargo", "Cargo échoué", "Sur la côte sud, éventré."),
  ("radio_autos", "Radio, les autos tamponneuses", "Dans le parc abandonné."),
  ("bunkers_pic_caverne", "Bunker du Pic, la caverne", "Au bout du tunnel d’entrée."),
 ],
 "ILE_DEDANS": [
  ("bunkers_bois_archives", "Salle d’archives", "Le style que vous avez aimé, partout sur l’île. Presque tout se fouille."),
  ("bunkers_bois_serveurs", "Salle des serveurs", "Dans le Bunker des Bois."),
  ("bunkers_bois_armurerie_allee", "Armurerie", "Dans le Bunker des Bois."),
  ("bunkers_bois_commandement", "Commandement", "Pupitres, chaises renversées, écrans."),
  ("bunkers_pic_directeur", "Bureau du directeur", "Dans le Bunker du Pic."),
  ("bunkers_bois_infirmerie", "Infirmerie", "Une pièce, un usage."),
  ("prison_archives", "Archives de la prison", "Étagères tombées en domino."),
  ("prison_aile_a", "Une aile de la prison", "Trois étages de cellules."),
  ("chateau_chateau_logis", "La grande salle du château", "Des survivants s’y sont installés."),
  ("garnies_garni_radio_centrale_dedans", "Une réserve", "Les étagères ont glissé, tout est par terre."),
  ("garnies_garni_ville_hopital_dedans", "Un hôpital", "Lits, dossiers et chariots."),
  ("prison_chapelle", "Chapelle de la prison", "Le toit a lâché."),
  ("radio_fetes_salle", "Salle des fêtes", "À Radio."),
  ("mirage_cafe", "Café de Mirage", "Sol de zelliges, banquettes et lustre."),
  ("aerodrome_remise_pompiers", "Remise des pompiers", "À l’aérodrome."),
  ("maritime_labo_paillasses", "Paillasses du labo", "Sous l’eau."),
 ],
 "ILE_NATURE": [
  ("nature_vues_rochers", "Rochers", "De vrais rochers à la place des tas de cubes. Ils arrêtent les balles."),
  ("nature_vues_roseaux_du_lac", "Roseaux", "Au bord des lacs et des ruisseaux."),
  ("nature_vues_tronc_couche", "Tronc couché", "Avec sa mousse et ses racines arrachées."),
  ("nature_vues_foret_chenes", "Forêt de chênes", "Tous les arbres se coupent et repoussent."),
  ("nature_vues_foret_bouleaux", "Bouleaux", "95 formes d’arbres différentes."),
  ("nature_vues_foret_pins", "Pins et sapins", "Des grands, des petits, des touffus, des tordus."),
  ("nature_vues_sapins_enneiges", "Sapins sous la neige", "Autour de Belcourt et dans l’Arctique."),
  ("nature_vues_palmiers_oasis", "Oasis", "Les palmiers sont entièrement refaits."),
  ("nature_vues_ruisseau_source", "Ruisseau", "Il descend de la montagne jusqu’à la mer."),
  ("nature_vues_arbres_morts", "Forêt morte", "Autour de Radio."),
  ("nature_vues_iceberg", "Banquise", "Au nord de l’Arctique."),
  ("bunkers_bois_colline", "Une colline boisée", "Le Bunker des Bois est caché dessous."),
 ],
 "ILE_ROUTES": [
  ("routes_vues_glace_cote", "Pont de l’Arctique", "Une seule voie passe entre les barrages."),
  ("routes_vues_prison_milieu", "Pont de la prison", "Suspendu, avec une travée tombée."),
  ("routes_vues_pont_casse_auto", "Pont de fer", "Au-dessus de la rivière, près de la casse."),
  ("routes_vues_ravin_bois_noir", "Ravin de Bois-Noir", "Un pont de pierre dans les sapins."),
  ("routes_vues_gare_aerodrome", "Gare de l’aérodrome", "Dix gares sur la ligne."),
  ("routes_vues_passage_niveau_2", "La voie ferrée", "Le train fait le tour de l’île."),
 ],
}
js, manque = [], []
PLANCHES = [("conteneurs_246", "Les 246 conteneurs de loot, refaits", "À gauche avant, à droite maintenant. Plus beaux, et douze fois plus légers à afficher. Images d’atelier.", S / "page2/cont/conteneurs_246.jpg"),
            ("arbres_95", "95 arbres différents", "Des grands, des petits, des touffus, des tordus. Tous se coupent et repoussent, sauf le figuier géant.", S / "props_ext/planches/arbres_95_formes_v2.jpg"),
            ("nature_37", "Rochers, troncs, roseaux", "37 formes. Un rocher moyen cache un joueur debout. Images d’atelier.", S / "props_ext/planches/nature_37_formes.jpg")]
r = []
for k, t, c, f in PLANCHES:
    im = Image.open(f).convert("RGB"); im.thumbnail((1640, 2700), Image.LANCZOS); im.save(I / ("ile_%s.jpg" % k), quality=82, optimize=True); r.append([t, "=ile_" + k, c])
js.append("const ILE_PLANCHES=%s;" % json.dumps(r, ensure_ascii=False))
for nom, l in G.items():
    r = []
    for k, t, c in l:
        f = sorted(glob.glob(str(J / "img_*" / (k + ".jpg"))))
        if not f: manque.append(k); continue
        im = Image.open(f[-1]).convert("RGB"); im.thumbnail((1280, 720), Image.LANCZOS); im.save(I / ("ile_%s.jpg" % k), quality=80, optimize=True)
        r.append([t, "=ile_" + k, c])
    js.append("const %s=%s;" % (nom, json.dumps(r, ensure_ascii=False)))
if len(sys.argv) > 2:
    im = Image.open(sys.argv[2]).convert("RGB"); im.thumbnail((1800, 1800), Image.LANCZOS); im.save(I / "ile_carte.jpg", quality=84, optimize=True)
(P / "ile24.js").write_text("\n".join(js) + "\n", encoding="utf-8")
print({n: len(l) for n, l in G.items()}, "manque :", manque)
