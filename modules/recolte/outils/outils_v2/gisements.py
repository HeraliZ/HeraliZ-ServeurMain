#!/usr/bin/env python3
"""Les douze gisements de la carte (pierre, métal, métal rare ; quatre étapes) : de vrais blocs taillés par des plans, comme une roche qui se
fend, avec une texture calculée point par point depuis des photos de roche CC0 (strates, fissures, mousse, terre au pied, arêtes usées).
Chaque étape est LE MÊME rocher, avec plus de roche partie et des cassures fraîches. Mêmes tailles et mêmes boîtes qu'avant, moins de faces ;
une seule image (1024 x 1024) pour les quatre étapes d'une sorte : le jeu la lit une fois et dessine d'un coup tous les rochers de cette sorte.

usage : python modules/recolte/outils/outils_v2/gisements.py [pierre metal rare] [--vers DOSSIER] [--matieres DOSSIER]
Écrit directement dans le mod (une minute ; numpy, scipy, pillow ; photos CC0 : matieres.py, une fois). Une forme ne plaît pas : changer le
nombre de la sorte dans blocs_de (chaque nombre donne un autre rocher), ou ses blocs."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import HalfspaceIntersection

import matieres

MOD = Path(__file__).resolve().parents[2] / "src/client/resources/assets/heraliz_recolte"
# boîtes du jeu (Gisement.java) : largeur et hauteur de chaque étape
LARGEUR = {"pierre": (2.1, 1.75, 1.4, 1.05), "metal": (1.9, 1.6, 1.3, 0.95), "rare": (1.8, 1.45, 1.15, 0.9)}
HAUTEUR = {"pierre": (1.3, 1.0, 0.65, 0.45), "metal": (1.45, 1.05, 0.65, 0.35), "rare": (1.65, 1.2, 0.85, 0.6)}
AVANT = {"pierre": (102, 90, 72, 54), "metal": (102, 90, 72, 54), "rare": (246, 186, 120, 102)}
COTE = 1024            # image d'une sorte (carrée)
DENSITE = 130.0        # points par mètre : réglée pour remplir l'image (fabriquer)


PEAU, CASSURE, SOL = "peau", "cassure", "sol"


def N(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------------------------------------------------ formes

class Bloc:
    """Un bloc convexe : plans n·x <= d ; frais : cassure récente."""

    def __init__(self, centre, plans):
        self.c = np.asarray(centre, float)
        self.plans = [(N(n), float(d), f) for n, d, f in plans]

    def dedans(self, p, marge=0.0):
        r = np.ones(len(p), bool)
        for n, d, _ in self.plans:
            r &= p @ n <= d - marge
        return r

    def coupe(self, plans):
        """Le même bloc, taillé par ces plans (n, d, sorte) ; None s'il n'en reste presque rien."""
        b = Bloc(self.c, self.plans + list(plans))
        q = b.interieur()
        return None if q is None else b

    def interieur(self):
        """Centre de la plus grande boule dans le bloc (point de départ du calcul des sommets)."""
        from scipy.optimize import linprog
        A = np.array([[*n, 1.0] for n, _, _ in self.plans])
        r = linprog([0, 0, 0, -1], A_ub=A, b_ub=[d for _, d, _ in self.plans], bounds=[(None, None)] * 3 + [(0, None)])
        if r.status != 0 or r.x[3] < 0.045:
            return None
        return r.x[:3]

    def faces(self, souder=0.030):
        """[(sommets dans le sens direct vu de dehors, normale, sorte)] : bloc fermé, même après avoir réuni les sommets trop proches (les faces
        voisines partagent toujours leurs sommets : aucune fente)."""
        i = self.interieur()
        if i is None:
            return []
        v = HalfspaceIntersection(np.array([[*n, -d] for n, d, _ in self.plans]), i).intersections
        v = v[np.isfinite(v).all(1)]
        s = []
        for p in v:
            if not any(np.linalg.norm(p - q) < 1e-5 for q in s):
                s.append(p)
        s = np.array(s)
        # réunir de proche en proche
        chef = list(range(len(s)))

        def tete(k):
            while chef[k] != k:
                k = chef[k]
            return k
        for a in range(len(s)):
            for b in range(a):
                if np.linalg.norm(s[a] - s[b]) < souder:
                    chef[tete(a)] = tete(b)
        groupe = np.array([tete(k) for k in range(len(s))])
        lieu = {g: s[groupe == g].mean(0) for g in set(groupe)}
        out = []
        for n, d, f in self.plans:
            k = np.nonzero(np.abs(s @ n - d) < 1e-5)[0]
            if len(k) < 3:
                continue
            m = s[k].mean(0)
            u = N(np.cross(n, (0.3, 0.9, 0.2)))
            w = np.cross(n, u)
            k = k[np.argsort(np.arctan2((s[k] - m) @ w, (s[k] - m) @ u))]
            g = [groupe[x] for x in k]
            g = [x for y, x in enumerate(g) if x != g[y - 1]]
            if len(set(g)) < 3:
                continue
            q = np.array([lieu[x] for x in g])
            nn = sum(np.cross(q[y] - q[0], q[y + 1] - q[0]) for y in range(1, len(q) - 1))
            if np.linalg.norm(nn) > 1e-7:
                out.append((q, N(nn), f))
        return out


def rocher(rng, centre, rayons, nb, lacet=0.0, penche=0.0, bruit=0.13):
    """Bloc naturel qui sort de terre : nb plans autour du haut d'un ovale, écartés au hasard (facettes larges et inégales)."""
    c, r = np.asarray(centre, float), np.asarray(rayons, float)
    a, b = np.radians(lacet), np.radians(penche)
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rz = np.array([[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]])
    R = Ry @ Rz
    i = np.arange(nb) + 0.5
    phi, th = np.arccos(1 - 1.02 * i / nb), np.pi * (1 + 5 ** 0.5) * i + rng.uniform(0, 6)
    d = np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1) + rng.normal(size=(nb, 3)) * np.array([0.20, 0.15, 0.20])
    pl = []
    for n in d:
        n = N(n)
        s = np.linalg.norm(n * r) * (1 + rng.uniform(-bruit, bruit * 0.35))
        n = R @ n
        pl.append((n, n @ c + s, PEAU))
    pl.append((np.array([0, -1.0, 0]), 0.05, SOL))      # fermé 5 cm sous l'herbe
    return Bloc(c, pl)


