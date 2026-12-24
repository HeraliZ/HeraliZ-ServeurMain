"""Immeubles de rapport mitoyens : un commerce au rez-de-chaussée, un appartement par palier, chambres sous les toits d'ardoise.
Un même gabarit de rue, mais chaque adresse a sa façade (crépi, brique, pierre), son commerce, ses étages et ses occupants."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LOGIS = {
    "N": "table_chevet", "L": "lit_double", "z": "lit_defait", "b": "baignoire", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "m": "machine_a_laver", "E": "lit_simple",
    "j": "bureau_chambre", "c": "chaise_bois", "A": "armoire_chambre", "a": "armoire_renversee", "J": "l:t1_coffre_jouets", "f": "refrigerateur", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1",
    "e": "cuisine_evier + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "n": "cuisine_meuble_casse", "V": "meuble_tele", "C": "canape_use>n", "F": "fauteuil_use", "T": "table_basse",
    "r": "bibliotheque", "w": "bibliotheque_renversee", "p": "plante_morte", "R": "=d:radiateur_mural", "W": "table_cuisine", "H": "chaise_bois", "I": "chaise_bois_renversee", "g": "porte_serviettes@1",
    "K": "l:t1_range_chaussures", "1": "l:t2_commode", "2": "l:t1_table_chevet", "3": "l:t1_meuble_vasque", "4": "l:t1_lave_linge", "5": "l:t2_armoire", "6": "l:t2_frigo", "7": "l:t1_element_cuisine",
    "8": "l:t1_cuisiniere", "9": "l:t1_meuble_tv", "0": "l:t1_canape>n", "M": "l:t1_matelas", "S": "l:t2_sac_randonnee", "X": "l:t2_valises_anciennes", "Y": "l:t2_malle", "U": "l:t2_vaisselier",
    "Z": "l:t1_cartons_demenagement", "v": "papiers_au_sol", "y": "l:t1_tas_vetements", "Q": "lampadaire_salon", "$": "l:t2_machine_coudre", "&": "l:t1_poubelle_cuisine", "k": "cartons_eventres",
}
FAMILLE = """
##oo###h###oo###hh##
#NLL.+bb.+E.jj+ssss#
#.LL.+..4+E..c+ssss#
#....+t.l+....+ssss#
#AA..+...+.J.5+ssss#
#+++d++d++d++++ssss#
#K....*....1..+....#
#.............d....#
#+++__+++++++++++++#
#rrVV....p+fueq78..#
#.........+........#
#..TT.*.F.+...*...1#
#..CC....._.HWWH...#
#........._.HWWI...#
#p.R....R.+..R...&p#
##oo###oo##oo###oo##
"""
VIEUX = """
##oo###h###oo###hh##
#5.zz+b..+$.1r+ssss#
#..zz+b.m+...r+ssss#
#2...+t.3+....+ssss#
#AA..+...+...F+ssss#
#+++d++d++d++++ssss#
#.....*....K..+....#
#.............d....#
#+++__+++++++++++++#
#U...rrr.r+6ue8n...#
#.........+........#
#F.TT.*...+...*...&#
#..00.....+.HWW....#
#Q........_.IWWH...#
#p.R.99.R._..R...p.#
##oo###oo##oo###oo##
"""
PILLE = """
##oo###h###oo###hh##
#N.LL+bb.+E..1+ssss#
#..LL+..l+E...+ssss#
#....+t..+..jj+ssss#
#aa..+4..+v..c+ssss#
#aa+d++d++d++++ssss#
#..k..*.......+....#
#....v...K....d....#
#+++__+++++++++++++#
#w.VV.r...+f7eqn8..#
#w........+......I.#
#..TT.*...+.v.*...6#
#..CC..k.._..WW....#
#..v......_.H......#
#p.RZ...R.+..R...X.#
##oo###oo##oo###oo##
"""
SQUAT = """
##oo###h###oo###hh##
#M.M.+..t+.M.M+ssss#
#...S+3.t+....+ssss#
#M...+..l+S.y.+ssss#
#..y.+...+....+ssss#
#+++d++d++d++++ssss#
#Z.Z..*....k..+....#
#.............d....#
#+++__+++++++++++++#
#rVV....r.+f7e8n...#
#.........+........#
#..00.*...+...*..Z.#
#...TT...._.HWWH...#
#F......F._.HWWH...#
#p.R....R.+..R..Z..#
##oo###oo##oo###oo##
"""
COMBLES = """

