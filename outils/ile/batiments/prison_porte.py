"""Prison : la porte principale. Deux tours de brique et de pierre, passage des véhicules en sas (deux portails), entrée des visiteurs, poste de garde, armurerie ;
à l'étage : salle de contrôle au-dessus du passage, repos, chef de poste, accès aux chemins de ronde. S'aligne sur les modules de mur (z 0 : grillage intérieur, z 8 à 12 : mur)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


@batiment("prison_porte", "militaire", (42, 27, 27), niveau=4, zones=("prison",), cave=4, unique=True, variantes=1,
          note="porte et sas des véhicules : deux tours, visiteurs et fouille à gauche, garde et armurerie à droite, contrôle à l'étage ; un camion a enfoncé le portail intérieur")
def prison_porte(v, alea, o):
    X0, X1, Z0, Z1, E = 1, 40, 3, 19, 6                                  # E : plancher de l'étage, au niveau des chemins de ronde
    v.boite(X0, -3, Z0, X1, 0, Z1, PIERRE)
    v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, 10, Z1 - 1)
    v.murs(X0, 1, Z0, X1, 2, Z1, PIERRE); v.murs(X0, 3, Z0, X1, 10, Z1, BRIQUE); v.murs(X0, E, Z0, X1, E, Z1, PIERRE)
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        v.boite(x, 1, z, x, 10, z, PIERRE)
    v.boite(X0 + 1, 11, Z0 + 1, X1 - 1, 11, Z1 - 1, LISSE); v.murs(X0, 11, Z0, X1, 11, Z1, PIERRE); v.murs(X0, 12, Z0, X1, 12, Z1, "stone_brick_slab[type=bottom]")
    # ------------------------------------------------------------------ rez (i = x - 1, j = z - 3)
    etage(v, X0, 0, Z0, [
        "                                        ",
        " .......+......+.......+.............. ",
        " .......+......+.......+.............. ",
        " .......+......+.......+.............. ",
        " .......D......+.......+.............. ",
        " .......+......+.......+.............. ",
        " .......+......+.......++++++D++++++D+ ",
        " .......+......+.......+.........+.... ",
        " +++++D+++D+++++.......+.........+.... ",
        " ..............+.......D.........+.... ",
        " ..............+.......+.........+.... ",
        " ..............+.......I.........+.... ",
        " ..............+.......I.........+.... ",
        " ..............+.......+.........D.... ",
        " ..............+.......+.........+.... ",
        " ..............+.......+.........+.... "], h=5, mur=HAUT, cloison=HAUT, sol=SOL, plafond=LISSE, porte="b:door_office",
          sols=[(16, 0, 22, 16, "d:beton_piste"), (33, 7, 37, 15, "d:beton_piste")], portes={(32, 13): ("d:porte_grille", "e"), (35, 6): ("b:metal_door", "s"), (28, 6): ("b:metal_door", "s"), (23, 9): ("b:metal_door", "o")})
    for a, b, c, d in ((2, 4, 8, 10), (10, 4, 15, 10), (2, 12, 15, 18), (25, 4, 38, 8), (25, 10, 33, 18), (35, 10, 38, 18)):
        peindre(v, a, 1, b, c, 5, d)
    for z in range(Z0, Z1 + 1):
        v.boite(16, 1, z, 16, 5, z, PIERRE if z in (Z0, Z1) or True else BET) if v.lire(16, 3, z) > 1 and "glass" not in v.nom_de(16, 3, z) and v.nom_de(16, 1, z).find("door") < 0 else None
        for y in range(1, 6):
            e = v.nom_de(24, y, z)
            if e.endswith(("mur_prison", "mur_prison_bas")):
                v.pose(24, y, z, PIERRE)
    # ------------------------------------------------------------------ passage : arc de pierre devant et derrière, portails
    for z in (Z0, Z1):
        v.vide(17, 1, z, 23, 5, z); v.boite(17, 0, z, 23, 0, z, "d:beton_piste")
        v.pose(17, 5, z, st("stone_brick_stairs", "o", "top")); v.pose(23, 5, z, st("stone_brick_stairs", "e", "top"))
        v.boite(16, 1, z, 16, 6, z, PIERRE); v.boite(24, 1, z, 24, 6, z, PIERRE); v.boite(16, 6, z, 24, 6, z, PIERRE)
    v.boite(17, 1, Z1 - 1, 19, 4, Z1 - 1, "d:tole_larmee"); v.boite(17, 5, Z1 - 1, 23, 5, Z1 - 1, BAR)           # portail extérieur : un vantail coulissé
    v.boite(17, 1, Z0 + 1, 17, 5, Z0 + 1, BAR); v.boite(22, 1, Z0 + 1, 23, 5, Z0 + 1, BAR); v.boite(18, 4, Z0 + 1, 21, 5, Z0 + 1, BAR)   # intérieur : enfoncé
    v.conteneur(19, 1, Z0 + 4, "vehicules_camionnette_verte", "north")
    v.pose(18, 1, 3, "d:gravats[taille=petit]"); v.pose(21, 1, 2, BAR) if False else None
    for x in range(16, 25):
        v.pose(x, 0, Z1 + 1, "d:marquage_jaune") if 17 <= x <= 23 else None
    v.entree(20, Z1 + 3, "south"); v.entree(20, 1, "north", 1, False)
    # portes des piétons
    v.vide(8, 1, Z1, 9, 2, Z1); v.porte(8, 1, Z1, "b:metal_door", "south", "right"); v.porte(9, 1, Z1, "b:metal_door", "south", "left"); v.boite(7, 3, Z1, 10, 3, Z1, PIERRE)
    v.vide(13, 1, Z0, 13, 2, Z0); v.porte(13, 1, Z0, "b:metal_door", "north"); v.vide(32, 1, Z0, 32, 2, Z0); v.porte(32, 1, Z0, "b:metal_door", "north")
    # ------------------------------------------------------------------ étage
    etage(v, X0, E, Z0, [
        "                                        ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............D...........+........... ",
        " .............+...........D........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... ",
        " .............+...........+........... "], h=4, mur=HAUT, cloison=HAUT, sol="d:linoleum_gris", plafond=LISSE, porte="b:door_office")
    for a, b in ((2, 14), (16, 26), (28, 38)):
        peindre(v, a, E + 1, 4, b, E + 4, 18)
    # escalier : de la salle de garde à l'étage, le long du mur nord
    for n in range(E):
        for z in (4, 5):
            v.vide(27 + n, n + 2, z, 27 + n, min(10, n + 4), z)
            v.pose(27 + n, n + 1, z, st("stone_brick_stairs", "e"))
            v.boite(27 + n, 1, z, 27 + n, n, z, PIERRE) if n else None
    for x in range(28, 33):
        garde(v, x, E + 1, 6, "n")
    v.vide(28, E, 4, 31, E, 5) if False else None
    # portes des chemins de ronde, à l'ouest et à l'est
    for x, f in ((X0, "west"), (X1, "east")):
        v.vide(x, E + 1, 10, x, E + 2, 10); v.porte(x, E + 1, 10, "b:metal_door", f, ouverte=True); v.boite(x, E + 3, 9, x, E + 3, 11, PIERRE)
        v.entree(x + (-1 if x == X0 else 1), 10, f, E + 1, False)
        q = 0 if x == X0 else 41
        v.boite(q, E, 8, q, E, 12, LISSE); v.pose(q, E + 1, 12, BET); garde(v, q, E + 1, 8, "n")
        v.boite(q, -3, 9, q, 1, 11, PIERRE); v.boite(q, 2, 9, q, E - 1, 11, BET)
    # ------------------------------------------------------------------ fenêtres : hautes et barreaudées au rez, larges à l'étage
    for x in (4, 12, 28, 32, 37):
        v.boite(x, 3, Z1, x + 1, 4, Z1, "iron_bars"); v.boite(x, 5, Z1, x + 1, 5, Z1, PIERRE); v.boite(x, 2, Z1, x + 1, 2, Z1, PIERRE)
    for x in (4, 9, 32, 36):
        v.boite(x, E + 2, Z1, x + 1, E + 3, Z1, "glass_pane"); v.boite(x, E + 4, Z1, x + 1, E + 4, Z1, PIERRE); v.boite(x, E + 1, Z1, x + 1, E + 1, Z1, PIERRE)
    for x in (4, 9, 35):
        v.boite(x, E + 2, Z0, x + 1, E + 3, Z0, "glass_pane"); v.boite(x, E + 4, Z0, x + 1, E + 4, Z0, PIERRE)
    for z in (Z0, Z1):
        v.boite(18, E + 2, z, 22, E + 3, z, "glass_pane"); v.boite(17, E + 4, z, 23, E + 4, z, PIERRE); v.boite(17, E + 1, z, 23, E + 1, z, PIERRE)
    for z in (6, 14):
        v.boite(X0, E + 2, z, X0, E + 3, z + 1, "glass_pane"); v.boite(X1, E + 2, z, X1, E + 3, z + 1, "glass_pane")
    # ------------------------------------------------------------------ deux tours en avancée de part et d'autre du passage, coiffées d'ardoise
    for a in (11, 24):
        b = a + 5
        v.boite(a, -3, Z1 + 1, b, 0, Z1 + 2, PIERRE)
        v.boite(a, 1, Z1 + 1, b, 2, Z1 + 2, PIERRE); v.boite(a, 3, Z1 + 1, b, 11, Z1 + 2, BRIQUE)
        for x in (a, b):
            v.boite(x, 1, Z1 + 2, x, 15, Z1 + 2, PIERRE)
        v.piece(a, 11, Z1 - 3, b, 16, Z1 + 2, mur=BRIQUE, sol=LISSE, plafond=LISSE)
        for x in (a, b):
            for z in (Z1 - 3, Z1 + 2):
                v.boite(x, 11, z, x, 16, z, PIERRE)
        v.boite(a + 2, 13, Z1 + 2, a + 3, 14, Z1 + 2, "glass_pane"); v.boite(a + 2, 7, Z1 + 2, a + 3, 9, Z1 + 2, 0); v.boite(a + 2, 7, Z1 + 1, a + 3, 9, Z1 + 1, "glass_pane"); v.vide(a + 2, 7, Z1, a + 3, 9, Z1)
        for z in (Z1, Z1 - 1):
            v.pose(a, 13, z, "glass_pane") ; v.pose(b, 13, z, "glass_pane"); v.pose(a, 14, z, "glass_pane"); v.pose(b, 14, z, "glass_pane")
        v.vide(a + 2, 12, Z1 - 3, a + 2, 13, Z1 - 3); v.porte(a + 2, 12, Z1 - 3, "b:metal_door", "north", ouverte=True)
        T, i = rect(a - 1, Z1 - 4, b + 1, Z1 + 3), 0
        while T:
            bT = {q for q in T if any((q[0] + p, q[1] + r) not in T for p, r in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
            arete(v, T, 17 + i, "deepslate_tile_stairs", "bottom", "deepslate_tiles")
            T, i = T - bT, i + 1
        v.conteneur(a + 1, 12, Z1 - 1, ("t4_caisses_munitions", "t4_caisse_munitions_bois")[a > 20], "east")
        v.pose(a + 4, 12, Z1 + 1, "d:projecteur[facing=south,pose=sol]")
    # accès au toit : échelle dans la salle de contrôle
    for y in range(E + 1, 12):
        v.pose(26, y, 4, "d:echelle_jaune[facing=west]")
    v.pose(26, 12, 4, "air")
    # ------------------------------------------------------------------ meubles
    meubler(v, X0, 1, Z0, """
        1 9 e comptoir_accueil ; 2 9 e t1_poubelle_metal ; 3 15 n d:siege_gare ; 5 15 n d:siege_gare ; 13 9 s casiers_ecole ; 14 9 s t3_casiers_ecole_ouverts ; 1 11 e tableau_liege 1 ; 12 15 n plante_morte ; 10 12 s papiers_au_sol ; 1 13 e t1_distributeur_snacks
        1 1 s table_cuisine ; 4 1 s t3_etagere_scelles ; 7 1 s t3_caisse_douane ; 1 6 e t3_sac_saisie ; 2 7 n d:chaise_metal ; 5 7 n t3_mallette_radar ; 4 4 s cartons_eventres
        9 1 s d:portique_lavage ; 14 1 s t3_boucliers ; 14 7 n telephone_mural 1 ; 10 7 n banc_eglise ; 14 4 o t3_herse_cloutee
        25 15 n t3_bureau_police ; 27 15 n t4_poste_radio ; 24 10 e casier_militaire ; 24 11 e t4_casier_militaire_ouvert ; 31 7 s t4_etagere_militaire ; 31 15 n fontaine_eau ; 28 8 s table_cuisine ; 28 9 n d:chaise_metal ; 29 7 s d:chaise_metal ; 31 11 o tableau_liege 1
        34 15 n t4_armoire_fusils_ouverte ; 35 15 n t3_armoire_fusils_ouverte ; 36 15 n t4_caisse_munitions_bois ; 37 13 o t4_etagere_militaire_penchee ; 37 8 o t4_gilets_pare_balles ; 34 7 s t4_caisse_grenades ; 34 12 s t4_caisses_militaires_renversees
        25 5 n t1_classeur_metal ; 36 1 s toilettes ; 37 1 s toilettes ; 37 3 o lavabo_colonne ; 34 5 n t1_chariot_menage""".replace("9 1 s d:portique_lavage ; ", "").replace("37 8 o t4_gilets_pare_balles ; ", "37 9 o t4_gilets_pare_balles ; "))
    meubler(v, X0, E + 1, Z0, """
        2 1 s d:lit_superpose ; 4 1 s d:lit_superpose ; 6 1 s d:lit_superpose ; 1 13 e canape_use ; 5 14 o table_basse ; 1 9 e t2_frigo ; 1 10 e cuisine_evier ; 1 8 e cuisine_meuble_bas ; 12 1 s casier_militaire ; 11 1 s t4_casier_militaire ; 12 15 n t4_sac_marin ; 9 13 n meuble_tele ; 10 1 s t3_casier_police
        17 15 n pupitre_commande ; 20 15 n pupitre_commande ; 22 15 n t4_poste_radio ; 18 1 s pupitre_commande_eteint ; 17 14 s chaise_bureau ; 20 13 s chaise_bureau_renversee ; 15 15 n t3_classeur_ouvert ; 15 8 e d:carte_murale_tactique 1 ; 19 8 s t4_table_tactique ; 25 15 n armoire_electrique_ouverte ; 21 10 s papiers_au_sol ; 15 1 s t4_caisse_radio
        33 15 n t4_bureau_militaire ; 33 13 s fauteuil_use ; 37 15 n t4_cantine_officier ; 29 15 n bibliotheque ; 30 15 n t3_classeur_metal ; 27 10 e canape_use ; 37 9 o t6_coffre_mural ; 37 5 o photocopieur ; 35 8 s plante_renversee""".replace("2 1 s d:lit_superpose ; 4 1 s d:lit_superpose ; 6 1 s d:lit_superpose", "2 2 s d:lit_superpose ; 4 2 s d:lit_superpose ; 6 2 s d:lit_superpose").replace("37 9 o t6_coffre_mural", "37 9 o t5_coffre_vehicule"))
    for x, z, y in ((8, 14, 5), (5, 7, 5), (13, 7, 5), (29, 13, 5), (35, 13, 5), (20, 11, 5), (31, 7, 5), (8, 11, E + 4), (20, 12, E + 4), (33, 12, E + 4)):
        if v.lire(x, y + 1, z) > 1 and v.lire(x, y, z) == 1:
            v.meuble(x, y, z, "neon_plafonnier" if (x + z) % 3 else "neon_decroche", "south")
    for x in (0, 41):                                                    # grillage de part et d'autre, jusqu'au bâtiment
        for z in range(0, 3):
            v.pose(x, 0, z, LISSE); v.boite(x, 1, z, x, 2, z, "d:grillage"); v.pose(x, 3, z, "d:grillage_haut")
    hors_circulation(v, 16, 5, Z0, 24, 5, Z1)
    eclairer(v, "d:neon_plafonnier", 6)
    # projecteurs sur le parapet
    for x in (3, 38):
        v.pose(x, 12, Z1, "d:projecteur[facing=south,pose=sol]")
