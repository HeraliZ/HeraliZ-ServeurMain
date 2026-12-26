"""Range les images des objets cuits et des carreaux dessinés dans l'image du navire : couleur (rouge, vert, bleu, transparence) et matière (relief x, y, rugosité, métal)."""
from pathlib import Path

import numpy as np
from scipy import ndimage

MARGE = 4


def charger(dossier, nom):
    """Objet cuit : faces, taille, couleur et matière."""
    d = np.load(Path(dossier) / (nom + ".npz"))
    plein = None
    if "vu" in d:                                                      # points que l'objet fin ne couvrait pas : pris au plus proche
        plein = d["rugosite"][..., 0] > .005                           # rien de touché : rugosité nulle
        for x, y, w, t in d["troues"]:                                 # filet net au bord des découpes
            plein[y:y + t, x:x + w] &= np.pad(plein[y:y + t, x:x + w], 1)[1:-1, 1:-1]
        i, j = ndimage.distance_transform_edt(~plein, return_distances=False, return_indices=True)
    f = lambda k: np.nan_to_num(d[k].astype(np.float32)) if plein is None else np.nan_to_num(d[k].astype(np.float32))[i, j]
    c = np.clip(f("couleur"), 0, 1) ** (1 / 2.2)
    n = np.clip(f("normale"), 0, 1)
    h, l = c.shape[:2]
    met = f("metal") if "metal" in d else np.zeros((h, l, 1), np.float32)
    lu = f("lueur").max(2)
    U = d["U"]
    lum = []
    for q in U:
        x0, y0 = np.maximum(0, q.min(0).astype(int))
        x1, y1 = q.max(0).astype(int) + 1
        lum.append(lu[y0:y1, x0:x1].mean() > .35)
    # là où l'objet éclaire, la couleur est celle de la lumière
    m = np.clip(lu, 0, 1)[..., None]
    c = c * (1 - m) + np.clip(f("lueur"), 0, 1) ** (1 / 2.2) * m
    # laiton terni : jaune du métal nu ramené vers le brun, moins poli
    lai = np.clip((met[..., 0] - .3) * 3, 0, 1) * np.clip((c[..., 0] - c[..., 2] * 1.45) * 8, 0, 1)
    c = c * (1 - lai[..., None]) + np.clip(c * np.array((.70, .64, .74)), 0, 1) * lai[..., None]
    f_rug = np.clip(f("rugosite") + .14 * lai.reshape(f("rugosite").shape[:2] + (1,) * (f("rugosite").ndim - 2)), .05, 1)
    o = dict(nom=nom, P=d["P"].astype(float), N=d["N"].astype(float), U=U.astype(float), taille=(l, h), lum=lum)
    relief = np.concatenate([n[..., :1], 1 - n[..., 1:2], f_rug, met], 2)
    alpha = np.ones((h, l, 1), np.float32)
    if plein is not None:
        for x, y, w, t in d["troues"]:
            alpha[y:y + t, x:x + w, 0] = plein[y:y + t, x:x + w]
    return o, np.concatenate([c, alpha], 2), relief


def placer(L, largeur, hauteur):
    """Place des rectangles (l, h), dans l'ordre ; None s'ils ne tiennent pas (rectangles libres les plus grands possibles)."""
    libres, P = [(0, 0, largeur, hauteur)], []
    for l, h in L:
        m = min(((min(w - l, t - h), max(w - l, t - h), x, y) for x, y, w, t in libres if w >= l and t >= h), default=None)
        if m is None:
            return None
        x, y = m[2:]
        P.append((x, y))
        N = []
        for a, b, w, t in libres:
            if x >= a + w or x + l <= a or y >= b + t or y + h <= b:
                N.append((a, b, w, t))
                continue
            if x > a:
                N.append((a, b, x - a, t))
            if x + l < a + w:
                N.append((x + l, b, a + w - x - l, t))
            if y > b:
                N.append((a, b, w, y - b))
            if y + h < b + t:
                N.append((a, y + h, w, b + t - y - h))
        libres = [r for i, r in enumerate(N) if not any(j != i and q[0] <= r[0] and q[1] <= r[1] and q[0] + q[2] >= r[0] + r[2] and q[1] + q[3] >= r[1] + r[3] and (q != r or j < i) for j, q in enumerate(N))]
    return P


class Planche:
    def __init__(self, largeur=2048):
        self.largeur, self.L = largeur, []

    def mettre(self, nom, couleur, relief=None, l=1.0, h=1.0, rug=.8, coupe=None):
        """coupe : (x, y, largeur, hauteur) de la partie utile (carreau qui se répète)."""
        if coupe:
            x, y, w, t = [int(v) for v in coupe]
            couleur = couleur[y:y + t, x:x + w]
            relief = None if relief is None else relief[y:y + t, x:x + w]
        if relief is None:
            relief = np.zeros((*couleur.shape[:2], 4), np.float32) + np.array((.5, .5, rug, 0), np.float32)
        self.L.append((nom, couleur, relief, l, h))

    def objet(self, dossier, nom, coupe_l=None):
        """coupe_l : (largeur, hauteur) en blocs si c'est un carreau d'une seule face."""
        o, c, r = charger(dossier, nom)
        if coupe_l:
            x0, y0 = o["U"][0].min(0)
            x1, y1 = o["U"][0].max(0)
            self.mettre(nom, c, r, *coupe_l, coupe=(round(x0), round(y0), round(x1 - x0), round(y1 - y0)))
        else:
            self.mettre(nom, c, r)
        return o

    def ranger(self, image="dehors"):
        """Range les images au plus serré : chacune dans le trou libre où elle laisse le moins de vide."""
        J = {}
        T = sorted(self.L, key=lambda t: (-max(t[1].shape[:2]), -min(t[1].shape[:2])))
        aire = sum((t[1].shape[0] + 2 * MARGE) * (t[1].shape[1] + 2 * MARGE) for t in T)
        H = max(max(t[1].shape[0] for t in T) + 2 * MARGE, int(aire / self.largeur)) // 64 * 64
        P = None
        while P is None:
            H += 64
            P = placer([(t[1].shape[1] + 2 * MARGE, t[1].shape[0] + 2 * MARGE) for t in T], self.largeur, H)
        for (n, c, r, l, h), (x, y) in zip(T, P):
            J[n] = [image, x + MARGE, y + MARGE, c.shape[1], c.shape[0], l, h]
        A, R = np.zeros((H, self.largeur, 4), np.float32), np.zeros((H, self.largeur, 4), np.float32)
        R[...] = (.5, .5, .8, 0)
        for (n, c, r, l, h), (x, y) in zip(T, P):
            for im, src in ((A, c), (R, r)):
                q = np.pad(src, ((MARGE, MARGE), (MARGE, MARGE), (0, 0)), "edge")
                im[y:y + q.shape[0], x:x + q.shape[1]] = q
        J["*" + image] = [self.largeur, H]
        return J, A, R


def clartes(T, A, noms, J):
    """Clarté moyenne (0..0,85) de chaque face, pour le rebond de la lumière."""
    m = {}
    for i, n in enumerate(noms):
        x, y, w, h = J[n][1:5]
        q = A[y:y + h, x:x + w]
        k = q[..., 3] > .5
        m[i] = float((q[..., :3][k] ** 2.2).mean()) if k.any() else .3
    return np.array([min(.85, m[k] * c) for k, c in zip(T["M"], T["C"].mean(1))], np.float32)
