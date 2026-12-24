"""Scènes de bord de route : vingt-six petites histoires, chacune la sienne, pour ne jamais rouler longtemps sans rien trouver (demande du propriétaire, 24/12).
La route passe au SUD (z = P - 1, devant) ; rien n'est posé sur la chaussée ; deux ou trois contenants logiques, le plus fort un peu caché.
Posées par villes/scenes_route.py (planches/scenes/placer_scenes.py)."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment as _inscrire  # noqa: E402,F401
from _petits import *  # noqa: E402,F401,F403
from _grands import poser_grand  # noqa: E402,F401
from _desert import pergola  # noqa: E402

BERLINES = ["vehicules_voiture_civile_1_verte", "vehicules_voiture_civile_5_bleue", "vehicules_voiture_civile_1_rouge", "vehicules_voiture_civile_5_rouge", "vehicules_voiture_civile_1_jaune"]
Z_ = ("route",)


def _un(alea, l):
    return l[int(alea.integers(len(l)))]


def _p(v, x, z, e, y=1):
    """Pose si la place est libre."""
    if v.dedans(x, y, z) and v.lire(x, y, z) in (0, 1):
        v.pose(x, y, z, e)


def _sang(v, x, z, forme="gouttes", f="south"):
    _p(v, x, z, "d:tache_sang[forme=%s,facing=%s,pose=sol]" % (forme, f))


def _traces(v, z0, z1, x, e="coarse_dirt"):
    """Deux ornières de pneus, de la route jusqu'à la scène."""
    for z in range(min(z0, z1), max(z0, z1) + 1):
        for w in (0, 2):
            if v.dedans(x + w, 0, z) and v.lire(x + w, 0, z) == 0 and v.alea.random() < .85:
                v.pose(x + w, 0, z, e)


def _toit(v, x0, z0, x1, z1, y, escalier, pignon):
    """Vrai toit à deux pentes, posé sur les murs (x0..z1 : leur contour, y : première rangée au-dessus d'eux)."""
    v.toit_pentes(x0, z0, x1, z1, y, escalier, axe="x", pignon=pignon)


def _poteau(v, x, z, y0, y1, e="stripped_spruce_log"):
    v.boite(x, y0, z, x, y1, z, e)


def _touffes(v, n=14):
    herbes(v, n)


# ------------------------------------------------------------------------------------------------ campagne et forêt
@batiment("bord_pique_nique", "petit", (12, 8, 9), niveau=2, zones=Z_, note="pique-nique abandonné : table mise, nappe, glacière, vélo couché, barbecue encore plein de braises froides")
def bord_pique_nique(v, alea, o):
    v.meuble(4, 1, 5, "table_pique_nique", "south")
    for x, z, c in ((8, 5, "red_carpet"), (9, 5, "white_carpet"), (8, 6, "white_carpet"), (9, 6, "red_carpet")):
        v.pose(x, 1, z, c)
    v.conteneur(8, 1, 4, "t2_glaciere", "south"); v.conteneur(10, 1, 5, "t1_grand_cabas", "west"); v.conteneur(2, 1, 5, "t2_panier", "east")
    v.pose(2, 1, 2, "d:barbecue[facing=south]"); _p(v, 3, 2, "d:jonchee"); v.meuble(8, 1, 2, "velo_abandonne", "south"); v.pose(1, 1, 7, "d:poubelle_ville[facing=south]")
    _p(v, 10, 7, "d:plateau_repas_renverse"); _p(v, 7, 7, "d:papiers_au_sol"); modele(v, 11, 1, "chene", 9, part=.6)
    _touffes(v); v.entree(6, 8)


@batiment("bord_sortie_de_route", "petit", (15, 8, 11), niveau=3, zones=Z_, note="voiture sortie de la route, arrêtée par un arbre couché ; le coffre est ouvert, une valise a volé, quelqu'un est parti à pied")
def bord_sortie_de_route(v, alea, o):
    _traces(v, 6, 10, 10); v.conteneur(6, 1, 5, _un(alea, BERLINES), "west")
    if dessine("tronc_couche"):
        v.meuble(1, 1, 7, "tronc_couche", "east")
    v.conteneur(11, 1, 5, "t3_topcase_moto" if alea.random() < .3 else "t2_valise", "east"); v.conteneur(12, 1, 7, "t1_valise_ouverte", "south"); v.conteneur(13, 1, 3, "t1_tas_vetements", "west")
    _p(v, 12, 5, "d:jonchee"); _p(v, 13, 6, "white_carpet"); _p(v, 11, 8, "d:papiers_au_sol"); _p(v, 3, 9, "d:gravats[taille=petit]")
    for k, (x, z) in enumerate(((6, 2), (7, 2), (8, 1), (10, 1))):
        _sang(v, x, z, ("petite_flaque", "trainee", "gouttes", "gouttes")[k], "east")
    if alea.random() < .5:
        v.conteneur(12, 1, 1, "t3_trousse_soins", "south")
    _touffes(v); v.entree(9, 10)


