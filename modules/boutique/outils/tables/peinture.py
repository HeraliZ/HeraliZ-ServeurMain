"""Aides de dessin des textures des tables du casino (feutre, bois verni, cuir, laiton, acier peint, textes nets).

Tout est calculé (numpy, Pillow), en couleurs 0..1, sur un canevas plus grand que la tuile puis réduit : bords nets, jamais
de pixels visibles. Les bois viennent de matières photo CC0 (ambientCG : Wood060, Wood076, Wood049), lues dans le dossier
MATIERES (variable d'environnement ; un sous-dossier par matière) ; sans elles, un veinage calculé les remplace.
"""
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
BOUTIQUE = ICI.parents[1]
RACINE = BOUTIQUE.parents[1]
ASSETS = BOUTIQUE / "src/client/resources/assets/heralizcasino"
MACHINE = ASSETS / "textures/machine"
POLICES = RACINE / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
OSWALD, GRAS, MOYEN = POLICES / "oswald_bold.ttf", POLICES / "dmsans_bold.ttf", POLICES / "dmsans_medium.ttf"
MATIERES = Path(os.environ.get("MATIERES", RACINE / "maquettes/matieres_cc0"))

# couleurs communes du casino (rouge, vert, bleu de 0 à 1)
OR = (0.86, 0.70, 0.36)
OR_CLAIR = (0.98, 0.88, 0.58)
OR_SOMBRE = (0.46, 0.32, 0.12)
IVOIRE = (0.95, 0.92, 0.84)
FEUTRE = (0.050, 0.265, 0.165)
ROUGE = (0.70, 0.095, 0.085)
NOIR = (0.075, 0.078, 0.085)


# =================================================================== bruit et tableaux
def bruit(h, w, echelle, graine, octaves=4, ex=1.0, ey=1.0):
    """Bruit doux 0..1 ; echelle : taille des taches en pixels (ex, ey : étirement)."""
    r = np.random.default_rng(graine)
    out, amp, tot = np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        gh, gw = max(2, int(h / (echelle * ey) * 2 ** o)), max(2, int(w / (echelle * ex) * 2 ** o))
        gh, gw = min(gh, h), min(gw, w)
        g = Image.fromarray(r.random((gh, gw)).astype(np.float32), "F").resize((w, h), Image.BICUBIC)
        out += np.asarray(g) * amp
        tot += amp
        amp *= 0.5
    return np.clip(out / tot, 0, 1)


def grain(h, w, graine, flou=0.0):
    """Bruit fin centré sur 0 (écart type 1)."""
    g = np.random.default_rng(graine).normal(0, 1, (h, w)).astype(np.float32)
    if flou > 0:
        g = flouter(g, flou)
        g /= max(1e-6, g.std())
    return g


