#!/usr/bin/env python3
"""Épave de l'hélicoptère : le même appareil, posé sur le ventre, plié, brûlé, la queue arrachée à côté.   python epave.py [dossier]

La forme tient dans les boîtes de collision de fr.heraliz.airstrike.entity.HelicopterWreck.BOITES (controle.py) : on marche et on s'abrite
contre ce qu'on voit. Foyers du feu : points fire_0 à fire_3.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helicoptere as H                                                          # noqa: E402
import matieres as M                                                             # noqa: E402
from cuire import Atlas, bruit, marche                                           # noqa: E402
from ecrire import budget, geo, nombre                                                   # noqa: E402
from maille import Modele, Nappe, nrm, rot                                       # noqa: E402

COTE = 1024
# parti en fumée, éjecté, ou refait ici (arceaux, roues)
ABSENTS = {"etiquette", "pil_tete", "pil_corps", "pil_bras", "pil_jambe", "jante", "pneu", "montant", "planche", "console", "bouton", "lentille", "coque"}
Z_COUPE = 4.55                                       # la poutre a cédé là


def lisse(a, b, x):
    return marche(a, b, np.asarray(x, float))


def ventre(P):
    """Cabine : ventre écrasé au sol, nez froissé, toit affaissé, tôles cabossées, le tout couché de 8 degrés à droite."""
    Q = P.copy()
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    z = np.where(z < -3.5, -3.5 + (z + 3.5) * 0.74 + 0.05 * np.sin(z * 22) * lisse(-3.6, -4.3, z), z)
    y = y - 0.26 * lisse(1.9, 3.0, y) * np.exp(-((z + 0.3) / 1.5) ** 2)
    b = bruit(P, 1.35, 5, 2) - 0.5
    d = bruit(P, 3.6, 9, 1) - 0.5
    x = x * (1 + 0.10 * lisse(1.4, 0.6, y)) + 0.16 * b * np.sign(x)
    y = y + 0.13 * b + 0.05 * d
    z = z + 0.05 * d
    Q = np.stack([x, y - 0.64, z], -1)
    R = rot("y", 3) @ rot("z", -7) @ rot("x", 2.0)
    Q = Q @ R.T + [0.12, 0.10, 0]
    Q[..., 1] = np.where(Q[..., 1] < 0.02, 0.02 + (Q[..., 1] - 0.02) * 0.25, Q[..., 1])
    return Q


RQ = rot("y", 14) @ rot("z", 24) @ rot("x", -7)
TQ = np.array([3.45, 1.14, 8.50])


def queue(P):
    """Queue arrachée : tombée à droite, tournée, couchée sur le stabilisateur."""
    b = bruit(P, 2.1, 15, 3) - 0.5
    Q = P + np.stack([b * 0.10, b * 0.09, 0 * b], -1)
    return (Q - [0, 2.45, 7.25]) @ RQ.T + TQ


def modele():
    s = H.modele()
    m = Modele()
    m.partie("body")

    def prendre(n, f, garde=None, **k):
        """La nappe et son double en miroir, déformés par f ; la peinture reste celle de la forme d'origine."""
        for cote in ((1, -1) if n.miroir else (1,)):
            if garde and not garde(cote):
                continue
            G0, N0 = n.G * [cote, 1, 1], n.N * [cote, 1, 1]
            G = f(G0)
            if cote < 0:                            # même image, sens retourné
                q = Nappe("body", G[:, ::-1], n.mat, occulte=n.occulte, loin=n.loin, tol=max(n.tol, 0.014) * 2.4, tol_loin=n.tol_loin * 1.5, densite=n.densite, dur=n.dur, **{**n.p, **k})
                q.retourne = True
            else:
                q = Nappe("body", G, n.mat, occulte=n.occulte, loin=n.loin, tol=max(n.tol, 0.014) * 2.4, tol_loin=n.tol_loin * 1.5, densite=n.densite, dur=n.dur, **{**n.p, **k})
                q.retourne = False
            q.p["repos"] = (n.G, n.N)               # le côté droit peint les deux
            q.p.pop("carre", None)
            if n.miroir or n.p.get("image"):
                q.p["image"] = (n.p.get("image"), id(n)) if n.p.get("image") is None else n.p["image"]
            q.p["groupe"] = "fixe"
            q.occulte = True
            m.nappes.append(q)

    def dechirer(G, z, sens, graine):
        """Bord de coupe en dents : la ligne du bout avance et recule."""
        k = 7
        t = np.linspace(0, 1, G.shape[1])
        d = 0.24 * (bruit(np.stack([t * 9, t * 0, t * 0], -1), 1, graine, 2) - 0.35) * 2
        w = lisse(z - sens * 0.5, z, G[..., 2]) if sens > 0 else lisse(z - sens * 0.5, z, G[..., 2])
        G = G.copy()
        G[..., 2] += sens * d[None] * w
        o = lisse(z - sens * 0.28, z, G[..., 2]) * (bruit(np.stack([t * 14, t * 0, t * 0], -1), 1, graine + 4, 2) - 0.5)[None]
        G[..., 0] += np.sign(G[..., 0]) * o * 0.22
        G[..., 1] += (G[..., 1] - 2.25) * o * 0.8
        return G

    # ---------------------------------------------------------------- pièces reprises de l'appareil
    saut = {"glass", "rotor_blur", "tail_blur", "emit_nav_l", "emit_nav_r", "emit_strobe", "emit_cockpit"}
    for n in s.nappes:
        z = n.G[..., 2].mean()
        if n.partie in saut or n.partie.startswith(("rotor", "tail_rotor")) or n.mat in ABSENTS:
            continue
        if n.mat == "aile":                         # à droite pliée vers le haut, à gauche rompue net : le bout est au sol
            prendre(n, ventre_aile_d, garde=lambda c: c > 0)
            prendre(n, lambda P: ventre(np.where([1, 0, 0], np.maximum(P, -1.52 - 0.10 * np.sin(P[..., 2:3] * 17)), P)), garde=lambda c: c < 0)
            if n.G[..., 0].max() > 2:
                prendre(n, lambda P: aile_g(np.where([1, 0, 0], np.minimum(P, -1.60 - 0.10 * np.sin(P[..., 2:3] * 17)), P)), garde=lambda c: c < 0)
            continue
        if z < Z_COUPE and n.G[..., 1].max() > 0.28 and not (n.G[..., 0].min() > 1.15 and not n.partie.startswith("gun")) and not n.partie.startswith("gun"):
            if n.mat == "metal_clair" and n.G[..., 2].max() < -4.0:
                continue                            # perches du nez, arrachées
            prendre(n, ventre)
        elif z > 6.0:
            prendre(n, queue)
        elif n.G[..., 0].min() > 1.15:              # au bout des ailettes : à droite encore accroché, à gauche tombé au sol
            prendre(n, ventre_aile_d, garde=lambda c: c > 0)
            prendre(n, aile_g, garde=lambda c: c < 0)
        elif n.partie == "gun_r" or n.partie == "gun_r/barrels":
            prendre(n, ventre_aile_d)
    # coque : l'avant (ouvert sur le poste, comme l'appareil) et la queue, bords déchirés
    S, P0 = H.seuil, H.Z_POSTE
    for f, morceaux, sens, gr in ((ventre, ((None, Z_COUPE, -90, S, 100, 40), (None, P0[0], S, 90, 16, 14), (P0[1], Z_COUPE, S, 90, 70, 16)), 1, 3),
                                  (queue, ((Z_COUPE + 0.15, None, -90, 90, 60, 48),), -1, 8)):
        for k0, (z0, z1, a0, a1, nz, na) in enumerate(morceaux):
            for cote in (1, -1):
                G = Modele.coque(H.COQUE, a0, a1, z0=z0, z1=z1, nz=nz, na=na)
                n = Nappe("body", G, "coque", dehors=("vec", Modele.dehors_coque(G)))
                G0, N0 = n.G, n.N
                bout = Z_COUPE if sens > 0 else Z_COUPE + 0.15
                D = f(dechirer(G0, bout, sens, gr + (cote < 0) * 31 + k0) * [cote, 1, 1])
                k = dict(tol=0.036, tol_loin=0.10, densite=1.15, image="coque%d_%d" % (sens, k0), dur=(0, 0, 0, 0), tole=1)
                q = Nappe("body", D if cote > 0 else D[:, ::-1], "coque", **k)
                q.retourne = cote < 0
                q.p["repos"] = (G0, N0)
                m.nappes.append(q)
                if k0 == 1:
                    continue
                # dedans : paroi sombre visible par la coupe
                T = G0[-14:] if sens > 0 else G0[:14]
                I = f((T * [0.93, 1, 1]) * [cote, 1, 1])
                i = Nappe("body", I[:, ::-1] if cote > 0 else I, "dedans", tol=0.05, loin=False, densite=0.5, image="dedans%d_%d" % (sens, k0))
                i.retourne = False
                m.nappes.append(i)
        c = np.array([0, 2.25, Z_COUPE - 0.9 if sens > 0 else Z_COUPE + 0.95])
        e = m.disque("body", c, (0, 0, sens), 0.42, "dedans", na=6, tol=0.05, loin=False)
        e.G, e.p["carre"] = f(e.G), False
        e.N = np.broadcast_to(nrm(f(c + np.array([0, 0, sens * 0.1])) - f(c)), e.G.shape).copy()
        e.retourne = False
    # ---------------------------------------------------------------- arceaux des verrières, sans verre
    for S, zs in ((H.VERRIERE_AV, (-4.0, -3.66, -2.98)), (H.VERRIERE_AR, (-2.72, -2.42, -1.72))):
        for z in zs:
            for cote in (1, -1):
                G = Modele.coque(S, a0=-5, z0=z - 0.03, z1=z + 0.03, nz=3, na=30)
                n = Nappe("body", G, "arceau", dehors=("vec", Modele.dehors_coque(G)))
                D = ventre(n.G * [cote, 1, 1])
                q = Nappe("body", D if cote > 0 else D[:, ::-1], "arceau", tol=0.02, loin=False, double=True, image="arceau", occulte=False, densite=0.6)
                q.retourne = cote < 0
                q.p["repos"] = (n.G, n.N)
                m.nappes.append(q)
        z0, z1 = zs[0], zs[1]
        zz = np.linspace(z0, z1, 10)
        A = [Modele.coque(S, a0=60, z0=z, z1=z + 1e-3, nz=2, na=6)[0][-1] for z in zz]
        P = np.array([[[-0.022, a[1], z], [0.022, a[1], z]] for a, z in zip(A, zz)])
        q = Nappe("body", ventre(P)[:, ::-1], "arceau", tol=0.02, loin=False, double=True, occulte=False, densite=0.6, dehors=("vec", np.array([0, 1.0, 0])))
        q.retourne = False
        m.nappes.append(q)
    # ---------------------------------------------------------------- rotor : moyeu penché, deux pales pliées, une cassée net, deux au sol
    Hc = ventre(np.array([H.MOYEU]))[0] + [0, -0.02, 0]
    Rh = rot("z", -9) @ rot("x", 6)
    for n in s.nappes:
        if n.partie == "rotor" and n.mat == "metal_fonce" and n.G[..., 0].std() < 0.35 and not n.p.get("image"):
            prendre(n, lambda P: (P - H.MOYEU) @ Rh.T + Hc)
    pales = [n for n in s.nappes if n.partie == "rotor/pales"][:3]

    def pale(pose, bout=1.0):
        for n in pales:
            G0 = n.G
            r = (G0[..., 2] - H.MOYEU[2]) * -1      # première pale : vers -z
            G = pose(G0[..., 0], G0[..., 1] - H.MOYEU[1], np.minimum(r, bout * H.R_PALE), r)
            q = Nappe("body", G, n.mat, occulte=True, tol=0.02, tol_loin=0.09, densite=n.densite, dur=n.dur, **{k: v for k, v in n.p.items() if k not in ("groupe",)})
            q.p["repos"], q.p["image"], q.retourne = (n.G, n.N), n.p["image"], False
            m.nappes.append(q)

    def tenue(az, chute, vrille):
        d0 = Rh @ np.array([math.sin(az), 0, -math.cos(az)])
        l0 = np.array([math.cos(az), 0, math.sin(az)])

        def f(x, y, r, _):
            a = vrille * (r / H.R_PALE) ** 2
            t = np.clip((r - 1.1) / (H.R_PALE - 1.1), 0, 1)
            yy = -chute * t ** 1.7
            hor = r - 0.10 * chute * t ** 2.4
            P = Hc + d0 * hor[..., None] + l0 * (x * np.cos(a) - y * np.sin(a))[..., None]
            P[..., 1] += yy + x * np.sin(a) + y * np.cos(a)
            P[..., 1] = np.maximum(P[..., 1], 0.03 + 0.4 * (y + 0.04))
            return P
        return f

    def ausol(cx, cz, az, pli):
        def f(x, y, r, _):
            t = r - 3.4
            u = np.array([math.sin(az), 0, -math.cos(az)])
            v = np.array([math.cos(az), 0, math.sin(az)])
            P = np.array([cx, 0.07, cz]) + u * t[..., None] + v * (x + pli * t * t * 0.05)[..., None]
            P[..., 1] += np.maximum(y, -0.03) * 0.8 + 0.10 * np.abs(np.sin(t * 0.8 + cx))
            return P
        return f
    pale(tenue(math.radians(68), 2.55, 0.5))
    pale(tenue(math.radians(-104), 2.75, -0.7))
    pale(tenue(math.radians(178), 0.35, 0.2), bout=0.30)
    pale(ausol(-3.1, -0.4, math.radians(24), 0.5))
    pale(ausol(0.6, 8.6, math.radians(-64), -0.6), bout=0.86)
    # rotor de queue : deux pales tordues, une manquante
    for i, n in enumerate(n for n in s.nappes if n.partie.startswith("tail_rotor")):
        if n.partie == "tail_rotor":
            prendre(n, queue)
        elif i // 3 != 2 or n.G[..., 1].mean() > 3.72:
            def f(P):
                Q = P.copy()
                r = np.hypot(P[..., 1] - 3.72, P[..., 2] - 8.62)
                Q[..., 0] += 0.35 * (r / 1.4) ** 2
                return queue(Q)
            prendre(n, f)
    # ---------------------------------------------------------------- roues : une crevée sous le ventre, une au sol plus loin
    for c, R, T in (((1.40, 0.32, 0.62), rot("z", 78), (2.15, 0.12, -1.7)), ((1.40, 0.32, 0.62), rot("z", 24), (-1.36, 0.24, 1.15))):
        for n in s.nappes:
            if n.mat in ("pneu", "jante") and abs(n.G[..., 2].mean() - 0.62) < 0.1:
                prendre(n, lambda P: (P - c) @ R.T + T, garde=lambda k: k > 0)
    # ---------------------------------------------------------------- terre poussée par le nez et le flanc
    for i, (x, z, a, L, l, h) in enumerate(((0.15, -4.35, 90, 1.55, 0.85, 0.42), (1.25, -2.6, 8, 1.9, 0.60, 0.30), (-1.05, -2.9, -12, 1.5, 0.50, 0.24))):
        u, v = np.meshgrid(np.linspace(-1, 1, 26), np.linspace(-1, 1, 16), indexing="ij")
        P = np.stack([v * l, u * 0, u * L], -1) @ rot("y", a).T + [x, 0, z]
        k = np.clip(1 - u ** 2, 0, 1) ** 0.8 * np.clip(1 - v ** 2, 0, 1) ** 0.9
        P[..., 1] = -0.10 + (h + 0.10) * k * (0.65 + 0.8 * bruit(P, 2.3, 61 + i, 3)) + 0.06 * (bruit(P, 6, 67, 2) - 0.5)
        q = m.poser("body", P, "terre", dehors=("vec", np.array([0, 1.0, 0])), tol=0.05, tol_loin=0.15, densite=0.55, occulte=False)
        q.retourne = False
    # ---------------------------------------------------------------- tôles arrachées
    g = np.random.default_rng(7)
    for i, (x, z, l, w, a) in enumerate(((-2.2, -3.2, 0.62, 0.42, 20), (1.9, 3.9, 0.55, 0.40, 70), (-1.7, 3.3, 0.45, 0.30, 130), (2.6, -3.4, 0.36, 0.30, 200), (-2.9, 1.9, 0.30, 0.22, 40))):
        u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7), indexing="ij")
        P = np.stack([v * w, 0.05 + 0.12 * np.abs(u) ** 2 * (0.4 + 0.6 * (i % 2)) + 0.05 * v * u, u * l], -1) @ rot("y", a).T + [x, 0, z]
        q = m.poser("body", P, "tolee", dehors=("vec", np.array([0, 1.0, 0])), double=True, tol=0.02, loin=i < 2, dur=(1, 1, 1, 1), densite=0.8, image="tolee%d" % (i % 2))
        q.retourne = False
    for i, p in enumerate((((-0.86, 3.05, 0.9)), ((0.86, 3.05, 0.9)))):
        m.point(f"fire_{i}", ventre(np.array([p]))[0])
    m.point("fire_2", ventre(np.array([[0, 2.3, 4.3]]))[0])
    m.point("fire_3", queue(np.array([[0, 2.45, 5.6]]))[0])
    m.point("cabin_center", ventre(np.array([[0, 1.7, -0.8]]))[0])
    return m


