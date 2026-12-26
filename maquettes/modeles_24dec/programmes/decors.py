"""Décors de la carte (heraliz_decors), 24/12 : bien plus légers et cuits dans l'atelier. Repère : pixels du modèle (0..16), y en haut."""
import math

import numpy as np

from aides import alea, noir
from base import mat
from facettes import ObjetF


# =============================================================================================== lampe suspendue
TAILLES = {"petit": (1.8, 10.5, 5.05, 7.5, 1.25, 5.8), "moyen": (2.2, 10.0, 7.05, 5.0, 1.6, 3.4), "grand": (2.6, 9.6, 9.45, 3.4, 1.95, 1.4)}      # r et y du haut, r et y du bas, rayon et bas de l'ampoule


def _tour(r, y, n, dec=0.5):
    return [(8 + r * math.cos(2 * math.pi * (i - dec) / n), y, 8 + r * math.sin(2 * math.pi * (i - dec) / n)) for i in range(n)]


def lampe_points(t):
    """{nom: (quatre points, lumineux)} : mêmes noms et même ordre pour les trois tailles (une seule texture)."""
    rh, yh, rb, yb, ra, ya = TAILLES[t]
    P = {}

    def bande(nom, r0, y0, r1, y1, n, lum=False, dedans=False):
        """Anneau de (r0, y0) en haut à (r1, y1) en bas, vu du dehors (ou du dedans)."""
        A, B = _tour(r0, y0, n), _tour(r1, y1, n)
        for i in range(n):
            j = (i + 1) % n
            q = [A[j], B[j], B[i], A[i]]                              # vu du dehors : l'angle monte vers la gauche
            P[f"{nom}_{i}"] = ([q[3], q[2], q[1], q[0]] if dedans else q, lum)
    h = yh - yb
    bande("abat_h", rh, yh, rh + (rb - rh) * 0.40, yh - h * 0.52, 10)
    bande("abat_b", rh + (rb - rh) * 0.40, yh - h * 0.52, rb, yb, 10)
    bande("email", 1.05, yh - 0.45, rb - 0.12, yb + 0.02, 10, True, True)
    q = 1.15
    P["fond"] = ([(8 - q, yh - 0.45, 8 + q), (8 - q, yh - 0.45, 8 - q), (8 + q, yh - 0.45, 8 - q), (8 + q, yh - 0.45, 8 + q)], True)
    bande("chapeau", 0.75, yh + 1.9, rh + 0.22, yh - 0.05, 8)
    bande("tige", 0.36, 15.4, 0.36, yh + 1.7, 4)
    bande("rosace", 2.2, 16.0, 0.62, 15.0, 6)
    H = 2.6 * ra
    bande("bulbe_h", ra * 0.42, ya + H, ra * 0.90, ya + H * 0.64, 6, True)
    bande("bulbe_m", ra * 0.90, ya + H * 0.64, ra * 0.94, ya + H * 0.28, 6, True)
    bande("bulbe_b", ra * 0.94, ya + H * 0.28, ra * 0.42, ya + H * 0.02, 6, True)
    b = _tour(ra * 0.48, ya + H * 0.02, 4)
    P["bulbe_f"] = ([b[0], b[1], b[2], b[3]], True)
    return P


