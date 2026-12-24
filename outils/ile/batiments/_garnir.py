"""Passe « partout » : une seule fois, quand un bâtiment est fini, ses pièces pauvres reçoivent la scène qui leur va (_scenes.py). Une pièce déjà bien meublée ne change jamais.

    from _garnir import garnir
    garnir(v, "ville_hotel", "public", niveau=2)            # appelé par registre.construire ; renvoie ce qui a été fait

Ce qu'elle fait, dans l'ordre :
  1. trouve les pièces couvertes (_pieces.py) et ce qu'elles contiennent ; pauvre = plus de 16 cases libres et moins de 8 à 13 % du sol meublé, selon la taille ;
  2. choisit la scène d'après ce qui est déjà dans la pièce, sinon d'après le bâtiment (LIEUX), l'étage (cave, grenier) et la forme (couloir) ; jamais la même que sa voisine s'il y a le choix ;
     une très grande salle reçoit quelques îlots le long des murs, pas un remplissage ;
  3. au moins une « pépite » (étagères, une tombée ou penchée, cartons ouverts, papiers) dans tout bâtiment de plus de 60 cases au sol, s'il reste une pièce qui peut la recevoir ;
  4. les vieilles caisses de ces pièces deviennent des meubles neufs du même niveau, à la même place ; le nombre de conteneurs monte de 9 % au plus par bâtiment ;
  5. contrôle : tout ce que l'on atteignait à pied s'atteint encore, sinon la scène fautive est retirée.
Jamais touché : l'intérieur des salles à carte (v.notes["salle"]), les portes, les lecteurs, les escaliers. Pour refuser : @batiment(..., garnir=False), ou v.notes["garnir"] = False,
ou seulement quelques pièces : v.notes["pas_garnir"] = [[x0, y0, z0, x1, y1, z1], …]."""
import re
import zlib

import numpy as np

import _pieces as Q
import _scenes as SC
import blocs as B
from volume import CONT, cellule

try:                                                                     # ancien conteneur -> meubles neufs du même niveau : table de l'équipe désert, complétée ci-dessous
    from _desert import ECHANGES as _ECH
except Exception:  # noqa: BLE001
    _ECH = {}
ECHANGES = dict(_ECH)
ECHANGES.update({                                                        # simples caisses, et les deux caisses à croix rouge sur fond blanc
    "t4_caisse_medicale": ("soins4_armoire_pharmacie", "soins4_cartons_medicaux_eventres"), "t4_sac_infirmier": ("soins4_cartons_medicaux_eventres",),
    "t4_caisse_munitions_bois": ("munitions4_casier_militaire_ouvert", "t4_cartons_archives"), "t4_caisse_fusils": ("t4_etagere_militaire", "t4_casier_militaire"),
    "t4_caisse_obus": ("munitions4_casier_militaire", "t4_cartons_eventres"), "t4_caisse_claymore": ("munitions4_casier_militaire_ouvert", "t4_cartons_eventres"),
    "t4_caisse_lampes": ("t4_etagere_atelier", "t4_cartons_archives"), "t4_caisse_conserves": ("nourriture4_etagere_conserves", "nourriture4_refrigerateur"),
    "t5_caisse_transmissions": ("t5_etagere_militaire", "t5_casier_militaire_ouvert", "t5_cartons_eventres"), "t5_cantine_onu": ("t5_casier_militaire_ouvert", "t5_cartons_archives"),
    "t5_caisse_armes_onu": ("t5_etagere_militaire", "t5_armoire_fusils_ouverte"), "t5_coffre_vehicule": ("t5_cartons_archives", "t5_casier_militaire"), "t5_caisse_nrbc": ("t5_etagere_militaire", "t5_cartons_eventres"),
    "t5_casier_gris_9": ("t5_casier_militaire",), "t5_casier_gris_18": ("t5_casier_militaire_ouvert",), "t5_casier_gris_27": ("t5_casier_militaire",),
    "t6_casier_rouge_9": ("t6_classeur_ouvert",), "t6_casier_rouge_18": ("t6_classeur_metal",), "t6_casier_rouge_27": ("t6_classeur_ouvert",), "t3_caisse_police": ("t3_caisse_scelles_ouverte", "t3_cartons_archives"),
    "t2_cartons": ("t2_cartons_archives", "t2_cartons_eventres"), "t2_bac_rangement": ("t2_cartons_archives", "t2_cartons_eventres"), "t1_mini_frigo": ("nourriture1_cuisine_meuble_bas", "nourriture1_cuisine_meuble_casse"),
    "t1_element_cuisine": ("t1_cuisine_meuble_casse", "t1_cuisine_meuble_bas"), "nourriture1_loot_nourriture_10": ("nourriture1_cuisine_meuble_casse", "nourriture1_sacs_epices"),
    "nourriture2_loot_nourriture_4": ("nourriture2_cuisine_meuble_casse", "nourriture2_sacs_epices"), "nourriture3_loot_nourriture_1": ("nourriture3_refrigerateur_ouvert", "nourriture3_cuisine_meuble_bas"),
    "nourriture3_loot_nourriture_2": ("nourriture3_cuisine_meuble_bas", "nourriture3_refrigerateur"), "nourriture4_loot_nourriture_3": ("nourriture4_refrigerateur", "nourriture4_etagere_conserves"),
    "munitions3_loot_munitions_4": ("munitions3_casier_militaire_ouvert",), "munitions4_loot_munitions_6": ("munitions4_casier_militaire_ouvert",), "munitions5_loot_munitions_7": ("munitions5_casier_militaire_ouvert",)})
ECHANGES = {a: tuple(n for n in ([b] if isinstance(b, str) else b) if n in CONT) for a, b in ECHANGES.items() if a in CONT}

