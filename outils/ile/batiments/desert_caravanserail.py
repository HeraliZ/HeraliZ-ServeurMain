"""Caravansérail de Mirage : portail en iwan, cour à bassin, galeries d'arcades sur deux niveaux, écuries, forge, taverne, douze chambres à l'étage."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import JARRE, JARRE_M, LAMPE, Etage, Mat  # noqa: E402
from _degats import mur_ouvert, trou_toit  # noqa: E402
from _desert import batiment  # noqa: E402
from volume import Volume  # noqa: E402

PS, DAL = "d:pierre_sable", "d:pierre_sable_dalle[type=bottom]"
M = Mat("d:brique_crue", "d:brique_crue_usee", PS, "sable", "d:pierre_sable_mur", "d:pierre_sable_dalle", "d:pierre_sable_escalier", PS)


# ------------------------------------------------------------------------------------------------ chambres de voyageurs : 5 de large, 4 de fond, porte au sud
def chambre(v, x, z, y, genre, cote, alea):
    """(x, z) : coin nord-ouest de l'intérieur une fois tournée ; cote : côté de la porte (south, east, west)."""
    w = Volume(5, 4, 4, nom=genre)
    q = {"south": 0, "west": 1, "north": 2, "east": 3}[cote]
    m, c, b = w.meuble, w.conteneur, w.pose
    if genre == "simple":
        m(0, 1, 1, "lit_simple", "south"); m(1, 1, 0, "table_chevet", "south"); c(4, 1, 0, "t2_malle", "south"); D.tapis(w, 2, 1, 3, 2, 1, "kilim"); m(4, 1, 2, "chaise_bois", "west")
    elif genre == "double":
        m(1, 1, 1, "lit_double", "south"); m(0, 1, 0, "table_chevet", "south"); c(3, 1, 0, "t1_table_chevet", "south"); m(4, 1, 2, "etagere_poteries", "west"); D.tapis(w, 1, 2, 3, 2, 1, "berbere")
    elif genre == "dortoir":
        m(0, 1, 1, "lit_superpose_bois", "south"); m(2, 1, 1, "lit_superpose_bois", "south"); c(4, 1, 0, "t2_sac_randonnee", "south"); m(4, 1, 2, "chaise_bois_renversee", "west")
    elif genre == "marchand":
        m(0, 1, 0, "rouleaux_tapis", "south"); m(1, 1, 0, "rouleaux_tapis", "south"); c(2, 1, 0, "t2_coffre_bois", "south"); m(3, 1, 0, "sacs_epices", "south"); b(4, 1, 0, "d:jarre[taille=grand]")
        c(4, 1, 2, "t2_valises_anciennes", "west")
    elif genre == "blesse":
        m(1, 1, 1, "lit_defait", "south"); m(3, 1, 0, "pied_perfusion", "south"); c(4, 1, 0, "soins1_loot_medical_1", "south"); m(0, 1, 0, "table_chevet", "south"); b(3, 1, 2, "d:jonchee[taille=moyen]")
    elif genre == "vide":
        b(1, 1, 1, "d:gravats[taille=moyen]"); m(3, 1, 1, "lit_simple", "south"); c(4, 1, 0, "t1_valise_ouverte", "south")
    elif genre == "registre":
        m(2, 1, 1, "bureau_travail", "north"); m(1, 1, 0, "chaise_bureau", "south"); m(4, 1, 0, "bibliotheque", "south"); c(3, 1, 0, "t1_classeur_metal", "south")
    b(2, 3, 1, "d:lanterne_orientale[pose=plafond]")
    v.coller(w, x, y, z, q)
    v.avis += ["chambre %s : %s" % (genre, a) for a in w.avis]


@batiment("desert_caravanserail", "desert", (43, 21, 46), niveau=3, zones=("mirage",), cave=3, variantes=2, unique=True,
          note="caravansérail : portail en iwan, cour à bassin, arcades sur deux niveaux, écuries, forge, taverne, chambres à l'étage")