@batiment("bord_arret_de_car", "petit", (11, 8, 8), niveau=2, zones=Z_, note="arrêt de car de campagne : abri de bois à trois murs, banc, boîte aux lettres, cartables oubliés")
def bord_arret_de_car(v, alea, o):
    b = "spruce_planks"
    v.boite(2, 0, 2, 7, 0, 5, "d:gravillons" if "heraliz_decors:gravillons" in B.DEFS else "gravel")
    v.boite(2, 1, 2, 7, 3, 2, b); v.boite(2, 1, 3, 2, 3, 4, b); v.boite(7, 1, 3, 7, 3, 4, b)
    v.pose(2, 2, 3, "air")
    _poteau(v, 2, 5, 1, 3); _poteau(v, 7, 5, 1, 3)
    _toit(v, 2, 2, 7, 5, 4, "d:bardeau_escalier", b); v.boite(3, 4, 5, 6, 4, 5, b)
    v.meuble(3, 1, 3, "banc_eglise", "south"); v.conteneur(5, 1, 3, "t1_cartable", "south"); v.conteneur(6, 1, 4, "t2_sac_randonnee", "west")
    v.conteneur(9, 1, 5, "t1_boite_lettres_pied", "south"); v.pose(6, 2, 3, "d:tableau_liege[facing=south]"); _p(v, 4, 4, "d:papiers_au_sol"); _p(v, 5, 5, "d:jonchee")
    if dessine("panneau_limite"):
        v.meuble(10, 1, 6, "panneau_limite", "south")
    _touffes(v, 10); v.entree(5, 7)


@batiment("bord_cantonnier", "petit", (13, 8, 10), niveau=3, zones=Z_, note="cabanon de cantonnier : pelles, balises, tas de gravier pour l'hiver, panneaux de rechange posés contre le mur")
def bord_cantonnier(v, alea, o):
    m = "stone_bricks" if alea.random() < .4 else "d:enduit_gris" if "heraliz_decors:enduit_gris" in B.DEFS else "cobblestone"
    v.boite(1, 0, 1, 6, 0, 5, "smooth_stone"); v.murs(1, 1, 1, 6, 3, 5, m)
    v.vide(2, 1, 2, 5, 3, 4); v.vide(3, 1, 5, 3, 2, 5); v.pose(5, 2, 5, "iron_bars"); v.pose(6, 2, 3, "iron_bars")
    _toit(v, 1, 1, 6, 5, 4, "d:tuile_grise_escalier", m)
    v.conteneur(2, 1, 2, "t2_outils_jardin", "south"); v.conteneur(4, 1, 2, "t3_malle_balisage", "south"); v.conteneur(5, 1, 4, "t1_pots_peinture", "west"); v.pose(2, 1, 4, "d:pneu")
    for x in range(8, 13):                                           # tas de gravier pour l'hiver
        for z in range(1, 6):
            d = math.hypot(x - 10, z - 3)
            if d < 1.2:
                v.boite(x, 1, z, x, 2 if d < .5 else 1, z, "gravel")
            elif d < 2.4:
                v.pose(x, 1, z, "d:couche_gravier[niveau=%d]" % max(1, int(8 - 3 * d + alea.random())))
    v.conteneur(10, 1, 7, "t2_brouette", "west")
    for x in (8, 12):
        if dessine("panneau_virage"):
            v.meuble(x, 1, 7 if x == 8 else 8, "panneau_virage", "south")
    _p(v, 4, 7, "d:barrage_routier[facing=south]"); _p(v, 5, 7, "d:barrage_routier[facing=south]"); _p(v, 2, 7, "d:gravats[taille=petit]")
    _touffes(v, 10); v.entree(3, 9)


@batiment("bord_barricade", "petit", (13, 7, 9), niveau=4, zones=Z_, note="barrage de fortune sur le bas-côté : épave, tonneaux, barbelés, fauteuil du guetteur et son sac")
def bord_barricade(v, alea, o):
    v.pose(4, 1, 6, "u:epave_retournee[facing=east]"); v.conteneur(9, 1, 6, "t1_fut_brule", "south"); v.conteneur(11, 1, 6, "t1_pneus", "south")
    for x in (7, 8):
        v.pose(x, 1, 7, "u:barbeles")
    for x in (10, 11, 12):
        v.pose(x, 1, 4, "d:sacs_sable[facing=south]")
    v.pose(8, 1, 3, "d:fauteuil_use[facing=south]"); v.conteneur(9, 1, 3, "t3_sac_chasse", "south"); v.conteneur(6, 1, 2, "t2_glaciere", "south"); feu(v, 10, 2)
    _p(v, 7, 3, "d:jonchee"); _sang(v, 7, 5, "eclaboussures"); _sang(v, 6, 4, "trainee", "north"); _p(v, 11, 2, "d:chaise_bois_renversee[facing=west]")
    if alea.random() < .5:
        v.conteneur(12, 1, 2, "t4_caisse_munitions_bois", "west")
    _touffes(v, 8); v.entree(5, 8)


