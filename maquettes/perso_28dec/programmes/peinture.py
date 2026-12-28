"""Peinture des boîtes : reprend les outils des peaux de zombies du jeu (modules/monde/outils/zombies : toile, chair, étoffe), une toile par boîte."""
from moteur import *
import toile
from etoffe import *

E = toile.E


class T(Toile):
    """Une toile à la taille de la boîte (arrondie au 1/8 d'unité)."""

    def __init__(self, w, h, d):
        w, h, d = [max(.25, round(v * 8) / 8) for v in (w, h, d)]
        self.w, self.h, self.d = w, h, d
        n = lambda v: int(round(v * E))
        tour, mil = 2 * (w + d), d + w / 2
        y, s = np.mgrid[0:n(h), 0:n(w + d) * 2]
        self.tour = Zone((s + .5) / E, (y + .5) / E, tour, mil, True)
        y, s = np.mgrid[0:n(d), 0:n(w)]
        self.dessus = Zone((s + .5) / E + d, (y + .5) / E - d, tour, mil, False)
        self.dessous = Zone((s + .5) / E + d, h + d - (y + .5) / E, tour, mil, False)
        self.zones = [self.tour, self.dessus, self.dessous]

    def decale(self, dy, tour=None, milieu=None):
        """Continue la peinture d'une boîte voisine : mêmes motifs, dy unités plus bas."""
        for z in self.zones:
            z.y = z.y + dy
        return self


def reduit(z, n, dur=True):
    s = E // n
    h, w = z.a.shape
    H, W = -(-h // s), -(-w // s)
    pad = ((0, H * s - h), (0, W * s - w))
    a = np.pad(z.a, pad, mode="edge").reshape(H, s, W, s)
    c = np.pad(np.clip(z.c, 0, 1) * z.a[..., None], pad + ((0, 0),), mode="edge").reshape(H, s, W, s, 3).sum((1, 3))
    q = a.sum((1, 3))
    c = np.where(q[..., None] > 0, c / np.maximum(q, 1e-6)[..., None], 0)
    al = q / (s * s)
    return np.dstack([c, (al >= .5).astype(np.float32) if dur else al]).astype(np.float32)


def decoupe(t, n, dur=True):
    """Les six images d'une boîte à partir de sa toile cuite, n points par unité."""
    r = reduit(t.tour, n, dur)
    d, w = int(round(t.d * n)), int(round(t.w * n))
    return {DROITE: r[:, :d].copy(), AVANT: r[:, d:d + w].copy(), GAUCHE: r[:, d + w:2 * d + w].copy(), ARRIERE: r[:, 2 * d + w:].copy(),
            DESSUS: reduit(t.dessus, n, dur), DESSOUS: reduit(t.dessous, n, dur)}


def px(im, x, y, w, h, c, k=1.0):
    """Un rectangle de pixels sur une face (x, y, w, h en points de l'image)."""
    H, W = im.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 < x1 and y0 < y1:
        im[y0:y1, x0:x1, :3] = im[y0:y1, x0:x1, :3] * (1 - k) + np.asarray(c, np.float32) * k
        im[y0:y1, x0:x1, 3] = np.maximum(im[y0:y1, x0:x1, 3], 1.0 if k > .5 else 0)


def motif(im, x, y, lignes, pal):
    """Petit dessin en pixels : une lettre par point ('.' : rien)."""
    for j, l in enumerate(lignes):
        for i, ch in enumerate(l):
            if ch != "." and ch != " ":
                px(im, x + i, y + j, 1, 1, pal[ch])


def atlas_de(boites, taille, essais=400):
    """Range les images de toutes les boîtes (dépliage de Minecraft, au plus haut où chacune tient) : preuve que tout tient dans une texture de cette taille."""
    vues = [b for b in {id(b.img): b for b in boites if DESSUS in b.img}.values()]               # une texture partagée (gauche et droite) ne compte qu'une fois
    rg, dim = np.random.default_rng(1), lambda b: (2 * (b.img[AVANT].shape[1] + b.img[DROITE].shape[1]), b.img[AVANT].shape[0] + b.img[DROITE].shape[1])
    for e in range(essais):
        a, hz, ok = np.zeros((taille, taille, 4), np.float32), np.zeros(taille, int), True
        for b in sorted(vues, key=lambda b: -(dim(b)[1] + .35 * dim(b)[0]) * (1 if e == 0 else rg.uniform(.6, 1.4))):
            W, H = dim(b)
            w, d = b.img[AVANT].shape[1], b.img[DROITE].shape[1]
            ys = np.lib.stride_tricks.sliding_window_view(hz, W).max(1)
            x = int(np.argmin(ys))
            y = int(ys[x])
            if y + H > taille:
                ok = False
                break
            hz[x:x + W] = y + H
            for f, u, v in ((DESSUS, d, 0), (DESSOUS, d + w, 0), (DROITE, 0, d), (AVANT, d, d), (GAUCHE, d + w, d), (ARRIERE, 2 * d + w, d)):
                i = b.img[f]
                a[y + v:y + v + i.shape[0], x + u:x + u + i.shape[1]] = i
        if ok:
            return a
    return None