LAIDS = re.compile("_loot_(civil|campagne|militaire|police|prison|crash|chasse|nourriture|munitions|medical)_|casier_gris|casier_rouge|^t4_caisse_medicale$|^t4_sac_infirmier$")     # remplacés partout, pas seulement dans les pièces pauvres

# ------------------------------------------------------------------------------------------------ à quoi sert une pièce, d'après ce qui y est déjà
INDICES = [(k, re.compile(m)) for k, m in (
    ("cuisine", "cuisine_|cuisiniere|evier|refrigerateur|frigo|vaisselier|micro_ondes"), ("soins", "lit_hopital|perfusion|pharmacie|medic|brancard|paravent|trousse_s|table_operations|fauteuil_roulant|autopsie|mortuaire|chariot_soins"),
    ("serveurs", "baie_serveurs|brouilleur"), ("labo", "paillasse|cuve_specimen|carottes|microscope|etagere_labo|frigo_labo|caisse_labo|dewar|fut_biologique|fut_radioactif|caisson_plomb"),
    ("ecole", "pupitre_ecole|casiers_ecole|tableau_ecole|chaise_ecole|cartable"), ("magasin", "rayon_|caisse_supermarche|presentoir|vitrine_ref|mannequin|portant|comptoir_caisse|rayonnage_boutique|etal_"),
    ("militaire", "casier_militaire|etagere_militaire|militaires_renv|table_tactique|lit_camp|ratelier|munitions|armoire_fusils|sacs_sable|paquetage|poste_radio|lit_picot|bureau_militaire|poste_observation|explosifs|missile|armes"),
    ("refectoire", "table_scellee|table_cuisine|chariot_repas|table_rustique|table_bistrot"), ("dortoir", "lit_superpose|lit_prison"), ("chambre", "lit_simple|lit_double|lit_defait|lit_enfant|matelas|commode|armoire_chambre|table_chevet|t2_armoire"),
    ("atelier", "etabli|servante|caisse_outils|touret|moteur|pompe|etagere_atelier|etagere_garage|jerrican|pneu|chariot_elev|armoire_elec|transformateur|convoyeur|caisse_genie|bobine|futs|motoneige|chenillette|peinture"),
    ("bureau", "bureau_|classeur|chaise_bureau|photocopieur|tableau_blanc|etagere_archives|cartons_archives|pupitre_commande|console_"),
    ("ferme", "outils_jardin|sacs_grain|paille|brouette|clapier|ruche|tonneau|caisses_pomme|casier_vin|bidons_lait"), ("port", "casier_peche|filet_peche|glaciere|bouee|caisse_peche"),
    ("culte", "banc_eglise|bougeoir"), ("spectacle", "fauteuil_spectacle|poteau_basket|console_nav"), ("hall", "siege_gare|comptoir_accueil|distributeur_snacks|banc_parc|fontaine_eau"),
    ("orient", "banquette|berbere|kilim|table_plateau|jarre|poteries|metier_a|tapis_roul|rouleaux_tapis"), ("salon", "canape|fauteuil_use|meuble_tele|table_basse|bibliotheque"),
    ("entree", "boite_lettres"), ("eau", "lavabo|douche|toilettes|baignoire|machine_a_laver|lave_linge"), ("rail", "^rail"))]
A = lambda t: ("archives", {"theme": t})  # noqa: E731
R = lambda *t: ("reserve", {"themes": t})  # noqa: E731
C = lambda s: ("couloir", {"style": s})  # noqa: E731
SALON = ("bibliotheque", "plante_morte", "cartons_eventres", "fauteuil_use", "bibliotheque_renversee", "lampadaire_salon", "cartons_archives", "plante_renversee")
BIBLIO = ("bibliotheque", "cartons_eventres", "bibliotheque_renversee", "bibliotheque", "cartons_archives", "lampadaire_salon", "bibliotheque")     # le salon d'une maison : du bois et des livres, pas des étagères de tôle
DEPART = ("cartons_archives", "bibliotheque_renversee", "cartons_eventres", "fauteuil_use", "bibliotheque", "velo_abandonne", "chaise_bois_renversee", "lampadaire_salon")      # l'entrée d'un immeuble quitté en vitesse
PEPITES = ("archives", "reserve", "grenier")                             # scènes à rangées ou à tas : celles qui font une pièce pépite
ORIENT = ("etagere_poteries", "rouleaux_tapis", "cartons_eventres", "sacs_epices", "armoire_chambre", "table_renversee", "etagere_poteries", "cartons_archives")
CHAMBRE = ("armoire_chambre", "cartons_eventres", "portant_vetements", "table_chevet", "etagere_vetements", "chaise_bois_renversee", "bureau_chambre", "plante_morte")
REFECTOIRE = ("table_renversee", "etagere_conserves", "cartons_eventres", "chaise_bois_renversee", "etagere_conserves_penchee", "poubelle_bureau", "cartons_archives", "chaise_bois")
NEF = ("banc_eglise", "cartons_eventres", "chaise_bois_renversee", "plante_morte", "bougeoir")
SUITE = {                                                                # pièce déjà commencée : ce qui la complète, du plus au moins naturel
    "cuisine": [A("conserves"), R("conserves", "vetements")], "soins": [A("medicale"), C("hopital")], "serveurs": [("salle_serveurs", {}), A("archives")], "labo": [A("labo"), A("medicale")],
    "ecole": [A("archives"), C("ecole")], "magasin": [R("conserves", "vetements"), ("magasin", {}), A("vetements")], "militaire": [A("militaire"), C("militaire")], "dortoir": [A("vetements"), C("militaire")],
    "chambre": [C(CHAMBRE), A("vetements"), ("chambre", {})], "atelier": [A("atelier"), ("atelier", {}), A("garage")], "bureau": [A("archives"), ("bureau", {}), C("bureau")], "ferme": [A("garage"), A("conserves")],
    "port": [A("atelier"), R("conserves", "garage")], "culte": [C(NEF)], "refectoire": [C(REFECTOIRE), A("conserves")], "spectacle": [], "hall": [("hall", {}), C("bureau")], "orient": [C(ORIENT), A("conserves"), A("vetements")], "salon": [C(SALON), ("salon", {}), A("archives")],
    "entree": [C("immeuble")], "eau": [A("vetements"), C("hopital")], "rail": []}