@batiment("bord_bivouac", "petit", (12, 8, 10), niveau=2, zones=Z_, note="campement d'une nuit : tente, feu froid, troncs pour s'asseoir, linge qui sèche encore")
def bord_bivouac(v, alea, o):
    v.conteneur(3, 1, 4, _un(alea, ["t2_tente_igloo", "t3_tente_igloo"]), "south"); feu(v, 5, 7)
    buches(v, 8, 1, 2, 3, 2, "south", "oak_log")
    v.boite(2, 1, 7, 3, 1, 7, "stripped_oak_log[axis=x]"); v.boite(7, 1, 7, 7, 1, 8, "stripped_oak_log[axis=z]")
    v.conteneur(8, 1, 5, "t2_sac_randonnee", "west"); v.conteneur(6, 1, 4, "t1_caisses_biere", "south"); _p(v, 5, 5, "d:jonchee"); _p(v, 6, 8, "brown_carpet")
    if dessine("corde_linge"):
        v.meuble(9, 1, 7, "corde_linge", "south")
    modele(v, 1, 1, "bouleau", 8, part=.6); _touffes(v); v.entree(5, 9)


@batiment("bord_semi_remorque", "petit", (19, 8, 10), niveau=3, zones=Z_, note="semi-remorque couché dans le pré, sa cargaison répandue : cartons éventrés, palettes, bidons")
def bord_semi_remorque(v, alea, o):
    if dessine_grand("semi_remorque_couche"):
        poser_grand(v, 2, 1, 1, "semi_remorque_couche", "east")
    for x, z in ((3, 7), (6, 8), (11, 7)):
        v.pose(x, 1, z, "c:palettes")
    v.conteneur(4, 1, 8, _un(alea, ["t2_cartons_eventres", "t1_cartons_eventres"]), "south"); v.conteneur(8, 1, 7, "t2_cartons", "west"); v.conteneur(13, 1, 8, "t3_jerricans_essence", "south")
    for x, z, e in ((5, 7, "d:papiers_au_sol"), (7, 8, "d:jonchee"), (9, 8, "d:papiers_au_sol"), (12, 8, "d:gravats[taille=petit]"), (15, 8, "d:pneu"), (2, 9, "d:jonchee")):
        _p(v, x, z, e)
    _traces(v, 8, 9, 15); _touffes(v, 8); v.entree(9, 9)


@batiment("bord_etal", "petit", (12, 7, 8), niveau=2, zones=Z_, note="étal de légumes au bord de la route : bâche rayée, cagettes, balance, caisse en fer cachée dessous")
def bord_etal(v, alea, o):
    pergola(v, 2, 2, 9, 6, 1, 3, "spruce_fence", "spruce_slab[type=bottom]", 2, "x", True)
    for x, n in ((3, "nourriture1_etal_bois"), (6, "nourriture2_etal_bois")):
        v.conteneur(x, 1, 4, n, "south")
    v.conteneur(3, 1, 2, "t2_caisses_pommes", "south"); v.conteneur(6, 1, 2, "t1_cagettes_marche", "south"); v.conteneur(8, 1, 2, "t2_tonneau", "south")
    _p(v, 7, 2, "d:chaise_paillee[facing=south]"); _p(v, 5, 6, "d:jonchee"); _p(v, 10, 5, "hay_block"); _p(v, 10, 4, "hay_block"); _p(v, 10, 6, "d:chaise_bois_renversee[facing=east]")
    _touffes(v, 8); v.entree(6, 7)


