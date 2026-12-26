"""Vertigny : la ville de grands immeubles rendue à la forêt, à cheval sur la rivière.

Rive ouest : rue du quai, rue des Tilleuls, rue du Pont ; rive est : place centrale devenue forêt, rue inondée, île du figuier. Au-dessus, le réseau d'en haut : voie express, grue couchée,
arbres tombés, branches, passerelles : on traverse la ville sans toucher le sol."""
# ------------------------------------------------------------------------------------------------ voies : les portes sont celles de routes/reseau.json
VOIES = [
    {"classe": "avenue", "nom": "avenue", "points": [[332, 381], [358, 377], [388, 381], [418, 388], [447, 391], [470, 391], [492, 394], [516, 397], [540, 405], [560, 417], [574.9, 429.4]]},
    {"classe": "rue", "nom": "rue du quai", "points": [[449, 128], [451, 160], [451, 186], [448, 215], [446, 250], [444, 288], [446, 320], [444, 350], [439, 374], [436, 391]]},
    {"classe": "rue", "nom": "quai sud", "points": [[436, 391], [432, 413], [422, 437], [413, 461]]},
    {"classe": "rue", "nom": "rue du pont", "points": [[307, 267.4], [335, 270], [362, 279], [394, 288], [420, 291], [445, 290]]},
    {"classe": "rue", "nom": "rue des tilleuls", "points": [[390, 381], [394, 350], [393, 320], [394, 288], [393, 250], [391, 222], [393, 196], [398, 165], [406, 138]]},
    {"classe": "ruelle", "nom": "sous la voie", "points": [[393, 196], [420, 195], [451, 194]]},
    {"classe": "ruelle", "nom": "quai est", "points": [[488, 394], [487, 370], [485, 340], [487, 318], [490, 302]]},
    {"classe": "rue", "nom": "rue de l'est", "points": [[548, 411], [549, 390], [547, 362], [547, 330], [549, 308]]},
    {"classe": "rue", "nom": "rive est", "points": [[549, 308], [568, 303], [588, 292], [600, 272], [602, 248], [592, 222], [574, 204], [552, 192], [526, 187], [500, 189], [487, 190]]},
]

# ------------------------------------------------------------------------------------------------ immeubles : clé, nom, graine, coin nord-ouest (x, z), quarts, hauteur du plancher
TAILLES = {"vertigny_residence": (44, 62, 28), "vertigny_chantier": (52, 88, 44), "vertigny_art_deco": (40, 66, 40), "vertigny_banque": (40, 56, 42), "vertigny_tour_miroir": (34, 84, 34), "vertigny_hopital": (56, 56, 46),
           "vertigny_briques": (34, 50, 32), "vertigny_parking": (48, 36, 40), "vertigny_cinema": (40, 40, 54), "vertigny_bibliotheque": (50, 44, 50), "vertigny_tour_coupee": (38, 70, 38), "vertigny_hotel": (45, 58, 33),
           "vertigny_arbre": (60, 74, 58), "vertigny_grand_magasin": (50, 48, 46), "vertigny_administration": (52, 58, 44), "vertigny_penche": (52, 58, 32)}
IMMEUBLES = {
    "residence": ("vertigny_residence", 414, 144, 3, 70),
    "chantier": ("vertigny_chantier", 400, 196, 0, 70),
    "art_deco": ("vertigny_art_deco", 400, 242, 0, 70),
    "banque": ("vertigny_banque", 399, 297, 3, 70),
    "miroir": ("vertigny_tour_miroir", 402, 341, 0, 70),
    "hopital": ("vertigny_hopital", 341, 208, 3, 73),
    "briques": ("vertigny_briques", 357, 296, 3, 72),
    "parking": ("vertigny_parking", 340, 329, 2, 72),
    "cinema": ("vertigny_cinema", 372, 393, 2, 70),
    "bibliotheque": ("vertigny_bibliotheque", 322, 392, 2, 73),
    "coupee": ("vertigny_tour_coupee", 487, 201, 0, 70),
    "hotel": ("vertigny_hotel", 527, 147, 0, 73),
    "arbre": ("vertigny_arbre", 482, 229, 0, 70),
    "magasin": ("vertigny_grand_magasin", 550, 315, 1, 71),
    "administration": ("vertigny_administration", 496, 352, 2, 70),
    "penche": ("vertigny_penche", 506, 386, 3, 70),
}
DROITE = {"south": "west", "west": "north", "north": "east", "east": "south"}
GAUCHE = {b: a for a, b in DROITE.items()}


def tour(q, L, P, x, z):
    """Point (x, z) d'un volume l x p, après q quarts de tour dans le sens des aiguilles d'une montre."""
    for _ in range(q % 4):
        x, z, L, P = P - 1 - z, x, P, L
    return x, z


def monde(cle, x, y, z):
    """Point du repère d'un immeuble -> monde."""
    n, X, Z, q, Y = IMMEUBLES[cle]
    l, _, p = TAILLES[n]
    a, b = tour(q, l, p, x, z)
    return a + X, y + Y, b + Z


def local(cle, x, y, z):
    """Point du monde -> repère de l'immeuble (avant de le tourner)."""
    n, X, Z, q, Y = IMMEUBLES[cle]
    l, _, p = TAILLES[n]
    a, b = x - X, z - Z
    S = [(l, p)]
    for _ in range(q % 4):
        S.append((S[-1][1], S[-1][0]))
    for i in range(q % 4, 0, -1):
        a, b = b, S[i - 1][1] - 1 - a
    return a, y - Y, b


