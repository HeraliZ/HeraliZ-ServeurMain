"""Contrôle 2 : l'accès à pied. Pour chaque bâtiment de poses.json, parcours des cases où un joueur tient debout, depuis le pourtour de sa boîte (dehors)
et depuis ses entrées : pièces jamais atteintes, conteneurs de butin hors de portée (plus de 4,5 blocs de l'œil d'un joueur arrivé à pied, ou derrière un mur).

  python3 -I c2_acces.py [nom de bâtiment ou de ville …]     -> sorties/c2_acces.json
"""
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import commun as C  # noqa: E402
import lecteur as L  # noqa: E402

MARGE = 8
PORTEE = 4.5
VISEES = [(0.5, 0.5, 0.5), (0.5, 0.95, 0.5), (0.05, 0.5, 0.5), (0.95, 0.5, 0.5), (0.5, 0.5, 0.05), (0.5, 0.5, 0.95)]


def rayon_libre(cat, deco, o, t, cible):
    """Rien de plein entre l'œil o et le point t (les objets ne comptent pas : on vise entre eux) ; cible : case du conteneur."""
    d = np.array(t) - np.array(o)
    n = int(np.linalg.norm(d) / 0.12) + 2
    ny, nz, nx = cat.shape
    for k in range(1, n):
        p = np.array(o) + d * (k / n)
        y, z, x = int(np.floor(p[1])), int(np.floor(p[2])), int(np.floor(p[0]))
        if (y, z, x) == cible:
            return True
        if not (0 <= y < ny and 0 <= z < nz and 0 <= x < nx):
            return False
        c = cat[y, z, x]
        if (c == K.PLEIN or c == K.CLOTURE) and not deco[y, z, x]:
            return False
    return True