def flouter(a, r):
    """Flou gaussien (écart type r, en pixels), bords prolongés ; les grands flous se font sur une image réduite."""
    if r <= 0.05:
        return a
    if a.ndim == 3:
        return np.stack([flouter(a[..., k], r) for k in range(a.shape[2])], -1)
    a = a.astype(np.float32)
    h, w = a.shape
    f = int(r / 2.5)
    if f >= 2 and min(h, w) // f >= 8:
        p = np.asarray(Image.fromarray(a, "F").resize((max(1, w // f), max(1, h // f)), Image.BOX))
        p = flouter(p, r / f)
        return np.asarray(Image.fromarray(p, "F").resize((w, h), Image.BICUBIC))
    n = max(1, int(math.ceil(r * 2.6)))
    n = min(n, min(h, w) - 1)
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / r) ** 2).astype(np.float32)
    k /= k.sum()
    for axe in (0, 1):
        b = np.pad(a, [(n, n), (0, 0)] if axe == 0 else [(0, 0), (n, n)], mode="edge")
        o = np.zeros((h, w), np.float32)
        for i, c in enumerate(k):
            o += c * (b[i:i + h, :] if axe == 0 else b[:, i:i + w])
        a = o
    return a


def plat(h, w, rgb):
    return np.ones((h, w, 3), np.float32) * np.asarray(rgb, np.float32)


def meler(base, dessus, masque):
    m = masque[..., None] if masque.ndim == 2 else masque
    return base * (1 - m) + np.asarray(dessus, np.float32) * m


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rampe(t, couleurs):
    """Couleur le long d'une rampe : couleurs = [(position, (r, v, b)), ...]."""
    xs = [c[0] for c in couleurs]
    return np.stack([np.interp(t, xs, [c[1][k] for c in couleurs]) for k in range(3)], -1).astype(np.float32)


def reduire(a, w, h):
    """Réduit un tableau (h2, w2, n) à (h, w, n) en gardant des bords nets."""
    ims = [np.asarray(Image.fromarray(a[..., k].astype(np.float32), "F").resize((w, h), Image.LANCZOS)) for k in range(a.shape[2])]
    return np.clip(np.stack(ims, -1), 0, 1)


def image(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


# =================================================================== traits (distances signées) et textes
def trait(d, largeur, aa):
    """Couverture 0..1 d'un trait de cette largeur autour de d = 0."""
    return np.clip(0.5 + (largeur / 2 - np.abs(d)) / aa, 0, 1)


def plein(d, aa):
    """Couverture 0..1 de la zone d < 0."""
    return np.clip(0.5 - d / aa, 0, 1)


def d_rect(x, y, cx, cy, w, h, r=0.0):
    """Distance signée à un rectangle aux coins arrondis."""
    qx, qy = np.abs(x - cx) - w / 2 + r, np.abs(y - cy) - h / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def d_cercle(x, y, cx, cy, r):
    return np.hypot(x - cx, y - cy) - r


def police(chemin, taille):
    return ImageFont.truetype(str(chemin), int(round(taille)))


def texte(calque, s, x, y, taille, chemin=OSWALD, ancre="mm", espace=0.0, valeur=1.0, angle=0.0):
    """Écrit s dans un calque (tableau 0..1), centré en (x, y) ; taille = hauteur des capitales en pixels ; espace = entre les lettres."""
    f = police(chemin, 100)
    cap = f.getbbox("H")
    f = police(chemin, taille * 100 / (cap[3] - cap[1]))
    im = Image.fromarray(calque)
    d = ImageDraw.Draw(im)
    larg = [f.getlength(c) for c in s]
    total = sum(larg) + espace * (len(s) - 1)
    b = f.getbbox("H")
    y0 = y - (b[1] + b[3]) / 2
    x0 = x - total / 2 if ancre[0] == "m" else x if ancre[0] == "l" else x - total
    if angle:
        t = Image.new("F", im.size, 0)
        d2 = ImageDraw.Draw(t)
        cx = x0
        for c, l in zip(s, larg):
            d2.text((cx, y0), c, font=f, fill=valeur)
            cx += l + espace
        t = t.rotate(angle, Image.BICUBIC, center=(x, y))
        return np.maximum(calque, np.asarray(t))
    if espace == 0:
        d.text((x0, y0), s, font=f, fill=valeur)
    else:
        for c, l in zip(s, larg):
            d.text((x0, y0), c, font=f, fill=valeur)
            x0 += l + espace
    return np.maximum(calque, np.asarray(im))


def texte_arc(calque, s, cx, cy, rx, ry, a0, taille, chemin=OSWALD, espace=0.0, dessous=True, valeur=1.0):
    """Texte le long d'une ellipse (centre cx, cy ; rayons rx, ry), centré à l'angle a0 (degrés, 90 = bas de l'image)."""
    f = police(chemin, 100)
    cap = f.getbbox("H")
    f = police(chemin, taille * 100 / (cap[3] - cap[1]))
    b = f.getbbox("H")
    hc = (b[1] + b[3]) / 2
    larg = [f.getlength(c) + espace for c in s]
    total = sum(larg) - espace
    im = Image.fromarray(calque)
    # abscisse curviligne de l'ellipse autour de a0
    n = 4000
    th = np.radians(np.linspace(a0 - 175, a0 + 175, n))
    px, py = cx + rx * np.cos(th), cy + ry * np.sin(th)
    ds = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))])
    mid = np.interp(np.radians(a0), th, ds)
    sens = -1 if dessous else 1   # sous l'ellipse, le texte se lit de gauche à droite quand l'angle diminue
    pos = -total / 2
    for c, l in zip(s, larg):
        sp = mid + sens * (pos + (l - espace) / 2)
        t = float(np.interp(sp, ds, th))
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        tx, ty = -rx * math.sin(t) * sens, ry * math.cos(t) * sens
        ang = math.degrees(math.atan2(ty, tx))
        k = int(taille * 2.4) + 4
        g = Image.new("F", (2 * k, 2 * k), 0)
        ImageDraw.Draw(g).text((k - (l - espace) / 2, k - hc), c, font=f, fill=valeur)
        g = g.rotate(-ang, Image.BICUBIC)
        ox, oy = int(round(x - k)), int(round(y - k))
        zone = im.crop((ox, oy, ox + 2 * k, oy + 2 * k))
        im.paste(Image.fromarray(np.maximum(np.asarray(zone), np.asarray(g))), (ox, oy))
        pos += l
    return np.asarray(im)