def enveloppe(rng, L, H, tourne=0.0):
    """Ce qui reste à cette étape : un plan de dessus penché, des côtés inclinés."""
    t = np.radians(rng.uniform(7, 15))
    a = rng.uniform(0, 2 * np.pi)
    n = np.array([np.sin(t) * np.cos(a), np.cos(t), np.sin(t) * np.sin(a)])
    pl = [(n, 0.94 * H * np.cos(t) + 0.06 * np.sin(t), CASSURE)]
    m = 5
    for k in range(m):
        az = 2 * np.pi * (k + rng.uniform(-0.22, 0.22)) / m + tourne
        e = np.radians(rng.uniform(16, 38))
        n = np.array([np.cos(e) * np.cos(az), np.sin(e), np.cos(e) * np.sin(az)])
        pl.append((n, n @ np.array([L * 0.5 * rng.uniform(0.94, 1.05) * np.cos(az), 0.10, L * 0.5 * rng.uniform(0.94, 1.05) * np.sin(az)]), CASSURE if k in (0, 2) else PEAU))
    return pl


def cristal(base, d, longueur, rayon, rng):
    """Prisme à six pans et sa pointe : 9 faces. Rend [(4 sommets, normale)]."""
    d = N(d)
    u = N(np.cross(d, (0.37, 0.21, 0.9)))
    w = np.cross(d, u)
    a0 = rng.uniform(0, 1)
    pans = [rayon * (1 + rng.uniform(-0.16, 0.16)) * (np.cos(a0 + k * np.pi / 3) * u + np.sin(a0 + k * np.pi / 3) * w) for k in range(6)]
    bas = [base + p for p in pans]
    epaule = longueur * rng.uniform(0.66, 0.78)
    haut = [base + p * 0.94 + d * (epaule + rng.uniform(-0.03, 0.03) * longueur) for p in pans]
    pointe = base + d * longueur + (u * rng.uniform(-0.3, 0.3) + w * rng.uniform(-0.3, 0.3)) * rayon
    f = []
    for k in range(6):
        j = (k + 1) % 6
        q = np.array([bas[k], bas[j], haut[j], haut[k]])
        n = N(np.cross(q[1] - q[0], q[3] - q[0]))
        if n @ (q.mean(0) - (base + d * epaule / 2)) < 0:
            q, n = q[::-1], -n
        f.append((q, np.tile(n, (4, 1))))
    for k in (0, 2, 4):
        q = np.array([pointe, haut[k], haut[(k + 1) % 6], haut[(k + 2) % 6]])
        n1, n2 = N(np.cross(q[1] - q[0], q[2] - q[0])), N(np.cross(q[2] - q[0], q[3] - q[0]))
        if n1 @ d < 0:
            q = q[[0, 3, 2, 1]]
            n1, n2 = N(np.cross(q[1] - q[0], q[2] - q[0])), N(np.cross(q[2] - q[0], q[3] - q[0]))
        f.append((q, np.array([N(n1 + n2), n1, N(n1 + n2), n2])))
    return f


# ------------------------------------------------------------------------------------------------------------ matières

