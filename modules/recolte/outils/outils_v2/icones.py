#!/usr/bin/env python3
"""Icône de l'inventaire (64 px), tirée du modèle du jeu : outil couché à 45 degrés, tête en haut à droite, bords francs, d'un coin à
l'autre de la case (avis du propriétaire du 24/12 : « plus gros »), un peu épaissi pour rester lisible. Petit dessin de triangles en numpy : aucune carte graphique demandée."""
import math

import numpy as np
from PIL import Image

LUMIERES = [np.array(v) / np.linalg.norm(v) for v in ((-0.35, 0.8, 0.55), (0.45, 0.35, 0.80))]


def dessiner(faces, texture, L, H, cote, marge=0.03, epais=1.22):
    """Image RGBA (0..255) cote x cote de l'outil vu de face, tourné de -45 degrés, qui remplit le carré ; manche grossi de epais."""
    a = math.radians(-45)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    # le manche est grossi sous la tête seulement (dedans, il dépasserait de la douille)
    tete = min(f.p[:, 1].min() for f in faces if f.groupe == "tete" and np.abs(f.p[:, 0]).max() < 0.045)
    points = [f.p * ((epais, 1, epais) if f.groupe == "manche" and f.p[:, 1].min() < tete else (1, 1, 1)) for f in faces]
    P = np.concatenate(points) @ R.T
    c = (P.max(0) + P.min(0)) / 2
    k = cote / (P.max(0) - P.min(0))[:2].max() / (1 + marge)
    im, prof = np.zeros((cote, cote, 4), np.float32), np.full((cote, cote), -1e9, np.float32)
    for f, brut in zip(faces, points):
        p = (brut @ R.T - c) * k
        q = np.stack([cote / 2 + p[:, 0], cote / 2 - p[:, 1]], 1)
        n = f.n @ R.T
        lum = np.minimum(1.0, sum(np.maximum(0, n @ v) for v in LUMIERES) * 0.6 + 0.4)
        for t in ((0, 1, 2), (0, 2, 3)):
            A, B, C = q[list(t)]
            d = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
            if abs(d) < 1e-9:
                continue
            x0, y0 = np.floor(np.min([A, B, C], 0)).astype(int).clip(0, cote - 1)
            x1, y1 = np.ceil(np.max([A, B, C], 0)).astype(int).clip(0, cote - 1)
            yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
            w1 = ((xx - A[0]) * (C[1] - A[1]) - (yy - A[1]) * (C[0] - A[0])) / d
            w2 = ((B[0] - A[0]) * (yy - A[1]) - (B[1] - A[1]) * (xx - A[0])) / d
            w0 = 1 - w1 - w2
            z = w0 * p[t[0], 2] + w1 * p[t[1], 2] + w2 * p[t[2], 2]
            s = (slice(y0, y1 + 1), slice(x0, x1 + 1))
            ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (z > prof[s])
            if not ok.any():
                continue
            uv = w0[..., None] * f.uv[t[0]] + w1[..., None] * f.uv[t[1]] + w2[..., None] * f.uv[t[2]]
            col = texture[np.clip(uv[..., 1].astype(int), 0, H - 1), np.clip(uv[..., 0].astype(int), 0, L - 1), :3].astype(np.float32)
            l = w0 * lum[t[0]] + w1 * lum[t[1]] + w2 * lum[t[2]]
            im[s][ok] = np.concatenate([col * l[..., None], np.full(l.shape + (1,), 255.0)], 2)[ok]
            prof[s][ok] = z[ok]
    return im


def icone(o, texture, taille=64, sur=12):
    """o : outil (facettes placées) ; texture : son image (H, L, 4)."""
    g = dessiner(o.faces, texture, o.L, o.H, taille * sur)
    a = g[..., 3:4] / 255
    s = a.reshape(taille, sur, taille, sur, 1).sum((1, 3))
    im = (g[..., :3] * a).reshape(taille, sur, taille, sur, 3).sum((1, 3)) / np.maximum(s, 1e-6)
    plein = s[..., 0] / sur ** 2 > 0.36
    bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
    # l'intérieur des noirs remonté, contour d'un point plus sombre : un manche noir se lit sur une case sombre comme sur une case claire
    l = im @ np.array([0.30, 0.59, 0.11])
    noir = np.clip((78 - l) / 50, 0, 1)[..., None]
    im = im * 1.06
    dedans, contour = im + noir * 14 * np.array([0.96, 1.0, 1.06]), im * 0.74 * (1 - noir) + im * 0.40 * noir
    im = np.where(bord[..., None], contour, dedans)
    out = np.zeros((taille, taille, 4), np.uint8)
    out[..., :3] = np.clip(im, 0, 255)
    out[..., 3] = 255
    out[~plein] = 0
    return Image.fromarray(out, "RGBA")
