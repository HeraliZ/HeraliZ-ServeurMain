"""Ce que les avions partagent avec l'hélicoptère : ouverture sous verrière, cuve du poste, étiquettes des flancs, copie d'une pièce mobile."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

from maille import Modele, Nappe, rot


def ouverture(coque, verrieres, z0, z1, jeu=0.014):
    """Rend la fonction « angle du bord de l'ouverture » d'une coque sous ses verrières (voir Modele.coque)."""
    C = np.array(coque)

    def demi(z):
        return max(np.interp(z, np.array(S)[:, 0], np.array(S)[:, 3], left=0, right=0) for S in verrieres)

    def seuil(z, ang=None):
        q = min(max(z, z0), z1)
        w, e = float(PchipInterpolator(C[:, 0], C[:, 3])(q)), float(PchipInterpolator(C[:, 0], C[:, 5])(q))
        return math.degrees(math.acos(min(1.0, max(0.05, (demi(q) - jeu) / w)) ** (e / 2)))
    return seuil


def cuve(m, coque, seuil, z0, z1, sol, mat="paroi", rail="montant", n=50):
    """Parois et plancher du poste, rail de verrière tout autour. ``sol(z)`` : hauteur du plancher."""
    S = np.array(coque)
    f = [PchipInterpolator(S[:, 0], S[:, i]) for i in range(1, 7)]
    zs = np.linspace(z0, z1, n)
    bord = []
    for z in zs:
        h, b, w, mi, eh, eb = (float(q(z)) for q in f)
        a = math.radians(seuil(z))
        bord.append((w * math.cos(a) ** (2 / eh), mi + (h - mi) * math.sin(a) ** (2 / eh)))
    bord = np.array(bord)
    s = np.array([sol(z) for z in zs])
    P = np.zeros((n, 12, 3))
    for i, z in enumerate(zs):
        t = np.linspace(0, 1, 12)
        P[i] = np.stack([bord[i, 0] * (1 - 0.18 * t ** 2), bord[i, 1] + (s[i] - bord[i, 1]) * t, np.full(12, z)], -1)
    k = dict(loin=False, tol=0.012, miroir=True)
    m.poser("body", P, mat, dehors=("vec", np.array([-1.0, 0, 0])), densite=1.2, **k)
    R = np.stack([np.stack([bord[:, 0] + a, bord[:, 1] + b, zs], -1) for a, b in ((0.032, -0.012), (0.026, 0.022), (-0.004, 0.026), (-0.012, -0.02))], 1)
    m.poser("body", R, rail, dehors=("vec", np.array([0.3, 1.0, 0])), densite=0.9, occulte=False, tole=1, **{**k, "tol": 0.010})
    return bord, zs


def etiquettes(m, coque, liste, mat="etiquette"):
    """Morceaux de flanc reposés avec leur consigne, lisibles des deux côtés (les flancs sont peints en miroir)."""
    for nom, (z, y, l, h, *_) in liste.items():
        for cote in (1, -1):
            zs = np.linspace(z + l / 2, z - l / 2, max(4, int(l * 14)))
            ys = np.linspace(y + h / 2, y - h / 2, max(4, int(h * 14)))
            P = np.zeros((len(ys), len(zs), 3))
            for j, q in enumerate(zs):
                A = Modele.coque(coque, nz=2, na=300, z0=q, z1=q + 1e-3)[0]
                A = A[(A[:, 1] > ys[-1] - 0.2) & (A[:, 1] < ys[0] + 0.2) & (A[:, 0] > 0.05)]
                P[:, j] = np.stack([np.interp(ys, A[:, 1], A[:, 0]) + 0.004, ys, np.full(len(ys), q)], -1)
            k = dict(occulte=False, tol=0.005, loin=False, densite=1.6 if h > 0.2 else 2.8, quoi=nom, cote=cote, tole=1)
            n = Nappe("body", P, mat, dehors=("vec", np.array([1.0, 0, 0])), **k)
            if cote < 0:
                g = Nappe("body", (n.G * [-1, 1, 1])[:, ::-1], mat, **k)
                g.p["repos"] = (n.G[:, ::-1], n.N[:, ::-1])
                n = g
            m.nappes.append(n)


def jumelle(m, n, partie):
    """La même pièce de l'autre côté, dans une autre partie mobile : même image."""
    c = n.p.setdefault("image", ("jumelle", id(n)))
    q = Nappe(partie, (n.G * [-1, 1, 1])[:, ::-1], n.mat, occulte=n.occulte, loin=n.loin, tol=n.tol, tol_loin=n.tol_loin, densite=n.densite, dur=n.dur, **{**n.p, "image": c})
    q.N = (n.N * [-1, 1, 1])[:, ::-1]
    if n.p.get("carre"):                            # disque : sa place dans l'image vient de sa forme
        o, e1, e2, r = n.p["disque"]
        q.p["disque"] = (o * [-1, 1, 1], e1 * [-1, 1, 1], e2 * [-1, 1, 1], r)
    else:
        q.retourne = True
        q.p["repos"] = (n.G, n.N)
    m.nappes.append(q)
    return q


def naca(t):
    return 0.2969 * np.sqrt(t) - 0.1260 * t - 0.3516 * t ** 2 + 0.2843 * t ** 3 - 0.1036 * t ** 4


def avant(f):
    """Profil coupé à la fraction f de la corde (le reste est une gouverne)."""
    return lambda t: naca(t * f)


def arriere(f):
    """Gouverne : du profil coupé jusqu'au bord de fuite, nez arrondi."""
    def g(t):
        return np.where(t < 0.12, naca(np.array(f + (1 - f) * 0.12)) * np.sqrt(np.clip(1 - (1 - t / 0.12) ** 2, 0, 1)), naca(f + (1 - f) * t))
    return g