def lampe():
    o = ObjetF("lampe_suspendue", (128, 128))
    pts = lampe_points("moyen")
    rh, yh, rb, yb, ra, ya = TAILLES["moyen"]
    h = yh - yb
    H = 2.6 * ra

    def tourne(A, prof, m, n=96, lisse=True):
        """Solide de révolution : prof = [(rayon, y)]."""
        p, f = [], []
        for r, y in prof:
            p += [(8 + r * math.cos(2 * math.pi * i / n), y, 8 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for j in range(len(prof) - 1):
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                f.append((a, b, b + n, a + n))
        return A.forme(p, f, m, "y", lisse=lisse)

    def courbe(a, b, c, n=14):
        """Bézier du profil (rayon, y)."""
        return [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in zip(a, b, c)) for t in [i / n for i in range(n + 1)]]

    def abat(A):
        m = mat(A, "email_vert", "email_peint", (0.008, 0.082, 0.043))
        tourne(A, courbe((rh, yh), (rh + 0.95, yh - h * 0.52), (rb - 0.25, yb + 0.35)) + [(rb - 0.05, yb + 0.22), (rb, yb + 0.05), (rb - 0.15, yb - 0.02)], m)
    o.D("abat_d", abat)

    def chapeau(A):
        fo = mat(A, "fonte", "acier", val=0.55, sat=0.25, teinte=(1.0, 0.95, 0.88), rouille=0.22, usure=1.0, usure_c=(0.62, 0.58, 0.50), crasse=0.75, grain=0.4)
        la = mat(A, "laiton", "laiton", usure=0.9, crasse=0.7)
        tourne(A, [(rh + 0.22, yh - 0.05), (rh + 0.22, yh + 0.40), (rh - 0.05, yh + 0.45)], la)
        for k in range(4):                                                                     # ailettes de refroidissement
            r, y = rh - 0.05 - k * 0.42, yh + 0.45 + k * 0.36
            tourne(A, [(r - 0.45, y), (r, y + 0.02), (r + 0.02, y + 0.17), (r - 0.40, y + 0.20)], fo, lisse=False)
        tourne(A, [(rh - 0.35, yh + 0.40), (0.70, yh + 1.95)], fo)
    o.D("chapeau_d", chapeau)

    def tige(A):
        c = mat(A, "gaine", "gomme", (0.026, 0.024, 0.023), (0.11, 0.10, 0.09), 0.6, 0.2)
        A.cylindre((8, yh + 1.6, 8), (8, 15.6, 8), 0.27, c, 20)
        for y in (yh + 2.0, 14.5):
            A.cylindre((8, y - 0.25, 8), (8, y + 0.25, 8), 0.40, mat(A, "laiton", "laiton", usure=0.9, crasse=0.7), 6, 0.04)
    o.D("tige_d", tige)
    o.D("rosace_d", lambda A: tourne(A, [(2.2, 16.0), (2.2, 15.8), (1.5, 15.45), (0.62, 15.0)], mat(A, "email_vert", "email_peint", (0.008, 0.082, 0.043))))
    o.D("email_d", lambda A: tourne(A, [(0.9, yh - 0.45), (rb - 0.12, yb + 0.02)], mat(A, "email_blanc", "email_eclaire", 8, 8, ya + H * 0.5, rb)))
    o.D("bulbe_d", lambda A: tourne(A, [(ra * 0.42, ya + H), (ra * 0.55, ya + H * 0.86), (ra * 0.90, ya + H * 0.62), (ra, ya + H * 0.42), (ra * 0.90, ya + H * 0.20), (ra * 0.55, ya + 0.12), (0.0, ya)],
                                mat(A, "verre_chaud", "verre_chaud", ya, ya + H)))
    par = {"abat": dict(avec=("abat_d",), sans=("tige_d", "email_d", "bulbe_d"), devant=1.2), "email": dict(avec=("email_d",), sans=("bulbe_d", "abat_d", "chapeau_d"), devant=1.0), "fond": dict(avec=("email_d", "chapeau_d"), sans=("bulbe_d",)),
           "chapeau": dict(avec=("chapeau_d", "abat_d"), sans=("tige_d", "email_d", "bulbe_d"), devant=0.7), "tige": dict(avec=("tige_d",), devant=0.6), "rosace": dict(avec=("rosace_d",), devant=1.0), "bulbe": dict(avec=("bulbe_d",), devant=1.0)}
    for n, (p, lum) in pts.items():
        k = dict(par[n.split("_")[0]])
        g, _, i = n.rpartition("_")
        i = int(i) if i.isdigit() else None
        demi = {"abat_h": 5, "abat_b": 5, "email": 5, "chapeau": 4, "tige": 2, "bulbe_h": 3, "bulbe_m": 3, "bulbe_b": 3, "rosace": 3}.get(g)
        if demi and i >= demi:                                                                 # la moitié d'en face reprend la même image
            k["pareil"] = f"{g}_{i - demi}"
        o.F(n, p, lumineux=lum, sol=False, **k)
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== garde-corps
PEINTURE = (0.060, 0.150, 0.140)                                      # bleu-vert passé


def garde_corps(teinte="bleu"):
    """Un côté (nord) : main courante ronde, lisse, lisse basse, demi-poteaux aux deux bords. Deux faces découpées, et l'épaisseur des barres."""
    o = ObjetF("garde_corps" if teinte == "bleu" else "garde_corps_sombre", (128, 128), 6.0)                        # six points par pixel de modèle : les bords des barres tombent juste

    def detail(A):
        p = mat(A, "peint", "peint_rouille", PEINTURE, 0.42, 2.6) if teinte == "bleu" else mat(A, "peint", "peint_rouille", (0.082, 0.080, 0.080), 0.74, 2.6, taille=2.2, usure=0.8)
        v = mat(A, "vis", "acier", val=1.0, sat=0.3, rouille=0.35, usure=1.0, crasse=0.6)
        A.cylindre((-3, 15.5, 0.5), (19, 15.5, 0.5), 0.50, p, 32)
        A.cylindre((-3, 12.4167, 0.5), (19, 12.4167, 0.5), 0.4167, p, 28)
        A.boite((-3, 5.0, 0.12), (19, 6.0, 0.88), p, 0.16, 4, "x")
        for x in (0.0, 16.0):
            A.boite((x - 0.667, 0.2, 0.06), (x + 0.667, 15.1, 0.94), p, 0.20, 5, "y")
            A.boite((x - 1.5, -0.1, 0.0), (x + 1.5, 0.5, 1.0), p, 0.09, 3, "x")
            for y, r in ((15.5, 0.50), (12.4167, 0.4167)):                                      # cordons de soudure
                for s in (-1, 1):
                    A.tube([(x + s * 0.72, y + r * math.sin(t), 0.5 + r * math.cos(t)) for t in [2 * math.pi * k / 24 for k in range(24)]], 0.10, v, 8, ferme=True)
            for e, f in ((0.06, "north"), (0.94, "south")):
                for s in (-1, 1):
                    A.tete((x + s * 0.34, 5.5, e), f, 0.19, v, 0.12, "six")
    o.D("gc", detail)
    a = dict(avec=("gc",), devant=0.8, sol=False, ciel=1.25)
    o.F("avant", [(16, 16, 0), (16, 0, 0), (0, 0, 0), (0, 16, 0)], ajour=True, **a)
    o.F("arriere", [(0, 16, 1), (0, 0, 1), (16, 0, 1), (16, 16, 1)], ajour=True, pareil="avant", **a)
    for n, y0, y1 in (("main", 15.0, 16.0), ("lisse", 12.0, 12.8333), ("basse", 5.0, 6.0)):
        o.F(f"{n}_h", [(0, y1, 0), (0, y1, 1), (16, y1, 1), (16, y1, 0)], **dict(a, **({"pareil": "main_h"} if n == "lisse" else {})))
        o.F(f"{n}_b", [(0, y0, 1), (0, y0, 0), (16, y0, 0), (16, y0, 1)], **dict(a, densite=0.6, **({"pareil": "main_b"} if n != "main" else {})))
    o.F("poteau", [(0.667, 15, 1), (0.667, 0, 1), (0.667, 0, 0), (0.667, 15, 0)], **dict(a, devant=1.0))
    o.reglage = {"accent": 0.45, "plancher": 0.45}
    return o


# =============================================================================================== grillages
MAILLE = 8 / 3                                                        # trois losanges par demi-branche droite, quatre par demi-diagonale


def grillage():
    """Planche commune des deux grillages : maille (4 losanges de large), rouleau de barbelés, poteaux du bas et du haut."""
    o = ObjetF("grillage", (256, 128))
    LZ = 4 * MAILLE

    def galva(A):
        return mat(A, "galva", "acier", val=1.55, sat=0.20, teinte=(0.92, 0.98, 1.05), rouille=0.30, usure=0.9, usure_c=(0.86, 0.90, 0.92), metal=0.25, rug=0.42, grain=0.3, relief=0.2, crasse=0.5)

    def maille_d(A):
        """Vrai grillage simple torsion : fils en zigzag qui se croisent, l'un devant, l'autre derrière."""
        m = galva(A)
        n = int(LZ / (MAILLE / 2)) + 4
        for i in range(-2, n):                                                                 # fils qui montent en zigzag sur la hauteur
            pts = []
            z0 = i * MAILLE / 2
            for k in range(-1, 14):
                y = k * MAILLE / 2
                z = z0 + (MAILLE / 2 if (k + i) % 2 else 0)
                pts.append((8 + (0.10 if (k + i) % 2 else -0.10), y, z))
            A.tube(pts, 0.185, m, 10, res=2)
        for y in (0.35, 15.65):                                                                # fils tendeurs
            A.cylindre((8.05, y, -2), (8.05, y, LZ + 2), 0.19, m, 10)
    o.D("maille_d", maille_d)
    o.F("maille", [(8, 16, LZ), (8, 0, LZ), (8, 0, 0), (8, 16, 0)], avec=("maille_d",), devant=1.0, ajour=True, sol=False)

    def barbele_d(A):
        """Rouleau de barbelés rasoir : spires larges, lames plates en étoile, fil porteur."""
        m = galva(A)
        cy, R = 20.1, 4.25
        pts = []
        n = 40
        for i in range(-3 * n, 7 * n + 1):
            t = 2 * math.pi * i / n
            pts.append((8 + R * 0.9 * math.sin(t), cy + R * math.cos(t), (t / (2 * math.pi)) * MAILLE * 1.0))
        A.tube(pts, 0.165, m, 8, res=1)
        for i in range(-3 * 9, 7 * 9 + 1):                                                     # lames
            t = 2 * math.pi * (i + 0.3) / 9
            c = (8 + R * 0.9 * math.sin(t), cy + R * math.cos(t), (t / (2 * math.pi)) * MAILLE)
            u, w = math.cos(t), math.sin(t)
            q = 0.62
            P = [(c[0], c[1] + q * u, c[2] + q * 0.55), (c[0], c[1] + 0.16 * w, c[2] + 0.12), (c[0], c[1] - q * u, c[2] + q * 0.5), (c[0], c[1] - 0.16 * w, c[2] - 0.12), (c[0], c[1] - q * 0.6 * u, c[2] - q * 0.7),
                 (c[0], c[1] + q * 0.6 * u, c[2] - q * 0.7)]
            P2 = [(x + 0.07, y, z) for x, y, z in P]
            A.forme(P + P2, [(0, 1, 2, 3, 4, 5)[::1], (6, 7, 8, 9, 10, 11)], m, "z")
        A.cylindre((8, 15.35, -2), (8, 15.35, LZ + 2), 0.24, m, 12)
        A.cylindre((8, 19.0, -2), (8, 19.0, LZ + 2), 0.13, m, 10)
    o.D("barbele_d", barbele_d)
    o.F("barbele", [(8, 25, LZ), (8, 15, LZ), (8, 15, 0), (8, 25, 0)], avec=("barbele_d",), devant=6.0, ajour=True, sol=False)

    def poteau(A, dx, haut):
        """Tube vert militaire écaillé, colliers, coiffe ; poteau du haut : bavolet et plus long."""
        p = mat(A, f"vert_{haut}", "peint_rouille", (0.062, 0.118, 0.045), 0.36, None if haut else 5.0, graine=3.0 if haut else 0.0)
        g = galva(A)
        h = 23.2 if haut else 16.6
        A.cylindre((dx, -0.6, 8), (dx, h, 8), 0.72, p, 32)
        ys = (2.6, 8.0, 13.4) if not haut else (2.6, 8.0, 13.6)
        for y in ys:                                                                           # colliers et boulons
            A.cylindre((dx, y - 0.30, 8), (dx, y + 0.30, 8), 0.755, g, 32, 0.05)
            for f in ("north", "south", "west", "east"):
                A.tete({"north": (dx, y, 7.26), "south": (dx, y, 8.74), "west": (dx - 0.74, y, 8), "east": (dx + 0.74, y, 8)}[f], f, 0.17, g, 0.05, "six")
        if haut:
            A.cylindre((dx, 23.0, 8), (dx, 23.6, 8), 0.745, g, 32, 0.12)
            A.cylindre((dx, 14.6, 8), (dx, 15.2, 8), 0.755, g, 32, 0.06)
    for n, dx, H in (("bas", 40.0, 16.0), ("haut", 60.0, 23.6)):
        o.D(f"poteau_{n}_d", lambda A, dx=dx, n=n: poteau(A, dx, n == "haut"))
        x0, x1, z0, z1 = dx - 0.75, dx + 0.75, 7.25, 8.75
        k = dict(avec=(f"poteau_{n}_d",), sol=False, densite=0.74 if n == "haut" else 1.0)
        o.F(f"poteau_{n}_a", [(x1, H, z0), (x1, 0, z0), (x0, 0, z0), (x0, H, z0)], **k)
        o.F(f"poteau_{n}_b", [(x1, H, z1), (x1, 0, z1), (x1, 0, z0), (x1, H, z0)], **k)
    o.F("coiffe", [(60 - 0.75, 23.6, 7.25), (60 - 0.75, 23.6, 8.75), (60 + 0.75, 23.6, 8.75), (60 + 0.75, 23.6, 7.25)], avec=("poteau_haut_d",), sol=False)
    o.reglage = {"accent": 0.35, "plancher": 0.55}
    return o


# =============================================================================================== gravats
# Une bibliothèque de morceaux reconnaissables (dalle ferraillée, pan de mur en briques enduit, bloc, parpaing, brique, poutre) et un sol de poussière ;
# chaque tas les pose de travers. Une seule planche pour les trois tailles.
PIECES_G = {"dalle": (3.3, 0.85, 2.5), "mur": (2.8, 2.35, 0.95), "bloc": (1.75, 1.40, 1.50), "parpaing": (2.0, 1.0, 1.0), "brique": (1.45, 0.50, 0.72), "brique2": (1.45, 0.50, 0.72), "poutre": (4.2, 0.68, 0.68)}   # demi-côtés
PAS_G = 22.0
TAS = {   # (pièce, x, y, z, rx, ry, rz, échelle)
    "petit": (1.0, [("dalle", 6.7, 1.45, 7.0, 9, 24, -13, 1.0), ("parpaing", 11.5, 1.05, 10.6, 3, -36, 6, 0.95), ("bloc", 12.0, 1.05, 4.7, 9, 18, -12, 0.80), ("brique", 4.2, 0.65, 12.4, 0, 62, 5, 1.0),
                     ("brique2", 8.4, 0.60, 13.0, 9, -18, 0, 1.0), ("brique", 7.7, 2.95, 5.9, -9, 74, -12, 1.0)]),
    "moyen": (3.2, [("mur", 7.0, 3.5, 6.2, -30, 22, 7, 1.0), ("dalle", 5.4, 2.0, 11.0, 17, -14, 9, 0.92), ("bloc", 11.2, 2.2, 8.3, 14, 40, -10, 1.0), ("parpaing", 12.2, 1.0, 12.4, 0, 21, -7, 0.95), ("bloc", 12.6, 1.0, 3.7, -8, 60, 9, 0.72),
                     ("brique", 8.6, 0.75, 13.9, 12, 15, 4, 1.0)]),
    "grand": (4.6, [("mur", 6.0, 5.1, 5.6, -24, 24, 9, 1.08), ("dalle", 10.6, 4.5, 7.4, 30, -34, 24, 1.05), ("bloc", 8.0, 2.5, 11.4, 18, 28, -9, 1.12), ("bloc", 3.6, 1.7, 10.4, -9, 66, 12, 0.92), ("parpaing", 12.9, 1.1, 12.2, 5, 30, -9, 0.95),
                     ("poutre", 9.2, 6.0, 8.6, 0, 48, 34, 0.92), ("brique2", 13.0, 0.75, 4.0, 5, 40, 7, 1.0)]),
}
FACES_G = {"haut": ((0, 1, 0), (0, 0, -1)), "bas": ((0, -1, 0), (0, 0, 1)), "n": ((0, 0, -1), (0, 1, 0)), "s": ((0, 0, 1), (0, 1, 0)), "o": ((-1, 0, 0), (0, 1, 0)), "e": ((1, 0, 0), (0, 1, 0))}


def _rotation(rx, ry, rz):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ X @ Z


def _face_boite(d, f):
    """Quatre coins (haut gauche, bas gauche, bas droite, haut droite vus du dehors) d'une boîte centrée de demi-côtés d."""
    n, h = (np.array(v, float) for v in FACES_G[f])
    r = np.cross(h, n)                                                 # vers la droite, vu du dehors
    d = np.array(d)
    c = n * d
    return [tuple(c + (h * q + r * p) * d) for p, q in ((-1, 1), (-1, -1), (1, -1), (1, 1))]


def gravats():
    o = ObjetF("gravats", (192, 128))
    r = alea("gravats", "bibliotheque")

    def beton_c(A, k=0):
        te = ((1.0, 0.93, 0.81), (1.0, 0.90, 0.76), (0.94, 0.95, 0.90))[k]
        return mat(A, f"beton{k}", "beton", teinte=te, val=2.75, photo=("Concrete044D", "Concrete042A", "Concrete030")[k], echelle=11.0, mousse=0.45, crasse=0.7, arete=1.30, sat=1.1)

    def casse(A):
        """Tranche cassée : agrégats clairs dans le ciment."""
        return mat(A, "casse", "beton_casse")

    def brique_m(A, k):
        return mat(A, f"bq{k}", "beton", teinte=((1.0, 0.40, 0.20), (0.92, 0.34, 0.17), (1.0, 0.50, 0.28))[k], val=(2.3, 1.9, 2.6)[k], photo="Concrete044D", echelle=9.0, sat=1.0, crasse=0.65, mousse=0.0, arete=1.35)

    def fer(A):
        return mat(A, "fer_b", "acier", val=0.85, sat=1.0, teinte=(1.0, 0.74, 0.52), rouille=0.9, usure=0.4, crasse=0.6)
    X = {n: i * PAS_G for i, n in enumerate(PIECES_G)}

    def abime(A, a, b, m, biseau=0.28, force=0.30, seg=3):
        return A.boite(a, b, m, biseau, seg, "x", bosse=[(1.7, force), (0.6, force * 0.45), (0.25, force * 0.2)])

    def dalle(A):
        x, (a, h, b) = X["dalle"], PIECES_G["dalle"]
        abime(A, (x - a + 0.04, -h + 0.04, -b + 0.04), (x + a - 0.04, h - 0.06, b - 0.04), beton_c(A), 0.20, 0.16)
        for s in (-1, 1):                                                                      # tranches cassées
            abime(A, (x + s * a - 0.16, -h + 0.12, -b + 0.2), (x + s * a + 0.03, h - 0.14, b - 0.2), casse(A), 0.12, 0.22)
            abime(A, (x - a + 0.2, -h + 0.12, s * b - 0.16), (x + a - 0.2, h - 0.14, s * b + 0.03), casse(A), 0.12, 0.22)
            for z in (-1.6, -0.5, 0.6, 1.7):
                A.cylindre((x + s * (a - 0.3), 0.0, z), (x + s * (a + 0.12), r.uniform(-0.1, 0.1), z), 0.16, fer(A), 12)
        for _ in range(3):                                                                     # éclats sur le dessus : ferraille à nu
            px, pz = r.uniform(-2.2, 2.2), r.uniform(-1.5, 1.5)
            abime(A, (x + px - 0.75, h - 0.22, pz - 0.5), (x + px + 0.75, h - 0.03, pz + 0.5), casse(A), 0.10, 0.12)
            A.cylindre((x + px - 0.8, h - 0.04, pz), (x + px + 0.8, h - 0.04, pz + 0.05), 0.10, fer(A), 10)

    def mur(A):
        x, (a, h, b) = X["mur"], PIECES_G["mur"]
        A.boite((x - a + 0.22, -h + 0.18, -b + 0.16), (x + a - 0.22, h - 0.18, b - 0.22), beton_c(A, 2), 0.05, 2)
        H = 2 * h / 6
        for j in range(6):
            y = -h + j * H
            x1 = x - a - (0.0 if j % 2 else 0.95)
            while x1 < x + a - 0.1:
                p, q = max(x1, x - a) + 0.05, min(x1 + 1.86, x + a) - 0.05
                x1 += 1.90
                if q - p < 0.3 or (j == 5 and r.random() < 0.40):
                    continue
                k = r.randrange(3)
                abime(A, (p, y + 0.055, -b + r.uniform(0, 0.12)), (q, y + H - 0.055, b - 0.14), brique_m(A, k), 0.08, 0.07)
        en = mat(A, "enduit_o", "beton", teinte=(1.0, 0.70, 0.31), val=3.1, photo="Concrete030", echelle=11.0, sat=0.9, crasse=0.6, mousse=0.0, arete=1.25, cassure=(0.44, 0.38, 0.29))
        bord = [(-2.72, -2.25), (1.1, -2.25), (1.5, -1.5), (1.05, -0.9), (1.75, -0.35), (1.35, 0.5), (0.5, 0.7), (0.25, 1.35), (-0.6, 1.2), (-1.3, 1.75), (-2.1, 1.5), (-2.72, 2.0)]
        q = A.profil([(x + u, v) for u, v in bord], "z", b - 0.16, 0.17, en, biseau=0.05)
        A.bosses(q, [(1.5, 0.05)], niveaux=2)

    def bloc(A):
        x, (a, h, b) = X["bloc"], PIECES_G["bloc"]
        abime(A, (x - a + 0.05, -h + 0.05, -b + 0.05), (x + a - 0.05, h - 0.05, b - 0.05), beton_c(A, 1), 0.36, 0.34, 4)
        abime(A, (x - a + 0.02, -h + 0.5, -b + 0.4), (x - a + 0.5, h - 0.35, b - 0.3), casse(A), 0.2, 0.25)
        abime(A, (x - 0.4, -h + 0.3, b - 0.5), (x + a - 0.3, h - 0.5, b - 0.02), casse(A), 0.2, 0.25)

    def parpaing(A):
        x, (a, h, b) = X["parpaing"], PIECES_G["parpaing"]
        m = beton_c(A, 2)
        for p, q in (((x - a, -h, -b), (x + a, h, -b + 0.38)), ((x - a, -h, b - 0.38), (x + a, h, b)), ((x - a, -h, -b), (x - a + 0.38, h, b)), ((x + a - 0.38, -h, -b), (x + a, h, b)), ((x - 0.19, -h, -b), (x + 0.19, h, b))):
            abime(A, [v + 0.03 for v in p], [v - 0.03 for v in q], m, 0.08, 0.05)
        A.boite((x - a + 0.3, -h + 0.05, -b + 0.3), (x + a - 0.3, -h + 0.3, b - 0.3), noir(A), 0)

    def brique(n, k):
        def f(A):
            x, (a, h, b) = X[n], PIECES_G[n]
            abime(A, (x - a + 0.02, -h + 0.02, -b + 0.02), (x + a - 0.02, h - 0.02, b - 0.02), brique_m(A, k), 0.12, 0.10)
            if k == 2:                                                                         # reste de mortier
                abime(A, (x - 0.9, h - 0.14, -0.5), (x + 0.7, h + 0.02, 0.4), beton_c(A, 2), 0.06, 0.10)
        return f

    def poutre(A):
        x, (a, h, b) = X["poutre"], PIECES_G["poutre"]
        w = mat(A, "poutre_m", "bois_brut", val=1.25, sat=1.0, teinte=(1.0, 0.80, 0.55), photo="Wood049", echelle=11.0, usure=0.8, crasse=0.7)
        A.boite((x - a + 0.05, -h + 0.02, -b + 0.02), (x + a - 0.05, h - 0.02, b - 0.02), w, 0.12, 3, "x", bosse=[(2.0, 0.08), (0.5, 0.03)])
        for s in (-1, 1):
            for k in range(5):
                A.boite((x + s * a - 0.3, -h + 0.08 + k * 0.25, -b + 0.05), (x + s * (a - r.uniform(0.0, 0.25)) + 0.02, -h + 0.28 + k * 0.25, b - 0.05), w, 0.05, 2, "x")
        for px in (-2.6, 0.4, 2.9):
            A.tete((x + px, h - 0.02, 0.1), "up", 0.17, fer(A), 0.06)
            A.tete((x + px + 0.5, 0.05, b - 0.02), "south", 0.17, fer(A), 0.06)
    for n, f in (("dalle", dalle), ("mur", mur), ("bloc", bloc), ("parpaing", parpaing), ("brique", brique("brique", 0)), ("brique2", brique("brique2", 2)), ("poutre", poutre)):
        o.D("g_" + n, f)
        c = np.array((X[n], 0, 0))
        for g in FACES_G:
            k = dict(avec=("g_" + n,), devant=0.45, sol=False, ciel=1.15)
            if g == "bas" or (n == "poutre" and g == "e"):
                k["pareil"] = f"{n}_{'haut' if g == 'bas' else 'o'}"
            o.F(f"{n}_{g}", [tuple(np.array(p) + c) for p in _face_boite(PIECES_G[n], g)], **k)

    # sol : poussière, miettes, éclats de brique ; bord déchiqueté, presque jusqu'au bord du bloc
    x0 = 7 * PAS_G

    def poussiere(A):
        n = 108
        p, f = [], []
        g = lambda u, v: 0.42 * math.sin(1.9 * u + 0.4) * math.cos(1.6 * v + 1.1) + 0.30 * math.sin(3.7 * v + 0.8 * u) + 0.22 * math.sin(5.1 * u - 2.3 * v)
        # la nappe déborde de tous les côtés de la photo (deux blocs voisins se touchent) ; seules quelques encoches peu profondes cassent le trait droit
        ent = lambda s: max(0.0, 2.4 * (0.5 + 0.5 * math.sin(1.31 * s + 0.7) * math.cos(0.53 * s + 1.9) + 0.22 * math.sin(3.9 * s)) - 2.03)
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = -1 + 18 * i / n, -1 + 18 * j / n
                p.append((x0 + u, 0.42 + 0.14 * g(u, v), v))
        for i in range(n):
            for j in range(n):
                u, v = -1 + 18 * (i + 0.5) / n, -1 + 18 * (j + 0.5) / n
                if u < ent(v) or 16 - u < ent(v + 40) or v < ent(u + 80) or 16 - v < ent(u + 120):
                    continue
                f.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))
        q = A.forme(p, f, mat(A, "gravois", "gravois", (0.56, 0.475, 0.355), (0.34, 0.265, 0.180), (0.50, 0.20, 0.095)), "x", lisse=True)
        A.bosses(q, [(0.9, 0.16), (0.35, 0.08)], niveaux=1)
        for i in range(190):
            s = r.uniform(0.16, 0.55) if i > 26 else r.uniform(0.6, 1.0)
            u, v = r.uniform(-0.4, 16.4), r.uniform(-0.4, 16.4)
            k = r.random()
            m = beton_c(A, r.randrange(3)) if k < 0.58 else (brique_m(A, r.randrange(3)) if k < 0.88 else mat(A, "enduit_o", "beton", teinte=(1.0, 0.70, 0.31), val=3.1, photo="Concrete030", echelle=11.0))
            A.boite((x0 + u - s, 0.30 - s * 0.45, v - s * r.uniform(0.6, 1)), (x0 + u + s * r.uniform(0.6, 1), 0.55 + s * 0.55, v + s * 0.9), m, 0.10, 2, tourne=(r.uniform(-0.3, 0.3), r.uniform(0, 3.1), r.uniform(-0.3, 0.3)))
    o.D("poussiere", poussiere)
    o.F("sol", [(x0, 0.5, 0), (x0, 0.5, 16), (x0 + 16, 0.5, 16), (x0 + 16, 0.5, 0)], avec=("poussiere",), devant=3.0, ajour=True, densite=0.72)
    o.reglage = {"accent": 0.5, "plancher": 0.35}
    return o