@batiment("bord_pecheur", "petit", (13, 8, 10), niveau=2, zones=Z_, note="abri de pêcheur : cabane de planches grises, barque retournée, filets et casiers")
def bord_pecheur(v, alea, o):
    b = "stripped_oak_wood"
    v.boite(1, 0, 1, 5, 0, 5, "spruce_planks"); v.murs(1, 1, 1, 5, 3, 5, b); v.vide(2, 1, 2, 4, 3, 4); v.vide(3, 1, 5, 3, 2, 5); v.pose(5, 2, 3, "glass_pane"); v.pose(1, 2, 3, "glass_pane")
    _toit(v, 1, 1, 5, 5, 4, "d:bardeau_escalier", b)
    v.conteneur(2, 1, 2, "t2_caisse_peche", "south"); v.conteneur(4, 1, 2, "t3_sacs_appats" if alea.random() < .5 else "t1_vestiaire", "south"); v.meuble(2, 1, 4, "filet_peche", "north") if v.lire(3, 1, 4) == 0 else None
    if dessine("barque_retournee"):
        v.meuble(7, 1, 7, "barque_retournee", "south") or None
    v.conteneur(11, 1, 6, "t1_casier_peche", "south"); v.meuble(11, 1, 4, "casier_peche", "south"); v.pose(11, 2, 4, "d:casier_peche"); _p(v, 11, 8, "d:chaise_paillee[facing=west]")
    v.avis[:] = [k for k in v.avis if "filet_peche" not in k]
    _touffes(v, 8); v.entree(3, 9)


@batiment("bord_poste", "petit", (13, 8, 10), niveau=4, zones=Z_, note="petit poste de contrôle de l'armée : murets de sacs de sable, table des cartes sous une bâche, radio muette")
def bord_poste(v, alea, o):
    for x in range(2, 11):
        if x not in (6, 7):
            v.pose(x, 1, 8, "d:sacs_sable[facing=south]")
    for z in range(4, 8):
        v.pose(1, 1, z, "d:sacs_sable[facing=west]"); v.pose(11, 1, z, "d:sacs_sable[facing=east]") if z > 5 else None
    for x, z in ((3, 2), (9, 2), (3, 6), (9, 6)):
        _poteau(v, x, z, 1, 3, "spruce_fence")
    for x in range(2, 11):
        for z in range(1, 8):
            v.pose(x, 4, z, sl("d:bache_kaki_dalle" if "heraliz_decors:bache_kaki_dalle" in B.DEFS else "spruce_slab", "bottom"))
    v.meuble(5, 1, 4, "table_tactique", "south"); v.conteneur(4, 1, 2, "t4_caisse_radio", "south"); v.conteneur(7, 1, 2, "t3_sac_tactique", "south"); v.conteneur(8, 1, 5, "t4_rations" if alea.random() < .5 else "t2_materiel_camping", "west")
    _p(v, 5, 6, "d:papiers_au_sol"); _p(v, 7, 5, "d:chaise_bois_renversee[facing=east]"); _p(v, 6, 7, "d:jonchee"); _sang(v, 7, 7, "petite_flaque"); _p(v, 12, 8, "d:barrage_routier[facing=south]")
    v.entree(6, 9)


@batiment("bord_electriciens", "petit", (15, 8, 10), niveau=3, zones=Z_, note="chantier d'électriciens : camionnette, tourets de câble, poteau neuf jamais dressé")
def bord_electriciens(v, alea, o):
    _traces(v, 7, 9, 5); v.conteneur(5, 1, 6, _un(alea, ["vehicules_camionnette_jaune", "vehicules_camionnette_rouge"]), "west")
    v.boite(2, 1, 2, 11, 1, 2, "stripped_spruce_log[axis=x]"); _p(v, 3, 3, "cobblestone"); _p(v, 10, 3, "cobblestone")
    v.meuble(10, 1, 5, "touret_cable", "south"); v.meuble(12, 1, 4, "touret_cable", "west"); v.conteneur(12, 1, 7, "t4_bobine_cable" if alea.random() < .5 else "t2_bac_rangement", "west"); v.conteneur(10, 1, 7, "t2_servante", "south")
    v.conteneur(13, 1, 2, "t1_cartons_ecrases", "south"); _p(v, 11, 6, "d:cables_au_sol"); _p(v, 11, 7, "d:cables_au_sol"); _p(v, 9, 8, "d:barrage_routier[facing=south]"); _p(v, 13, 8, "d:barrage_routier[facing=south]")
    _touffes(v, 8); v.entree(10, 9)


@batiment("bord_abreuvoir", "petit", (11, 7, 8), niveau=2, zones=Z_, note="fontaine et abreuvoir de pierre à l'ombre d'un tilleul ; un cycliste y a laissé ses sacoches")
def bord_abreuvoir(v, alea, o):
    v.boite(3, 0, 1, 8, 0, 5, "cobblestone")
    v.boite(3, 1, 2, 7, 1, 4, "stone_bricks"); v.boite(4, 1, 3, 6, 1, 3, "water"); v.boite(3, 2, 2, 3, 2, 4, "stone_bricks"); v.pose(3, 3, 3, "stone_brick_slab"); v.pose(3, 3, 2, "stone_brick_slab"); v.pose(3, 3, 4, "stone_brick_slab")
    v.meuble(8, 1, 6, "velo_abandonne", "south"); v.conteneur(7, 1, 6, "t2_sacoche", "south"); v.conteneur(9, 1, 3, "t2_seau", "west"); v.conteneur(2, 1, 6, "t1_sac_a_main" if alea.random() < .5 else "t1_cartable", "south")
    v.pose(4, 1, 6, "d:banc_parc[facing=south]"); _p(v, 5, 5, "moss_carpet"); _p(v, 8, 5, "moss_carpet"); modele(v, 1, 1, "tilleul", 9, part=.6)
    _touffes(v, 10); v.entree(5, 7)


