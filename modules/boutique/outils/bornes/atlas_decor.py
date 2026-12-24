"""Atlas du décor de la salle (textures/machine/decor.png et decor_salles.png) : les matières de récupération (rouille, taches,
rubans adhésifs, vitres fêlées) deviennent des matières propres : acier satiné, laiton, noyer verni, émail, cuir, velours.
Les rectangles sont lus dans DecorAtlas.java ; les tuiles non redessinées (ampoules, diodes, tubes de néon...) gardent
l'image d'origine, comme les deux calques lumineux.

    python atlas_decor.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import atlas_rotten as ar
import dessin2d as d2
import feuille_bornes as fb
import symboles2d as s2
from dessin2d import DMSANS, LAITON, OR, OSWALD, Relief, bruit, flou, rgb

ICI = os.path.dirname(os.path.abspath(__file__))
JAVA = os.path.join(ICI, "../../src/client/java/fr/heraliz/casino/client/render/scene/decor/DecorAtlas.java")
O = dict(coul=OR, metal=1, rug=0.2)


def rectangles():
    t = open(JAVA, encoding="utf-8").read()
    return {n: tuple(int(v) for v in r.split(",")) for n, r in re.findall(r"int\[\] ([RSPG]_\w+) = \{([\d, ]+)\}", t)}


def plat(c, k=0.75, r=30):
    """Même clarté d'un bout à l'autre de la tuile (les faces voisines ne montrent pas de raccord)."""
    b = c[..., :3]
    c = c.copy()
    c[..., :3] = (b - k * (flou(b, r) - b.mean((0, 1)))).clip(0, 1)
    return c


def peint(w, h, coul, metal=0.0, rug=0.3, grain=0.06, n=8, graine=1, ech=50):
    """Tôle peinte satinée, quelques fines traces d'usage."""
    r = Relief(w, h, coul, metal, rug, ss=2)
    r.grain(grain, ech, graine, 0.25).rayures(n, graine, 0.045, (4, 22))
    return plat(r.rendre(0.50, 0.55)[0])


def brosse(w, h, coul, graine=1, force=0.10):
    """Acier brossé : fils horizontaux très fins."""
    r = Relief(w, h, coul, 0.75, 0.42, ss=2)
    q = np.random.RandomState(graine)
    f = q.rand(h * 2, 1).astype(np.float32) * 0.6 + np.asarray(Image.fromarray(q.rand(h * 2, 24).astype(np.float32)).resize((w * 2, h * 2), Image.BICUBIC)) * 0.4
    r.c *= (1 - force + 2 * force * f)[..., None]
    r.rayures(7, graine, 0.05, (6, 26))
    return plat(r.rendre(0.50, 0.5)[0])


def noyer(w, h, graine=3, clair=0x7C4B2A, fonce=0x633D23):
    return plat(fb.bois_verni(w, h, graine, clair, fonce).rendre()[0], 0.8)


def laiton(w, h):
    return d2.reduire(fb.laiton()[0][..., :3], w, h).clip(0, 1)


def grillage(n):
    """Treillis de fil d'acier zingué, mailles en losange."""
    r = Relief(n, n, 0xAEB6BE, 0.6, 0.3, ss=3)
    p = n / 4
    u, v = (r.X + r.Y) / math.sqrt(2), (r.X - r.Y) / math.sqrt(2)
    q = p / math.sqrt(2) * 1.0
    a = np.abs((u + q / 2) % q - q / 2) - 1.9
    b = np.abs((v + q / 2) % q - q / 2) - 1.9
    d = np.minimum(a, b)
    r.a = r._k(d)
    r.bosse(a, 2.0, 1.9, True)
    r.bosse(b, 2.0, 1.9, True)
    return d2.bouche_bords(r.rendre()[0])


def danger(n):
    r = Relief(n, n, 0xF2B414, 0, 0.3)
    p = n / 2
    r.peint(((r.X + r.Y) % p) - p / 2, 0x17181A, 0, 0.3)
    return r.grain(0.05, 40, 4).rayures(8, 4, 0.05).rendre()[0]