# pièce vide : d'après le bâtiment (premier motif trouvé dans son nom, sinon son genre)
# les mots sont cherchés au début d'un mot seulement : « cheminee » n'est pas une mine, « monument » n'est pas un camp de l'ONU
LIEUX = [(re.compile("(?<![a-z])(?:%s)" % m), s, c) for m, s, c in (
    # cas particuliers d'abord : leur nom contient aussi un mot plus général de la suite
    ("eglise|chapelle|cimetiere", [A("archives"), R("vetements", "archives")], "immeuble"),
    ("desert_porte_ville", [A("militaire"), C(ORIENT), A("conserves"), ("dortoir", {})], "militaire"),
    ("desert_hammam", [A("vetements"), C(ORIENT), A("conserves")], "immeuble"), ("desert_abri_berger", [A("conserves"), C(ORIENT), A("vetements")], "immeuble"),
    ("abri_jardin|abri_collectif", [A("conserves"), ("dortoir", {}), A("garage"), A("medicale")], "immeuble"),
    ("petit_abri_contrebandier|cave_contrebandiers", [R("conserves", "garage"), A("militaire"), A("garage"), A("conserves")], "industrie"),
    ("aero_meteo|petit_station_meteo", [("salle_serveurs", {}), A("archives"), ("bureau", {}), A("polaire")], "bureau"),
    ("relais_radio|sentinelle_abri_radio", [("salle_serveurs", {}), A("atelier"), ("bureau", {"style": "militaire"})], "militaire"),
    ("poste_electrique", [A("atelier"), ("bureau", {}), ("atelier", {})], "industrie"), ("poste_forestier", [A("garage"), A("vetements"), ("bureau", {}), A("conserves")], "immeuble"),
    ("petit_barrage", [A("scelles"), ("bureau", {}), A("militaire")], "bureau"), ("vertigny_parking|vertigny_metro", [R("conserves", "vetements"), A("garage"), ("dortoir", {}), A("conserves")], "immeuble"),
    ("prison_refectoire|sentinelle_refectoire|aero_mess", [A("conserves"), R("conserves", "vetements")], "militaire"), ("prison_blanchisserie", [A("vetements"), R("vetements", "garage")], "prison"),
    ("prison_ateliers|sentinelle_generateurs|sentinelle_garage", [A("atelier"), ("atelier", {}), A("garage")], "industrie"),
    ("gare_fret", [A("atelier"), R("conserves", "vetements"), A("garage"), ("bureau", {})], "industrie"), ("gare", [A("vetements"), ("bureau", {}), A("archives"), R("vetements", "archives")], "bureau"),
    ("ecole|maternelle", [("classe", {}), A("archives"), ("bureau", {}), R("archives", "vetements")], "ecole"),
    ("hopital|infirmerie|dispensaire|medical|sanatorium|secours|onu|quarantaine", [("infirmerie", {}), A("medicale"), ("bureau", {}), A("archives"), A("medicale")], "hopital"),
    ("commissariat|police|douane", [("bureau", {}), A("scelles"), A("archives"), A("scelles")], "bureau"), ("pompiers", [A("garage"), ("dortoir", {}), ("atelier", {}), A("vetements")], "industrie"),
    ("prison", [A("scelles"), ("dortoir", {}), A("archives"), A("vetements"), ("bureau", {})], "prison"), ("arctique|igloo|trappeur", [A("polaire"), ("atelier", {}), A("polaire"), ("dortoir", {}), A("labo")], "militaire"),
    ("sous_marin", [A("labo"), ("salle_serveurs", {}), A("archives"), A("polaire"), A("atelier")], "industrie"), ("radio_labo|radio_centrale", [A("labo"), ("salle_serveurs", {}), A("archives"), A("medicale"), A("atelier")], "industrie"),
    ("bunker|silo_missile|silo_hall|silo_ergols|sentinelle|aero_|militaire|blockhaus|fort(?![a-z])|poste_", [A("militaire"), ("bureau", {"style": "militaire"}), A("atelier"), ("salle_serveurs", {}), A("militaire"), ("dortoir", {})], "militaire"),
    ("banque|mairie|administration|bureaux|miroir|penche|tour_coupee|vertigny_arbre|chantier|capitainerie|commandement", [("bureau", {}), A("archives"), ("bureau", {}), A("archives"), ("salle_serveurs", {})], "bureau"),
    ("bibliotheque|librairie", [A("archives"), ("bureau", {}), R("archives", "vetements")], "bureau"),
    ("hotel|motel|auberge|foyer|refuge(?![a-z])|barre(?![a-z])|residence|immeuble|tour_logements|tour_mince|gradins|angle_|briques|art_deco|ville_tour",
     [("chambre", {}), ("salon", {}), R("vetements", "archives"), A("conserves"), ("bureau", {})], "hotel"),
    ("cinema|theatre|fetes|stade|parc(?![a-z])|piscine|tamponneuse", [R("vetements", "archives"), ("atelier", {}), A("vetements")], "immeuble"),
    ("supermarche|magasin|marche(?![a-z])|boutique|echoppe|epicerie|station|cafe|souk|bar_|routier|laverie", [R("conserves", "vetements"), A("conserves"), ("magasin", {}), A("garage")], "immeuble"),
    ("garage|atelier|scierie|gaz_|mine(?![a-z])|barrage|carriere|concasseur|generateurs|eolienne|chateau_eau|hangar|entrepot|port(?![a-z])|portique|plateforme|chalutier|remorqueur|cargo|phare|quai|halle|avion_transport",
     [A("atelier"), ("atelier", {}), A("garage"), R("conserves", "vetements"), ("bureau", {})], "industrie"),
    ("ferme|grange|etable|silo|pigeonnier|moulin|chai(?![a-z])|poulailler", [A("garage"), A("conserves"), ("atelier", {"theme": "garage"})], "industrie"))]
