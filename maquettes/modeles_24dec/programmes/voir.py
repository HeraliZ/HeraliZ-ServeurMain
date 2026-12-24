#!/usr/bin/env python3
"""Vues de travail et planches avant / après (moteur ../moteur).  python3 voir.py <objet> [sortie.png]"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "moteur"))
from moteur import *  # noqa: E402,F403
import moteur as mo  # noqa: E402

L = Lecteur()


def maille_elements(els, tex):
    """Éléments de modèle de bloc + texture (tableau 0..1) -> maille."""
    im = (np.clip(tex, 0, 1) * 255).round().astype(np.uint8)
    im = np.ascontiguousarray(im)
    d = {"elements": els, "textures": {"0": "x:x"}}
    sauve = L.R.cache.get(("x", "x", "textures/"))
    L.R.cache[("x", "x", "textures/")] = im
    m = L.maille(d)
    if sauve is not None:
        L.R.cache[("x", "x", "textures/")] = sauve
    return m


def decor(x0, x1, z0, z1, mur_z=None, sol="minecraft:block/grass_block_top", mur=None, teinte=None, haut=64):
    """Sol (textures du jeu, un carreau par bloc) et mur."""
    m = Maille()
    ts = L.R.image(sol)
    h = ts.shape[0]
    for x in range(x0, x1, 16):
        for z in range(z0, z1, 16):
            m.face([(x, 0, z), (x, 0, z + 16), (x + 16, 0, z + 16), (x + 16, 0, z)], [(0, 0), (0, 1), (1, 1), (1, 0)], ts, 1.0, teinte or (1, 1, 1))
    if mur_z is not None:
        tm = L.R.image(mur)
        k = 48 if tm.shape[0] >= 144 else 16
        for x in range(x0, x1, 16):
            for y in range(0, haut, 16):
                u0, v0 = ((-x - 16) % k) / k, ((-y - 16) % k) / k
                d = 16 / k
                m.face([(x + 16, y + 16, mur_z), (x + 16, y, mur_z), (x, y, mur_z), (x, y + 16, mur_z)], [(u0, v0), (u0, v0 + d), (u0 + d, v0 + d), (u0 + d, v0)], tm, 0.8)
    return m


HERBE = (0.47, 0.62, 0.30)
