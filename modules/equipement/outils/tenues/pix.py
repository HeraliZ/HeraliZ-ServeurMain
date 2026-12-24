"""Atelier de pixels des tenues : volumes simples (facettes), chaque facette peinte point par point au grain de la peau du joueur (D points par
unité de modèle), par aplats d'une rampe de couleurs. Aucun flou, aucune photo. Repère : x = droite du personnage, y = haut (tête 24 à 32), devant = -z."""
import json
import numpy as np


def hexa(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


class Rampe:
    """Couleurs du plus sombre au plus clair ; base : celle de l'aplat."""
    def __init__(self, *c, base=2):
        self.c, self.base = np.array([hexa(x) for x in c]), base

    def __call__(self, i):
        return self.c[np.clip(np.asarray(i, int), 0, len(self.c) - 1)]


def alea(i, j, g=0):
    n = (np.asarray(i, np.int64) * 374761393 + np.asarray(j, np.int64) * 668265263 + g * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


class Toile:
    """Ce que reçoit un peintre : la facette vue de face. u : gauche -> droite, v : haut -> bas (points entiers) ; P : place de chaque point dans l'espace."""
    def __init__(self, q, D):
        self.q = np.array(q, float)                                             # haut gauche, bas gauche, bas droite, haut droite
        hg, bg, bd, hd = self.q
        self.lu = max(np.linalg.norm(hd - hg), np.linalg.norm(bd - bg))
        self.lv = max(np.linalg.norm(bg - hg), np.linalg.norm(bd - hd))
        self.w, self.h, self.D = max(1, round(self.lu * D)), max(1, round(self.lv * D)), D
        self.u, self.v = np.meshgrid(np.arange(self.w), np.arange(self.h))
        a, b = (self.u + 0.5) / self.w, (self.v + 0.5) / self.h
        a, b = a[..., None], b[..., None]
        self.P = (hg * (1 - a) + hd * a) * (1 - b) + (bg * (1 - a) + bd * a) * b
        self.x, self.y, self.z = self.P[..., 0], self.P[..., 1], self.P[..., 2]
        self.i = np.zeros((self.h, self.w), int)                                # rang dans la rampe, ajouté à la base
        self.im = np.zeros((self.h, self.w, 4))
        self.im[..., 3] = 255

    def aplat(self, r, m=None, i=None):
        m = np.ones((self.h, self.w), bool) if m is None else m
        self.im[m, :3] = r(r.base + (self.i if i is None else np.broadcast_to(i, self.i.shape)))[m]

    def bord(self, cote, n=1):
        return {"haut": self.v < n, "bas": self.v >= self.h - n, "gauche": self.u < n, "droite": self.u >= self.w - n}[cote]


class Piece:
    def __init__(self, D=4):
        self.D, self.f = D, []                                                  # (partie, points, toile, verre)

    def face(self, q, peintre, partie="head", dehors=None, verre=False, D=None, n=None):
        q = np.array(q, float)
        t = Toile(q, D or self.D)
        peintre(t)
        self.f.append([partie, q, t.im.copy(), verre, n])
        return t

    def miroir(self, q, peintre, partie="head", **k):
        """La même facette à droite et à gauche, image retournée."""
        t = self.face(q, peintre, partie, **k)
        m = np.array(q, float) * (-1, 1, 1)
        self.f.append([partie.replace("right", "left"), m, t.im.copy(), k.get("verre", False), None])

    def boite(self, a, b, peintre, faces="devant droite gauche haut bas", partie="head"):
        (x0, y0, z0), (x1, y1, z1) = np.minimum(a, b), np.maximum(a, b)
        F = {"devant": [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)], "arriere": [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)],
             "droite": [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)], "gauche": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
             "haut": [(x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (x0, y1, z1)], "bas": [(x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y0, z0)]}
        for k in faces.split():
            self.face(F[k], lambda t, k=k: peintre(t, k), partie)

    # ---------------------------------------------------------------------------------- image commune et format du jeu
    def ranger(self, bord=1):
        """Range les images (les identiques une seule fois) dans la plus petite image possible (côtés multiples de 16)."""
        U, ref = {}, []
        for f in self.f:
            k = (f[2].shape, f[2].astype(np.uint8).tobytes())
            U.setdefault(k, len(U))
            ref.append(U[k])
        ims = [None] * len(U)
        for f, r in zip(self.f, ref):
            ims[r] = f[2]
        ordre = sorted(range(len(ims)), key=lambda i: (-ims[i].shape[0], -ims[i].shape[1]))
        for W, H in sorted(((w, h) for w in range(16, 1025, 16) for h in range(16, 1025, 16) if max(w, h) <= 2.2 * min(w, h)), key=lambda s: s[0] * s[1]):
            if sum((i.shape[0] + 2 * bord) * (i.shape[1] + 2 * bord) for i in ims) > W * H:
                continue
            x = y = h = 0
            pl = {}
            for i in ordre:
                b, a = ims[i].shape[0] + 2 * bord, ims[i].shape[1] + 2 * bord
                if x + a > W:
                    x, y, h = 0, y + h, 0
                if a > W or y + b > H:
                    break
                pl[i] = (x + bord, y + bord)
                x, h = x + a, max(h, b)
            if len(pl) == len(ims):
                break
        H += getattr(self, "reserve", 0)                                             # place libre pour la version vue de loin (tenues_loin.py)
        im = np.zeros((H, W, 4))
        for i, (x, y) in pl.items():
            a = np.pad(ims[i], ((bord, bord), (bord, bord), (0, 0)), "edge")
            im[y - bord:y - bord + a.shape[0], x - bord:x - bord + a.shape[1]] = a
        self.image = np.clip(im + 0.5, 0, 255).astype(np.uint8)
        self.uv = []
        for f, r in zip(self.f, ref):
            x, y = pl[r]
            h, w = ims[r].shape[:2]
            self.uv.append(np.array([(x, y), (x, y + h), (x + w, y + h), (x + w, y)], float))
        return self.image

    def quads(self):
        """[(points, normale, uv 0..1, verre, partie)]"""
        self.ranger()
        H, W = self.image.shape[:2]
        out = []
        for (partie, q, _, verre, nn), u in zip(self.f, self.uv):
            n = np.cross(q[2] - q[0], q[3] - q[1])
            out.append((q, n / max(np.linalg.norm(n), 1e-9) if nn is None else np.array(nn, float), u / (W, H), verre, partie))
        return out
