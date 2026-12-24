"""Toits : ardoise bleutée, tôles peintes ou rouillées, bardeaux de bois.

Les toits de la carte sont surtout des escaliers et des dalles : ils prennent tous la même image, donc aucun accident voyant ici. Les
bardeaux ont leur propre image, posée seulement sur les escaliers et dalles de chêne noir : la barrière de chêne noir sert de branche dans
les arbres et garde l'ancienne."""
import numpy as np

from atelier import (K, NS, appareil, champ, creux, degrade, eclat, grain, lisse, melange, net, oklab, ombre, rampe, reduire, regler, rvb, tons)

N = 32
G = N * K


def rangees(g, rangs, par_rang, palette, poids, photo, ecart, gr, gigue, saillie=0.30, joint=6, plan=0, nb=32, sens_grain=None, mousse=0.0, hauteur=3.2):
    """Ardoises, bardeaux ou tuiles plates : chaque pièce recouvre celle du dessous (bas net, ombre portée en haut de la rangée suivante)."""
    num, d, u, v, bord = appareil(G, rangs, par_rang, [0.0, 0.5, 0.24, 0.74], joint, 2, gigue, 40 + plan)
    num, d, u, v, bord = (np.roll(a, K // 2, 1) for a in (num, d, u, v, bord))
    r = np.random.default_rng(g)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in palette])
    p = np.array(poids, float)
    q = P[r.choice(len(P), k, p=p / p.sum())][num]
    q[..., 0] += ecart * np.clip(r.normal(0, 1, k), -1.6, 1.6)[num]
    ph = grain(photo[0], G, photo[1], (r.random(), r.random()), rayon=12, **({"tourne": 1} if sens_grain else {}))
    q[..., 0] += gr * (0.7 * ph + 0.6 * champ(r, G, 3.2, 3.2 if not sens_grain else 2.0))
    img = rvb(q)
    v = np.clip(v + 0.035 * champ(r, G, 6) + 0.05 * r.normal(0, 1, k)[num], 0, 1)   # bas des pièces pas tout à fait alignés
    pente = 1.06 - 0.15 * v                                              # la pièce s'éloigne du soleil vers le bas
    bas = lisse(0.80, 0.93, v)                                           # arête basse éclairée
    haut = lisse(saillie, 0.0, v)                                        # ombre de la rangée du dessus
    img = eclat(img, pente * (1 + 0.20 * bas * (1 - lisse(0.94, 1.0, v))) * (1 - 0.56 * haut))
    cote = lisse(joint / 2, -1.0, d) * (v < 0.97)
    img = eclat(img, 1 - 0.42 * cote * lisse(0.0, 0.1, v))
    img = eclat(img, 1 + 0.07 * lisse(0.16, 0.06, u))
    if mousse:
        z = lisse(0.7, 1.5, champ(r, G, 9) + 0.5 * bas) * mousse
        img = melange(img, rampe(champ(r, G, 3.4), degrade((120, 128, 84), 0.10, 0.01)), z)
    return tons(net(reduire(img, N), 0.40), nb)


def tole(g, peinture, rouille=(150, 84, 48), part=0.10, ondes=4, sens="v", ecart=0.09, photo=("CorrugatedSteel003", 0.6), nb=30, vis=True, delave=0.5, coule=0.5, doux=0.26, plein=0.92):
    """Tôle ondulée peinte : ondes nettes (une crête claire, un creux sombre), peinture passée, rouille fine en coulures."""
    r = np.random.default_rng(g)
    y, x = np.mgrid[0:G, 0:G] + 0.5
    x = x if sens == "v" else y
    ph = (x / G * ondes) % 1.0
    h = 0.5 - 0.5 * np.cos(2 * np.pi * ph)                               # 0 au creux, 1 sur la crête
    pente = np.sin(2 * np.pi * ph)                                       # > 0 : flanc tourné vers la gauche (soleil)
    v = 0.55 * champ(r, G, 5, 3) + 0.45 * champ(r, G, 30 if sens == "v" else 5, 5 if sens == "v" else 30)
    img = rampe(v, degrade(peinture, 0.055, 0.006))
    q = oklab(img)
    q[..., 0] += 0.030 * delave * h
    q[..., 1:] *= (1 - 0.16 * delave * h)[..., None]
    img = rvb(q)
    f = champ(r, G, 26, 7) * coule + 0.8 * champ(r, G, 8) + 0.40 * champ(r, G, 3) - 0.5 * h
    f = f / f.std()
    s = np.quantile(f, 1 - part)
    ro = rampe(0.9 * champ(r, G, 4) + 0.5 * champ(r, G, 11), degrade(rouille, 0.13, 0.020))
    img = melange(img, ro, lisse(-doux, doux, f - s) * plein)
    img = eclat(img, (1 + ecart * 2.0 * pente) * (0.80 + 0.26 * h))
    if vis:
        for vy in (0.12, 0.62):
            for vx in np.arange(ondes) / ondes + 0.5 / ondes:
                a, b = (vy, vx) if sens == "v" else (vx, vy)
                d = np.hypot((y if sens == "v" else y) - a * G, (np.mgrid[0:G, 0:G][1] + 0.5) - b * G)
                img = eclat(img, 1 - 0.40 * lisse(5.5, 3.5, d) + 0.25 * lisse(3.4, 2.2, np.hypot(y - a * G + 1.5, (np.mgrid[0:G, 0:G][1] + 0.5) - b * G + 1.5)))
    return tons(net(reduire(img, N), 0.35), nb)


ARDOISE = [(88, 92, 96), (80, 84, 89), (97, 100, 102), (91, 91, 92), (89, 95, 93), (107, 107, 103)]
BARDEAU = [(134, 104, 78), (123, 95, 73), (146, 116, 88), (113, 89, 71), (142, 118, 96)]


def ardoises(lot):
    a = rangees(501, 4, 4, ARDOISE, [4, 4, 3, 2, 2, 1], ("RoofingTiles003", 0.35), 0.018, 0.014, 0.10, mousse=0.0)
    lot.image("minecraft/textures/block/deepslate_tiles", a)


def bardeaux(lot):
    t = NS + ":block/ville/bardeaux"
    lot.image(NS + "/textures/block/ville/bardeaux", rangees(521, 4, 5, BARDEAU, [4, 4, 3, 2, 1], ("Planks037A", 0.3), 0.020, 0.018, 0.16, plan=2, sens_grain=1))
    d = {"bottom": t, "side": t, "top": t}
    for m, p in (("dark_oak_stairs", "stairs"), ("dark_oak_stairs_inner", "inner_stairs"), ("dark_oak_stairs_outer", "outer_stairs"), ("dark_oak_slab", "slab"),
                 ("dark_oak_slab_top", "slab_top")):
        lot.json("minecraft/models/block/%s.json" % m, {"parent": "minecraft:block/" + p, "textures": d})


def toles(lot):
    H = "heraliz_decors/textures/block/"
    lot.image(H + "tole_toit_rouille", tole(541, (164, 94, 53), (122, 66, 38), part=0.46, coule=2.4, delave=0.25, ecart=0.10, doux=1.7))
    lot.image(H + "tole_toit_bleue", tole(542, (80, 106, 134), (128, 86, 64), part=0.03, coule=1.4))
    lot.image(H + "tole_toit_verte", tole(543, (80, 110, 78), (128, 86, 64), part=0.03, coule=1.4))


def dessiner(lot):
    ardoises(lot)
    bardeaux(lot)
    toles(lot)
