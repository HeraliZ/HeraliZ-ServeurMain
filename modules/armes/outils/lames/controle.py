#!/usr/bin/env python3
"""Contrôle automatique des gestes, joués comme dans le jeu (joueur.py, fondus compris) :
  - l'arme ne traverse pas les avant-bras (hors de la main qui la tient) ;
  - le bout du bras (coude) ne se voit jamais à l'écran ;
  - départ et fin exactement sur la pose de repos ; pas de saut d'une image à l'autre.
usage : controle.py <arme> [gestes...]"""
import importlib
import math
import sys

import numpy as np

import fabrique
import joueur
import moteur as M

ORIG = {"kukri": (1.4, 0.5), "katana": (1.9, 0.5)}
OS_ARME = {"executor": "executor"}
TAN_V = math.tan(math.radians(35)); TAN_H = TAN_V * 16 / 9


def points_arme(m, os_):
    """Coins et milieux des faces de l'arme, dans le repère du modèle au repos, avec leur os."""
    mo = m.mondes({})
    P, N = [], []
    for o in m.descendants(os_):
        for q, n, uv, f, ic in m.quads(o):
            g = np.concatenate([q, [(q[0] + q[2]) / 2], [(q[0] + q[1]) / 2], [(q[1] + q[2]) / 2], [(q[2] + q[3]) / 2], [(q[3] + q[0]) / 2]])
            P.append((mo[o] @ np.c_[g, np.ones(len(g))].T).T[:, :3]); N += [o] * len(g)
    return np.concatenate(P), np.array(N)


def main():
    arme = sys.argv[1]
    noms = sys.argv[2:] or None
    if arme in ORIG:
        mod = importlib.import_module(arme + "_gestes")
        geo = str(M.MELEE / ("geo_models/melee/%s_geo.json" % arme))
        clips = {n: M.Clip(n, a) for n, a in mod.tout(geo, noms)["animations"].items()}
        R = mod.rig(geo)
    else:                       # arme déjà en jeu : pour comparer
        import rig as RG
        mod = None
        clips = M.lire_animations(M.MELEE / ("animations/melee/%s.animation.json" % arme))
        clips = {n: c for n, c in clips.items() if not noms or n in noms or n == "static_idle"}
        ORIG[arme] = (0.0, 0.0)
        geo = M.MELEE / ("geo_models/melee/%s_geo.json" % arme)
        if not geo.exists():    # lame sans skin : hors du jeu depuis le 24/12, gardée pour les outils
            geo = M.DEPOT / ("modules/armes/outils/melee_base/geo/%s_geo.json" % arme)
        R = RG.Rig(geo, OS_ARME.get(arme, arme), fabrique.Fabrique("x"), (0, 0, 0))
    m = R.m
    os_arme = R.arme
    P, N = points_arme(m, os_arme)
    im0 = np.linalg.inv(m.mondes({})[os_arme])
    Ph = np.c_[P, np.ones(len(P))].T
    cam = m.camera()
    y0, z0 = ORIG[arme]
    s = y0 - P[:, 1]
    repos = clips["static_idle"].pose(0)
    for nom, c in clips.items():
        if nom == "static_idle" or nom.startswith(("run", "walk", "idle")):
            continue
        j = joueur.Joueur(clips)
        j.pistes[1] = joueur.Lecture(clips["static_idle"], joueur.ARRET); j.pistes[1].court, j.pistes[1].arrete = False, True
        j.lancer(1, nom, joueur.ARRET, 0.2 if nom.startswith("melee") else 0.0)
        pire = {"droit": (0, 0, ""), "gauche": (0, 0, "")}
        coude = {"droit": [], "gauche": []}
        n = int(round(c.duree * 60))
        av = None
        saut = (0, 0)
        vit = []
        for i in range(n + 1):
            t = i / 60.0
            po = j.pose()
            mo = m.mondes(po)
            W = cam @ mo[os_arme] @ im0
            Q = (W @ Ph)[:3].T
            vit.append(Q[:: max(1, len(Q) // 40)])
            for cle, os_, long_ in (("droit", "righthand", None), ("gauche", "lefthand", None)):
                p0, R0 = R.bras[os_]
                A = cam @ mo[os_]
                inv = np.linalg.inv(A)
                L = (inv[:3, :3] @ Q.T).T + inv[:3, 3]
                L = (L - p0) @ R0
                # boîte du bras : x, z dans [-2, 2] ; y de +2,6 (bout du poing) à -15,4 (coude) ; la main tient l'arme au-dessus de -2,3
                haut = -2.3 if cle == "droit" else getattr(mod, "MAIN_GAUCHE", -2.3 if arme == "katana" else 2.6)
                prof = np.minimum.reduce([2 - np.abs(L[:, 0]), 2 - np.abs(L[:, 2]), haut - L[:, 1], L[:, 1] + 15.4])
                k = int(np.argmax(prof))
                if prof[k] > pire[cle][0]:
                    pire[cle] = (float(prof[k]), t, N[k])
                # coude visible ?
                e = np.array([[a, -15.4, b] for a in (-2, 0, 2) for b in (-2, 0, 2)], float) @ R0.T + p0
                E = (A[:3, :3] @ e.T).T + A[:3, 3]
                vis = (E[:, 2] < -0.8) & (np.abs(E[:, 0]) < -E[:, 2] * TAN_H) & (np.abs(E[:, 1]) < -E[:, 2] * TAN_V)
                if vis.any():
                    coude[cle].append(t)
            for _ in range(4):
                j.avancer(1 / 240.0)
        V = np.array(vit)
        v = np.linalg.norm(np.diff(V, axis=0), axis=2).max(1)
        acc = np.abs(np.diff(v))
        fin = c.pose(c.duree); deb = c.pose(0)
        def ecart(p):
            e = 0
            for o, cs in p.items():
                for k, x in cs.items():
                    r = repos.get(o, {}).get(k)
                    if r is None:
                        r = np.zeros(3) if k != "scale" else np.ones(3)
                    df = np.abs(np.asarray(x) - r)
                    if k == "rotation":
                        df = np.abs((df + 180) % 360 - 180)
                    e = max(e, df.max())
            return e
        print("%-10s %.2f s | bras droit %.2f (%.2f s, %s) | bras gauche %.2f (%.2f s, %s) | coude visible d:%s g:%s | écart au repos départ %.2f fin %.3f | pointe max %.0f pts/s, plus grand à-coup %.1f à %.2f s"
              % (nom, c.duree, *pire["droit"], *pire["gauche"], plage(coude["droit"]), plage(coude["gauche"]), ecart(deb), ecart(fin), v.max() * 60, acc.max() * 60, (int(np.argmax(acc)) + 1) / 60))


def plage(l):
    return "non" if not l else "%.2f-%.2f (%d im.)" % (min(l), max(l), len(l))


if __name__ == "__main__":
    main()
