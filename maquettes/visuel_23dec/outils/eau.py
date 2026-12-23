"""Proposition C : eau calme et claire (32 points par bloc, 32 images qui bouclent sans saut).

Le jeu multiplie la texture par la couleur d'eau du biome (63, 118, 228) : la texture ne peut qu'enlever de la lumière. Celle
de Minecraft (gris 177) en enlève 31 % partout : bleu foncé un peu violet. Celle-ci en enlève 17 % (rouge), 11 % (vert) et
21 % (bleu) : eau plus claire et plus franche. Même transparence moyenne (180 sur 255) : on ne voit ni plus ni moins un joueur
sous l'eau."""
import json
import math

import numpy as np

from commun import octets

IMAGES = 32
CREUX, BASE, REFLET = (np.array(c) for c in ((184.0, 208.0, 184.0), (230.0, 246.0, 212.0), (255.0, 255.0, 252.0)))


def ondes(g, n, nb, kmin, kmax, t):
    """Somme d'ondes dont la période tient dans la texture (raccord parfait) et dans la boucle (animation sans saut)."""
    rng = np.random.default_rng(g)
    y, x = np.mgrid[0:n, 0:n] / n
    h = np.zeros((n, n))
    for _ in range(nb):
        k = 0.0
        while not kmin <= k <= kmax:
            kx, ky = (int(q) for q in rng.integers(-int(kmax) - 1, int(kmax) + 2, 2))
            k = math.hypot(kx, ky)
        h += np.cos(2 * math.pi * (kx * x + ky * y + int(rng.choice([-2, -1, 1, 2])) * t) + rng.uniform(0, 2 * math.pi)) / k ** 0.6
    return h


def images(n, g, blocs=1):
    """blocs : nombre de blocs couverts par la texture (2 pour l'eau qui coule, comme dans Minecraft)."""
    out = []
    for i in range(IMAGES):
        h = ondes(g, n, 16, 1.0 * blocs, 5.2 * blocs, i / IMAGES) * 0.62
        px, py = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 32, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 32
        q = (0.45 * px + 0.9 * py) / 0.62                                # relief éclairé de biais
        c = 0.5 + 0.5 * np.tanh(0.75 * q)
        f = 0.45 * np.clip((q - 1.25) / 0.9, 0, 1)                       # éclats doux sur les pentes les plus fortes
        img = CREUX + (BASE - CREUX) * c[..., None]
        img = img + (REFLET - img) * f[..., None]
        out.append(np.dstack([img, 174 + 10 * c + 30 * f]))
    return octets(np.concatenate(out, 0))


def dessiner(lot):
    for nom, a, duree in (("water_still", images(32, 12), 3), ("water_flow", images(64, 21, 2), 2)):
        lot.image("minecraft/textures/block/" + nom, a)
        lot.fichiers["minecraft/textures/block/%s.png.mcmeta" % nom] = (json.dumps({"animation": {"frametime": duree}}) + "\n").encode()
