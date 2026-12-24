"""Base Sentinelle : état-major (deux niveaux, grande salle d'archives)."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, escalier_u, parement, coin, ventilation, lampes, rail, rampe, garde_corps, hazard, sacs, abimer, echelle  # noqa: F401

VUES = {"sentinelle_etat_major": [("Hall et poste d'accueil", 26.4, 2.62, 25.3, 135, 6), ("Salle de briefing", 15.4, 2.62, 25.3, 128, 4), ("Archives", 17.4, 2.62, 12.3, 118, 6), ("Archives, l'allée", 4.6, 2.62, 10.5, 270, 6),
                                  ("Serveurs", 19.6, 2.62, 12.4, 215, 6), ("Salle des opérations", 17.4, 7.62, 12.4, 125, 8), ("Bureau du commandant", 4.6, 7.62, 25.4, 215, 8), ("Couloir de l'étage", 39.4, 7.62, 15.0, 92, 4)]}


def _colle(*seg):
    return ["".join(l) for l in zip(*seg)]


@batiment("sentinelle_etat_major", "militaire", (44, 19, 34), niveau=5, zones=("base_sentinelle",), cave=3, unique=True,
          note="état-major : hall, briefing, grande salle d'archives, serveurs, salle des opérations, bureau du commandant, transmissions ; un obus a crevé le toit du chiffre")
def sentinelle_etat_major(v, alea, o):
    M, P, S, I = SABLE, BETON, SOMBRE, CREPI
    D = dict(x0=3, mur=I, cloison=I, vitre=VITRE_G, porte="b:door_office", bas="d:beton_peint_vert", lum=0.6)
    couloir = ["<" + "." * 36 + ">", "#" + "." * 36 + "#"]
    # ------------------------------------------------------------ rez-de-chaussée, au nord : archives, serveurs, sanitaires, magasin
    a = ["###==##==##==##", "#A,a,A,a,A,a,C.", "#...p..........", "#.B,b,B,L,b,...", "#.c,A,a,c,A,...", "#....q.......P.", "#..T,..........", "#D......d.dD.d.", "#+++++++++++v++"]
    s = ["###==#==##", "+s.s.s.s.x", "+.........", "+s.o.s.s..", "+........k", "+s.s.k.o..", "+.........", "+M,n.....K", "+++++v++++"]
    w = ["##=#=#", "+w.w.w", "+.....", "+.....", "+.....", "+.....", "+.....", "+ll..l", "+++v++"]
    g = ["##==###", "+R,R,r#", "+.....#", "+....V=", "+....V=", "+H....#", "+...J,#", "+...,,#", "+++v++#"]
    leg = {"A": "t4_etagere_archives s", "a": "etagere_archives s", "C": "cartons_archives s", "p": "papiers_au_sol s", "B": "t5_etagere_archives n", "b": "etagere_archives n", "L": "t4_etagere_archives_penchee n",
           "c": "etagere_archives s", "q": "t4_cartons_eventres s", "P": "plante_morte s", "T": "t5_etagere_archives_tombee s", "D": "t4_classeur_ouvert n", "d": "classeur_metal n",
           "s": "baie_serveurs s", "x": "armoire_electrique s", "o": "baie_serveurs_eteinte s", "k": "cables_au_sol s", "M": "t4_bureau_militaire n; ecran_mural n 3", "n": "chaise_bureau n", "K": "t5_baie_serveurs_ouverte n",
           "w": "toilettes s", "l": "lavabo_colonne n; miroir_mural n 2", "R": "t4_etagere_militaire s", "r": "t4_cantine s", "V": "t4_casier_militaire w", "H": "casier_militaire e", "J": "t4_caisses_militaires_renversees s"}
    etage(v, 0, 4, _colle(a, s, w, g) + couloir, leg, z0=5, sol="d:linoleum_gris", sols=[(4, 6, 17, 12, LINO), (19, 6, 27, 12, "d:sol_technique"), (29, 6, 33, 12, "d:carrelage_blanc")],
          portes={"<": "d:porte_douane w", ">": "d:porte_douane e"}, **D)
    # au sud : briefing, hall, poste de garde, escalier
    br = ["#++++++++++oo+", "#...........e+", "#...s.s.s.s..+", "#m..s.s.s.s..+", "#t..s.s.r.s..+", "#,p..........+", "#...s.s.s.s..+", "#m..s.s.s.s..+", "#...s.r.s.s..+", "#f..........F+", "###==##==##==#"]
    ha = ["..........+", "..........+", "..........+", "....n.....+", "...CCCC...+", "..........+", "P........P+", "..........+", "b........b+", "b........b+", "##%%vv%%###"]
    gd = ["+v++++", ".....+", "G...g+", ".....+", "Z...i+", ",...,+", ".....+", "N,...+", ".u...>", "Y..y.+", "==##=="]
    es = ["......#", "......#", "......#", "......#", "......#", "......#", "++++++#", "k.....#", "......#", "U,.E.x#", "###==##"]
    leg = {"e": "fontaine_eau s", "s": "d:chaise_metal w", "r": "chaise_bois_renversee w", "m": "d:carte_murale_tactique e 2", "t": "ecran_mural e 2", "p": "t4_porte_cartes e", "f": "plante_pot e",
           "F": "poubelle_bureau w", "n": "chaise_bureau s", "C": "comptoir_accueil s", "P": "plante_pot s", "b": "d:banc_parc e", "G": "t4_ratelier_campagne e", "g": "t4_gilets_pare_balles w", "Z": "t6_poste_securite e",
           "i": "lit_simple s", "N": "t4_table_tactique s", "u": "chaise_bureau n", "Y": "t4_caisse_grenades e", "y": "casier_militaire n", "k": "poubelle_bureau e", "U": "etagere_garage n", "E": "t4_caisse_conserves n",
           "x": "t1_chariot_menage w"}
    etage(v, 0, 4, _colle(br, ha, gd, es), leg, z0=16, sol="d:linoleum_gris", sols=[(17, 16, 26, 25, "quartz_block")], portes={"v": "birch_door s", ">": "b:door_office e"}, **D)
    v.porte(29, 1, 16, "d:porte_douane", "south")
    # ------------------------------------------------------------ étage, au nord : opérations, transmissions, douches, chiffre
    a = ["###==##==##==##", "#R,R,.r,r,.K,..", "#.n..n..n...n..", "#..............", "#....O,o,......", "#x.............", "#....t,O,......", "#F,f,.....J..G.", "#+++++++++++v++"]
    s = ["###==#==##", "+T.W,...S.", "+....n....", "+........s", "+.Q,.q,...", "+..n..n...", "+.........", "+e,.....E,", "+++++v++++"]
    w = ["##=#=#", "+d.d.d", "+.....", "+.....", "+.....", "+.....", "+.....", "+ll..w", "+++v++"]
    g = ["##==###", "+Z.z..#", "+.....#", "+....C=", "+.N,..=", "+..n..#", "+c....#", "+..,.y#", "+++v++#"]
    leg = {"R": "console_radar s", "r": "t5_pupitre_commande s", "K": "t5_poste_commandement s", "n": "chaise_bureau n", "O": "t5_table_tactique s", "o": "table_tactique s", "t": "table_tactique s", "x": "t5_caisse_optiques e",
           "F": "t4_etagere_archives n", "f": "etagere_archives n", "J": "plante_morte n", "G": "t5_sac_radio n",
           "T": "t5_sac_radio s", "W": "t5_bureau_militaire s", "S": "armoire_electrique s", "s": "t5_caisse_transmissions w", "Q": "t4_bureau_militaire s", "q": "bureau_militaire s", "e": "etagere_militaire n",
           "E": "t5_etagere_militaire_penchee n", "c": "etagere_archives_penchee e", "Z": "t6_coffre_fort_grand s", "z": "t6_armoire_cles s", "C": "t5_classeur_ouvert w", "N": "t5_bureau_militaire_renverse s", "y": "t5_cartons_eventres n",
           "d": "douche s", "l": "lavabo_colonne n; miroir_mural n 2", "w": "toilettes n"}
    et = ["#" + "." * 36 + "#"] * 2
    etage(v, 5, 3, _colle(a, s, w, g) + et, leg, z0=5, sol="d:linoleum_gris", sols=[(29, 6, 33, 12, "d:carrelage_blanc"), (19, 6, 27, 12, "d:sol_technique")], plafond=P, **D)
    # au sud : commandant, secrétariat, permanence
    br = ["#++++++++++v++", "#h..H,H,....p+", "#............+", "#m.....B,....+", "#.......n....+", "#............+", "#..X,........+", "#............+", "#e.........l.+", "#y..I,I,...L.+", "###==##==##==#"]
    ha = ["++++vv+++++", "f.B,..B,.f+", "..n....n..+", "..........+", "..........+", "b.W,..W,.c+", "..n....n..+", "..........+", "..........+", "a,A,.d,d,p+", "##==##==###"]
    gd = ["+v++++", ".....+", "V...g+", "V....+", ".....+", ".....+", "i.i..+", ",.,..+", ".....+", "t..w.+", "==##=="]
    es = ["......#", "......#", "......#", "......#", "......#", "......#", "......#", "......#", "f.....#", "j...F.#", "###==##"]
    leg = {"W": "bureau_travail s", "h": "bibliotheque s", "H": "etagere_archives s", "p": "t4_classeur_metal s", "m": "d:carte_murale_tactique e 2", "B": "t4_bureau_travail s", "n": "chaise_bureau n", "X": "table_basse s", "e": "plante_pot e", "l": "t6_coffre_code s",
           "y": "fauteuil_use n", "I": "canape_use n", "L": "t4_cantine_officier n", "f": "classeur_metal s", "b": "photocopieur e", "c": "fontaine_eau w", "a": "t4_etagere_archives n", "A": "etagere_archives n", "d": "etagere_archives_vide n",
           "V": "casier_militaire e", "g": "t4_casier_militaire_ouvert w", "i": "lit_simple s", "t": "table_chevet n", "w": "poubelle_bureau n", "j": "t1_distributeur_snacks e", "F": "plante_renversee n"}
    etage(v, 5, 3, _colle(br, ha, gd, es), leg, z0=16, sol="d:linoleum_gris", sols=[(4, 17, 15, 25, "d:parquet_sombre")], plafond=P, **D)
    for x in (3, 40):                                                # bouts du couloir : baies vitrées
        v.boite(x, 6, 14, x, 8, 15, VITRE_G)
    escalier_u(v, 39, 0, 17, 5, vers="south", bloc="polished_deepslate_stairs", noyau=I, garde=None, paliers=2)
    rail(v, 38, 16, 39, 16, 6, "south")
    rail(v, 34, 18, 34, 20, 6, "east")
    v.boite(35, 5, 22, 39, 5, 22, "d:linoleum_gris")
    rail(v, 35, 22, 39, 22, 6, "north")
    # ------------------------------------------------------------ peau extérieure : fenêtres en retrait, ailettes de béton
    parement(v, 2, 4, 41, 27, 0, 9, M, appui="d:beton_banche_dalle", base=P, hbase=2)
    v.murs(2, -3, 4, 41, -1, 27, P)
    v.murs(3, -3, 5, 40, -1, 26, P)
    for x in (2, 7, 12, 17, 26, 31, 36, 41):
        for z in (3, 28):
            v.boite(x, 0, z, x, 9, z, P)
    for z in (4, 9, 13, 16, 21, 27):
        for x in (1, 42):
            v.boite(x, 0, z, x, 9, z, P)
    # corniche et toit-terrasse
    v.boite(3, 9, 5, 40, 9, 26, P)
    v.boite(1, 10, 3, 42, 10, 28, P)
    v.murs(1, 11, 3, 42, 12, 28, M)
    v.boite(2, 11, 4, 41, 11, 27, "gravel")
    ventilation(v, 8, 12, 9)
    ventilation(v, 11, 12, 9)
    v.boite(24, 12, 10, 24, 17, 10, "d:treillis_acier")
    v.pose(24, 18, 10, "d:lampe_rouge_fixe[facing=up]")
    coin(v, 20, 12, 8, "d:antenne_parabolique", "south")
    coin(v, 28, 12, 12, "d:antenne_parabolique", "east")
    for x, z in ((21, 12), (27, 8)):
        v.boite(x, 12, z, x, 15, z, "lightning_rod[facing=up]")
    # porche : quatre poteaux, dalle, sacs de sable
    v.boite(16, 5, 28, 27, 5, 32, P)
    v.murs(16, 6, 28, 27, 6, 32, M)
    v.boite(17, 6, 29, 26, 6, 31, "gravel")
    for x in (16, 20, 23, 27):
        v.boite(x, 0, 32, x, 4, 32, P)
    v.boite(12, 0, 29, 31, 0, 33, LINO)
    v.boite(18, 0, 28, 25, 0, 28, LINO)
    v.pose(21, 4, 30, "d:neon_plafonnier[facing=south]")
    sacs(v, [(13, 30), (13, 31), (13, 32), (14, 32), (30, 30), (30, 31), (30, 32), (29, 32)], 1, 1)
    sacs(v, [(13, 31), (13, 32), (30, 31), (30, 32)], 2, 1)
    v.usure(1, 2, 3, 42, 12, 28, "d:enduit_sable", "d:enduit_sable_use", 0.14)
    v.usure(1, 0, 3, 42, 10, 28, "d:beton_banche", "d:beton_piste", 0.05)
    v.entree(21, 33, "south")
    v.entree(2, 14, "west", principale=False)
    v.entree(41, 14, "east", principale=False)
    from _degats import trou_toit, mur_ouvert
    trou_toit(v, 37, 8, rayon=2, matiere="d:beton_banche")
    abimer(v, o, lambda: mur_ouvert(v, 8, 6, 27, "south", largeur=5, hauteur=3))