# =================================================================== symboles des cartes (distances signées, boîte -1..1)
def symbole(nom, x, y):
    """Masque plein (True/False en réel) d'un symbole ; x vers la droite, y vers le bas, dans -1..1."""
    if nom == "carreau":
        return np.abs(x) / 0.74 + np.abs(y) / 1.0 - 1
    if nom in ("coeur", "pique"):
        yy = y if nom == "coeur" else -y - 0.12
        ex = np.abs(x)
        lobe = np.hypot(ex - 0.43, yy + 0.38) - 0.47
        # flancs droits du bas, tangents aux lobes
        bas = np.maximum((ex * 0.80 + (yy - 0.98) * 0.60), -(yy + 0.12))
        c = np.minimum(np.minimum(lobe, np.maximum(bas, -yy - 0.12)), np.hypot(x, yy + 0.05) - 0.26)
        if nom == "coeur":
            return c
        pied = np.maximum(np.abs(y - 0.72) - 0.28, np.abs(x) - (0.10 + 0.34 * np.clip((y - 0.55) / 0.45, 0, 1) ** 1.8))
        return np.minimum(c, pied)
    # trèfle
    a = np.hypot(x, y + 0.47) - 0.44
    b = np.hypot(np.abs(x) - 0.47, y - 0.16) - 0.44
    c = np.hypot(x, y - 0.02) - 0.26
    pied = np.maximum(np.abs(y - 0.66) - 0.34, np.abs(x) - (0.09 + 0.36 * np.clip((y - 0.5) / 0.5, 0, 1) ** 1.8))
    return np.minimum(np.minimum(np.minimum(a, b), c), pied)


def poser_symbole(calque, nom, cx, cy, demi, angle=0.0):
    """Ajoute un symbole (demi-hauteur en pixels) dans un calque 0..1."""
    h, w = calque.shape
    r = int(demi * 1.5) + 3
    x0, x1, y0, y1 = max(0, int(cx) - r), min(w, int(cx) + r), max(0, int(cy) - r), min(h, int(cy) + r)
    if x0 >= x1 or y0 >= y1:
        return calque
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = (xx + 0.5 - cx) / demi, (yy + 0.5 - cy) / demi
    if angle:
        a = math.radians(angle)
        dx, dy = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    m = plein(symbole(nom, dx, dy), 1.6 / demi)
    out = calque.copy()
    out[y0:y1, x0:x1] = np.maximum(out[y0:y1, x0:x1], m)
    return out


