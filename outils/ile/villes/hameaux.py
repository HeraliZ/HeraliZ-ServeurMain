"""Les douze hameaux de l'île, chacun son caractère : Val-Dorée (vignerons), Saint-Aubert (fortifié par des rescapés), Les Étangs (inondé), Rochebrune (tailleurs de pierre),
Fontclaire (la fontaine), Montoire (potiers), La Combe (mineurs), Pont-Rouge (éleveurs), Bois-Noir (brûlé), Anse-Claire (pêcheurs), Hautecol (relais de col), Rive-Est (quarantaine).
La grande route traverse chaque hameau (équipe des routes) ; ici : ruelles, place, puits, maisons, jardins.
    python villes/hameaux.py [nom …]      recalcule (villes/_<hameau>.json et .npz) et dessine planches/petits/hameaux/<nom>.jpg"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

IDS = ("valdoree", "saint_aubert", "les_etangs", "rochebrune", "fontclaire", "montoire", "la_combe", "pont_rouge", "bois_noir", "lavandou", "hautecol", "rive_est")
MARGE = 34
VOIES, POSES = [], []
for _q in IDS:
    _a, _b = U.lire(_q)
    VOIES += [{**_r, "ch": 2.7, "tr": 0.0} if _r.get("classe") == "ruelle" else _r for _r in _a]      # ruelle pavée sans trottoir : ses dalles sortaient une à une au bord des pavés
    POSES += _b
VUES = [
    ["valdoree", -155.2, "+1.7", 521.2, 80, 0],
    ["saint_aubert", 174.2, "+1.7", 93.2, 190, 0],
    ["saint_aubert_haut", 127, "+34", 30, 270, 26],
    ["les_etangs", -47.9, "+1.7", 254.5, 20, 0],
    ["les_etangs_haut", -77, "+34", 208, 0, 26],
    ["rochebrune", -627.5, "+1.7", 178.5, 300, 0],
    ["rochebrune_haut", -569, "+34", 237, 90, 26],
    ["fontclaire", 212.5, "+1.7", 698.5, 260, 0],
    ["montoire", 629.5, "+1.7", 720.5, 270, 0],
    ["la_combe", -969.5, "+1.7", 303.5, 230, 0],
    ["pont_rouge", -194.5, "+1.7", 1008.5, 50, 0],
    ["bois_noir", -880.8, "+1.7", -203.6, 10, 0],
    ["bois_noir_haut", -837, "+34", -192, 90, 26],
    ["lavandou", -1081.5, "+1.7", 1521.5, 210, 0],
    ["lavandou_haut", -1024, "+34", 1457, 45, 26],
    ["hautecol", 646.5, "+1.7", -344.5, 250, 0],
    ["rive_est", 980.5, "+1.7", 936.5, 180, -5],
]
ETANGS = [(-22, 178, 9, 7), (-62, 176, 8, 6), (-52, 284, 10, 7), (-14, 236, 7, 8)]                     # les_etangs : x, z, demi-axes


def etangs(T, poses):
    """Étangs débordés : cuvettes peu profondes, bords de boue, jamais sous un bâtiment ni sur une route."""
    import numpy as np
    O = 2048
    for k, (x, z, a, b) in enumerate(ETANGS):
        zz, xx = np.mgrid[z - b - 6:z + b + 7, x - a - 6:x + a + 7]
        r = np.hypot((xx - x) / a, (zz - z) / b) + .10 * np.sin(xx * .9 + k) + .10 * np.cos(zz * .8 - k)
        s = (zz + O, xx + O)
        ok = ~np.isin(T["occupe"][s], (1, 2, 4, 5, 9))
        for p in poses:
            ok &= ~((xx >= p["x"] - 1) & (xx <= p["x"] + p["l"]) & (zz >= p["z"] - 1) & (zz <= p["z"] + p["p"]))
        mouille = T["eau"][s] > T["h"][s]                                         # un lac déjà là : la mare le prolonge à son niveau, elle ne le creuse pas (24/12 : mur d'eau de 3 blocs)
        voisin = mouille & (r < 1.7)
        ok &= ~mouille
        bord = ok & (r >= 1) & (r < 1.45)
        dedans = ok & (r < 1)
        if not dedans.any():
            continue
        y = int(T["eau"][s][voisin].max()) if voisin.any() else int(np.percentile(T["h"][s][ok & (r < 1.4)], 12))                    # niveau de l'eau : au ras de la rive la plus basse
        h, n, e, m, o = T["h"][s], T["n"][s], T["eau"][s], T["mat"][s], T["occupe"][s]
        h[dedans] = np.minimum(h[dedans], np.where(r[dedans] < .6, y - 2, y - 1)); n[dedans] = 0; e[dedans] = y; m[dedans] = 9; o[dedans] = 8
        h[bord] = np.where(h[bord] > y + 1, h[bord] - 1, np.maximum(h[bord], y)); n[bord] = np.where(h[bord] == y, 2, n[bord]); m[bord] = 9; o[bord] = 8
        for c, w in (("h", h), ("n", n), ("eau", e), ("mat", m), ("occupe", o)):
            T[c][s] = w


CHEMINS = ("gravier", "dalles", "paves", "pave_rond", "pierre", "beton", "dalle_sable")
MURS = ("mur_haut", "mur_grille", "mur_brique", "mur_enduit", "pilier_haut", "pilier_brique")
VERS4 = (("south", 0, 1), ("north", 0, -1), ("east", 1, 0), ("west", -1, 0))


PIERRES = MURS + ("muret", "muret_mousse", "muret_beton", "pilier", "parapet")
SOL_DOUX = ("rien", "pelouse", "herbe_haute", "terre", "litiere", "labour")
PLANTES = re.compile(r":(grass|fern|tall_grass|large_fern|dandelion|poppy|azure_bluet|oxeye_daisy|cornflower|allium|.*tulip|lily_of_the_valley|dead_bush|rose_bush|peony|lilac|sunflower|azalea|herbe\w*|moss_carpet)(\[|$)")


def onde(x, z, ech, g):
    """Bruit doux 0..1, le même à chaque fabrication."""
    a, b = x / ech, z / ech
    i, j = math.floor(a), math.floor(b)
    u, w = a - i, b - j
    u, w = u * u * (3 - 2 * u), w * w * (3 - 2 * w)
    k = lambda p, r: U.hachage(i + p, j + r, g)  # noqa: E731
    return (k(0, 0) * (1 - u) + k(1, 0) * u) * (1 - w) + (k(0, 1) * (1 - u) + k(1, 1) * u) * w


def terrasses(pts, nom, lot, sol, h, n, occ, libre, x0, z0):
    """Un jardin qui domine son voisin de trois blocs ou plus descend par paliers plantés de deux blocs de large, pierre par endroits, terre ailleurs, un peu de lierre :
    jamais une grande paroi grise et droite."""
    import numpy as np
    import blocs as B
    from scipy import ndimage as nd
    H, W = nom.shape
    jj, ii = pts[:, 2] - z0, pts[:, 0] - x0
    k = np.flatnonzero((jj >= 0) & (jj < H) & (ii >= 0) & (ii < W))
    jj, ii, y = jj[k], ii[k], pts[k, 1]
    plante = np.array([bool(PLANTES.search(str(e))) for e in B.NOMS])[pts[k, 3]]
    avant = h.astype(np.int32).copy()
    tenu, cour = np.zeros((H, W), bool), np.zeros((H, W), bool)
    q = ~plante & (y > avant[jj, ii]) & (y <= avant[jj, ii] + 2) & (pts[k, 3] > 1)
    tenu[jj[q], ii[q]] = True
    q = pts[k, 3] == 1
    cour[jj[q], ii[q]] = True
    bati = occ == 9
    jardin = libre & ~cour & (nom == "") & ((lot > 0) | (sol > 0)) & np.isin(sol, [U.SOL[s] for s in SOL_DOUX])
    bon = jardin & ~tenu & ~nd.binary_dilation(bati, np.ones((3, 3)))
    for _ in range(4):
        g = np.where(bati, 9999, h).astype(np.int32)
        b3, b5 = nd.minimum_filter(g, 3), nd.minimum_filter(g, 5)
        un = bon & (g - b3 >= 3)
        if not un.any():
            break
        deux = bon & ~un & nd.binary_dilation(un, np.ones((3, 3))) & (g - b5 >= 3)
        h[un] = (b3 + (g - b3 + 1) // 2)[un]
        h[deux] = (b5 + (g - b5 + 1) // 2)[deux]
        n[un | deux] = 0
    chute = avant - h
    c = chute[jj, ii] > 0
    if c.any():                                                              # les plantes suivent le sol ; l'ancien sol et l'ancien mur s'en vont
        pts = pts.copy()
        q = c & plante
        pts[k[q], 1] -= chute[jj[q], ii[q]]
        g = np.ones(len(pts), bool)
        g[k[c & ~plante & (y > h[jj, ii]) & (y <= avant[jj, ii])]] = False
        pts = pts[g]
    bord = np.pad(np.where(bati, 9999, h).astype(np.int32), 1, mode="edge")
    bas = np.minimum(np.minimum(bord[:-2, 1:-1], bord[2:, 1:-1]), np.minimum(bord[1:-1, :-2], bord[1:-1, 2:]))
    neuf = []
    for j, i in np.argwhere(jardin & (h - bas >= 2)):
        j, i = int(j), int(i)
        X, Z, haut, pied = i + x0, j + z0, int(h[j, i]), int(bas[j, i])
        u, v = onde(X, Z, 8, 82), U.hachage(X, Z, 84)
        if u > .44:
            e = "mossy_stone_bricks" if onde(X, Z, 6, 72) > .60 else "stone_bricks"
            neuf += [(X, w, Z, B.ID(e)) for w in range(pied + 1, haut + 1)]
        else:
            neuf += [(X, w, Z, B.ID("mossy_cobblestone" if U.hachage(X + w, Z, 85) < .16 else "coarse_dirt" if v < .6 else "dirt")) for w in range(pied + 1, haut)]
        if onde(X, Z, 5, 83) > .54:
            for f, dx, dz in VERS4:
                a, b = j + dz, i + dx
                if 0 <= a < H and 0 <= b < W and h[a, b] == pied and occ[a, b] not in (4, 5, 9) and not tenu[a, b] and not cour[a, b] and nom[a, b] == "":
                    f_ = next(g for g, p, r_ in VERS4 if (p, r_) == (-dx, -dz))
                    neuf += [(X + dx, w, Z + dz, B.ID("vine[%s=true]" % f_)) for w in range(haut, max(pied + 1, haut - 1 - int(v * 3)) - 1, -1)]
    for j, i in np.argwhere(chute > 0):                                      # les paliers, plantés
        X, Z, v = int(i) + x0, int(j) + z0, U.hachage(int(i) + x0, int(j) + z0, 86)
        if v < .34:
            neuf.append((X, int(h[j, i]) + 1, Z, B.ID("d:rocher[taille=petit]" if v < .05 else "fern" if v < .18 else ("azure_bluet", "oxeye_daisy", "poppy", "allium")[int(v * 100) % 4] if v < .27 else "grass")))
    return pts, neuf


def asseoir_murs(pts, plus, nom, lot, sol, clo, h, n, occ, libre, x0, z0):
    """La pierre descend jusqu'au chemin : plus jamais une bande d'herbe sous un muret. Un long mur de soutènement est cassé par tronçons : le mur recule d'un bloc sur un second palier,
    le premier reste bas, moussu, avec des poches de terre fleuries ; un peu de lierre."""
    import numpy as np
    import blocs as B
    from scipy import ndimage as nd
    H, W = nom.shape
    jj, ii = pts[:, 2] - z0, pts[:, 0] - x0
    ici_ = (jj >= 0) & (jj < H) & (ii >= 0) & (ii < W)
    cour = np.zeros((H, W), bool)                                            # escaliers de cour (U.desservir) : on n'y touche pas
    q = ici_ & (pts[:, 3] == 1)
    cour[jj[q], ii[q]] = True
    m = np.isin(nom, PIERRES) & libre & ~cour
    if not m.any():
        return pts, plus
    croix, carre = nd.generate_binary_structure(2, 1), np.ones((3, 3), bool)
    lab, _ = nd.label(m, carre)
    grand = np.bincount(lab.ravel())[lab] >= 10
    bord = np.pad(h.astype(np.int32), 1, mode="edge")
    bas = np.minimum(np.minimum(bord[:-2, 1:-1], bord[2:, 1:-1]), np.minimum(bord[1:-1, :-2], bord[1:-1, 2:]))
    plante = np.array([bool(PLANTES.search(str(e))) for e in B.NOMS])[pts[:, 3]]
    haut_ = np.zeros(len(pts), bool)
    haut_[ici_] = pts[ici_, 1] > h[jj[ici_], ii[ici_]]
    tenu = np.zeros((H, W), bool)
    q = haut_ & ~plante & (pts[:, 3] > 1)
    q[q] = pts[q, 1] <= h[jj[q], ii[q]] + 3
    tenu[jj[q], ii[q]] = True
    # ---- les tronçons cassés : quatre blocs de mur d'affilée au moins, avec du jardin libre tout du long derrière
    jardin = libre & ~m & (clo == 0) & ~cour & ~tenu & np.isin(sol, [U.SOL[s] for s in SOL_DOUX]) & (lot > 0)
    casse = m & grand & (h - bas >= 1) & (h - bas <= 4)
    casse &= np.array([[onde(i + x0, j + z0, 5.5, 75) > .42 if casse[j, i] else False for i in range(W)] for j in range(H)])
    interdit = libre & (lot > 0) & ~m & ~jardin                              # derrière le mur : un meuble, une allée, un arbre
    casse &= ~nd.binary_dilation(interdit, croix)
    recul = jardin & nd.binary_dilation(casse, croix) & (h >= nd.minimum_filter(np.where(casse, h, 9999), 3))
    casse &= nd.binary_dilation(recul, croix) | nd.binary_dilation(casse & nd.binary_dilation(recul, croix), carre)
    l2, k2 = nd.label(casse, carre)
    t2 = np.bincount(l2.ravel())
    casse &= t2[l2] >= 4
    recul &= nd.binary_dilation(casse, croix)
    murs = np.where(m, h, -99).astype(np.int32)
    q = np.zeros(len(pts), bool)
    q[ici_] = haut_[ici_] & (casse | recul)[jj[ici_], ii[ici_]]
    pts = pts[~q]
    retire = {(int(i) + x0, int(j) + z0) for j, i in np.argwhere(casse)}
    plus = [p for p in plus if (p[0], p[2]) not in retire]
    neuf = []
    n[casse | recul] = 0
    for j, i in np.argwhere(casse):
        X, Z, y, v = int(i) + x0, int(j) + z0, int(h[j, i]), U.hachage(int(i) + x0, int(j) + z0, 77)
        if v < .30:                                                          # une poche de terre fleurie entre les pierres
            neuf += [(X, y, Z, B.ID("dirt")), (X, y + 1, Z, B.ID(("fern", "azure_bluet", "oxeye_daisy", "poppy", "allium")[int(v * 100) % 5]))]
            murs[j, i] = y - 1
        elif v < .62:
            neuf.append((X, y + 1, Z, B.ID("moss_carpet")))
        elif v < .70:
            neuf.append((X, y + 1, Z, B.ID("d:rocher[taille=petit]")))
    for j, i in np.argwhere(recul):                                          # le second mur : un bloc au-dessus du palier, au ras du jardin s'il est déjà plus haut
        palier = max(int(h[a, b]) for a, b in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)) if casse[a, b])
        murs[j, i] = int(h[j, i])
        neuf.append((int(i) + x0, int(h[j, i]) + 1, int(j) + z0, B.ID("stone_bricks" if h[j, i] <= palier else "stone_brick_slab")))
    pris = {(int(p[0]), int(p[1]), int(p[2])) for p in pts[ici_[~q] & haut_[~q]]}
    for j, i in np.argwhere(murs > -99):                                     # la pierre, du dessus du sol jusqu'au voisin le plus bas
        j, i = int(j), int(i)
        X, Z, haut = i + x0, j + z0, int(murs[j, i])
        vo = min((int(h[j + dz, i + dx]), int(lot[j + dz, i + dx] == lot[j, i]), dx, dz) for _, dx, dz in VERS4 if 0 <= j + dz < H and 0 <= i + dx < W)
        u = onde(X, Z, 6, 72)
        e = "d:beton_banche" if nom[j, i] == "muret_beton" else "mossy_stone_bricks" if u > .60 or casse[j, i] and u > .45 else "cracked_stone_bricks" if u < .27 else "stone_bricks"
        neuf += [(X, y, Z, B.ID(e)) for y in range(vo[0] + 1, haut + 1)]
        if vo[0] < haut and onde(X, Z, 5, 73) > .55:                         # lierre qui retombe du haut du mur
            dx, dz = vo[2], vo[3]
            a, b = j + dz, i + dx
            if occ[a, b] not in (4, 5, 9) and not cour[a, b] and not casse[a, b]:
                pied = int(h[a, b]) + 1 + (1 if n[a, b] else 0)
                for y in range(haut, max(pied, haut - 1 - int(U.hachage(X, Z, 78) * 3)) - 1, -1):
                    if (X + dx, y, Z + dz) not in pris:
                        neuf.append((X + dx, y, Z + dz, B.ID("vine[%s=true]" % next(f for f, p, r_ in VERS4 if (p, r_) == (-dx, -dz)))))
    return pts, plus + neuf


def soigner(T, q, ici):
    """U.amenager, puis les retouches propres aux hameaux : haies en buissons modelés (plus de cubes de feuilles), murs jamais plus hauts qu'un bloc et demi vus de la rue,
    pierre jusqu'au chemin et soutènements cassés, marches de pierre dans les allées raides, herbe d'une seule couleur au bord de l'eau dans la zone jaunie."""
    import json
    import numpy as np
    if str(U.ILE / "batiments") not in sys.path:
        sys.path.insert(1, str(U.ILE / "batiments"))
    import _arbres3d as A3
    import blocs as B
    O, ici_ = 2048, Path(__file__).resolve().parent
    z, d = np.load(ici_ / ("_%s.npz" % q)), json.loads((ici_ / ("_%s.json" % q)).read_text())
    clo, sol, lot, x0, z0 = z["cloture"], z["sol"], z["lot"], d["x0"], d["z0"]
    H, W = clo.shape
    c = (slice(z0 + O, z0 + O + H), slice(x0 + O, x0 + O + W))
    bio = T["bio"][c]
    if (bio == 14).mean() > .5:                                              # le biome de la rivière dessinait des carrés d'herbe verte
        bio[bio == 3] = 14
    mat = T["mat"][c]                                                        # le bord d'une ruelle pavée est pavé, pas semé de gravier
    if (T["occupe"][c] == 1).any():
        from scipy import ndimage as nd
        _, (jj, ii) = nd.distance_transform_edt(T["occupe"][c] != 1, return_indices=True)
        mat[(T["occupe"][c] == 2) & (mat == 46) & (mat[jj, ii] == 42)] = 42
    vrai = U.pile_cloture
    U.pile_cloture = lambda nom, h: [] if nom.startswith("haie") else ["stone_bricks", "stone_brick_slab"] if nom == "mur_haut" else vrai(nom, h)
    try:
        pts, butin = U.amenager(q, T, ici)
    finally:
        U.pile_cloture = vrai
    pts = np.asarray(pts, np.int64).reshape(-1, 4)
    h, n, occ = T["h"][c], T["n"][c], T["occupe"][c]
    nom = np.array([""] + [k[0] for k in U.CLOTURES])[clo]
    libre = ~np.isin(occ, (1, 2, 4, 5, 9))
    plus = []
    # ---- murs : la hauteur se compte depuis le sol le plus bas du voisinage (la rue)
    bas = np.zeros((H, W), np.int32)
    mur = np.isin(nom, MURS) & libre
    for j, i in np.argwhere(mur):
        a, b, e, g = max(0, j - 2), max(0, i - 2), j + 3, i + 3
        v = (lot[a:e, b:g] != lot[j, i]) | ~libre[a:e, b:g]
        if v.any():
            bas[j, i] = max(0, int(h[j, i]) - int(h[a:e, b:g][v].min()))
    retouche = mur & (bas >= 1)
    if retouche.any() and len(pts):
        ids = {B.ID(e) for m in MURS for u in (0., .5, 1.) for e in vrai(m, u)}
        jj, ii = pts[:, 2] - z0, pts[:, 0] - x0
        k = (jj >= 0) & (jj < H) & (ii >= 0) & (ii < W)
        s = np.zeros(len(pts), bool)
        s[k] = retouche[jj[k], ii[k]] & (pts[k, 1] > h[jj[k], ii[k]])
        pts = pts[~(s & np.isin(pts[:, 3], list(ids)))]
        plus += [(int(i) + x0, int(h[j, i]) + 1, int(j) + z0, B.ID("stone_brick_slab")) for j, i in np.argwhere(retouche & (bas == 1))]
    # ---- palissades des jardins : panneaux de planches fins entre des poteaux de rondins (Saint-Aubert garde son rempart plein)
    if q != "saint_aubert" and len(pts):
        pal, jj, ii = nom == "palissade", pts[:, 2] - z0, pts[:, 0] - x0
        k = (jj >= 0) & (jj < H) & (ii >= 0) & (ii < W) & (pts[:, 3] == B.ID("d:bardage_gris"))
        k[k] = pal[jj[k], ii[k]]
        en = lambda a, b: bool(0 <= a < H and 0 <= b < W and pal[a, b])  # noqa: E731
        pts = pts.copy()
        for m in np.flatnonzero(k):
            j, i = int(jj[m]), int(ii[m])
            ex, ez = en(j, i - 1) or en(j, i + 1), en(j - 1, i) or en(j + 1, i)
            if ex == ez or (i + j + x0 + z0) % 4 == 0:
                e = "spruce_log"
            elif ex:                                                         # le panneau est au bord du jardin, côté dehors
                e = "spruce_trapdoor[facing=%s,half=bottom,open=true]" % ("north" if j + 1 < H and lot[j + 1, i] != lot[j, i] else "south")
            else:
                e = "spruce_trapdoor[facing=%s,half=bottom,open=true]" % ("west" if i + 1 < W and lot[j, i + 1] != lot[j, i] else "east")
            pts[m, 3] = B.ID(e)
    pts, neuf = terrasses(pts, nom, lot, sol, h, n, occ, libre, x0, z0)
    pts, plus = asseoir_murs(pts, neuf + plus, nom, lot, sol, clo, h, n, occ, libre, x0, z0)
    # ---- allées raides : une marche de pierre partout où le sol monte d'un bloc (jamais sous un conteneur ou une voiture)
    al = np.isin(sol, [U.SOL[k] for k in CHEMINS]) & (lot > 0) & libre
    fouille = np.array([str(k).startswith("heraliz_loot:") for k in B.NOMS])
    if len(pts):
        q_ = pts[fouille[pts[:, 3]]]
        q_ = q_[(q_[:, 2] >= z0) & (q_[:, 2] < z0 + H) & (q_[:, 0] >= x0) & (q_[:, 0] < x0 + W)]
        al[q_[:, 2] - z0, q_[:, 0] - x0] = False
    s8 = (h.astype(np.int32) + 1) * 8 + n
    for _ in range(30):                                                      # jamais plus d'un bloc entre deux cases : on remblaie
        m = np.full((H, W), -9999, np.int32)
        w = np.where(al, s8, -9999)
        m[1:], m[:-1] = np.maximum(m[1:], w[:-1]), np.maximum(m[:-1], w[1:])
        m[:, 1:], m[:, :-1] = np.maximum(m[:, 1:], w[:, :-1]), np.maximum(m[:, :-1], w[:, 1:])
        monte = al & (m - 8 > s8)
        if not monte.any():
            break
        s8[monte] = m[monte] - 8
    marche = {}
    for j, i in np.argwhere(al):
        mieux = None
        for f, dx, dz in VERS4:
            a, b = j + dz, i + dx
            if 0 <= a < H and 0 <= b < W and al[a, b] and s8[a, b] - s8[j, i] >= 6:
                opp = (j - dz, i - dx)
                note = s8[a, b] - s8[j, i] + (3 if 0 <= opp[0] < H and 0 <= opp[1] < W and (al[opp] or not libre[opp]) and s8[opp] <= s8[j, i] + 2 else 0)
                if mieux is None or note > mieux[0]:
                    mieux = (note, f, int(round(s8[a, b] / 8)))
        if mieux:
            marche[(int(j), int(i))] = mieux[1:]
    pierre = B.ID("stone_bricks")
    for (j, i), (f, haut) in marche.items():
        h[j, i], n[j, i] = haut - 2, 0
        plus += [(i + x0, haut - 1, j + z0, B.ID("stone_brick_stairs[facing=%s]" % f))] + [(i + x0, haut - 2 - k, j + z0, pierre) for k in range(3)]
        dx, dz = next((a, b) for g, a, b in VERS4 if g == f)
        if (j + dz, i + dx) not in marche:                                   # le palier au-dessus : sol entier, tranche de pierre
            h[j + dz, i + dx], n[j + dz, i + dx] = haut - 1, 0
            plus += [(i + dx + x0, haut - 1 - k, j + dz + z0, pierre) for k in range(1, 3)]
    if marche:                                                               # plus rien de l'ancien sol dans les marches
        jj, ii = pts[:, 2] - z0, pts[:, 0] - x0
        s = np.fromiter(((int(a), int(b)) in marche for a, b in zip(jj, ii)), bool, len(pts))
        y = np.zeros(len(pts), np.int64)
        y[s] = h[jj[s], ii[s]]
        pts = pts[~(s & (pts[:, 1] >= y - 2) & (pts[:, 1] <= y + 1))]
    # ---- haies : des buissons modelés tous les deux blocs, qui se touchent
    F = A3.FICHES["buisson"]
    formes = {"haie_basse": [k for k, f in enumerate(F) if f["hauteur"] <= 2 and f["couronne"] < 2.1]}
    pris = {(int(a), int(b), int(e)) for a, b, e, g in pts if g > 1}
    centres = np.zeros((0, 2))
    bitume = {(int(a), int(e)) for a, b, e, g in pts if g > 1 and "asphalte" in B.NOMS[int(g)]}     # jamais une haie plantée sur l'asphalte (revue du 29/12)
    for j, i in np.argwhere(np.char.startswith(nom, "haie") & libre):
        if (int(i) + x0, int(j) + z0) in bitume:
            continue
        if len(centres) and np.hypot(centres[:, 0] - j, centres[:, 1] - i).min() < (1.45 if nom[j, i] == "haie_basse" else 1.95):
            continue
        X, Z, y = int(i) + x0, int(j) + z0, int(h[j, i]) + 1
        if (X, y, Z) in pris:
            continue
        l = formes.get(nom[j, i]) or list(range(len(F)))
        for k, (dx, dy, dz, e) in enumerate(A3.blocs("buisson", l[int(U.hachage(X, Z, 41) * len(l)) % len(l)], int(U.hachage(X, Z, 42) * 4))):
            a, b = int(j) + dz, int(i) + dx
            p = (X + dx, y + dy, Z + dz)
            if not (0 <= a < H and 0 <= b < W) or p in pris or p[1] <= int(h[a, b]) + (1 if n[a, b] else 0) or k and not libre[a, b]:
                continue
            pris.add(p)
            plus.append((*p, B.ID(e)))
        centres = np.concatenate([centres, [[j, i]]])
    pts = np.concatenate([pts, np.array(plus, np.int64).reshape(-1, 4)])
    la = {(int(a), int(b), int(e)) for a, b, e, g in pts if g < len(fouille) and fouille[g]}
    return pts, [b for b in butin if (int(b[0]), int(b[1]), int(b[2])) in la]