GENRES = {"maison": ([("salon", {}), ("chambre", {}), R("vetements", "archives"), A("conserves"), ("bureau", {})], "immeuble"), "chalet": ([("salon", {}), ("chambre", {}), A("conserves"), A("vetements")], "immeuble"),
          "desert": ([C(ORIENT), A("conserves"), A("vetements"), A("garage")], "immeuble"), "commerce": ([R("conserves", "vetements"), A("conserves")], "immeuble"), "militaire": ([A("militaire"), A("atelier")], "militaire"),
          "arctique": ([A("polaire"), ("atelier", {})], "militaire"), "industrie": ([A("atelier"), ("atelier", {}), A("garage")], "industrie"), "maritime": ([A("atelier"), R("conserves", "garage"), A("polaire")], "industrie"),
          "public": ([("bureau", {}), A("archives"), R("vetements", "archives")], "bureau"), "immeuble": ([("chambre", {}), ("salon", {}), A("vetements")], "immeuble")}
_DEFAUT = ([A("garage"), A("conserves"), R("vetements", "archives")], "immeuble")
ETAGERE, CHUTE, VRAC = re.compile("^(t\\d_|soins\\d_|munitions\\d_|nourriture\\d_)?(etagere_|classeur_|bibliotheque|rayon_|baie_)"), re.compile("_tombee?$|_renverse|_penchee$"), re.compile("cartons_|papiers_au_sol|militaires_renv")


# ------------------------------------------------------------------------------------------------ lire la pièce
def _indice(q):
    """Usage deviné d'après le contenu, ou None."""
    s = {}
    messe = "bougeoir" in q.noms or q.noms.get("banc_eglise", 0) >= 5    # deux bancs contre un mur : une salle d'attente, pas une chapelle
    for n, c in q.noms.items():
        if n == "banc_eglise" and not messe:
            continue
        for k, m in INDICES:
            if m.search(n):
                s[k] = s.get(k, 0) + min(c, 3)
                break
    if not s:
        return None
    k = max(s, key=lambda a: (s[a], a))
    return k if s[k] >= 2 or sum(s.values()) == s[k] else None


def pepite(q):
    """Étagères, quelque chose de tombé, des cartons ou des papiers : façon salle d'archives."""
    return sum(c for n, c in q.noms.items() if ETAGERE.search(n)) >= 2 and any(CHUTE.search(n) for n in q.noms) and any(VRAC.search(n) for n in q.noms)


def pauvre(q):
    return q.libre > 16 and q.meubles / q.n < (0.13 if q.n < 120 else 0.10 if q.n < 300 else 0.08)


def _permise(q, interdits):
    clos = 0.44 if q.y < -3 and q.haut <= 7 else 0.55 if q.haut <= 5 and q.n <= 130 else 0.62                    # un quai sous terre donne sur la fosse des voies ; une petite chambre de tour a beaucoup de meurtrières
    if q.atteint < 0.5 or q.ferme < clos or q.haut < 2 or sum(c for n, c in q.noms.items() if n in ("water", "lava", "bubble_column")) > 0.08 * q.n:
        return False
    x0, z0, x1, z1 = q.boite
    return not any(b[0] <= x1 and b[3] >= x0 and b[2] <= z1 and b[5] >= z0 and b[1] - 1 <= q.y + 1 and b[4] + 1 >= q.y for b in interdits)


def _couloir(q):
    a, b = sorted(q.cotes)
    return a <= 4 and b >= 2.4 * a or a <= 7 and b >= 3.4 * a and q.n <= 4.6 * b      # long, avec des renfoncements


def _palier(q):
    """Petit espace au pied ou en haut d'un escalier : on y passe, on n'y entasse rien."""
    return q.marches > 1 and q.n <= 45 and _indice(q) in (None, "hall", "entree")


def _habite(nom, genre):
    """Chez les gens (maisons, immeubles d'habitation, hôtels), pas des bureaux ni un service."""
    if re.search("banque|mairie|administration|bureaux|miroir|penche|tour_coupee|chantier|bibliotheque|librairie|poste|gare|ecole|armurerie|radio_(?!barre|tour_logements|hotel|foyer)|fort|palais|desert_porte|rempart|tour_guet|quarantaine|contrebandier|hammam", nom):
        return False
    return genre in ("maison", "chalet", "ferme", "immeuble", "desert") or bool(re.search("auberge|hotel|motel|refuge|pecheur|gardien|hameau|medina|maison", nom))


def _chez(l, nom, genre):
    """Chez les gens : du linge, des outils, des conserves ; pas de classeurs de bureau, ni d'outils de garage à l'hôtel ou en appartement."""
    autre = "garage" if genre in ("maison", "chalet", "ferme") and not re.search("hotel|motel|auberge|refuge", nom) else "conserves"
    l = [A("vetements") if s[0] == "archives" and s[1].get("theme") == "archives" else R("vetements", autre) if s[0] == "reserve" and "archives" in s[1]["themes"] else s for s in l]
    return [s for i, s in enumerate(l) if s not in l[:i]]