@batiment("bord_charrette", "petit", (14, 8, 10), niveau=2, zones=Z_, note="coin de champ : charrette de foin, tracteur mort de rouille, bidons de lait")
def bord_charrette(v, alea, o):
    if dessine("tracteur_rouille"):
        v.meuble(2, 1, 7, "tracteur_rouille", "south")
    if dessine("charrette_foin"):
        v.meuble(7, 1, 7, "charrette_foin", "south")
    for x, z in ((11, 3), (12, 3), (12, 4), (11, 6)):
        v.pose(x, 1, z, "hay_block[axis=x]")
    v.pose(12, 2, 3, "hay_block[axis=z]"); v.conteneur(11, 1, 5, "t2_bidons_lait", "west"); v.conteneur(12, 1, 7, "t2_caisse_ferme", "west"); v.conteneur(5, 1, 8, "t1_sacs_courses" if alea.random() < .5 else "t3_coffre_chasse", "south")
    cloture(v, [(0, 0), (13, 0)], "spruce_fence"); _p(v, 6, 5, "d:jonchee"); _touffes(v, 14); v.entree(6, 9)


@batiment("bord_roulotte", "petit", (14, 8, 10), niveau=2, zones=Z_, note="caravane posée là pour toujours : deux chaises, nains de jardin envolés, linge, poubelles")
def bord_roulotte(v, alea, o):
    v.conteneur(5, 1, 4, _un(alea, ["t1_caravane_abandonnee", "t2_caravane_abandonnee"]), "west"); v.pose(4, 1, 7, "d:chaise_metal[facing=south]"); v.pose(7, 1, 7, "d:chaise_bois_renversee[facing=east]"); v.meuble(5, 1, 7, "table_basse", "south")
    v.conteneur(10, 1, 4, "t1_sacs_poubelle", "south"); v.conteneur(11, 1, 6, "t2_glaciere", "west")
    if dessine("corde_linge"):
        v.meuble(10, 1, 2, "corde_linge", "south")
    _p(v, 8, 6, "d:jonchee"); _p(v, 3, 8, "d:plante_renversee"); _p(v, 9, 7, "d:papiers_au_sol"); _p(v, 12, 3, "d:niche_chien[facing=south]"); _touffes(v); v.entree(6, 9)


@batiment("bord_ambulance", "petit", (14, 8, 10), niveau=4, zones=Z_, note="ambulance arrêtée portes ouvertes, soins faits dans l'herbe, un brancard qui n'est jamais remonté")
def bord_ambulance(v, alea, o):
    _traces(v, 7, 9, 4); v.conteneur(5, 1, 5, "vehicules_ambulance", "west"); v.conteneur(10, 1, 5, "t3_brancard", "south"); v.conteneur(12, 1, 7, "soins2_cartons_medicaux_eventres", "west"); v.conteneur(10, 1, 3, "t3_sac_secours", "south")
    _sang(v, 10, 6, "grande_flaque"); _sang(v, 11, 6, "trainee", "east"); _sang(v, 9, 6, "gouttes"); _p(v, 12, 5, "white_carpet"); _p(v, 9, 7, "d:papiers_au_sol"); _p(v, 11, 8, "d:jonchee"); _p(v, 12, 3, "d:sac_mortuaire[facing=south]"); _p(v, 12, 2, "d:sac_mortuaire[facing=south]")
    if dessine("pied_perfusion"):
        v.meuble(12, 1, 4, "pied_perfusion", "south") if v.lire(12, 1, 4) in (0, 1) else None
    _touffes(v, 6); v.entree(9, 9)


@batiment("bord_radar", "petit", (13, 7, 9), niveau=3, zones=Z_, note="voiture de police en embuscade derrière un talus : radar sur trépied, dossier et café renversés")
def bord_radar(v, alea, o):
    v.conteneur(6, 1, 4, "vehicules_voiture_de_police", "east"); v.conteneur(11, 1, 6, "t3_mallette_radar", "south"); v.conteneur(2, 1, 6, "t3_caisse_police" if alea.random() < .5 else "t3_sac_police", "south"); v.conteneur(11, 1, 3, "t1_boites_pizza", "west")
    for x in (3, 5, 9):
        _p(v, x, 7, "d:barrage_routier[facing=south]") if x != 5 else None
    _p(v, 10, 7, "d:papiers_au_sol"); _p(v, 8, 7, "d:jonchee"); buisson(v, 1, 1, 1.4); buisson(v, 6, 0, 1.3); buisson(v, 11, 1, 1.5); _touffes(v, 10); v.entree(7, 8)


