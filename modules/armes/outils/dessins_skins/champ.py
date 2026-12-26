#!/usr/bin/env python3
"""Champ de distance d'une case de la planche de dessins (numpy et Pillow seulement).

    from champ import case, planche
    case(image, repete=False) -> 256 x 256 (uint8) : image « L » carrée (un multiple de 256 de côté : 1024 conseillé), blanc = dedans ;
        128 = bord, 255 = 24 texels dedans, 0 = 24 texels dehors ; repete=True : la case se raccorde à elle-même.
    planche([img ou None ou (img, True), ...16], "motifs.png") : écrit le canal (1024 x 1024, gris), case 0 en haut à gauche."""
import numpy as np
from PIL import Image

PORTEE = 24        # texels de la case


def _vers(m, r):
    """Distance (en pixels de m, au plus r) de chaque point au plus proche point vrai de m : exacte, lignes puis colonnes."""
    h, w = m.shape
    x = np.arange(w)
    g = np.maximum.accumulate(np.where(m, x, -10 ** 6), 1)
    d = np.where(m[:, ::-1], x, -10 ** 6)
    d = (w - 1) - np.maximum.accumulate(d, 1)[:, ::-1]
    lig = np.minimum(np.minimum(x - g, d - x), r + 1).astype(np.float32) ** 2
    out = lig.copy()
    for k in range(1, r + 1):
        np.minimum(out[k:], lig[:-k] + k * k, out=out[k:])
        np.minimum(out[:-k], lig[k:] + k * k, out=out[:-k])
    return np.sqrt(out)


def case(image, repete=False):
    a = np.asarray(image.convert("L"), np.float32)
    n = a.shape[0]
    f = n // 256
    if a.shape != (f * 256, f * 256):
        raise SystemExit("case : image carrée d'un multiple de 256, reçu %s" % (a.shape,))
    r = PORTEE * f
    b = r + 2
    a = np.pad(a, b, mode="wrap") if repete else np.pad(a, b)
    m = a >= 127.5
    s = (_vers(~m, r) - 0.5) * m - (_vers(m, r) - 0.5) * ~m           # positive dedans, en pixels de l'image
    s = s[b:-b, b:-b].reshape(256, f, 256, f).mean((1, 3)) / f          # en texels de la case
    return np.clip(np.round(128 + s * 127 / PORTEE), 0, 255).astype(np.uint8)


def planche(cases, sortie):
    p = np.zeros((1024, 1024), np.uint8)
    for k, c in enumerate(cases):
        if c is not None:
            im, rep = c if isinstance(c, tuple) else (c, False)
            p[k // 4 * 256:k // 4 * 256 + 256, k % 4 * 256:k % 4 * 256 + 256] = case(im, rep)
    Image.fromarray(p, "L").save(sortie, optimize=True)