def juger(Ct, p, x0, z0, x1, z1, y0, y1, loot, entrees, emprise):
    """Rend (pièces jamais atteintes, butin hors de portée, nombre de cases atteintes)."""
    M = Ct.M
    N = M.boite(x0, z0, x1, z1)[y0 + 64:y1 + 64]
    D, P, S, E, cat = C.masques(N)
    ny, nz, nx = D.shape
    g = []
    b = np.zeros(D.shape, bool)
    b[:, 0, :] = b[:, -1, :] = b[:, :, 0] = b[:, :, -1] = True
    g += [tuple(v) for v in np.argwhere(D & b).tolist()]
    for e in entrees:
        ex, ey, ez = e
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                for h in (0, 1, -1):
                    g.append((ey + h - y0, ez + c - z0, ex + a - x0))
    A = C.parcours(D, P, E, g)
    # le même parcours sans les meubles : dit si c'est un meuble qui bouche
    N2 = np.where(K.CAT[N] == K.OBJET, 0, N)
    D2, P2, S2, E2, _ = C.masques(N2)
    A2 = C.parcours(D2, P2, E2, g)
    deco = K.DECOR[N]
    pieces = []
    if emprise:
        ex0, ez0, ex1, ez1 = emprise
        U = D & ~A
        sol = np.zeros_like(U)
        sol[1:] = np.isin(cat[:-1], (K.PLEIN, K.BAS))
        sol |= cat == K.BAS
        U &= sol
        dans = np.zeros_like(U)
        dans[:, max(0, ez0 - z0):ez1 - z0, max(0, ex0 - x0):ex1 - x0] = True
        U &= dans
        # couvert : un bloc plein quelque part au-dessus
        toit = np.zeros_like(U)
        plein = cat == K.PLEIN
        cum = np.cumsum(plein[::-1], axis=0)[::-1] > 0
        toit[:-2] = cum[2:]
        U &= toit
        lab, n = nd.label(U, structure=np.ones((3, 3, 3)))
        if n:
            tailles = nd.sum(U, lab, range(1, n + 1))
            objs = nd.find_objects(lab)
            for k in range(n):
                if tailles[k] < 6:
                    continue
                sl = objs[k]
                m = lab[sl] == k + 1
                # surface au sol : colonnes distinctes
                col = int(m.any(0).sum())
                if col < 6:
                    continue
                # une vraie pièce : au moins un carré de 2 x 2 au même niveau (sinon : dessous de toit en pente, rebord)
                carre = m[:, :-1, :-1] & m[:, 1:, :-1] & m[:, :-1, 1:] & m[:, 1:, 1:]
                if carre.sum() < 3:
                    continue
                pts = np.argwhere(m)
                c = pts[np.abs(pts - pts.mean(0)).sum(1).argmin()]
                yy, zz, xx = (int(c[0] + sl[0].start), int(c[1] + sl[1].start), int(c[2] + sl[2].start))
                sans = float(A2[sl][m].mean())
                pieces.append(dict(x=xx + x0, y=yy + y0, z=zz + z0, cases=int(tailles[k]), colonnes=col,
                                   boite=[sl[2].start + x0, sl[0].start + y0, sl[1].start + z0, sl[2].stop + x0 - 1, sl[0].stop + y0 - 1, sl[1].stop + z0 - 1],
                                   cause="un meuble bouche le passage" if sans > 0.5 else "aucune ouverture à pied"))
    hors = []
    for lx, ly, lz, nom in loot:
        cx, cy, cz = lx - x0, ly - y0, lz - z0
        if not (0 <= cx < nx and 0 <= cz < nz and 1 <= cy < ny - 1):
            continue
        res = None
        for T, cause in ((A, None), (A2, "un meuble bouche le passage")):
            a0, a1, b0, b1, c0, c1 = max(0, cy - 7), min(ny, cy + 4), max(0, cz - 5), min(nz, cz + 6), max(0, cx - 5), min(nx, cx + 6)
            pts = np.argwhere(T[a0:a1, b0:b1, c0:c1])
            if len(pts):
                pts = pts + (a0, b0, c0)
                o = np.stack([pts[:, 2] + 0.5, pts[:, 0] + 1.62, pts[:, 1] + 0.5], 1)
                dist = np.linalg.norm(o - (cx + 0.5, cy + 0.5, cz + 0.5), axis=1)
                ordre = np.argsort(dist)
                pres = ordre[dist[ordre] <= PORTEE + 0.45][:24]
                vu = False
                for q in pres:
                    for v in VISEES:
                        t = (cx + v[0], cy + v[1], cz + v[2])
                        if np.linalg.norm(o[q] - t) <= PORTEE and rayon_libre(cat, deco, o[q], t, (cy, cz, cx)):
                            vu = True
                            break
                    if vu:
                        break
                if vu:
                    res = cause or "ok"
                    break
                if T is A:
                    proche = float(dist.min())
            else:
                if T is A:
                    proche = 99.0
        if res == "ok":
            continue
        if res is None:
            res = "trop loin de toute case où l'on tient debout" if proche > PORTEE + 0.45 else "derrière un mur ou une clôture"
        hors.append(dict(x=lx, y=ly, z=lz, nom=nom, cause=res, proche=round(min(proche, 99), 1)))
    return pieces, hors, int(A.sum())


