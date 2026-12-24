"""Prison : l'administration, deux étages d'enduit gris sous un toit d'ardoise. Accueil, greffe, surveillance aux écrans, grande salle d'archives (étagères tombées), parloirs ;
à l'étage : directeur, secrétariat, réunion, et la réserve des scellés derrière sa porte à carte VERTE."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from _salles import porte_a_carte, salle  # noqa: E402
from registre import batiment  # noqa: E402

MUR = "d:enduit_gris"


@batiment("prison_administration", "militaire", (43, 24, 29), niveau=4, zones=("prison",), cave=4, unique=True, variantes=1,
          note="administration : accueil, greffe, écrans, archives effondrées, parloirs ; à l'étage directeur, réunion et réserve des scellés (carte verte)")
def prison_administration(v, alea, o):
    X0, X1, Z0, Z1, E = 2, 40, 4, 22, 5
    v.boite(X0, -3, Z0, X1, 0, Z1, PIERRE)
    v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, 9, Z1 - 1)
    v.murs(X0, 1, Z0, X1, 1, Z1, PIERRE); v.murs(X0, 2, Z0, X1, 9, Z1, MUR); v.murs(X0, E, Z0, X1, E, Z1, PIERRE)
    for x in (X0, 15, 27, X1):
        for z in (Z0, Z1):
            v.boite(x, 1, z, x, 9, z, PIERRE)
    v.murs(X0 - 1, 10, Z0 - 1, X1 + 1, 10, Z1 + 1, PIERRE); v.boite(X0, 10, Z0, X1, 10, Z1, LISSE)
    # toit d'ardoise en croupe, deux lucarnes, cheminées
    T, i = rect(X0 - 1, Z0 - 1, X1 + 1, Z1 + 1), 0
    while T:
        bT = {q for q in T if any((q[0] + p, q[1] + r) not in T for p, r in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        colonne(v, bT, 11 + i // 2, 11 + i // 2, "deepslate_tile_slab[type=%s]" % ("bottom" if i % 2 == 0 else "top"))
        for q in T - bT:
            if i % 2 == 0 and v.lire(q[0], 11 + i // 2, q[1]) == 0:
                v.pose(q[0], 11 + i // 2, q[1], "air")
        T, i = T - bT, i + 1
    for x in (8, 34):
        v.boite(x, 11, 9, x + 1, 17, 9, "gray_terracotta"); v.boite(x, 18, 9, x + 1, 18, 9, "stone_brick_slab[type=bottom]")
    # ------------------------------------------------------------------ rez (i = x - 2, j = z - 4)
    etage(v, X0, 0, Z0, [
        "",
        " ..........+............+............ ",
        " ..........+............+............ ",
        " ..........+............+............ ",
        " ..........+............+............ ",
        " ..........+............+............ ",
        " ..........+............+............ ",
        " +++++D+++++++++DD+++++++++++D++++++ ".ljust(38),
        " .................................... ",
        " .................................... ",
        " ++++D+++++++++.........++++++D++++++ ",
        " ........+....+.........+............ ",
        " ........+....+.........+............ ",
        " ........D....+.........+............ ",
        " ........+....+.........+............ ",
        " ........+....D.........+............ ",
        " ........+....+.........+............ ",
        " ........+....+.........+............ "], h=4, mur=MUR, cloison=HAUT, sol="d:linoleum_gris", plafond="d:plafond_dalles", porte="b:door_office",
          sols=[(12, 1, 23, 6, SOL), (15, 10, 23, 17, "d:carrelage_damier"), (1, 11, 8, 17, "d:sol_technique")])
    v.boite(X0 + 36, 0, Z0 + 7, X0 + 37, 4, Z0 + 7, HAUT)
    v.boite(X0 + 1, E, Z0 + 1, X1 - 1, E, Z1 - 1, "d:parquet_sombre")
    # ------------------------------------------------------------------ étage
    etage(v, X0, E, Z0, [
        "",
        " ................+.................. ",
        " ................+.................. ",
        " ................+.................. ",
        " ................+.................. ",
        " ................+.................. ",
        " ................+.................. ",
        " +++++++++++++++++++++D++++++++D++++ ",
        " .................................... ",
        " .................................... ",
        " +++++D+++++++++vvvv....+++++D+++++++ ",
        " ............+..vvvv....+............ ",
        " ............+..vvvv....+............ ",
        " ............+..vvvv....+............ ",
        " ............+..........+............ ",
        " ............D..........+............ ",
        " ............+..........+............ ",
        " ............+..........+............ "], h=4, mur=MUR, cloison="d:lambris_blanc", sol="d:parquet_sombre", plafond=LISSE, porte="d:porte_motel",
          sols=[(1, 1, 16, 6, SOL), (18, 1, 36, 6, "d:moquette_grise"), (1, 11, 12, 17, "d:moquette_rouge")])
    v.boite(X0 + 36, E + 1, Z0 + 1, X0 + 36, E + 4, Z0 + 6, "air"); v.boite(X0 + 36, E + 1, Z0 + 7, X0 + 36, E + 4, Z0 + 7, "d:lambris_blanc")
    for a, b, c, d in ((3, 5, 12, 10), (14, 5, 25, 10), (27, 5, 39, 10), (3, 12, 39, 13), (3, 15, 10, 21), (12, 15, 15, 21), (27, 15, 39, 21), (17, 14, 25, 21)):
        peindre(v, a, 1, b, c, 4, d)
    # la réserve des scellés : murs de béton derrière les cloisons, porte à carte verte sur le couloir
    v.murs(3, E + 1, 5, 19, E + 4, 11, BET)
    v.murs(X0, E + 1, Z0, 19, E + 4, 11, 0) if False else None
    v.boite(3, E + 1, 5, 3, E + 4, 10, BET); v.boite(3, E + 1, 5, 18, E + 4, 5, BET); v.vide(4, E + 1, 6, 18, E + 4, 10)
    v.boite(19, E + 1, 5, 19, E + 4, 11, BET); v.boite(3, E + 1, 11, 19, E + 4, 11, BET)
    porte_a_carte(v, 10, E + 1, 11, "cargo_door", "south")
    # escalier : deux volées de deux, dans le hall
    for n in range(E):
        for x in (17, 18, 19, 20):
            pass
    for n in range(E):
        for z in (18, 19):
            pass
    for n in range(E):
        for x in (17, 18):
            v.vide(x, 1 + n + 1, 19 - n, x, min(9, 1 + n + 3), 19 - n)
            v.pose(x, 1 + n, 19 - n, st("stone_brick_stairs", "n"))
            v.boite(x, 1, 19 - n, x, n, 19 - n, PIERRE) if n else None
    for x in (19, 20):
        v.boite(x, E, 14, x, E, 17, "d:parquet_sombre")
    for z in range(14, 19):
        v.pose(19, E + 1, z, "spruce_fence")
        v.vide(17, E, z, 18, E, z) if v.lire(17, E, z) > 1 and "stairs" not in v.nom_de(17, E, z) and z > 15 else None
    v.boite(17, E, 13, 20, E, 13, "d:parquet_sombre")
    for z in (18,):
        v.pose(17, E + 1, 19, "spruce_fence"); v.pose(18, E + 1, 19, "spruce_fence")
    # ------------------------------------------------------------------ façade : perron, porche, fenêtres encadrées
    v.boite(18, 0, 23, 24, 0, 26, LISSE); v.boite(18, 0, 27, 24, 0, 27, "smooth_stone")
    v.vide(20, 1, Z1, 22, 3, Z1); v.pose(20, 3, Z1, "glass_pane"); v.pose(21, 3, Z1, "glass_pane"); v.pose(22, 3, Z1, "glass_pane")
    v.pose(22, 1, Z1, "glass_pane"); v.pose(22, 2, Z1, "glass_pane")
    v.porte(20, 1, Z1, "dark_oak_door", "south", "right"); v.porte(21, 1, Z1, "dark_oak_door", "south", "left", True)
    v.boite(19, 1, Z1, 19, 4, Z1, PIERRE); v.boite(23, 1, Z1, 23, 4, Z1, PIERRE); v.boite(19, 4, Z1, 23, 4, Z1, PIERRE)
    for x in (18, 24):
        v.boite(x, 1, 26, x, 4, 26, "stone_brick_wall")
    v.boite(17, 5, 23, 25, 5, 27, LISSE); v.murs(17, 6, 23, 25, 6, 27, "stone_brick_wall"); v.boite(18, 6, 23, 24, 6, 23, 0)
    v.vide(21, E + 1, Z1, 21, E + 2, Z1); v.porte(21, E + 1, Z1, "birch_door", "south")
    v.entree(21, 28, "south")
    v.porte(X1, 1, 13, "b:metal_door", "east"); v.entree(X1 + 1, 13, "east", principale=False)
    v.porte(X0, 1, 12, "b:metal_door", "west"); v.entree(X0 - 1, 12, "west", principale=False)

    for x in (X0, 15, 27, X1):                                           # pilastres de pierre sur la façade et derrière
        for z in (Z0 - 1, Z1 + 1):
            v.boite(x, -3, z, x, 9, z, PIERRE)

    def fen(x, y, z, l=2):                                               # fenêtres nues dans l'enduit : pas d'encadrement, la façade reste calme
        v.boite(x, y, z, x + l - 1, y + 1, z, "glass_pane")
    for x in (5, 10, 30, 35):
        for y in (2, E + 2):
            fen(x, y, Z1)
            if not (y > 5 and x < 20) or True:
                fen(x, y, Z0) if not (y > 5 and x < 19) else v.boite(x, y + 1, Z0, x + 1, y + 1, Z0, "iron_bars")
    for x in (18, 23):
        fen(x, E + 2, Z1) if x == 23 else None
        fen(x, 2, Z0)
    for z in (7, 16):
        for x in (X0, X1):
            for y in (2, E + 2):
                if x == X0 and y > 5 and z == 7:
                    continue
                v.boite(x, y, z, x, y + 1, z + 1, "glass_pane")
    # ------------------------------------------------------------------ meubles du rez
    meubler(v, X0, 1, Z0, """
        1 1 s etagere_archives ; 3 1 s t4_etagere_archives ; 5 1 s etagere_archives_penchee ; 8 1 s t3_etagere_archives ; 1 3 s etagere_archives ; 3 3 s t3_etagere_archives_penchee ; 7 4 s t4_etagere_archives_tombee ; 1 5 n t3_classeur_ouvert ; 2 5 n classeur_metal ; 5 3 s cartons_eventres ; 9 5 s cartons_archives ; 6 5 s papiers_au_sol ; 4 5 s papiers_au_sol ; 10 3 o t4_cartons_archives
        12 1 s table_cuisine ; 12 2 n d:chaise_metal ; 16 1 s table_cuisine ; 16 2 n d:chaise_metal ; 20 1 s table_cuisine ; 20 2 n d:chaise_metal ; 14 1 . =iron_bars ; 14 2 . =iron_bars ; 18 1 . =iron_bars ; 18 2 . =iron_bars ; 14 1 . =iron_bars 1 ; 14 2 . =iron_bars 1 ; 18 1 . =iron_bars 1 ; 18 2 . =iron_bars 1 ; 23 1 o telephone_mural 1 ; 23 5 n t3_sac_saisie ; 13 6 n banc_eglise
        25 1 s t3_bureau_travail ; 28 1 s t4_bureau_travail ; 32 1 s bureau_renverse ; 25 2 n chaise_bureau ; 28 2 n chaise_bureau_renversee ; 36 1 o photocopieur ; 36 3 o t3_classeur_metal ; 36 4 o classeur_ouvert ; 25 6 n plante_morte ; 31 3 s papiers_au_sol ; 34 6 n t3_etagere_scelles
        1 8 e d:radiateur_mural ; 12 9 n fontaine_eau ; 26 8 s d:extincteur_mural ; 34 9 n banc_eglise
        1 11 e baie_serveurs ; 1 12 e t4_baie_serveurs_ouverte ; 1 13 e baie_serveurs_eteinte ; 1 15 e t4_pupitre_commande ; 2 15 o chaise_bureau ; 6 17 n pupitre_commande ; 3 17 n pupitre_commande_eteint ; 5 16 s chaise_bureau_renversee ; 5 11 s ecran_mural 1 ; 7 11 s ecran_mural_casse 1 ; 3 13 s cables_au_sol ; 8 17 n t4_poste_radio
        10 11 s toilettes ; 12 11 s toilettes ; 10 17 n lavabo_colonne ; 10 17 n miroir_mural 1 ; 12 17 n t1_chariot_menage
        22 11 s d:siege_gare ; 22 16 o comptoir_accueil ; 22 15 o comptoir_accueil ; 22 14 o comptoir_accueil ; 23 12 o tableau_liege 1 ; 21 17 n plante_renversee
        25 11 s casiers_ecole ; 26 11 s t3_casiers_ecole_ouverts ; 27 11 s casiers_ecole ; 34 17 n table_cuisine ; 33 16 s chaise_bois ; 36 12 o t1_distributeur_snacks ; 36 14 o t2_frigo ; 26 17 n canape_use ; 28 15 s table_basse ; 31 17 n meuble_tele ; 36 17 n t3_sac_police""".replace("12 1 s table_cuisine ; 12 2 n d:chaise_metal ; 16 1 s table_cuisine ; 16 2 n d:chaise_metal ; 20 1 s table_cuisine ; 20 2 n d:chaise_metal", "12 2 s table_cuisine ; 12 3 n d:chaise_metal ; 16 2 s table_cuisine ; 16 3 n d:chaise_metal ; 20 2 s table_cuisine ; 20 3 n d:chaise_metal ; 13 1 s d:chaise_metal ; 17 1 s d:chaise_metal ; 21 1 s d:chaise_metal"))
    # ------------------------------------------------------------------ meubles de l'étage
    meubler(v, X0, E + 1, Z0, """
        18 1 s t4_bureau_travail ; 21 1 s bureau_travail ; 18 2 n chaise_bureau ; 25 1 s t3_classeur_ouvert ; 26 1 s classeur_metal ; 27 1 s classeur_metal ; 30 1 s t4_bureau_metal ; 36 1 o t1_mini_frigo ; 36 4 o photocopieur ; 24 5 n cartons_archives ; 33 6 n bibliotheque ; 34 6 n bibliotheque ; 28 4 s papiers_au_sol
        9 14 e t4_bureau_militaire ; 8 14 e fauteuil_use ; 1 17 n bibliotheque ; 2 17 n t3_bibliotheque ; 4 17 n canape_use ; 7 16 s tapis_salon ; 12 17 n t5_coffre_vehicule ; 1 11 e t4_cantine_officier ; 12 12 o lampadaire_salon ; 1 14 e plante_morte
        28 13 s table_cuisine ; 30 13 s table_cuisine ; 28-31 12 s d:chaise_metal ; 28 14 n d:chaise_metal ; 30-31 14 n d:chaise_metal ; 26 17 n tableau_blanc 1 ; 36 12 o ecran_mural_casse 1 ; 36 17 n t4_porte_cartes ; 25 11 s t3_etagere_archives ; 34 17 n plante_renversee ; 33 15 s papiers_au_sol
        1 9 e fontaine_eau ; 35 9 n t3_extincteur_chariot ; 22 17 n t4_sac_a_dos""".replace("7 16 s tapis_salon ; ", ""))
    # réserve des scellés
    meubler(v, X0, E + 1, Z0, """
        2 2 s t4_etagere_scelles ; 4 2 s t4_etagere_scelles ; 6 2 s t3_etagere_scelles_penchee ; 9 2 s t4_etagere_militaire ; 12 2 s t4_armoire_fusils_ouverte ; 14 2 s t5_armoire_armes ; 15 2 s t3_cage_scelles
        2 5 e t4_caisses_munitions ; 16 4 o t5_caisse_optiques ; 16 6 o t4_caisse_grenades ; 12 5 s t3_caisse_preuves ; 13 5 s cartons_eventres ; 5 5 s papiers_au_sol""")
    salle(v, "Réserve des scellés", (4, E + 1, 6, 18, E + 4, 10))
    for x, z, y in ((7, 7, 4), (19, 7, 4), (33, 7, 4), (10, 12, 4), (30, 12, 4), (6, 18, 4), (21, 18, 4), (33, 18, 4), (10, 8, 9), (28, 7, 9), (12, 12, 9), (31, 12, 9), (8, 18, 9), (33, 18, 9)):
        if v.lire(x, y + 1, z) > 1 and v.lire(x, y, z) == 1:
            v.meuble(x, y, z, ("neon_plafonnier", "neon_plafonnier", "neon_decroche", "neon_plafonnier_eteint")[(x + z * 3) % 4], "south")
    hors_circulation(v, X0, 10, Z0, X1, 18, Z1)
    eclairer(v, "d:neon_plafonnier", 7, (4, E + 1, 6, 18, E + 4, 10))      # réserve des scellés : bien lisible
    eclairer(v, "d:neon_plafonnier", 6)