def plaque(w, h, textes, fond=LAITON, encre=0x241A0C, metal=1.0, filet=True):
    """Plaque gravée : textes = [(texte, x, y, taille, couleur ou None)]."""
    r = Relief(w, h, fond, metal, 0.28)
    r.grain(0.05, 50, 6)
    r.bosse(r.rect(1, 1, w - 1, h - 1, 5), 4, 4, True)
    if filet:
        r.bosse(np.abs(r.rect(6, 6, w - 6, h - 6, 3)) - 0.7, -0.9, 0.7)
    for t, x, y, ta, c in textes:
        r.bosse(r.texte(t, x, y, ta, espace=1.2), -1.2, 1.0, coul=encre if c is None else c, metal=0, rug=0.4)
    r.rivets([(11, 11), (w - 11, 11), (11, h - 11), (w - 11, h - 11)], 2.6, 1.8)
    return r.rendre()[0]


def plaque_danger(w, h):
    r = Relief(w, h, 0xF4EEDF, 0, 0.18)
    r.bosse(r.rect(1, 1, w - 1, h - 1, 5), 4, 4, True)
    r.peint(np.abs(r.rect(6, 6, w - 6, h - 6, 3)) - 1.1, 0xB81A18)
    d = r.polygone([(38, 11), (62, 52), (14, 52)])
    r.bosse(d, 2, 3, True, coul=0xF2B414, metal=0, rug=0.2)
    r.peint(np.abs(d + 1.4) - 1.2, 0x17181A)
    r.peint(r.polygone([(40, 20), (32, 37), (37.5, 37), (34, 49), (45, 32), (39.5, 32), (43, 20)]), 0x17181A)
    r.peint(r.texte("DANGER", 158, 23, 21, espace=2), 0xB81A18)
    r.peint(r.texte("220 V", 158, 46, 14, espace=3), 0x1D1E20)
    r.rivets([(11, 11), (w - 11, 11), (11, h - 11), (w - 11, h - 11)], 2.4, 1.6, coul=0xC8CED4, metal=1, rug=0.2)
    return r.rendre(0.6, 0.45)[0]


def ruban(w, h):
    """Toile adhésive grise, bien posée : bords nets, fine trame."""
    r = Relief(w, h, 0x9AA0A6, 0, 0.35, ss=2)
    r.z += 0.25 * np.sin(r.X * math.pi) * 0.5 + 0.25 * np.sin(r.Y * math.pi) * 0.5
    r.bosse(r.rect(1, 1, w - 1, h - 1, 1), 1.5, 2)
    return plat(r.rendre()[0])


def cuir(n, coul=0x8E4E28, graine=2):
    """Cuir pleine fleur : grain très fin, deux plis doux."""
    r = Relief(n, n, coul, 0, 0.30, ss=3)
    b = bruit(n * 3, n * 3, 7, graine, 2)
    r.z += (np.abs(b - 0.5) * -0.55)
    r.c *= (0.90 + 0.20 * bruit(n * 3, n * 3, 120, graine + 1, 3))[..., None]
    for y, a in ((0.36 * n, 4), (0.72 * n, -5)):
        d = np.abs(r.Y - y - a * np.sin(r.X / n * 5 + y))
        r.z -= 0.55 * np.exp(-(d / 3.4) ** 2)
    return plat(r.rendre(0.48, 0.6)[0], 0.6)


def velours(n, coul=0xA8161E, graine=5):
    y, x = s2.grille(n, n)
    b = bruit(n, n, 26, graine, 3)
    f = np.random.RandomState(graine).rand(n, n).astype(np.float32)
    c = rgb(coul) * (0.72 + 0.42 * b + 0.10 * (f - 0.5))[..., None]
    c += rgb(0xFF9A8A) * (np.clip(b - 0.72, 0, 1) * 0.45)[..., None]
    return plat(c.clip(0, 1).astype(np.float32), 0.6)


def coutil(n):
    """Toile de matelas propre : crème, fils bleus très fins, à peine piquée (la matière est étirée sur les bosses)."""
    r = Relief(n, n, 0xE9E3D4, 0, 0.6, ss=2)
    p = n / 6
    u = (r.X % p) / p
    for k, e in ((0.46, 0.8), (0.54, 0.8), (0.0, 0.5), (1.0, 0.5)):
        r.peint((np.abs(u - k)) * p - e, 0x6E86AE, 0, 0.6, force=0.8)
    r.c *= (0.95 + 0.10 * bruit(n * 2, n * 2, 60, 4, 3))[..., None]
    return plat(r.rendre(0.55, 0.5)[0])