def amenager(T, poses):
    import numpy as np
    import plan as PL
    P, L = [np.zeros((0, 4), np.int64)], []
    for q in IDS:
        if not (Path(__file__).resolve().parent / ("_%s.json" % q)).exists():
            continue
        z = PL.ZONE[q]
        r = z["r"] + MARGE + 6
        ici = [p for p in poses if abs(p["x"] + p["l"] / 2 - z["x"]) < r and abs(p["z"] + p["p"] / 2 - z["z"]) < r]
        if not ici:
            continue
        if q == "les_etangs":
            etangs(T, ici)
        a, b = soigner(T, q, ici)
        P.append(np.asarray(a, np.int64).reshape(-1, 4))
        L += list(b)
    return np.concatenate(P), L


# ================================================================================================ dessin
def ouvrir(ident, graine=7):
    """Ville vide, avec les routes générales déjà là (rues nommées « @… », jamais réécrites)."""
    import numpy as np
    from courbes import reechantillonner
    v = U.Ville(ident, marge=MARGE, graine=graine)
    for r in v.reseau["routes"]:
        P = np.array(r["points"], float)
        m = (P[:, 0] > v.x0 + 2) & (P[:, 0] < v.x0 + v.W - 2) & (P[:, 1] > v.z0 + 2) & (P[:, 1] < v.z0 + v.H - 2)
        d = np.flatnonzero(np.diff(np.concatenate([[0], m.astype(int), [0]])))
        for a, b in zip(d[::2], d[1::2]):
            if b - a < 8:
                continue
            n = "@" + r["nom"]
            while n in v.rues:
                n += "'"
            v.rues[n] = U.Rue(n, r["classe"], reechantillonner(P[a:b], .5))
            v.rues[n].o = {}
    v.voies = lambda: [q for q in U.Ville.voies(v) if not q["nom"].startswith("@")]
    return v


