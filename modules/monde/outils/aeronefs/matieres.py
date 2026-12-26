"""Peintures et matières des appareils : chaque fonction reçoit un cuire.Contexte et rend (couleur, brillance)."""
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

from cuire import bruit, marche

# photos de matières CC0 (ambientCG) : un dossier par matière ; pas dans le dépôt (seulement les images finies)
PHOTOS = Path(os.environ.get("MATIERES_CC0", "matieres"))


def coul(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def mel(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


ALU, APPRET, NOIR, SUIE, TERRE, ROUILLE = coul("#a9aaa4"), coul("#8a8468"), coul("#17181a"), coul("#141210"), coul("#6d5f47"), coul("#6a3f24")


def traits(c, segs, plan):
    """Distance (m) au plus proche des segments ((a, b), (c, d)) dans le plan « zy », « zx » ou « xy », et abscisse le long de ce segment."""
    A = {"z": c.z, "y": c.y, "x": np.abs(c.x)}
    X, Y = A[plan[0]], A[plan[1]]
    d, l = np.full(X.shape, 9.0), np.zeros(X.shape)
    for (a, b), (e, f) in segs:
        ux, uy = e - a, f - b
        L = np.hypot(ux, uy)
        t = np.clip(((X - a) * ux + (Y - b) * uy) / max(L * L, 1e-9), 0, 1)
        q = np.hypot(X - a - ux * t, Y - b - uy * t)
        m = q < d
        d = np.where(m, q, d)
        l = np.where(m, t * L, l)
    return d, l


def cadre(z0, y0, z1, y1):
    return [((z0, y0), (z1, y0)), ((z1, y0), (z1, y1)), ((z1, y1), (z0, y1)), ((z0, y1), (z0, y0))]


def tole(c, rgb, d, l, force=0.5, rivets=True, larg=0.006, pas=0.075):
    """Joint de tôle (trait sombre, lèvre claire) et ses rivets de part et d'autre."""
    e = max(larg, c.point * 0.75)
    j = np.clip(1 - np.abs(d) / e, 0, 1)
    rgb = rgb * (1 - force * j)[..., None]
    rgb = rgb * (1 + 0.10 * np.clip(1 - np.abs(d - e * 1.9) / e, 0, 1))[..., None]
    if rivets:
        r = np.hypot(((l / pas + 0.5) % 1 - 0.5) * pas, d - 0.034)
        t = max(0.0085, c.point * 0.62)
        m = np.clip(1.25 - r / t, 0, 1)
        o = np.clip(1.2 - np.hypot(((l / pas + 0.5) % 1 - 0.5) * pas, d - 0.034 - t * 0.7) / t, 0, 1) * (1 - m)
        rgb = rgb * (1 - 0.22 * o)[..., None] * (1 + 0.16 * m)[..., None]
    return rgb


def usure(c, rgb, force=1.0, large=0.02, sous=ALU, graine=3, appret=APPRET, seuil=0.52):
    """Peinture partie sur les arêtes vives : métal nu, liseré d'apprêt."""
    n = bruit(c.P, 9, graine, 4, 0.6)
    k = np.clip(1.15 - c.bord / max(large, c.point * 1.1), 0, 1) * force
    m = marche(seuil, seuil + 0.10, n * 0.75 + k * 0.42 - 0.10)
    a = marche(seuil - 0.08, seuil, n * 0.75 + k * 0.42 - 0.10)
    m, a = m * (k > 0.01), a * (k > 0.01)
    rgb = mel(rgb, appret, a * 0.55)
    return mel(rgb, sous, m * 0.8), m


def eclats(c, rgb, densite=0.5, graine=11, ech=14, sous=ALU):
    """Petits éclats de peinture dispersés."""
    n = bruit(c.P, ech, graine, 3, 0.62)
    g = bruit(c.P, 0.9, graine + 1, 2)
    m = marche(0.80 - 0.12 * densite, 0.84 - 0.12 * densite, n * (0.72 + 0.5 * g))
    return mel(rgb, sous, m * 0.55), m


def ombre(c, rgb, creux=0.75, large=0.55, bas=0.18):
    """Ombre des creux cuite dans la couleur, dessous un peu plus sombre."""
    k = (1 - creux * np.clip(1 - c.creux, 0, 1) ** 1.15) * (1 - large * np.clip(1 - c.large, 0, 1) ** 1.3) * (1 - bas * (1 - np.clip(c.ciel * 1.25, 0, 1)))
    return rgb * k[..., None]


def salete(c, rgb, haut=1.1, force=0.4, couleur=TERRE, graine=21):
    """Terre et poussière en bas, coulures vers le bas."""
    n = bruit(c.P, 1.6, graine, 4)
    m = marche(haut, haut - 0.75, c.y + (n - 0.5) * 0.7) * force * (0.5 + n * 0.9)
    v = bruit(c.P, 1.0, graine + 3, 3, etire=(7, 0.5, 7))
    m = np.clip(m + 0.10 * marche(0.55, 0.8, v), 0, 0.8)
    m = np.clip(m + 0.35 * (1 - c.creux) * n, 0, 0.8)
    return mel(rgb, couleur * 0.85, m)


def metal(couleur, brille=0.45, grain=0.10, creux=0.8, tache=0.0, graine=5):
    couleur = coul(couleur) if isinstance(couleur, str) else couleur

    def f(c):
        n = bruit(c.P, 3, graine, 4)
        g = bruit(c.P, 45, graine + 2, 2)
        rgb = couleur * (1 + grain * (n - 0.5) * 2 + grain * 0.8 * (g - 0.5))[..., None]
        if tache:
            rgb = mel(rgb, SUIE, marche(0.5, 0.75, n) * tache)
        k = np.clip(1.2 - c.bord / 0.012, 0, 1)
        rgb = rgb * (1 + 0.5 * k * marche(0.35, 0.7, n))[..., None]
        return ombre(c, rgb, creux, 0.5), np.clip(brille * (0.75 + 0.5 * n) + 0.15 * k, 0, 1)
    return f


def sombre(couleur="#0c0d0e", brille=0.08):
    couleur = coul(couleur)

    def f(c):
        return ombre(c, np.broadcast_to(couleur, c.P.shape) * (0.8 + 0.4 * bruit(c.P, 6, 9, 2))[..., None], 0.8, 0.6), np.full(c.x.shape, brille)
    return f


def pneu(c):
    n = bruit(c.P, 8, 31, 3)
    th = np.arctan2(c.P[..., 1] - c.p["axe"][1], c.P[..., 2] - c.p["axe"][2])
    r = np.hypot(c.P[..., 1] - c.p["axe"][1], c.P[..., 2] - c.p["axe"][2]) / c.p["r"]
    rgb = coul("#2a2927") * (0.85 + 0.35 * n)[..., None]
    k = marche(0.93, 0.97, r) * (np.sin(th * 26) > 0.55)
    rgb = rgb * (1 - 0.45 * k)[..., None]
    rgb = mel(rgb, TERRE, 0.28 * marche(0.45, 0.75, n))
    return ombre(c, rgb), np.full(c.x.shape, 0.12)


def lumiere(couleur):
    couleur = coul(couleur)
    return lambda c: (np.broadcast_to(couleur, c.P.shape), np.ones(c.x.shape))


# ------------------------------------------------------------------ vraies matières et relief
_PHOTOS = {}


def _photo(nom, suite):
    if (nom, suite) not in _PHOTOS:
        f = sorted((PHOTOS / nom).glob(f"*_{suite}.jpg"))
        if not f:
            raise SystemExit(f"photo de matière absente : {PHOTOS / nom} ({suite}) ; MATIERES_CC0 = dossier des matières d'ambientCG")
        a = np.asarray(Image.open(f[0]).convert("RGB"), np.float32) / 255
        _PHOTOS[nom, suite] = a
    return _PHOTOS[nom, suite]


def photo(c, nom, metres, suite="Color", tourne=False, dec=0.0):
    """La photo répétée tous les ``metres``, le long de la pièce (jamais étirée)."""
    a = _photo(nom, suite)
    h, w = a.shape[:2]
    u, v = (c.s, c.t) if tourne else (c.t, c.s)
    if c.n.p.get("tole"):                               # peinture de l'appareil : le grain passe d'une pièce à l'autre sans raccord
        u, v = c.z, c.y - np.abs(c.x)
    k = w / metres
    if k * c.point > 1.5:                                # moins de points que la photo : la réduire d'abord, sinon ça grouille
        f = round(k * c.point * 0.4, 1)
        if (nom, suite, f) not in _PHOTOS:
            _PHOTOS[nom, suite, f] = gaussian_filter(a, (f, f, 0), mode="wrap")
        a = _PHOTOS[nom, suite, f]
    p = [((v + dec) * k) % h, ((u + dec * 1.7) * k) % w]
    return np.stack([map_coordinates(a[..., i], p, order=1, mode="grid-wrap") for i in range(3)], -1)


def grain(c, nom, metres, force=1.0, **k):
    """Le grain de la photo sans sa couleur : autour de 1."""
    a = photo(c, nom, metres, **k).mean(-1)
    return 1 + (a / max(1e-3, a.mean()) - 1) * force


LUMIERE = np.array([0.10, 0.93, -0.34])


def relief(c, rgb, h, force=1.0, creux=0.6, brille=0.0):
    """Relief peint : ``h`` (mètres) éclairé par le dessus, creux sombres, bosses claires."""
    ds, dt = c.lu / h.shape[0], c.lv / h.shape[1]
    hs, ht = np.gradient(h, ds, axis=0), np.gradient(h, dt, axis=1)
    Ts, Tt = np.gradient(c.P, ds, axis=0), np.gradient(c.P, dt, axis=1)
    pente = -(hs * (Ts @ LUMIERE) + ht * (Tt @ LUMIERE))
    k = np.clip(1 + force * np.clip(pente, -0.9, 0.9), 0.35, 1.9)
    f = h - gaussian_filter(h, 2.2)
    m = np.abs(f).max() + 1e-9
    k = k * (1 - creux * np.clip(-f / min(m, 0.002), 0, 1))
    return rgb * k[..., None]


def bosse(d, r):
    """Dôme de rayon r (d : distance au centre)."""
    return np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))