##o####o###o####hh##
#N.E.+E..+E.1.+ssss#
#..E.+E..+E...+ssss#
#1...+..2+...5+ssss#
#+d+++d+++d++++ssss#
#.....*......Z+....#
#.............d....#
#+d+++++d++++++++++#
#X..kk+...bb+.Y.Z..#
#....Z+t....+......#
#k.*..+..*..d..*..k#
#..Z..+l..4.+Z...Z.#
##o####o###o####o###

"""
ETAGES = {"famille": FAMILLE, "vieux": VIEUX, "pille": PILLE, "squat": SQUAT}
HALL = ["....", "....", "....", "....", "....", "....", "....", ".*..", "...(", ")...", ")..!", "....", "..*.", "...."]

COMMERCES = {
    "boulangerie": dict(enseigne="dark_oak_planks", sol="white_wool", leg={
        "Q": "=bricks + =bricks@1 + =bricks@2", "q": "=bricks + =iron_bars@1 + =bricks@2", "m": "=d:table_metal", "S": "l:t2_sacs_grain", "E": "l:t1_etagere_garage", "f": "refrigerateur",
        "r": "=d:rayonnage_boutique", "R": "l:nourriture3_loot_nourriture_1", "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "v": "vitrine_refrigeree", "T": "=d:table_bistrot",
        "H": "=d:chaise_bistrot", "p": "plante_morte", "e": "cuisine_evier", "Z": "l:t1_sacs_courses", "k": "papiers_au_sol", "F": "l:t1_frigo_boissons"}, plan="""
QQQ..e.ff...S
QqQ.........S
.....*......S
...mm.mm.....
E..mm.mm..E.E
++++++d++++++
rrr.R..rrr...
.............
gggggC...vv.F
...*.....*...
.............
HT..k....THT.
.H........H..
p...........Z"""),
    "pharmacie": dict(enseigne="d:mur_prison_bas", sol="white_wool", leg={
        "a": "armoire_pharmacie", "A": "l:soins2_loot_medical_3", "b": "l:soins1_loot_medical_1", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "j": "bureau_travail", "c": "chaise_bureau",
        "K": "l:t1_classeur_metal", "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "r": "rayon_magasin", "R": "rayon_magasin_vide", "w": "rayon_magasin_tombe", "p": "plante_pot",
        "q": "=d:siege_gare", "f": "refrigerateur", "u": "paillasse_labo", "k": "papiers_au_sol", "E": "l:t2_trousse_secours", "S": "l:t3_trousse_soins"}, plan="""
aaaA.+t.l+jj.
.....+...+c.K
a..a.++d++...
a..a....d...f
A..a.*...+uu.
+++++d+++++++
aaAaa..aaaa.a
.............
.gggC..ggg.b.
...*....*....
r.R....w...E.
r.R....w..q..
..........q..
p.S.........p"""),
    "cafe": dict(enseigne="spruce_planks", sol="d:carreaux_terre_cuite", leg={
        "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "e": "cuisine_evier + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "f": "l:t2_frigo", "t": "toilettes",
        "l": "lavabo_colonne + miroir_mural@1", "S": "l:t1_caisses_biere", "V": "l:t2_casier_vin", "r": "=d:rayonnage_boutique", "R": "l:t2_caisse_bouteilles", "g": "comptoir_accueil", "C": "=d:comptoir_caisse",
        "I": "tabouret_bar", "T": "=d:table_bistrot", "H": "=d:chaise_bistrot", "J": "chaise_bois_renversee", "X": "l:t1_distributeur_snacks", "p": "plante_morte", "9": "l:t1_frigo_boissons", "k": "=d:jonchee[taille=moyen]",
        "j": "=jukebox"}, plan="""
