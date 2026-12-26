"""Le grand platane tombé : arraché dans la cour, il a traversé un immeuble de part en part, franchit la rue au-dessus des voitures et s'est couché dans les étages de l'immeuble d'en face.
On marche sur le tronc : premier étage d'un côté, troisième étage de l'autre."""
import registre as R
from registre import batiment

RUE = 20                                                               # de façade à façade


def rien_en_l_air(v):
    """Aucun bloc de l'arbre sans appui : une branche garde ce qui touche le tronc par une face, ou ce qui repose sur un toit, un plancher ou un mur ; le reste (et le lierre qui y pendait) s'en va. Rend le nombre de blocs ôtés."""
    import blocs as B
    import numpy as np
    from scipy import ndimage as nd
    noms = [n or "" for n in B.NOMS]
    bois = np.array([any(q in n for q in ("_log", "_wood", "mangrove_roots")) for n in noms])
    feuille = np.array(["_leaves" in n for n in noms])
    plein = np.array([i > 1 and bool(n) and bool(B.DEFS[n.split("[")[0]].get("plein")) for i, n in enumerate(noms)])
    a, ote = v.a, 0
    for famille in (bois, feuille):
        m = famille[a]
        lab, k = nd.label(m)
        if not k:
            continue
        appui = plein[a] & ~m
        touche = np.zeros(a.shape, bool)
        for axe, sens in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)):
            q = np.roll(appui, sens, axe)
            q[tuple((0 if sens > 0 else -1) if e == axe else slice(None) for e in range(3))] = False
            touche |= q
        taille = np.bincount(lab.ravel(), minlength=k + 1)
        taille[0] = 0
        tenu = np.unique(lab[touche & m])
        garde = np.zeros(k + 1, bool)
        garde[tenu] = True
        if famille is bois:
            garde[taille.argmax()] = True
        garde[0] = True
        t = ~garde[lab]
        ote += int(t.sum())
        a[t] = 1
    pend = [i for i, q in enumerate(noms) if any(w in q for w in ("weeping_vines", "cave_vines", "hanging_roots", "liane", "mousse_pend", "spore_blossom"))]
    pose_ = [i for i, q in enumerate(noms) if q.split("[")[0].split(":")[-1] in ("grass", "fern", "tall_grass", "large_fern", "moss_carpet", "azalea", "flowering_azalea", "dandelion", "poppy", "brown_mushroom")]
    cote = {"north": (0, -1, 0), "south": (0, 1, 0), "west": (0, 0, -1), "east": (0, 0, 1), "up": (1, 0, 0)}
    for _ in range(12):                                                # lierre : une face posée contre un bloc plein, ou la même face sur la liane du dessus
        n = 0
        for y, z, x in np.argwhere(np.isin(a, [i for i, q in enumerate(noms) if q.startswith("minecraft:vine")])):
            faces = [f for f in cote if f + "=true" in noms[a[y, z, x]]]
            ok = False
            for f in faces:
                dy, dz, dx = cote[f]
                Y, Z, X = y + dy, z + dz, x + dx
                if 0 <= Y < a.shape[0] and 0 <= Z < a.shape[1] and 0 <= X < a.shape[2] and (plein[a[Y, Z, X]] or feuille[a[Y, Z, X]]):
                    ok = True
                elif f != "up" and y + 1 < a.shape[0] and noms[a[y + 1, z, x]].startswith("minecraft:vine") and f + "=true" in noms[a[y + 1, z, x]]:
                    ok = True
            if not ok:
                a[y, z, x] = 1
                n += 1
        for y, z, x in np.argwhere(np.isin(a, pend)):                  # lianes et mousses pendantes : il leur faut quelque chose au-dessus
            h = a[y + 1, z, x] if y + 1 < a.shape[0] else 1
            if not (plein[h] or feuille[h] or h in pend):
                a[y, z, x] = 1
                n += 1
        for y, z, x in np.argwhere(np.isin(a, pose_)):                 # herbes et pousses : il leur faut quelque chose dessous
            h = a[y - 1, z, x] if y else 1
            if h <= 1 or noms[h].startswith("minecraft:vine") or h in pend:
                a[y, z, x] = 1
                n += 1
        ote += n
        if not n:
            break
    return ote