def ventre_aile_d(P):
    """Côté droit (celui qui touche) : l'ailette pliée vers le haut sous le choc."""
    Q = P.copy()
    t = np.clip(P[..., 0] - 1.05, 0, 9)
    Q[..., 1] += 0.18 * t + 0.10 * t * t - 0.0
    return ventre(Q)


def aile_g(P):
    """Bout de l'ailette gauche : arraché, au sol à côté."""
    c = np.array([-2.0, 1.55, -0.5])
    return (P - c) @ (rot("y", -38) @ rot("z", 14)).T + [-2.55, 0.30, 0.55]


# -------------------------------------------------------------------- brûlure
def brule(c):
    """Degré de brûlure de 0 à 1 : tout le centre, presque rien au bout de la queue et au nez."""
    P = c.P
    n = bruit(P, 0.9, 101, 4)
    q = np.exp(-((P[..., 2] - 0.2) / 3.1) ** 2) * 1.15 + 0.18 * marche(2.2, 3.2, P[..., 1])
    return np.clip(marche(0.30, 0.95, q + (n - 0.5) * 0.85), 0, 1)


CENDRE, CHARBON, ROUILLE = M.coul("#8a847a"), M.coul("#1d1a18"), M.coul("#4c3022")


def bruler(f, trous=False):
    def g(c):
        rgb, br = f(c)
        b = brule(c)
        k = bruit(c.P, 2.4, 107, 4, 0.55)
        e = bruit(c.P, 9.0, 109, 3, 0.6)
        # Tôle qui vient de brûler, dans l'ordre où le feu la mange : peinture cloquée brune au bord, métal nu bleui par la chaleur, puis suie grasse
        # au coeur du foyer ; la suie monte en langues, la cendre se pose sur ce qui regarde le ciel. La teinte change d'un panneau de tôle à l'autre.
        cote = np.abs(c.normale[..., 1]) < 0.8
        pan = np.floor((c.P[..., 2] + 0.12) / 1.04) * 3.7 + np.where(cote, np.floor((c.P[..., 1] + 0.41) / 0.72) * 7.9, np.sign(c.P[..., 0]) * 5.1)
        pan = np.abs(np.sin(pan * 12.9898 + 4.1) * 43758.5453) % 1
        langue = bruit(c.P, 2.6, 107, 4, 0.55, etire=(1, 0.30, 1))
        monte = marche(0.4, 2.6, c.P[..., 1])
        suie = np.clip(marche(0.62, 1.0, b) * 0.75 + 0.55 * (langue - 0.45) * 2.2 + 0.25 * monte + 0.40 * (pan - 0.5), 0, 1)
        nu = M.mel(M.coul("#7c6f63") * 1.0, M.coul("#66707c"), marche(0.35, 0.65, bruit(c.P, 1.1, 117, 2) + 0.35 * (pan - 0.5))) * M.grain(c, "Metal021", 0.9, 0.8)[..., None]
        noir = M.mel(CHARBON * 1.15, M.coul("#2e2622"), pan * 0.8) * M.grain(c, "MetalPlates013", 1.1, 1.0)[..., None]
        cuit = M.mel(nu, noir, 0.18 + 0.82 * marche(0.18, 0.62, suie))
        coul_ = marche(0.52, 0.70, bruit(c.P, 3.4, 111, 4, 0.6, etire=(1, 0.22, 1))) * (1 - 0.5 * suie) * cote
        cuit = M.mel(cuit, ROUILLE * 1.25 * M.grain(c, "Metal041C", 1.4, 0.9)[..., None], coul_ * 0.55)
        cuit = M.mel(cuit, CENDRE * M.grain(c, "Metal041B", 0.9, 0.8)[..., None], marche(0.42, 0.66, bruit(c.P, 4.2, 113, 4, 0.6)) * 0.62 * marche(0.45, 0.9, c.normale[..., 1]))
        cuit = cuit * (0.86 + 0.28 * e)[..., None]
        # les joints de tôle restent visibles sous la suie
        lum = rgb.mean(-1, keepdims=True)
        cuit = cuit * np.clip(0.55 + 1.35 * lum / 0.38, 0.35, 1.25)
        bord = np.exp(-((b - 0.45) / 0.10) ** 2)
        rgb = M.mel(rgb * (1 - 0.45 * marche(0.05, 0.5, b))[..., None], cuit, marche(0.38, 0.58, b))
        rgb = M.mel(rgb, M.coul("#3a2a1c"), bord * 0.5)
        br = br * (1 - 0.75 * b)
        if trous:                                   # tôle percée par le feu : on voit les couples et les lisses
            t = bruit(c.P, 1.05, 127, 4, 0.55) + 0.10 * (e - 0.5)
            ou = (b > 0.35) * (c.P[..., 2] > -3.6)
            d = t - (0.755 - 0.13 * b)
            s = marche(-0.004, 0.010, d) * ou
            w = c.P + 0.10 * (bruit(c.P, 1.3, 151, 2)[..., None] - 0.5)
            couple = np.abs(((w[..., 2] + 0.12) / 0.52) % 1 - 0.5) * 0.52
            lisse_ = np.abs(((w[..., 1] + 0.05) / 0.36) % 1 - 0.5) * 0.36
            nerf = np.maximum(marche(0.036, 0.022, 0.26 - couple), 0.75 * marche(0.022, 0.010, 0.18 - lisse_) * (bruit(c.P, 1.9, 153, 2) > 0.42))
            prof = marche(0.0, 0.10, d)
            fond = M.mel(np.broadcast_to(M.coul("#1c1713"), rgb.shape), M.coul("#070605"), prof)
            fond = M.mel(fond, M.coul("#46362c") * (0.6 + 0.7 * e)[..., None], nerf)
            levre = np.exp(-(d / 0.008) ** 2) * ou
            rgb = M.mel(rgb, M.coul("#98826c"), levre * 0.55)
            rgb = M.mel(rgb, fond, s)
            br = br * (1 - s)
        sol = marche(0.45, 0.05, c.monde[..., 1] + (e - 0.5) * 0.25)
        rgb = M.mel(rgb, M.TERRE * 0.62, sol * 0.55)
        return rgb * (0.42 + 0.58 * c.creux * (0.5 + 0.5 * c.large))[..., None], br * 0.8
    return g


