"""École : barre de classes sur deux niveaux, préau, gymnase accolé, cantine, salle des maîtres, bibliothèque. Les classes ont été abandonnées en plein cours, le gymnase a servi d'hôpital de fortune."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "a": "pupitre_ecole + =air", "b": "chaise_ecole", "z": "chaise_bois_renversee", "e": "l:t1_bureau_ecolier", "j": "bureau_travail", "c": "chaise_bureau", "W": "tableau_blanc@1", "n": "tableau_liege@1",
    "r": "bibliotheque", "R": "bibliotheque_renversee", "L": "l:t1_bibliotheque", "J": "l:t1_coffre_jouets", "k": "l:t1_cartable", "v": "papiers_au_sol", "V": "casiers_ecole", "Z": "l:t1_vestiaire",
    "t": "toilettes", "l": "lavabo_colonne", "M": "l:t1_chariot_menage", "K": "classeur_metal", "y": "l:t1_classeur_metal", "u": "cuisine_meuble_bas", "w": "cuisine_evier", "q": "cuisine_plaques + cuisine_hotte@1",
    "f": "l:t2_frigo", "F": "l:t2_congelateur_coffre", "N": "table_cuisine", "H": "chaise_ecole", "g": "comptoir_accueil", "C": "canape_use", "T": "table_basse", "X": "l:t1_distributeur_snacks",
    "p": "plante_morte", "m": "lit_camp_militaire", "S": "l:t3_sac_secours", "Y": "paravent_hopital", "I": "l:t2_sac_sport", "E": "l:t2_trousse_secours", "Q": "l:t1_fauteuil", "A": "l:t2_armoire",
    "1": "l:nourriture2_loot_nourriture_4", "2": "l:t2_etagere_conserves", "3": "photocopieur", "4": "l:t1_meuble_tv", "5": "=d:gravats[taille=moyen]", "[": "casiers_ecole_ouverts",
}
LEG = {k: e for k, e in LEG.items() if e}


def mod(l, p="++d+++++d++", f="#ooo#o#ooo#"):
    return {"l": [q[:11].ljust(11, ".") for q in l.split("/")], "p": p, "f": f}


# modules de 11 de large, 7 de profond (ligne 0 contre la fenêtre)
CL1 = mod("J..r.r..L../a.a.a.a.a./b.b.b.b.z./........k../a.e.a.a.a./b.b.b.b.b./...WW.jj...")
CL2 = mod("r.r.J...r../a.a.a.e.a./b.b.z.b.b./...v......./a.a.a.a.a./b.b.b.b.b./.WW..jj..k.")
CL3 = mod("rr..L..J..5/.a.a...a.a./.b.b...b.z./....v....../.a.a.a.e.R./.b.z.b...R./..WW.jj....", "++d++++d+++")
BIBLI = mod("rrr.rLr.rrr/.........../.r.r...r.r./.r.L...r.r./.r.r.R.r.r./.....R...../jj..NN..NN.", "+++d+++d+++")
MAITRES = mod("f..uwu.X.CC/........TT./NN.NN....CC/HH.HH....../.........p./K.y.K..3.../........n..", "++d+++++d++")
DIREC = mod("K.y.+pCC.Q./....+....../.jj.+.TT.../..c.+....../v...+.jj..K/....d.c..../K.A.+......", "++d++++d+++")
SANIT = mod("t+t+t+t+t+t/.+.+.+.+.+./d+d+d+d+d+d/.........../l.l.l.l.l.M/.........../...........", "+++d+++d+++", "#hhh#h#hhh#")
CANT = mod("NN.NN.NN.NN/HH.HH.HH.HH/.........../NN.NN.NN.NN/HH.zH.HH.HH/.........../...........", "++__+++__++")
CUIS = mod("wuqqu.f.F../........F../.uuuu....../.........2./gggg.ggg.../.........../..1........", "++d+++++d++", "#hhh#h#hhh#")
HALL = mod(".........../.p.......p./.........../V[.......[V/.........../.........../[Z.......V[", "___________", "#OO#DD##OO#")
PSY = mod("J...+.t+t+t/....+.d+d+d/NN..+....../HH..+l.l.l./....++++d++/....d....../r.L.+..V.VV", "++d++++d+++", "#ooo#h#hhh#")

G = {"fn": "#oo#", "n": ["....", "....", "....", "....", "....", "....", "....", "...."], "c": ["....", "....", "...."], "bc": "#o#"}


def plan(nord, sud, haut):
    g = dict(G, n=(["ssss"] * 4 if haut else ["...."] * 4) + ["....", "....", "....", "...."])
    d = dict(g)
    g.update(s=["++d+", "V..V", "....", "....", "V..Z", "....", "....", "V.VV"], fs="#oo#")
    d.update(s=["+d++", "M...", "....", "aa..", "....", "NN..", "....", "K..K"], fs="#oo#")
    d["s"] = ["+d++", "M...", "....", "....", "NN..", "....", "....", "K..K"]
    return barre(nord, sud, g, d, 11, 3, 7)


@batiment("ville_ecole", "public", (58, 22, 52), niveau=2, zones=("tcherno", "clairval", "valmont"), cave=3,
          note="école : deux niveaux de classes, gymnase au sud-est, cour et préau au sud-ouest (à clore d'une grille) ; façade d'entrée au sud")
def ecole(v, alea, o):
    b = Ville(v, o.get("palette", ("brique_blanc", "beige_blanc", "blanche_gris", "claire_pierre")[int(alea.integers(4))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="d:porte_maison", sol="d:linoleum_gris", lampe="c:neon_plafond")
    P["porte_int"] = "dark_oak_door"
    r = plan([CUIS, SANIT, CL1], [CANT, HALL, DIREC], False)
    R = b.etage("\n".join(r), 0, 4, butin(LEG, alea, 0.6), bas=1, bande=P["bas"], dedans="d:beton_peint_vert", cloison="d:beton_peint_vert")
    e = plan([CL2, BIBLI, CL3], [CL1, PSY, MAITRES], True)
    E = b.etage("\n".join(e), 5, 4, butin(LEG, alea, 0.6), bande=P["cadre"], allege=P["cadre"], sol="d:linoleum_vert", dedans="d:beton_peint_bleu", cloison="d:beton_peint_bleu")
    L = R["W"]
    for x in (1, L - 5):
        b.escalier(x, 7, 0, 5, "north", 2, premier=True)
        b.garde({"y": 5, (x + 2, 5): "n", (x + 3, 5): "n"})
    b.terrasse(E, 10, "smooth_stone", 1, P["dalle"], P["mur"])
    b.chainage(R, 2, 9)
    # gymnase accolé au sud-est
    zg = oz + R["D"]
    GYM = ["#" + "." * 20 + "#" for _ in range(24)]
    gx = L - 22
    g = ["#" * 9 + "dddd"[:2] + "#" * 11] + GYM + ["#OOOOOO##DDDD##OOOOOO#"[:22]]
    g[0] = "#########__###########"
    for i in (3, 4, 8, 9, 13, 14, 18, 19):
        g[i + 1] = "o" + g[i + 1][1:-1] + "o"
    g[4] = g[4][0] + ".mm..m..Y.........."[:20].ljust(20, ".") + g[4][-1]
    lit = {2: "..m..m..m.....YY....", 3: "..m..m..m...........", 6: "..m..m.....m..m...S.", 7: "..m..m.....m..m.....", 10: ".......m..m..m......", 11: ".E.....m..m..m....I.", 15: "..............YY..k.", 20: ".I...........5......"}
    for i, q in lit.items():
        g[i + 1] = g[i + 1][0] + q + g[i + 1][-1]
    v2 = Ville(v, P, ox + gx, zg - 1 + 1)
    v2.P = P
    GY = v2.etage("\n".join(g), 0, 7, LEG, sol="d:parquet_clair", bas=2, bande=P["bas"], fenetre=(4, 6), dedans="d:lambris_blanc", plafond="spruce_planks", lampe="c:neon_plafond")
    X0 = ox + gx
    for x in range(1, 21):                                           # tracés du terrain
        for z in (2, 13, 24):
            v.pose(X0 + x, 0, zg + z, "d:marquage_blanc" if z != 13 else "d:marquage_jaune")
    for z in range(2, 25):
        for x in (1, 20):
            v.pose(X0 + x, 0, zg + z, "d:marquage_blanc")
    for z, f in ((2, "south"), (24, "north")):                      # paniers de basket
        for y in (1, 2):
            if v.libre(X0 + 10, y, zg + z):
                v.pose(X0 + 10, y, zg + z, "d:poteau_basket[facing=%s]" % f)
        v.pose(X0 + 10, 3, zg + z, "d:panier_basket[facing=%s]" % f)
    v2.terrasse(GY, 8, "d:tole_grise", 1, P["dalle"], P["cadre"], corniche=False)
    v2.chainage(GY, 3, 8)
    v.boite(X0 + 9, 1, zg - 1, X0 + 10, 3, zg, "air")
    v.boite(X0 + 9, 0, zg - 1, X0 + 10, 0, zg, "smooth_stone")
    # préau et cour
    for x in range(2, 24):
        for z in range(1, 6):
            v.pose(ox + x, 5, zg + z, avec("smooth_stone_slab", type="bottom"))
    for x in (3, 8, 13, 18, 23):
        b.colonne(ox + x, zg + 5, 1, 4, P["cadre"])
    v.boite(ox + 1, 0, zg + 1, ox + gx - 3, 0, zg + 20, "gray_wool")
    v.boite(ox + 1, 0, zg + 1, ox + gx - 3, 0, zg + 6, "smooth_stone")
    for x, z in ((6, 11), (20, 14)):
        v.pose(ox + x, 0, zg + z, "grass_block")
        for y in range(1, 5):
            v.pose(ox + x, y, zg + z, "oak_log")
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for y in (4, 5, 6):
                    if abs(dx) + abs(dz) + abs(y - 5) <= 3 and v.libre(ox + x + dx, y, zg + z + dz):
                        v.pose(ox + x + dx, y, zg + z + dz, "oak_leaves[persistent=true]")
    v.pose(ox + 14, 1, zg + 9, "d:banc_parc[facing=south]")
    v.pose(ox + 10, 1, zg + 9, "d:banc_parc[facing=south]")
    for z in range(9, 17):                                           # marelle et lignes
        v.pose(ox + 26, 0, zg + z, "d:marquage_blanc" if z % 2 else "gray_wool")
    b.fondations(R)
    v2.fondations(GY)
    b.user(2, 9, 0.04)
    v.entree(ox + 24, zg + 3, "south", 1)
    v.entree(X0 + 9, zg + 28, "south", 1, principale=False)
    b.niv += v2.niv[:0]
    b.finir(total=36, niveau=2)