@batiment("bord_car_scolaire", "petit", (15, 8, 11), niveau=2, zones=Z_, note="car de ramassage scolaire en panne : cartables en file dans l'herbe, un cahier ouvert, une boîte de secours")
def bord_car_scolaire(v, alea, o):
    v.conteneur(6, 1, 4, "vehicules_bus_jaune", "west"); v.conteneur(3, 1, 8, "t1_cartable", "south"); v.conteneur(5, 1, 8, "t2_trousse_secours", "south"); v.conteneur(11, 1, 6, "t1_cartable", "west")
    _p(v, 4, 8, "d:papiers_au_sol"); _p(v, 6, 9, "d:papiers_au_sol"); _p(v, 9, 8, "d:jonchee"); _p(v, 12, 8, "d:pneu"); _p(v, 8, 9, "yellow_carpet"); _p(v, 12, 4, "d:gravats[taille=petit]")
    if alea.random() < .6:
        v.conteneur(12, 1, 2, "t2_caisse_outils", "south")
    _touffes(v, 12); v.entree(7, 10)


@batiment("bord_demenagement", "petit", (15, 8, 11), niveau=2, zones=Z_, note="déménagement jamais fini : camionnette, canapé dans l'herbe, armoire couchée, penderie et cartons")
def bord_demenagement(v, alea, o):
    v.conteneur(5, 1, 4, _un(alea, ["vehicules_camionnette_verte", "vehicules_camionnette_rouge"]), "west"); v.conteneur(10, 1, 4, "t1_canape_use", "south"); v.conteneur(9, 1, 8, "t1_armoire_renversee", "south"); v.conteneur(12, 1, 6, "t2_malle", "west"); v.conteneur(4, 1, 8, "t1_cartons_demenagement", "south")
    if dessine("portant_vetements"):
        v.meuble(12, 1, 2, "portant_vetements", "south")
    v.boite(10, 1, 6, 11, 1, 6, "red_carpet"); _p(v, 6, 8, "d:chaise_bois[facing=east]"); _p(v, 7, 8, "d:chaise_bois_renversee[facing=south]"); _p(v, 13, 8, "d:plante_renversee"); _p(v, 5, 9, "d:papiers_au_sol"); _p(v, 12, 9, "d:jonchee")
    _touffes(v, 8); v.entree(7, 10)


@batiment("bord_bucherons", "petit", (14, 8, 10), niveau=3, zones=Z_, note="coupe de bois : pile de grumes, souches fraîches, caisse à outils et thermos sur un billot")
def bord_bucherons(v, alea, o):
    e = _un(alea, ["spruce_log", "oak_log"])
    for y, (a, b) in enumerate(((2, 5), (2, 4), (3, 4)), 1):
        for z in range(a, b + 1):
            v.boite(1, y, z, 6, y, z, avec(e, axis="x"))
    for x, z in ((9, 2), (12, 4), (10, 7)):
        souche(v, x, z, e)
    v.conteneur(9, 1, 5, "t2_caisse_outils", "south"); v.conteneur(12, 1, 7, "t3_malle_balisage" if alea.random() < .4 else "t2_sac_randonnee", "west"); v.conteneur(7, 1, 8, "t1_jerricans", "south"); _p(v, 8, 6, "d:jonchee")
    for x, z in ((8, 3), (10, 4), (11, 6), (8, 7), (9, 8)):
        _p(v, x, z, sl(e.replace("_log", "_slab")))
    v.meuble(1, 1, 8, "tronc_couche", "south") if dessine("tronc_couche") else None
    v.entree(6, 9)


@batiment("bord_belvedere", "petit", (12, 7, 8), niveau=2, zones=Z_, note="point de vue : table d'orientation, bancs, garde-corps de bois ; un photographe n'a pas repris sa mallette")
def bord_belvedere(v, alea, o):
    v.boite(1, 0, 1, 10, 0, 6, "gravel"); cloture(v, [(1, 1), (10, 1)], "spruce_fence")
    v.pose(5, 1, 3, "chiseled_stone_bricks"); v.pose(5, 2, 3, "smooth_stone_slab"); v.pose(2, 1, 4, "d:banc_parc[facing=north]"); v.pose(8, 1, 4, "d:banc_parc_casse[facing=north]")
    if dessine("panneau_affichage"):
        v.meuble(9, 1, 6, "panneau_affichage", "south")
    v.conteneur(3, 1, 2, "t1_corbeille_rue", "south"); v.conteneur(9, 1, 3, "t3_valise_scientifique" if alea.random() < .5 else "t2_sacoche", "west"); v.conteneur(6, 1, 2, "t2_valise", "south"); _p(v, 7, 3, "d:papiers_au_sol"); _p(v, 4, 5, "d:jonchee")
    v.entree(5, 7)