def vers_local(cle, face):
    for _ in range(IMMEUBLES[cle][3] % 4):
        face = GAUCHE[face]
    return face


# ------------------------------------------------------------------------------------------------ le réseau d'en haut : d'un point du monde à l'autre (x, y où l'on marche, z)
T_LIENS = {"vertigny_passerelle_1": (12, 18, 34), "vertigny_passerelle_2": (12, 18, 36), "vertigny_passerelle_3": (52, 18, 12), "vertigny_passerelle_4": (12, 20, 32), "vertigny_passerelle_5": (34, 20, 12),
           "vertigny_passerelle_6": (12, 16, 28), "vertigny_passerelle_7": (12, 16, 28), "vertigny_passerelle_8": (12, 16, 28), "vertigny_pont_racines": (20, 24, 44), "vertigny_grue_couchee": (96, 40, 22),
           "vertigny_figuier": (56, 76, 60), "vertigny_tronc_riviere": (92, 44, 40), "vertigny_tronc_toit": (66, 36, 36), "vertigny_tronc_ile": (34, 30, 66),
           "vertigny_tronc_tilleuls": (74, 36, 36), "vertigny_passerelle_9": (90, 26, 12), "vertigny_passerelle_10": (12, 24, 58), "vertigny_passerelle_11": (28, 16, 12)}
OUVRE = {}                                                             # clé d'immeuble -> ouvertures (repère de l'immeuble)


def ouvrir(cle, x, y, z, face, larg=4, haut=4):
    """Mur ouvert d'un immeuble, là où une liaison arrive (point et côté du monde)."""
    OUVRE.setdefault(cle, []).append([*local(cle, x, y, z), vers_local(cle, face), larg, haut])


def lien(nom, a, b, bas=4, **o):
    """Pose une liaison entre deux points du monde ; bas : place laissée dessous."""
    l, h, p = T_LIENS[nom]
    X, Z = min(a[0], b[0]) - (l - 1 - abs(a[0] - b[0])) // 2, min(a[2], b[2]) - (p - 1 - abs(a[2] - b[2])) // 2
    Y = min(a[1], b[1]) - bas
    return [nom, 0, X, Z, 0, {"y": Y, "chevauche": 1, "a": [a[0] - X, a[1] - Y, a[2] - Z], "b": [b[0] - X, b[1] - Y, b[2] - Z], **o}]


LIENS = [
    # rive ouest : la voie express dessert la résidence et le chantier ; de là, d'immeuble en immeuble jusqu'au parking
    lien("vertigny_passerelle_7", (427, 81, 183), (427, 81, 188), fleche=0.3), lien("vertigny_passerelle_8", (428, 81, 200), (428, 80, 206), fleche=0.3),
    lien("vertigny_passerelle_1", (428, 100, 233), (428, 100, 246), fleche=0.8), lien("vertigny_passerelle_2", (412, 111, 331), (412, 109, 346), fleche=1.0), lien("vertigny_passerelle_3", (384, 97, 356), (407, 97, 356), fleche=2.0),
    lien("vertigny_pont_racines", (370, 92, 325), (370, 93, 333), bas=9), lien("vertigny_tronc_toit", (368, 86, 228), (411, 88, 221), bas=10, sol=8, abri=9),
    # au-dessus de la rivière
    lien("vertigny_grue_couchee", (430, 108, 225), (493, 98, 222), bas=12), lien("vertigny_tronc_riviere", (504, 74, 322), (432, 85, 312), bas=14, d=4),
    # rive est
    lien("vertigny_passerelle_6", (500, 81, 200), (500, 82, 206), fleche=0.3),
    lien("vertigny_tronc_ile", (516, 73, 317), (511, 80, 268), bas=10, d=4),
    # en travers de la rue des Tilleuls : il a cassé le coin de l'immeuble de brique
    lien("vertigny_tronc_tilleuls", (358, 78, 299), (407, 85, 309), bas=12, d=4, pied=1, cote=-1, abri=6),
]
_f = next(q for q in LIENS if q[0] == "vertigny_grue_couchee")
_f[5]["mat"] = [434 - _f[2], 217 - _f[3]]                              # le mât de la grue du chantier (posé en 400, 196 ; mât en 34, 21) : la flèche y est accrochée
X, Z = 398, 256                                                        # figuier de rue : une branche dans l'art déco, l'autre à la banque
LIENS.append(["vertigny_figuier", 0, X, Z, 0, {"y": 67, "chevauche": 1, "pied": [420 - X, 282 - Z], "sol": 3, "nord": [423 - X, 100 - 67, 274 - Z], "sud": [424 - X, 98 - 67, 306 - Z]}])