# =================================================================== matières
def photo(nom, h, w, x=0, y=0, larg=1024, haut=None):
    """Morceau d'une matière photo CC0 en niveaux 0..1 (moyenne 0,5, contraste unitaire), ou None si elle manque."""
    for motif in ("%s_1K-JPG_Color.jpg", "%s_Color.jpg"):
        f = MATIERES / nom / (motif % nom)
        if f.exists():
            im = Image.open(f).convert("L")
            haut = haut or int(larg * h / w)
            t = Image.new("L", (larg, haut))
            for i in range(-1, larg // im.width + 2):
                for j in range(-1, haut // im.height + 2):
                    t.paste(im, (i * im.width - x % im.width, j * im.height - y % im.height))
            return np.asarray(t.resize((w, h), Image.LANCZOS), np.float32) / 255
    return None


ACAJOU = [(0.0, (0.085, 0.028, 0.014)), (0.35, (0.235, 0.082, 0.036)), (0.62, (0.40, 0.155, 0.066)), (1.0, (0.62, 0.29, 0.13))]
NOYER = [(0.0, (0.055, 0.030, 0.018)), (0.4, (0.165, 0.092, 0.050)), (0.7, (0.28, 0.165, 0.092)), (1.0, (0.45, 0.29, 0.17))]


def bois(h, w, graine=0, couleurs=ACAJOU, matiere="Wood060", larg=700, reflet=0.0, contraste=1.0, vertical=False):
    """Bois verni : veinage photo passé dans une rampe chaude, un reflet doux en travers si demandé."""
    if vertical:
        return np.transpose(bois(w, h, graine, couleurs, matiere, larg, reflet, contraste), (1, 0, 2))
    g = photo(matiere, h, w, graine * 173, graine * 311, larg)
    if g is None:
        g = bruit(h, w, 90, graine, 5, 6, 0.35)
    g = g - flouter(g, max(h, w) / 6) * 0.7
    g = (g - g.mean()) / max(1e-6, g.std())
    t = np.clip(0.50 + g * 0.135 * contraste + (bruit(h, w, max(h, w) / 3, graine + 5, 2) - 0.5) * 0.18, 0, 1)
    a = rampe(t, couleurs)
    if reflet:
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        k = np.exp(-((yy - 0.32) / 0.16) ** 2) * reflet
        a = a + k[..., None] * np.asarray((1.0, 0.82, 0.62), np.float32) * (0.55 + 0.45 * t[..., None])
    return np.clip(a, 0, 1)


LAITON = [(0.0, (0.20, 0.125, 0.040)), (0.30, (0.47, 0.32, 0.115)), (0.60, (0.76, 0.565, 0.245)), (0.85, (0.95, 0.80, 0.46)), (1.0, (1.0, 0.94, 0.74))]
ACIER = [(0.0, (0.10, 0.105, 0.115)), (0.4, (0.30, 0.31, 0.33)), (0.75, (0.58, 0.60, 0.62)), (1.0, (0.88, 0.90, 0.92))]


def brosse(h, w, graine=0, couleurs=LAITON, t0=0.62, force=0.06, bandes=True, vertical=False):
    """Métal brossé : fines stries dans un sens et larges reflets doux dans l'autre."""
    if vertical:
        return np.transpose(brosse(w, h, graine, couleurs, t0, force, bandes), (1, 0, 2))
    r = np.random.default_rng(graine)
    s = r.normal(0, 1, (h, 1)).astype(np.float32) * 0.6 + np.asarray(Image.fromarray(r.normal(0, 1, (h, max(2, w // 48))).astype(np.float32), "F").resize((w, h), Image.BICUBIC)) * 0.7
    t = t0 + s * force
    if bandes:
        xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        t = t + 0.10 * np.cos(2 * np.pi * xx) + 0.05 * np.cos(6 * np.pi * xx + 1)
    return rampe(np.clip(t, 0, 1), couleurs)


def cylindre(n, couleurs, pics=((0.22, 0.10, 0.55), (0.62, 0.16, 0.22)), fond=0.34):
    """Profil de reflets d'un tube (0..1 sur son tour) : fond sombre et reflets (position, largeur, force)."""
    x = np.linspace(0, 1, n, endpoint=False, dtype=np.float32)
    t = np.full(n, fond, np.float32)
    for p, l, f in pics:
        d = np.minimum(np.abs(x - p), 1 - np.abs(x - p))
        t += f * np.exp(-(d / l) ** 2)
    return t


def cuir(h, w, graine=0, base=(0.155, 0.070, 0.042), clair=(0.42, 0.235, 0.155), taille=7.0):
    """Cuir pleine fleur : grain en petites cellules, teinte presque unie. Rend la couleur et le relief (0..1)."""
    r = np.random.default_rng(graine)
    n = max(8, int(h * w / taille ** 2))
    pts = np.stack([r.random(n) * w, r.random(n) * h], 1)
    d1 = np.full((h, w), 1e9, np.float32)
    d2 = d1.copy()
    k = int(taille * 2.6) + 2
    for px, py in pts:
        x0, x1, y0, y1 = int(px) - k, int(px) + k, int(py) - k, int(py) + k
        xs, ys = np.arange(x0, x1), np.arange(y0, y1)
        d = np.hypot(xs[None, :] + 0.5 - px, ys[:, None] + 0.5 - py).astype(np.float32)
        ix = np.ix_(ys % h, xs % w)
        a, b = d1[ix], d2[ix]
        d2[ix] = np.where(d < a, a, np.minimum(b, d))
        d1[ix] = np.minimum(a, d)
    rel = np.clip((d2 - d1) / (taille * 0.55), 0, 1)
    rel = flouter(rel, 0.8)
    t = 0.24 + 0.16 * rel + (bruit(h, w, 60, graine + 3, 3) - 0.5) * 0.10
    a = rampe(np.clip(t, 0, 1), [(0, tuple(np.asarray(base) * 0.55)), (0.28, base), (1, clair)])
    return a, rel


def peinture(h, w, rgb, graine=0, orange=0.02):
    """Métal peint : teinte unie, très légère peau d'orange, à peine nuancée."""
    n = (bruit(h, w, 80, graine, 3) - 0.5) * 0.10 + grain(h, w, graine + 1, 1.2) * orange * 0.5
    return np.clip(plat(h, w, rgb) * (1 + n[..., None]), 0, 1)


def biseau(a, e, clair=0.22, sombre=0.30, coin=0.0):
    """Arêtes d'une plaque vue de face : haut et gauche éclairés, bas et droite dans l'ombre (e = largeur en pixels)."""
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    def bord(d):
        return np.clip(1 - d / e, 0, 1)
    c = np.maximum(bord(yy), bord(xx) * 0.7) * clair
    s = np.maximum(bord(h - 1 - yy), bord(w - 1 - xx) * 0.7) * sombre
    return np.clip(a * (1 - s[..., None]) + c[..., None] * np.asarray((1, 0.95, 0.85), np.float32) * 0.6, 0, 1)


def relief_or(a, masque, ombre=1.4, couleurs=LAITON):
    """Pose un motif doré en relief : ombre portée douce, dégradé clair en haut, arête lumineuse."""
    h, w = masque.shape
    m2 = flouter(masque, ombre)
    om = np.roll(np.roll(m2, int(round(ombre)), 0), int(round(ombre * 0.6)), 1)
    a = a * (1 - 0.55 * np.clip(om - masque * 0.2, 0, 1)[..., None])
    gy = np.gradient(flouter(masque, ombre * 0.6), axis=0)
    t = np.clip(0.66 + gy * ombre * 1.5, 0.1, 1)
    return meler(a, rampe(t, couleurs), masque)


def vis(a, cx, cy, r, couleurs=LAITON, angle=35):
    """Vis à tête fendue dessinée dans la matière."""
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    d = np.hypot(dx, dy)
    a = a * (1 - 0.5 * np.exp(-((np.hypot(dx - r * 0.18, dy - r * 0.3) - r) / (r * 0.35)) ** 2) * (d > r * 0.9))[..., None]
    t = np.clip(0.55 - (dx + dy) / r * 0.22, 0, 1)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    fente = trait(dx * s - dy * c, r * 0.26, 1.0) * (d < r * 0.86)
    t = t * (1 - 0.75 * fente)
    return meler(a, rampe(t, couleurs), plein(d - r, 1.0))


# =================================================================== atlas
class Atlas:
    """Atlas d'une machine (1024 x 1024) et son calque lumineux."""

    def __init__(self, taille=(1024, 1024)):
        self.a = np.zeros((taille[1], taille[0], 3), np.float32)
        self.alpha = np.ones((taille[1], taille[0]), np.float32)
        self.g = np.zeros_like(self.a)

    def poser(self, r, a, alpha=None):
        x, y, w, h = r
        if a.shape[:2] != (h, w):
            a = reduire(a, w, h)
        self.a[y:y + h, x:x + w] = a
        if alpha is not None:
            if alpha.shape != (h, w):
                alpha = reduire(alpha[..., None], w, h)[..., 0]
            self.alpha[y:y + h, x:x + w] = alpha

    def lueur(self, r, a):
        x, y, w, h = r
        if a.shape[:2] != (h, w):
            a = reduire(a, w, h)
        self.g[y:y + h, x:x + w] = a

    def ecrire(self, dossier, nom):
        dossier = Path(dossier)
        dossier.mkdir(parents=True, exist_ok=True)
        if float(self.alpha.min()) < 0.999:
            im = image(np.concatenate([self.a, self.alpha[..., None]], -1))
        else:
            im = image(self.a)
        im.save(dossier / (nom + ".png"), optimize=True)
        image(self.g).save(dossier / (nom + "_glow.png"), optimize=True)


def ampoule(taille=64):
    """Ampoule chaude et intérieur du réflecteur : couleur (centre blanc, bord crème) et lueur ambrée qui s'y ajoute."""
    yy, xx = np.mgrid[0:taille, 0:taille].astype(np.float32)
    d = np.clip(np.hypot(xx + 0.5 - taille / 2, yy + 0.5 - taille / 2) / (taille / 2), 0, 1.4) / 1.4
    coul = rampe(d, [(0, (1.0, 0.98, 0.90)), (0.42, (0.98, 0.86, 0.62)), (0.62, (0.80, 0.62, 0.38)), (1, (0.72, 0.53, 0.30))])
    lueur = rampe(d, [(0, (0.45, 0.42, 0.34)), (0.42, (0.42, 0.33, 0.18)), (0.62, (0.38, 0.26, 0.11)), (1, (0.34, 0.22, 0.08))])
    return coul, lueur