def main():
    Ct = C.Carte(garde=6)
    veut = set(sys.argv[1:])
    defauts = []
    stats = defaultdict(Counter)
    poses = sorted(Ct.poses, key=lambda p: ((p["x"] >> 9), (p["z"] >> 9), p["x"], p["z"]))
    for n, p in enumerate(poses):
        if veut and p["nom"] not in veut and p["ville"] not in veut:
            continue
        loot = [l for l in p.get("loot", []) if len(l) >= 4]
        lots = []
        if p["taille"][0] and p["taille"][2]:
            Lg, H, Pr, cave = p["taille"]
            x0, z0, x1, z1 = p["x"] - MARGE, p["z"] - MARGE, p["x"] + Lg + MARGE, p["z"] + Pr + MARGE
            y0, y1 = max(-63, p["y"] - cave - 4), min(318, p["y"] + H + 7)
            if loot:
                ly = [l[1] for l in loot]
                y0, y1 = max(-63, min(y0, min(ly) - 3)), min(318, max(y1, max(ly) + 4))
            dans = [l for l in loot if x0 + 1 <= l[0] < x1 - 1 and z0 + 1 <= l[2] < z1 - 1]
            lots.append((x0, z0, x1, z1, y0, y1, dans, [e["m"] for e in p["entrees_m"]], (p["x"], p["z"], p["x"] + Lg, p["z"] + Pr)))
            loot = [l for l in loot if l not in dans]
        # butin posé dehors (aménagements) : par dalles de 48 blocs
        par = defaultdict(list)
        for l in loot:
            par[l[0] // 48, l[2] // 48].append(l)
        for (gx, gz), ll in par.items():
            ys = [l[1] for l in ll]
            lots.append((gx * 48 - MARGE, gz * 48 - MARGE, gx * 48 + 48 + MARGE, gz * 48 + 48 + MARGE, max(-63, min(ys) - 6), min(318, max(ys) + 6), ll, [], None))
        for x0, z0, x1, z1, y0, y1, ll, ent, emp in lots:
            if (x1 - x0) * (z1 - z0) * (y1 - y0) > 9_000_000:
                stats[p["ville"]]["trop grand, non jugé"] += 1
                continue
            pieces, hors, na = juger(Ct, p, x0, z0, x1, z1, y0, y1, ll, ent, emp)
            stats[p["ville"]]["batiments"] += emp is not None
            stats[p["ville"]]["butin"] += len(ll)
            stats[p["ville"]]["butin hors de portée"] += len(hors)
            stats[p["ville"]]["pièces jamais atteintes"] += len(pieces)
            for q in pieces:
                if "conteneur" in p["nom"]:                      # l'intérieur d'un conteneur fermé : voulu
                    stats[p["ville"]]["conteneurs fermés (voulu)"] += 1
                    continue
                bx = q["boite"]
                butin_dedans = sum(1 for h in hors if bx[0] - 1 <= h["x"] <= bx[3] + 1 and bx[1] - 1 <= h["y"] <= bx[4] + 2 and bx[2] - 1 <= h["z"] <= bx[5] + 1)
                # une pièce fermée avec du butin dedans est grave ; grande et vide, moyenne ; un petit comble ou un recoin fermé, léger
                defauts.append(dict(controle=2, type="pièce jamais atteinte" if butin_dedans or q["colonnes"] >= 30 else "comble ou recoin fermé",
                                    gravite="grave" if butin_dedans else "moyen" if q["colonnes"] >= 30 else "leger", lieu=p["ville"], x=q["x"], y=q["y"], z=q["z"],
                                    batiment=p["nom"], sorte=Ct.sorte(p), local=[q["x"] - p["x"], q["y"] - p["y"], q["z"] - p["z"], p.get("quarts", 0)],
                                    detail="%d cases au sol (%d en tout), boîte %s : %s" % (q["colonnes"], q["cases"], q["boite"], q["cause"]), cause=q["cause"], colonnes=q["colonnes"]))
            for q in hors:
                defauts.append(dict(controle=2, type="butin hors de portée", gravite="grave" if q["cause"].startswith("trop loin") or q["proche"] > 2.5 else "moyen", lieu=p["ville"], x=q["x"], y=q["y"], z=q["z"],
                                    batiment=p["nom"], sorte=Ct.sorte(p), local=[q["x"] - p["x"], q["y"] - p["y"], q["z"] - p["z"], p.get("quarts", 0)],
                                    detail="%s : %s (case atteinte la plus proche à %.1f)" % (q["nom"], q["cause"], q["proche"]), cause=q["cause"]))
        if n % 100 == 0:
            print(n, len(defauts), flush=True)
    if veut:
        for d in defauts:
            print(d["type"], d["batiment"], d["x"], d["y"], d["z"], d["detail"])
        return
    json.dump(dict(stats={k: dict(v) for k, v in stats.items()}, defauts=defauts), open(C.SORTIE / "c2_acces.json", "w"), ensure_ascii=False, indent=0)
    print(len(defauts), "défauts")
    print(Counter((d["type"], d["cause"], d["sorte"]) for d in defauts).most_common())
    for l, c in sorted(stats.items(), key=lambda e: -e[1]["butin hors de portée"] - e[1]["pièces jamais atteintes"]):
        print("  %-18s %s" % (l, dict(c)))
    print("modèles :", Counter((d["batiment"], d["type"]) for d in defauts).most_common(40))


if __name__ == "__main__":
    main()
