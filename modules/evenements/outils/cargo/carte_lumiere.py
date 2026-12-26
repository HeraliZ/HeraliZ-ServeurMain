"""Carte de lumière de Minecraft 1.20.1, pour les aperçus."""
import numpy as np


def minecraft(jour=1.0, gamma=.5):
    """Carte de lumière 16 × 16 (ciel en lignes, blocs en colonnes)."""
    f = lambda i: i / 15 / (4 - 3 * i / 15)
    m = np.zeros((16, 16, 3), np.float32)
    f2 = jour * .95 + .05
    c = np.array([jour, jour, 1.0]) * .65 + .35
    for s in range(16):
        for b in range(16):
            f7, f8 = f(s) * f2, f(b) * 1.5
            v = np.array([f8, f8 * ((f8 * .6 + .4) * .6 + .4), f8 * (f8 * f8 * .6 + .4)]) + c * f7
            v = np.clip(v + (.75 - v) * .04, 0, 1)
            v = v + ((1 - (1 - v) ** 4) - v) * gamma
            m[s, b] = np.clip(v + (.75 - v) * .04, 0, 1)
    return m