def tolee(c):
    rgb = H.patine(c, H.camouflage(c))
    rgb, _ = M.usure(c, rgb, 1.3, 0.03)
    n = bruit(c.P, 3, 131, 4)
    rgb = M.mel(rgb, CHARBON, marche(0.40, 0.62, n) * 0.9)
    rgb = M.mel(rgb, ROUILLE, marche(0.55, 0.7, bruit(c.P, 6, 133, 3)) * 0.4)
    return rgb, np.full(c.x.shape, 0.12)


def terre(c):
    n, e = bruit(c.P, 3.2, 141, 5, 0.6), bruit(c.P, 16, 143, 3, 0.6)
    rgb = M.mel(np.broadcast_to(M.coul("#3d3024"), c.P.shape), M.coul("#6a5640"), marche(0.35, 0.72, n)) * (0.65 + 0.7 * e)[..., None]
    rgb = M.mel(rgb, CHARBON, marche(0.5, 0.75, bruit(c.P, 1.4, 145, 3)) * 0.6)
    return rgb * (0.4 + 0.6 * c.creux)[..., None], np.full(c.x.shape, 0.04)


MATIERES = {k: bruler(f, k in ("coque", "capot", "nacelle")) for k, f in H.MATIERES.items() if k not in ("planche", "ecrans", "console")}
MATIERES.update(dedans=M.sombre("#0e0b09", 0.03), arceau=bruler(lambda c: (np.broadcast_to(M.coul("#54543c"), c.P.shape), np.full(c.x.shape, 0.2))), tolee=tolee, terre=terre)


def main():
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else H.ASSETS
    (sortie / "geo").mkdir(parents=True, exist_ok=True)
    (sortie / "textures/entity").mkdir(parents=True, exist_ok=True)
    m = modele()
    a = Atlas(m, COTE, 3)
    img = a.cuire(MATIERES, rayons=20 if "--vite" in sys.argv else 72, sol=0.0)
    Image.fromarray(img, "RGBA").save(sortie / "textures/entity/helicopter_wreck.png", optimize=True)
    for loin, nom in ((False, "helicopter_wreck"), (True, "helicopter_wreck_loin")):
        print(f"écart x {budget(m, H.FACES[loin], loin):.2f}")
        t = geo(m, COTE, COTE, "Épave de l'hélicoptère de combat (écrit par modules/monde/outils/aeronefs/epave.py : ne pas retoucher à la main)", loin)
        (sortie / "geo" / (nom + ".geo")).write_text(t, encoding="utf-8", newline="\r\n")
        print(nom, sum(nombre(m, loin).values()), "faces")
    print(f"densité {a.densite:.0f} points par bloc")


if __name__ == "__main__":
    main()