def grande(v, x, z):
    """La route générale la plus proche d'un point : (nom, x, z) prêt pour v.rue."""
    n = min((k for k in v.rues if k.startswith("@")), key=lambda k: min((v.rues[k].P[:, 0] - x) ** 2 + (v.rues[k].P[:, 1] - z) ** 2))
    return (n, x, z)


def nom(v, x, z):
    return grande(v, x, z)[0]


def affiche(v):
    """Panneau d'affichage au bord de la place, tourné vers le puits ou la fontaine (dès que son dessin existe)."""
    import _jardins as J
    if str(U.ILE / "batiments") not in sys.path:
        sys.path.insert(1, str(U.ILE / "batiments"))
    from _petits import dessine
    c = next((b for b in v.b if b["nom"] in ("hameau_puits", "hameau_fontaine")), None)
    if c is None or not dessine("panneau_affichage"):
        return
    cx, cz = c["x"] + c["l"] // 2, c["z"] + c["p"] // 2
    for dz in (-7, 7, -6, 6, -8, 8, -9, 9):
        for dx in (-3, 2, 0, -5, 4):
            x, z = cx + dx, cz + dz
            i, j = x - v.x0, z - v.z0
            if v.des.libre[j - 1:j + 2, i - 1:i + 3].all() and (v.des.sol[j, i:i + 2] == U.SOL["pave_rond"]).all():
                J.objet(v, "m", x if dz < 0 else x + 1, z, "panneau_affichage", "south" if dz < 0 else "north")
                v.des.libre[j, i:i + 2] = False
                return