@batiment("bord_fourriere", "petit", (17, 7, 10), niveau=3, zones=Z_, note="deux épaves poussées au fossé pour dégager la route, vidées de leurs roues ; jerricans et pièces dans un drap")
def bord_fourriere(v, alea, o):
    a, b = (BERLINES[int(i)] for i in alea.permutation(len(BERLINES))[:2])
    v.conteneur(4, 1, 4, a, "west"); v.pose(12, 1, 4, "u:epave_retournee[facing=south]"); v.conteneur(9, 1, 7, "t3_jerricans_essence", "south"); v.conteneur(14, 1, 7, "t2_servante", "west"); v.conteneur(2, 1, 8, "t1_pneus", "south")
    for x, z, e in ((8, 7, "white_carpet"), (8, 8, "white_carpet"), (10, 8, "d:gravats[taille=petit]"), (12, 8, "d:pneu"), (6, 8, "d:jonchee")):
        _p(v, x, z, e)
    _touffes(v, 10); v.entree(7, 9)


# ------------------------------------------------------------------------------------------------ neige
@batiment("bord_abri_neige", "petit", (12, 8, 9), niveau=4, zones=("neige",), note="abri d'urgence au bord de la route de neige : bois sombre, poêle, traîneau, fusées de détresse")
def bord_abri_neige(v, alea, o):
    b = "spruce_planks"
    v.boite(2, 0, 1, 7, 0, 5, b); v.murs(2, 1, 1, 7, 3, 5, b)
    for x, z in ((2, 1), (7, 1), (2, 5), (7, 5)):
        _poteau(v, x, z, 1, 3, "spruce_log")
    v.vide(3, 1, 2, 6, 3, 4); v.vide(4, 1, 5, 4, 2, 5); v.pose(6, 2, 5, "glass_pane"); v.pose(7, 2, 3, "glass_pane")
    _toit(v, 2, 1, 7, 5, 4, "d:neige_escalier", b)
    v.conteneur(3, 1, 2, "t5_caisse_fusees" if alea.random() < .5 else "t3_caisse_securite_civile", "south"); v.conteneur(6, 1, 2, "t2_malle", "south"); v.pose(6, 1, 4, "brown_carpet"); v.pose(5, 1, 4, "brown_carpet")
    v.pose(10, 1, 5, "d:traineau[facing=south]"); v.conteneur(10, 1, 2, "t4_jerricans", "west"); _p(v, 9, 6, "d:skis_croises[facing=south]")
    if dessine("balise_polaire"):
        v.meuble(0, 1, 7, "balise_polaire", "south")
    v.entree(4, 8)


@batiment("bord_convoi_neige", "petit", (15, 8, 10), niveau=4, zones=("neige",), note="camion de l'armée pris par la neige : caisses descendues, bâche tendue, feu éteint depuis longtemps")
def bord_convoi_neige(v, alea, o):
    v.conteneur(6, 1, 4, "t4_camion_militaire_abime", "west"); v.conteneur(12, 1, 4, "t4_cantine", "west"); v.conteneur(11, 1, 7, "t3_caisses_militaires_renversees", "south"); feu(v, 4, 8, sol="gravel"); v.pose(2, 1, 7, "d:fut_gele[facing=south]"); _p(v, 6, 8, "d:caisse_materiel_polaire[facing=south]")
    for x, z, n in ((1, 2, 5), (1, 3, 6), (2, 1, 4), (10, 2, 4), (11, 2, 6), (12, 2, 5), (12, 1, 3), (13, 5, 3), (8, 7, 3), (3, 7, 2)):
        _p(v, x, z, "snow[layers=%d]" % n)
    v.entree(7, 9)


@batiment("bord_motoneiges", "petit", (12, 7, 9), niveau=3, zones=("neige",), note="halte de motoneiges : un mur de neige coupe le vent, réchaud et sac de couchage derrière")
def bord_motoneiges(v, alea, o):
    for x in range(2, 9):
        v.pose(x, 1, 2, "snow_block"); v.pose(x, 2, 2, "snow_block" if 3 < x < 8 else "snow[layers=%d]" % int(alea.integers(2, 7)))
    v.pose(2, 1, 3, "snow_block"); v.pose(8, 1, 3, "snow_block"); v.pose(4, 1, 6, "d:motoneige[facing=east]"); v.pose(9, 1, 6, "d:motoneige[facing=south]")
    v.conteneur(4, 1, 3, "t4_paquetage_tente", "south"); v.conteneur(6, 1, 3, "t2_glaciere", "south"); v.conteneur(10, 1, 3, "t2_bac_rangement", "west"); v.pose(7, 1, 3, "campfire[lit=false]"); _p(v, 5, 4, "white_carpet")
    v.entree(6, 8)