def _choix(q, nom, genre, dernier_etage, nb_etages):
    """Scènes possibles pour cette pièce, les plus naturelles d'abord."""
    k = _indice(q)
    lieu = next(((s, c) for m, s, c in LIEUX if m.search(nom)), None) or GENRES.get(genre) or _DEFAUT
    neige = "arctique" in nom or genre == "arctique"
    habitation = _habite(nom, genre)
    if k in ("culte", "spectacle", "rail"):
        l = SUITE[k]
    elif k == "ecole" and not re.search("ecole|maternelle|universite", nom):  # des casiers ailleurs qu'à l'école : un vestiaire
        l = [A("vetements"), C("militaire") if genre == "militaire" else C("industrie")]
    elif k == "ecole" and not any("pupitre" in n for n in q.noms):        # hall ou couloir d'école : des casiers le long des murs, pas des archives au milieu
        l = [C("ecole"), ("hall", {})]
    elif _couloir(q) and k in (None, "hall", "entree", "bureau", "soins", "salon"):
        l = [C({"soins": "hopital", "entree": "immeuble"}.get(k, lieu[1]))]
    elif k == "hall" and "metro" in nom:                                 # un quai où des gens se sont réfugiés
        l = lieu[0]
    elif k == "eau" and lieu[1] != "hopital":                             # une salle de bains, une laverie : du linge ; paravents et fauteuils roulants seulement à l'hôpital
        l = [A("vetements"), C(ORIENT) if "desert" in nom or genre == "desert" else R("vetements", "garage")]
    elif k == "orient" and genre not in ("desert", "maison") and "desert" not in nom:
        l = SUITE["salon"]
    elif k == "bureau" and habitation and not any(re.search("^bureau_|chaise_bureau|console_", n) for n in q.noms):      # des cartons et un classeur chez les gens : un débarras, pas un bureau
        l = [("grenier", {}), R("vetements", "archives")]
    elif k:
        l = SUITE[k]
    elif habitation and q.y < 0:
        l = [A("conserves"), A("garage"), R("vetements", "archives")]
    elif genre in ("maison", "chalet", "ferme") and nb_etages > 1 and q.y == dernier_etage:
        l = [("grenier", {}), R("vetements", "archives"), A("vetements")]
    else:
        l = lieu[0]
    if habitation:
        l = _chez(l, nom, genre)
    if q.marches > 1 and k in (None, "hall"):                  # un palier : pas de lit ni de réserve au pied de l'escalier
        l = [s for s in l if s[0] != "chambre" and q.n > 45] or [C(ORIENT if "desert" in nom else lieu[1])]
    if neige:
        l = [A("polaire") if s[0] == "archives" and s[1].get("theme") in ("atelier", "garage", "vetements", "conserves") and i == 0 else s for i, s in enumerate(l)]
    return list(l)


# ------------------------------------------------------------------------------------------------ îlots dans une grande salle
def _ilots(v, q, combien, alea):
    """Rectangles libres le long des murs, écartés les uns des autres : [(x, z, l, p), …]."""
    corps, bati, meuble = Q.tables()
    x0, z0, x1, z1 = q.boite
    y = q.y + v.cave
    P, L = q.masque.shape
    prise = ~q.masque | (v.a[y, z0:z1 + 1, x0:x1 + 1] > 1) & (corps[v.a[y, z0:z1 + 1, x0:x1 + 1]] != 0)
    somme = lambda m: np.pad(m.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)  # noqa: E731
    aire = lambda s, a, b, l, p: s[b + p, a + l] - s[b, a + l] - s[b + p, a] + s[b, a]  # noqa: E731
    dehors, pris = somme(~q.masque), somme(prise)
    bord = np.pad(q.masque, 1)
    mur = somme(q.masque & ~(bord[:-2, 1:-1] & bord[2:, 1:-1] & bord[1:-1, :-2] & bord[1:-1, 2:]))
    r = []
    for _ in range(combien):
        best = None
        for l, p in ((10, 7), (7, 10), (9, 6), (6, 9), (8, 8)):
            for b in range(0, P - p + 1):
                for a in range(0, L - l + 1):
                    if aire(dehors, a, b, l, p) > 4 or aire(pris, a, b, l, p) > 0.12 * l * p:
                        continue
                    if any(a < c[0] + c[2] + 3 and c[0] < a + l + 3 and b < c[1] + c[3] + 3 and c[1] < b + p + 3 for c in r):
                        continue
                    n = 0.14 * aire(mur, a, b, l, p) - 0.12 * aire(pris, a, b, l, p) + float(alea.random()) * 2.4
                    if best is None or n > best[0]:
                        best = n, (a, b, l, p)
        if best is None:
            break
        r.append(best[1])
    return [(x0 + a, z0 + b, l, p) for a, b, l, p in r]