class Photo:
    """Une matière CC0 réduite à la finesse du jeu : couleur, relief, creux."""

    def __init__(self, dossier, nom, metres):
        d = Path(dossier) / nom
        self.k = max(32, int(round(metres * DENSITE)))
        lit = lambda s, m: np.asarray(Image.open(next(d.glob("*_%s.jpg" % s))).convert(m).resize((self.k, self.k), Image.BOX), np.float32) / 255
        self.coul, self.nor, self.creux = lit("Color", "RGB"), lit("NormalGL", "RGB") * 2 - 1, lit("Displacement", "L")
        self.creux = (self.creux - self.creux.mean()) / (self.creux.std() + 1e-6)

    def lire(self, u, v):
        """u, v en mètres (v vers le haut) ; au point le plus proche mêlé à ses voisins."""
        x, y = np.mod(u * DENSITE, self.k), np.mod(-v * DENSITE, self.k)
        g = lambda im: map_coordinates(im, [y, x], order=1, mode="grid-wrap")
        c = np.stack([g(self.coul[..., i]) for i in range(3)], -1)
        return c, g(self.nor[..., 0]), g(self.nor[..., 1]), g(self.creux)


def _hache(i, j, k, g):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + g * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / 0xFFFFFF


def bruit(p, f, g=0, oct=4):
    """Bruit doux (-1 à 1) dans l'espace : le même des deux côtés d'une arête."""
    s, a, t = 0, 1.0, 0
    for o in range(oct):
        q = p * f * 2 ** o + 31.7 * (o + g)
        i = np.floor(q).astype(np.int64)
        w = q - i
        w = w * w * (3 - 2 * w)
        r = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    r = r + _hache(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, g + o) * (w[..., 0] if dx else 1 - w[..., 0]) * (w[..., 1] if dy else 1 - w[..., 1]) * (w[..., 2] if dz else 1 - w[..., 2])
        s, t, a = s + a * (r * 2 - 1), t + a, a * 0.5
    return s / t * 1.6


