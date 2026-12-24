"""Mobilier et butin des ruines du château. T2 et T3 en surface, T4 au donjon et aux cachots ; le seul T5 est dans le passage secret (chateau_passage)."""
from _chateau import BOIS, DAL  # noqa: F401
from diagonales import poutre


def dessus(v, x, z, y=20):
    """Hauteur où l'on marche en (x, z), en descendant depuis y."""
    while y > -v.cave and v.lire(x, y - 1, z) < 2:
        y -= 1
    return y


def paille(v, y, *cases):
    """Litière d'un seul tenant : épaisse au milieu, mince au bord. cases : (x0, z0, x1, z1), bornes comprises."""
    C = {(x, z) for x0, z0, x1, z1 in cases for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    for x, z in C:
        if v.libre(x, y, z) and v.lire(x, y - 1, z) > 1:
            n = sum(q in C for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)))
            v.pose(x, y, z, "d:couche_litiere[niveau=%d]" % (1 if n < 3 else 2))


def meubler(s):
    v = s.v
    c, m, p = v.conteneur, v.meuble, v.pose
    # ------------------------------------------------ tour habitée (sud-ouest) : atelier, chambre de guet, plate-forme
    c(5, 1, 54, "t2_etagere_poteries", "east"); c(5, 1, 55, "t2_caisse_outils", "east"); m(10, 1, 53, "chaise_bois_renversee", "west")
    m(6, 8, 57, "lit_simple", "north"); c(8, 8, 58, "t3_sac_chasse", "north"); p(5, 8, 55, "d:table_rustique"); p(5, 9, 55, "d:radio_militaire[facing=east]")
    p(6, 8, 55, "d:chaise_paillee[facing=west]"); c(11, 8, 55, "t3_ratelier_chasse", "west")
    c(6, 13, 57, "t3_mirador_coffre", "north"); m(7, 13, 58, "sacs_sable", "south"); m(8, 13, 58, "sacs_sable", "south"); m(9, 13, 58, "sacs_sable", "south")
    p(8, 13, 56, "d:chaise_paillee[facing=south]"); c(11, 13, 55, "t3_housse_fusil", "west"); m(5, 13, 54, "sacs_sable", "west"); m(5, 13, 55, "sacs_sable", "west")
    # ------------------------------------------------ tours du nord-ouest et du sud-est
    c(5, 1, 7, "t2_malle", "east"); p(5, 1, 8, "d:jarre[taille=moyen]"); c(6, 8, 6, "t3_sac_carabine", "south")
    c(60, 1, 54, "t2_outils_jardin", "west"); c(56, 8, 57, "t3_coffre_chasse", "north")
    # ------------------------------------------------ châtelet : corps de garde, billetterie, salle de la herse
    c(23, 1, 59, "t2_coffre_bois", "east"); p(27, 1, 58, "d:table_rustique"); m(27, 1, 60, "chaise_bois_renversee", "west")
    c(39, 1, 58, "t2_comptoir_accueil", "north"); m(38, 1, 60, "chaise_bureau_renversee", "north")
    c(30, 8, 56, "t3_sac_tactique", "east"); c(34, 8, 55, "t2_caisse_bouteilles", "west")
    c(41, 8, 59, "t3_trousse_soins", "west")
    # ------------------------------------------------ donjon : salle basse, salle d'armes, chartrier, dernier étage, couronne
    for x in range(29, 33):
        p(x, 1, 7, "spruce_fence")
    c(36, 1, 7, "t4_caisse_bois_longue", "south"); c(38, 1, 9, "t3_etagere_poteries", "west"); c(29, 1, 16, "t4_caisse_munitions_bois", "north")
    m(37, 1, 11, "table_renversee", "west"); p(38, 1, 8, "d:jarre[taille=grand]"); p(37, 1, 8, "d:jarre[taille=moyen]"); m(34, 1, 7, "sacs_epices", "south"); m(33, 1, 7, "etagere_poteries", "south")
    p(30, 1, 14, "hay_block[axis=x]"); p(29, 1, 13, "hay_block[axis=z]"); p(32, 1, 15, "d:jonchee[taille=petit]"); p(35, 1, 8, "d:gravats[taille=petit]"); paille(v, 1, (29, 12, 31, 15), (30, 11, 31, 11))
    m(38, 8, 8, "ratelier_vide", "west"); m(38, 8, 14, "ratelier_vide", "west"); m(33, 8, 16, "ratelier_vide", "north"); m(34, 8, 14, "tapis_salon", "south") if v.libre(34, 8, 14) else None
    c(29, 8, 16, "t4_armoire_fusils_ouverte", "north"); c(38, 8, 9, "t4_cantine_officier", "west"); m(38, 8, 11, "mannequin", "west"); m(35, 8, 16, "cible_tir", "north")
    for x in (32, 33, 34):
        p(x, 8, 11, "d:table_rustique")
    p(32, 8, 12, "d:chaise_paillee[facing=north]"); p(33, 8, 10, "d:chaise_paillee[facing=south]"); m(36, 8, 12, "chaise_bois_renversee", "west")
    p(30, 8, 5, "stripped_oak_log[axis=x]"); p(31, 8, 5, "d:couche_litiere[niveau=1]")
    c(29, 13, 6, "t3_etagere_archives", "south"); c(31, 13, 6, "t4_etagere_archives_penchee", "south"); c(31, 13, 10, "t4_etagere_archives_tombee", "south")
    c(35, 13, 12, "t3_bibliotheque_renversee", "south"); c(38, 13, 8, "t3_cartons_archives", "west"); c(30, 13, 16, "t4_cartons_eventres", "north")
    m(38, 13, 11, "bibliotheque", "west"); m(38, 13, 12, "bibliotheque", "west"); m(30, 13, 14, "etagere_archives_vide", "east") if v.libre(30, 13, 14) else None
    m(36, 13, 14, "cartons_archives", "west"); m(32, 13, 13, "cartons_eventres", "north"); m(29, 13, 9, "bibliotheque_renversee", "east"); p(35, 13, 15, "d:papiers_au_sol[facing=west]"); p(32, 13, 8, "d:papiers_au_sol[facing=south]")
    p(34, 13, 9, "d:papiers_au_sol[facing=south]"); p(33, 13, 13, "d:papiers_au_sol[facing=east]"); p(30, 13, 12, "d:papiers_au_sol[facing=north]"); p(36, 13, 10, "d:jonchee[taille=petit]")
    p(33, 13, 15, "d:table_rustique"); p(34, 13, 15, "d:table_rustique"); p(33, 13, 14, "d:chaise_paillee[facing=south]")
    c(30, 18, 16, "t4_caisse_fusils", "north"); c(38, 18, 7, "t4_sac_a_dos", "west"); p(31, 18, 11, "d:jonchee[taille=moyen]")
    c(27, 22, 12, "t4_caisses_munitions", "east")
    # ------------------------------------------------ logis : le camp de survivants dans la grande salle
    p(53, 1, 38, "campfire[lit=false,facing=south]")
    for x, z in ((52, 38), (54, 38), (53, 37), (53, 39)):
        p(x, 1, z, "cobblestone_slab[type=bottom]")
    poutre(v, 52, 1, 41, "east", "plate_bas", 3, "bois"); poutre(v, 56, 1, 37, "south", "plate_bas", 3, "bois"); p(51, 1, 36, "d:chaise_paillee[facing=south]")
    c(50, 1, 44, "t3_tente_igloo", "north"); m(57, 1, 42, "tente_igloo", "west"); c(57, 1, 33, "t2_tente_igloo", "west")
    c(48, 1, 41, "nourriture3_etagere_conserves", "east"); c(48, 1, 42, "t2_materiel_camping", "east"); c(52, 1, 45, "t3_sac_secours", "north")
    p(58, 1, 38, "d:table_rustique"); p(58, 1, 39, "d:table_rustique"); p(58, 2, 38, "d:radio_militaire[facing=west]"); p(57, 1, 39, "d:chaise_paillee[facing=east]")
    c(58, 1, 40, "t3_jerricans_essence", "west"); m(49, 1, 34, "corde_linge", "south")
    for x in (48, 49, 50, 51):                                           # bâche tendue au-dessus des tentes
        for z in (42, 43, 44, 45):
            p(x, 6, z, "d:toile_tendue") if v.libre(x, 6, z) else None
    for x, z in ((48, 42), (51, 42)):
        v.boite(x, 2 if x == 48 else 1, z, x, 5, z, "spruce_fence") if v.libre(x, 2, z) and v.libre(x, 1, z) or x == 48 else None
    p(57, 1, 45, "d:jarre[taille=moyen]"); p(58, 1, 45, "d:jarre[taille=grand]"); m(48, 1, 35, "ratelier_vide", "east"); m(52, 1, 35, "tapis_salon", "south")
    m(57, 1, 35, "sacs_epices", "west"); m(48, 1, 39, "sacs_sable", "west"); m(48, 1, 36, "sacs_sable", "west"); p(58, 1, 31, "d:gravats[taille=moyen]"); p(57, 1, 31, "d:gravats[taille=petit]")
    poutre(v, 54, 1, 44, "east", "1x1", 4, "bois"); p(56, 1, 44, "d:gravats[taille=moyen]"); p(55, 1, 43, "d:gravats[taille=petit]")      # ferme tombée au pied du pignon
    # cuisine et chambre
    for x in range(50, 54):
        p(x, 1, 24, "spruce_fence")
    c(58, 1, 25, "t2_vaisselier", "west"); p(55, 1, 26, "d:table_rustique"); p(54, 1, 26, "d:table_rustique"); m(53, 1, 26, "chaise_bois_renversee", "east")
    c(58, 1, 26, "nourriture2_etagere_conserves_penchee", "west")
    p(58, 1, 28, "d:jarre[taille=grand]") if v.libre(58, 1, 28) else None; p(48, 1, 28, "d:jarre[taille=moyen]"); m(57, 1, 24, "etagere_poteries", "west") if v.libre(57, 1, 24) else None
    m(49, 6, 27, "lit_defait", "north"); c(51, 6, 26, "t3_armoire_renversee", "south"); c(58, 6, 27, "t3_bureau_chambre", "west"); p(57, 6, 27, "d:chaise_paillee[facing=east]")
    # ------------------------------------------------ chapelle
    for x, z in ((9, 31), (11, 31), (14, 31), (9, 33), (16, 33), (14, 36), (16, 36), (9, 38), (11, 38), (16, 38)):
        m(x, 1, z, "banc_eglise", "north")
    m(10, 2, 24, "bougeoir", "south"); m(14, 2, 24, "bougeoir", "south"); c(12, 2, 22, "t3_coffre_chasse", "east"); c(8, 1, 41, "t2_malle", "east")
    c(16, 1, 41, "soins2_cartons_medicaux_eventres", "west")
    # ------------------------------------------------ écuries et forge
    c(15, 1, 7, "t2_sacs_grain", "south"); c(18, 1, 7, "t2_brouette", "south"); m(42, 1, 51, "charrette_foin", "south")
    for x, y, z in ((16, 1, 8), (16, 1, 7), (19, 1, 8), (22, 1, 8), (22, 1, 7), (23, 1, 7), (22, 2, 7)):
        p(x, y, z, "hay_block[axis=x]") if v.libre(x, y, z) else None
    paille(v, 1, (15, 8, 16, 12), (18, 8, 19, 12), (21, 8, 23, 9))
    c(47, 1, 56, "t2_etabli_outils", "north"); c(46, 1, 52, "t3_etagere_atelier_tombee", "south")
    # ------------------------------------------------ cave voûtée
    Y = -6
    for z in (27, 28, 29):
        c(58, Y, z, "t2_casier_vin", "west") if z == 27 else p(58, Y, z, "stripped_dark_oak_log[axis=x]")
    for z in (33, 34, 37, 38):                                           # tonneaux couchés sur leur chantier
        v.boite(57, Y, z, 58, Y, z, "stripped_spruce_log[axis=x]")
    for z in (33, 37):
        v.boite(57, Y + 1, z, 58, Y + 1, z, "stripped_spruce_log[axis=x]")
    c(48, Y, 31, "nourriture3_etagere_conserves", "east"); c(48, Y, 36, "t3_etagere_poteries", "east"); c(48, Y, 37, "t2_tonneau", "east")
    c(48, Y, 41, "t3_glaciere_gibier", "east")
    for x, z, k in ((48, 27, "grand"), (48, 28, "moyen"), (49, 27, "petit"), (54, 43, "moyen"), (55, 44, "grand"), (56, 44, "moyen")):
        p(x, Y, z, "d:jarre[taille=%s]" % k)
    m(48, Y, 34, "ratelier_vide", "east"); m(48, Y, 39, "sacs_epices", "east"); m(52, Y, 43, "table_renversee", "north"); m(58, Y, 31, "etagere_poteries", "west"); m(58, Y, 40, "etagere_archives_vide", "west")
    # ------------------------------------------------ cachots
    Y = -10
    p(41, Y, 9, "d:table_rustique"); p(42, Y, 9, "d:table_rustique"); p(41, Y, 8, "d:chaise_paillee[facing=south]"); m(42, Y, 11, "chaise_bois_renversee", "west")
    c(47, Y, 6, "t4_table_armurier", "west"); c(46, Y, 8, "t4_caisses_militaires_renversees", "west")
    c(25, Y, 16, "t4_sac_marin", "north")
    c(35, Y, 15, "t4_paquetage", "west"); c(22, Y, 7, "t4_caisse_explosifs", "east"); c(27, Y, 15, "t3_sac_carabine", "east")
    m(47, Y, 11, "ratelier_vide", "west"); m(40, Y, 5, "ratelier_vide", "south"); m(41, Y, 5, "ratelier_vide", "south"); p(47, Y, 12, "d:jarre[taille=grand]"); p(42, Y, 6, "d:jonchee[taille=petit]")
    m(46, Y, 12, "sacs_epices", "north"); p(22, Y, 11, "d:jarre[taille=moyen]"); p(21, Y, 10, "d:jarre[taille=grand]")
    paille(v, Y, (22, 15, 23, 16), (24, 16, 24, 16)); paille(v, Y, (29, 13, 30, 14), (30, 15, 30, 15)); paille(v, Y, (32, 15, 33, 16), (34, 16, 34, 16)); paille(v, Y, (25, 6, 26, 7)); paille(v, Y, (28, 6, 28, 8), (29, 6, 29, 7))
    for x, z in ((23, 16), (28, 16), (33, 16), (23, 6), (29, 6)):        # fers scellés au mur
        p(x, -8, z, "chain"); p(x, -9, z, "chain") if x in (28, 23) else None
    p(32, -9, 7, "d:mousse_pendante"); p(31, -8, 7, "d:mousse_pendante"); p(31, -8, 6, "d:mousse_pendante")
    # ------------------------------------------------ cour : pierres tombées au pied des murs, deux bancs de visiteurs, un tas de pierres de taille
    s.pierres({(x, z): 1 for x in range(7, 59) for z in range(7, 57) if min(x - 7, 58 - x, z - 7, 56 - z) < 3 or 20 < z < 30 and x > 30}, .075)
    m(19, 1, 19, "tronc_couche", "south")
    p(37, 1, 44, "d:banc_parc[facing=west]"); p(29, 1, 37, "d:banc_parc_casse[facing=west]")
