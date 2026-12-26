"""Icônes de l'inventaire (32 x 32) : chaque pièce seule, puis la tenue portée (kit_<tenue>), rendues comme dans le jeu, points nets sans bord flou."""
import numpy as np
from PIL import Image

import lire
from mannequin import tete
from rendu import image

COTE = 32
PIV = {k: np.array([-v[0], 24 - v[1], v[2]], float) for k, v in lire.PIVOTS.items()}
# pose de chaque pièce : lacet, tangage, et rotation des membres pour qu'on voie le bon côté
VUES = {"head": (32, 14, {}), "face": (32, 14, {}), "chest": (24, 14, {"right_arm": (0, 0, 14), "left_arm": (0, 0, -14)}), "vest": (28, 14, {}),
        "hands": (30, 20, {"right_arm": (180, 0, 0), "left_arm": (180, 0, 0)}), "legs": (28, 14, {}), "knees": (24, 12, {}), "feet": (38, 22, {})}
SERRE = {"hands": 2.9, "knees": 0.0}                                              # les deux gants côte à côte


def cadrer(C, lacet, tangage, cote=COTE):
    """C : [(quads, image)]. Cadre au plus juste puis rend ; les points à moitié couverts sont tout pleins ou tout vides."""
    P = np.concatenate([q for Q, _ in C for q, _, _ in Q])
    c, haut = (P.min(0) + P.max(0)) / 2, float(np.linalg.norm(np.ptp(P, 0))) * 1.25
    t = np.radians(lacet)
    for _ in range(3):
        a = image(C, 256, 256, c, haut, yaw=lacet, pitch=tangage, fov=8, ss=1, alpha=True)
        y, x = np.nonzero(a[..., 3] > 8)
        k = haut / 256
        dx, dy = ((x.min() + x.max() + 1) / 2 - 128) * k, ((y.min() + y.max() + 1) / 2 - 128) * k
        d = np.array([-np.cos(t) * dx, -dy / np.cos(np.radians(tangage)), -np.sin(t) * dx])      # recentrage, ramené avant la rotation de la pièce
        C = [([(q - d, n, u) for q, n, u in Q], im) for Q, im in C]
        haut = max(x.max() + 1 - x.min(), y.max() + 1 - y.min()) * k * (cote / (cote - 1.0))
    a = image(C, cote, cote, c, haut, yaw=lacet, pitch=tangage, fov=8, ss=8, alpha=True)
    r = a[..., :3]
    g = r.mean(-1, keepdims=True)
    al = a[..., 3:] > 110
    m = float(g[al].mean()) if al.any() else 128
    r = (g + (r - g) * 1.12) * float(np.clip(62 / max(m, 1), 1.16, 1.75)) + 4        # plus clair et plus franc, surtout les pièces noires : les cases sont sombres
    return np.where(al, np.concatenate([np.clip(r, 0, 255), np.full_like(g, 255)], 2), 0).round().astype(np.uint8)


def pose(q, n, partie, P):
    if partie not in P:
        return q, n
    R, c = lire.zyx(P[partie]), PIV[partie]
    return (q - c) @ R.T + c, n @ R.T


def ecrire(nom, o, Q, dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(o.image)
    for item, (lacet, tangage, P) in VUES.items():
        L = []
        for (q, n, u, _, partie), it in zip(Q, o.items):
            if it != item:
                continue
            q, n = pose(q, n, partie, P)
            s = SERRE.get(item, 0) * (-1 if "right" in partie else 1)
            L.append((q + (s, 0, 0), n, u))
        if L:
            Image.fromarray(cadrer([(L, im)], lacet, tangage)).save(dossier / f"{nom}_{item}.png", optimize=True)
    kit = [(q, n, u) for q, n, u, _, _ in Q]
    Image.fromarray(cadrer([tete(0), (kit, im)], 22, 6)).save(dossier / f"kit_{nom}.png", optimize=True)