ouvrir("residence", 427, 81, 183, "south"); ouvrir("coupee", 500, 82, 206, "north"); ouvrir("coupee", 493, 98, 222, "west", 5, 5)
ouvrir("art_deco", 428, 100, 246, "north"); ouvrir("art_deco", 423, 100, 277, "south", 5, 5); ouvrir("banque", 424, 98, 302, "north", 5, 5); ouvrir("banque", 432, 85, 312, "east", 6, 6)
ouvrir("banque", 412, 111, 331, "south", 3, 3); ouvrir("miroir", 412, 109, 346, "north"); ouvrir("miroir", 407, 97, 356, "west"); ouvrir("parking", 384, 97, 356, "east", 3, 3)
ouvrir("briques", 370, 92, 325, "south"); ouvrir("parking", 370, 93, 333, "north"); ouvrir("arbre", 511, 80, 270, "south", 5, 5); ouvrir("coupee", 514, 94, 233, "south", 5, 5)
ouvrir("administration", 521, 104, 389, "south", 7, 6); ouvrir("administration", 521, 100, 389, "south", 5, 4)
# du Grand Hôtel à la voie express, et du centre administratif au toit du grand magasin
LIENS.append(lien("vertigny_passerelle_4", (536, 80, 172), (536, 81, 187), fleche=0.8)); ouvrir("hotel", 536, 80, 172, "south")
LIENS.append(lien("vertigny_passerelle_5", (540, 100, 359), (555, 98, 359), fleche=0.8)); ouvrir("administration", 540, 100, 359, "east"); ouvrir("magasin", 555, 98, 359, "west", 3, 3)
# et le plus long : de la tour de verre au centre administratif, soixante-dix blocs de planches au-dessus de la rivière
LIENS.append(lien("vertigny_passerelle_9", (431, 113, 361), (502, 108, 361), bas=7, fleche=4.0, trous=0.10)); ouvrir("miroir", 430, 113, 361, "east"); ouvrir("administration", 503, 108, 361, "west")

RASE = {}                                                              # clé d'immeuble -> boîtes à vider (deux coins du monde) là où un arbre traverse


def raser_(cle, a, b):
    p, q = local(cle, *a), local(cle, *b)
    RASE.setdefault(cle, []).append([min(p[k], q[k]) for k in range(3)] + [max(p[k], q[k]) for k in range(3)])


raser_("briques", (363, 78, 301), (380, 81, 308)); ouvrir("briques", 372, 78, 300, "north", 11, 5); ouvrir("briques", 381, 78, 304, "east", 7, 5); ouvrir("banque", 403, 85, 308, "west", 5, 5); raser_("banque", (404, 85, 305), (410, 88, 311))
# au sud-ouest : du parking au cinéma par-dessus l'avenue, puis à la bibliothèque
LIENS.append(lien("vertigny_passerelle_10", (378, 97, 363), (378, 91, 402), bas=6, fleche=2.0)); ouvrir("parking", 378, 97, 363, "south", 3, 3); ouvrir("cinema", 378, 91, 401, "north", 3, 3)
LIENS.append(lien("vertigny_passerelle_11", (367, 92, 414), (376, 91, 414), bas=6, fleche=0.4)); ouvrir("cinema", 376, 91, 414, "west", 3, 3); ouvrir("bibliotheque", 367, 92, 414, "east", 3, 3)

# ------------------------------------------------------------------------------------------------ poses
POSES = []
for cle, (nom, x, z, q, y) in IMMEUBLES.items():
    o = {"y": y}
    if cle in OUVRE:
        o["breches"] = OUVRE[cle]
    if cle in RASE:
        o["raser"] = RASE[cle]
    o["chevauche"] = 1                                                 # seules leurs marges, vides, se touchent
    if cle == "arbre":                                                 # la branche maîtresse sort au nord et entre dans la tour coupée
        o["branche"] = [local("arbre", 514, 90, 255), local("arbre", 514, 93, 231)]
    POSES.append([nom, 0, x, z, q, o])
D3 = {"degats": 2, "vegetal": 0.8}
POSES += [                                                             # tout autour, des immeubles plus ordinaires, abîmés
    ["ville_gradins", 1, 345, 150, 0, dict(D3, y=76)], ["ville_garage", 1, 489, 153, 0, dict(D3, y=70, chevauche=1)], ["ville_residence_l", 1, 612, 272, 1, dict(D3, y=76)], ["ville_tour_mince", 1, 471, 408, 2, dict(D3, y=70)],
    ["ville_petits_bureaux", 1, 548, 437, 2, dict(D3, y=74)], ["ville_tour", 1, 303, 333, 3, dict(D3, y=77)], ["ville_gradins", 2, 312, 290, 2, dict(D3, y=77)], ["ville_residence_l", 2, 300, 222, 0, dict(D3, y=79)],
]
POSES += [["vertigny_viaduc", 0, 322, 166, 0, {"y": 80, "chevauche": 1}], ["vertigny_pont", 0, 438, 279, 0, {"y": 70, "chevauche": 1, "ouest": 18, "est": 30}]]
POSES += [["vertigny_inondee", 0, 492, 284, 0, {"y": 66, "chevauche": 1}], ["vertigny_metro", 0, 486, 314, 0, {"y": 70, "chevauche": 1}]]
POSES += LIENS
POSES += [["urbain_fontaine", 1, 512, 328, 0, {"y": 70, "chevauche": 1}], ["vertigny_geant", 1, 485, 324, 0, {"y": 70, "chevauche": 1, "troncons": 2}], ["vertigny_geant", 2, 509, 292, 0, {"y": 70, "chevauche": 1, "troncons": 1}],
          ["urbain_refugies", 1, 519, 335, 0, {"y": 70, "chevauche": 1}],
          ["petit_barrage", 1, 471, 384, 0, {"y": 70, "chevauche": 1, "route": 1}], ["petit_bus_travers", 1, 436, 325, 1, {"y": 70, "chevauche": 1, "route": 1}]]      # barrage de police au bout du pont, bus en travers du quai


