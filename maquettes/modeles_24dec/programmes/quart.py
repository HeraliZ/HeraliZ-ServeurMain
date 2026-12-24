#!/usr/bin/env python3
"""Contrôle « réduit à 25 % » : la texture réduite par moyenne (blocs, avec niveaux réduits) et par point (entités, sans niveaux réduits) ; damiers et moirés
sautent aux yeux.   python3 quart.py sortie.png texture.png [texture2.png ...]
Mesure : contraste des détails fins restants (écart type de l'image moins sa version lissée), en % du ton moyen."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def mesure(im):
    a = np.asarray(im.convert("L"), float)
    b = np.asarray(im.convert("L").filter(ImageFilter.BoxBlur(1)), float)
    return (a - b).std() / max(a.mean(), 1) * 100


def quart(f):
    im = Image.open(f).convert("RGB")
    w, h = im.size
    pt = Image.fromarray(np.asarray(im)[2::4, 2::4])
    return im, im.resize((w // 4, h // 4), Image.BOX), pt


if __name__ == "__main__":
    lignes = []
    for f in sys.argv[2:]:
        im, a, b = quart(f)
        print(f"{f.split('/')[-1]:28s} 100 % : {mesure(im):5.1f}   25 % moyenne : {mesure(a):5.1f}   25 % par point : {mesure(b):5.1f}")
        T = 500
        k = max(1, T // a.size[0])
        lignes.append([im.resize((T, T), Image.LANCZOS if im.size[0] > T else Image.NEAREST), a.resize((a.size[0] * k, a.size[1] * k), Image.NEAREST), b.resize((b.size[0] * k, b.size[1] * k), Image.NEAREST), a, b])
    H = max(q.size[1] for l in lignes for q in l) + 8
    o = Image.new("RGB", (max(sum(q.size[0] + 8 for q in l) for l in lignes), H * len(lignes)), (20, 22, 25))
    for j, l in enumerate(lignes):
        x = 0
        for q in l:
            o.paste(q, (x, j * H))
            x += q.size[0] + 8
    o.save(sys.argv[1])