def tas_points(t):
    """{nom: (points, image, lumineux)} du tas t : sol, petite butte, morceaux posés de travers (faces tournées vers le bas ou enterrées : ôtées)."""
    butte, pieces = TAS[t]
    P = {"sol": ([(0, 0.30, 0), (0, 0.30, 16), (16, 0.30, 16), (16, 0.30, 0)], "sol", False)}
    out = {"sol": P["sol"]}
    if butte > 1.5:
        S = (8.0, butte, 7.6)
        b = [(2.2, 0.32, 1.9), (2.0, 0.32, 14.0), (14.1, 0.32, 13.8), (13.9, 0.32, 2.3)]
        for i in range(4):
            out[f"butte{i}"] = ([S, b[i], b[(i + 1) % 4], S], None, False)
    for i, (n, x, y, z, rx, ry, rz, e) in enumerate(pieces):
        M = _rotation(rx, ry, rz) * e
        for g in FACES_G:
            p = np.array(_face_boite(PIECES_G[n], g)) @ M.T + (x, y, z)
            nn = np.cross(p[1] - p[0], p[2] - p[1])
            nn = nn / np.linalg.norm(nn)
            if nn[1] < -0.42 or p[:, 1].max() < 0.32:
                continue
            out[f"p{i}_{g}"] = ([tuple(v) for v in p], f"{n}_{g}", False)
    return out
