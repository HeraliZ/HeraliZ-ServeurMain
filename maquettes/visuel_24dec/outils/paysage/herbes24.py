"""Touffes d'herbe du 24/12 (32 points au lieu de 16) : brins courbes, pied sombre, pointes claires ; une sorte dorée de fin d'été et une sorte
avec quelques fleurs des champs. Le dessin étant plus fourni, chaque touffe a moins de faces qu'en ligne (8 en moyenne au lieu de 12)."""
import math
import sys
from pathlib import Path

import numpy as np
import scipy.ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "visuel_23dec/outils"))
from commun import NS, octets  # noqa: E402

N, K = 32, 8
HERBE = (150, 187, 97)                                                   # teinte de l'herbe en plaine (teintes24.HERBE)
# couleurs vues en plein soleil : pied, milieu, pointe ; teinté : le jeu multiplie par la couleur du biome
SORTES = {
    "fraiche": (True, ((58, 82, 38), (92, 126, 53), (130, 160, 80)), 0.0),
    "doree": (False, ((88, 86, 46), (140, 127, 69), (182, 164, 106)), 0.40),
    "graines": (True, ((60, 82, 40), (99, 126, 55), (136, 152, 80)), 0.22),
    "profonde": (True, ((46, 73, 36), (73, 111, 48), (106, 143, 67)), 0.0),
}


def brins(g, nb, couleurs, epis=0.0, ouverture=0.66, haut=(15, 31), base=(6.5, 25.5), large=(1.0, 1.75)):
    """Brins du fond vers le devant : (couleur [h, l, 3], couvert [h, l]) en grand."""
    r = np.random.default_rng(g)
    n = N * K
    img, a = np.zeros((n, n, 3)), np.zeros((n, n))
    y, x = np.mgrid[0:n, 0:n] + 0.5
    pied, milieu, pointe = (np.array(c, float) for c in couleurs)
    for k in range(nb):
        rang = k / max(nb - 1, 1)
        bx = r.uniform(*base)
        pente = ((bx - 16) / 9.5 * 0.60 + r.normal(0, 0.34)) * ouverture
        l = r.uniform(*haut) * (1 - 0.18 * abs(pente))
        courbe, w0 = r.normal(0, 0.25) + 0.55 * pente, r.uniform(*large)
        ton = 0.80 + 0.26 * rang + r.normal(0, 0.05)
        jaune = max(0.0, r.normal(0.0, 0.16))
        # axe du brin : x(t) = bx + l (pente t + courbe t^2 / 2), y(t) = 32 - l t (un peu moins haut s'il se couche)
        t = np.clip((n - y) / K / l, 0, 1.0001)
        cx = bx + l * (pente * t + courbe * t * t * 0.5)
        w = w0 * np.maximum(1 - t, 0) ** 0.6 * 0.5 + 0.16
        dans = (np.abs(x / K - cx) < w * np.sqrt(1 + (pente + courbe * t) ** 2)) & ((n - y) / K <= l)
        s = np.where(t[..., None] < 0.5, pied + (milieu - pied) * (t[..., None] * 2), milieu + (pointe - milieu) * (t[..., None] * 2 - 1))
        cote = 1 + 0.10 * np.sign(cx - x / K)                               # un côté du brin au jour
        c = s * ton * cote[..., None] * (1 + jaune * np.array((0.55, 0.12, -0.5)))
        img[dans], a[dans] = c[dans], 1.0
        if r.random() < epis:                                             # épi : petits grains au bout du brin
            ex, ey = bx + l * (pente + courbe * 0.5), N - l
            for q in range(7):
                gx, gy = ex - (pente + courbe) * q * 0.85 + (0.55 if q % 2 else -0.55), ey + q * 0.85
                d = ((x / K - gx) / 0.62) ** 2 + ((y / K - gy) / 0.80) ** 2 < 1
                img[d], a[d] = (pointe * (1.10 - 0.03 * q))[None], 1.0
    return img, a


def reduire(img, a, teinte, seuil=0.36):
    """Grand dessin -> 32 points, bord net (le jeu découpe les points à moitié transparents)."""
    al = a.reshape(N, K, N, K).mean((1, 3))
    c = (img * a[..., None]).reshape(N, K, N, K, 3).sum((1, 3)) / np.maximum(a.reshape(N, K, N, K).sum((1, 3)), 1e-6)[..., None]
    vis = al >= seuil
    vis[-1] = al[-1] > 0.2
    l = c.mean(-1)
    net = l + 0.5 * (l - nd.gaussian_filter(np.where(vis, l, l[vis].mean()), 0.8))
    c = c * (net / np.maximum(l, 1e-3))[..., None]
    if teinte:
        c = c / np.array(HERBE, float) * 255.0
    return np.dstack([octets(np.where(vis[..., None], c, c[vis].mean(0))), np.where(vis, 255, 0).astype(np.uint8)])


def touffe(sorte, g, nb=46):
    teinte, couleurs, epis = SORTES[sorte]
    return reduire(*brins(g, nb, couleurs, epis), teinte)


FLEURS = [((250, 248, 238), (236, 190, 60), 5), ((250, 248, 238), (236, 190, 60), 5), ((96, 116, 214), (60, 66, 150), 6), ((226, 74, 52), (52, 36, 40), 4), ((244, 206, 70), (214, 150, 40), 5)]