def desert_caravanserail(v, alea, o):
    mur = M.mur
    X, Zz = 3, 3
    v.boite(X, -3, Zz, X + 36, -1, Zz + 36, PS)
    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", "d:porte_cloutee_sombre"), "K": ("fen", "claustra", 1, 2), "k": ("fen", "moucharabieh", 2, 1), "V": ("vide", 3), "v": ("vide", 2),
           "A": ("arc2", "sable"), "P": ("bloc_mur", PS, 1, 3), "L": LAMPE, "J": JARRE, "j": JARRE_M, "O": ("col", "stripped_spruce_log"), "R": ("b", "d:balustrade_bois"),
           "B": ("b", "hay_block"), "F": ("b", "oak_fence"), "g": ("b", "oak_fence_gate[facing=west]")}
    # ------------------------------------------------------------------ rez-de-chaussée
    nord = ["##K######K###K####K#K####K###K####K##",
            "#a..b#c.c.....%e.e.e..%G..H..x.#h..i#",
            "#....#........%.......%........#....#",
            "#....d........%.......%.....I..d....#",
            "#j...#....c...%L..J..L%f.......#b...#",
            "#%%d%##%%%VV%%#%%VVV%%#%%VV%%%##%d%%#"]
    sud = ["#%d%%##%%d%%%%#VVVVV#%%%%d%%##%%d%%%#",
           "#1.1.#2..3..45#.....#6..7..8.#l..m..#",
           "#....#........#.....#........#......#",
           "#....d.t..t...d.....d..y.y...d..n...#",
           "#z...#9..L...0#.....#L.......#p....q#",
           "##K####K####K##VVVVV##K####K####K#K##"]
    corps = []
    for r in range(6, 31):
        w = "#%%%%#" if r in (11, 18, 25) else "#....#"
        e = "#%%%%#" if r in (11, 18, 25) else "#....#"
        if r in (8, 14, 21, 28):
            w, e = w[:5] + "d", "d" + e[1:]
        if r in (8, 21):
            w, e = "K" + w[1:], e[:5] + "K"
        if r in (9, 27):
            m_ = "PAAPAAP#VVV#PAAPAAP"
        elif 9 < r < 27:
            k = "P" if r in (12, 15, 21, 24) else "#" if r in (16, 20) else "V" if r in (17, 18, 19) else "A"
            m_ = k + "~" * 17 + k
        else:
            m_ = "," * 19
        corps.append(list(w + ",,," + m_ + ",,," + e))

    def mettre(r, c, t):
        for i, ch in enumerate(t):
            corps[r - 6][c + i] = ch
    for r in (12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24):                          # écuries à l'est : stalles ouvertes sur la galerie
        mettre(r, 31, "F" if r not in (14, 21) else "g")
    for r in (12, 16, 17, 19, 23, 24):
        mettre(r, 35, "B")
    for r, c in ((7, 7), (7, 29), (29, 7), (29, 29), (18, 7), (18, 29), (7, 18), (29, 18)):
        mettre(r, c, "L")
    leg = dict(com, **{
        "a": ("m", "etagere_archives_vide", "south"), "b": ("b", "barrel[facing=up]"), "c": ("m", "etal_bois", "south"), "e": ("m", "etagere_archives", "south"), "f": ("c", "t2_sacs_grain", "north"),
        "h": ("m", "etagere_poteries", "south"), "i": ("c", "t2_tonneau", "south"), "x": ("c", "t1_palette_cartons", "south"), "G": ("c", "t2_etagere_garage", "south"), "H": ("c", "t3_etagere_garage_penchee", "south"), "I": ("c", "t2_etagere_garage_tombee", "south"),
        "1": ("c", "t1_vestiaire", "south"), "2": ("m", "comptoir_accueil", "south"), "3": ("m", "bibliotheque", "south"), "4": ("c", "t1_classeur_metal", "south"), "5": ("m", "lampadaire_salon", "south"),
        "t": ("m", "table_plateau", "south"), "9": ("m", "banquette_orientale", "north"), "0": ("m", "plante_morte", "north"), "z": ("m", "chaise_bois", "north"),
        "6": ("c", "t1_frigo_boissons", "south"), "7": ("m", "comptoir_accueil", "south"), "8": ("m", "etagere_poteries", "south"), "y": ("m", "table_cuisine", "south"), "l": ("c", "t2_cuisiniere_bois", "south"),
        "m": ("m", "cuisine_evier", "south"), "n": ("m", "table_cuisine", "south"), "p": ("c", "t2_etagere_conserves", "north"), "q": ("c", "t2_frigo", "north"),
    })
    Etage(v, X, Zz, 0, 4, "\n".join(nord + ["".join(l) for l in corps] + sud), leg, mur=mur, cloison=mur, sols=("d:carreaux_terre_cuite", "d:dallage_sable"), dehors="d:paves_medina", plafond="d:bois_palmier")
    v.boite(X + 32, 0, Zz + 12, X + 35, 0, Zz + 24, "d:sable_tasse")                   # écuries : terre battue
    # loge du portier (6-10), forge (12-17), sellerie (19-24), latrines (26-30) à l'ouest ; réserves à l'est
    for r, c, q, n, f in ((7, 2, "m", "lit_simple", "south"), (6, 4, "c", "t3_armoire_fusils", "west"), (10, 2, "m", "table_cuisine", "north"), (12, 4, "c", "t2_etabli", "west"), (17, 1, "c", "t2_caisse_outils", "north"),
                          (17, 4, "m", "touret_cable", "north"), (19, 1, "m", "portant_vetements", "south"), (19, 4, "c", "t2_machine_coudre", "west"), (24, 1, "m", "rouleaux_tapis", "north"), (24, 4, "c", "t2_sac_sport", "west"),
                          (26, 1, "m", "toilettes", "south"), (26, 3, "m", "toilettes", "south"), (30, 1, "m", "lavabo_colonne", "north"), (30, 3, "m", "douche", "north"),
                          (6, 32, "m", "etagere_archives_vide", "south"), (10, 32, "c", "t1_cartons_demenagement", "north"), (26, 32, "m", "etagere_archives", "south"), (30, 32, "c", "t2_caisse_ferme", "north")):
        (v.meuble if q == "m" else v.conteneur)(X + c, 1, Zz + r, n, f)
    v.boite(X + 1, 1, Zz + 13, X + 1, 1, Zz + 15, PS); v.pose(X + 1, 2, Zz + 14, "campfire[lit=false]")      # forge : foyer et conduit, enclume
    v.boite(X + 1, 2, Zz + 13, X + 1, 4, Zz + 13, PS); v.boite(X + 1, 2, Zz + 15, X + 1, 4, Zz + 15, PS); v.pose(X + 1, 4, Zz + 14, PS); v.pose(X + 3, 1, Zz + 15, "anvil[facing=north]")
    for r, c in ((6, 35), (30, 35), (10, 35)):
        v.pose(X + c, 1, Zz + r, "barrel[facing=up]")
    # ------------------------------------------------------------------ étage : chambres, galerie, salon au-dessus du portail
    pot = {(a, b) for a in (9, 27) for b in (9, 15, 21, 27)} | {(b, a) for a in (9, 27) for b in (9, 15, 21, 27)}
    U = []
    for r in range(37):
        l = ["^"] * 37
        for c in range(37):
            if r in (0, 36) or c in (0, 36) or (r in (5, 31) and 5 <= c <= 31) or (c in (5, 31) and 5 <= r <= 31):
                l[c] = "#"
            elif r < 5 or r > 31 or c < 5 or c > 31:
                l[c] = "."
            elif not (10 <= r <= 26 and 10 <= c <= 26):
                l[c] = ","
                if r in (9, 27) and 9 <= c <= 27 or c in (9, 27) and 9 <= r <= 27:
                    l[c] = "O" if (r, c) in pot else "R"
        U.append(l)
    for r in (6, 12, 18, 24, 30):
        for c in (1, 2, 3, 4, 32, 33, 34, 35):
            U[r][c] = "%"
    for r in (1, 2, 3, 4):
        for c in (5, 12, 18, 24, 31):
            U[r][c] = "%"
        for c in (5, 13, 23, 31):
            U[r + 31][c] = "%"
    for r in (9, 15, 21, 27):
        U[r][5] = U[r][31] = "d"
    for r in (9, 15, 21, 27, 3, 33):
        U[r][0] = U[r][36] = "k"
    for c in (8, 15, 21, 28):
        U[5][c], U[0][c] = "d", "k"
    for c in (9, 18, 27):
        U[31][c] = "d"
    for c in (3, 8, 28, 33):
        U[36][c] = "k"
    U[3][5] = U[3][31] = U[34][5] = U[34][31] = "d"                                   # les chambres d'angle passent par leur voisine
    Etage(v, X, Zz, 5, 3, "\n".join("".join(l) for l in U), com, mur=mur, cloison="d:enduit_blanc", sols=("d:bois_palmier", "d:bois_palmier"), plafond="d:bois_palmier")
    g = ["simple", "double", "dortoir", "marchand", "blesse", "simple", "double", "vide", "simple", "dortoir", "registre", "double"]
    alea.shuffle(g)
    k = 0
    for r in (7, 13, 19, 25):
        chambre(v, X + 1, Zz + r, 5, g[k], "east", alea)
        chambre(v, X + 32, Zz + r, 5, g[k + 1], "west", alea)
        k += 2
    for c in (6, 13, 19, 25):
        chambre(v, X + c, Zz + 1, 5, g[k], "south", alea)
        k += 1
    for x, z, n, f in ((1, 1, "armoire_chambre", "south"), (34, 2, "lit_double", "south"), (1, 34, "lit_simple", "north"), (34, 35, "canape_use", "north"), (8, 33, "table_plateau", "south"),
                       (7, 35, "banquette_orientale", "north"), (8, 35, "banquette_orientale", "north"), (26, 35, "metier_a_tisser", "north"), (14, 33, "bibliotheque", "east"), (22, 33, "bibliotheque", "west"), (18, 33, "table_plateau", "south")):
        v.meuble(X + x, 6, Zz + z, n, f)
    v.conteneur(X + 1, 6, Zz + 32, "t2_armoire", "south"); v.conteneur(X + 35, 6, Zz + 33, "t2_commode", "west"); v.conteneur(X + 11, 6, Zz + 33, "t1_tas_vetements", "north"); v.conteneur(X + 14, 6, Zz + 34, "t3_coffre_chasse", "east")
    D.tapis(v, X + 16, Zz + 33, X + 20, Zz + 34, 6, "berbere")
    # ------------------------------------------------------------------ escaliers des galeries (deux, en face l'un de l'autre), puis toit
    v.volee(X + 6, 1, Zz + 20, "north", 5, M.esc, sous=PS)
    v.volee(X + 30, 1, Zz + 16, "south", 5, M.esc, sous=PS)
    for z in range(17, 21):
        v.pose(X + 7, 6, Zz + z, M.muret)
    for z in range(16, 20):
        v.pose(X + 29, 6, Zz + z, M.muret)
    v.pose(X + 6, 6, Zz + 20, M.muret); v.pose(X + 30, 6, Zz + 16, M.muret)
    for a, b, c, d in ((0, 0, 36, 8), (0, 28, 36, 36), (0, 0, 8, 36), (28, 0, 36, 36)):
        v.boite(X + a, 10, Zz + b, X + c, 10, Zz + d, "d:enduit_sable")
    v.murs(X + 9, 9, Zz + 9, X + 27, 9, Zz + 27, "stripped_spruce_log[axis=x]"); v.murs(X + 9, 10, Zz + 9, X + 27, 10, Zz + 27, DAL)
    v.murs(X, 10, Zz, X + 36, 10, Zz + 36, mur)
    D.parapet(v, X, Zz, X + 36, Zz + 36, 11, M, "merlons")
    v.volee(X + 6, 6, Zz + 22, "south", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")
    # ------------------------------------------------------------------ iwans sur la cour : 3 de large, 5 de haut
    for r, axe in ((9, "x"), (27, "x"), (9, "z"), (27, "z")):
        for a in (16, 20):
            p = (X + a, Zz + r) if axe == "x" else (X + r, Zz + a)
            v.boite(p[0], 0, p[1], p[0], 10, p[1], PS)
        for a in (17, 18, 19):
            p = (X + a, Zz + r) if axe == "x" else (X + r, Zz + a)
            v.vide(p[0], 1, p[1], p[0], 4, p[1])
            f = ("west" if a == 17 else "east") if axe == "x" else ("north" if a == 17 else "south")
            v.pose(p[0], 4, p[1], "air" if a == 18 else "d:pierre_sable_escalier[facing=%s,half=top]" % f)
            v.pose(p[0], 5, p[1], "d:pierre_sable_frise")
    # ------------------------------------------------------------------ cour : bassin, palmiers, bivouac d'un convoi
    v.boite(X + 14, 0, Zz + 10, X + 22, 0, Zz + 26, "d:dallage_sable")
    D.bassin(v, X + 15, Zz + 14, X + 21, Zz + 18, 0, bord=PS, fond="d:zellige_vert")
    v.boite(X + 18, 0, Zz + 16, X + 18, 1, Zz + 16, PS); v.pose(X + 18, 2, Zz + 16, "d:pierre_sable_mur"); v.pose(X + 18, 3, Zz + 16, DAL)
    for x, z, h in ((12, 12, 8), (24, 13, 9)):
        v.pose(X + x, 0, Zz + z, "grass_block")
        D.palmier(v, X + x, 1, Zz + z, h, alea)
    v.conteneur(X + 23, 1, Zz + 22, "vehicules_pick_up", "west")
    v.pose(X + 13, 1, Zz + 22, "campfire[lit=false]"); v.meuble(X + 11, 1, Zz + 25, "tente_igloo", "south")
    v.conteneur(X + 15, 1, Zz + 24, "t3_jerricans_essence", "north"); v.conteneur(X + 11, 1, Zz + 21, "t2_materiel_camping", "east"); v.meuble(X + 14, 1, Zz + 21, "chaise_bois", "west")
    # ------------------------------------------------------------------ portail : avant-corps, iwan, tourelles d'angle
    z0 = Zz + 36
    v.boite(X + 12, -3, z0, X + 24, 14, z0 + 2, mur)
    v.boite(X + 11, -3, z0 - 1, X + 11, 14, z0 + 2, PS); v.boite(X + 25, -3, z0 - 1, X + 25, 14, z0 + 2, PS)
    v.vide(X + 15, 1, z0 + 1, X + 21, 8, z0 + 2)                                       # voussure ouverte sur la rue
    for z in (z0 + 1, z0 + 2):
        for i, (a, b) in enumerate(((15, 21), (16, 20))):
            v.pose(X + a, 8 + i, z, "d:pierre_sable_escalier[facing=west,half=top]"); v.pose(X + b, 8 + i, z, "d:pierre_sable_escalier[facing=east,half=top]")
            v.vide(X + a + 1, 8 + i, z, X + b - 1, 8 + i, z)
    z = z0 + 2
    for y in range(0, 9):
        v.pose(X + 14, y, z, PS); v.pose(X + 22, y, z, PS)
    for a, y in ((14, 9), (15, 9), (15, 10), (16, 10), (17, 10), (18, 10), (19, 10), (20, 10), (21, 10), (21, 9), (22, 9)):
        v.pose(X + a, y, z, PS)
    v.boite(X + 13, 12, z, X + 23, 12, z, "d:pierre_sable_frise")
    v.boite(X + 13, 1, z, X + 13, 11, z, "d:pierre_sable_frise"); v.boite(X + 23, 1, z, X + 23, 11, z, "d:pierre_sable_frise")
    v.boite(X + 15, 1, z0, X + 21, 9, z0, mur)                                         # fond de l'iwan : porte, frise, fenêtres hautes
    v.vide(X + 17, 1, z0, X + 19, 4, z0)
    for x, f in ((17, "west"), (19, "east")):
        v.pose(X + x, 4, z0, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    v.boite(X + 16, 1, z0, X + 16, 4, z0, PS); v.boite(X + 20, 1, z0, X + 20, 4, z0, PS); v.boite(X + 16, 5, z0, X + 20, 5, z0, "d:zellige_vert")
    for x in (17, 18, 19):
        D.fenetre(v, X + x, 7, z0, "south", "moucharabieh", 2)
    v.boite(X + 11, 15, z0 - 1, X + 25, 15, z0 + 2, PS)
    for x in range(X + 11, X + 26):
        if (x - X) % 3 != 1:
            v.pose(x, 16, z0 + 2, mur); v.pose(x, 17, z0 + 2, DAL)
        v.pose(x, 16, z0 - 1, M.muret)
    v.boite(X + 12, 11, z0 - 1, X + 24, 14, z0 - 1, mur)
    for x in (15, 21):
        v.pose(X + x, 3, z0 + 1, "d:lanterne_orientale_murale[facing=%s]" % ("east" if x == 15 else "west"))
    for cx, cz in ((X, Zz), (X + 36, Zz), (X, Zz + 36), (X + 36, Zz + 36)):           # tourelles rondes pleines aux angles
        for x in range(cx - 3, cx + 4):
            for zz in range(cz - 3, cz + 4):
                if math.hypot(x - cx, zz - cz) <= 2.4 and not (X < x < X + 36 and Zz < zz < Zz + 36):
                    v.boite(x, -3, zz, x, 1, zz, PS); v.boite(x, 2, zz, x, 12, zz, mur); v.pose(x, 13, zz, DAL)
    D.socle(v, X, Zz, X + 36, Zz + 36, M, 1)
    D.user(v, 0, 1, 0, 42, 14, 45, M, 0.08)
    v.boite(X + 15, 0, z0 + 1, X + 21, 0, z0 + 2, "d:dallage_sable")
    v.entree(X + 18, z0 + 4)
    v.vide(X + 18, 1, Zz, X + 18, 2, Zz); v.porte(X + 18, 1, Zz, "d:porte_cloutee_sombre", "north"); v.entree(X + 18, Zz - 1, "north", principale=False)      # porte de service au nord
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, X + 34, Zz + 16, 3, percer=2), lambda: mur_ouvert(v, X, 1, Zz + 21, "west", 4, 4), lambda: trou_toit(v, X + 10, Zz + 3, 2.6))
