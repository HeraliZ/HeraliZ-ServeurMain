"""Base arctique : quartier de vie sur pilotis (cuisine, réfectoire, salon vitré, vestiaire ; à l'étage : chambres, douches, salle de sport, terrasses)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

LAMBRIS = "birch_planks"


@batiment("arctique_vie", "arctique", (53, 24, 46), niveau=4, zones=("arctique",), cave=8, unique=True, variantes=1,
          note="quartier de vie sur pilotis : cuisine, réfectoire, salon, chambres, salle de sport")
@eclaire("d:neon_plafonnier", 6)
def arctique_vie(v, alea, o):
    v.notes["sol"] = "pilotis"
    y, y2 = PONT, PONT + 5
    # ------------------------------------------------------------------ volumes : un corps long, un salon en avancée arrondie au sud, un étage plus court
    bas = rect(3, 8, 49, 23) | rect(16, 24, 33, 28) | rect(17, 29, 32, 29) | rect(18, 30, 31, 30) | rect(20, 31, 29, 31)
    haut = rect(11, 8, 43, 23)
    coque_forme(v, bas, y, 3)
    pieds(v, bas, y, 7)
    coque_forme(v, haut, y2, 3, sous=False, sol="smooth_stone")
    for x, z in bord_de(bas):                                            # la touche rouge : le salon en avancée
        if z >= 24:
            v.pose(x, y + 4, z, PR)
    # ------------------------------------------------------------------ rez : plan (i = x - 4, j = z - 9)
    etage(v, 4, y, 9, [
        "                                             ",
        " ............+..............+.......+...+... ",
        " ............+..............+.......+...+... ",
        " ............+..............+.......+...+... ",
        " ............+..............+.......++D+++D+ ",
        " ............+.............._............... ",
        " ............+.............._............... ",
        " ............+..............+++D++++DD+++D++ ",
        " ++D+++++D++++..............+.....+....+.... ",
        " ....+.......+..............+.....+....+.... ",
        " ....+.......+..............+.....D....+.... ",
        " ....+.......D..............+.....+....+.... ",
        " ....+.......+..............+.....+....+.... "], cloison=PB, sol="smooth_stone",
          sols=[(0, 0, 13, 8, "quartz_block"), (0, 9, 5, 13, TASSEE), (6, 9, 12, 13, TL), (14, 0, 27, 13, "oak_planks"), (29, 8, 43, 13, TL), (37, 1, 43, 3, "quartz_block")],
          portes={(3, 8): ("d:porte_chambre_froide", "s"), (36, 7): ("d:porte_arctique", "s", "right"), (37, 7): ("d:porte_arctique", "s", "left")})
    habiller_forme(v, {q for q in bas if q[1] >= 20}, y + 1, y + 3, LAMBRIS)
    for x, z in retrecir(bas, 2):                                        # parquet du salon, plafond lambrissé
        if 18 <= x <= 31:
            if z >= 22:
                v.pose(x, y, z, "oak_planks")
            v.pose(x, y + 4, z, LAMBRIS)
    etage(v, 4, y2, 9, [
        "",
        "         .........+....+.....+vvvvv...",
        "         .........+....+.....+vvvvv...",
        "         .........+....+.....+........",
        "         .........+....+.....+........",
        "         .........+++D+++D++++........",
        "         .........=...................",
        "         .........=...................",
        "         .........++D+++++D+++D+++++D+",
        "         .........+....+....+....+....",
        "         .........+....+....+....+....",
        "         .........+....+....+....+....",
        "         .........+....+....+....+...."], cloison=LAMBRIS, sol="smooth_stone",
          sols=[(9, 1, 17, 12, "spruce_planks"), (19, 1, 22, 4, "oak_planks"), (19, 9, 37, 12, "oak_planks"), (24, 1, 28, 4, "quartz_block")],
          murs=[(23, 1, 29, 5, "quartz_bricks")], portes={(3 + 23, 5): ("bamboo_door", "s")})
    habiller(v, 28, y2 + 1, 10, 32, y2 + 3, 13, "quartz_bricks")
    habiller(v, 5, y + 1, 18, 8, y + 3, 21, GIV)
    v.volee(34, y + 1, 10, "east", 5, "d:tole_larmee_escalier", 2, sous=PB)
    for i in range(34, 39):
        garde(v, i, y2 + 1, 12, "n")
    # ------------------------------------------------------------------ fenêtres : à hauteur d'appui, en retrait dans le mur double
    F = lambda x, yy, z, f, l=2, h=2, **k: fenetre(v, x, yy, z, f, l, h, **k)  # noqa: E731
    F(8, y + 2, 8, "n"); F(14, y + 2, 8, "n"); F(20, y + 2, 8, "n", 3); F(29, y + 2, 8, "n", 3); F(38, y + 2, 8, "n", 3)
    F(7, y + 2, 23, "s") if False else None
    F(11, y + 2, 23, "s", 3); F(35, y + 2, 23, "s"); F(45, y + 2, 23, "s")
    F(49, y + 2, 21, "e", 3)
    F(21, y + 2, 31, "s", 3); F(26, y + 2, 31, "s", 3); F(16, y + 2, 25, "o", 3); F(33, y + 2, 27, "e", 3)
    for x in (14, 18, 24, 30, 36, 40):
        F(x, y2 + 2, 8, "n")
    for x in (14, 18, 23, 28, 33, 38):
        F(x, y2 + 2, 23, "s")
    F(11, y2 + 2, 10, "o", 3); F(11, y2 + 2, 19, "o", 3)
    # ------------------------------------------------------------------ portes de dehors, escaliers, terrasses
    passage_porte(v, 41, y + 1, 23, "s", "d:porte_arctique", cadre=PR, double=True)
    escalier_metal(v, 41, 0, 24, "s", y, largeur=2, palier=2)
    v.entree(40, 32, "south")
    for x in range(39, 43):                                              # auvent
        v.pose(x, y + 4, 24, "d:panneau_polaire_gris_dalle[type=bottom]")
    passage_porte(v, 11, y2 + 1, 16, "o", "d:porte_arctique")            # salle de sport -> terrasse ouest
    passage_porte(v, 43, y2 + 1, 15, "e", "d:porte_arctique")            # couloir -> terrasse est
    escalier_metal(v, 50, 0, 17, "s", y2, largeur=2, palier=2) if False else None
    for z in range(9, 23):
        garde(v, 4, y2 + 1, z, "o"); garde(v, 48, y2 + 1, z, "e") if z not in (18, 19) else None
    for x in range(4, 11):
        garde(v, x, y2 + 1, 9, "n"); garde(v, x, y2 + 1, 22, "s")
    for x in range(44, 49):
        garde(v, x, y2 + 1, 9, "n"); garde(v, x, y2 + 1, 22, "s")
    # escalier de secours : de la terrasse est jusqu'au sol
    v.boite(49, y2, 18, 49, y2, 19, TL)
    v.boite(50, y2, 18, 51, y2, 19, TL)
    garde(v, 50, y2 + 1, 18, "n"); garde(v, 51, y2 + 1, 18, "ne"); garde(v, 51, y2 + 1, 19, "e")
    for n, yy in enumerate(range(y2, 0, -1)):
        for x in (50, 51):
            v.pose(x, yy, 20 + n, st("d:tole_larmee_escalier", "n"))
            if yy > 1:
                v.pose(x, yy - 1, 20 + n, st("d:tole_larmee_escalier", "s", "top"))
        if yy < y2:
            garde(v, 50, yy + 1, 20 + n, "o"); garde(v, 51, yy + 1, 20 + n, "e")
    for z in (19, 25):
        for x in (50, 51):
            v.boite(x, -8, z, x, (y2 if z == 19 else y2 - 7), z, "d:panneau_polaire_gris_mur")
    v.entree(50, 30, "south", principale=False)
    # ports des passerelles : cuisine (ouest), réfectoire (nord), couloir (est)
    passage_porte(v, 3, y + 1, 13, "o", "d:porte_arctique")
    passage_porte(v, 25, y + 1, 8, "n", "d:porte_arctique", double=True)
    passage_porte(v, 49, y + 1, 15, "e", "d:porte_arctique")
    v.notes["ports"] = [{"p": [2, y, 13], "face": "west"}, {"p": [25, y, 7], "face": "north"}, {"p": [50, y, 15], "face": "east"}]
    # ------------------------------------------------------------------ cuisine : passe-plat vers le réfectoire
    for z in (12, 13, 14):
        v.vide(17, y + 2, z, 17, y + 2, z)
        v.pose(17, y + 1, z, "d:tole_larmee")
    meubler(v, 4, y + 1, 9, """
        1 1 s nourriture4_refrigerateur ; 2 1 s refrigerateur_ouvert ; 3 1 s cuisine_meuble_bas ; 6 1 s cuisine_evier ; 7-8 1 s cuisine_plaques ; 7-8 1 s cuisine_hotte 1 ; 9 1 s cuisine_meuble_bas
        3 1 s cuisine_meuble_haut 1 ; 9 1 s cuisine_meuble_haut 1 ; 12 1 s cuisine_meuble_bas ; 12 1 s cuisine_meuble_haut 1
        5-8 4 . =d:table_metal ; 12 6 o t4_norvegiens_cuisine ; 11 7 n nourriture4_loot_nourriture_3 ; 1 7 e d:poubelle_bureau ; 6 7 n d:chariot_repas ; 1 2 e d:jonchee
        1 12 e t4_rations ; 4 9 o t4_caisse_conserves ; 1 9 e d:rayonnage_boutique ; 4 12 o d:rayonnage_renverse
        7 12 n nourriture4_etagere_conserves ; 9 12 n nourriture3_etagere_conserves_penchee ; 11 9 s t4_caisse_conserves ; 12 12 o nourriture3_loot_nourriture_2 ; 6 9 e t4_sac_eau""")
    # ------------------------------------------------------------------ réfectoire (six tables) et salon
    for i in (16, 20, 24):
        for j in (3, 7):
            k = (i + j) % 4
            meubler(v, 4, y + 1, 9, "%d %d s table_cuisine ; %d-%d %d s chaise_bois ; %d-%d %d n chaise_bois" % (i, j, i, i + 1, j - 1, i, i + (k != 3), j + 1))
    meubler(v, 4, y + 1, 9, """
        14 1 s fontaine_eau ; 27 1 s plante_morte ; 27 2 o tableau_liege 1 ; 27 3 o d:tableau_compteur_jours 1 ; 14 10 e t5_caisse_transmissions ; 27 9 o t5_poste_commandement
        22 9 e chaise_bois_renversee ; 19 9 s papiers_au_sol""")
    # bar entre les deux
    for x in range(18, 23):
        v.pose(x, y + 1, 22, "d:tole_larmee" if x == 22 else LAMBRIS)
    for x in range(28, 32):
        v.pose(x, y + 1, 22, LAMBRIS)
    v.pose(28, y + 2, 22, "potted_dead_bush"); v.pose(31, y + 2, 22, "potted_dead_bush")
    meubler(v, 0, y + 1, 0, """
        19 21 n tabouret_bar ; 21 21 n tabouret_bar ; 18 23 e t2_caisse_bouteilles ; 18 24 e refrigerateur ; 20 23 n t4_cantine_officier
        18 26 e d:poele_a_bois_arctique ; 23 27 s tapis_salon ; 26 29 n canape_use ; 21 28 e fauteuil_use ; 26 27 s table_basse
        31 25 o meuble_tele ; 31 23-24 o bibliotheque ; 27 24 s fauteuil_use ; 24 23 s t4_sac_marin ; 30 27 n lampadaire_salon""")
    for x, yy, z in ((14, y + 3, 13), (8, y + 3, 13), (20, y + 3, 15), (27, y + 3, 15), (21, y + 3, 25), (28, y + 3, 25)):
        v.pose(x, yy, z, "d:lampe_suspendue[taille=moyen]")
    # ------------------------------------------------------------------ entrée : vestiaire, sas, buanderie, sanitaires
    meubler(v, 4, y + 1, 9, """
        29 8 e d:armoire_combinaisons ; 29 9 e casier_militaire ; 29 10 e t5_casier_militaire_ouvert ; 29 11 e casier_militaire ; 29 12 e t4_casier_militaire ; 32 12 n t4_caisse_rangers
        31 12 n t4_paquetage ; 33 8 o d:skis_croises ; 35 12 e d:skis_croises ; 38 12 o t4_sac_a_dos ; 38 8 o extincteur_mural
        40 8 s machine_a_laver ; 41 8 . =d:tole_larmee ; 43 9 o machine_a_laver ; 43 10 o machine_a_laver ; 43 12 n t1_panier_linge ; 40 12 e d:cartons ; 43 11 o t4_cantine
        37 1 s toilettes ; 39 1 s toilettes ; 39 3 o lavabo_colonne ; 39 3 o miroir_mural 1 ; 41 1 s douche ; 43 1 s douche ; 43 3 o lavabo_colonne ; 43 3 o miroir_mural 1
        40 5 s radiateur_mural""".replace("40 12 e d:cartons ;", "40 11 e t3_etagere_vetements ;").replace("41 8 . =d:tole_larmee ;", ""))
    for i, j in ((31, 6), (38, 6), (42, 10), (36, 10), (31, 10)):
        v.meuble(4 + i, y + 3, 9 + j, "neon_plafonnier", "south")
    # ------------------------------------------------------------------ étage : chambres
    meubler(v, 4, y2 + 1, 9, """
        19 2 s d:lit_superpose ; 22 1 s t4_casier_militaire ; 20 1 s bureau_metal ; 20 2 n chaise_bois ; 19 4 e t4_cantine ; 22 4 o t4_sac_a_dos
        22 10 s d:lit_superpose ; 20 12 n bureau_chambre ; 20 11 s chaise_bois ; 22 12 o t4_cantine_officier ; 19 9 s casier_militaire
        24 10 s d:lit_superpose ; 27 12 o t4_paquetage ; 25 12 n bureau_chambre ; 25 11 s chaise_bois_renversee ; 27 10 o t5_casier_militaire_ouvert
        31 9 s t4_paquetage_tente ; 32 10 s d:lit_superpose ; 30 12 n bureau_chambre ; 30 11 s chaise_bois ; 32 9 . papiers_au_sol
        34 10 s lit_simple ; 37 9 s casier_militaire ; 35 12 n bureau_chambre ; 35 11 s chaise_bois ; 37 12 o t5_cantine_onu ; 37 10 o radio_militaire
        24 1 s douche ; 25 1 s douche ; 28 1 s toilettes ; 28 3 o lavabo_colonne ; 28 4 o lavabo_colonne ; 28 3-4 o miroir_mural 1 ; 24 4 e t4_sac_infirmier
        37 4 o t4_caisse_radio ; 29 7 n radiateur_mural ; 34 6 s chaise_bois_renversee""".replace("32 9 . papiers_au_sol", "31 11 s papiers_au_sol").replace("32 10 s d:lit_superpose", "32 10 s d:lit_superpose"))
    # salle de sport : tapis de course face aux fenêtres, bancs, sacs de frappe
    meubler(v, 4, y2 + 1, 9, """
        11 2 s tapis_course ; 13 2 s tapis_course ; 15 2 s tapis_course ; 9 5 e sac_frappe ; 9 8 e sac_frappe ; 12 9 n banc_musculation ; 15 9 n banc_musculation
        10 12 n t4_sac_marin ; 17 1 s fontaine_eau ; 17 12 n t5_sac_parachute ; 9 1 s casier_militaire ; 16 12 n t4_caisse_medicale ; 13 12 n =c:matelas""")
    for i, j in ((21, 7), (27, 7), (34, 7), (13, 4), (13, 9), (26, 3)):
        v.meuble(4 + i, y2 + 3, 9 + j, "neon_plafonnier", "east" if i != 26 else "south")
    # ------------------------------------------------------------------ toit : ventilations, paraboles, cheminées, câbles
    t = y2 + 6
    engin(v, 15, t, 12, "grand_groupe_ventilation", "s")
    v.pose(20, t, 13, "d:groupe_ventilation"); v.pose(22, t, 13, "d:groupe_ventilation")
    v.pose(38, t, 12, "d:antenne_parabolique[facing=north]"); v.pose(41, t, 19, "d:antenne_parabolique[facing=east]")
    for x, z, a, b in ((31, 13, t, t + 2), (18, 25, y + 6, y + 9)):
        v.boite(x, a, z, x, b, z, "d:gaine_calorifugee")
    v.boite(24, t, 13, 29, t, 13, "d:gaine_calorifugee")
    neige(v, 0, 0, 52, 45, 9, 0.62, 4)