def coller(c, rgb, br, im, o, droite, haut, l, h, alpha=1.0, brille=None):
    """Pose une image (PIL RGBA) à plat sur la pièce : coin bas gauche ``o``, axes ``droite`` et ``haut``, ``l`` x ``h`` mètres."""
    a = np.asarray(im.convert("RGBA"), np.float32) / 255
    q = c.P - np.asarray(o, float)
    x, y = (q @ np.asarray(droite, float)) / l, (q @ np.asarray(haut, float)) / h
    dedans = (x >= 0) & (x <= 1) & (y >= 0) & (y <= 1)
    k = a.shape[1] / l * c.point
    if k > 1.4:
        a = gaussian_filter(a, (k * 0.35, k * 0.35, 0))
    p = [(1 - y) * (a.shape[0] - 1), x * (a.shape[1] - 1)]
    e = np.stack([map_coordinates(a[..., i], p, order=1, mode="nearest") for i in range(4)], -1)
    f = e[..., 3] * dedans * alpha
    if brille is not None:
        br = br * (1 - f) + brille * f
    return mel(rgb, e[..., :3], f), br


POLICE = "DejaVuSans-Bold.ttf"


def pochoir(texte, taille=48, couleur=(225, 222, 205, 255), cadre=False, fleche=None, triangle=False):
    """Consigne au pochoir : lettres à ponts, cadre, flèche ou triangle d'avertissement en option."""
    f = ImageFont.truetype(POLICE, taille)
    lignes = texte.split("\n") if texte else []
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = max([d.textbbox((0, 0), t, font=f)[2] for t in lignes] or [0])
    h = int(taille * 1.22 * len(lignes))
    m = taille // 2 if cadre else 4
    tri = int(taille * 1.5) if triangle or fleche else 0
    im = Image.new("RGBA", (w + 2 * m + (tri + taille // 3 if tri else 0), max(h, tri) + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = m + (tri + taille // 3 if tri else 0)
    y0 = (im.height - h) // 2 - taille // 12
    for i, t in enumerate(lignes):
        d.text((x0, y0 + int(i * taille * 1.22)), t, font=f, fill=couleur)
    if triangle:
        y = (im.height - tri) // 2
        d.polygon([(m, y + tri), (m + tri, y + tri), (m + tri / 2, y)], fill=(214, 60, 40, 255))
        d.polygon([(m + tri * 0.2, y + tri * 0.87), (m + tri * 0.8, y + tri * 0.87), (m + tri / 2, y + tri * 0.32)], fill=(0, 0, 0, 0))
    if fleche:
        y = im.height / 2
        e = tri / 2
        p = [(m, y - e * 0.3), (m + e, y - e * 0.3), (m + e, y - e * 0.8), (m + tri, y), (m + e, y + e * 0.8), (m + e, y + e * 0.3), (m, y + e * 0.3)]
        if fleche == "gauche":
            p = [(2 * m + tri - x, y_) for x, y_ in p]
        d.polygon(p, fill=(222, 178, 48, 255))
    if cadre:
        d.rectangle((2, 2, im.width - 3, im.height - 3), outline=couleur, width=max(2, taille // 14))
    return im


def user_image(im, graine=0, force=0.5):
    """Peinture d'un pochoir mangée par le temps."""
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    n = bruit(np.stack([x / 14.0, y / 14.0, 0 * x + graine], -1), 1, 5 + graine, 4, 0.65)
    a[..., 3] = (a[..., 3] * np.clip(1.15 - marche(0.62 - 0.22 * force, 0.72 - 0.2 * force, n), 0.0, 1)).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def coulures(c, rgb, points, long=0.28, larg=0.010, force=0.45, couleur=None, graine=3, plan="zy"):
    """Traînées sales qui descendent sous des boulons, des gonds, des trappes : ``points`` (horizontal, vertical) dans le plan."""
    g = np.random.default_rng(graine)
    X = {"z": c.z, "x": np.abs(c.x)}[plan[0]]
    couleur = coul("#2a2219") if couleur is None else couleur
    m = np.zeros(X.shape)
    larg = max(larg, c.point * 0.8)
    for (a, b) in points:
        L, w = long * g.uniform(0.35, 1.2), larg * g.uniform(0.7, 1.7)
        z = b - c.y
        k = (np.abs(X - a) < w * 3) & (z > -0.004) & (z < L)
        if not k.any():
            continue
        t = np.clip(z / L, 0, 1)
        m = np.maximum(m, np.where(k, np.exp(-((X - a + 0.006 * np.sin(z * 40 + a * 9)) / (w * (0.7 + 0.8 * t))) ** 2) * (1 - t) ** 0.8 * g.uniform(0.5, 1.0), 0))
    return mel(rgb, couleur, m * force)
