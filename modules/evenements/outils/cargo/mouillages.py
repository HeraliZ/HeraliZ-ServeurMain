"""Mouillages et trajets du cargo : trouve sur la carte livrée les places où le navire peut jeter l'ancre au large, et la route qui y mène depuis le bord du monde puis en repart.
LECTURE SEULE de la carte (fonds_marins.py d'abord).
  python mouillages.py fonds.npz points.json sortie.json [image satellite] [aperçu.png]
Une place : assez de fond sous la quille, chaque tronçon touché par le navire est de la mer nue (aucun bloc posé, aucune plage : donc jamais une base ni une barque d'ouvrage), 70 à 130 blocs de
la côte (on y va à la nage), loin des extractions, de la plateforme, du laboratoire et du cargo échoué. Une route : au moins 60 blocs d'eau profonde de chaque bord, le long de la côte."""
import heapq
import json
import math
import sys

import numpy as np
from scipy import ndimage

LONG, LARGE, QUILLE = 58, 11, 52             # demi-longueur et demi-largeur du navire avec sa marge ; fond au plus à cette hauteur (quille à 56)
MER = 62
BORDURE = 2250
# (nom, x, z, distance minimale du navire)
INTERDITS = [("plateforme petroliere", -1880, 330, 420), ("laboratoire sous-marin", 1840, 1725, 420), ("cargo echoue", -928, 1630, 330), ("prison", 1690, -885, 330), ("port arctique", -280, -1255, 260)]


