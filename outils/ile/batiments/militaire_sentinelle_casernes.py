"""Base Sentinelle : deux baraquements différents (pavillon à porche sur couloir ; bloc à coursives), réfectoire au toit crevé, infirmerie."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, colle, etage, parement, coin, ventilation, rampe, garde_corps, abimer, socle  # noqa: F401

VUES = {"sentinelle_baraquement_pavillon": [("Hall", 18.4, 2.62, 15.4, 150, 6), ("Chambrée", 4.6, 2.62, 7.4, 230, 8), ("Couloir", 3.6, 2.62, 10.0, 272, 4), ("Vestiaire", 21.6, 2.62, 7.4, 225, 8), ("Douches", 30.6, 2.62, 7.4, 225, 8), ("Buanderie", 33.4, 2.62, 13.0, 70, 8)],
        "sentinelle_baraquement_coursives": [("Coursive", 5.0, 7.62, 18.2, 275, 6), ("Chambre", 8.6, 2.62, 11.6, 150, 10), ("Salle de repos", 26.4, 2.62, 11.5, 125, 8), ("Sanitaires", 41.4, 7.62, 11.5, 130, 8), ("Cour", 2.5, 1.62, 25.0, 215, 0)],
        "sentinelle_refectoire": [("Grande salle", 4.6, 2.62, 21.4, 225, 4), ("Sous le toit crevé", 20.5, 2.62, 20.5, 300, 0), ("Cuisine", 26.6, 2.62, 8.4, 128, 8), ("Réserve", 34.4, 2.62, 8.4, 128, 8)],
        "sentinelle_infirmerie": [("Accueil", 18.4, 2.62, 18.4, 145, 6), ("Salle de soins", 4.6, 2.62, 8.4, 230, 8), ("Bloc opératoire", 14.6, 2.62, 8.4, 230, 8), ("Pharmacie", 28.4, 2.62, 8.4, 120, 6), ("Lits", 4.6, 2.62, 18.4, 225, 8)]}


@batiment("sentinelle_baraquement_pavillon", "militaire", (46, 15, 24), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=3, variantes=2,
          note="baraquement de plain-pied à toit de tôle et porche : quatre chambrées, vestiaire, douches, buanderie, magasin d'habillement, bureau de semaine")
def sentinelle_baraquement_pavillon(v, alea, o):
    (M, MU, AP), P, I = teinte(o), BETON, CREPI
    # 42 x 14, murs x 2..43, z 3..16
    n1 = ["###==###==##", "#B..B.B..B..", "#,..,.,..,..", "#...........", "#C.T,.x..V.V", "#++++++v++++"]
    n2 = ["+##=###=##", "+V.V.V.VV.", "+.........", "+.PPPP..A.", "+C.......Q", "+++++v++++"]
    n3 = ["+##==##==##", "+d.d.d.w.w.", "+..........", "+..........", "+LL.L...l.l", "+++++v+++++"]
    n4 = ["+##==####", "+B..B..B#", "+,..,..,#", "+...r...#", "+V...T,c#", "+++v+++##"]
    nord = colle(n1, n2, n3, n4)
    s1 = ["#++++++v++++", "#V.VV.....C.", "#....x......", "#B..B.B..B..", "#,..,.,..,..", "###==###==##"]
    s2 = ["+oooo+v+++", "+t...+.S.K", "+....+....", "+....+.N,.", "+p...+..n.", "+#11%##==#"]
    s3 = ["+++++v+++++", "+m.m...mE,.", "+..........", "+T,.a...F,.", "+.........y", "+##==##==##"]
    s4 = ["+++v+++##", "+V..V.xV#", "+.......#", "+B..B..B#", "+,..,..,#", "+##==####"]
    sud = colle(s1, s2, s3, s4)
    cou = ["<" + "." * 40 + ">", "#" + "." * 40 + "#"]
    leg = {"B": "lit_superpose s", "C": "t4_casier_militaire n", "V": "casier_militaire n", "T": "table_cuisine s", "x": "chaise_bois_renversee s", "r": "t4_cantine_ouverte s", "c": "t4_casier_militaire_ouvert n",
           "P": "d:banc_parc s", "A": "t4_casier_militaire_tombe s", "Q": "t4_portant_brelages n", "d": "douche s", "w": "toilettes s", "L": "lavabo_colonne n; miroir_mural n 2", "l": "lavabo_colonne n"}
    leg["Q"] = "t4_sac_marin w"
    nord[1] = nord[1].replace("V.V.V.VV.", "U.U.G.UU.")
    leg.update({"U": "casier_militaire s", "G": "t4_casier_militaire s"})
    etage(v, 0, 3, nord + cou, leg, 2, 3, mur=M, cloison=I, sol="d:linoleum_vert", vitre=VITRE_G, porte="b:door_office", bas="d:beton_peint_vert", portes={"<": "d:porte_douane w", ">": "d:porte_douane e"},
          sols=[(25, 4, 34, 7, "d:carrelage_vert")], lum=0.6, plafond=P)
    leg = {"V": "casier_militaire s", "C": "t4_casier_militaire s", "x": "t4_paquetage s", "B": "lit_superpose n", "t": "tableau_liege s 2", "p": "plante_morte n", "S": "t4_classeur_metal s", "K": "t4_armoire_fusils_ouverte s",
           "N": "t4_bureau_militaire s", "n": "chaise_bureau n", "m": "machine_a_laver s", "E": "t3_etagere_vetements s", "T": "table_cuisine s", "a": "t1_panier_linge s", "F": "t3_etagere_vetements_penchee n",
           "y": "t1_tas_vetements n"}
    etage(v, 0, 3, sud, leg, 2, 11, mur=M, cloison=I, sol="d:linoleum_vert", vitre=VITRE_G, porte="b:door_office", bas="d:beton_peint_vert", portes={"1": "birch_door s"}, sols=[(25, 12, 34, 15, "d:carrelage_vert"), (15, 12, 18, 15, LINO)],
          lum=0.6, plafond=P)
    parement(v, 1, 2, 44, 17, 0, 4, M, appui=AP, base=P, hbase=1)
    v.murs(1, -3, 2, 44, -1, 17, P)
    v.murs(2, -3, 3, 43, -1, 16, P)
    v.vide(1, 1, 9, 1, 2, 9)
    # toit à deux pentes en tôle grise, débord de 2, pignons ajourés
    v.boite(1, 4, 2, 44, 4, 17, P)
    v.toit_pentes(1, 2, 44, 17, 5, "d:tole_grise_escalier", axe="x", pignon=M, debord=2, faitage="d:tole_grise", pente=0.5)
    v.a[v.cave + 5:][v.a[v.cave + 5:] == 1] = 0                      # comble perdu : pas une pièce
    for x in (1, 44):
        v.boite(x, 7, 8, x, 7, 11, "iron_bars")
    for x in (9, 22, 36):
        v.boite(x, 9, 9, x, 10, 10, "d:tole_grise")
        v.boite(x - 1, 11, 8, x + 1, 11, 11, "d:tole_grise_dalle[type=bottom]")
    # porche sur poteaux le long de la façade sud
    v.boite(4, 0, 18, 41, 0, 20, LINO)
    for x in (4, 12, 20, 25, 33, 41):
        v.boite(x, 1, 20, x, 3, 20, P)
    v.boite(3, 4, 18, 42, 4, 21, "d:tole_grise_dalle[type=bottom]")
    v.boite(3, 4, 20, 42, 4, 20, P)
    v.boite(3, 4, 21, 42, 4, 21, "d:tole_grise_dalle[type=bottom]")
    for x, n_, f in ((6, "d:banc_parc", "south"), (8, "t1_fut_brule", "south"), (30, "d:banc_parc_casse", "south"), (38, "t4_caisse_rangers", "south"), (28, "t1_sacs_poubelle", "south")):
        coin(v, x, 1, 18, n_, f)
    v.pose(0, 0, 9, LINO)
    v.pose(45, 0, 9, LINO)
    v.usure(1, 1, 2, 44, 4, 17, M, MU, 0.15)
    v.entree(17, 21, "south")
    v.entree(0, 9, "west", principale=False)
    v.entree(45, 9, "east", principale=False)

    def d1():
        from _degats import trou_toit
        trou_toit(v, 9, 6, rayon=3, matiere="d:tole_grise")

    def d2():
        from _degats import incendie
        incendie(v, 36, 1, 12, 42, 3, 15, force=0.7)
    abimer(v, o, d1, d2)


@batiment("sentinelle_baraquement_coursives", "militaire", (49, 17, 28), niveau=4, zones=("base_sentinelle",), cave=3, variantes=2,
          note="caserne à coursives : deux niveaux de chambres de quatre qui s'ouvrent sur une galerie extérieure, deux escaliers, salle de repos, sanitaires")
def sentinelle_baraquement_coursives(v, alea, o):
    M, P, I = SABLE, BETON, CREPI
    # chambres de 6 x 7 en enfilade, x 3..39, z 5..14 ; coursive z 15..18
    ch = ["###==##", "#B...B.", "#,...,.", "#......", "#V.T,.W", "#......", "#C....c", "##=^=##"]
    # sept travées : cinq chambres, repos (double)
    pieces = {"a": ["###==#", "#B..B.", "#,..,.", "#.....", "#V...w", "#.T,..", "#C...x", "##.v=#"],
              "b": ["###==#", "#B..B.", "#,..,.", "#.....", "#w...V", "#.t,..", "#c...C", "##.v=#"],
              "r": ["###==##==###", "#J...F,..E,.", "#...........", "#.K,...M,...", "#.x......r..", "#.K,.....S,.", "#...........", "##%v%##%%###"],
              "s": ["###=##=#=###", "#d.d.dd+t.t.", "#......+....", "#......+....", "#......o....", "#......+....", "#LL..L.+l..P", "##.v==######"]}
    for k in pieces:
        pieces[k] = [l.replace(".v", "#v") if i == 7 else l for i, l in enumerate(pieces[k])]
    leg = {"B": "lit_superpose s", "V": "casier_militaire e", "w": "casier_militaire w", "T": "table_cuisine s", "t": "table_renversee s", "C": "t4_casier_militaire e", "c": "casier_militaire e", "x": "t4_cantine w",
           "J": "t1_distributeur_snacks s", "F": "t3_bibliotheque s", "E": "canape_use s", "K": "table_cuisine s", "M": "d:table_metal s", "r": "chaise_bois_renversee s", "S": "canape_use n",
           "d": "douche s", "L": "lavabo_colonne n; miroir_mural n 2", "l": "lavabo_colonne n", "P": "t1_chariot_menage n"}
    legb = dict(leg, C="t4_casier_militaire_ouvert w", V="casier_militaire w", w="casier_militaire e", c="t4_casier_militaire e", t="t4_caisse_bois_longue s")
    legs = dict(leg, t="toilettes s")
    legr = dict(leg, x="chaise_bois n", F="bibliotheque_renversee s", E="t4_etagere_militaire s")
    fin = ["#"] * 8
    for y in (0, 5):
        x = 3
        for k in ("a", "b", "r", "a", "s") if y == 0 else ("b", "a", "a", "b", "b", "s"):
            L = [l for l in pieces[k]]
            x2 = x + len(L[0])
            der = x2 >= 39
            if der:
                L = ["".join(q) for q in zip(L, fin)]
            etage(v, y, 4 if y == 0 else 3, L, {"a": leg, "b": legb, "r": legr, "s": legs}[k], x, 5, mur=M, cloison=I, sol={"s": "d:carrelage_vert", "r": "d:linoleum_gris"}.get(k, "d:linoleum_vert" if y == 0 else "d:sol_prison"),
                  vitre=VITRE_G, porte="d:porte_douane", lum=0.6, plafond=P if y else None)
            x = x2
    XF = x                                                           # dernier mur
    # coursives : dalles, poteaux, garde-corps
    v.boite(2, 0, 13, XF + 1, 0, 17, LINO)
    v.boite(2, 5, 13, XF + 1, 5, 17, P)
    v.boite(3, 5, 13, XF, 5, 16, LINO)
    v.vide(3, 1, 13, XF, 4, 17)
    v.vide(3, 6, 13, XF, 8, 17)
    for x in range(2, XF + 2, 6):
        v.boite(x, 1, 17, x, 4, 17, P)
        v.boite(x, 6, 17, x, 8, 17, P)
    v.boite(XF + 1, 1, 17, XF + 1, 8, 17, P)
    for x in range(3, XF + 1):
        if v.libre(x, 6, 17):
            garde_corps(v, x, 6, 17, "south")
    # escaliers extérieurs aux deux bouts, droits, de 2 de large
    for s_, x in ((1, 4), (-1, XF - 1)):
        f = "east" if s_ > 0 else "west"
        for i in range(5):
            for z in (18, 19):
                v.pose(x + s_ * i, 1 + i, z, "d:beton_banche_escalier[facing=%s]" % f)
                if i:
                    v.boite(x + s_ * i, 1, z, x + s_ * i, i, z, P)
        rampe(v, x, 1, 19, f, 5, "south")
        a_, b_ = sorted((x + s_ * 5, x + s_ * 7))
        v.boite(a_, 5, 18, b_, 5, 19, P)
        v.boite(a_, 0, 18, b_, 0, 19, LINO)
        for q in range(a_, b_ + 1):
            garde_corps(v, q, 6, 19, "south")
            if "garde_corps" in v.nom_de(q, 6, 17):
                v.pose(q, 6, 17, "air")
        for q in (a_, b_):
            v.boite(q, 1, 19, q, 4, 19, P)
        garde_corps(v, x + s_ * 7, 6, 18, "east" if s_ > 0 else "west")
        garde_corps(v, x + s_ * 7, 6, 19, "south", "east" if s_ > 0 else "west")
    # peau nord et pignons, toit-terrasse débordant
    parement(v, 2, 4, XF + 1, 13, 0, 8, M, appui="d:enduit_sable_dalle", base=P, hbase=1, cotes="new")
    v.murs(2, -3, 4, XF + 1, -1, 17, P)
    v.boite(1, 9, 3, XF + 2, 9, 19, P)
    v.murs(1, 10, 3, XF + 2, 10, 19, M)
    v.boite(2, 10, 4, XF + 1, 10, 18, "gravel")
    v.boite(2, 5, 4, XF + 1, 5, 4, P)
    ventilation(v, 12, 11, 8)
    ventilation(v, 27, 11, 8)
    v.boite(33, 11, 7, 35, 13, 9, "d:conteneur_paroi_gris[facing=south]")
    # objets de la coursive et de la cour
    for x, y, z, n, f in ((14, 1, 14, "t1_bac_roulant", "south"), (22, 1, 14, "d:banc_parc", "south"), (30, 6, 14, "t4_caisse_munitions_bois", "south"), (8, 6, 14, "t4_sac_a_dos", "south"), (19, 1, 22, "t4_filet_camouflage", "south"),
                          (25, 6, 14, "d:chaise_metal", "south")):
        coin(v, x, y, z, n, f)
    v.usure(1, 1, 3, XF + 2, 10, 19, "d:enduit_sable", "d:enduit_sable_use", 0.15)
    v.entree(20, 19, "south")
    v.entree(2, 16, "west", principale=False)

    def d1():
        from _degats import mur_ouvert
        mur_ouvert(v, 12, 6, 4, "north", largeur=4, hauteur=3)
    abimer(v, o, d1)


@batiment("sentinelle_refectoire", "militaire", (44, 14, 27), niveau=4, zones=("base_sentinelle",), cave=3, unique=True,
          note="réfectoire à toit voûté : grande salle, ligne de service, cuisine, réserve de conserves, chambre froide ; un obus a crevé la voûte")
def sentinelle_refectoire(v, alea, o):
    M, P, I = SABLE, BETON, CREPI
    # cuisine et réserves : x 3..40, z 3..11
    a1 = ["###==##==##", "#G,.G,.g,..", "#..........", "#k,.K,...p.", "#..........", "#q,Q,......", "#.........r", "#..........", "#+++++v++++"]
    a2 = ["###==##==##==", "+FQqZZE.uUu.N", "+............", "+............", "+.T,T,T,T,...", "+............", "+m...........", "+............", "+v++ooooooo++"]
    a3 = ["##==##==#####", "+P,.P,.X#fff#", "+.......#...#", "+.......c...#", "+.p,.H,.#h.h#", "+.......#...#", "+.S,.s,.#+++#", "+..........y^", "++++v++++####"]
    a3[1] = "+P,.P,.X#f.f#"
    L = colle(a1, a2, a3)
    leg = {"G": "nourriture4_etagere_conserves s", "g": "etagere_conserves s", "k": "etagere_conserves n", "K": "nourriture3_etagere_conserves_penchee n", "p": "papiers_au_sol s", "q": "etagere_conserves s", "Q": "nourriture4_etagere_conserves_tombee s",
           "r": "t4_caisse_conserves w", "F": "refrigerateur s", "E": "t4_norvegiens_cuisine s", "u": "cuisine_evier s", "U": "nourriture2_cuisine_meuble_bas s", "N": "poubelle_bureau w", "T": "d:table_metal s", "m": "t1_caisses_biere e",
           "Z": "cuisine_plaques s; cuisine_hotte s 2", "P": "t4_etagere_militaire s", "X": "t4_sac_eau w", "f": "refrigerateur s", "h": "nourriture4_loot_nourriture_3 n", "H": "t4_rations s", "S": "etagere_militaire s", "s": "t4_etagere_militaire_penchee s",
           "y": "t1_sacs_poubelle n"}
    leg2 = {"Q": "cuisine_evier s; cuisine_meuble_haut s 2", "q": "cuisine_meuble_bas s; nourriture2_cuisine_meuble_haut s 2"}
    L[1] = L[1].replace("FQqZZE", "F12ZZE")
    leg["1"], leg["2"] = leg2["Q"], leg2["q"]
    etage(v, 0, 3, L, leg, 3, 3, mur=M, cloison=I, sol="d:carrelage_blanc", vitre=VITRE_G, porte="b:door_office", portes={"c": "d:porte_chambre_froide w", "^": "d:porte_douane e"}, lum=0.6, plafond=P,
          sols=[(4, 4, 13, 10, "light_gray_concrete"), (28, 4, 34, 10, "light_gray_concrete")])
    # grande salle : x 3..39, z 12..23, voûte de tôle en travées
    v.piece(3, 0, 11, 39, 5, 24, mur=M, sol=LINO)
    for x in range(18, 25):
        v.vide(x, 1, 11, x, 3, 11)
    v.porte(15, 1, 11, "b:door_office", "south")
    v.porte(9, 1, 11, "b:door_office", "south")
    v.porte(31, 1, 11, "b:door_office", "south")
    from _militaire import arche, pignon
    H = arche(v, 17, 5, 3, 39, 7, 4, "d:tole_grise", 2.2, axe="x")
    v.boite(3, 5, 10, 39, 5, 11, M)
    v.boite(3, 5, 24, 39, 5, 24, M)
    for x in (3, 39):
        pignon(v, 17, 5, x, 7, 4, M, 2.2, axe="x", bord="d:tole_grise")
        for z in range(15, 20):
            v.boite(x, 6, z, x, 7, z, VITRE_G)
    v.boite(3, 4, 10, 39, 5, 10, P)
    # façade sud : hautes baies entre poteaux de béton
    for x in range(3, 40, 6):
        v.boite(x, -3, 25, x, 5, 25, P)
        if x < 39:
            if x != 21:
                v.boite(x + 2, 2, 24, x + 4, 4, 24, VITRE_G)
            else:
                v.boite(x + 2, 1, 24, x + 4, 3, 24, VITRE)
                v.vide(x + 2, 1, 24, x + 3, 2, 24)
                v.porte_double(x + 3, 1, 24, "birch_door", "south")
                v.boite(x + 1, 4, 25, x + 5, 4, 26, P)
    for x, k in ((3, 2), (39, 2)):
        v.boite(x, 2, 15, x, 3, 19, VITRE_G)
    v.boite(3, 5, 25, 39, 5, 25, P)
    # ligne de service, tables longues, bancs
    for x in range(18, 25):
        coin(v, x, 1, 13, "comptoir_accueil" if x % 2 else "cuisine_meuble_bas", "south")
    coin(v, 25, 1, 13, "nourriture3_cuisine_meuble_bas", "south")
    for z in (16, 19, 22):                                           # longues tables à bancs soudés, deux par deux ; allée au milieu, face à l'entrée
        for x in (5, 13, 24, 32):
            if (x, z) == (24, 19):                                   # sous la voûte crevée
                continue
            for q in (0, 3):
                if (x + q, z) != (16, 16):
                    coin(v, x + q, 1, z, "banc_cantine_fixe", "south")
    semer(v, 1, [(16, 17, "table_renversee", "south"), (25, 20, "chaise_bois_renversee", "west"), (12, 18, "plateau_repas_renverse", "south"), (21, 15, "plateau_repas_renverse", "west"),
                 (32, 14, "plateau_repas_renverse", "east"), (9, 21, "plateau_repas_renverse", "north"), (23, 21, "papiers_au_sol", "south")])
    for x, z, n, f in ((4, 12, "t1_frigo_boissons", "south"), (5, 12, "t1_distributeur_snacks", "south"), (12, 12, "t4_rations", "south"), (36, 13, "t4_norvegiens_cuisine", "west"), (38, 22, "plante_pot", "west"), (4, 23, "plante_morte", "east"),
                       (28, 13, "t1_chariot_menage", "south"), (34, 12, "tableau_liege", "south")):
        if v.libre(x, 1, z):
            coin(v, x, 1 if n != "tableau_liege" else 2, z, n, f)
    for x in (9, 21, 33):
        v.boite(x, 7, 17, x, 8, 17, "chain")
        v.pose(x, 6, 17, "d:lampe_suspendue[taille=grand]")
    # toit des cuisines, soubassement
    v.murs(2, 4, 2, 41, 4, 10, P)
    v.murs(3, 5, 3, 40, 5, 9, M)
    v.boite(4, 5, 4, 39, 5, 9, "gravel")
    ventilation(v, 18, 6, 5)
    ventilation(v, 21, 6, 5)
    v.boite(15, 6, 4, 15, 9, 4, "u:tuyau[axis=y]")
    socle(v, 3, 3, 40, 11, P, 1, de=M)
    socle(v, 3, 11, 39, 24, P, 1, de=M)
    v.boite(20, 0, 25, 28, 0, 26, LINO)
    v.pose(41, 0, 10, LINO)
    v.usure(3, 2, 3, 40, 9, 24, "d:enduit_sable", "d:enduit_sable_use", 0.15)
    v.entree(23, 25, "south")
    v.entree(41, 10, "east", principale=False)
    from _degats import trou_toit
    trou_toit(v, 28, 18, rayon=4, matiere="d:tole_grise")


@batiment("sentinelle_infirmerie", "militaire", (35, 13, 25), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=3, variantes=2,
          note="infirmerie : accueil, salle de soins, bloc, pharmacie (étagères médicales), salle de huit lits, bureau du médecin, entrée des ambulances")
def sentinelle_infirmerie(v, alea, o):
    M, P, I = CREPI, BETON, CREPI
    # murs x 2..32, z 3..20 ; couloir z 10..11
    a = ["###==##==#", "#E,.A.m.P,", "#.........", "#.l...l...", "#.,...,.i.", "#.........", "#W..C....h", "#+++++v+++"]
    b = ["+##==##==#", "+S.S..m.M.", "+..O......", "+..l......", "+..,..i...", "+....p....", "+A..R...c.", "+++v++++++"]
    b[2] = "+........."
    c = ["+##==###==##", "+E,.E,.e,.D#", "+..........#", "+f,.E,.....#", "+.....T,...=", "+.....,,...=", "+.G,.e,..k.#", "++++++++v+##"]
    nord = colle(a, b, c)
    cou = ["<" + "." * 30 + "#", "#" + "." * 30 + "#"]
    d = ["#+++++v+++", "#t.......M", "#.......H.", "#L..L..L..", "#,..,..,..", "#.........", "#L..L..r..", "#,..,..,..", "###==##==#"]
    e = ["+.........", "+.........", "+.........", "+..CCCC...", "+.....n...", "+b........", "+b......F.", "+b........", "+#%11%#==#"]
    e[0] = "+oooooooo+"
    f = ["+++++v++++##", "+K.k..+t.t.#", "+.....+....#", "+.B,..+....=", "+..n..v...l#", "+.....++++##", "+U,...|.V.V#", "+.....|....#", "+##==####>##"]
    f = ["+++++v+++++#", "+K.k..+t.t.#", "+.....+....#", "+.B,..v....=", "+..n..+l..w#", "+.....+++++#", "+U,.......y#", "+..........#", "+##==##==###"]
    L = nord + cou + colle(d, e, f)
    leg = {"E": "soins4_etagere_medicale s", "e": "etagere_medicale s", "f": "soins4_etagere_medicale_penchee s", "T": "soins5_etagere_medicale_tombee s", "D": "t6_frigo_labo s", "G": "etagere_medicale n", "k": "soins3_cartons_medicaux_eventres n",
           "A": "soins3_armoire_pharmacie s", "m": "moniteur_medical s", "P": "paravent_hopital s", "l": "lit_hopital s", "i": "pied_perfusion s", "W": "lavabo_colonne n", "C": "soins3_chariot_soins_renverse n", "h": "t4_sac_infirmier n",
           "S": "lavabo_colonne s; miroir_mural s 2", "M": "t6_chariot_urgence s", "p": "tache_sang", "R": "soins4_loot_medical_3 n", "c": "t4_caisse_medicale n",
           "t": "table_chevet s", "H": "t5_glaciere_vaccins s", "L": "lit_hopital s", "r": "lit_hopital_renverse s", "n": "chaise_bureau s", "b": "d:siege_gare e", "F": "plante_morte n",
           "K": "t4_classeur_metal s", "B": "t4_bureau_travail s", "U": "canape_use n", "w": "lavabo_colonne n", "y": "soins2_cartons_medicaux_eventres n"}
    leg.update({"p": "d:tache_sang[forme=grande_flaque] s", "R": "soins3_cartons_medicaux_eventres n", "C": "soins3_chariot_soins_renverse s"})
    L[6] = L[6].replace("#W..C....h", "#W.......h")
    L[5] = L[5][:4] + "C" + L[5][5:]
    legs = dict(leg, C="comptoir_accueil s", t="table_chevet s")
    legt = dict(legs, t="toilettes s", l="lavabo_colonne n")
    D = dict(mur=M, cloison=I, sol="d:carrelage_vert", vitre=VITRE_G, porte="b:door_office", bas="d:carrelage_vert", lum=0.65, plafond=P)
    etage(v, 0, 3, L[:10], leg, 2, 3, portes={"<": "d:porte_douane w"}, sols=[(3, 11, 31, 12, "d:linoleum_vert")], **D)
    etage(v, 0, 3, [l[:20] for l in L[10:]], legs, 2, 13, portes={"1": "birch_door s"}, sols=[(13, 14, 21, 20, LINO)], **D)
    etage(v, 0, 3, [l[20:] for l in L[10:]], legt, 22, 13, **D)
    if v.libre(17, 3, 6):
        v.meuble(17, 3, 6, "lampe_operation", "south")
    if v.libre(15, 1, 6) and v.libre(15, 1, 7):
        coin(v, 15, 1, 6, "lit_hopital", "south")
    parement(v, 1, 2, 33, 22, 0, 4, M, appui="d:beton_banche_dalle", base=P, hbase=1)
    v.murs(1, -3, 2, 33, -1, 22, P)
    v.murs(2, -3, 3, 32, -1, 21, P)
    # toit-terrasse, croix blanche sur panneau vert (aucune croix rouge)
    v.boite(0, 4, 1, 34, 4, 23, P)
    v.boite(1, 4, 2, 33, 4, 22, P)
    v.murs(0, 5, 1, 34, 5, 23, P)
    v.boite(1, 5, 2, 33, 5, 22, "gravel")
    for x in range(14, 21):
        for y in range(5, 10):
            v.pose(x, y, 23, "white_concrete" if (x == 17 and 6 <= y <= 8) or (y == 7 and 16 <= x <= 18) else "green_concrete")
    v.boite(14, 5, 22, 14, 9, 22, P)
    v.boite(20, 5, 22, 20, 9, 22, P)
    ventilation(v, 6, 6, 7)
    ventilation(v, 26, 6, 7)
    # auvent des ambulances à l'ouest, marquise au sud
    v.boite(0, 0, 10, 0, 0, 13, LINO)
    v.boite(12, 3, 23, 22, 3, 24, "d:beton_banche_dalle[type=top]")
    v.boite(12, 0, 23, 22, 0, 24, LINO)
    v.usure(1, 1, 2, 33, 4, 22, "d:enduit_blanc", "d:enduit_blanc_use", 0.12)
    v.entree(15, 24, "south")
    v.entree(0, 11, "west", principale=False)

    def d1():
        from _degats import trou_toit
        trou_toit(v, 8, 17, rayon=3, matiere="d:beton_banche")
    abimer(v, o, d1)