quef.S+t.+l..
......+..+...
....*.++d++d+
V.S.R.d......
V.........*..
++++d++++++++
rrRr..9......
.............
ggggggC...HTH
IIII.I.....H.
..*......*...
HT..HT....JTH
.H...k..H....
p......HTH..X"""),
    "epicerie": dict(enseigne="d:carlingue_kaki", sol="smooth_stone", leg={
        "E": "l:t1_etagere_garage", "S": "l:t2_cartons", "Z": "l:t1_palette_cartons", "e": "etagere_archives_vide", "f": "l:t2_congelateur_coffre", "t": "toilettes", "l": "lavabo_colonne", "j": "bureau_travail",
        "c": "chaise_bureau", "r": "rayon_magasin", "R": "rayon_magasin_vide", "w": "rayon_magasin_tombe", "1": "l:t2_etagere_conserves", "2": "l:t2_caisses_pommes", "3": "l:t1_cagettes_marche",
        "4": "l:t1_frigo_boissons", "v": "vitrine_refrigeree", "C": "caisse_supermarche", "g": "=cauldron", "5": "l:t1_presentoir_journaux", "k": "=d:jonchee[taille=grand]", "6": "l:nourriture3_loot_nourriture_2"}, plan="""
ee.E.+t.+jj..
.....+.l+.c..
ZZ...++d+++d+
..*.....d....
S.S.E..ff..ZZ
++++++d++++++
4vvvv...1rr.6
.............
r.rR..rR..r.1
r.r1..1r..R..
R.wr..rr..r..
..w..k.....*.
2...*...CC...
3.......c..5g"""),
    "coiffeur": dict(enseigne="spruce_planks", sol="white_wool", leg={
        "u": "cuisine_meuble_bas", "e": "cuisine_evier", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "m": "machine_a_laver", "M": "l:t1_lave_linge", "S": "l:t1_etagere_garage", "V": "l:t1_vestiaire",
        "F": "fauteuil_use", "n": "cuisine_meuble_bas + miroir_mural@1", "3": "l:t1_meuble_vasque", "a": "chaise_bureau", "z": "chaise_bureau_renversee", "g": "comptoir_accueil", "C": "=d:comptoir_caisse",
        "q": "=d:siege_gare", "T": "table_basse", "p": "plante_morte", "r": "rayon_magasin", "Q": "l:t1_sac_a_main", "W": "table_cuisine", "H": "chaise_bois"}, plan="""
S.V+WWH.+t..m
...+H.H.+...M
S..+....++d++
...d..*......
...+ue.......
+++++++++d+++
l.l.l..r..r..
F.F.F........
.........*..n
n..*.......an
nz..........n
n...........n
3a.....gC....
p.QTTqq..H..p"""),
    "librairie": dict(enseigne="dark_oak_planks", sol="spruce_planks", leg={
        "r": "bibliotheque", "L": "l:t1_bibliotheque", "w": "bibliotheque_renversee", "j": "bureau_travail", "c": "chaise_bureau", "t": "toilettes", "l": "lavabo_colonne", "Z": "l:t1_paquets_journaux",
        "S": "l:t1_cartons_ecrases", "k": "cartons_archives", "T": "table_cuisine", "C": "=d:comptoir_caisse", "g": "comptoir_accueil", "5": "l:t1_presentoir_journaux", "F": "fauteuil_use", "f": "l:t1_fauteuil",
        "v": "papiers_au_sol", "a": "etagere_archives", "A": "etagere_archives_penchee", "p": "plante_pot"}, plan="""
