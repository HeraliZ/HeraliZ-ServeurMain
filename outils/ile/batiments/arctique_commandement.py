"""Base arctique : poste de commandement octogonal, salle vitrée en surplomb, vigie et mât radio."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


def octo(cx, cz, r, c):
    return {(x, z) for x in range(cx - r, cx + r + 1) for z in range(cz - r, cz + r + 1) if abs(x - cx) + abs(z - cz) <= 2 * r - c}


@batiment("arctique_commandement", "arctique", (33, 38, 39), niveau=5, zones=("arctique",), cave=8, unique=True, variantes=1,
          note="poste de commandement : transmissions, serveurs, archives, armurerie ; salle de commandement, bureau, vigie, mât radio")
def arctique_commandement(v, alea, o):
    v.notes["sol"] = "pilotis"
    c = 16
    y, y2, y3 = PONT, PONT + 5, PONT + 11
    S1, S2, S3 = octo(c, c, 10, 5), octo(c, c, 11, 5), octo(c, c, 5, 2)
    coque_forme(v, S1, y, 3)
    pieds(v, S1, y, 5)
    coque_forme(v, S2, y2, 4, sous=True, sol="smooth_stone")
    colonne(v, bord_de(S2), y2 + 5, y2 + 5, PR)
    # ------------------------------------------------------------------ vigie : une seule peau, vitrée tout autour
    m = bord_de(S3)
    colonne(v, S3, y3, y3, TL)
    colonne(v, S3 - m, y3 + 1, y3 + 3, "air")
    colonne(v, m, y3 + 1, y3 + 1, PB)
    colonne(v, m, y3 + 2, y3 + 3, "glass_pane")
    for x, z in m:
        if abs(x - c) + abs(z - c) >= 7 and (abs(x - c) == 5 or abs(z - c) == 5):
            v.boite(x, y3 + 1, z, x, y3 + 3, z, PG)
    G = octo(c, c, 6, 3)
    colonne(v, G, y3 + 4, y3 + 4, PG)
    arete(v, G, y3 + 4, "d:panneau_polaire_gris_escalier", "bottom")
    colonne(v, octo(c, c, 4, 2), y3 + 5, y3 + 5, "d:panneau_polaire_gris_dalle[type=bottom]")
    # ------------------------------------------------------------------ rez : couloir est-ouest, quatre salles
    etage(v, c - 8, y, c - 8, [
        "     ...+...     ",
        "    ....+....    ",
        "   .....+.....   ",
        "  ......+......  ",
        " .......+....... ",
        "........+........",
        "+++D+++++++++D+++",
        "=...............=",
        "=...............=",
        "=...............=",
        "+++D+++=.=+++D+++",
        ".....+.....+.....",
        " ....+.....+.... ",
        "  ...+.....+...  ",
        "   ..+.....+..   ",
        "    .+.....+.    ",
        "     +.....+     "], sol="smooth_stone",
          sols=[(0, 0, 7, 5, "d:sol_prison"), (9, 0, 16, 5, TL), (0, 11, 4, 16, "spruce_planks"), (6, 11, 10, 16, TL), (12, 11, 16, 16, TL)],
          portes={(13, 6): ("b:metal_door", "s"), (13, 10): ("d:porte_grille", "s")})
    # ------------------------------------------------------------------ étage : salle de commandement au nord, bureau et salle de réunion au sud
    etage(v, c - 9, y2, c - 9, [
        "     .........     ",
        "    ...........    ",
        "   .............   ",
        "  ...............  ",
        " ................. ",
        "...................",
        "...................",
        "...................",
        "...................",
        "...................",
        "...................",
        "+++D+++.....+++D+++",
        "......+..vv.+......",
        "......+..vv.+......",
        " .....+..vv.+..... ",
        "  ....+..vv.+....  ",
        "   ...+..vv.+...   ",
        "    ..+.....+..    ",
        "     .+.....+.     "], h=4, sol="d:sol_prison",
          sols=[(0, 12, 5, 18, "oak_planks"), (13, 12, 18, 18, "smooth_stone")])
    v.volee(c + 1, y + 1, c + 7, "north", 5, "d:tole_larmee_escalier", 2, sous=PB)
    # escalier de la vigie : deux marches de large, au-dessus du hall
    for z in range(c + 2, c + 5):
        for x in (c - 2, c - 1):
            v.pose(x, y3, z, "air")
    v.volee(c - 1, y2 + 1, c + 7, "north", 6, "d:tole_larmee_escalier", 1, sous=None)
    v.volee(c - 2, y2 + 1, c + 7, "north", 6, "d:tole_larmee_escalier", 1, sous=None)
    for z in range(c + 2, c + 6):
        v.boite(c - 2, y2 + 5, z, c - 1, y2 + 5, z, "air") if z >= c + 3 else None
    for z in range(c + 3, c + 8):
        garde(v, c, y2 + 1, z, "e")
    garde(v, c + 1, y2 + 1, c + 8, "n"); garde(v, c + 2, y2 + 1, c + 8, "n")
    for z in (c + 2, c + 3):
        garde(v, c, y3 + 1, z, "o")
    # ------------------------------------------------------------------ fenêtres
    F = lambda x, yy, z, f, l=3, h=2: fenetre(v, x, yy, z, f, l, h)  # noqa: E731
    for k in (-4, 2):
        F(c - k if False else c + 4 + (k - 2) // 6 * 6 if k == -4 else c + 4, y + 2, c - 10, "n", 3) if k == 2 else F(c - 2, y + 2, c - 10, "n", 3)
    F(c - 10, y + 2, c + 3, "o", 2); F(c + 10, y + 2, c + 4, "e", 2)
    for d in (-5, -1, 3):
        F(c - d, y2 + 2, c - 11, "n", 3); F(c - 11, y2 + 2, c + d, "o", 3); F(c + 11, y2 + 2, c - d, "e", 3)
    F(c - 5, y2 + 2, c + 11, "s", 2); F(c + 4, y2 + 2, c + 11, "s", 2); F(c - 1, y2 + 2, c + 11, "s", 3)
    # ------------------------------------------------------------------ portes
    passage_porte(v, c, y + 1, c + 10, "s", "d:porte_arctique", cadre=PR, double=True)
    escalier_metal(v, c, 0, c + 11, "s", y, 2, 2)
    v.entree(c - 1, c + 19, "south")
    for x, f in ((c - 10, "o"), (c + 10, "e")):
        passage_porte(v, x, y + 1, c, f, "d:porte_arctique")
        v.boite(x + (1 if f == "o" else -1), y, c - 1, x + (1 if f == "o" else -1), y, c + 1, TL)
    for x in (c - 8, c + 8):
        v.boite(x, y + 1, c - 1, x, y + 3, c + 1, "air")
    v.notes["ports"] = [{"p": [c - 11, y, c], "face": "west"}, {"p": [c + 11, y, c], "face": "east"}]
    # sortie de la vigie sur le toit
    v.porte(c + 5, y3 + 1, c, "d:porte_arctique", "east")
    v.pose(c + 5, y3 + 3, c, PB)
    R = retrecir(S2, 1)
    for x, z in bord_de(R):
        co = "".join(k for k, f in FA.items() if (x + VEC[f][0], z + VEC[f][1]) not in R)
        if co:
            garde(v, x, y3 + 1, z, co)
    # ------------------------------------------------------------------ meubles, rez
    meubler(v, c - 8, y + 1, c - 8, """
        5 0 s pupitre_commande ; 4 1 s t4_poste_radio ; 2 3 s radio_militaire ; 1 4 e t5_caisse_transmissions ; 0 5 e t5_sac_radio ; 5 1 n chaise_bureau ; 7 4 o t6_station_satellite ; 7 2 o tableau_liege 1
        4 4 s table_tactique ; 4 5 n chaise_bureau_renversee ; 2 5 s cables_au_sol ; 7 5 o casier_militaire
        9 0 s baie_serveurs ; 10 0 s baie_serveurs ; 11 0 s baie_serveurs_eteinte ; 10 3 s baie_serveurs_ouverte ; 11 3 s baie_serveurs ; 12 3 s t6_baie_serveurs ; 14 4 n baie_serveurs_tombee ; 9 4 e t5_bloc_batteries ; 10 5 s cables_au_sol ; 13 2 s cables_au_sol ; 16 5 o armoire_electrique
        0 11 e etagere_archives ; 1 13 e etagere_archives_penchee ; 4 11 o etagere_archives ; 4 14 o t1_classeur_metal ; 4 15 n t3_valise_scientifique ; 3 14 s cartons_eventres ; 2 12 s papiers_au_sol ; 2 13 s cartons_archives
        12 12 e ratelier_vide ; 12 13 e t5_armoire_armes ; 12 14 e munitions5_loot_munitions_7 ; 13 15 n t4_gilets_pare_balles ; 16 11 o t5_caisse_munitions_lourdes ; 15 12 o t4_ratelier_campagne ; 14 14 o t5_caisse_optiques
        6 11 e extincteur_mural ; 6 14 e casier_militaire ; 6 15 e t4_sac_a_dos ; 1 7 s fontaine_eau ; 15 9 n radiateur_mural ; 2 9 n radiateur_mural""")
    for i, j in ((3, 8), (8, 8), (13, 8), (4, 3), (12, 2), (2, 12), (14, 12), (8, 13)):
        v.meuble(c - 8 + i, y + 3, c - 8 + j, "neon_plafonnier" if (i, j) != (12, 2) else "neon_decroche", "south")
    # ------------------------------------------------------------------ meubles, étage : consoles face aux vitres, table des cartes au centre
    meubler(v, c - 9, y2 + 1, c - 9, """
        8 5 s table_tactique ; 8 6 n table_tactique ; 10 6 n table_tactique ; 10 5 s table_tactique
        5 1 s t5_poste_commandement ; 8 0 s pupitre_commande ; 11 0 s pupitre_commande ; 9 1 n chaise_bureau ; 12 1 n chaise_bureau ; 13 1 s t6_station_satellite
        0 6 e pupitre_commande ; 1 6 o chaise_bureau ; 0 9 e t5_caisse_transmissions ; 1 3 e t4_caisse_radio ; 18 8 o pupitre_commande_eteint ; 17 8 e chaise_bureau_renversee ; 18 10 o t6_mallette_ouverte ; 16 3 o radio_militaire
        1 10 n console_radar ; 16 10 n t6_poste_securite ; 5 10 n d:carte_murale_tactique 1 ; 13 10 n ecran_mural 1 ; 8 10 s papiers_au_sol
        2 13 n bureau_travail ; 2 12 s fauteuil_use ; 0 13 e t6_coffre_code ; 5 13 o bibliotheque ; 5 14 o t4_cantine_officier ; 3 16 n canape_use ; 4 17 e plante_renversee ; 5 12 o t5_caisse_optiques
        14 14 s table_cuisine ; 14-15 13 s chaise_metal ; 14-15 15 n chaise_metal ; 13 12 s tableau_blanc 1 ; 18 13 o t4_porte_cartes ; 13 17 e fontaine_eau ; 17 14 o photocopieur
        11 18 n extincteur_mural ; 7 18 n t4_sac_infirmier""".replace("chaise_metal", "d:chaise_metal"))
    for i, j in ((5, 5), (13, 5), (9, 2), (9, 8), (3, 14), (15, 14)):
        v.meuble(c - 9 + i, y2 + 4, c - 9 + j, "neon_plafonnier", "south")
    meubler(v, c, y3 + 1, c, """
        -2 -4 s console_radar ; 2 -4 s t5_poste_observation ; -4 -1 e radio_militaire ; -4 1 e t4_caisse_radio ; 3 3 n t5_projecteur_campagne ; 1 -2 n tabouret_bar ; 0 -2 n tabouret_bar""".replace("-2 -4 s console_radar", "-1 -4 s console_radar"))
    v.pose(c + 1, y3 + 3, c, "c:ampoule_fil")
    # ------------------------------------------------------------------ mât radio et paraboles sur le toit
    X, Z = c - 8, c - 2
    v.boite(X, y3 + 1, Z, X, y3 + 13, Z, "d:pylone_montagnes_russes")
    v.pose(X, y3 + 14, Z, "d:lampe_rouge_fixe[facing=south]") if False else v.pose(X, y3 + 14, Z, "lightning_rod[facing=up]")
    for yy, f, q in ((8, "south", (0, 1)), (11, "north", (0, -1)), (9, "west", (-1, 0))):
        v.pose(X + q[0], y3 + yy, Z + q[1], "d:antenne_parabolique[facing=%s]" % f)
    v.pose(c + 8, y3 + 1, c - 3, "d:antenne_parabolique[facing=east]"); v.pose(c + 3, y3 + 1, c - 8, "d:antenne_parabolique[facing=north]")
    v.pose(c - 3, y3 + 1, c + 8, "d:groupe_ventilation"); v.pose(c - 5, y3 + 1, c + 7, "d:groupe_ventilation")
    neige(v, 0, 0, 32, 38, y2 + 1, 0.5, 3, sauf=[(c - 5, c - 5, c + 5, c + 5)])
    neige(v, c - 5, c - 5, c + 5, c + 5, y3 + 2, 0.7, 3)