def laine(n, coul=0x5E6A48):
    """Couverture de laine : feutre doux, chiné."""
    f = np.random.RandomState(4).rand(n, n).astype(np.float32) - 0.5
    c = rgb(coul) * (0.90 + 0.22 * bruit(n, n, 30, 4, 3) + 0.22 * flou(f, 0.7))[..., None]
    return plat(c.clip(0, 1).astype(np.float32), 0.6)


def planches(w, h, nb=4, clair=0xB98A55, fonce=0x8A6034, graine=9, clous=True):
    """Planches rabotées et huilées, joints nets, clous de laiton."""
    r = fb.bois_verni(w, h, graine, clair, fonce)
    e = h / nb
    q = np.random.RandomState(graine)
    for i in range(nb):
        r.peint(np.abs(r.Y - (i + 0.5) * e) - e / 2, 0xFFFFFF if q.rand() > 0.5 else 0x3A2410, force=0.05 + 0.05 * q.rand())
    for i in range(1, nb):
        r.bosse(np.abs(r.Y - i * e) - 0.9, -2.6, 0.9, coul=0x2A1A0C)
    if clous:
        r.rivets([(x, (i + 0.5) * e) for i in range(nb) for x in (7, w - 7)], 1.8, 1.2, coul=0xD8B060, metal=1, rug=0.3)
    return plat(r.rendre()[0], 0.6)


def flasque(n):
    """Flasque de touret : plateau de bois rond verni, moyeu et cerclage de laiton."""
    r = fb.bois_verni(n, n, 19, 0xA8703C, 0x7A4A24)
    for i in range(1, 6):
        r.bosse(np.abs(r.X - i * n / 6) - 0.7, -1.8, 0.8, coul=0x2A1A0C)
    c = n / 2
    r.bosse(np.abs(r.rond(c, c, n * 0.46)) - 2.4, 2.6, 2.4, True, **O)
    r.bosse(r.rond(c, c, n * 0.15), 3, 3, True, **O)
    r.bosse(r.rond(c, c, n * 0.075), -4, 3, coul=0x14100C, metal=0)
    r.rivets([(c + n * 0.115 * math.cos(a), c + n * 0.115 * math.sin(a)) for a in np.arange(6) * math.pi / 3], 1.7, 1.4, **O)
    for t, y in (("HERALIZ", 0.245), ("CASINO", 0.775)):
        r.peint(r.texte(t, c, n * y, 11, espace=2), 0x2E1A0C, 0, 0.5, force=0.85)
    return r.rendre()[0]


def carte(r, x, y, a, valeur, k):
    """Carte à jouer posée à plat, penchée de a radians."""
    from atlas_plinko import enseigne_carte
    X, Y = r.X.copy(), r.Y.copy()
    c, s = math.cos(a), math.sin(a)
    r.X, r.Y = (X - x) * c + (Y - y) * s + x, -(X - x) * s + (Y - y) * c + y
    d = r.rect(x - 9, y - 13, x + 9, y + 13, 2)
    om = np.clip(1 - np.maximum(r.rect(x - 9, y - 12, x + 10, y + 15, 2), 0) / 3, 0, 1)
    r.c *= (1 - 0.45 * om)[..., None]
    r.peint(d, 0xFBF8F0, 0, 0.3)
    r.peint(np.abs(d + 0.5) - 0.5, 0xB8B2A4)
    coul = 0xC01A1C if k in (1, 2) else 0x17181A
    enseigne_carte(r, x + 1, y + 2, 5.6, k, coul, 0.0, 0)
    r.peint(r.texte(valeur, x - 5.4, y - 8.4, 5.0), coul)
    r.X, r.Y = X, Y


def dessus_table(n):
    r = fb.bois_verni(n, n, 27, 0xA8703C, 0x7A4A24)
    for i in range(1, 6):
        r.bosse(np.abs(r.X - i * n / 6) - 0.7, -1.8, 0.8, coul=0x2A1A0C)
    c = n / 2
    r.bosse(np.abs(r.rond(c, c, n * 0.46)) - 2.4, 2.6, 2.4, True, **O)
    # tapis de jeu rond, vert, au centre
    d = r.rond(c, c, n * 0.33)
    r.peint(d, 0x1F6A44, 0, 0.8)
    r.peint(np.abs(d + 3) - 0.7, 0xE8C060, 0, 0.5)
    carte(r, c - 15, c + 13, -0.42, "A", 0)
    carte(r, c - 1, c + 9, -0.08, "K", 1)
    carte(r, c + 13, c + 12, 0.30, "10", 2)
    return r.rendre()[0]