# ------------------------------------------------------------------------------------------------ vieilles caisses -> meubles neufs
def _echanger(v, loot, alea, chez_les_gens=False):
    """Ces vieux conteneurs deviennent des meubles neufs du même niveau, à la même place ou en s'étendant le long du même mur. Pas de meuble militaire dans une maison."""
    faits = 0
    for x, y, z, nom in list(loot):
        l = [n for n in ECHANGES.get(nom, ()) if not (chez_les_gens and "militaire" in n)]
        if not l or (x, y, z, nom) not in [tuple(e) for e in v.loot]:
            continue
        if len(l) > 1 and alea.random() < 0.4:
            l = l[1:] + l[:1]
        f = B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")
        vieux = {(x + a, y + b, z + c) for a, b, c in (cellule(k, f) for k in CONT[nom]["cellules"])}
        dx, dz = SC.VEC[f]
        cote = SC.VEC[SC.GAUCHE[f]]
        for n in l:
            ok = False
            for d in (0, -1):                                            # tel quel, sinon une case de l'autre côté
                o = (x + cote[0] * d, y, z + cote[1] * d)
                cel = {(o[0] + a, o[1] + b, o[2] + c) for a, b, c in (cellule(k, f) for k in CONT[n]["cellules"])}
                if any(not v.dedans(*c) or c not in vieux and not v.libre(*c) for c in cel):
                    continue
                neuf = {c for c in cel if c[1] == y and c not in vieux}
                haut = [c for c in cel if c[1] == y + 1 and c not in vieux]
                if any(SC._corps(v.lire(c[0], y - 1, c[2])) != 1 for c in neuf) or any(SC._corps(v.lire(c[0] + a, y, c[2] + b)) in (2, 3, 4) for c in neuf for a, b in SC.VEC.values()):
                    continue                                             # rien dessous, ou contre une porte ou un escalier
                if any(SC._vitre(v.lire(c[0] - dx, c[1], c[2] - dz)) for c in haut):
                    continue                                             # pas devant une fenêtre
                if any((c[0] + dx, y, c[2] + dz) not in cel and SC._corps(v.lire(c[0] + dx, y, c[2] + dz)) == 1 for c in neuf):
                    continue                                             # rien devant ce qui s'ajoute
                import _degats as D
                D.enlever(v, x, y, z)
                ok = v.conteneur(*o, n, f)
                if not ok:
                    v.conteneur(x, y, z, nom, f, forcer=True)
                break
            if ok:
                faits += 1
                break
    return faits


# ------------------------------------------------------------------------------------------------ la passe
def _etat(v):
    return v.a.copy(), list(v.loot), dict(v.donnees), len(v.avis)


def _remettre(v, e):
    v.a[:] = e[0]
    v.loot[:] = e[1]
    v.donnees.clear()
    v.donnees.update(e[2])
    del v.avis[e[3]:]


def _perdu(v, avant):
    """Cases de plancher que l'on atteignait, où l'on pourrait encore se tenir, et que l'on n'atteint plus (le dessus d'un meuble ne compte pas)."""
    corps, _, meuble = Q.tables()
    d, m = corps[v.a], meuble[v.a]
    tete, dessus = np.zeros_like(d), np.zeros_like(m)
    tete[:-1] = d[1:]
    dessus[1:] = m[:-1]
    return avant & ~dessus & (d != 1) & (tete != 1) & (tete != 2) & ~Q.vu(v)


_AUTOUR = [(a, b, c) for b in (0, -1, 1, -2) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1))]


def _hors(v, vus):
    """Places des conteneurs que l'on ne peut pas atteindre (même règle que Volume.controler)."""
    H, P, L = vus.shape
    r = set()
    for x, y, z, n in v.loot:
        f = B.decouper(v.nom_de(x, y, z) or "air")[1].get("facing", "south")
        if not any(0 <= y + v.cave + q[1] + b < H and 0 <= z + q[2] + c < P and 0 <= x + q[0] + a < L and vus[y + v.cave + q[1] + b, z + q[2] + c, x + q[0] + a] for q in SC._cases(n, f) for a, b, c in _AUTOUR):
            r.add((x, y, z))
    return r


def _casse(v, avant, hors0):
    """Vrai si la passe a coupé un passage ou mis un conteneur hors d'atteinte."""
    return bool(_perdu(v, avant).any()) or bool(_hors(v, Q.vu(v)) - hors0)


def _interdits(v):
    s = v.notes.get("salle")
    l = [q["boite"] for q in (s if isinstance(s, list) else [s] if isinstance(s, dict) else []) if isinstance(q, dict) and isinstance(q.get("boite"), (list, tuple)) and len(q["boite"]) == 6]
    return l + [list(b) for b in v.notes.get("pas_garnir", [])]


def garnir(v, nom="", genre="", niveau=2, trace=None):
    """Voir l'en-tête. trace : liste où noter chaque scène posée (contrôles et planches). Une erreur ne coûte jamais un bâtiment : il est rendu tel qu'il était."""
    e = _etat(v)
    try:
        n = _garnir(v, nom, genre, niveau, trace)
        sans_mur(v)
    except Exception as x:  # noqa: BLE001
        _remettre(v, e)
        print("[garnir] %s laissé tel quel : %s: %s" % (nom, type(x).__name__, x))
        if trace is not None:
            raise
        return 0
    return n


MURAUX = ("ecran_mural", "ecran_mural_casse", "tableau_blanc", "tableau_liege", "telephone_mural", "cadre_mural", "horloge_murale", "miroir_mural", "carte_murale_tactique")


def sans_mur(v):
    """Dernier regard : un écran, un tableau, un cadre ou un miroir qui n'a pas de mur derrière lui (vide, fenêtre, porte, armoire) est retiré en entier. Rien d'autre ne bouge."""
    import _degats as D
    for i in [int(i) for i in np.unique(v.a) if i > 1]:
        n, p = B.decouper(B.NOMS[i])
        if n.startswith("heraliz_decors:") and n.split(":")[1] in MURAUX:
            a, b = SC.VEC[SC.OPP[p.get("facing", "south")]]
            for y, z, x in np.argwhere(v.a == i):
                x, y, z = int(x), int(y) - v.cave, int(z)
                if v.lire(x, y, z) == i and v.dedans(x + a, y, z + b) and v.lire(x + a, y, z + b) and D.genre(v.lire(x + a, y, z + b)) in ("vide", "vitre", "objet", "feuille", "plante"):
                    D.enlever(v, x, y, z)


