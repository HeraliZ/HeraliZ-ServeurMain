"""Plan directeur de la nouvelle île : zones, leurs places, hauteurs et thèmes. Lu par tout le monde (python plan.py : image et contrôle)."""
MER = 62            # dernier bloc d'eau de la mer
TAILLE = 4096       # x et z de -2048 à 2047
# id, nom (identifiants des territoires : ne changent pas), centre x, z, rayon du plat, hauteur du sol, au bord de l'eau (côté), niveau de butin
ZONES = [
 dict(id="tcherno", nom="Bellerive", x=-330, z=1480, r=330, y=68, eau="south", biome="tempere", niveau=(1, 3), genre="ville",
      theme="La grande ville du sud, au bord de la mer : centre ancien autour d'une place et de l'église, immeubles des années 60, hôpital, école, "
            "commissariat, supermarché, front de mer avec promenade, plage, petit port de plaisance ; gare au nord."),
 dict(id="port", nom="Port-Margot", x=-1330, z=640, r=230, y=66, eau="north", biome="tempere", niveau=(1, 3), genre="ville",
      theme="Port de commerce au fond du golfe : quais, deux grues, conteneurs, entrepôts, capitainerie, marché aux poissons, maisons de pêcheurs sur la pente."),
 dict(id="valmont", nom="Valmont", x=-700, z=860, r=220, y=78, eau=None, biome="tempere", niveau=(1, 2), genre="ville",
      theme="Bourg de vallée traversé par la rivière : pont de pierre, mairie, halle, maisons à colombages, fermes et vergers autour."),
 dict(id="marbois", nom="Marbois", x=-1380, z=-180, r=190, y=84, eau=None, biome="foret", niveau=(1, 2), genre="ville",
      theme="Village de bûcherons dans la grande forêt : scierie, chalets, poste forestier, dépôt de bois, église en bois."),
 dict(id="belcourt", nom="Belcourt", x=-820, z=-980, r=220, y=72, eau="north", biome="montagne", niveau=(1, 3), genre="ville",
      theme="Station de montagne entre mer et sommets : grand hôtel, chalets, départ de téléphérique arrêté, sanatorium, caserne de pompiers."),
 dict(id="clairval", nom="Clairval", x=140, z=470, r=210, y=74, eau=None, biome="tempere", niveau=(1, 2), genre="ville",
      theme="Petite ville du centre, carrefour des routes : pavillons à jardins, école, stade, supermarché, station-service, silo à grain."),
 dict(id="vertigny", nom="Vertigny", x=470, z=300, r=175, y=78, eau=None, biome="tempere", niveau=(2, 4), genre="ville",
      theme="Centre de l'île, à cheval sur la rivière : ville de grands immeubles envahie par la végétation. Tours reliées par des arbres géants tombés, lianes, passerelles ; "
            "un immeuble couché sur son voisin, rues inondées, place devenue forêt, voie express effondrée. Nouvelle zone (demande du propriétaire)."),
 dict(id="gaz", nom="Gaz", x=560, z=1290, r=190, y=67, eau="west", biome="friche", niveau=(2, 4), genre="industrie",
      theme="Raffinerie et terminal gazier au bord de la baie : cuves, torchères, tuyauteries, salle de contrôle, jetée ; nappe de gaz."),
 dict(id="mirage", nom="Mirage", x=1330, z=250, r=300, y=70, eau=None, biome="desert", niveau=(2, 4), genre="ville",
      theme="Ville du désert : médina aux ruelles sinueuses, souk couvert, hammam, palais à patio, caravansérail, grande tour de guet, oasis avec palmeraie, fort (aucun lieu de culte)."),
 dict(id="aerodrome", nom="Aérodrome", x=60, z=-950, r=330, y=75, eau="north", biome="tempere", niveau=(3, 5), genre="militaire",
      theme="Aérodrome militaire et civil : piste de 520 blocs est-ouest, voie de circulation, tour de contrôle, hangars, terminal, caserne, dépôt de carburant."),
 dict(id="base_sentinelle", nom="Base Sentinelle", x=1040, z=-560, r=210, y=90, eau=None, biome="aride", niveau=(4, 5), genre="militaire",
      theme="Base de l'armée au bord du désert : double enceinte, miradors, baraquements, état-major, garage à blindés, stand de tir, dépôt enterré."),
 dict(id="silo", nom="Silo", x=-1400, z=-860, r=170, y=88, eau=None, biome="montagne", niveau=(4, 5), genre="militaire",
      theme="Site de missiles caché dans la montagne : trois puits, un missile resté dedans, galerie de lancement, poste de commandement souterrain."),
 dict(id="prison", nom="Prison", x=1590, z=-1080, r=165, y=76, eau="ile", biome="aride", niveau=(3, 4), genre="militaire",
      theme="Prison sur son île rocheuse, reliée à la côte par un long pont abîmé : enceinte, miradors, ailes de cellules, cour, réfectoire, infirmerie."),
 dict(id="arctique", nom="Arctique", x=-300, z=-1500, r=220, y=70, eau="south", biome="arctique", niveau=(4, 6), genre="militaire",
      theme="Base militaire arctique sur l'île du nord : modules sur pilotis, dômes radar, hangar, labo de forage, petit port pris par la glace."),
 dict(id="radio", nom="Radio", x=1230, z=1330, r=280, y=76, eau=None, biome="mort", niveau=(4, 6), genre="industrie",
      theme="Zone irradiée : centrale nucléaire (réacteur éventré, tours de refroidissement), ville-dortoir aux immeubles vides, parc d'attractions, école."),
]
LIEUX = [
 dict(id="plateforme", nom="Plateforme pétrolière", x=-1880, z=330, r=50, y=80, genre="mer"),
 dict(id="labo", nom="Labo sous-marin", x=1840, z=1725, r=60, y=24, genre="mer"),
 dict(id="phare", nom="Pointe du phare", x=-1400, z=1520, r=45, y=80, genre="cap"),
 dict(id="epave", nom="Cargo échoué", x=-980, z=1665, r=50, y=62, genre="plage"),
 dict(id="bunker_bois", nom="Bunker des Bois", x=-300, z=190, r=40, y=100, genre="bunker"),
 dict(id="bunker_pic", nom="Bunker du Pic", x=330, z=-560, r=40, y=130, genre="bunker"),
 dict(id="barrage", nom="Barrage", x=430, z=-150, r=60, y=110, genre="ouvrage"),
 dict(id="observatoire", nom="Observatoire", x=-420, z=-590, r=30, y=200, genre="sommet"),
 dict(id="mine", nom="Mine de la Combe", x=-1050, z=130, r=60, y=95, genre="industrie"),
 dict(id="carriere", nom="Carrière", x=640, z=560, r=70, y=80, genre="industrie"),
 dict(id="chateau", nom="Ruines du château", x=-1130, z=1230, r=40, y=130, genre="ruine"),
 dict(id="camping", nom="Camping du lac", x=-60, z=930, r=60, y=70, genre="loisir"),
 dict(id="ferme_vent", nom="Éoliennes", x=700, z=-1000, r=90, y=95, genre="ouvrage"),
 dict(id="casse", nom="Casse auto", x=330, z=900, r=45, y=72, genre="industrie"),
 dict(id="oasis_sud", nom="Petite oasis", x=1050, z=640, r=40, y=68, genre="desert"),
 dict(id="epave_avion", nom="Avion écrasé", x=-1650, z=60, r=40, y=80, genre="ruine"),
]
# Hameaux et petites villes (centre de l'île d'abord : c'était un grand vide) : l'équipe « petits lieux » les place finement et complète la liste.
HAMEAUX = [
 dict(id="valdoree", nom="Val-Dorée", x=-250, z=560, r=85, genre="hameau"), dict(id="saint_aubert", nom="Saint-Aubert", x=200, z=60, r=85, genre="village"),
 dict(id="les_etangs", nom="Les Étangs", x=-60, z=200, r=70, genre="hameau"), dict(id="rochebrune", nom="Rochebrune", x=-640, z=250, r=90, genre="village"),
 dict(id="fontclaire", nom="Fontclaire", x=250, z=770, r=80, genre="hameau"), dict(id="montoire", nom="Montoire", x=700, z=780, r=90, genre="village"),
 dict(id="la_combe", nom="La Combe", x=-980, z=330, r=60, genre="hameau"), dict(id="pont_rouge", nom="Pont-Rouge", x=-190, z=1010, r=75, genre="hameau"),
 dict(id="bois_noir", nom="Bois-Noir", x=-900, z=-250, r=70, genre="hameau"), dict(id="lavandou", nom="Anse-Claire", x=-1080, z=1480, r=70, genre="hameau"),
 dict(id="hautecol", nom="Hautecol", x=640, z=-420, r=60, genre="hameau"), dict(id="rive_est", nom="Rive-Est", x=900, z=980, r=65, genre="hameau"),
]
ZONE = {z["id"]: z for z in ZONES + LIEUX + HAMEAUX}
if __name__ == "__main__":
    import itertools, math
    for a, b in itertools.combinations(ZONES, 2):
        d = math.hypot(a["x"] - b["x"], a["z"] - b["z"])
        if d < a["r"] + b["r"] + 60:
            print("trop près :", a["id"], b["id"], int(d))
    print(len(ZONES), "zones,", len(LIEUX), "lieux")