def coffre(n):
    """Acier blindé peint : gris-vert profond, très lisse."""
    return peint(n, n, 0x5E6E6A, 0.25, 0.26, 0.05, 5, 12, 70)


def tissu(n, coul=0x5C8068):
    """Velours uni vert sauge (la matière est étirée sur les coussins : pas de motif)."""
    f = np.random.RandomState(6).rand(n, n).astype(np.float32) - 0.5
    b = bruit(n, n, 34, 6, 3)
    c = rgb(coul) * (0.82 + 0.30 * b + 0.10 * flou(f, 0.6))[..., None] + rgb(0xD8F0D8) * (np.clip(b - 0.70, 0, 1) * 0.22)[..., None]
    return plat(c.clip(0, 1).astype(np.float32), 0.6)


def lettrage(w, h, texte, taille, haut, bas, bord, contour, cx=None, cy=None, police=OSWALD, espace=6, incline=0.0, halo=None):
    """Mot peint au mur, net : lettres en dégradé, reflet, contour sombre et liseré clair. Renvoie (image, lueur)."""
    k = 3
    W, H = w * k, h * k
    cx, cy = (w / 2 if cx is None else cx) * k, (h / 2 if cy is None else cy) * k
    f = ImageFont.truetype(police, int(taille / 0.72 * k))
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    l = sum(f.getlength(c) for c in texte) + espace * k * (len(texte) - 1)
    x = cx - l / 2
    for c in texte:
        d.text((x, cy), c, font=f, anchor="lm", fill=255)
        x += f.getlength(c) + espace * k
    if incline:
        m = m.transform((W, H), Image.AFFINE, (1, incline, -incline * cy, 0, 1, 0), Image.BICUBIC)
    a = np.asarray(m, np.float32) / 255
    return habille(a, w, h, k, cy / k, taille, haut, bas, bord, contour, halo)


def habille(a, w, h, k, cy, taille, haut, bas, bord, contour, halo=None):
    """Forme pleine (masque a, k fois plus grand) : dégradé, reflet, contour, liseré."""
    from scipy import ndimage
    H, W = a.shape
    dist = (ndimage.distance_transform_edt(a < 0.5) - ndimage.distance_transform_edt(a >= 0.5)) / k
    y = (np.arange(H, dtype=np.float32) + 0.5)[:, None] / k
    v = np.clip((y - (cy - taille / 2)) / taille, 0, 1)
    c = rgb(haut) * (1 - v)[..., None] + rgb(bas) * v[..., None]
    c = np.broadcast_to(c, (H, W, 3)).copy()
    c += (np.clip(1 - np.abs(v - 0.24) / 0.16, 0, 1) * 0.22 * np.clip(-dist / 2.0 - 0.6, 0, 1))[..., None]
    b = np.clip(1 - (-dist) / 2.2, 0, 1) * (dist < 0)
    c += (b * 0.30)[..., None]
    K = lambda d: np.clip(0.5 - d * k * 0.5, 0, 1)[..., None]
    t = K(dist)
    o1, o2 = K(dist - contour), K(dist - contour - 2.6)
    im = rgb(bord) * o2 * (1 - o1) + rgb(0x0A0A0E) * o1 * (1 - t) + c.clip(0, 1) * t
    al = o2
    im = np.where(al > 1e-3, im / np.maximum(al, 1e-3), 0)
    g = c.clip(0, 1) * t * 0.55 + rgb(bord) * (o2 * (1 - o1)) * 0.35
    im = d2.reduire(np.concatenate([im * al, al], -1), w, h).clip(0, 1)
    im[..., :3] = np.where(im[..., 3:] > 1e-3, im[..., :3] / np.maximum(im[..., 3:], 1e-3), 0).clip(0, 1)
    return d2.bouche_bords(im), d2.reduire(g, w, h).clip(0, 1)


def forme(w, h, pts, **o):
    k = 3
    m = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in pts], fill=255)
    # coins légèrement arrondis
    a = flou(np.asarray(m, np.float32) / 255, 2.2 * k)
    return habille((a > 0.5).astype(np.float32), w, h, k, h / 2, h * 0.55, **o)


