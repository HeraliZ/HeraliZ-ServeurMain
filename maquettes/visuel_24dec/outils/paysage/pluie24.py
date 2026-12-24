"""Pluie du 24/12 : filets fins et clairs qui s'effacent aux deux bouts, à la place des gros traits sombres. 128 x 512 comme l'image en
ligne (4 blocs de haut) ; image à part, hors de la grande texture des blocs. Même nombre de dessins : seule l'image change."""
import numpy as np


def pluie(g=4, l=128, h=512, nb=26):
    r = np.random.default_rng(g)
    a, c = np.zeros((h, l)), np.zeros((h, l, 3))
    y = np.arange(h) + 0.5
    pas = np.linspace(0, l, nb, endpoint=False)
    for k, x0 in enumerate(r.permutation(pas)):
        x, y0, lon = int(x0 + r.uniform(0, l / nb)) % l, r.uniform(0, h), r.uniform(34, 92)
        force = r.uniform(0.26, 0.54)
        t = ((y - y0) % h) / lon                                          # 0 en haut du filet, 1 en bas
        p = np.where(t <= 1, np.minimum(1, t * 1.6) * np.minimum(1, (1 - np.minimum(t, 1)) * 5), 0) * force
        for dx, q in ((0, 1.0), (1, 0.38)):                               # un trait d'un point, bordé d'un trait très léger
            j = (x + dx) % l
            m = p * q > a[:, j]
            a[m, j] = (p * q)[m]
            c[m, j] = np.array((206, 221, 236.0)) + (np.array((236, 244, 252.0)) - (206, 221, 236)) * np.clip(t[m], 0, 1)[:, None]
    c[a <= 0] = (212, 226, 239)
    return np.dstack([np.clip(c, 0, 255), a * 255]).round().astype(np.uint8)


def dessiner(lot):
    lot.image("minecraft/textures/environment/rain", pluie())
    lot.fichiers["minecraft/textures/environment/rain.png.mcmeta"] = b'{\n    "texture": {\n        "blur": true,\n        "clamp": false\n    }\n}\n'