def fleurs(g=5):
    """Quelques fleurs des champs sur leur tige (marguerites, bleuet, coquelicot, bouton d'or), jamais teintées."""
    r = np.random.default_rng(g)
    n = N * K
    img, a = np.zeros((n, n, 3)), np.zeros((n, n))
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / K
    lieux = [(7.0, 9.5), (22.5, 6.0), (15.0, 13.0), (26.5, 15.5), (11.5, 18.5)]
    for (fx, fy), (petale, coeur, nbp) in zip(lieux, FLEURS):
        bx = 16 + (fx - 16) * 0.35
        t = np.clip((N - y) / (N - fy), 0, 1)
        tige = (np.abs(x - (bx + (fx - bx) * t ** 1.4)) < 0.50) & (y > fy)
        img[tige], a[tige] = np.array((96, 128, 58.0)), 1.0
        ph = r.uniform(0, math.tau)
        an, d = np.arctan2(y - fy, x - fx), np.hypot(x - fx, (y - fy) * 1.15)
        rond = d < 2.5 * (0.72 + 0.28 * np.cos(nbp * (an - ph)))
        img[rond] = np.array(petale, float) * (1.0 - 0.14 * (y[rond] > fy))[:, None]
        a[rond] = 1.0
        c = d < 0.95
        img[c], a[c] = np.array(coeur, float), 1.0
    return reduire(img, a, False, 0.40)


# ------------------------------------------------------------------------------------------------ modèles
def plan(axe, pos, tex, teinte, penche=None, tourne=None, haut=16, u=(0, 16)):
    """Un plan vertical vu des deux côtés (2 faces)."""
    a, b = ([0.8, 0, pos], [15.2, haut, pos]) if axe == "x" else ([pos, 0, 0.8], [pos, haut, 15.2])
    uv = {"uv": [u[0], 0, u[1], 16], "texture": tex, **({"tintindex": 0} if teinte else {})}
    e = {"from": a, "to": b, "shade": False, "faces": {f: dict(uv) for f in (("north", "south") if axe == "x" else ("west", "east"))}}
    if tourne:
        e["rotation"] = {"origin": [8, 8, 8], "axis": "y", "angle": tourne, "rescale": True}
    if penche:
        e["rotation"] = {"origin": [8, 0, pos] if axe == "x" else [pos, 0, 8], "axis": "x" if axe == "x" else "z", "angle": penche, "rescale": True}
    return e


def modele(elements):
    return {"ambientocclusion": False, "render_type": "minecraft:cutout_mipped", "textures": {"particle": "#cross"}, "elements": elements}


def formes(teinte):
    croix = [plan("x", 8, "#cross", teinte, tourne=45), plan("z", 8, "#cross", teinte, tourne=45)]
    return {"touffe": croix + [plan("z", 8.5, "#cross", teinte, penche=22.5), plan("x", 7.5, "#cross", teinte, penche=22.5)],
            "clairsemee": croix + [plan("x", 8.5, "#cross", teinte, penche=-22.5)],
            "dense": croix + [plan("z", 8.5, "#cross", teinte, penche=22.5), plan("z", 7.5, "#cross", teinte, penche=-22.5), plan("x", 7.5, "#cross", teinte, penche=22.5),
                              plan("x", 11.5, "#cross", teinte, haut=13)],
            "fleurs": croix + [plan("x", 7.5, "#cross", teinte, penche=22.5), plan("x", 9.0, "#fleurs", False), plan("z", 6.5, "#fleurs", False)]}


# image du pack -> (sorte, graine)
IMAGES = {"grass": ("fraiche", 3), "grass2": ("doree", 8), "grass3": ("graines", 12), "grass4": ("profonde", 21)}


def dessiner(lot):
    m = NS + "/models/block/herbe/"
    for nom, (sorte, g) in IMAGES.items():
        lot.image("minecraft/textures/block/" + nom, touffe(sorte, g))
    lot.image("minecraft/textures/block/tall_grass_top3_overlay", fleurs())
    for teinte, suffixe in ((True, ""), (False, "_doree")):
        for f, e in formes(teinte).items():
            if teinte or f != "fleurs":
                lot.json("%s%s%s.json" % (m, f, suffixe), modele(e))
    tirages = []
    for k, nom in enumerate(IMAGES):
        s = "" if SORTES[IMAGES[nom][0]][0] else "_doree"
        for f in ("touffe", "clairsemee", "dense"):
            lot.json("%s%s_%d.json" % (m, f, k + 1), {"parent": NS + ":block/herbe/%s%s" % (f, s), "textures": {"cross": "minecraft:block/" + nom}})
        poids = 2 if nom != "grass2" else 1                                # herbe dorée : une touffe sur sept
        tirages += [("touffe_%d" % (k + 1), 0, poids), ("touffe_%d" % (k + 1), 180, poids), ("clairsemee_%d" % (k + 1), 90 * k, poids), ("dense_%d" % (k + 1), 90 * (k + 1) % 360, poids)]
    lot.json(m + "fleurs_1.json", {"parent": NS + ":block/herbe/fleurs", "textures": {"cross": "minecraft:block/grass", "fleurs": "minecraft:block/tall_grass_top3_overlay"}})
    tirages += [("fleurs_1", 0, 1), ("fleurs_1", 90, 1)]
    lot.json("minecraft/blockstates/grass.json", {"variants": {"": [{"model": NS + ":block/herbe/" + n, **({"y": y} if y else {}), **({"weight": p} if p > 1 else {})} for n, y, p in tirages]}})