def fond_ecran(w, h, haut, bas, centre):
    """Dalle éteinte, propre : dégradé sombre, clarté au centre, fines lignes."""
    y, x = s2.grille(h, w)
    u, v = x / w - 0.5, y / h - 0.5
    f = rgb(haut) * (1 - y / h)[..., None] + rgb(bas) * (y / h)[..., None] + rgb(centre) * (np.exp(-((u / 0.42) ** 2 + (v / 0.5) ** 2)) * 0.8)[..., None]
    f *= (0.92 + 0.08 * (np.arange(h) % 2))[:, None, None]
    return f.clip(0, 1).astype(np.float32)


def carton(n):
    r = Relief(n, n, 0xC79A62, 0, 0.8, ss=2)
    r.z += 0.25 * np.sin(r.X * math.pi * 2 / 5)
    r.c *= (0.95 + 0.10 * bruit(n * 2, n * 2, 40, 6, 3))[..., None]
    return plat(r.rendre(0.55, 0.45)[0])


def relit(c, k=1.18):
    m = c[..., :3]
    c = c.copy()
    c[..., :3] = np.where(m < 0.5, m * k, k * 0.5 + (m - 0.5) * (1 - k * 0.5) * 2).clip(0, 1)
    return c


def main():
    textures = sys.argv[2]
    R = rectangles()
    base = np.asarray(Image.open(textures + "/decor.png").convert("RGBA"), np.float32) / 255
    A = d2.Atlas(1024)
    A.c[...] = base

    def pose(n, c, eclat=1.18):
        A.pose(R[n], relit(c, eclat) if eclat else c)
    pose("R_RUST", peint(256, 256, 0x545B63, 0.45, 0.32, 0.07, 10, 1, 90))
    pose("R_STEEL", brosse(256, 256, 0xA4ABB2, 2))
    pose("R_CASE", peint(256, 256, 0x2C3036, 0.1, 0.22, 0.05, 8, 3, 90))
    pose("R_TVWOOD", noyer(256, 256))
    pose("R_PAINT_RED", peint(128, 128, 0xB8221C, 0, 0.18, 0.05, 4, 4))
    pose("R_PAINT_YEL", peint(128, 128, 0xE8AA1C, 0, 0.18, 0.05, 4, 5))
    pose("R_ENAMEL", peint(128, 128, 0x1F6E4C, 0, 0.12, 0.05, 3, 6))
    pose("R_DRUM", peint(128, 128, 0x2F5044, 0.1, 0.3, 0.07, 6, 7))
    pose("R_MESH", grillage(128))
    pose("R_SOOT", peint(128, 128, 0x24211F, 0, 0.6, 0.10, 3, 8), 1.0)
    pose("R_HAZARD", danger(128))
    pose("R_PLYWOOD", planches(128, 128, 1, 0xC79E6A, 0xA47C4A, 15, False))
    pose("R_ENAMEL_IN", peint(64, 64, 0xF2E6C8, 0, 0.2, 0.04, 0, 14), 1.0)
    pose("R_CABLE", peint(64, 64, 0x24262A, 0, 0.35, 0.05, 0, 9), 1.0)
    pose("R_BRASS", laiton(64, 64))
    pose("R_POLISHED", laiton(64, 64), 1.25)
    pose("R_TAPE", ruban(256, 64))
    pose("R_STICKER", plaque(256, 64, [("PROPRIÉTÉ DU CASINO", 128, 24, 13.5, None), ("NE PAS TOUCHER", 128, 45, 9.5, 0x8E1418)]))
    pose("R_STICKER2", plaque_danger(256, 64), 1.0)
    pose("R_TAG", plaque(256, 64, [("NE PAS TOUCHER", 128, 32, 17, 0x8E1418)], 0xF2E8D0, metal=0))
    for n in ("R_GLASS", "R_GLASS_TV", "R_GLASS_S"):
        x, y, w, h = R[n]
        A.pose(R[n], ar.vitre(w, h))
    pose("R_LEATHER", cuir(128))
    pose("R_VELVET", velours(128))
    pose("R_TICKING", coutil(128), 1.0)
    pose("R_BLANKET", laine(128))
    pose("R_PALLET", planches(128, 128))
    pose("R_VAULT", coffre(128))
    pose("R_SPOOL", flasque(128))
    pose("R_TABLETOP", dessus_table(128))
    d2.image(A.c).save(textures + "/decor.png", optimize=True)

    base = np.asarray(Image.open(textures + "/decor_salles.png").convert("RGBA"), np.float32) / 255
    A = d2.Atlas(1024)
    A.c[...] = base
    pose("S_FLORAL", tissu(128))
    pose("S_PLASTIC_W", peint(128, 128, 0xF0EEE6, 0, 0.22, 0.04, 0, 13))
    pose("S_CARDBOARD", carton(128))
    pose("S_CHROME", d2.reduire(fb.chrome()[0][..., :3], 64, 64), 1.0)
    pose("S_GAS", peint(64, 64, 0x1F5FAE, 0, 0.16, 0.04, 0, 3))
    # pancartes : l'écriture au feutre est gardée, posée sur un carton propre
    x, y, w, h = R["S_SIGNS"]
    encre = np.clip((0.20 - A.c[y:y + h, x:x + w, :3].max(-1)) / 0.07, 0, 1)[..., None]
    for i in range(4):
        r = Relief(256, 128, 0xD0A56C, 0, 0.8, ss=2)
        r.z += 0.16 * np.sin(r.X * math.pi * 2 / 5)
        b = r.rect(4, 3, 252, 125, 5)
        r.alpha(b)
        r.bosse(b, 1.6, 2)
        c = d2.bouche_bords(r.rendre(0.55, 0.45)[0])
        e = encre[:, i * 256:(i + 1) * 256] * (c[..., 3:] > 0.5)
        c[..., :3] = c[..., :3] * (1 - e) + rgb(0x1B1A1E) * e
        A.pose((x + i * 256, y, 256, 128), c)
    A.g = np.asarray(Image.open(textures + "/decor_salles_glow.png").convert("RGB").resize((1024, 1024), Image.BICUBIC), np.float32) / 255
    vert = dict(haut=0xD8FF5A, bas=0x1FA83A, bord=0xF4FFE0, contour=6)
    dore = dict(haut=0xFFE89A, bas=0xC87A14, bord=0xFFF2CC, contour=5)
    A.pose(R["G_CAISSE"], *lettrage(768, 256, "CAISSE", 150, espace=12, incline=0.12, **vert))
    A.pose(R["G_VIP"], *lettrage(512, 256, "VIP", 160, espace=16, **dore))
    fl = [(16, 48), (150, 48), (150, 16), (240, 64), (150, 112), (150, 80), (16, 80)]
    A.pose(R["G_ARROW"], *forme(256, 128, fl, **vert))
    A.pose(R["G_ARROW_VIP"], *forme(256, 128, fl, **dore))
    A.pose(R["G_CROWN"], *forme(128, 128, [(18, 96), (12, 34), (40, 60), (64, 20), (88, 60), (116, 34), (110, 96)], **dore))
    A.pose(R["G_SPARK"], *forme(128, 128, [(64, 8), (76, 52), (120, 64), (76, 76), (64, 120), (52, 76), (8, 64), (52, 52)], haut=0xFFFBE8, bas=0xFFD878, bord=0xFFF2CC, contour=3))
    A.ecrire(textures + "/decor_salles.png", textures + "/decor_salles_glow.png", (512, 512))

    # ---- fonds des écrans (enseigne, afficheur, panneau, télé) : dalles intactes
    A = d2.Atlas(1024)
    A.c[...] = np.asarray(Image.open(textures + "/decor_ecrans.png").convert("RGBA"), np.float32) / 255
    g = np.array(Image.open(textures + "/decor_ecrans_glow.png").convert("RGB"), np.float32) / 255
    for n, a, b, c in (("S_SIGN_BG", 0x0B0910, 0x120C1A, 0x1C1228), ("S_SMALL_BG", 0x080B0C, 0x0C1214, 0x101C1E), ("S_TV_BG", 0x06100C, 0x0A1812, 0x10281C)):
        x, y, w, h = R[n]
        f = fond_ecran(w, h, a, b, c)
        A.pose(R[n], f)
        g[y:y + h, x:x + w] = f * 1.1
    d2.image(A.c).save(textures + "/decor_ecrans.png", optimize=True)
    d2.image(g).save(textures + "/decor_ecrans_glow.png", optimize=True)

    # ---- calques lumineux sans détail fin : moitié plus petits, ou presque rien quand l'image n'éclaire pas
    g = np.asarray(Image.open(textures + "/decor_glow.png").convert("RGB"), np.float32) / 255
    if g.shape[0] > 512:
        d2.image(d2.reduire(g, 512, 512)).save(textures + "/decor_glow.png", optimize=True)
    d2.image(np.zeros((16, 16, 3), np.float32)).save(textures + "/decor_affiches_glow.png")


if __name__ == "__main__":
    main()