def marche(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mele(a, b, m):
    return a + (b - a) * m[..., None]


# ------------------------------------------------------------------------------------------------------------ assemblage

class Face:
    __slots__ = ("p", "n", "poly", "sorte", "bloc", "origine", "u", "v", "w", "h", "x", "y", "normales", "etendue")


def polygone(q, n, sorte, bloc, strate):
    """Face à peindre : repère de la texture calé sur les strates (elles tournent autour du rocher sans se couper)."""
    f = Face()
    f.poly, f.n, f.sorte, f.bloc, f.normales = q, n, sorte, bloc, None
    v = strate - (strate @ n) * n
    if np.linalg.norm(v) < 0.45:
        v = np.array([0, 0, -1.0]) - n * -n[2]
    f.v = N(v)
    f.u = np.cross(f.v, n)
    a, b = q @ f.u, q @ f.v
    f.origine = (a.min(), b.min())
    f.etendue = (a.max() - a.min(), b.max() - b.min())
    return f


def mesurer(faces):
    for f in faces:
        f.w, f.h = int(np.ceil(f.etendue[0] * DENSITE)) + 5, int(np.ceil(f.etendue[1] * DENSITE)) + 5


def ranger(ilots, L, H):
    """Place tous les îlots dans L x H (rectangles libres, là où il reste le moins de vide) ; faux si ça ne tient pas."""
    libres = [(0, 0, L, H)]
    for f in sorted(ilots, key=lambda f: -max(f.w, f.h) * 1000 - min(f.w, f.h)):
        m = None
        for (x, y, w, h) in libres:
            if f.w <= w and f.h <= h:
                s = (min(w - f.w, h - f.h), max(w - f.w, h - f.h))
                if m is None or s < m[0]:
                    m = (s, x, y)
        if m is None:
            return False
        f.x, f.y = m[1], m[2]
        n = []
        for (x, y, w, h) in libres:
            if f.x >= x + w or f.x + f.w <= x or f.y >= y + h or f.y + f.h <= y:
                n.append((x, y, w, h))
                continue
            if f.x > x:
                n.append((x, y, f.x - x, h))
            if f.x + f.w < x + w:
                n.append((f.x + f.w, y, x + w - f.x - f.w, h))
            if f.y > y:
                n.append((x, y, w, f.y - y))
            if f.y + f.h < y + h:
                n.append((x, f.y + f.h, w, y + h - f.y - f.h))
        n = [q for q in n if q[2] >= 6 and q[3] >= 6]
        libres = [q for i, q in enumerate(n) if not any(j != i and q[0] >= o[0] and q[1] >= o[1] and q[0] + q[2] <= o[0] + o[2] and q[1] + q[3] <= o[1] + o[3] and (q != o or j < i) for j, o in enumerate(n))]
    return True


def points(f):
    """Points de l'espace au centre de chaque point de l'îlot (débord de 2 points compris)."""
    i, j = np.meshgrid(np.arange(f.w), np.arange(f.h))
    a = f.origine[0] + (i - 2 + 0.5) / DENSITE
    b = f.origine[1] + (f.h - 3 - j + 0.5) / DENSITE
    c = f.poly.mean(0) @ f.n
    return a[..., None] * f.u + b[..., None] * f.v + c * f.n, a, b


def uv(f, L, H):
    a, b = f.poly @ f.u, f.poly @ f.v
    x = f.x + 2 + (a - f.origine[0]) * DENSITE
    y = f.y + f.h - 2 - (b - f.origine[1]) * DENSITE
    return np.stack([x / L, y / H], 1)


def bord(f, p):
    """Distance (m) au bord le plus proche de la facette."""
    q = f.poly
    d = np.full(p.shape[:-1], 9.0)
    for k in range(len(q)):
        e = q[(k + 1) % len(q)] - q[k]
        l = np.linalg.norm(e)
        if l > 1e-6:
            d = np.minimum(d, (p - q[k]) @ np.cross(f.n, e / l))
    return d


RAYONS = None


def ombre(f, p, blocs):
    """Part de ciel vue (0 à 1) : autres blocs et sol ; calculée tous les 6 cm puis lissée."""
    global RAYONS
    if RAYONS is None:
        i = np.arange(56) + 0.5
        z = np.sqrt(1 - i / 56)
        t = np.pi * (1 + 5 ** 0.5) * i
        RAYONS = np.stack([np.cos(t) * np.sqrt(1 - z * z), np.sin(t) * np.sqrt(1 - z * z), z], 1)
    pas = max(1, int(0.06 * DENSITE))
    jj, ii = np.arange(0, f.h + pas, pas), np.arange(0, f.w + pas, pas)
    g = p[np.minimum(jj, f.h - 1)][:, np.minimum(ii, f.w - 1)].reshape(-1, 3) + f.n * 0.012
    dirs = RAYONS @ np.stack([f.u, f.v, f.n])
    vu = np.ones((len(g), len(dirs)))
    t_sol = np.where(dirs[:, 1] < -1e-3, -g[:, 1:2] / np.minimum(dirs[:, 1], -1e-3), 9.0)
    vu = np.where((dirs[:, 1] < -1e-3) & (t_sol > 0) & (t_sol < 2.5), 0.38, vu)
    for b in blocs:
        t0, t1 = np.full((len(g), len(dirs)), 1e-4), np.full((len(g), len(dirs)), 1.6)
        for n, d, _ in b.plans:
            nd, reste = dirs @ n, d - g @ n
            r = reste[:, None] / np.where(np.abs(nd) < 1e-6, 1e-6, nd)[None]
            t1 = np.where(nd > 0, np.minimum(t1, r), t1)
            t0 = np.where(nd < 0, np.maximum(t0, r), t0)
        vu = np.where((t0 < t1) & (t1 > 0.012), np.minimum(vu, 0.10), vu)
    a = vu.mean(1).reshape(len(jj), len(ii))
    y, x = np.mgrid[0:f.h, 0:f.w] / pas
    return np.clip(map_coordinates(a, [y, x], order=1, mode="nearest"), 0, 1)


class Peintre:
    def __init__(self, matieres):
        self.strates, self.gneiss = Photo(matieres, "Rock022", 1.45), Photo(matieres, "Rock050", 1.25)
        self.rouille = Photo(matieres, "Rust009", 0.9)

    def roche(self, f, p, a, b, g, frais):
        """Couleur de roche (0..1), creux, d'après l'orientation de la facette."""
        k = marche(0.55, 0.9, np.full(p.shape[:-1], abs(f.n @ self.strate)))
        du = 0.37 * (abs(hash((round(float(f.n[0]), 2), g))) % 97)
        c1, x1, y1, h1 = self.strates.lire(a + du + 0.03 * bruit(p, 3.0, g + 5, 2), p @ self.strate + 0.05 * bruit(p, 1.6, g + 3, 2))
        c2, x2, y2, h2 = self.gneiss.lire(a + du, b)
        c, h = mele(c1, c2, k), h1 + (h2 - h1) * k
        nx, ny = x1 + (x2 - x1) * k, y1 + (y2 - y1) * k
        relief = 1 + 0.62 * (ny * 0.86 - nx * 0.42) + 0.11 * np.clip(h, -2, 1.5)
        gris = c.mean(-1, keepdims=True)
        c = gris + (c - gris) * 1.15
        c = c / np.maximum(c.mean((0, 1)), 1e-3)          # teinte propre à chaque sorte, posée ensuite
        return c * relief[..., None], h

    def peindre(self, f, sorte, blocs, g):
        p, a, b = points(f)
        ao = ombre(f, p, blocs)
        e = bord(f, p)
        frais = f.sorte == CASSURE
        c, h = self.roche(f, p, a, b, g, frais)
        gros, moyen, fin = bruit(p, 1.3, g + 11), bruit(p, 4.5, g + 17), bruit(p, 17.0, g + 23, 3)
        base = {"pierre": (0.452, 0.432, 0.402), "metal": (0.300, 0.282, 0.268), "rare": (0.235, 0.268, 0.320)}[sorte]
        clair = {"pierre": (0.498, 0.480, 0.450), "metal": (0.372, 0.354, 0.340), "rare": (0.290, 0.328, 0.385)}[sorte]
        teinte = np.array(clair if frais else base)
        c = c * teinte * (1 + 0.10 * gros + 0.05 * moyen)[..., None]
        if frais:
            # cassure : éclats en escalier, roche propre, contraste plus doux
            c = c * (1 + 0.10 * np.sign(moyen) * marche(0.02, 0.25, np.abs(moyen)))[..., None]
        else:
            # patine : lichen gris clair par taches
            li = marche(0.42, 0.60, bruit(p, 5.5, g + 31, 3)) * marche(-0.2, 0.5, gros) * (0.55 if sorte == "pierre" else 0.25)
            c = mele(c, np.array([0.66, 0.67, 0.58]) * (1 + 0.18 * fin)[..., None], li * 0.55)
        if sorte == "metal":
            c = self.fer(c, p, a, b, g, frais, fin, h)
        elif sorte == "rare":
            c = self.titane(c, p, g, frais, fin)
        # arêtes usées : ébréchées, plus claires
        us = marche(0.030, 0.0, e + 0.014 * moyen + 0.010 * fin) * (0.85 if not frais else 0.55)
        c = mele(c, np.array(clair) * 1.16 * (1 + 0.10 * fin)[..., None], us * 0.52)
        # terre au pied, projetée par la pluie, puis brins d'herbe tout en bas
        y = p[..., 1]
        grain = bruit(p, 38.0, g + 91, 2)
        te = marche(0.30, 0.03, y + 0.11 * moyen + 0.05 * fin) * 0.86
        c = mele(c, np.array([0.205, 0.165, 0.110]) * (1 + 0.30 * grain)[..., None], te)
        c = mele(c, np.array([0.180, 0.240, 0.085]) * (1 + 0.35 * grain)[..., None], marche(0.075, 0.02, y + 0.035 * fin) * 0.75)
        if not frais:
            # mousse par coussins nets : sur ce qui regarde le ciel, et dans les creux à l'ombre
            m = f.n[1] * 1.05 + 0.60 * bruit(p, 2.3, g + 51) + 0.30 * bruit(p, 13.0, g + 53, 3) - 0.10 * np.clip(h, -1, 1)
            m = np.maximum(m - {"pierre": 0.74, "metal": 1.12, "rare": 1.20}[sorte], 0.50 - 1.45 * ao + 0.45 * bruit(p, 6.0, g + 57, 3) - y * 0.5)
            m = marche(0.0, 0.10, m)
            bosse = bruit(p + np.array([0.010, 0.016, -0.006]), 26.0, g + 59, 2) - bruit(p, 26.0, g + 59, 2)
            v = mele(np.array([0.150, 0.180, 0.078]) * np.ones(c.shape), np.array([0.272, 0.312, 0.142]) * np.ones(c.shape), marche(-0.9, 0.9, 0.6 * grain + 0.7 * bruit(p, 9.0, g + 61, 2)))
            c = mele(c, v * (1 + 1.1 * np.clip(0.62 * bosse, -0.30, 0.30))[..., None], m * 0.94)
        c = c * (0.40 + 0.72 * ao)[..., None]
        return np.clip(c, 0, 1)

    def nappe(self, p, sens, ecart, g, epais):
        """Filon : distance (m) à des nappes à peu près parallèles qui traversent la roche, et épaisseur du filon à cet endroit (il se pince)."""
        s = p @ N(sens) / ecart + 0.42 * bruit(p, 0.9, g, 2) + 0.10 * bruit(p, 4.0, g + 3, 2)
        d = np.abs(s - np.floor(s) - 0.5) * ecart
        return d, epais * np.clip(0.55 + 1.1 * bruit(p, 1.7, g + 5, 2), 0, 1.6)

    def fer(self, c, p, a, b, g, frais, fin, h):
        """Minerai de fer : filons épais, bord brun, rouille, coeur de métal sombre qui brille ; coulures autour."""
        r, _, _, rh = self.rouille.lire(a + 0.3 * g, b)
        r = r * np.array([0.84, 0.76, 0.68]) * (0.86 + 0.12 * rh + 0.10 * fin)[..., None]
        for i, (sens, ecart, ep) in enumerate((((0.75, 0.62, 0.30), 0.56, 0.112), ((-0.50, 0.55, 0.80), 0.90, 0.070))):
            d, e = self.nappe(p, sens, ecart, g + 63 + 11 * i, ep)
            d = d + 0.010 * fin
            c = c * (1 - (1 - np.array([1.12, 0.80, 0.58])) * (marche(3.4, 0.9, d / np.maximum(e, 1e-3)) * 0.85)[..., None])
            c = mele(c, r * 0.42, marche(1.25, 0.95, d / np.maximum(e, 1e-3)))
            c = mele(c, r, marche(1.0, 0.72, d / np.maximum(e, 1e-3)))
            metal = np.array([0.335, 0.345, 0.375]) * (1 + 0.70 * np.clip(bruit(p, 34.0, g + 77, 2), -0.8, 1))[..., None]
            c = mele(c, metal, marche(0.42, 0.26, d / np.maximum(e, 1e-3) + 0.16 * bruit(p, 9.0, g + 71, 2)) * (0.95 if frais else 0.80))
        return c

    def titane(self, c, p, g, frais, fin):
        """Métal rare : filons bleu acier qui brillent, un reflet bleuté autour."""
        for i, (sens, ecart, ep) in enumerate((((0.55, 0.70, -0.42), 0.58, 0.046), ((-0.70, 0.35, 0.60), 0.90, 0.030))):
            d, e = self.nappe(p, sens, ecart, g + 81 + 11 * i, ep)
            k = d / np.maximum(e, 1e-3)
            c = c * (1 + np.array([0.10, 0.27, 0.48]) * (marche(4.2, 0.9, k) * (0.90 if frais else 0.70))[..., None])
            f = np.array([0.45, 0.54, 0.625]) * (1 + 0.55 * np.clip(bruit(p, 30.0, g + 87, 2), -0.8, 1))[..., None]
            c = mele(c, f, marche(1.0, 0.62, k + 0.10 * fin) * (0.95 if frais else 0.82))
        return c


def cristal_couleur(larg, haut, graine):
    """Îlot d'un pan de cristal : dégradé bleu glacé, arêtes claires, veines."""
    rng = np.random.default_rng(graine)
    y, x = np.mgrid[0:haut, 0:larg]
    u, v = (x + 0.5) / larg, 1 - (y + 0.5) / haut
    base = np.array([0.24, 0.40, 0.55]) + (np.array([0.70, 0.88, 0.97]) - np.array([0.24, 0.40, 0.55])) * (v ** 1.35)[..., None]
    f = rng.uniform(-0.10, 0.10)
    s = 0.10 * np.sin(v * rng.uniform(9, 15) + u * rng.uniform(2, 5) + rng.uniform(0, 6)) + 0.05 * rng.normal(size=(haut, larg))
    c = base * (1 + f + s)[..., None]
    e = np.minimum(np.minimum(u * larg, (1 - u) * larg), np.minimum(v * haut, (1 - v) * haut))
    c = c + (np.array([0.93, 0.98, 1.0]) - c) * (marche(1.6, 0.2, e) * 0.62)[..., None]
    return np.clip(c, 0, 1)


# ------------------------------------------------------------------------------------------------------------ les douze gisements

def blocs_de(sorte):
    """Blocs du gisement intact : [(bloc, étape à laquelle il a disparu)]."""
    g = {"pierre": 1296, "metal": 1375, "rare": 1083}[sorte]
    rng = np.random.default_rng(g)
    L, H = LARGEUR[sorte][0], HAUTEUR[sorte][0]
    l = L / 2
    if sorte == "pierre":       # large et trapu, un gros bloc et deux qui s'appuient dessus
        b = [(rocher(rng, (-0.08 * l, 0.10, -0.04 * l), (0.80 * l, 1.22, 0.74 * l), 14, 20, 5), 9),
             (rocher(rng, (0.60 * l, 0.02, 0.26 * l), (0.44 * l, 0.72, 0.40 * l), 9, 60, -8), 3),
             (rocher(rng, (-0.34 * l, 0.0, 0.62 * l), (0.46 * l, 0.50, 0.36 * l), 9, 10, 6), 3),
             (rocher(rng, (0.24 * l, 0.0, -0.70 * l), (0.36 * l, 0.44, 0.30 * l), 7, 35, 5), 2)]
    elif sorte == "metal":      # plus haut, dressé
        b = [(rocher(rng, (0.04 * l, 0.10, 0.0), (0.70 * l, 1.38, 0.66 * l), 14, 48, -5), 9),
             (rocher(rng, (-0.52 * l, 0.02, 0.28 * l), (0.44 * l, 0.92, 0.42 * l), 9, 15, 7), 3),
             (rocher(rng, (0.52 * l, 0.0, 0.46 * l), (0.42 * l, 0.52, 0.36 * l), 8, 70, -6), 3),
             (rocher(rng, (0.16 * l, 0.0, -0.70 * l), (0.40 * l, 0.42, 0.28 * l), 7, 5, 5), 2)]
    else:                       # élancé, la gangue sombre des cristaux
        b = [(rocher(rng, (0.0, 0.10, 0.0), (0.68 * l, 1.36, 0.64 * l), 13, 30, 4), 9),
             (rocher(rng, (0.54 * l, 0.02, -0.16 * l), (0.42 * l, 0.80, 0.40 * l), 9, 80, -7), 3),
             (rocher(rng, (-0.40 * l, 0.0, 0.54 * l), (0.44 * l, 0.58, 0.36 * l), 8, 25, 6), 3),
             (rocher(rng, (-0.30 * l, 0.0, -0.64 * l), (0.36 * l, 0.42, 0.30 * l), 7, 55, 5), 2)]
    return b, g


CAILLOUX = (2, 2, 3, 3)
TAILLE_GRAPPE = ((4, 3, 3), (4, 3), (4,), (3,))
GRAPPES = {  # cristaux du métal rare : (point visé sur le rocher, direction, taille), par étape
    0: [((0.05, 1.45, 0.05), (0.10, 1.0, 0.12), 1.0), ((-0.50, 1.02, 0.30), (-0.75, 0.75, 0.45), 0.90), ((0.42, 1.00, 0.42), (0.6, 0.7, 0.8), 0.80)],
    1: [((0.02, 1.10, 0.02), (0.05, 1.0, 0.15), 0.95), ((-0.42, 0.74, 0.32), (-0.75, 0.75, 0.5), 0.82)],
    2: [((0.05, 0.74, 0.08), (0.18, 1.0, 0.25), 0.85)], 3: [((0.02, 0.50, 0.04), (0.1, 1.0, 0.15), 0.78)]}


def gisement(sorte, etape, peintre):
    base, g = blocs_de(sorte)
    L, H = LARGEUR[sorte][etape], HAUTEUR[sorte][etape]
    rng = np.random.default_rng(g * 10 + etape)
    env = enveloppe(rng, L, H, tourne=g * 0.7)
    blocs = []
    for i, (b, fin) in enumerate(base):
        if etape >= fin:
            continue
        if etape == 0:
            # intact : juste ramené à sa boîte
            tour = [((np.cos(a), 0.35, np.sin(a)), 0, PEAU) for a in np.arange(8) * np.pi / 4 + 0.2]
            tour = [(N(n), N(n) @ np.array([n[0] * L * 0.56, 0.10, n[2] * L * 0.56]), s) for n, _, s in tour]
            b = Bloc(b.c, b.plans + [(n, d - 0.012 * i, s) for n, d, s in [((0.05, 1, -0.04), H + 0.01, PEAU)] + tour])
        else:
            # chaque bloc un peu en retrait du précédent : deux cassures voisines ne sont jamais au même endroit (pas de clignotement)
            b = b.coupe([(n, d - 0.012 * i, s) for n, d, s in env])
        if b is not None and b.interieur() is not None:
            blocs.append(b)
    # cailloux au pied
    rc = np.random.default_rng(g * 7 + 1)
    for k in range(CAILLOUX[etape]):
        a = 2 * np.pi * (k * 0.381 + 0.13 * rc.uniform(-1, 1)) + g
        r = L * 0.5 * rc.uniform(1.0, 1.12) + 0.03 * etape
        t = rc.uniform(0.10, 0.16)
        blocs.append(rocher(rc, (r * np.cos(a), -0.02, r * np.sin(a)), (t * 1.30, t * 1.15, t), 6, rc.uniform(0, 180), rc.uniform(-8, 8), 0.10))
        if etape:
            blocs[-1].plans = [(n, d, s if s == SOL or k % 2 else CASSURE) for n, d, s in blocs[-1].plans]
    peintre.strate = N((0.16, 1.0, 0.10) if sorte != "metal" else (0.42, 1.0, -0.22))
    faces = []
    for i, b in enumerate(blocs):
        for q, n, fr in b.faces():
            if fr == SOL or q[:, 1].max() < 0.012:
                continue
            # cachée par le sol ou par un autre bloc : inutile
            w = np.random.default_rng(5).dirichlet(np.ones(len(q)) * 0.6, 500)
            s = np.concatenate([w @ q, q * 0.995 + q.mean(0) * 0.005])
            cache = s[:, 1] < 0.0
            for j, autre in enumerate(blocs):
                if j != i:
                    cache |= autre.dedans(s, 0.003)
            if cache.all():
                continue
            faces.append(polygone(q, n, fr, i, peintre.strate))
    cristaux = []
    if sorte == "rare":
        rk = np.random.default_rng(g + 7)
        for ig, (vise, d, t) in enumerate(GRAPPES[etape]):
            d = N(d)
            # pied posé sur la surface du plus gros bloc
            o = np.array(vise, float)
            for _ in range(60):
                if blocs[0].dedans(o[None], 0.03)[0]:
                    break
                o = o - np.array([o[0] * 0.02, 0.02, o[2] * 0.02])
            for j in range(TAILLE_GRAPPE[etape][ig]):
                dd = N(d + rk.normal(size=3) * (0.08 if j == 0 else 0.36))
                cristaux += cristal(o + rk.normal(size=3) * 0.050 * t - dd * 0.05, dd, rk.uniform(0.42, 0.52) * t * (1 if j == 0 else 0.64), rk.uniform(0.066, 0.080) * t * (1 if j == 0 else 0.78), rk)
    return blocs, faces, cristaux, g


def quads(f, UV):
    q, n = f.poly, len(f.poly)
    out = []
    k = 1
    while k < n - 1:
        i = [0, k, k + 1, k + 2] if k + 2 < n else [0, k, k + 1, k + 1]
        out.append([x for j in i for x in (*(round(float(v), 5) for v in q[j]), *(round(float(v), 6) for v in UV[j]), *(round(float(v), 4) for v in f.n))])
        k += 2
    return out


def fabriquer(sorte, matieres, dossier):
    global DENSITE
    p0 = Peintre.__new__(Peintre)
    etapes = [gisement(sorte, e, p0) for e in range(4)]
    faces = [f for _, fs, _, _ in etapes for f in fs]
    ilots = []
    if sorte == "rare":         # huit pans et quatre pointes de cristal, partagés
        for k in range(12):
            i = Face()
            i.w, i.h, i.sorte = (16, 16, "pointe") if k >= 8 else (13, 44, "pan")
            ilots.append(i)
    # la plus grande finesse qui tient dans l'image
    bas, haut = 60.0, 220.0
    while haut - bas > 1.0:
        DENSITE = (bas + haut) / 2
        mesurer(faces)
        if ranger(faces + ilots, COTE, COTE):
            bas = DENSITE
        else:
            haut = DENSITE
    DENSITE = bas
    mesurer(faces)
    ranger(faces + ilots, COTE, COTE)
    peintre = Peintre(matieres)
    peintre.strate = p0.strate
    im = np.zeros((COTE, COTE, 3), np.uint8)
    im[:] = 60
    for k, i in enumerate(ilots):
        im[i.y:i.y + i.h, i.x:i.x + i.w] = (cristal_couleur(i.w, i.h, 500 + k) * 255 + 0.5).astype(np.uint8)
    nom = "gisement_%s" % sorte
    for s in ("modeles", "textures/entity"):
        (dossier / s).mkdir(parents=True, exist_ok=True)
    for e, (blocs, fs, cr, g) in enumerate(etapes):
        gr = []
        for f in fs:
            c = peintre.peindre(f, sorte, blocs, g)
            im[f.y:f.y + f.h, f.x:f.x + f.w] = (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)
            gr += quads(f, uv(f, COTE, COTE))
        gc = []
        for k, (q, n4) in enumerate(cr):
            pan = len(np.unique(n4.round(5), axis=0)) == 1
            i = ilots[k % 8] if pan else ilots[8 + k % 4]
            x0, x1, y0, y1 = i.x + 1, i.x + i.w - 1, i.y + 1, i.y + i.h - 1
            if pan:
                t = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
                if np.linalg.norm(q[0] - q[1]) > np.linalg.norm(q[1] - q[2]):      # le bas du pan en bas de l'îlot
                    t = t[1:] + t[:1]
            else:
                t = [((x0 + x1) / 2, y0), (x0, (y0 + y1) / 2 + 2), ((x0 + x1) / 2, y1), (x1, (y0 + y1) / 2 + 2)]
            gc.append([x for j in range(4) for x in (*(round(float(v), 5) for v in q[j]), round(t[j][0] / COTE, 6), round(t[j][1] / COTE, 6), *(round(float(v), 4) for v in n4[j]))])
        d = {"texture": "heraliz_recolte:textures/entity/%s.png" % nom, "taille_texture": [COTE, COTE], "unite": "metre", "pivots": {}, "groupes": {**({"cristaux": gc} if gc else {}), "gisement": gr}}
        (dossier / "modeles" / ("%s_%d.json" % (nom, e + 1))).write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
        p = np.array([v for f in fs for v in f.poly])
        print("%-18s %3d faces (avant %3d), de %s à %s" % ("%s_%d" % (nom, e + 1), len(gr) + len(gc), AVANT[sorte][e], p.min(0).round(2), p.max(0).round(2)), flush=True)
    Image.fromarray(im).save(dossier / "textures/entity" / (nom + ".png"), optimize=True)
    print("   %s.png : %d x %d pour les quatre étapes, %d points par mètre, remplie à %d %%" % (nom, COTE, COTE, DENSITE, 100 * sum(f.w * f.h for f in faces + ilots) / COTE ** 2), flush=True)


def main():
    a = sys.argv[1:]
    opt = lambda n, d: Path(a[a.index(n) + 1]) if n in a else d
    dossier, photos = opt("--vers", MOD), opt("--matieres", matieres.TRAVAIL / "matieres")
    for s in [x for x in a if x in LARGEUR] or list(LARGEUR):
        fabriquer(s, photos, dossier)


if __name__ == "__main__":
    main()
