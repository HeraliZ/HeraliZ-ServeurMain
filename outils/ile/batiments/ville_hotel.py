"""Grand hôtel : façade de pierre et de crépi, marquise, balcons, combles d'ardoise. Réception, salon, restaurant et cuisine en bas ; trois étages de chambres avec salle de bain ; suites et lingerie
sous les toits. Des clients s'y sont enfermés : barricades au deuxième étage."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "L": "lit_double", "z": "lit_defait", "n": "table_chevet", "N": "l:t1_table_chevet", "A": "armoire_chambre", "a": "l:t2_armoire", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "3": "l:t1_meuble_vasque",
    "y": "douche", "b": "baignoire", "j": "bureau_chambre", "c": "chaise_bois", "F": "fauteuil_use", "V": "l:t2_valise", "v": "l:t2_valises_anciennes", "1": "l:t1_valise_ouverte", "w": "armoire_renversee",
    "g": "comptoir_accueil", "K": "classeur_metal", "C": "canape_use", "T": "table_basse", "p": "plante_pot", "q": "plante_morte", "r": "bibliotheque", "R": "l:t1_bibliotheque", "m": "table_cuisine",
    "H": "chaise_bois", "J": "chaise_bois_renversee", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "e": "cuisine_evier", "Q": "cuisine_plaques + cuisine_hotte@1", "f": "l:t2_frigo", "Z": "l:t2_congelateur_coffre",
    "E": "l:t2_etagere_conserves", "I": "tabouret_bar", "k": "=d:rayonnage_boutique", "S": "l:t1_caisses_biere", "Y": "l:t1_lave_linge", "M": "machine_a_laver", "X": "l:t1_panier_linge", "U": "l:t1_chariot_menage",
    "5": "etagere_archives_vide", "6": "papiers_au_sol", "7": "=d:gravats[taille=petit]", "8": "l:t1_tas_vetements", "9": "l:t2_sac_randonnee", "&": "l:nourriture2_loot_nourriture_4", "$": "l:t2_buffet",
}


def mod(l, p="++d+++", f="##oo##"):
    return {"l": [q[:6].ljust(6, ".") for q in l.split("/")], "p": p, "f": f}


CH = [mod("nLLn.A/.LL.../..jj.c/++d++./yl.t+.", "+++++d"), mod("nLLn.F/.LL..a/...V../++d++./yl.t+.", "+++++d"), mod("AA.nLL/....LL/6..jj./.++d++/.+t.ly", "d+++++"),
      mod("n.zzN./..zz../1.8.c./++d++./bb.t+.", "+++++d"), mod("ww.nLL/ww..LL/...7../.++d++/.+t.3y", "d+++++"), mod("nLLnjj/.LL..c/q...../++d++./3y.t+.", "+++++d")]
BARR = mod("nLL.ww/.LL.ww/9.&.../++d++./yl.t+.", "+++++d")
LING = mod("55.55X/....../YM..MX/....../8U..55", "++d+++", "##hh##")
SUITE = mod("nLLn.A/.LL.../++d+../t.l+.F", "++++d+")
SUITE2 = mod("A.nLLn/...LL./..+d++/j.+l.t", "+d++++")
LING4 = mod("55.55X/....../YM..MX/.U..55", "++d+++", "##hh##")
VOLEE = {"fn": "#oo#", "n": ["....", "....", "....", "....", "....", "...."], "c": ["....", "....", "...."], "bc": "#o#"}
VOLEES = dict(VOLEE, n=["ssss", "ssss", "ssss", "ssss", "....", "...."])
ESC2 = {"fs": "#oo#"}


def plan(nord, sud, haut):
    e = VOLEES if haut else VOLEE
    s1 = dict(e, s=["++d+", "U..M", "....", "55.X", "+++_", "F.q."], fs="#oo#")
    s1["s"] = ["++d+", "U..M", "....", "....", "55..", "55.X"]
    s2 = dict(VOLEE, fn="#oo#", n=["nLL.", ".LL.", "....", "...j", "A..c", "++d+"], s=["++d+", "l..A", "t...", "....", ".LL.", "nLLn"], fs="#oo#")
    return barre(nord, sud, s1, s2, 6, 3, 5)


RDC = """
##oo###oo##hhhh###oo##oo##oo##oo##oo###
#....+uuQQ.eufZ+E.E.E+KK.jj+..........#
#....+.........+.....+...c.+.HmmH.....#
#....+..uuuu...+.....+.....+..mm.HmmH.#
#....+.........+S.S..+.r.r.+HJ........#
#....+u.....uu.+...*.+.....+..........#
#....++++d++++++++d+++++d+++...*......#
#..............d.......*...+.HmmH.....#
#...*.......*..+...........d..mm..mm..#
#..............+...........+.H..H..m..o
#+d+++++++++++++++....++++++.....HmmH.#
#t.+...k.k.k.k.p+....+ggggg+......HmmH#
#.t+..gggggg.g..+....+.....+HmmH...*..o
#l.+..IIIII.....+....+KK...+.mm.......o
#++++...........d..*.....g.+.H.mm.....#
#p......HH.H*...+....+...g.d...H......#
#CC.TT..mm.mm...+....+qCC.p+$$...q....#
##OO##OO##OO##OO##DDDD##OO##OO##OO##O##
"""


@batiment("ville_hotel", "public", (45, 36, 28), niveau=2, zones=("tcherno", "belcourt"), cave=3,
          note="grand hôtel : marquise au sud, terrasse possible devant ; réception, bar, restaurant, 30 chambres")
def hotel(v, alea, o):
    b = Ville(v, o.get("palette", ("sable_blanc", "creme_blanc", "gris_blanc")[int(alea.integers(3))]), 3, 4)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="d:porte_motel", sol="d:moquette_rouge", lampe="c:applique_laiton")
    P["lampe"] = "d:lampe_suspendue"
    R = b.etage(RDC, 0, 4, LEG, bas=1, bande=P["bas"], sol="d:parquet_sombre", dedans="d:enduit_sable", cloison="d:enduit_sable")
    b.sol(6, 1, 20, 5, 0, "d:carrelage_blanc")
    b.sol(17, 7, 26, 16, 0, "d:carrelage_damier")
    b.sol(1, 11, 2, 13, 0, "d:carrelage_blanc")
    N = [R]
    C = list(alea.permutation(6))
    ch = lambda i: CH[int(C[i % 6])]  # noqa: E731
    for i in range(3):
        l = plan([ch(i), ch(i + 1), LING if i == 0 else BARR, ch(i + 3)], [ch(i + 4), ch(i + 5), ch(i + 2), ch(i + 1)], True)
        q = b.etage("\n".join(l), 5 + 4 * i, 3, butin(LEG, alea, 0.45), bande=P["cadre"] if i == 0 else None, allege=P["cadre"] if i else None, dedans=("d:papier_peint_rayures", "d:papier_peint_vert", "d:papier_peint_fleurs")[i],
                    cloison=("d:papier_peint_rayures", "d:papier_peint_vert", "d:papier_peint_fleurs")[i], planches=0.12 if i == 1 else 0.02)
        for x0 in range(6, 34):                                      # carrelage des salles de bain
            for z in (4, 5, 11, 12):
                c = q["car"](x0, z)
                if c in "ytl3b":
                    for a in (-1, 0, 1):
                        if q["car"](x0 + a, z) in "ytl3b.":
                            v.pose(ox + x0 + a, 5 + 4 * i, oz + z, "d:carrelage_blanc")
        N.append(q)
    ya = 17
    g4 = dict(VOLEE, n=["ssss", "ssss", "ssss", "....", "...."], s=["++d+", "U..M", "....", "55..", "55.X"], fs="#oo#", bc="###")
    d4 = dict(VOLEE, n=[".LL.", "....", "...j", "A..c", "++d+"], s=["++d+", "l..A", "t...", ".LL.", ".LL."], fs="#oo#", bc="###")
    k = barre([SUITE, SUITE2, SUITE, SUITE2], [SUITE2, SUITE, LING4, SUITE], g4, d4, 6, 3, 4)
    k[0] = k[-1] = "".join("o" if i in (3, 8, 15, 22, 29, 35) else "#" for i in range(39))
    K = [" " * len(k[0])] + k + [" " * len(k[0])]
    Kn = b.etage("\n".join(K), ya, 3, butin(LEG, alea, 0.3), sol="d:moquette_rouge", mur=P["toit_plein"], bande=P["cadre"], dedans="d:papier_peint_rayures", cloison="d:papier_peint_rayures", casse=0.12)
    N.append(Kn)
    # escaliers
    niv = [0, 5, 9, 13, 17]
    for i in range(4):
        b.escalier(1, 7, niv[i], niv[i + 1] - niv[i], "north", 2, "d:pierre_sable_escalier", "smooth_stone", premier=i == 0, fond=1 if 0 < i < 3 else 0)
    b.garde({"y": ya, (3, 6): "n", (4, 6): "n", (2, 5): "e"})
    # façades
    b.chainage(R, 2, 16)
    for X, Z, n, c in b.coque(N[3]):
        v.pose(X, ya, Z, P["cadre"])
    b.corniche(N[3], ya)
    m = b.masque(N[3])
    b.croupes(m, ya + 1, 1, vider=False)
    h = b.masque(Kn)
    b.croupes(h, ya + 4, 4, dessus="smooth_stone")
    for i, x in enumerate((3, 8, 15, 22, 29, 35)):
        b.lucarne(x, 1, ya, "north")
        b.lucarne(x, len(k), ya, "south")
    zf = oz + R["D"] - 1
    for x0, x1 in ((7, 12), (14, 19), (21, 26)):                     # balcons du premier
        b.balcon(ox + x0, ox + x1, 5, zf, "south", 1)
    # marquise de l'entrée et enseigne verticale
    v.boite(ox + 16, 4, zf + 1, ox + 23, 4, zf + 4, P["cadre"])
    for x in (16, 23):
        b.colonne(ox + x, zf + 4, 0, 3, P["colonne"])
    v.boite(ox + 15, 0, zf + 1, ox + 24, 0, zf + 5, "smooth_stone")
    v.boite(ox + 18, 0, zf + 1, ox + 21, 0, zf + 5, "red_wool")
    for x in (17, 22):
        v.pose(ox + x, 3, zf + 1, "d:lanterne_fer[facing=south,pose=mur]")
    y = 25
    mot = "HOTEL"
    b.enseigne(mot, 10, ya + 11, R["D"] - 6, "snow_block", "red_concrete")
    for x in (11, 19, 27):
        v.boite(ox + x, ya + 8, oz + R["D"] - 7, ox + x, ya + 9, oz + R["D"] - 7, "stone_brick_wall")
    b.fondations(R)
    b.user(2, 16, 0.04)
    v.entree(ox + 19, zf + 5, "south", 1)
    b.finir(total=36, niveau=2)