# ------------------------------------------------------------------------------------------------ le sol : quais, rue inondée, place, friches, rues reprises par la nature
CADRE = (284, 108, 660, 494)                                           # x0, z0, x1, z1 : la ville et son bord
PLACE = [(494, 309), (541, 309), (541, 351), (493, 351)]
QUAIS = {"o": [(132, 224), (238, 336), (350, 385)], "e": [(302, 356), (368, 386)]}       # z où la berge est maçonnée ; ailleurs elle reste en pente douce : on sort de l'eau
VOITURES_RUE = 34


def amenager(T, poses):
    import sys
    import numpy as np
    from scipy import ndimage as nd
    from volume import Volume
    import blocs as B
    AS = sys.modules.get("assembler") or sys.modules["__main__"]
    from volume import CONT, cellule
    from vertigny_aides import VOITURES, lampadaire, petit_arbre, voiture
    x0, z0, x1, z1 = CADRE
    S = (slice(z0 + 2048, z1 + 2048), slice(x0 + 2048, x1 + 2048))
    h, n, eau, mat, occ, foret, ess, bio = (T[k][S] for k in ("h", "n", "eau", "mat", "occupe", "foret", "essence", "bio"))
    H, L = h.shape
    zz, xx = np.mgrid[z0:z1, x0:x1]
    al = np.random.default_rng(470300)
    v = Volume(L, 40, H, cave=14, graine=470300)                       # tout ce qui se pose par terre, d'un coup : y 0 du volume = y 70 du monde
    Y0 = 70

    def bruit(ech, g):
        r = np.random.default_rng(g)
        o = np.zeros((H, L))
        for k, e in enumerate((ech, ech / 2.2)):
            q = r.random((int(H / e) + 4, int(L / e) + 4))
            o += nd.map_coordinates(q, [np.arange(H)[:, None] / e + np.zeros((1, L)) + 1, np.arange(L)[None] / e + np.zeros((H, 1)) + 1], order=3, mode="nearest") / (1 + 1.2 * k)
        return (o - o.min()) / (np.ptp(o) + 1e-9)

    # ---- sous les immeubles : le sol monte ou descend jusqu'au nu des murs, puis rejoint le terrain en pente douce
    bati = np.zeros((H, L), bool)
    haut = np.full((H, L), np.nan)
    for p in poses:
        if p["nom"] not in TAILLES:
            if not p["sol"] and "chevauche" not in p["opts"]:
                bati[max(0, p["z"] - z0):max(0, p["z"] + p["p"] - z0), max(0, p["x"] - x0):max(0, p["x"] + p["l"] - x0)] = True
            continue
        V = AS.volume(p["nom"], p["graine"], p["quarts"], p["opts"])
        m = (V.a[V.cave] > 1) | (V.a[V.cave + 1] > 1)
        m = nd.binary_closing(np.pad(m, 4), iterations=3)[4:-4, 4:-4] | m
        a, c = p["z"] - z0, p["x"] - x0
        bati[a:a + V.p, c:c + V.l] |= m
        haut[a:a + V.p, c:c + V.l][m] = p["y"]
    # ce qui passe au-dessus du sol à moins de 18 blocs (voie express, liaisons, étages en saillie) : rien n'y pousse
    couvert = np.zeros((H, L), bool)
    for p in poses:
        V = AS.volume(p["nom"], p["graine"], p["quarts"], p["opts"])
        a, c = p["z"] - z0, p["x"] - x0
        a0, a1, c0, c1 = max(0, a), min(H, a + V.p), max(0, c), min(L, c + V.l)
        if a1 <= a0 or c1 <= c0:
            continue
        m = V.a[:, a0 - a:a1 - a, c0 - c:c1 - c] > 0
        y = np.arange(m.shape[0])[:, None, None] - V.cave + p["y"]
        couvert[a0:a1, c0:c1] |= (m & (y > h[None, a0:a1, c0:c1]) & (y < h[None, a0:a1, c0:c1] + 18)).any(0)
    couvert = nd.binary_dilation(couvert, iterations=2)
    rue = np.isin(occ, (1, 2, 5))
    d, (iz, ix) = nd.distance_transform_edt(np.isnan(haut), return_indices=True)
    cible = haut[iz, ix] + 1.0
    s = h + 1.0 + n / 8.0
    r = np.clip(np.abs(s - cible) * 1.6 + 2, 3, 9)
    t = np.clip((d - 1.5) / r, 0, 1)
    t = t * t * (3 - 2 * t)
    libre = np.isin(occ, (0, 3)) & (eau <= h)
    m = libre & (d <= 10)
    neuf = np.where(d <= 1.5, cible, cible + (s - cible) * t)
    e = np.round(neuf[m] * 8).astype(int)
    h[m], n[m] = e // 8 - 1, e % 8
    occ[(d <= 1.5) & ~rue] = 9
    occ[(d <= 3.5) & (occ == 0)] = 8

    # ---- rivière et bras mort
    lac = eau > h
    lab, _ = nd.label(lac)
    riv = lab == lab[250 - z0, 474 - x0]
    dr = nd.distance_transform_edt(~riv)
    milieu = np.array([np.mean(np.flatnonzero(riv[k])) if riv[k].any() else np.nan for k in range(H)])
    ouest = np.arange(L)[None] < np.nan_to_num(milieu)[:, None]
    pts = []

    def bloc(x, y, z, e):
        pts.append((x + x0, y, z + z0, B.ID(e)))
    quai = np.zeros((H, L), bool)
    for c, l in QUAIS.items():
        for a, b in l:
            q = np.zeros((H, L), bool)
            q[a - z0:b - z0] = True
            quai |= q & (ouest if c == "o" else ~ouest) & (dr <= 8.5) & ~riv
    quai &= (occ != 1) & (occ != 2) & (occ != 5) & (occ != 9)
    tr = bruit(9, 5)
    h[quai], n[quai], eau[quai] = 70, 0, -99
    mat[quai] = np.where(tr[quai] < 0.60, 42, 0)                       # pavés, et l'herbe qui les reprend
    occ[quai] = 7
    bord = quai & (dr < 1.5)
    herbes = bruit(4, 6)
    for k, i in np.argwhere(bord):
        fond = min(int(h[a, b]) for a, b in ((k + 1, i), (k - 1, i), (k, i + 1), (k, i - 1)) if 0 <= a < H and 0 <= b < L and riv[a, b]) if any(riv[a, b] for a, b in ((k + 1, i), (k - 1, i), (k, i + 1), (k, i - 1)) if 0 <= a < H and 0 <= b < L) else 64
        for y in range(fond - 1, 70):
            bloc(i, y, k, "mossy_stone_bricks" if y < 68 and herbes[k, i] > 0.35 or herbes[k, i] > 0.62 else "stone_bricks")
        bloc(i, 70, k, "smooth_stone")
        if herbes[k, i] < 0.66 and dr[k, i] <= 1.01 or herbes[k, i] < 0.5:
            v.pose(i, 1, k, "d:balustrade_fer")
        if herbes[k, i] > 0.5:                                          # lianes qui retombent vers l'eau
            for f, (a, b) in (("north", (1, 0)), ("south", (-1, 0)), ("west", (0, 1)), ("east", (0, -1))):
                q, w = k + a, i + b
                if 0 <= q < H and 0 <= w < L and riv[q, w]:
                    for y in range(70, 66, -1):
                        if al.random() < 0.85:
                            bloc(w, y, q, "vine[%s=true]" % f)
                        else:
                            break

    dl = nd.distance_transform_edt(lac)                                # nénuphars du bras mort et des coins calmes de la rivière
    nen = lac & (np.where(riv, dl < 2.6, dl < 7)) & (bruit(6, 11) > np.where(riv, 0.72, 0.52))
    for k, i in np.argwhere(nen):
        if al.random() < 0.20:
            bloc(i, int(eau[k, i]) + 1, k, "lily_pad")

    # ---- place : pavés soulevés par les racines, forêt au milieu
    from PIL import Image, ImageDraw
    im = Image.new("L", (L, H))
    ImageDraw.Draw(im).polygon([(a - x0, b - z0) for a, b in PLACE], fill=1)
    place = np.asarray(im).astype(bool) & np.isin(occ, (0, 3, 8))
    h[place], n[place] = 70, 0
    g = bruit(11, 7)
    mat[place] = np.where(g[place] < 0.47, 42, np.where(g[place] < 0.60, 15, 0))
    occ[place] = 7

    # ---- pied des arbres tombés : la terre soulevée par les racines fait un tertre d'herbe, d'où l'on monte sur le tronc
    pris_ = np.isin(occ, (1, 2, 5, 9)) | (eau > h) | bati
    buttes = []
    for p in poses:
        V = AS.volume(p["nom"], p["graine"], p["quarts"], p["opts"])
        if V.notes.get("tertre") and "sol" not in p["opts"]:
            buttes.append([V.notes["tertre"][0] + p["x"] - x0, V.notes["tertre"][1] + p["y"], V.notes["tertre"][2] + p["z"] - z0])
            continue
        a, c, y = p["z"] - z0, p["x"] - x0, 71 - p["y"] + V.cave
        a0, a1, c0, c1 = max(0, a), min(H, a + V.p), max(0, c), min(L, c + V.l)
        if a1 > a0 and c1 > c0 and y + 6 > 0 and p["nom"] != "vertigny_figuier":
            pris_[a0:a1, c0:c1] |= (V.a[max(0, y):y + 6, a0 - a:a1 - a, c0 - c:c1 - c] > 1).any(0)
    ecart = nd.distance_transform_edt(~pris_)
    tertres = np.zeros((H, L), bool)
    for X_, Y_, Z_ in buttes:
        r = np.hypot(xx - x0 - X_, zz - z0 - Z_)
        s = h + 1.0 + n / 8.0
        cible = Y_ - 0.4 - 0.62 * np.maximum(0, r - 1.4) - 0.3 * tr
        m = (r < 12) & (cible > s) & (ecart > 1.5)
        s = s + (cible - s) * np.clip((ecart - 1.0) / 3, 0, 1)
        e = np.round(s[m] * 8).astype(int)
        h[m], n[m] = e // 8 - 1, e % 8
        mat[m] = np.where(g[m] > 0.62, 8, 0)
        occ[m] = 7
        tertres |= m
    couvert |= nd.binary_dilation(tertres, iterations=1)

    # ---- cours et abords des immeubles : dalles et goudron crevés, mousse, terre ; plus loin, la friche
    dv = nd.distance_transform_edt(~rue)
    abords = np.isin(occ, (3, 8)) & (eau <= h) & ((d <= 7) | (dv <= 4)) & ~place & ~quai
    q = bruit(8, 8)
    mat[abords] = np.where(q[abords] < 0.36, 43, np.where(q[abords] < 0.52, 45, np.where(q[abords] < 0.62, 15, 0)))
    ville = np.hypot(xx - 470, zz - 300) < 182
    verte = np.hypot(xx - 470, zz - 300) < 172 + 34 * bruit(26, 12)    # le désert voisin s'arrête au bord de la ville, sur une ligne irrégulière
    sable = verte & np.isin(mat, (2, 5, 7, 10, 21)) & (eau <= h)
    mat[sable] = np.where(q[sable] < 0.35, 8, 0)
    foret[verte & (occ == 0)] = np.maximum(foret[verte & (occ == 0)], 120)
    friche = ville & np.isin(occ, (0, 3)) & ~abords
    mat[friche] = np.where(q[friche] < 0.30, 8, np.where(mat[friche] == 1, 0, mat[friche]))
    foret[ville & (occ == 0)] = np.maximum(foret[ville & (occ == 0)], 150)
    ess[ville & (occ == 0)] = 1
    bio[verte] = 5                                                     # une ville au climat de forêt : herbe bien verte, ni palmiers ni herbes sèches au bord de l'eau
    occ[couvert & (occ == 0)] = 8

    # ---- marches d'un bloc et plus près des murs et des rues : un petit soutènement de pierre, jamais une tranche de terre
    surf = h + n / 8.0
    bas = np.full((H, L), 999.0)
    hb = np.full((H, L), 999)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        bas = np.minimum(bas, np.roll(np.where(lac, 999.0, surf), (a, b), (0, 1)))
        hb = np.minimum(hb, np.roll(np.where(lac, 999, h), (a, b), (0, 1)))
    marche = ville & ~lac & (surf - bas >= 0.95) & ((d <= 9) | (dv <= 5)) & ~bord
    marche[[0, -1]] = marche[:, [0, -1]] = False
    for k, i in np.argwhere(marche):
        for y in range(int(hb[k, i]) + 1, int(h[k, i]) + (0 if occ[k, i] in (1, 2) else 1)):
            bloc(i, y, k, "mossy_stone_bricks" if herbes[k, i] > 0.55 else "stone_bricks")

    # ---- rues reprises : herbe dans les fentes, par grandes taches, plus dense au bord
    g1, g2 = bruit(10, 9), bruit(3.2, 10)
    dbord = nd.distance_transform_edt(np.isin(occ, (1, 2)))
    seuil = 0.655 - 0.13 * np.clip(1 - (dbord - 1) / 4, 0, 1)
    vert = np.isin(occ, (1, 2)) & (0.62 * g1 + 0.38 * g2 > seuil)
    dedans = nd.binary_erosion(vert)
    for k, i in np.argwhere(vert):
        y, nn = int(h[k, i]), int(n[k, i])
        u = al.random()
        if not dedans[k, i] and u < 0.35:
            if nn == 0:
                v.pose(i, y + 1 - Y0, k, "moss_carpet")
            continue
        N = min(7, nn + 1 + int(dedans[k, i] and u < 0.55))
        plante = "herbe" if u < 0.70 else "fougere" if u < 0.97 else ("fleur_jaune", "fleur_blanche")[int(al.integers(2))]
        if 0 <= y + 1 - Y0 + 14 < 54:
            sol = "herbe" if g2[k, i] > 0.42 else "litiere"
            v.pose(i, y + 1 - Y0, k, "d:couche_touffe[niveau=%d,sol=%s,plante=%s]" % (N, sol, plante) if al.random() < 0.42 else "d:couche_%s[niveau=%d]" % (sol, N))
    for k, i in np.argwhere((place | quai) & (np.isin(mat, (0, 15))) & ~bord):
        y = int(h[k, i]) + 1 - Y0
        if al.random() < 0.36 and v.lire(i, y, k) == 0:
            v.pose(i, y, k, "d:couche_touffe[niveau=%d,sol=%s,plante=%s]" % (min(7, int(n[k, i]) + 1 + int(g2[k, i] > 0.55)), "herbe" if g2[k, i] > 0.35 else "litiere", "herbe" if al.random() < 0.5 else "fougere"))

    # ---- arbres : la place est une forêt, les rues ont la leur
    pris = []

    def loin(i, k, e):
        return all((i - a) ** 2 + (k - b) ** 2 > e * e for a, b in pris)

    def planter(X_, Z_, taille, e=7, sortes=("chene", "hetre", "bouleau")):
        i, k = X_ - x0, Z_ - z0
        if not (6 < i < L - 6 and 6 < k < H - 6) or bati[k - 1:k + 2, i - 1:i + 2].any() or couvert[k, i] or lac[k, i] or not loin(i, k, e):
            return False
        y = int(h[k, i]) - Y0
        for a in range(-1, 2):
            for b in range(-1, 2):
                if abs(a) + abs(b) < 2 or al.random() < 0.6:
                    v.pose(i + b, int(h[k + a, i + b]) - Y0, k + a, "rooted_dirt")
        v.pose(i, y + 1, k, "air")
        if petit_arbre(v, i, y + 1, k, taille, sortes):
            pris.append((i, k))
            return True
        return False
    for q_ in VUES:                                                    # rien ne se pose à l'endroit d'une photo
        if isinstance(q_[2], str):
            pris.append((int(q_[1]) - x0, int(q_[3]) - z0))
    for _ in range(150):
        X_, Z_ = int(al.integers(495, 541)), int(al.integers(310, 351))
        if abs(X_ - 517) + abs(Z_ - 333) > 10:
            planter(X_, Z_, (13, 12, 14, 10, 8)[int(al.integers(5))], 7.5)
        if len(pris) > 17:
            break
    trot = np.argwhere(occ == 2)
    for q_ in al.permutation(len(trot))[:1200]:
        k, i = trot[int(q_)]
        if ville[k, i] and len(pris) < 66 and dbord[k, i] <= 2:
            planter(int(i) + x0, int(k) + z0, (8, 10, 12, 13)[int(al.integers(4))], 17, ("tilleul",) if 384 < i + x0 < 410 else ("platane", "marronnier", "tilleul", "chene"))
    prom = np.argwhere(quai)
    for q_ in al.permutation(len(prom))[:400]:
        k, i = prom[int(q_)]
        if 4 < dr[k, i] < 7 and len(pris) < 84:
            planter(int(i) + x0, int(k) + z0, 12, 15, ("platane", "saule", "platane"))

    # ---- voitures arrêtées là où elles étaient, lampadaires, mobilier
    def assise(c2, ecart=0.2):
        """Hauteur (monde) où poser un objet sur ces cases sans qu'il s'enfonce dans la chaussée lisse : None si le sol n'y tombe pas juste sur un bloc entier."""
        s2 = h[c2] + 1 + n[c2] / 8.0
        m2 = int(round(float(np.median(s2))))
        return m2 if np.abs(s2 - m2).max() <= ecart else None

    def asseoir(c2, m2):
        """Le sol affleure sous l'objet, et l'herbe s'écarte."""
        h[c2], n[c2] = m2 - 1, 0
        sous = np.zeros((H, L), bool)
        sous[c2] = True
        for a, b in np.argwhere(sous):
            for y_ in (m2 - Y0 - 1, m2 - Y0):
                if "couche_" in v.nom_de(b, y_, a) or "moss" in v.nom_de(b, y_, a):
                    v.pose(b, y_, a, 0)
    AX = {"avenue": 4.5, "rue": 3.5, "ruelle": 2.0}
    autos = 0
    for V_ in VOIES:
        P = np.asarray(V_["points"], float)
        seg = np.hypot(*np.diff(P, axis=0).T)
        s_ = np.concatenate([[0], np.cumsum(seg)])
        pas = 23.0 if V_["classe"] != "ruelle" else 60
        for u in np.arange(12 + 9 * al.random(), s_[-1] - 8, pas):
            u += al.uniform(-6, 6)
            j = int(np.clip(np.searchsorted(s_, u) - 1, 0, len(seg) - 1))
            t_ = (P[j + 1] - P[j]) / seg[j]
            c_ = P[j] + t_ * (u - s_[j])
            cote = 1 if al.random() < 0.5 else -1
            w = cote * (AX[V_["classe"]] - 1.9)
            i, k = int(c_[0] - t_[1] * w) - x0, int(c_[1] + t_[0] * w) - z0
            f = ("east" if t_[0] * cote > 0 else "west") if abs(t_[0]) > abs(t_[1]) else ("south" if t_[1] * cote > 0 else "north")
            if al.random() < 0.18:
                f = DROITE[f]
            nom = VOITURES[int(al.integers(8))] if al.random() < 0.8 else ("camionnette_verte", "bus_bleu", "pick_up", "camionnette_jaune")[int(al.integers(4))]
            cs = [cellule(q, f) for q in CONT["vehicules_" + nom]["cellules"]]
            xs, zs = [q[0] for q in cs], [q[2] for q in cs]
            for q in sorted(range(-10, 11), key=abs):                  # la place la plus proche où la chaussée tombe juste sur un bloc entier
                a, b = (k, i + q) if f in ("east", "west") else (k + q, i)
                if autos >= VOITURES_RUE or not (9 < b < L - 9 and 9 < a < H - 9) or occ[a, b] != 1 or not loin(b, a, 6):
                    continue
                c2 = (slice(a + min(zs), a + max(zs) + 1), slice(b + min(xs), b + max(xs) + 1))
                m2 = assise(c2)
                if m2 is None or not np.isin(occ[c2], (1, 2)).all() or bati[c2].any() or couvert[c2].any() or not 0 <= m2 - Y0 + 13 < 52:
                    continue
                garde = (h[c2].copy(), n[c2].copy())
                asseoir(c2, m2)
                if voiture(v, b, m2 - Y0, a, nom, f, 0.55):
                    autos += 1
                    pris.append((b, a))
                    break
                h[c2], n[c2] = garde
            i, k = int(c_[0] + t_[1] * (AX[V_["classe"]] + 0.7) * cote) - x0, int(c_[1] - t_[0] * (AX[V_["classe"]] + 0.7) * cote) - z0
            if V_["classe"] != "ruelle" and 4 < i < L - 4 and 4 < k < H - 4 and occ[k, i] == 2 and loin(i, k, 4) and not bati[k, i] and not couvert[k, i]:
                y = int(h[k, i]) + 1 - Y0
                n[k, i] = 0
                v.pose(i, y, k, 0)
                lampadaire(v, i, y, k, 6, ("north" if t_[0] * cote > 0 else "south") if abs(t_[0]) > abs(t_[1]) else ("east" if t_[1] * cote > 0 else "west"), casse=al.random() < 0.3)
                pris.append((i, k))
    def mettre(i, k, nom, face):
        """Meuble ou conteneur (l:…) posé par terre : sol plat, place libre, l'herbe s'écarte ; le trottoir est repris au ras de la chaussée dessous."""
        g_ = nom.split(":")[-1]
        if nom.startswith("l:"):
            c = [cellule(q, face) for q in CONT[g_]["cellules"]]
        else:
            t = (B.PREVUS.get("heraliz_decors:" + g_) or {}).get("taille") or [1, 1, 1]
            c = [cellule((a, b, -e_), face) for b in range(t[1]) for e_ in range(t[2]) for a in range(t[0])]
        pied = sorted({(k + q[2], i + q[0]) for q in c})
        if any(not (3 < a < H - 3 and 3 < b < L - 3) for a, b in pied):
            return False
        c2 = tuple(np.array(pied).T)
        m2 = assise(c2)
        if m2 is None or bati[c2].any() or lac[c2].any() or (occ[c2] == 1).any():
            return False
        y = m2 - Y0
        if any(v.lire(b, y, a) > 1 and "couche_" not in v.nom_de(b, y, a) and "moss" not in v.nom_de(b, y, a) for a, b in pied):
            return False
        asseoir(c2, m2)
        return bool(v.conteneur(i, y, k, g_, face) if nom.startswith("l:") else v.meuble(i, y, k, g_, face))
    lieux = np.argwhere((occ == 2) & ville & (h >= 70) & ~couvert)
    for nom in ("banc_parc_casse", "cabine_telephone", "borne_incendie", "poubelle_ville", "abribus", "velo_abandonne", "banc_parc", "parcmetre", "borne_incendie", "l:t1_sacs_poubelle", "poubelle_ville", "l:t2_sacoche", "velo_abandonne", "banc_parc_casse",
                "l:t2_valise", "cabine_telephone", "abribus", "l:t3_sac_police", "l:t2_malle", "parcmetre", "l:t3_sac_secours", "banc_parc", "l:t4_paquetage", "l:t2_caisse_outils", "borne_incendie", "poubelle_ville", "l:t3_malle_balisage", "l:t1_jerricans"):
        for q_ in al.permutation(len(lieux))[:80]:
            k, i = (int(w) for w in lieux[int(q_)])
            if loin(i, k, 5) and mettre(i, k, nom, ("north", "east", "south", "west")[int(al.integers(4))]):
                pris.append((i, k))
                break
    lieux = np.argwhere(place)
    for nom in ("banc_parc", "banc_parc_casse", "l:t2_sacoche", "banc_parc", "l:t3_sac_chasse", "poubelle_ville", "banc_parc_casse", "l:t4_cantine", "jardiniere", "jardiniere"):
        for q_ in al.permutation(len(lieux))[:80]:
            k, i = (int(w) for w in lieux[int(q_)])
            if loin(i, k, 4) and not couvert[k, i] and mettre(i, k, nom, ("north", "east", "south", "west")[int(al.integers(4))]):
                pris.append((i, k))
                break

    # ---- vers le plan commun
    Q = np.argwhere(v.a > 0)
    out = np.zeros((len(Q) + len(pts), 4), np.int64)
    out[:len(pts)] = pts
    out[len(pts):] = np.stack([Q[:, 2] + x0, Q[:, 0] - v.cave + Y0, Q[:, 1] + z0, v.a[Q[:, 0], Q[:, 1], Q[:, 2]]], 1)
    loot = [[a + x0, b + Y0, c + z0, m_] for a, b, c, m_ in v.loot if "vehicules" not in m_]
    print("[vertigny] %d blocs au sol, %d arbres, %d voitures, %d fouilles" % (len(out), len(pris), autos, len(loot)))
    return out, loot


VUES = [["avenue_sous_la_tour", 496, "+1.7", 396, 274, -16], ["place_foret", 538, "+1.7", 349, 135, -4], ["rue_du_pont", 374, "+1.7", 283, 275, -10], ["voie_express", 392, 82.7, 196, 268, 2],
        ["grue_couchee", 440, 109.7, 225, 270, 5], ["bibliotheque", 358.7, 87.6, 413.3, 45, 12], ["salle_des_coffres", 419.5, 65.6, 319.4, 180, 8], ["rue_inondee", 505, 68.7, 300, 270, 2],
        ["ile_du_figuier", 520, 68.7, 301, 175, -16], ["rue_des_tilleuls", 394, "+1.7", 330, 190, -12], ["quai_du_metro", 495.5, 60.6, 327.5, 270, 2], ["dans_la_tour_couchee", 528, 93.4, 419.4, 180, 18],
        ["archives_de_la_banque", 420, 91.6, 318.8, 8, 14], ["vue_sur_la_riviere", 470, 104, 372, 170, 14]]