def main():
    d = np.load(sys.argv[1])
    F, H, x0, z0 = d["fond"], d["haut"], int(d["x0"]), int(d["z0"])
    extr = [(e[2], e[4]) for e in json.load(open(sys.argv[2], encoding="utf-8"))["extractions"]]
    P = 2                                                            # maille de recherche
    # mer nue : de l'eau à la surface, aucun bloc au-dessus du fond ; terre : le reste
    mer = F > -999
    terre = (H > MER) & (np.abs(np.arange(F.shape[0]) + z0)[:, None] <= BORDURE) & (np.abs(np.arange(F.shape[1]) + x0)[None] <= BORDURE)
    # petits blocs de glace et rochers isolés : pas une côte, mais à éviter
    lab, n = ndimage.label(terre)
    taille = ndimage.sum_labels(terre, lab, np.arange(1, n + 1))
    grande = np.isin(lab, 1 + np.where(taille > 6000)[0])
    cote = ndimage.distance_transform_edt(~grande[::P, ::P]) * P
    obst = ndimage.distance_transform_edt((mer & (F <= QUILLE))[::P, ::P]) * P
    # tronçons de mer nue et profonde
    tc = (mer & (F <= QUILLE + 2)).reshape(F.shape[0] // 16, 16, F.shape[1] // 16, 16).all((1, 3))

    def tr(x, z, dx, dz):
        a, b = (LONG, LARGE) if dx else (LARGE, LONG)
        i0, i1 = (z - b - z0) >> 4, (z + b - z0) >> 4
        j0, j1 = (x - a - x0) >> 4, (x + a - x0) >> 4
        return tc[i0:i1 + 1, j0:j1 + 1].all()

    def dist(x, z):
        return cote[(z - z0) // P, (x - x0) // P]

    C = []
    for z in range(-BORDURE + 160, BORDURE - 160, 16):
        for x in range(-BORDURE + 160, BORDURE - 160, 16):
            c = dist(x, z)
            if not 60 < c < 190:
                continue
            for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                bouts = [dist(x + dx * t, z + dz * t) for t in (-54, -27, 0, 27, 54)]
                m = min(bouts)
                if not 72 <= m <= 125 or not tr(x, z, dx, dz):
                    continue
                # tout droit 150 blocs avant et après : arrivée et départ dans l'axe
                if not all(obst[(z + dz * t - z0) // P, (x + dx * t - x0) // P] > 26 for t in range(-150, 151, 10)):
                    continue
                if any(math.hypot(x - a, z - b) < r for _, a, b, r in INTERDITS):
                    continue
                e = min(math.hypot(x - a, z - b) for a, b in extr)
                if e < 190:
                    continue
                # parallèle à la côte : les deux bouts à la même distance
                C.append((abs(bouts[0] - bouts[-1]) * .5 + abs(m - 90) * .4, x, z, dx, dz, m, e))
    print(len(C), "places possibles")
    C.sort()
    vis = [("ouest", -1750, 800), ("sud-ouest", -1500, 1750), ("sud", -200, 1950), ("est", 1900, 0), ("nord-est", 700, -1300), ("nord-ouest", -1500, -1300), ("sud-est", 1500, 1600)]
    # ------------------------------------------------------------------ routes (maille de 16)
    M = 16
    n = 2 * BORDURE // M
    X = -BORDURE + M * (np.arange(n) + .5)
    ob = obst[np.ix_(((X - z0) // P).astype(int), ((X - x0) // P).astype(int))]
    co = cote[np.ix_(((X - z0) // P).astype(int), ((X - x0) // P).astype(int))]
    for _, a, b, r in INTERDITS:
        ob = np.where(np.hypot(X[None] - a, X[:, None] - b) < min(r, 200), 0, ob)
    cout = np.where(ob > 34, 1 + np.abs(co - 175) / 160 + np.maximum(0, 70 - ob) / 12, np.inf)

    def route(dep, but):
        """A* de la case dep (x, z) à une case de but(i, j)."""
        s = (int((dep[1] + BORDURE) // M), int((dep[0] + BORDURE) // M))
        G, V, T = {s: 0.0}, {}, [(0.0, s)]
        while T:
            g, k = heapq.heappop(T)
            if g > G[k] + 1e-9:
                continue
            if but(*k):
                R = [k]
                while k in V:
                    k = V[k]
                    R.append(k)
                return [(float(X[j]), float(X[i])) for i, j in R[::-1]]
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    i, j = k[0] + a, k[1] + b
                    if (a or b) and 0 <= i < n and 0 <= j < n and np.isfinite(cout[i, j]):
                        q = g + math.hypot(a, b) * cout[i, j]
                        if q < G.get((i, j), 1e18):
                            G[i, j], V[i, j] = q, k
                            heapq.heappush(T, (q, (i, j)))
        return None

    def adoucir(L):
        """Points espacés, virages larges."""
        A = np.array(L, float)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))])
        t = np.arange(0, s[-1], 8)
        A = np.stack([np.interp(t, s, A[:, k]) for k in (0, 1)], 1)
        G = np.stack([ndimage.gaussian_filter1d(A[:, k], 13, mode="nearest") for k in (0, 1)], 1)
        G[0], G[-1] = A[0], A[-1]
        return G

    def virage(E, x, z, S):
        """Plus petit rayon de virage du trajet entier (blocs)."""
        A = np.array(E + [[x, z]] + S, float)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))])
        t = np.arange(0, s[-1], 40)
        A = np.stack([np.interp(t, s, A[:, k]) for k in (0, 1)], 1)
        u = np.unwrap(np.arctan2(*np.diff(A, axis=0).T[::-1]))
        return 40 / max(1e-6, float(np.abs(np.diff(u)).max()))

    def plage(x, z):
        """Huit points de la plage la plus proche où se tenir debout (joueurs à terre, corps, retours) : sol plat au bord de l'eau, rien au-dessus."""
        R = 260
        i0, j0 = z - R - z0, x - R - x0
        h = H[i0:i0 + 2 * R, j0:j0 + 2 * R]
        t = grande[i0:i0 + 2 * R, j0:j0 + 2 * R] & (h >= MER) & (h <= MER + 5)
        plat = t & (ndimage.maximum_filter(h, 5) == ndimage.minimum_filter(np.where(h < MER, 999, h), 5)) & (ndimage.minimum_filter(h, 5) >= MER)
        yy, xx = np.where(plat)
        if not len(yy):
            return None
        d = np.hypot(yy - R, xx - R)
        L = []
        for k in np.argsort(d):
            p = (int(xx[k]) + x - R, int(yy[k]) + z - R)
            if all(math.hypot(p[0] - q[0], p[1] - q[2]) >= 3 for q in L) and (not L or math.hypot(p[0] - L[0][0], p[1] - L[0][2]) < 26):
                L.append([p[0] + .5, int(h[yy[k], xx[k]]) + 1, p[1] + .5])
                if len(L) == 8:
                    return L
        return None

    def essai(c):
        s, x, z, dx, dz, m, e = c
        av, ap = (x - dx * 150, z - dz * 150), (x + dx * 150, z + dz * 150)
        bord = n - 3

        def loin(dep, mini, cote_):
            """Vers le bord du monde, mais pas tout droit : on longe la côte au moins « mini » blocs avant de prendre le large ; jamais du côté du navire (pas de demi-tour)."""
            return lambda i, j: (i <= 2 or j <= 2 or i >= bord or j >= bord) and math.hypot(X[j] - dep[0], X[i] - dep[1]) > mini and ((X[j] - dep[0]) * dx + (X[i] - dep[1]) * dz) * cote_ > 0
        ent = route(av, loin(av, 800, -1)) or route(av, loin(av, 400, -1))
        sor = route(ap, loin(ap, 300, 1)) or route(ap, loin(ap, 100, 1))
        if not ent or not sor:
            return None
        E, S = adoucir([av, *ent])[::-1], adoucir([ap, *sor])
        E, S = E[::4].tolist() + [E[-1].tolist()], S[::4].tolist() + [S[-1].tolist()]
        r = virage(E, x, z, S)
        # marge : aucune partie de la route à moins de 30 blocs d'un obstacle
        mini = min(float(obst[int((q[1] - z0) // P), int((q[0] - x0) // P)]) for q in E + S if abs(q[0]) < BORDURE - 4 and abs(q[1]) < BORDURE - 4)
        g = plage(x, z)
        if not g:
            return None
        return s + max(0, 90 - r) * 2 + max(0, 32 - mini) * 6, r, x, z, dx, dz, m, e, E, S, mini, g

    sortie = []
    for nom, a, b in vis:
        L = [c for c in C if math.hypot(c[1] - a, c[2] - b) < 620 and all(math.hypot(c[1] - q["x"], c[2] - q["z"]) > 700 for q in sortie)]
        L.sort(key=lambda c: c[0] + math.hypot(c[1] - a, c[2] - b) * .03)
        T, vus = [], []
        for c in L:
            if any(math.hypot(c[1] - q[0], c[2] - q[1]) < 90 and c[3:5] == q[2] for q in vus):
                continue
            vus.append((c[1], c[2], c[3:5]))
            t = essai(c)
            if t:
                T.append(t)
            if len(vus) >= 14:
                break
        if not T:
            print("rien :", nom)
            continue
        s, r, x, z, dx, dz, m, e, E, S, mini, g = min(T, key=lambda t: t[0])
        ll = lambda L: float(np.hypot(*np.diff(np.array(L), axis=0).T).sum())
        cap = {(1, 0): 0, (0, 1): 90, (-1, 0): 180, (0, -1): 270}[dx, dz]
        sortie.append(dict(nom=nom, x=x, z=z, cap=cap, cote=round(float(m)), extraction=round(e), entree=[[round(a), round(b)] for a, b in E], sortie=[[round(a), round(b)] for a, b in S], plage=g))
        fond = F[z - LONG - z0:z + LONG - z0, x - LONG - x0:x + LONG - x0].max()
        print("%-10s x %5d z %5d cap %3d  côte à %3d  extraction à %4d  fond le plus haut %d  entrée %4d blocs, sortie %4d, écart mini %d, virage le plus serré %d" % (nom, x, z, cap, m, e, fond, ll(E), ll(S), mini, r))
    json.dump(sortie, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if len(sys.argv) > 5:
        from PIL import Image, ImageDraw
        im = Image.open(sys.argv[4]).convert("RGB")
        D = ImageDraw.Draw(im)
        k = im.size[0] / (2 * BORDURE)
        f = lambda a: (float((a[0] + BORDURE) * k), float((a[1] + BORDURE) * k))
        for q in sortie:
            D.line([f(a) for a in q["entree"]] + [f((q["x"], q["z"]))], fill=(255, 210, 60), width=2)
            D.line([f((q["x"], q["z"]))] + [f(a) for a in q["sortie"]], fill=(255, 110, 70), width=2)
            c, s = math.cos(math.radians(q["cap"])), math.sin(math.radians(q["cap"]))
            D.line([f((q["x"] - 54 * c, q["z"] - 54 * s)), f((q["x"] + 54 * c, q["z"] + 54 * s))], fill=(255, 255, 255), width=5)
            D.text((f((q["x"], q["z"]))[0] + 8, f((q["x"], q["z"]))[1] - 14), q["nom"], fill=(255, 255, 255))
        im.save(sys.argv[5])


if __name__ == "__main__":
    main()