def portes_libres(v):
    """Une cabane de jardin n'ouvre jamais sur le mur ou le remblai de la maison : si trois blocs de terrain praticable manquent devant sa porte, elle est retournée ; sinon elle s'en va."""
    def devant(b, q):
        f = U.fiche(b["nom"], b["graine"], q)
        if not f.entrees:
            return 9.0
        note = -9.0
        for ex, ez, face, _ in f.entrees:
            dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[face]
            i, j = b["x"] - v.x0 + ex, b["z"] - v.z0 + ez
            while 0 <= i - b["x"] + v.x0 < f.l and 0 <= j - b["z"] + v.z0 < f.p:
                i, j = i + dx, j + dz
            y = float(np.median(v.sol[b["z"] - v.z0:b["z"] - v.z0 + f.p, b["x"] - v.x0:b["x"] - v.x0 + f.l]))
            n = 0
            for k in range(4):
                a, c = j + dz * k, i + dx * k
                if not (1 <= a < v.H - 1 and 1 <= c < v.W - 1) or v.pris[a - abs(dx):a + abs(dx) + 1, c - abs(dz):c + abs(dz) + 1].any() or abs(float(v.sol[a, c]) - y) > 1.6:
                    break
                n += 1
            note = max(note, n)
        return note
    import numpy as np
    for b in list(v.b):
        if not b["nom"].startswith(("jardin_cabanon", "jardin_serre", "jardin_garage", "urbain_abri", "urbain_garage", "urbain_serre")) or b.get("parent") is None:
            continue
        a = devant(b, b["q"])
        if a >= 3:
            continue
        c = devant(b, b["q"] + 2)
        if c > a:
            b["q"] = (b["q"] + 2) % 4
            a = c
        print("   ", b["nom"], b["x"], b["z"], "porte dégagée sur", int(a), "blocs", "(retournée)" if c == a else "")