aa.AA+t.+jj.k
.....+.l+c..S
aa...++d+..Z.
aa.*....d....
k.S.Z..k+aa..
+++d+++++++++
rrL...rrrr.rL
.............
.r.rr..*.w..r
.r.r..TT.w..L
.L.r..TT....r
..*.......F..
gC....v...f..
5...........p"""),
    "vetements": dict(enseigne="d:mur_prison_bas", sol="oak_planks", leg={
        "S": "l:t1_etagere_garage", "Z": "l:t1_cartons_demenagement", "b": "l:t2_boites_chaussures", "t": "toilettes", "l": "lavabo_colonne", "$": "l:t2_machine_coudre", "p": "portant_vetements",
        "m": "mannequin", "a": "armoire_renversee", "C": "=d:comptoir_caisse", "g": "comptoir_accueil", "r": "miroir_mural@1", "Y": "l:t1_tas_vetements", "q": "=d:siege_gare", "V": "l:t2_armoire", "K": "l:t1_range_chaussures",
        "Q": "l:t1_grand_cabas"}, plan="""
S.S.S+t.+$.b.
.....+.l+....
Z.Z..++d+.b..
..*.....d....
pp.pp..b+.ZZ.
++++++d++++++
r.+r.+.pp.ppV
..+..+.......
_+++_+..*..pp
...*...pp....
.pp.pp....Y..
gC...........
.q.......K.Q.
m.m......m.m."""),
    "laverie": dict(enseigne="d:lambris_blanc", sol="d:carrelage_blanc", leg={
        "1": "machine_a_laver", "L": "l:t1_machine_a_laver", "2": "machine_a_laver + machine_a_laver@1", "T": "table_metal", "W": "l:t1_panier_linge", "q": "=d:siege_gare", "X": "l:t1_distributeur_snacks",
        "y": "l:t1_tas_vetements", "E": "etagere_vetements", "e": "etagere_vetements_tombee", "S": "cartons_eventres", "p": "plante_morte", "5": "l:t1_presentoir_journaux", "t": "toilettes", "l": "lavabo_colonne", "j": "bureau_travail",
        "c": "chaise_bureau", "K": "classeur_ouvert", "k": "papiers_au_sol", "r": "portant_vetements", "u": "cuisine_evier", "m": "l:t2_machine_coudre", "Q": "l:t1_grand_cabas"}, plan="""
EE.S...+t.+jj
.......+l.+.c
rr..*..++d+d+
ee..k.....d..
....S..m.u..K
++++++d++++++
11L11...1L11L
.............
2...1L1.11..2
2...1.1.L1..2
2..*....*...2
......y......
qqq..........
p.X..Q.TT.W.5"""),
    "armurerie": dict(enseigne="d:carlingue_kaki", sol="spruce_planks", niveau=3, leg={
        "S": "l:t3_coffre_chasse", "E": "l:t2_etabli", "e": "etagere_archives_vide", "R": "l:t3_ratelier_chasse", "A": "l:t3_armoire_fusils", "t": "toilettes", "l": "lavabo_colonne", "j": "bureau_metal",
        "c": "chaise_bureau", "K": "l:t1_classeur_metal", "k": "l:t3_caisse_cartouches", "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "r": "ratelier_vide", "u": "l:t3_sac_chasse", "T": "l:t3_caisse_pieges",
        "p": "l:t2_materiel_camping", "w": "rayon_magasin_tombe", "a": "casiers_ecole", "v": "=d:gravats[taille=petit]", "2": "l:t3_housse_fusil", "b": "rayon_magasin"}, plan="""
EE.ee+t.+jj.K
.....+.l+c...
S....++d+..ee
..*.....d....
k.2..k..+aaa.
++++d++++++++
ArrR....rrrA.
.............
ggggggC..T...
....*...*..b.
.bb.........b
.........w..b
u........w..p
.bb.....v...."""),
}


SIMPLE = {"1": "table_chevet", "2": "table_chevet", "3": "lavabo_colonne + miroir_mural@1", "4": "machine_a_laver", "6": "refrigerateur", "7": "cuisine_meuble_bas + cuisine_meuble_haut@1",
          "8": "cuisine_plaques + cuisine_hotte@1", "0": "canape_use>n", "9": "meuble_tele", "K": "=air", "X": "=air", "Z": "cartons_archives", "&": "=air", "J": "=air", "5": "=air", "y": "=air"}


def logis(alea, garder=0.35):
    """Légende d'un étage : la moitié des meubles à fouiller deviennent du simple mobilier (sinon tout se fouille)."""
    return {k: SIMPLE[k] if k in SIMPLE and alea.random() > garder else e for k, e in LOGIS.items()}


