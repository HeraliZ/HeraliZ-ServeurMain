#!/usr/bin/env python3
"""
Icônes des pièces de la roue du plan (textures/gui/pieces/<pièce>.png, 128 x 128) et schémas au trait du plan tenu en main
(textures/item/plan/schematic/<pièce>.png, 256 x 192), dessinés d'après les vraies formes des pièces (mêmes nombres que
build/geom/PieceSolids.java) : vue de trois quarts, dessus clair, côté gauche moyen, côté droit sombre, contour fin.

Chaque pièce est une liste de prismes droits (contour convexe au sol, bas, haut, couleur). Le dessin se fait au point le plus
proche (tampon de profondeur), 6 fois plus grand, puis réduit : les traits ne sortent qu'aux vraies arêtes visibles.
On modifie ce script, jamais les images.

    python modules/bases/outils/icones_pieces.py                 toutes les pièces, dans les ressources du mod
    python modules/bases/outils/icones_pieces.py u_stairs        seulement celle-là
    python modules/bases/outils/icones_pieces.py --apercu D      les écrit dans le dossier D, avec une planche
"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RACINE = Path(__file__).resolve().parents[1]
TEX = RACINE / "src" / "client" / "resources" / "assets" / "crac" / "textures"
ICONES, SCHEMAS = TEX / "gui" / "pieces", TEX / "item" / "plan" / "schematic"
TAILLE, SS = 128, 6
C30, S30 = math.cos(math.radians(30)), 0.5
# dessus, côté gauche (+v), côté droit (+u)
PIERRE = ((222, 219, 207), (161, 158, 149), (99, 98, 93))
BOIS = ((190, 138, 84), (150, 103, 58), (98, 66, 37))
TOLE = ((168, 180, 190), (122, 134, 145), (74, 83, 92))
TRAIT = (42, 41, 38)
R3 = math.sqrt(3)
TRI = [(0.0, 0.0), (48.0, 0.0), (24.0, 24.0 * R3)]
CARRE = [(0.0, 0.0), (48.0, 0.0), (48.0, 48.0), (0.0, 48.0)]


def boite(u0, v0, u1, v1, y0, y1, c=PIERRE):
    return ([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], y0, y1, c)


def mur(rects, feuille=()):
    """Mur debout le long de u (v = 0 au milieu) : rectangles (u0, y0, u1, y1) ; battants (u0, y0, u1, y1, couleur)."""
    out = [boite(u0, -3, u1, 3, y0, y1) for u0, y0, u1, y1 in rects]
    return out + [boite(u0, -1, u1, 1, y0, y1, c) for u0, y0, u1, y1, c in feuille]


def tourner(pieces, q):
    """Quarts de tour autour du milieu de la case, comme Poly.rotateCell."""
    for _ in range(q):
        pieces = [([(48 - v, u) for u, v in p], a, b, c) for p, a, b, c in pieces]
    return pieces


def escalier_l():
    p = [boite(2, 36 - 4 * (s + 1), 24, 36 - 4 * s, max(0, 6 * (s + 1) - 3), 6 * (s + 1)) for s in range(3)]
    p += [boite(2, 2, 24, 24, 21, 24), boite(22, 22, 24, 24, 0, 21)]
    return p + [boite(24 + 5.5 * s, 2, 29.5 + 5.5 * s, 24, 27 + 6 * s, 30 + 6 * s) for s in range(4)]


def escalier_u():
    p = [boite(2, 30 - 4 * (s + 1), 22.5, 30 - 4 * s, max(0, 6 * (s + 1) - 3), 6 * (s + 1)) for s in range(3)]
    p += [boite(2, 2, 46, 18, 21, 24), boite(23, 16, 25, 18, 0, 21)]
    return p + [boite(25.5, 18 + 7 * s, 46, 25 + 7 * s, 27 + 6 * s, 30 + 6 * s) for s in range(4)]


def couper(poly, a, b, c):
    """Partie du contour convexe où a x + b z <= c."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if (dp < 0) != (dq < 0) and dp != dq:
            t = dp / (dp - dq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def colimacon():
    """Huit marches en éventail autour d'un poteau (PieceSolids.spirale)."""
    p, base = [], [(2.0, 2.0), (46.0, 2.0), (46.0, 46.0), (2.0, 46.0)]
    for s in range(8):
        a0, a1 = math.radians(90 + 45 * s), math.radians(90 + 45 * (s + 1))
        q = couper(base, math.sin(a0), -math.cos(a0), 24 * math.sin(a0) - 24 * math.cos(a0))
        q = couper(q, -math.sin(a1), math.cos(a1), -24 * math.sin(a1) + 24 * math.cos(a1))
        if s == 0:
            q = [(24 + (x - 24) * 12 / 22, 24 + (z - 24) * 12 / 22) for x, z in q]      # la première s'arrête avant l'entrée
        p.append((q, max(0, 6 * (s + 1) - 3), 6 * (s + 1), PIERRE))
    return p + [boite(22, 22, 26, 26, 0, 48, TOLE)]


def rampe():
    return [("rampe", 0, 48, PIERRE)]


def trappe():
    """Plancher percé au milieu, battant levé au fond, échelle dessous (PieceSolids.trappe, vue depuis l'échelle)."""
    d = [boite(0, 0, 48, 16, -3, 0), boite(0, 32, 48, 48, -3, 0), boite(0, 16, 16, 32, -3, 0), boite(32, 16, 48, 32, -3, 0)]
    d += [boite(16, 30.5, 32, 32, 0, 16, TOLE)]
    d += [boite(17.5, 16, 19.5, 17.5, -44, 0, BOIS), boite(28.5, 16, 30.5, 17.5, -44, 0, BOIS)]
    return d + [boite(19.5, 16.3, 28.5, 17.2, -41 + 6.5 * k, -39 + 6.5 * k, BOIS) for k in range(6)]


PIECES = {
    "foundation": [(CARRE, -16, 0, PIERRE)],
    "triangle_foundation": [(TRI, -16, 0, PIERRE)],
    "floor": [(CARRE, -3, 0, PIERRE)],
    "triangle_floor": [(TRI, -3, 0, PIERRE)],
    "wall": mur([(0, 0, 48, 48)]),
    "half_wall": mur([(0, 0, 48, 24)]),
    "low_wall": mur([(0, 0, 48, 16)]),
    "doorway": mur([(0, 0, 16, 48), (32, 0, 48, 48), (16, 32, 32, 48)], [(16, 0, 32, 32, BOIS)]),
    "double_doorway": mur([(0, 0, 8, 48), (40, 0, 48, 48), (8, 32, 40, 48)], [(8, 0, 23.6, 32, BOIS), (24.4, 0, 40, 32, BOIS)]),
    "window": mur([(0, 0, 10, 48), (38, 0, 48, 48), (10, 0, 38, 16), (10, 32, 38, 48)]),
    "wall_frame": mur([(0, 0, 5, 48), (43, 0, 48, 48), (5, 40, 43, 48)]),
    "garage_door": mur([(0, 0, 5, 48), (43, 0, 48, 48), (5, 40, 43, 48)],
                       [(5, 5 * k + 0.3, 43, 5 * k + 4.7, TOLE) for k in range(1, 8)] + [(5, 0, 43, 4.7, TOLE)]),
    "l_stairs": escalier_l(),
    "u_stairs": tourner(escalier_u(), 2),
    "spiral_stairs": tourner(colimacon(), 2),
    "ramp": rampe(),
    "floor_hatch": tourner(trappe(), 2),
}


def faces(pieces):
    """Faces tournées vers l'œil : (points 3D (u, y, v), couleur, clé du plan). Deux faces du même plan : pas de trait entre elles."""
    out = []
    for poly, y0, y1, c in pieces:
        if poly == "rampe":
            a, b, d, e = (0, 0, 48), (48, 0, 48), (48, 48, 0), (0, 48, 0)
            out.append(([a, b, d, e], c[0], ("pente",)))
            out.append(([(48, 0, 48), (48, 0, 0), (48, 48, 0)], c[2], ("droite",)))
            continue
        out.append(([(u, y1, v) for u, v in poly], c[0], ("haut", round(y1, 2), c[0])))
        cu, cv = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
        for i, p in enumerate(poly):
            q = poly[(i + 1) % len(poly)]
            nu, nv = q[1] - p[1], p[0] - q[0]
            if nu * ((p[0] + q[0]) / 2 - cu) + nv * ((p[1] + q[1]) / 2 - cv) < 0:
                nu, nv = -nu, -nv
            l = math.hypot(nu, nv)
            if l < 1e-6 or nu + nv <= 1e-6 * l:      # tourne le dos
                continue
            nu, nv = nu / l, nv / l
            t = max(0.0, min(1.0, math.degrees(math.atan2(nu, nv)) / 90.0))      # 0 : face à gauche, 1 : face à droite
            coul = tuple(int(round(c[1][k] + (c[2][k] - c[1][k]) * t)) for k in range(3))
            out.append(([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], coul,
                        ("cote", round(nu, 2), round(nv, 2), round(nu * p[0] + nv * p[1], 2), c[1])))
    return out


def proj(p):
    u, y, v = p
    return (u - v) * C30, (u + v) * S30 - y


def rendre(pieces, n, marge, cadre=None):
    """(image des couleurs, masque plein, masque des traits) ; n : côté en points ; cadre : (échelle, x, y) imposés."""
    F = faces(pieces)
    pts = [proj(p) for f in F for p in f[0]]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    w, h = (n, n) if isinstance(n, int) else n
    if cadre is None:
        k = min((w - 2 * marge) / (x1 - x0), (h - 2 * marge) / (y1 - y0))
        ox, oy = w / 2 - (x0 + x1) / 2 * k, h / 2 - (y0 + y1) / 2 * k
    else:
        bx0, by0, bx1, by1 = cadre
        k = min((bx1 - bx0) / (x1 - x0), (by1 - by0) / (y1 - y0))
        ox, oy = (bx0 + bx1) / 2 - (x0 + x1) / 2 * k, (by0 + by1) / 2 - (y0 + y1) / 2 * k
    zb = np.full((h, w), -1e9)
    ids = np.full((h, w), -1, int)
    img = np.zeros((h, w, 3))
    cles = {}
    for poly, coul, cle in F:
        s = [(ox + proj(p)[0] * k, oy + proj(p)[1] * k) for p in poly]
        z = [p[0] + p[1] + p[2] for p in poly]
        i = cles.setdefault(cle, len(cles))
        for t in range(1, len(poly) - 1):
            (ax, ay), (bx, by), (cx, cy) = s[0], s[t], s[t + 1]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            X0, X1 = max(0, int(min(ax, bx, cx)) - 1), min(w - 1, int(max(ax, bx, cx)) + 1)
            Y0, Y1 = max(0, int(min(ay, by, cy)) - 1), min(h - 1, int(max(ay, by, cy)) + 1)
            X, Y = np.meshgrid(np.arange(X0, X1 + 1) + 0.5, np.arange(Y0, Y1 + 1) + 0.5)
            l1 = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / den
            l2 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / den
            l3 = 1 - l1 - l2
            e = -1e-6
            zz = l1 * z[0] + l2 * z[t] + l3 * z[t + 1]
            zone = (slice(Y0, Y1 + 1), slice(X0, X1 + 1))
            ok = (l1 >= e) & (l2 >= e) & (l3 >= e) & (zz > zb[zone] + 1e-4)
            zb[zone] = np.where(ok, zz, zb[zone])
            ids[zone] = np.where(ok, i, ids[zone])
            img[zone] = np.where(ok[..., None], coul, img[zone])
    plein = ids >= 0
    trait = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = np.roll(ids, (-dy, -dx), (0, 1))
        b = np.roll(zb, (-dy, -dx), (0, 1))
        trait |= (a != ids) | (plein & (a >= 0) & (np.abs(b - zb) > 14 / k * 1.0 + 2.2))
    trait[:, 0] = trait[:, -1] = trait[0] = trait[-1] = False
    return img, plein, trait


def epaissir(m, r):
    im = Image.fromarray((m * 255).astype("uint8"))
    return np.asarray(im.filter(ImageFilter.MaxFilter(2 * r + 1))) > 127


def icone(pieces):
    n = TAILLE * SS
    img, plein, trait = rendre(pieces, n, 9 * SS)
    gros = epaissir(trait, SS - 1)
    a = np.where(gros[..., None], np.array(TRAIT), img)
    alpha = np.where(plein | gros, 255, 0)
    im = Image.fromarray(np.dstack([a, alpha]).astype("uint8"), "RGBA")
    ombre = Image.fromarray(np.dstack([np.zeros((n, n, 3)), np.where(plein, 120, 0)]).astype("uint8"), "RGBA")
    ombre = ombre.transform(ombre.size, Image.AFFINE, (1, 0, -3 * SS, 0, 1, -4 * SS)).filter(ImageFilter.GaussianBlur(4 * SS))
    ombre.alpha_composite(im)
    return ombre.resize((TAILLE, TAILLE), Image.LANCZOS)


def schema(pieces):
    """Arêtes visibles au trait clair, à la même place que les autres schémas, avec leur barre d'échelle."""
    ref = Image.open(SCHEMAS / "ramp.png").convert("RGBA")
    k = 4
    _, _, trait = rendre(pieces, (ref.width * k, ref.height * k), 0, (24 * k, 24 * k, 152 * k, 152 * k))
    m = epaissir(trait, 3)
    im = Image.fromarray(np.dstack([np.full(m.shape, 236), np.full(m.shape, 246), np.full(m.shape, 255), m * 240]).astype("uint8"), "RGBA")
    im = im.resize(ref.size, Image.LANCZOS)
    out = Image.new("RGBA", ref.size, (0, 0, 0, 0))
    out.paste(ref.crop((0, 160, ref.width, ref.height)), (0, 160))
    out.alpha_composite(im)
    return out


def tourner_icone():
    """Flèche ronde de la roue du marteau (textures/gui/tourner.png) : « Tourner » une pièce posée."""
    n = TAILLE * SS
    c, r, e = n / 2, n * 0.315, n * 0.052
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    for k in range(0, 2801):                       # arc de 280°, bouts ronds
        a = math.radians(-60 + k / 10)
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        d.ellipse((x - e, y - e, x + e, y + e), fill=255)
    a = math.radians(-60)                          # pointe au départ de l'arc, dans le sens inverse
    px, py = c + r * math.cos(a), c + r * math.sin(a)
    tx, ty = math.sin(a), -math.cos(a)             # tangente vers l'avant
    q = n * 0.15
    d.polygon([(px + tx * q * 1.15, py + ty * q * 1.15), (px + math.cos(a) * q, py + math.sin(a) * q),
               (px - math.cos(a) * q, py - math.sin(a) * q)], fill=255)
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    bord = m.filter(ImageFilter.MaxFilter(2 * SS + 1)).filter(ImageFilter.GaussianBlur(SS))
    im.paste(Image.new("RGBA", (n, n), (*TRAIT, 200)), (0, 0), bord)
    im.paste(Image.new("RGBA", (n, n), (227, 230, 235, 255)), (0, 0), m)
    return im.resize((TAILLE, TAILLE), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pieces", nargs="*")
    ap.add_argument("--apercu", type=Path)
    a = ap.parse_args()
    noms = a.pieces or list(PIECES)
    vus = []
    if "tourner" in noms or not a.pieces:
        i = tourner_icone()
        if a.apercu:
            a.apercu.mkdir(parents=True, exist_ok=True)
        i.save((a.apercu or TEX / "gui") / "tourner.png")
        vus.append(("tourner", i))
        noms = [n for n in noms if n != "tourner"]
    for n in noms:
        i, s = icone(PIECES[n]), None
        if a.apercu:
            a.apercu.mkdir(parents=True, exist_ok=True)
            i.save(a.apercu / (n + ".png"))
        else:
            i.save(ICONES / (n + ".png"))
            if not (SCHEMAS / (n + ".png")).exists():      # les schémas déjà dessinés restent
                s = schema(PIECES[n])
                s.save(SCHEMAS / (n + ".png"))
        vus.append((n, i))
        print("écrit :", n, "+ schéma" if s else "")
    if a.apercu:
        p = Image.new("RGB", (6 * 140, ((len(vus) + 5) // 6) * 156), (24, 27, 33))
        d = ImageDraw.Draw(p)
        for k, (n, i) in enumerate(vus):
            x, y = (k % 6) * 140 + 6, (k // 6) * 156
            p.paste(i, (x, y + 18), i)
            d.text((x, y + 3), n, fill=(255, 255, 0))
        p.save(a.apercu / "planche.png")


if __name__ == "__main__":
    main()