def finir(v, fam="chene", arbres=5, bancs=3, etals=0, voitures=0, lampes=True, garees=.12):
    import _jardins as J
    J.annexes(v, part_garage=.18, part_abri=.4, part_serre=.10, part_bucher=.35)
    portes_libres(v)
    v.parcelles()
    J.tout_amenager(v)
    for p in v.places:
        J.place_vivante(v, p["nom"], arbres=arbres, fam=fam, bancs=bancs, etals=etals, jardinieres=3, lampes=2 if lampes else 0, voitures=voitures)
    affiche(v)
    v.cloturer(lambda b: b.get("clot"))
    J.breches(v)
    if lampes:
        J.lampadaires(v, pas=34, allumes=.2)
    J.trottoirs(v)
    J.garees(v, part=garees, epave=.5)
    return v


VILLAGE = ["maison_colombages", "maison_village_lucarnes", "maison_brique_equerre", "ferme_maison_seule", "ferme_longere_seule", "maison_bois_galerie"]


def valdoree(v):
    """Village de vignerons au bord du lac : domaine, chai, rangs de vigne sur le coteau."""
    import _jardins as J
    v.rue("rue_vignes", "ruelle", [grande(v, -212, 577), (-210, 556), (-219, 532), (-214, 506), (-194, 490), (-168, 492), (-154, 512), (-158, 542), grande(v, -166, 573)], onde=(1.0, 60))
    v.place("place_pressoir", [(-206, 545), (-182, 543), (-178, 562), (-204, 566)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", -196, 551, 0, style="rien", verifier=False)
    v.sur("maison_de_maitre", "rue_vignes", (-181, 490), "g", retrait=4, style="maison")
    v.sur("hameau_chai", "rue_vignes", (-214, 508), "g", retrait=2, style="commerce")
    v.remplir("rue_vignes", "d", 6, -6, VILLAGE, "village", ecart=(4, 8), limite=5)
    v.remplir("rue_vignes", "g", 60, -4, VILLAGE, "village", ecart=(5, 9), limite=3)
    v.remplir(nom(v, -200, 577), "d", 20, 90, VILLAGE + ["maison_plain_pied"], "village", ecart=(5, 9), limite=2)
    finir(v, etals=2)
    for x0, z0, x1, z1, pas in ((-262, 462, -226, 512, 3), (-146, 470, -122, 552, 3)):                 # la vigne : rangs bas, piquets
        for k, x in enumerate(range(x0, x1, pas)):
            J.ligne_cloture(v, [(x, z0 + (k * 5) % 7), (x, z1 - (k * 3) % 6)], "haie_basse", trous=[(x, z0 + 14 + (k * 17) % 30, 2)] if k % 3 == 0 else ())


def saint_aubert(v):
    """Village fortifié par des rescapés : palissade, tours de garde, porte sur la route."""
    import _jardins as J
    v.rue("rue_haute", "ruelle", [grande(v, 201, 62), (197, 40), (180, 22), (154, 15), (134, 28), (130, 54), (144, 78), grande(v, 176, 98)], onde=(1.0, 60))
    v.rue("rue_est", "ruelle", [grande(v, 238, 73), (246, 52), (238, 30), (216, 18), ("rue_haute", 190, 30)])
    v.place("place_puits", [(154, 38), (180, 40), (178, 60), (156, 62)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", 164, 46, 0, style="rien", verifier=False)
    v.poser("hameau_porte", 282, 63, 1, style="rien", verifier=False, route=1)
    for x, z in ((88, -22), (268, -8), (194, 116)):
        v.poser("hameau_tour_garde", x, z, 0, style="rien", verifier=False)
    v.sur("mitoyenne_boutique", "rue_haute", (180, 24), "g", retrait=1, style="village")
    v.remplir("rue_haute", "d", 6, -6, VILLAGE, "village", ecart=(4, 7), limite=5)
    v.remplir("rue_haute", "g", 8, -8, VILLAGE + ["maison_plain_pied"], "village", ecart=(4, 7), limite=4)
    v.remplir("rue_est", "d", 6, -6, VILLAGE, "village", ecart=(4, 7), limite=2)
    v.remplir(nom(v, 230, 72), "g", 8, 70, VILLAGE, "village", ecart=(4, 7), limite=2)
    finir(v, etals=2, garees=.05)
    J.ligne_cloture(v, [(150, 114), (118, 104), (92, 80), (82, 50), (82, 12), (92, -14), (122, -32), (168, -38), (210, -32), (244, -18), (274, 0), (286, 28), (286, 64)], "palissade")
    J.ligne_cloture(v, [(286, 84), (268, 96), (232, 104), (206, 112), (184, 122)], "palissade")


def les_etangs(v):
    """Hameau inondé : étangs débordés, maisons les pieds dans l'eau, ruelle sur la levée."""
    v.rue("levee", "ruelle", [grande(v, -30, 204), (-27, 228), (-38, 250), (-60, 262), (-82, 254), grande(v, -96, 242)], onde=(.8, 50))
    v.place("place_levee", [(-62, 214), (-42, 213), (-42, 230), (-60, 233)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", -55, 220, 0, style="rien", verifier=False)
    MA = ["pecheur_pierre", "maison_bois_galerie", "maison_bucheron", "ferme_longere_seule", "maison_village_lucarnes"]
    v.remplir("levee", "d", 6, -6, MA, "village", ecart=(5, 9), limite=3, degats=.5)
    v.remplir("levee", "g", 6, -6, MA, "village", ecart=(6, 10), limite=3, degats=.5)
    v.remplir(nom(v, -45, 203), "g", 8, 80, MA, "village", ecart=(6, 10), limite=2, degats=.5)
    finir(v, fam="saule", arbres=4, garees=.1)


def rochebrune(v):
    """Village de tailleurs de pierre : maisons mitoyennes sur la grande rue, chantier de taille, chapelle."""
    v.rue("rue_carriers", "ruelle", [grande(v, -640, 214), (-616, 220), (-598, 238), (-597, 264), (-608, 284), grande(v, -622, 294)], onde=(.8, 50))
    v.rue("rue_haute", "ruelle", [grande(v, -643, 236), (-666, 234), (-688, 248), (-692, 272), (-676, 290), (-650, 292), grande(v, -628, 286)])
    v.place("place_taille", [(-632, 234), (-612, 236), (-610, 262), (-626, 264)], "pave_rond")
    v.tracer()
    v.poser("hameau_fontaine", -627, 243, 0, style="rien", verifier=False)
    v.poser("petit_chapelle", -674, 246, 3, style="rien", verifier=False)
    g = nom(v, -640, 200)
    v.remplir(g, "d", 40, 96, ["mitoyenne_redents", "mitoyenne_brique", "mitoyenne_boutique", "mitoyenne_porche"], "mitoyen", ecart=0, retrait=1, limite=3)
    v.remplir(g, "g", 40, 92, ["mitoyenne_brique", "mitoyenne_porche", "mitoyenne_oriel"], "mitoyen", ecart=0, retrait=1, limite=2)
    v.remplir("rue_carriers", "g", 6, -6, VILLAGE, "village", ecart=(4, 8), limite=3)
    v.remplir("rue_haute", "d", 8, -8, VILLAGE, "village", ecart=(4, 8), limite=4)
    finir(v, etals=1, voitures=1)


def fontclaire(v):
    """Hameau de la fontaine : place ronde au carrefour, lavoir au bord de la rivière."""
    v.rue("rue_fontaine", "ruelle", [grande(v, 214, 728), (238, 720), (262, 726), (276, 744), (270, 766), grande(v, 254, 780)], onde=(.8, 50))
    v.place("place_fontaine", [(240, 734), (262, 738), (264, 756), (246, 764), (236, 752)], "pave_rond")
    v.tracer()
    v.poser("hameau_fontaine", 246, 742, 0, style="rien", verifier=False)
    v.remplir("rue_fontaine", "g", 6, -6, VILLAGE, "village", ecart=(4, 8), limite=4)
    v.remplir(nom(v, 210, 700), "d", 40, 130, VILLAGE + ["maison_plain_pied"], "village", ecart=(5, 9), limite=3)
    v.remplir(nom(v, 190, 795), "g", 10, 70, VILLAGE, "village", ecart=(5, 9), limite=2)
    v.remplir(nom(v, 210, 700), "g", 20, 60, ["mitoyenne_boutique", "maison_colombages"], "village", ecart=(4, 7), limite=1)
    finir(v, etals=2)


def montoire(v):
    """Village de potiers : deux ateliers et leurs fours bouteilles, briques et argile."""
    v.rue("rue_fours", "ruelle", [grande(v, 690, 757), (697, 734), (716, 718), (742, 720), (755, 740), (750, 764), grande(v, 726, 786)], onde=(.8, 50))
    v.rue("rue_basse", "ruelle", [grande(v, 658, 748), (653, 772), (664, 798), (690, 811), (716, 808), grande(v, 742, 803)])
    v.place("place_potiers", [(704, 738), (726, 736), (732, 752), (714, 764), (702, 756)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", 713, 746, 0, style="rien", verifier=False)
    v.sur("hameau_potier", "rue_fours", (742, 720), "g", retrait=2, style="commerce")
    v.sur("hameau_potier", "rue_basse", (664, 798), "d", retrait=2, style="commerce")
    MA = ["maison_brique_equerre", "mitoyenne_brique", "maison_colombages", "ferme_maison_seule", "ferme_longere_seule", "maison_village_lucarnes"]
    v.remplir("rue_fours", "g", 6, -6, MA, "village", ecart=(4, 8), limite=3)
    v.remplir("rue_basse", "d", 6, -6, MA, "village", ecart=(4, 8), limite=3)
    v.remplir("rue_basse", "g", 8, -8, MA, "village", ecart=(4, 8), limite=2)
    v.remplir(nom(v, 700, 760), "g", 60, 180, MA, "village", ecart=(5, 9), limite=2)
    finir(v, etals=2)


def la_combe(v):
    """Cité de mineurs au bout de la route : deux rangées de corons, cantine, chevalet au loin."""
    v.rue("rue_corons", "ruelle", [grande(v, -978, 328), (-982, 346), (-1000, 356), (-1022, 350), (-1034, 332)], onde=(.6, 40))
    v.tracer()
    v.sur("hameau_coron", "rue_corons", (-1008, 355), "g", retrait=2, style="village", etendue=(6, 12, 3))
    v.sur("hameau_coron", nom(v, -966, 290), (-966, 300), "g", retrait=2, style="village", etendue=(6, 12, 3))
    v.sur("hameau_coron", nom(v, -966, 290), (-967, 296), "d", retrait=2, style="village", etendue=(6, 12, 3))
    MI = ["maison_plain_pied", "maison_bucheron", "ferme_maison_seule", "mitoyenne_boutique"]
    v.remplir("rue_corons", "d", 4, -2, MI, "village", ecart=(5, 9), limite=2, dmax=7)
    v.remplir("rue_corons", "g", 44, -2, MI, "village", ecart=(5, 9), limite=1, dmax=7)
    v.remplir(nom(v, -966, 290), "g", 6, 60, MI, "village", ecart=(5, 9), limite=1, dmax=6)
    v.remplir(nom(v, -966, 290), "d", 4, 60, MI, "village", ecart=(5, 9), limite=1, dmax=6)
    finir(v, garees=.2)


def pont_rouge(v):
    """Hameau d'éleveurs : grande ferme en cour, étables, silo, prés clôturés."""
    import _jardins as J
    v.rue("rue_pres", "chemin", [grande(v, -191, 1002), (-194, 1024), (-212, 1042), (-236, 1036), (-244, 1012), (-232, 988), grande(v, -204, 962)], onde=(1.0, 60))
    v.tracer()
    v.poser("hameau_puits", -222, 1008, 0, style="rien", verifier=False)
    FE = ["ferme_maison_seule", "ferme_longere_seule", "ferme_grange", "ferme_etable", "ferme_hangar"]
    v.sur("ferme_grange", "rue_pres", (-212, 1042), "g", retrait=2, style="ferme")
    v.sur("ferme_silo", "rue_pres", (-236, 1036), "g", retrait=2, style="annexe")
    v.remplir("rue_pres", "d", 4, -4, FE, "ferme", ecart=(8, 12), limite=5)
    v.remplir("rue_pres", "g", 4, -4, FE + ["ferme_poulailler"], "ferme", ecart=(8, 12), limite=4, loin=400)
    v.remplir(nom(v, -200, 950), "g", 6, 80, ["ferme_longere_seule", "ferme_maison_seule", "maison_village_lucarnes"], "village", ecart=(6, 10), limite=2)
    finir(v, garees=.1)


def bois_noir(v):
    """Hameau brûlé : cinq maisons calcinées, deux encore debout, le puits au milieu."""
    v.rue("rue_cendres", "ruelle", [grande(v, -864, -256), (-858, -232), (-868, -210), (-892, -199), (-916, -205), grande(v, -934, -222)], onde=(.8, 50))
    v.place("place_cendres", [(-890, -227), (-872, -228), (-870, -212), (-886, -209)], "pave_rond")      # sur le replat : la pente reste en herbe
    v.tracer()
    v.poser("hameau_puits", -883, -222, 0, style="rien", verifier=False)
    B_ = ["hameau_maison_brulee", "hameau_brulee_charpente", "hameau_brulee_cheminee", "hameau_brulee_grange"]
    for m in B_:                                                             # quatre ruines, toutes différentes
        v.remplir("rue_cendres", "g", 4, -4, [m], "village", ecart=(5, 9), limite=1, loin=1, dmax=7.5)
    v.remplir("rue_cendres", "d", 4, -4, [B_[2], B_[3]], "village", ecart=(5, 9), limite=1, loin=1, dmax=7.5)
    v.remplir(nom(v, -880, -262), "d", 4, 60, ["maison_bucheron", "chalet_rondins"], "village", ecart=(8, 14), limite=1, dmax=7)
    v.remplir(nom(v, -880, -262), "g", 120, 220, ["maison_bucheron", "chalet_rondins"] + B_, "village", ecart=(8, 14), limite=2, dmax=7)
    finir(v, arbres=2, bancs=1, lampes=False, garees=.12)


def lavandou(v):
    """Hameau de pêcheurs au-dessus de la rivière : maisons à remise de barque, séchoirs à filets."""
    import _jardins as J
    v.rue("rue_filets", "ruelle", [grande(v, -1080, 1481), (-1098, 1470), (-1118, 1478), (-1122, 1498), grande(v, -1112, 1514)], onde=(.6, 40))
    v.place("place_filets", [(-1112, 1484), (-1096, 1482), (-1094, 1498), (-1108, 1502)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", -1106, 1488, 0, style="rien", verifier=False)
    PE = ["pecheur_pierre", "pecheur_haute", "maison_village_lucarnes", "maison_bois_galerie"]
    v.remplir("rue_filets", "d", 2, -2, PE, "village", ecart=(4, 8), limite=4, dmax=7)
    v.remplir("rue_filets", "g", 2, -2, PE, "village", ecart=(4, 8), limite=1, dmax=6)
    v.remplir(nom(v, -1080, 1520), "d", 20, 130, PE, "village", ecart=(5, 9), limite=3)
    v.remplir(nom(v, -1080, 1520), "g", 20, 130, PE, "village", ecart=(5, 9), limite=2)
    v.remplir(nom(v, -1060, 1492), "g", 10, 60, PE, "village", ecart=(5, 9), limite=2)
    finir(v, etals=1)
    for x, z in ((-1101, 1486), (-1099, 1496), (-1128, 1488)):
        J.objet(v, "m", x, z, "casier_peche", "south")


def hautecol(v):
    """Relais de col : chalets, auberge, maison de bûcheron, neige pas loin."""
    v.rue("rue_col", "ruelle", [grande(v, 637, -446), (660, -444), (673, -426), (668, -404), grande(v, 654, -390)], onde=(.6, 40))
    v.place("place_relais", [(645, -432), (662, -430), (662, -412), (648, -408)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", 651, -424, 0, style="rien", verifier=False)
    CH = ["chalet_montagne", "chalet_rondins", "chalet_pointu", "maison_bucheron"]
    v.sur("petit_refuge", nom(v, 636, -440), (668, -376), "d", retrait=3, style="chalet")
    v.remplir("rue_col", "g", 2, -2, CH, "chalet", ecart=(4, 8), limite=2, dmax=7)
    v.remplir(nom(v, 636, -440), "d", 10, 150, CH, "chalet", ecart=(5, 9), limite=2, dmax=9)
    v.remplir(nom(v, 636, -440), "g", 6, 90, ["chalet_montagne", "chalet_rondins"], "chalet", ecart=(5, 9), limite=2, dmax=9)
    finir(v, fam="sapin", arbres=3)


def rive_est(v):
    """Hameau en quarantaine : poste sanitaire sur la place, portes condamnées, barrages."""
    v.rue("rue_ouest", "ruelle", [grande(v, 899, 984), (874, 988), (857, 1006), (862, 1030), grande(v, 894, 1038)], onde=(.6, 40))
    v.place("place_tri", [(865, 996), (887, 994), (887, 1018), (867, 1020)], "pave_rond")
    v.tracer()
    v.poser("hameau_quarantaine", 867, 1000, 0, style="rien", verifier=False)
    MA = VILLAGE + ["maison_plain_pied"]
    v.remplir("rue_ouest", "g", 6, -6, MA, "village", ecart=(5, 9), limite=4, degats=.35)
    v.remplir(nom(v, 897, 1000), "d", 6, 100, MA, "village", ecart=(5, 9), limite=2, degats=.35)
    v.remplir(nom(v, 897, 1000), "g", 6, 100, MA, "village", ecart=(5, 9), limite=2, degats=.35)
    for cote in "dg":                                                       # au sud de la place, et sur la route de l'ouest
        v.remplir(nom(v, 897, 1000), cote, 112, 232, MA, "village", ecart=(6, 12), limite=2, dmax=6, degats=.35)
        v.remplir(nom(v, 850, 956), cote, 8, 70, MA, "village", ecart=(6, 12), limite=1, dmax=6, degats=.35)
    finir(v, arbres=3, garees=.2)


def dessiner(ident):
    import time
    t = time.time()
    v = ouvrir(ident)
    globals()[ident](v)
    v.sauver()
    d = U.ILE / "planches/petits/hameaux"
    d.mkdir(parents=True, exist_ok=True)
    v.image(str(d / (ident + ".jpg")), 4)
    print("%-13s %2d bâtiments (%d avec annexes), %.0f s" % (ident, sum(b.get("parent") is None for b in v.b), len(v.b), time.time() - t), [b["nom"] for b in v.b if b.get("parent") is None], v.avis[:6], flush=True)
    return v


if __name__ == "__main__":
    for q in sys.argv[1:] or IDS:
        try:
            dessiner(q)
        except Exception:
            import traceback
            print("EN PANNE :", q); traceback.print_exc()