def rez(plan):
    l = plan.strip("\n").split("\n")
    r = ["##oo###D###oo###hh##"]
    for i in range(14):
        c = l[i].ljust(13, ".")[:13]
        r.append("#" + c + ("d" if i == 7 else "+") + HALL[i] + "#")
    return "\n".join(r + ["#OOOO#DD#OOOO##DD###"])


def immeuble(v, alea, commerce, palette, etages=3, balcon=True, plans=None, o={}):
    b = Ville(v, palette, 1, 2)
    P, ox, oz = b.P, b.ox, b.oz
    c = COMMERCES[commerce]
    P.update(porte_int="d:porte_motel", cloison="d:enduit_blanc")
    leg = dict(c["leg"])
    leg.update({"(": "papiers_au_sol", ")": "boite_lettres_pied", "!": ("l:t1_poussette", "l:t1_sacs_poubelle", "velo_abandonne")[int(alea.integers(2))]})
    N0 = b.etage(rez(c["plan"]), 0, 4, leg, sol=c["sol"], bas=1, dessous=0, bande=P["bas"], lampe="c:neon_plafond")
    v.boite(ox + 15, 0, oz + 1, ox + 18, 0, oz + 14, "smooth_stone")
    N, y = [N0], 5
    toits = o.get("toit") or (ARDOISE, ARDOISE, TUILE_GRISE)[int(alea.integers(3))]
    P.update(toits)
    allege = P["cadre"] if alea.random() < 0.7 else None             # sous les fenêtres : pierre d'appui, ou mur nu
    simple = alea.random() < 0.4                                     # fenêtres simples ou par paires
    choix = list(plans or alea.permutation(list(ETAGES)))
    for i in range(etages):
        t = ETAGES[choix[i % len(choix)]]
        if balcon and i in (0, 2) and etages > 1:                    # portes-fenêtres au premier et au troisième
            l = t.strip("\n").split("\n")
            l[-1] = "##oo###PB##BP###oo##" if not simple else "##o##o##P##B##o##o##"
            l[-2] = l[-2][:7] + ".." + l[-2][9:11] + ".." + l[-2][13:]
            t = "\n".join(l)
        elif simple:
            t = "\n".join(t.strip("\n").split("\n")[:-1] + ["##o##o##o##o##o##o##"])
        N.append(b.etage(t, y, 3, logis(alea), sol=PARQUETS[int(alea.integers(4))], bande=P["cadre"] if i == 0 else None, allege=allege,
                         dedans=PAPIERS[int(alea.integers(5))], cloison=PAPIERS[int(alea.integers(5))]))
        q = N[-1]
        for x0, z0, x1, z1, s in ((6, 1, 8, 4, "d:carrelage_blanc"), (11, 9, 18, 14, "d:linoleum_gris" if alea.random() < 0.5 else "d:carrelage_blanc"), (15, 1, 18, 7, "smooth_stone")):
            v.boite(ox + x0, y, oz + z0, ox + x1, y, oz + z1, s)
        y += 4
    ya = y
    K = b.etage(COMBLES, ya, 3, logis(alea, 0.25), sol="spruce_planks", mur=P["toit_plein"], dedans="d:enduit_blanc", bande=P["cadre"], casse=0.12)
    N.append(K)
    v.boite(ox + 15, ya, oz + 2, ox + 18, ya, oz + 7, "smooth_stone")
    v.boite(ox + 7, ya, oz + 9, ox + 11, ya, oz + 12, "d:carrelage_blanc")
    for z in range(1, 15):                                           # murs coupe-feu en maçonnerie
        for x in (ox - 1, ox + 20):
            for k in range(0, 5):
                v.pose(x, ya + k, oz + z, P["mur"])
    # escalier commun
    niv = [0] + [5 + 4 * i for i in range(etages + 1)]
    for i in range(len(niv) - 1):
        H = niv[i + 1] - niv[i]
        b.escalier(15, 7, niv[i], H, "north", 2, premier=i == 0, fond=0 if H == 5 else (1 if i < len(niv) - 2 else 0))
    b.garde({"y": ya, (17, 6): "n", (18, 6): "n", (16, 5): "e"})
    # façades : bandeau, appuis, corniche, devanture
    for x in range(20 + 2):
        for z in (oz - 1, oz + 16):
            v.pose(ox - 1 + x, ya, z, P["cadre"])
    b.corniche(N[-2], ya, faces=("south", "north"))
    b.chainage(N0, 2, ya - 1)
    e = c["enseigne"]
    for x in range(0, 14):                                           # devanture en bois : bandeau, piliers et corniche
        v.pose(ox + x, 4, oz + 16, e)
        v.pose(ox + x, 5, oz + 17, avec("dark_oak_slab" if "planks" in e else P["dalle"], type="bottom"))
    for x in (0, 5, 8, 13):
        for k in range(1, 4):
            v.pose(ox + x, k, oz + 16, e)
    if balcon and etages > 1:
        for i in (0, 2):
            if i < etages:
                b.balcon(ox + 6, ox + 13, 5 + 4 * i, oz + 16, "south", 1)
    # toit
    haut = b.toit_rue(K, ya, 4)
    for x, l in ((2, 1), (7, 1), (11, 1), (16, 1)):
        b.lucarne(x, 14, ya, "south", l)
    for x, l in ((2, 1), (7, 1), (11, 1), (16, 2)):
        b.lucarne(x, 1, ya, "north", l)
    b.fondations(N0)
    b.user(2, ya - 1, 0.04)
    if commerce == "pharmacie" and v.libre(ox + 13, 3, oz + 17):
        v.meuble(ox + 13, 3, oz + 17, "croix_pharmacie", "south")
    v.entree(ox + 6, oz + 17, "south", 1)
    v.entree(ox + 15, oz + 17, "south", 1, principale=False)
    b.finir(total=22 + 3 * etages, niveau=c.get("niveau", 1))
    return b