def _garnir(v, nom, genre, niveau, trace):
    if v.notes.get("garnir") is False:
        return 0
    trace = [] if trace is None else trace
    debut = len(trace)
    avant = Q.vu(v)
    if not avant.any():
        return 0
    interdits, hors0 = _interdits(v), _hors(v, avant)
    e = v.alea.bit_generator.state["state"]["state"]
    alea = np.random.default_rng([zlib.crc32(nom.encode()), int(e) & 0xFFFFFFFF])
    n0 = len(v.loot)
    laids = [l for l in v.loot if LAIDS.search(l[3]) and not any(b[0] <= l[0] <= b[3] and b[1] <= l[1] <= b[4] and b[2] <= l[2] <= b[5] for b in interdits)]
    if laids:
        etat_ = _etat(v)
        if _echanger(v, laids, alea, _habite(nom, genre)) and _casse(v, avant, hors0):
            _remettre(v, etat_)
    if re.search("stand_tir|kiosque|avion_ecrase", nom):                 # les postes de tir, le kiosque du parc et la carlingue de l'avion restent comme leur équipe les a faits
        return 0
    ps = Q.pieces(v, 9, avant)
    l_ = [q for q in ps if _permise(q, interdits)]
    if not l_:
        return 0
    droit = int(0.09 * n0 + float(alea.random()))                        # conteneurs de plus, au total
    par_etage = {}
    for q in ps:
        par_etage[q.y] = par_etage.get(q.y, 0) + q.n
    dernier, nb = max(par_etage), len(par_etage)
    style = (next(((s, c) for m, s, c in LIEUX if m.search(nom)), None) or GENRES.get(genre) or _DEFAUT)[1]
    travail = []                                                         # (pièce, zone, scènes possibles, pépite voulue ?)
    pauvres = [(q, c) for q in l_ if pauvre(q) for c in [_choix(q, nom, genre, dernier, nb)] if c]
    ilots = {id(q): max(1, min(5, round(q.libre / 130))) for q, c in pauvres if q.libre > 130 and c[0][0] != "couloir"}
    if sum(ilots.values()) > 10:                                         # une tour : moins par étage, un peu plus au rez-de-chaussée et là où la façade est crevée (on y entre, et on le voit du dehors)
        bas = min(q.y for q, _ in pauvres if id(q) in ilots)
        for q, _ in pauvres:
            if id(q) in ilots:
                k = ilots[id(q)]
                ilots[id(q)] = min(k, 2 if q.y == bas else 1)
    for q, c in pauvres:
        x0, z0, _, _ = q.boite
        if id(q) in ilots:
            zones = _ilots(v, q, ilots[id(q)], alea)
            for i, zone in enumerate(zones):
                travail.append((q, zone, c[i % len(c):] + c[:i % len(c)], False))
            if not zones and _indice(q) not in SACRES:                   # trop étroite ou trop découpée pour des rangées : de quoi l'habiller le long des murs
                travail.append((q, (x0, z0, *q.cotes), [C({"soins": "hopital", "militaire": "militaire"}.get(_indice(q), style))], False))
        else:
            travail.append((q, (x0, z0, *q.cotes), c, False))
    besoin = max(par_etage.values()) > 60 and not any(pepite(q) for q in ps)
    if besoin:                                                           # une des pièces pauvres devient la pépite, la plus grande qui s'y prête
        k = max([i for i, t in enumerate(travail) if not _couloir(t[0]) and not _palier(t[0]) and _indice(t[0]) not in SACRES], key=lambda i: (travail[i][2][0][0] in PEPITES, min(travail[i][0].libre, 80)), default=None)
        if k is not None:
            q, zone, c, _ = travail[k]
            travail[k] = (q, zone, _choix_pepite(q, nom, genre, dernier, nb), True)
    if not travail and not besoin:
        return 0
    # la part de butin : la pépite d'abord, puis une par pièce
    ordre = sorted(range(len(travail)), key=lambda i: (not travail[i][3], travail[i][2][0][0] not in PEPITES, float(alea.random())))
    parts = [0] * len(travail)
    for tour in range(3):
        for i in ordre:
            if droit > 0 and (tour == 0 or travail[i][2][0][0] in PEPITES):
                parts[i] += 1
                droit -= 1
    depart = _etat(v)
    for prudent in (False, True):
        faites, n = [], 0
        for i, (q, zone, c, p) in enumerate(travail):
            etat_ = _etat(v) if prudent else None
            n += _une(v, q, zone, c, parts[i], niveau, nom, faites, trace, p, alea, leger=len(travail) > 14 and not p and q.y != min(t[0].y for t in travail), chez=_habite(nom, genre))
            if prudent and _casse(v, avant, hors0):                       # cette scène coupe un passage : on l'enlève
                _remettre(v, etat_)
                n = max(0, n - 1)
                del trace[len(trace) - 1:], faites[len(faites) - 1:]
        if prudent or not _casse(v, avant, hors0):
            break
        _remettre(v, depart)
        del trace[debut:]
    if besoin:
        n += _insister(v, avant, hors0, interdits, nom, genre, niveau, droit, trace, alea)
    return n


SACRES = ("culte", "spectacle", "rail", "eau")