# ------------------------------------------------------------------------------------------------ désert et zone morte
@batiment("bord_tente_desert", "petit", (13, 8, 9), niveau=3, zones=("desert",), note="halte de marchands : grande toile, tapis, jarres et ballots, thé encore dans les verres")
def bord_tente_desert(v, alea, o):
    pergola(v, 2, 1, 10, 6, 1, 3, "spruce_fence", "d:bois_palmier_dalle[type=bottom]" if "heraliz_decors:bois_palmier_dalle" in B.DEFS else "spruce_slab[type=bottom]", 2, "x", True)
    v.boite(4, 1, 4, 5, 1, 5, "red_carpet"); v.boite(7, 1, 4, 8, 1, 5, "brown_carpet"); v.pose(6, 1, 4, "d:petite_jarre"); v.pose(3, 1, 2, "d:jarre"); v.pose(9, 1, 2, "d:jarre"); v.pose(5, 1, 2, "d:rouleaux_tapis[facing=south]")
    v.conteneur(4, 1, 2, "t2_panier", "south"); v.conteneur(7, 1, 2, "t2_coffre_bois", "south"); v.conteneur(10, 1, 4, "t3_sac_chasse" if alea.random() < .5 else "nourriture2_sacs_epices", "west"); _p(v, 6, 5, "d:coussin_rouge")
    v.entree(6, 8)


@batiment("bord_panne_desert", "petit", (14, 7, 9), niveau=3, zones=("desert",), note="panne sèche dans le désert : couverture étendue, bidons vides, traces de pas qui s'éloignent")
def bord_panne_desert(v, alea, o):
    v.conteneur(5, 1, 4, _un(alea, ["vehicules_pick_up", "vehicules_voiture_civile_1_jaune", "vehicules_voiture_civile_5_rouge"]), "west"); v.conteneur(9, 1, 6, "t1_jerricans", "south"); v.conteneur(11, 1, 4, "t3_coffre_pickup" if alea.random() < .5 else "t2_materiel_camping", "west"); v.conteneur(3, 1, 7, "t2_caisse_outils", "south")
    for x, z, e in ((11, 1, "d:rocher[taille=grand]"), (12, 2, "d:rocher[taille=petit]"), (9, 1, "d:rocher[taille=moyen]"), (9, 2, "d:jonchee"), (12, 6, "dead_bush"), (1, 2, "dead_bush"), (7, 7, "d:pneu"), (8, 7, "white_carpet"), (2, 6, "dead_bush")):
        _p(v, x, z, e)
    v.entree(7, 8)


@batiment("bord_decontamination", "petit", (14, 8, 10), niveau=5, zones=Z_, note="point de lavage abandonné à l'entrée de la zone morte : fûts, douche de campagne, tenues jetées, panneau")
def bord_decontamination(v, alea, o):
    v.boite(3, 0, 2, 9, 0, 6, "smooth_stone")
    for x in (3, 9):
        for z in (2, 6):
            _poteau(v, x, z, 1, 3, "d:poutre_pente_acier[bout=non,facing=east,pente=droite]")
    for x in range(3, 10):
        for z in range(2, 7):
            v.pose(x, 4, z, sl("d:bache_kaki_dalle" if "heraliz_decors:bache_kaki_dalle" in B.DEFS else "spruce_slab", "bottom"))
    v.meuble(5, 1, 3, "douche", "south"); v.meuble(7, 1, 3, "douche", "south"); v.conteneur(4, 1, 5, "t5_kit_decontamination" if alea.random() < .5 else "t3_tenue_feu", "south"); v.conteneur(11, 1, 4, "t4_futs", "south"); v.conteneur(11, 1, 7, "t2_bac_rangement", "west")
    for x, z, e in ((6, 5, "d:flaque_acide") if "heraliz_decors:flaque_acide" in B.DEFS else (6, 5, "d:jonchee"), (7, 6, "yellow_carpet"), (8, 7, "yellow_carpet"), (5, 7, "d:papiers_au_sol")):
        _p(v, x, z, e)
    v.pose(1, 1, 8, "u:panneau_radiation[facing=south]") if "facing" in B.DEFS.get("heralisz_utils:panneau_radiation", {"p": {}})["p"] else v.pose(1, 1, 8, "u:panneau_radiation")
    _p(v, 12, 8, "d:barrage_routier[facing=south]"); v.entree(6, 9)