_L = [("boulangerie", ("creme_blanc", "sable_blanc", "beige_blanc", "terre_blanc"), 3), ("pharmacie", ("blanche_gris", "creme_gris", "gris_vert", "gris_blanc"), 3),
      ("cafe", ("brique_blanc", "creme_pierre", "beige_blanc", "claire_pierre"), 2), ("epicerie", ("gris_vert", "brique_gris", "sable_blanc", "gris_blanc"), 3),
      ("coiffeur", ("sable_blanc", "blanche_gris", "creme_pierre", "claire_gris"), 2), ("librairie", ("creme_pierre", "brique_blanc", "gris_vert", "pierre_beige"), 4),
      ("vetements", ("beige_blanc", "creme_blanc", "blanche_gris", "gris_blanc"), 3), ("armurerie", ("creme_gris", "brique_gris", "pierre_beige", "terre_blanc"), 2), ("laverie", ("claire_gris", "creme_blanc", "brique_gris", "sable_pierre"), 3)]
for _nom_c, _pal, _et in _L:
    def _f(v, alea, o, c=_nom_c, pal=_pal, et=_et):
        immeuble(v, alea, c, o.get("palette", pal[int(alea.integers(len(pal)))]), et, balcon=alea.random() < 0.75, o=o)
    batiment("ville_immeuble_" + _nom_c, "immeuble", (22, 5 + 4 * _et + 12, 20), niveau=COMMERCES[_nom_c].get("niveau", 1), zones=("tcherno", "valmont", "clairval", "belcourt"), cave=3,
             note="immeuble mitoyen (se colle à ses voisins à l'est et à l'ouest) : %s au rez-de-chaussée, %d étages d'appartements, chambres sous les toits" % (_nom_c, _et))(_f)