def murs_nus(v, al, z0, z1, part=.85):
    """Fenêtres et lierre sur les deux grands murs aveugles d'un immeuble (est et ouest) : une sur deux a ses volets fermés, l'autre les a ouverts, store baissé derrière."""
    import blocs as B
    plein = lambda x, y, z: v.dedans(x, y, z) and v.lire(x, y, z) > 1 and B.DEFS[B.base(v.nom_de(x, y, z))].get("plein")  # noqa: E731
    for cote, sens, attache in (("west", 1, "east"), ("east", -1, "west")):
        mur = {}
        for z in range(z0, z1 + 1):
            for y in range(1, v.h - 1):
                x = 0 if sens > 0 else v.l - 1
                for k in range(4):
                    if plein(x + sens * k, y, z):
                        if k:
                            mur[z, y] = x + sens * (k - 1)              # case libre juste devant le mur
                        break
        bois = ("spruce_trapdoor", "spruce_trapdoor", "dark_oak_trapdoor")[int(al.integers(3))]
        pris, tour = set(), int(al.integers(2))
        for ka, za in enumerate((z0 + 4, z0 + 13)):
            for e in range(5):
                c = [(za + i, 2 + 4 * e + j) for i in (0, 1) for j in (0, 1)]
                if al.random() < part and all(q in mur for q in c) and all(mur[q] == mur[c[0]] and v.libre(mur[q], q[1], q[0]) for q in c):
                    battants = [(za + i, 2 + 4 * e + j) for i in (-1, 2) for j in (0, 1)]
                    if (ka + e + tour) % 2 == 0 and all(q in mur and mur[q] == mur[c[0]] and v.libre(mur[q], q[1], q[0]) for q in battants):
                        for z, y in c:
                            v.pose(mur[z, y], y, z, "d:store_venitien[facing=%s]" % cote)
                        c = battants + c
                    else:
                        battants = c
                    for z, y in battants:
                        v.pose(mur[z, y], y, z, "%s[facing=%s,half=bottom,open=true]" % (bois, cote))
                    pris.update(c)
        for _ in range(4):                                             # langues de lierre qui montent du sol
            u, haut, large = float(al.uniform(z0 + 1, z1 - 1)), int(al.integers(5, 15)), float(al.uniform(1.4, 3.2))
            for y in range(1, haut):
                w = large * (1 - y / haut) ** .6 + .3
                for z in range(int(u - w), int(u + w) + 1):
                    if (z, y) in mur and (z, y) not in pris and v.libre(mur[z, y], y, z) and al.random() < .9:
                        v.pose(mur[z, y], y, z, "vine[%s=true]" % attache)


@batiment("urbain_arbre_pont", "ruine", (24, 34, 74), niveau=2, zones=("tcherno", "clairval"), cave=5, variantes=2, unique=False,
          note="deux immeubles face à face reliés par un arbre géant tombé en travers de la rue (la rue passe au milieu, d'est en ouest, z 34 à 53) ; ne pas aplanir")
def arbre_pont(v, al, o):
    import _degats as D
    a, b = o.get("a", "ville_immeuble_epicerie"), o.get("b", "ville_immeuble_coiffeur")
    if a not in R.TOUS or b not in R.TOUS:                             # aperçu d'un seul fichier : on charge les immeubles
        R.charger([str(R.ICI / "batiments/ville_immeubles.py")])
    A, Q = R.construire(a, 3), R.construire(b, 4)
    za, zb = 14, 14 + 20 + RUE
    v.coller(A, 1, 0, za, 0)
    v.coller(Q, 1, 0, zb, 2)
    v.notes["sol"] = "pilotis"
    # fondations jusqu'au terrain
    for z0 in (za, zb):
        v.boite(1, -5, z0 + 1, 22, -4, z0 + 18, "stone_bricks")
    # l'immeuble traversé : toit crevé, murs ouverts des deux côtés de la rue (avant l'arbre : il dégage lui-même son passage dans les gravats)
    try:
        D.trou_toit(v, 15, za + 9, rayon=4)
        D.mur_ouvert(v, 12, 4, za + 19, "south", largeur=7, hauteur=6)
        D.mur_ouvert(v, 12, 13, zb, "north", largeur=7, hauteur=5)
    except Exception as e:  # noqa: BLE001
        v.avis.append("dégâts : %s" % e)
    # l'arbre : souche dans la cour au nord, tronc qui monte vers le sud
    import blocs as B
    import numpy as np
    avant = v.a.copy()
    v.notes["passage"] = D.arbre_couche(v, (12, 1, 6), (12, 17, 62), diametre=4, essence="chene", cime=.66, racines=True, feuillage=.9, percer=True, mousse=.35, degager=3, lianes=.05)
    for y, z, x in np.argwhere((avant != v.a) & (avant > 1)):          # un meuble entamé par le tronc est écrasé : retiré en entier, jamais coupé en deux
        n, k = str(B.NOMS[avant[y, z, x]]), int(v.a[y, z, x])
        if n.startswith("heraliz_decors:") and "case=" in n and k > 1:
            v.a[y, z, x] = avant[y, z, x]
            D.enlever(v, int(x), int(y) - v.cave, int(z))
            v.a[y, z, x] = k
    try:
        D.lierre(v, ["south", "north"], densite=.3)
        D.verdure(v, 2, 1, za + 1, 21, 20, za + 18, densite=.25)
    except Exception as e:  # noqa: BLE001
        v.avis.append("dégâts : %s" % e)
    v.vide(18, 6, 24, 19, 7, 24)                                       # cloison crevée : la chambre du fond, coupée de sa porte par le tronc, reste accessible
    v.pose(18, 6, 24, "d:gravats[taille=petit]")
    murs_nus(v, al, za, za + 19)
    murs_nus(v, al, zb, zb + 19)
    rien_en_l_air(v)
    for x, z, f in ((4, 10, "north"), (19, 11, "north")):
        if v.libre(x, 1, z):
            v.conteneur(x, 1, z, ["t1_sacs_poubelle", "t2_caisse_outils"][x > 9], f)
    v.notes["entrees"] = [{"p": [8, 1, za + 20], "face": "south", "principale": True}, {"p": [15, 1, zb - 1], "face": "north", "principale": True}]
