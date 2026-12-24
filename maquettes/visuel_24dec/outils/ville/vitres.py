"""Vitres teintées et tranches de vitres : même dessin qu'aujourd'hui (cadre fin, deux reflets en biais, poussière en bas), à 32 points au lieu de 64.
On en voit très peu sur la carte : la place rendue dans la grande texture paie les dessins en plus des murs et des sols."""
import numpy as np

from atelier import K, champ, degrade, lisse, rampe, reduire, tons

N = 32
G = N * K
# couleur de la vitre, opacité (blanc : presque claire)
TEINTES = {"white": ((214, 219, 219), 88), "light_gray": ((172, 178, 177), 92), "gray": ((102, 107, 108), 146), "black": ((44, 46, 48), 186), "brown": ((116, 82, 54), 142),
           "red": ((164, 58, 48), 138), "orange": ((206, 124, 52), 138), "yellow": ((212, 182, 74), 132), "lime": ((138, 178, 66), 132), "green": ((86, 116, 56), 142),
           "cyan": ((62, 132, 138), 138), "light_blue": ((118, 164, 196), 118), "blue": ((58, 78, 148), 144), "purple": ((112, 66, 142), 142), "magenta": ((164, 84, 154), 138),
           "pink": ((212, 146, 160), 124)}


def vitre(couleur, alpha, g=1):
    r = np.random.default_rng(900 + g)
    y, x = np.mgrid[0:G, 0:G] + 0.5
    img = rampe(0.7 * champ(r, G, 22) + 0.3 * champ(r, G, 5), degrade(couleur, 0.035, 0.004))
    b = np.minimum(np.minimum(x, G - x), np.minimum(y, G - y))
    s = x + y
    reflet = 0.55 * np.exp(-((s - 0.78 * G) / 20) ** 2) + 0.9 * np.exp(-((s - 0.56 * G) / 4.5) ** 2) + 0.35 * np.exp(-((s - 1.46 * G) / 15) ** 2)
    poussiere = lisse(0.70, 1.05, y / G + 0.10 * champ(r, G, 8)) * 0.5
    a = alpha + 46 * reflet + 34 * poussiere
    c = img + (246 - img) * (0.42 * reflet)[..., None]
    c = c + (np.array([176, 164, 140.0]) - c) * (0.45 * poussiere)[..., None]
    cadre = lisse(9, 6, b)
    c = c * (1 - 0.55 * cadre)[..., None]
    a = a + (228 - a) * cadre
    p = np.dstack([c * a[..., None], a]).reshape(N, K, N, K, 4).mean((1, 3))
    return np.dstack([p[..., :3] / np.maximum(p[..., 3:], 1), np.clip(p[..., 3], 1, 255)])


def tranche(g=3):
    """Joint de caoutchouc gris foncé, un peu chaud."""
    r = np.random.default_rng(g)
    return tons(reduire(rampe(0.8 * champ(r, G, 4) + 0.5 * champ(r, G, 14), degrade((80, 79, 76), 0.03, 0.002)), N), 12)


def dessiner(lot):
    M = "minecraft/textures/block/"
    t = tranche()
    for i, (nom, (c, a)) in enumerate(TEINTES.items()):
        lot.image(M + nom + "_stained_glass", vitre(c, a, i))
        lot.image(M + nom + "_stained_glass_pane_top", t)
    lot.image(M + "glass_pane_top", t)
