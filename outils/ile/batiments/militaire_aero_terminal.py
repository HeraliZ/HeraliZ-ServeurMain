"""Aérodrome : aérogare civile (hall, enregistrement, embarquement, bagages, douane, bar, bureaux à l'étage)."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, rampe, retirer, ventilation, coin, rail, lampes, abimer  # noqa: F401
from _degats import mur_ouvert, incendie, trou_toit

VUES = {"aero_terminal": [("Hall public", 40.5, 2.62, 21.3, 130, 2), ("Comptoirs d'enregistrement", 26.5, 2.62, 21.4, 120, 8), ("Salle d'embarquement", 43.5, 2.62, 10.8, 108, 5),
                          ("Mezzanine", 20.5, 7.62, 11.4, 250, 12), ("Bar", 47.5, 2.62, 13.6, 300, 8), ("Tri des bagages", 16.8, 2.62, 14.3, 120, 8)]}


@batiment("aero_terminal", "militaire", (66, 19, 32), niveau=3, zones=("aerodrome",), cave=3, unique=True,
          note="aérogare : hall vitré de 9 de haut, enregistrement, embarquement, bagages, douane, bar et cuisine, bureaux et mezzanine")
def aero_terminal(v, alea, o):
    M, P, S, B_ = CREPI, BETON, SOMBRE, BRIQUE_B
    # ---------------------------------------------------------------- hall central (x 18..45, z 6..22), 9 de haut
    fac = "#%%%#%%%#%%#{0}#%%#%%%#%%%#"
    h = [fac.format("^^^^"),
         "#..........................#",
         "#..sssss...........sssss...#",
         "#........p.................#",
         "#..sssss....a.b....sssss...#",
         "#d.........................#",
         "#+%%%%%+%%%#oooo#%%%+%%%%%+#",
         "<..........................#",
         "#c.C.......................#",
         "#c.C.......................#",
         "#c.C....ttt......ttt.......#",
         "#c.C....uuu......uuu.......#",
         "#c.C.......................#",
         "<..C....ttt......ttt.......#",
         "#.......uuu......uuu.......#",
         "#D..............K..........#",
         fac.format("vvvv")]
    leg = {"s": "d:siege_gare n", "a": "t1_valise_ouverte s", "b": "t2_valise s", "d": "t1_distributeur_snacks e", "c": "convoyeur s", "C": "comptoir_accueil e", "t": "d:siege_gare n", "u": "d:siege_gare s",
           "K": "t1_presentoir_journaux n", "D": "d:distributeur_billets n", "p": "plante_renversee n"}
    etage(v, 0, 9, h, leg, 18, 6, mur=M, cloison=P, sol="quartz_block", sols=[(19, 7, 44, 11, LINO), (29, 12, 34, 21, LINO)], vitre=VITRE, porte="spruce_door",
          portes={"^": "birch_door n", "v": "birch_door s", "<": "b:door_office w", ">": "b:door_office e"}, allege=0, hv=8, lum=None, passage=3)
    v.boite(19, 1, 12, 44, 4, 12, "air")                             # cloison vitrée basse, 4 de haut
    for x in range(19, 45):
        if x in (29, 34):
            v.boite(x, 1, 12, x, 4, 12, S)
        elif not 30 <= x <= 33:
            v.boite(x, 1, 12, x, 3, 12, VITRE)
            v.pose(x, 4, 12, S)
    v.boite(29, 4, 12, 34, 4, 12, S)
    v.boite(19, 5, 12, 44, 9, 12, "air")
    # portiques de contrôle et tapis
    v.boite(31, 1, 12, 31, 3, 12, "air")
    coin(v, 27, 1, 13, "convoyeur", "south")
    coin(v, 27, 1, 11, "convoyeur", "south")
    v.pose(27, 1, 12, "air")
    v.pose(27, 2, 12, VITRE)
    coin(v, 27, 1, 12, "convoyeur", "south")
    coin(v, 36, 1, 13, "t3_boucliers", "south")
    # mezzanine (y = 5) : au-dessus de l'embarquement, retour vers l'aile est ; escalier droit de 2 de large
    v.boite(19, 5, 7, 44, 5, 12, P)
    v.boite(19, 5, 7, 44, 5, 11, LINO)
    v.boite(40, 5, 13, 44, 5, 15, P)
    v.boite(41, 5, 12, 44, 5, 15, LINO)
    v.volee(41, 1, 20, "north", 5, "polished_deepslate_stairs", 2, sous=M, degager=4)
    rail(v, 19, 12, 39, 12, 6, "south")
    rail(v, 40, 13, 40, 15, 6, "west")
    rail(v, 43, 15, 44, 15, 6, "south")
    for x in (40, 43):                                               # limons et rampes
        for i in range(5):
            if i:
                v.boite(x, 1, 20 - i, x, i, 20 - i, M)
    rampe(v, 41, 1, 20, "north", 5, "west")
    rampe(v, 42, 1, 20, "north", 5, "east")
    v.vide(43, 1, 16, 43, 5, 18)
    # poteaux du hall
    for x in (26, 37):
        v.boite(x, 1, 12, x, 9, 12, P)
        v.boite(x, 1, 18, x, 9, 18, P)
    # mezzanine : salon d'attente avec vue sur la piste
    for x, z, n, f in ((21, 8, "canape_use", "north"), (28, 8, "canape_use", "north"), (24, 9, "d:table_bistrot", "north"), (25, 9, "t1_boites_pizza", "west"), (31, 9, "plante_pot", "north"), (35, 8, "t1_canape", "north"),
                       (38, 8, "t1_fauteuil", "north"), (39, 8, "t1_grand_cabas", "north"), (19, 11, "plante_morte", "east"), (44, 7, "t1_distributeur_snacks", "west")):
        coin(v, x, 6, z, n, f)
    # objets du hall
    for x, n in ((30, "d:panneau_departs"), (33, "d:horloge_gare")):
        v.pose(x, 4, 13, avec(n, facing="south"))
    for x, y, z, n, f in ((21, 2, 15, "ecran_controle", "west"), (21, 2, 18, "ecran_controle", "west"), (20, 1, 14, "chaise_bureau", "east"), (20, 1, 17, "chaise_bureau_renversee", "east"),
                          (23, 1, 15, "t2_valises_anciennes", "west"), (23, 1, 18, "t2_sacoche", "west"), (25, 1, 20, "t1_sac_a_main", "south"), (31, 1, 17, "t1_loot_civil_20", "south"), (38, 1, 21, "plante_pot", "north"),
                          (25, 1, 21, "plante_morte", "north"), (44, 1, 21, "t1_bac_recyclage", "north"), (33, 1, 10, "t1_poussette", "west"), (40, 1, 11, "t1_cartable", "south"), (21, 1, 11, "papiers_au_sol", "south"),
                          (28, 1, 15, "papiers_au_sol", "south")):
        coin(v, x, y, z, n, f)
    for x in (22, 31, 38):
        for z in (15, 19):
            v.boite(x, 7, z, x, 9, z, "chain")
            v.pose(x, 6, z, "d:lampe_suspendue[taille=grand]")
    lampes(v, 4, [(22, 9), (28, 9), (35, 9), (41, 9)], eteintes=(1, 3), cassees=(2,))
    # ---------------------------------------------------------------- aile ouest : bagages, douane, toilettes (h 4)
    a = ["#===#ooo#===###",
         "#V.k..........h",
         "#..............",
         "#cccccccccc...,",
         "#c........c...,",
         "#cbZ.yVzy.c...,",
         "#G,............",
         "#+++v++++++++++",
         "#K,..CH+L.W+l.p",
         "=......+L.W+l.p",
         "=.B,.q.+..W+l.p",
         "=..n.,.+...+..P",
         "#Q.R.i,+...+..P",
         "###==####=###=#"]
    legw = {"V": "t2_valise s", "W": "toilettes w", "h": "etagere_garage w", "c": "convoyeur s", "b": "t1_valise_ouverte s", "Z": "t2_sac_sport s", "z": "t1_tas_vetements s",
            "y": "t2_valise s", "k": "t1_chariot_menage s", "G": "t1_palette_cartons n",
            "K": "t3_bureau_police s", "C": "t3_caisse_douane s", "H": "t3_cage_scelles s", "i": "t3_etagere_scelles_penchee n", "Q": "t3_casier_police n", "R": "t3_casier_police n", "q": "t3_classeur_tombe n", "n": "chaise_bureau n", "B": "bureau_metal s",
            "L": "lavabo_colonne e; miroir_mural e 2", "l": "lavabo_colonne e; miroir_mural e 2", "p": "toilettes w", "P": "toilettes w"}
    etage(v, 0, 4, a, legw, 3, 8, mur=B_, cloison=M, sol="light_gray_concrete", sols=[(4, 16, 9, 20, "d:sol_prison"), (11, 16, 17, 20, "white_wool")], vitre=VITRE_G, lum=0.5,
          portes={">": "b:door_office e"}, bas=None, linteau=None)
    # portes des toilettes depuis le hall, douane depuis les bagages ; passage du tapis
    v.boite(18, 1, 11, 18, 2, 11, "air")
    v.boite(17, 1, 11, 17, 1, 11, "air")
    for x in (14, 15, 16, 17, 18):
        v.pose(x, 1, 11, "air")
        coin(v, x, 1, 11, "convoyeur", "west")
    for y in range(1, 3):
        v.pose(19, y, 11, "air")
    coin(v, 19, 1, 11, "convoyeur", "west")
    v.vide(17, 1, 13, 18, 2, 13)
    v.porte(18, 1, 13, "b:door_office", "west")
    v.vide(14, 1, 19, 14, 2, 19)
    v.porte(14, 1, 19, "b:door_office", "west", "right")
    v.porte(18, 1, 19, "b:door_office", "west")
    v.vide(17, 1, 19, 17, 2, 19)
    # ---------------------------------------------------------------- aile est : bar et cuisine (y = 0), bureaux (y = 5)
    e = ["##==###==##=^##",
         "rR..z+EQPQE.C,#",
         ".....+........=",
         "F....+..T,T,..=",
         ".....+........#",
         "S....+N.uU...D#",
         "+++v+++++oo++v+",
         "H.........bbbB#",
         "..........iii.#",
         "..t,...t,.....=",
         "..kk...kk.....=",
         "..............#",
         "J.t,...m...t,.#",
         "##%%%%#%%%%#%%#"]
    lege = {"r": "t2_frigo s", "R": "t2_congelateur_coffre s", "z": "t1_caisses_biere s", "F": "nourriture3_etagere_conserves e", "S": "nourriture3_loot_nourriture_1 e", "E": "nourriture2_cuisine_meuble_bas s; nourriture1_cuisine_meuble_haut s 2",
            "Q": "cuisine_evier s; cuisine_meuble_haut s 2", "P": "cuisine_plaques s; cuisine_hotte s 2", "C": "nourriture2_refrigerateur_ouvert s", "T": "d:table_metal s", "N": "poubelle_bureau s", "u": "t1_cuisiniere n",
            "U": "nourriture2_cuisine_meuble_bas n", "D": "cuisine_meuble_bas w", "H": "t1_frigo_boissons s", "b": "comptoir_accueil s", "B": "t2_caisse_bouteilles s", "i": "tabouret_bar n", "t": "table_cuisine s",
            "k": "chaise_bois n", "J": "t1_distributeur_snacks e", "m": "table_renversee s"}
    etage(v, 0, 4, e, lege, 46, 8, mur=B_, cloison=M, sol="white_wool", sols=[(46, 15, 59, 20, "spruce_planks")], vitre=VITRE, lum=0.5, porte="b:door_office", allege=1, hv=2,
          portes={"^": "spruce_door n"})
    for x in (48, 49, 50, 51, 53, 54, 55, 56, 58, 59):
        v.boite(x, 1, 21, x, 3, 21, VITRE)
    u = ["##==#==##==#==#",
         "K..F+G,.g+A,A,#",
         ".B,.+....+....=",
         "..n.+.T,.+a..Y=",
         "D..d+..c.+A,..#",
         "+v++++v+++++v+#",
         "..............=",
         "..............=",
         "++++++v+++v+++#",
         "tC,C,...+H.B,h#",
         ".x.x...L+..n..=",
         ".C,C,..l+.....=",
         "p......p+I,I,.#",
         "##==#===##===##"]
    legu = {"K": "classeur_metal s", "F": "bibliotheque s", "B": "t2_bureau_travail s", "n": "chaise_bureau n", "D": "poubelle_bureau e", "d": "poubelle_bureau w", "G": "cuisine_meuble_bas s; cuisine_meuble_haut s 2",
            "g": "fontaine_eau s", "T": "table_cuisine s", "c": "chaise_bois n", "A": "t2_etagere_archives s", "a": "t2_cartons_eventres s", "Y": "cartons_archives w", "t": "tableau_blanc s 2", "C": "table_cuisine s",
            "x": "chaise_bureau n", "L": "cuisine_meuble_bas w", "l": "photocopieur w", "p": "plante_morte n", "H": "t2_classeur_metal s", "h": "classeur_metal s", "o": "t1_bureau_ecolier w", "I": "t2_etagere_archives_penchee n"}
    etage(v, 5, 3, u, legu, 46, 8, mur=B_, cloison=M, sol="d:sol_prison", vitre=VITRE_G, lum=0.5, plafond=P)
    v.vide(45, 6, 14, 45, 8, 15)                                     # liaison mezzanine
    v.boite(45, 5, 14, 45, 5, 15, "d:sol_prison")
    # passage hall -> bar
    v.vide(45, 1, 16, 45, 3, 18)
    v.boite(45, 0, 16, 45, 0, 18, "spruce_planks")
    # ---------------------------------------------------------------- dehors
    for x0, z0, x1, z1 in ((3, 8, 18, 21), (18, 6, 45, 22), (45, 8, 60, 21)):
        v.murs(x0, -3, z0, x1, -1, z1, S)
    # ailerons de béton sur les deux façades du hall
    for x in (18, 22, 26, 29, 34, 37, 41, 45):
        for z in (5, 23):
            v.boite(x, -3, z, x, 9, z, P)
    for x in range(18, 46):                                          # linteau ; imposte vitrée au-dessus des portes
        for z in (6, 22):
            v.pose(x, 9, z, P)
            if 30 <= x <= 33:
                v.pose(x, 3, z, S)
                v.boite(x, 4, z, x, 8, z, VITRE)
    # grand toit débordant
    for x in range(15, 49):
        for z in range(3, 26):
            bord = x in (15, 48) or z in (3, 25)
            v.pose(x, 10, z, S if bord else P)
            v.pose(x, 11, z, S if bord else "gravel")
    for x in (25, 32):
        for a_, b_ in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1), (3, 0), (3, 1)):
            v.pose(x + a_, 10, 15 + b_, "d:verriere")
            v.pose(x + a_, 11, 15 + b_, "air")
    ventilation(v, 20, 12, 9)
    ventilation(v, 23, 12, 9)
    ventilation(v, 40, 12, 18)
    v.pose(44, 12, 6, "d:antenne_parabolique[facing=south]")
    # auvent de l'entrée
    v.boite(26, 5, 23, 37, 5, 28, P)
    v.murs(26, 6, 24, 37, 6, 28, S)
    v.boite(27, 6, 24, 36, 6, 27, "gravel")
    v.boite(26, 5, 24, 37, 5, 28, P)
    for x in (27, 36):
        v.boite(x, 0, 27, x, 4, 27, P)
    v.boite(18, 0, 23, 45, 0, 28, LINO)
    v.pose(31, 8, 23, "d:horloge_gare[facing=south]")
    lampes(v, 4, [(30, 25), (33, 25)], eteintes=(1,))
    for x in (20, 21, 42, 43):
        coin(v, x, 1, 24, "d:banc_parc", "south")
    coin(v, 24, 1, 24, "t1_corbeille_rue", "south")
    coin(v, 39, 1, 24, "t1_bac_roulant", "south")
    coin(v, 29, 1, 26, "t1_grand_cabas", "south")
    # ailes : bandeaux, terrasses
    for x0, x1, y in ((3, 17, 5), (46, 60, 9)):
        v.boite(x0, y, 8, x1, y, 21, P)
        v.boite(x0 - 1 if x0 == 3 else x0, y, 7, x1 + 1 if x1 == 60 else x1, y, 7, P)
        v.boite(x0 - 1 if x0 == 3 else x0, y, 22, x1 + 1 if x1 == 60 else x1, y, 22, P)
        xx = x0 - 1 if x0 == 3 else x1 + 1
        v.boite(xx, y, 7, xx, y, 22, P)
        v.murs(x0, y + 1, 8, x1, y + 1, 21, S)
        v.boite(x0 + 1 if x0 == 3 else x0, y + 1, 9, x1 - 1 if x1 == 60 else x1, y + 1, 20, "gravel")
    for z in (7, 22):                                                # bandeau entre les deux niveaux de l'aile est
        v.boite(46, 5, z, 61, 5, z, P)
    v.boite(61, 5, 7, 61, 5, 22, P)
    ventilation(v, 7, 7, 11)
    ventilation(v, 53, 11, 11)
    ventilation(v, 56, 11, 11)
    v.boite(12, 6, 15, 14, 6, 17, "d:verriere")
    # bagages : le tas de valises oubliées est la pièce « signature » (étagères de consigne, une penchée, une tombée)
    retirer(v, (6, 1, 9), (4, 1, 9), (9, 1, 13), (11, 1, 13), (46, 1, 13), (47, 1, 9), (50, 1, 9), (54, 1, 13), (59, 1, 15), (24, 1, 24), (39, 1, 24), (44, 1, 21), (25, 6, 9), (39, 6, 8), (19, 1, 11), (40, 1, 11), (58, 6, 9))
    for x, z, n, f in ((4, 9, "t2_etagere_vetements", "south"), (9, 14, "t2_etagere_vetements_penchee", "north"), (12, 14, "etagere_vetements", "north"), (13, 9, "t2_etagere_vetements_tombee", "south")):
        coin(v, x, 1, z, n, f)
    # soubassement
    for x0, z0, x1, z1 in ((3, 8, 17, 8), (3, 8, 3, 21), (3, 21, 17, 21), (46, 8, 60, 8), (60, 8, 60, 21), (46, 21, 60, 21)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in (0,):
                    v.pose(x, y, z, S)
    # quai à bagages côté piste
    v.boite(6, 0, 4, 12, 0, 7, "d:beton_piste")
    v.boite(6, 5, 5, 12, 5, 7, P)
    for x in (6, 12):
        v.boite(x, 1, 5, x, 4, 5, P)
    v.boite(18, 0, 3, 45, 0, 5, "d:beton_piste")
    v.boite(8, 4, 8, 10, 4, 8, "d:conteneur_paroi_gris[facing=north]")
    coin(v, 13, 1, 5, "tracteur_portuaire", "west")
    v.boite(13, 0, 5, 14, 0, 6, "d:beton_piste")
    coin(v, 7, 1, 6, "t1_palette_cartons", "north")
    v.usure(3, 1, 8, 60, 8, 21, "white_terracotta", "lime_concrete", 0.05)
    v.usure(18, 0, 5, 45, 9, 23, "d:beton_banche", "d:beton_piste", 0.05)
    v.entree(31, 23, "south")
    v.entree(31, 5, "north", principale=False)
    v.entree(8, 7, "north", principale=False)
    v.entree(58, 7, "north", principale=False)

    def d1():                                                        # obus sur l'aile est : mur arraché à l'étage, salle de réunion brûlée
        mur_ouvert(v, 53, 6, 21, "south", largeur=5, hauteur=3)
        incendie(v, 47, 5, 17, 59, 8, 21, 0.45)

    def d2():                                                        # toit crevé au-dessus de la douane
        trou_toit(v, 8, 17, rayon=2, matiere=BETON)
    abimer(v, o, d1, d2)