def _insister(v, avant, hors0, interdits, nom, genre, niveau, droit, trace, alea):
    """Toujours pas de pépite : on essaie les pièces à moitié meublées, de la plus vide à la plus remplie, et on ne garde que si le résultat en est une."""
    ps = Q.pieces(v, 9, Q.vu(v))
    if any(pepite(q) for q in ps):
        return 0
    etages = {q.y for q in ps}
    cand = [q for q in ps if _permise(q, interdits) and q.libre >= 12 and q.meubles / q.n < 0.30 and _indice(q) not in SACRES and not _palier(q)]
    cand.sort(key=lambda q: (_couloir(q), q.meubles / q.n - 0.004 * min(q.libre, 60)))
    for tour in range(3):                                                # trois tirages : dans une petite pièce, tout dépend de la première étagère
        for q in cand[:6]:
            e, t = _etat(v), []
            zone = (*q.boite[:2], *q.cotes) if q.libre <= 130 else next(iter(_ilots(v, q, 1, alea)), None)
            l = _choix_pepite(q, nom, genre, max(etages), len(etages))
            if zone and _une(v, q, zone, l[tour % len(l):] + l[:tour % len(l)], min(1, droit), niveau, nom, [], t, True, alea, chez=_habite(nom, genre)) and not _casse(v, avant, hors0):
                x0, z0, _, _ = q.boite
                if any(pepite(u) for u in Q.pieces(v, 9, None) if u.y == q.y and u.boite[0] <= q.boite[2] and u.boite[2] >= x0 and u.boite[1] <= q.boite[3] and u.boite[3] >= z0):
                    trace += t
                    return 1
            _remettre(v, e)
    return 0


def _choix_pepite(q, nom, genre, dernier_etage, nb_etages):
    """Rangées d'étagères du thème le plus proche : les mêmes règles que _choix, puis le métier du bâtiment."""
    k = _indice(q)
    if k == "salon" and _habite(nom, genre):
        return [C(BIBLIO), C(BIBLIO[2:] + BIBLIO[:2])]
    if k == "entree":
        return [C(DEPART), C(DEPART[3:] + DEPART[:3])]
    l = [s for s in _choix(q, nom, genre, dernier_etage, nb_etages) if s[0] in PEPITES]
    if not l:
        lieu = next((s for m, s, _ in LIEUX if m.search(nom)), None) or (GENRES.get(genre) or _DEFAUT)[0]
        l = [s for s in lieu if s[0] in PEPITES]
        if _habite(nom, genre):
            l = _chez(l, nom, genre)
    return l or [A("archives")]


def _une(v, q, zone, choix, part, niveau, nom, faites, trace, pep, alea, leger=False, chez=False):
    """Une scène dans une zone d'une pièce. Renvoie 1 si quelque chose a été posé. leger : grand bâtiment (plus de 14 pièces à garnir) : moins d'objets par pièce, sauf la pépite et l'étage du bas (images par seconde)."""
    x, z, l, p = zone
    centre = (x + l / 2, z + p / 2)
    cle = lambda s: s[0] + ":" + str(sorted(s[1].items()))  # noqa: E731
    voisines = {k for (a, b, y), k in faites if abs(a - centre[0]) + abs(b - centre[1]) < 16 and abs(y - q.y) < 7}
    scene = min(range(len(choix)), key=lambda i: (cle(choix[i]) in voisines, i + (1.4 * float(alea.random()) if len(choix) > 1 else 0)))
    f, o = choix[scene]
    o = dict(o)
    niv = sorted(int(CONT and re.search(r"\d", e[3]).group()) for e in q.loot if re.match(r"(t|soins|munitions|nourriture)\d", e[3]))
    niv = niv[len(niv) // 2] if niv else niveau
    x0, z0, _, _ = q.boite
    masque = q.masque[z - z0:z - z0 + p, x - x0:x - x0 + l]
    regl = {"masque": masque, "anciens": False, "essais": 30, "maxi": 3 if leger else max(3, min(12, q.libre // 7)) if q.libre <= 130 else 8, "pas": 22 if leger else 8, "garder": q.vue}
    regl["deja"] = {re.sub(r"^(t|soins|munitions|nourriture)\d_", "", n) for n in q.noms}
    regl["ilots"] = not q.vue and q.n > 0.5 * q.cotes[0] * q.cotes[1] and (q.meubles < 0.04 * q.n or _indice(q) in ("militaire", "labo", "magasin"))      # pas de rangée au milieu d'une pièce qui a déjà sa vie, ni devant une porte à carte, ni à un croisement de couloirs
    if _indice(q) == "eau":
        regl["maxi"] = 2                                                 # une salle de bains n'est pas un entrepôt
    if f == "hall":
        regl["comptoir"] = not any("comptoir" in n for n in q.noms) and not any(t["scene"] == "hall" and t["piece"] == (x0, q.y, z0, *q.cotes) for t in trace)
    if pep:
        regl["pepite"] = True
        if f == "archives":
            o["poste"] = False
    _echanger(v, q.loot, alea, chez)
    k = dict(o, butin=part, desordre=2, regl=regl)
    if leger and f == "bureau":
        k["postes"] = 2
    if f not in ("classe",):
        k["niveau"] = max(1, niv)
    e = _etat(v)
    r = SC.SCENES[f](v, x, q.y, z, l, p, **k)
    if len(r) < 3 and q.meubles < 3:                                     # une armoire toute seule au milieu de rien : mieux vaut la pièce vide
        _remettre(v, e)
        return 0
    if not r:
        return 0
    faites.append(((*centre, q.y), cle(choix[scene])))
    trace.append({"nom": nom, "piece": (x0, q.y, z0, *q.cotes), "zone": (x, z, l, p), "scene": f, "options": o, "libre": q.libre, "meubles": q.meubles, "usage": _indice(q), "objets": len(r), "pepite": pep, "liste": r})
    return 1
