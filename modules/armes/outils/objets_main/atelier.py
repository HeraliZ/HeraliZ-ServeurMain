#!/usr/bin/env python3
"""Atelier des petits objets tenus en main (soins, grenades) et des sacs : plaques et pavés dans le repère « vu » de lecteur_tacz/moteur.py
(x à droite, y en haut, z vers les yeux), chaque face peinte en relief à sa place en 3D (matière, coutures, sangles, étiquettes), ombre
de contact calculée (moderngl), le tout rangé dans une seule image. Écrit le modèle Bedrock (mêmes os, mêmes pivots) et la texture.
Les faces rondes qui regardent dans quatre directions à angle droit partagent un os tourné (« base_t1 »...) : le jeu a peu de pièces à
poser à chaque image. Rien n'est dessiné à la main : on change soins_*.py ou grenades.py, puis fabriquer.py."""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent / "lecteur_tacz")]
import moteur as M

SS = 4                                   # finesse de peinture : 4 x 4 points par point de texture
POLICES = M.DEPOT / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
GRAS = str(POLICES / "dmsans_bold.ttf")


# ------------------------------------------------------------------------------------------------ bruits, couleurs
def hexa(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.asarray(c, float)


def mel(a, b, t):
    t = np.asarray(t, float)
    if t.ndim:
        t = t[..., None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


_RES = {}


def _reseau(g):
    if g not in _RES:
        _RES[g] = np.random.default_rng(g * 7919 + 13).random((32, 32, 32)).astype(np.float32)
    return _RES[g]


def bruit3(P, freq=1.0, graine=0, octaves=3, gain=0.5):
    """Bruit doux en 3D (0 à 1, moyenne 0,5) : continu d'une face à l'autre."""
    P = np.asarray(P, float) * np.asarray(freq, float)
    s = np.zeros(P.shape[:-1]); a, n = 1.0, 0.0
    for o in range(octaves):
        R = _reseau(graine + o * 17)
        q = P * 2 ** o + 37.3 * o + 5.1 * graine
        i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); i &= 31; j = (i + 1) & 31
        x0, y0, z0, x1, y1, z1 = i[..., 0], i[..., 1], i[..., 2], j[..., 0], j[..., 1], j[..., 2]
        fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
        c = ((R[x0, y0, z0] * (1 - fx) + R[x1, y0, z0] * fx) * (1 - fy) + (R[x0, y1, z0] * (1 - fx) + R[x1, y1, z0] * fx) * fy) * (1 - fz) \
            + ((R[x0, y0, z1] * (1 - fx) + R[x1, y0, z1] * fx) * (1 - fy) + (R[x0, y1, z1] * (1 - fx) + R[x1, y1, z1] * fx) * fy) * fz
        s += a * c; n += a; a *= gain
    return s / n


def flou(im, r):
    """Flou gaussien approché (trois passes de moyenne glissante), bords répétés."""
    r = int(max(1, round(r)))
    for _ in range(2):
        for ax in (0, 1):
            p = np.concatenate([im.take([0] * r, ax), im, im.take([-1] * r, ax)], ax)
            c = np.cumsum(p, ax, dtype=np.float64)
            z = np.zeros_like(c.take([0], ax))
            c = np.concatenate([z, c], ax)
            n = im.shape[ax]
            im = (c.take(range(2 * r + 1, 2 * r + 1 + n), ax) - c.take(range(0, n), ax)) / (2 * r + 1)
    return im


# ------------------------------------------------------------------------------------------------ toile de peinture d'une face
class Toile:
    """Une face à peindre. s, t : position en unités depuis le coin haut gauche (dans le sens de lecture) ; P : points 3D ; n : normale.
    c : couleur, h : relief (unités), a : opacité, b : brillance (0 à 1)."""

    def __init__(self, face, D):
        self.f, self.D = face, D
        k = face.tour % 4
        w, h = face.pw, face.ph                        # points de texture (dans l'image)
        W, H = (h, w) if k % 2 else (w, h)             # dans le sens de lecture
        self.w, self.h_ = (face.h, face.w) if k % 2 else (face.w, face.h)
        self.nx, self.ny = W * SS, H * SS
        self.sx, self.sy = self.nx / self.w, self.ny / self.h_
        x = (np.arange(self.nx) + 0.5) / self.sx
        y = (np.arange(self.ny) + 0.5) / self.sy
        self.s, self.t = np.meshgrid(x, y)
        # points 3D
        a, b = self.s / self.w, self.t / self.h_
        if k == 0: u, v = a, b
        elif k == 1: u, v = b, 1 - a                   # l'image finale est la toile tournée d'un quart de tour vers la gauche
        elif k == 2: u, v = 1 - a, 1 - b
        else: u, v = 1 - b, a
        if k == 1: u, v = b, 1 - a
        self.P = face.tl + (u * face.w)[..., None] * face.eu + (v * face.h)[..., None] * face.ev
        self.n = face.n
        self.c = np.ones((self.ny, self.nx, 3)) * 0.5
        self.h = np.zeros((self.ny, self.nx))
        self.a = np.ones((self.ny, self.nx))
        self.b = np.zeros((self.ny, self.nx))
        self.g = np.zeros((self.ny, self.nx))          # ce qui ne prend pas l'ombre (lumière propre)
        self.px = 1.0 / D                              # un point de texture, en unités

    # --- formes (distance signée en unités, négative dedans)
    def rect(self, x0, y0, x1, y1, r=0.0):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) / 2 - r, abs(y1 - y0) / 2 - r
        qx, qy = np.abs(self.s - cx) - hx, np.abs(self.t - cy) - hy
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

    def disque(self, cx, cy, r):
        return np.hypot(self.s - cx, self.t - cy) - r

    def trait(self, x0, y0, x1, y1, ep=0.0):
        px, py, bx, by = self.s - x0, self.t - y0, x1 - x0, y1 - y0
        k = np.clip((px * bx + py * by) / max(1e-9, bx * bx + by * by), 0, 1)
        return np.hypot(px - bx * k, py - by * k) - ep / 2

    def croix(self, cx, cy, r, ep):
        x, y = np.abs(self.s - cx), np.abs(self.t - cy)
        a = np.maximum(x - r, y - ep / 2); b = np.maximum(x - ep / 2, y - r)
        return np.minimum(a, b)

    def etoile(self, cx, cy, r, creux=0.42, branches=5, ang=0.0):
        pts = []
        for i in range(branches * 2):
            q = r if i % 2 == 0 else r * creux
            a = ang + math.pi * i / branches
            pts.append((cx + q * math.sin(a), cy - q * math.cos(a)))
        return self.poly(pts)

    def poly(self, pts):
        """Distance signée à un polygone (négative dedans)."""
        d = np.full(self.s.shape, 1e9); dedans = np.zeros(self.s.shape, bool)
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            d = np.minimum(d, self.trait(x0, y0, x1, y1))
            c = ((y0 > self.t) != (y1 > self.t))
            with np.errstate(divide="ignore", invalid="ignore"):
                xi = (x1 - x0) * (self.t - y0) / (y1 - y0 if y1 != y0 else 1e-9) + x0
            dedans ^= c & (self.s < xi)
        return np.where(dedans, -d, d)

    def m(self, d, doux=0.35):
        """Masque 0..1 d'une distance (bord adouci sur « doux » points de texture)."""
        e = doux * self.px
        return np.clip(0.5 - d / (2 * e), 0, 1)

    # --- peinture
    def fond(self, coul):
        self.c[:] = hexa(coul); return self

    def mettre(self, d, coul, force=1.0, doux=0.35, haut=0.0, rond=0.0, brillant=None):
        """Pose une forme : couleur, et relief « haut » avec un bord arrondi sur « rond » unités."""
        k = self.m(d, doux) * force
        if coul is not None:
            self.c = mel(self.c, hexa(coul) if not (isinstance(coul, np.ndarray) and coul.ndim == 3) else coul, k)
        if haut:
            self.h = self.h + haut * (lisse(0, rond, -d) if rond > 0 else self.m(d, doux))
        if brillant is not None:
            self.b = self.b * (1 - k) + brillant * k
        return k

    def texte(self, txt, cx, cy, haut, coul, police=GRAS, angle=0, force=1.0, gras=0.0, etire=1.0, haut_relief=0.0, ancre="mm"):
        """Texte centré en (cx, cy) ; « haut » = hauteur des capitales, en unités."""
        k = self.sy
        ft = ImageFont.truetype(police, max(4, int(round(haut * k / 0.70))))
        im = Image.new("L", (self.nx, self.ny), 0)
        if angle or etire != 1.0:
            bb = ft.getbbox(txt); lw, lh = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
            q = Image.new("L", (lw, lh), 0); ImageDraw.Draw(q).text((4 - bb[0], 4 - bb[1]), txt, font=ft, fill=255, stroke_width=int(round(gras * k)))
            if etire != 1.0: q = q.resize((max(1, int(lw * etire)), lh), Image.LANCZOS)
            if angle: q = q.rotate(angle, expand=True, resample=Image.BICUBIC)
            im.paste(q, (int(cx * self.sx - q.size[0] / 2), int(cy * self.sy - q.size[1] / 2)))
        else:
            bb = ft.getbbox(txt)
            x = cx * self.sx - ((bb[0] + bb[2]) / 2 if ancre[0] == "m" else bb[0] if ancre[0] == "l" else bb[2])
            y = cy * self.sy - (bb[1] + bb[3]) / 2
            ImageDraw.Draw(im).text((x, y), txt, font=ft, fill=255, stroke_width=int(round(gras * k)))
        q = np.asarray(im, float) / 255 * force
        self.c = mel(self.c, hexa(coul), q)
        if haut_relief: self.h += haut_relief * q
        return q

    def larg_texte(self, txt, haut, police=GRAS):
        ft = ImageFont.truetype(police, max(4, int(round(haut * self.sy / 0.70)))); b = ft.getbbox(txt)
        return (b[2] - b[0]) / self.sx

    # --- matières
    def grain(self, force=0.04, freq=6.0, graine=1, oct=3):
        self.c *= (1 + force * 2 * (bruit3(self.P, freq, graine, oct) - 0.5))[..., None]; return self

    def crasse(self, force=0.25, graine=5, freq=1.2, bas=0.5, coul=(0.22, 0.18, 0.13)):
        """Salissure légère, plus forte en bas et dans les bords."""
        q = bruit3(self.P, freq, graine, 4)
        g = lisse(0.45, 0.95, q + bas * (self.t / self.h_ - 0.5) * 0.6)
        self.c = mel(self.c, np.asarray(coul), g * force); return self

    def trame(self, force=0.05, pas=1):
        """Tissage : damier fin au pas du point de texture."""
        x = np.floor(self.s * self.D / pas).astype(int); y = np.floor(self.t * self.D / pas).astype(int)
        self.c *= (1 + force * (((x + y) & 1) * 2 - 1))[..., None]; return self

    def cotes(self, axe="s", pas=2, force=0.10):
        """Côtes d'une sangle (fil tissé) perpendiculaires ou parallèles."""
        q = self.s if axe == "s" else self.t
        k = np.floor(q * self.D / pas).astype(int) & 1
        self.c *= (1 + force * (k * 2 - 1))[..., None]; return self

    def plis(self, haut=0.03, freq=(0.5, 0.9, 0.5), graine=3):
        self.h += haut * bruit3(self.P, freq, graine, 3); return self

    def couture(self, pts, coul="#d8d4c8", pas=0.22, long=0.6, ep=None, creux=0.012, ferme=False, force=0.9):
        """Piqûre : points réguliers le long d'une ligne brisée, dans un léger creux."""
        ep = ep or 0.9 * self.px
        P = list(pts) + ([pts[0]] if ferme else [])
        for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-6: continue
            d = self.trait(x0, y0, x1, y1)
            self.h -= creux * np.exp(-(d / (1.6 * ep)) ** 2)
            along = ((self.s - x0) * (x1 - x0) + (self.t - y0) * (y1 - y0)) / L
            n = max(1, round(L / pas)); p = L / n
            q = np.abs((along / p) % 1 - 0.5) < long / 2
            k = self.m(d - ep / 2, 0.3) * q * (along >= 0) * (along <= L) * force
            self.c = mel(self.c, hexa(coul), k); self.h += 0.010 * k
        return self

    def sangle(self, x0, y0, x1, y1, coul="#23252a", haut=0.05, axe=None, bord=True):
        """Sangle tissée (rectangle) : côtes, bords cousus, épaisseur."""
        d = self.rect(x0, y0, x1, y1, 0.0)
        horiz = (x1 - x0) >= (y1 - y0) if axe is None else axe == "s"
        q = self.s if horiz else self.t
        k = (np.floor(q * self.D / 1.0).astype(int) & 1) * 2 - 1
        c = hexa(coul) * (1 + 0.10 * k)[..., None] * (1 + 0.10 * (bruit3(self.P, 5, 9, 2) - 0.5))[..., None]
        if bord:
            e = np.minimum(np.abs(self.t - y0), np.abs(self.t - y1)) if horiz else np.minimum(np.abs(self.s - x0), np.abs(self.s - x1))
            c = c * np.where(e < 1.0 * self.px, 1.22, 1.0)[..., None]
        self.mettre(d, c, haut=haut, rond=0.04)
        return self

    def boucle(self, cx, cy, w, h, coul="#17181b", clair="#3a3d43", horiz=True):
        """Boucle clip en plastique : corps, fourche, reflets."""
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        d = self.rect(x0, y0, x1, y1, min(w, h) * 0.18)
        self.mettre(d, coul, haut=0.10, rond=0.05, brillant=0.5)
        if horiz:
            for q in (-1, 1):
                self.mettre(self.rect(cx + q * w * 0.30 - w * 0.07, y0 + h * 0.2, cx + q * w * 0.30 + w * 0.07, y1 - h * 0.2, h * 0.08), "#08090a", haut=-0.05, rond=0.03)
            self.mettre(self.rect(cx - w * 0.13, y0 + h * 0.10, cx + w * 0.13, y0 + h * 0.28, h * 0.05), clair, 0.7)
        else:
            for q in (-1, 1):
                self.mettre(self.rect(x0 + w * 0.2, cy + q * h * 0.30 - h * 0.07, x1 - w * 0.2, cy + q * h * 0.30 + h * 0.07, w * 0.08), "#08090a", haut=-0.05, rond=0.03)
            self.mettre(self.rect(x0 + w * 0.10, cy - h * 0.13, x0 + w * 0.28, cy + h * 0.13, w * 0.05), clair, 0.7)
        return self

    def zip(self, x0, x1, y, larg=0.28, ruban="#1b1d21", dents="#b9bdc3", vertical=False):
        """Fermeture éclair : ruban, dents alternées."""
        A, B = (self.s, self.t) if not vertical else (self.t, self.s)
        dr = np.maximum(np.abs(B - y) - larg / 2, np.maximum(x0 - A, A - x1))
        self.mettre(dr, ruban, haut=-0.02)
        k = np.floor(A * self.D / 1.0).astype(int) & 1
        ld = max(1.0 * self.px, larg * 0.22)
        dents_c = np.where(k[..., None] > 0, hexa(dents), hexa(dents) * 0.55)
        self.mettre(np.maximum(np.abs(B - y) - ld, np.maximum(x0 - A, A - x1)), dents_c, haut=0.03)
        return self

    def vis(self, cx, cy, r=0.12, coul="#9aa0a6"):
        d = self.disque(cx, cy, r)
        self.mettre(d - 0.4 * self.px, "#101113", 0.55)
        self.mettre(d, coul, haut=0.05, rond=r * 0.7, brillant=0.6)
        self.mettre(self.trait(cx - r * 0.5, cy + r * 0.3, cx + r * 0.5, cy - r * 0.3, max(0.8 * self.px, r * 0.25)), "#2a2d31", 0.8)
        return self

    def usure(self, coul="#b9bcc0", force=0.8, large=0.10, graine=21, freq=5.0, aretes=None):
        """Peinture partie sur les arêtes : métal nu."""
        aretes = aretes if aretes is not None else ("hb" if hasattr(self, "ang") else "hbgd")
        e = np.full(self.s.shape, 9.0)
        if "h" in aretes: e = np.minimum(e, self.t)
        if "b" in aretes: e = np.minimum(e, self.h_ - self.t)
        if "g" in aretes: e = np.minimum(e, self.s)
        if "d" in aretes: e = np.minimum(e, self.w - self.s)
        q = bruit3(self.P, freq, graine, 3)
        k = np.clip((large * (0.35 + 1.5 * lisse(0.35, 0.75, q)) - e) / (0.5 * self.px) , 0, 1) * lisse(0.38, 0.60, q)
        self.c = mel(self.c, hexa(coul), k * force); return self

    def ombre_bord(self, force=0.18, large=0.35, aretes=None):
        aretes = aretes if aretes is not None else ("hb" if hasattr(self, "ang") else "hbgd")
        e = np.full(self.s.shape, 9.0)
        if "h" in aretes: e = np.minimum(e, self.t)
        if "b" in aretes: e = np.minimum(e, self.h_ - self.t)
        if "g" in aretes: e = np.minimum(e, self.s)
        if "d" in aretes: e = np.minimum(e, self.w - self.s)
        self.c *= (1 - force * np.exp(-e / large))[..., None]; return self

    # --- fin : lumière du relief, bords, réduction
    def finir(self):
        f = self.f
        h = self.h.copy()
        r = f.rond
        if r > 0:                                      # arête arrondie : la lumière accroche le bord
            e = np.minimum(np.minimum(self.s if "g" in f.aretes else 9e9, self.w - self.s if "d" in f.aretes else 9e9),
                           np.minimum(self.t if "h" in f.aretes else 9e9, self.h_ - self.t if "b" in f.aretes else 9e9))
            q = np.clip(1 - e / r, 0, 1)
            h = h - r * 0.55 * q * q
        gy, gx = np.gradient(h, 1 / self.sy, 1 / self.sx)
        L = np.array([-0.45, 0.62, 0.64]); L /= np.linalg.norm(L)
        nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
        d = (-gx * L[0] + gy * L[1] + L[2]) * nz
        lum = 1 + f.relief * (d - L[2])
        H2 = np.array([L[0], L[1], L[2] + 1]); H2 /= np.linalg.norm(H2)
        sp = np.clip((-gx * H2[0] + gy * H2[1] + H2[2]) * nz, 0, 1)
        creux = flou(h, max(2, 0.18 * self.sx)) - h
        occ = 1 - np.clip(creux * 5.0, -0.06, 0.5)
        c = np.clip(self.c, 0, 1) * np.clip(lum, 0.35, 1.7)[..., None] * occ[..., None]
        c = c + (self.b * (sp ** 40 - H2[2] ** 40) * 0.8)[..., None]
        c = mel(c, self.c, np.clip(self.g, 0, 1))
        c = np.clip(c, 0, 1)
        # réduction (moyenne pondérée par l'opacité)
        ny, nx = self.ny // SS, self.nx // SS
        A = self.a.reshape(ny, SS, nx, SS).mean((1, 3))
        C = (c * self.a[..., None]).reshape(ny, SS, nx, SS, 3).mean((1, 3)) / np.maximum(A, 1e-6)[..., None]
        if min(nx, ny) >= 4:
            C = np.clip(C + f.nettete * (C - flou(C, 1)), 0, 1)
        out = np.concatenate([C, A[..., None]], 2)
        k = f.tour % 4
        out = np.rot90(out, k) if k else out
        self.masq = None
        return out


# ------------------------------------------------------------------------------------------------ faces
class Face:
    """Rectangle dans l'espace : coin haut gauche tl, sens de l'image eu (droite) et ev (bas), taille w x h."""

    def __init__(self, tl, eu, ev, w, h, peindre, tour=0, rond=0.06, aretes="hbgd", relief=0.9, nettete=0.35, cle=None, D=None, ao=1.0):
        self.tl, self.eu, self.ev = np.asarray(tl, float), np.asarray(eu, float), np.asarray(ev, float)
        self.w, self.h, self.peindre, self.tour = float(w), float(h), peindre, tour
        self.n = np.cross(self.eu, -self.ev)
        self.rond, self.aretes, self.relief, self.nettete, self.cle, self.D, self.ao = rond, aretes, relief, nettete, cle, D, ao
        self.x = self.y = 0
        self.masque = None


class Objet:
    def __init__(self, nom, base, D=24, taille=(256, 256)):
        """base : modèle Bedrock actuel (os, pivots et os vides repris tels quels)."""
        self.nom, self.D, self.taille = nom, D, taille
        self.base = json.loads(Path(base).read_text(encoding="utf-8"))
        g = self.base["minecraft:geometry"][0]           # les os tournés d'un passage précédent sont refaits
        g["bones"] = [b for b in g["bones"] if not re.search(r"_t\d+$", b["name"])]
        self.cubes = {}                                # os -> [(cube Bedrock sans uv, {face: Face})]
        self.faces = []
        self.m0 = M.Modele(json.loads(json.dumps(self.base)))
        self.vides = set()                             # os dont les pavés sont retirés
        self.cadres = {}                               # os -> os tournés ajoutés [(nom, pivot, rotation)]

    def os_neuf(self, nom, parent, pivot):
        """Os ajouté au squelette (une seule fois), pour une pièce que seule une animation montre."""
        g = self.base["minecraft:geometry"][0]
        if not any(b["name"] == nom for b in g["bones"]):
            i = next(k for k, b in enumerate(g["bones"]) if b["name"] == parent)
            g["bones"].insert(i + 1, {"name": nom, "parent": parent, "pivot": [net(-pivot[0]), net(pivot[1]), net(pivot[2])]})
            self.m0 = M.Modele(json.loads(json.dumps(self.base)))

    # --- pavés droits (repère de l'os, vu) avec rotation facultative
    def pave(self, os_, a, b, faces, rot=None, pivot=None, D=None, **opt):
        """faces : {nom: peintre ou (peintre, options)} ; noms : nord sud est ouest haut bas (repère vu : est = +x, sud = +z) ;
        « cotes » = les quatre côtés, « tout » = les six."""
        lo, hi = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float)
        noms = {"nord": "north", "sud": "south", "est": "east", "ouest": "west", "haut": "up", "bas": "down"}
        F = {}
        for k, p in faces.items():
            for q in (("nord", "sud", "est", "ouest") if k == "cotes" else ("nord", "sud", "est", "ouest", "haut", "bas") if k == "tout" else (k,)):
                if p is None:
                    F.pop(q, None)
                else:
                    F[q] = p
        c = {"origin": [float(-hi[0]), float(lo[1]), float(lo[2])], "size": [float(v) for v in hi - lo]}
        R, pv = np.eye(3), np.zeros(3)
        if rot is not None:
            R = M.rot_xyz(rot) if len(np.shape(rot)) == 1 else np.asarray(rot, float)
            pv = np.asarray(pivot if pivot is not None else (lo + hi) / 2, float)
            e = euler(R)
            c["pivot"] = [float(-pv[0]), float(pv[1]), float(pv[2])]
            c["rotation"] = [float(-e[0]), float(-e[1]), float(e[2])]
        d = {}
        for q, p in F.items():
            o = dict(opt)
            if isinstance(p, tuple):
                p, o2 = p; o.update(o2)
            coins, n = M.coins_face(noms[q], lo, hi)
            coins = (R @ (coins - pv).T).T + pv
            w, h = np.linalg.norm(coins[1] - coins[0]), np.linalg.norm(coins[3] - coins[0])
            if w < 1e-6 or h < 1e-6:
                continue
            o.setdefault("D", D)
            f = Face(coins[0], (coins[1] - coins[0]) / w, (coins[3] - coins[0]) / h, w, h, p, **o)
            f.os = os_
            d[noms[q]] = f; self.faces.append(f)
        self.cubes.setdefault(os_, []).append((c, d))
        return d

    # --- os tournés communs : toutes les faces d'un objet rond qui regardent dans quatre directions à angle droit partagent un seul os
    def cadre(self, os_, C, R):
        """Os supplémentaire, enfant de « os_ », tourné de R autour de C (repère vu). Rend son nom."""
        C, R = np.asarray(C, float), np.asarray(R, float)
        L = self.cadres.setdefault(os_, [])
        for q in L:
            if np.allclose(q[1], C, atol=1e-6) and np.allclose(np.abs(q[2].T @ R).round(6) % 1, 0, atol=1e-5):
                return q[0]
        nom = "%s_t%d" % (os_, len(L) + 1); L.append((nom, C, R)); return nom

    def plaque(self, os_, centre, droite, haut, w, h, peindre, masque=None, D=None, **opt):
        """Une seule face, orientée librement ; masque : polygone [(s, t)] en unités (le reste est transparent)."""
        ex = np.asarray(droite, float); ex = ex / np.linalg.norm(ex)
        ey = np.asarray(haut, float); ey = ey - ex * (ex @ ey); ey = ey / np.linalg.norm(ey)
        n = np.cross(ex, ey); C = np.asarray(centre, float)
        for nom, pv, R in [(os_, np.zeros(3), np.eye(3))] + self.cadres.get(os_, []):
            Lx, Ly, Ln = R.T @ ex, R.T @ ey, R.T @ n
            if max(np.abs(np.abs(v) - (np.abs(v) > 0.5)).max() for v in (Lx, Ly, Ln)) > 1e-5:
                continue
            Lx, Ly, Ln = Lx.round(), Ly.round(), Ln.round()
            q = pv + R.T @ (C - pv)                                        # centre dans le repère de l'os tourné
            f_ = {(0, 0, 1): "south", (0, 0, -1): "north", (1, 0, 0): "east", (-1, 0, 0): "west", (0, 1, 0): "up", (0, -1, 0): "down"}[tuple(int(v) for v in Ln)]
            t = np.abs(Lx) * w + np.abs(Ly) * h
            coins, _ = M.coins_face(f_, q - t / 2, q + t / 2)
            W_, H_ = np.linalg.norm(coins[1] - coins[0]), np.linalg.norm(coins[3] - coins[0])
            eu, ev = (coins[1] - coins[0]) / W_, (coins[3] - coins[0]) / H_
            k = 0 if Lx @ eu > 0.5 else 1 if Lx @ ev < -0.5 else 2 if Lx @ eu < -0.5 else 3
            o_ = dict(opt); o_["tour"] = k
            f = Face(pv + R @ (coins[0] - pv), R @ eu, R @ ev, W_, H_, peindre, D=D, **o_)
            f.os, f.masque = os_, masque
            c = {"origin": [float(-(q[0] + t[0] / 2)), float(q[1] - t[1] / 2), float(q[2] - t[2] / 2)], "size": [float(v) for v in t]}
            self.cubes.setdefault(nom, []).append((c, {f_: f})); self.faces.append(f)
            return f
        e = euler(np.stack([ex, ey, n], 1))
        c = {"origin": [float(-(C[0] + w / 2)), float(C[1] - h / 2), float(C[2])], "size": [float(w), float(h), 0.0],
             "pivot": [float(-C[0]), float(C[1]), float(C[2])], "rotation": [float(-e[0]), float(-e[1]), float(e[2])]}
        f = Face(C - ex * w / 2 + ey * h / 2, ex, -ey, w, h, peindre, D=D, **opt)
        f.os, f.masque = os_, masque
        self.cubes.setdefault(os_, []).append((c, {"south": f})); self.faces.append(f)
        return f

    def tour(self, os_, centre, axe, profil, N, peindre, dep=0.0, fin_haut=None, fin_bas=None, avant=None, D=None, ouverture=None, **opt):
        """Objet tourné : profil [(rayon, hauteur le long de l'axe)], de haut en bas ; N côtés. peindre(toile, i, k) reçoit une toile dont
        s, t sont remplacés par (arc déroulé, longueur du profil) : une étiquette fait le tour sans raccord.
        fin_haut, fin_bas : peintres des bouts (polygone à N côtés)."""
        Z = np.asarray(axe, float); Z = Z / np.linalg.norm(Z)
        A = np.asarray(avant if avant is not None else ((0, 0, 1) if abs(Z[2]) < 0.9 else (0, 1, 0)), float)
        A = A - Z * (A @ Z); A /= np.linalg.norm(A)
        B = np.cross(Z, A)                                      # sens de lecture : vers la droite quand on regarde « avant » de face
        C = np.asarray(centre, float)
        L = 0.0
        opt.setdefault("rond", 0.0)
        for i in range(len(profil) - 1):
            (r0, z0), (r1, z1) = profil[i], profil[i + 1]
            ap0, ap1 = r0 * math.cos(math.pi / N), r1 * math.cos(math.pi / N)       # distance au plat
            pente = math.hypot(ap1 - ap0, z1 - z0)
            if pente < 1e-6:
                continue
            if abs(r0 - r1) < 1e-4 or abs(z0 - z1) < 1e-4:                     # cylindre ou couronne plate : os tournés communs (un pour quatre plats)
                for k in range(N // 4 if N % 4 == 0 else N // 2 if N % 2 == 0 else N):
                    th = dep + 2 * math.pi * k / N
                    if k or abs(dep) > 1e-9 or max(np.abs(A)) < 1 - 1e-9:
                        self.cadre(os_, C, np.stack([-A * math.sin(th) + B * math.cos(th), Z, A * math.cos(th) + B * math.sin(th)], 1))
            for k in range(N):
                if ouverture is not None and not ouverture(k, i):
                    continue
                th = dep + 2 * math.pi * k / N
                d = A * math.cos(th) + B * math.sin(th)                             # vers l'extérieur
                ex = -A * math.sin(th) + B * math.cos(th)
                p0, p1 = C + d * ap0 + Z * z0, C + d * ap1 + Z * z1
                l0, l1 = 2 * r0 * math.sin(math.pi / N), 2 * r1 * math.sin(math.pi / N)
                w = max(l0, l1)
                ey = (p0 - p1) / pente
                mq = None
                if abs(l0 - l1) > 1e-4:
                    g = 0.7 / (D or self.D)
                    mq = [((w - l0) / 2 - g, -1.0), ((w + l0) / 2 + g, -1.0), ((w + l0) / 2 + g, 0.0), ((w + l1) / 2 + g, pente), ((w + l1) / 2 + g, pente + 1.0),
                          ((w - l1) / 2 - g, pente + 1.0), ((w - l1) / 2 - g, pente), ((w - l0) / 2 - g, 0.0)]
                def p(T, i=i, k=k, th=th, L=L, r0=r0, r1=r1, w=w, pente=pente, z0=z0, z1=z1):
                    rm = (r0 + r1) / 2 if abs(r0 - r1) > 1e-6 else r0
                    x = T.s - w / 2
                    ap = (r0 + (r1 - r0) * T.t / pente) * math.cos(math.pi / N)
                    T.ang = th + np.arctan2(x, np.maximum(ap, 1e-3))
                    T.ang = (T.ang + math.pi) % (2 * math.pi) - math.pi             # 0 = devant
                    T.z = z0 + (z1 - z0) * T.t / pente
                    T.long = L + T.t
                    peindre(T, i, k)
                o_ = {k_: v_ for k_, v_ in opt.items() if k_ != "aretes"}
                f = self.plaque(os_, (p0 + p1) / 2, ex, ey, w, pente, p, masque=mq, D=D, aretes="", **o_)
            L += pente
        for quoi, p, (r, z), s in (("haut", fin_haut, profil[0], 1.0), ("bas", fin_bas, profil[-1], -1.0)):
            if p is None or r < 1e-6:
                continue
            o2 = dict(opt); o2["D"] = D
            if isinstance(p, tuple):
                p, q = p; o2.update(q)
            self.disque(os_, C + Z * z, Z * s, r, N, p, avant=A, dep=dep, **o2)

    def disque(self, os_, centre, normale, r, N, peindre, avant=(0, 0, 1), dep=0.0, D=None, **opt):
        """Bout rond : carré dont les coins sont transparents (polygone à N côtés, plat au même endroit que « tour »)."""
        n = np.asarray(normale, float); n = n / np.linalg.norm(n)
        A = np.asarray(avant, float); A = A - n * (A @ n); A /= np.linalg.norm(A)
        haut = A * (-1.0)                                      # le bas de l'image est du côté « avant »
        ex = np.cross(haut, n)
        g = 0.35 / (D or self.D)
        R_ = r + g
        pts = []
        # sommets du polygone : à mi-angle entre deux plats
        s = 1.0
        for k in range(N):
            th = dep + 2 * math.pi * (k + 0.5) / N
            pts.append((r + g + R_ * math.sin(th), r + g + R_ * math.cos(th)))
        opt = {k_: v_ for k_, v_ in opt.items() if k_ != "aretes"}
        return self.plaque(os_, centre, ex, haut, 2 * R_, 2 * R_, peindre, masque=pts, D=D, aretes="", **opt)

    # --- rangement, peinture, ombre
    def ranger(self):
        W, H = self.taille
        essais = 0
        while True:
            uniques, vus = [], {}
            for f in self.faces:
                D = (f.D or self.D) * self._k
                f.pw, f.ph = max(1, int(round(f.w * D))), max(1, int(round(f.h * D)))
                if f.cle is not None:
                    c = (f.cle, f.pw, f.ph)
                    if c in vus:
                        f.source = vus[c]; continue
                    vus[c] = f
                f.source = f; uniques.append(f)
            ok = self._etageres(uniques, W, H)
            if ok:
                break
            essais += 1
            self._k *= 0.97
            if essais > 80:
                raise SystemExit("texture trop petite : " + self.nom)
        for f in self.faces:
            f.x, f.y = f.source.x, f.source.y
        return self

    _k = 1.0

    @staticmethod
    def _etageres(F, W, H):
        """Rangement par ligne d'horizon (skyline)."""
        ciel = [(0, 0, W)]
        for f in sorted(F, key=lambda f: (-f.ph, -f.pw)):
            w, h = f.pw + 1, f.ph + 1
            best = None
            for i in range(len(ciel)):
                x = ciel[i][0]
                if x + w > W + 1:
                    continue
                y, j, reste = 0, i, w
                while reste > 0 and j < len(ciel):
                    y = max(y, ciel[j][1]); reste -= ciel[j][2]; j += 1
                if y + h > H + 1:
                    continue
                if best is None or (y + h, x) < best[0]:
                    best = ((y + h, x), x, y)
            if best is None:
                return False
            _, x, y = best
            f.x, f.y = x, y
            neuf = []
            for (cx, cy, cw) in ciel:
                a, b = cx, cx + cw
                if b <= x or a >= x + w:
                    neuf.append((cx, cy, cw)); continue
                if a < x: neuf.append((a, cy, x - a))
                if b > x + w: neuf.append((x + w, cy, b - x - w))
            neuf.append((x, y + h, min(w, W - x)))
            neuf.sort(); ciel = []
            for c in neuf:
                if ciel and ciel[-1][1] == c[1] and ciel[-1][0] + ciel[-1][2] == c[0]:
                    ciel[-1] = (ciel[-1][0], c[1], ciel[-1][2] + c[2])
                elif c[2] > 0:
                    ciel.append(c)
        return True

    def peindre(self, ombre=0.75, sans_ombre=()):
        W, H = self.taille
        self.ranger()
        img = np.zeros((H, W, 4), np.float32)
        occ = self.ombres(sans_ombre) if ombre else None
        for f in self.faces:
            if f.source is not f:
                continue
            T = Toile(f, f.pw / f.w)
            f.peindre(T)
            if f.masque is not None:
                T.a = T.a * T.m(T.poly(f.masque), 0.05)
            r = T.finir()
            r[..., 3] = np.where(r[..., 3] > 0.45, 1.0, 0.0) if not getattr(f, "voile", False) else r[..., 3]
            if occ is not None and id(f) in occ:
                o = occ[id(f)]
                k = 1 - ombre * f.ao * (1 - o)
                r[..., :3] *= k[..., None] if k.ndim == 2 else k
            img[f.y:f.y + f.ph, f.x:f.x + f.pw] = r
            # un point répété tout autour : jamais de liseré
            for (ys, yd) in ((f.y + f.ph - 1, f.y + f.ph),):
                if yd < H: img[yd, f.x:f.x + f.pw] = img[ys, f.x:f.x + f.pw]
            if f.x + f.pw < W: img[f.y:f.y + f.ph, f.x + f.pw] = img[f.y:f.y + f.ph, f.x + f.pw - 1]
        self.img = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        # couleur des points vides : moyenne voisine (jamais lue par le jeu, compresse mieux)
        v = self.img[..., 3] == 0
        self.img[v] = 0
        return self

    groupes, ouvert = (), None

    def ombres(self, sans=(), dirs=72, taille=192):
        """Ombre de contact par groupe d'os (ce que tient l'autre main ne fait pas d'ombre sur l'objet)."""
        autres = set(sum((list(g) for g in self.groupes), []))
        out = {}
        for g in [tuple({f.os for f in self.faces} - autres)] + [tuple(g) for g in self.groupes]:
            L = [f for f in self.faces if f.os in g]
            if L:
                out.update(self._ombres(L, sans, dirs, taille))
        return out

    def _ombres(self, faces, sans, dirs, taille):
        """Part de ciel vue par chaque point (0 à 1), objet fermé, au repos : cartes de profondeur dans « dirs » directions."""
        v = vue_commune()
        mo = self.m0.mondes({})
        Q = []
        for f in faces:
            if f.os in sans:
                continue
            w = mo[f.os]
            c = np.array([f.tl, f.tl + f.eu * f.w, f.tl + f.eu * f.w + f.ev * f.h, f.tl + f.ev * f.h])
            Q.append((w[:3, :3] @ c.T).T + w[:3, 3])
        P = np.concatenate(Q); lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; ray = np.linalg.norm(hi - lo) / 2 * 1.02
        import moderngl
        if not hasattr(v, "_prof"):
            v._prof = v.ctx.program(vertex_shader="#version 330\nuniform mat4 m; in vec3 p; void main(){ gl_Position = m * vec4(p, 1.0); }",
                                    fragment_shader="#version 330\nout vec4 o; void main(){ o = vec4(gl_FragCoord.z); }")
        fbo = v.ctx.framebuffer([v.ctx.texture((taille, taille), 1, dtype="f4")], v.ctx.depth_texture((taille, taille)))
        tri = np.array(Q, np.float32)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
        vb = v.ctx.buffer(tri.tobytes()); va = v.ctx.vertex_array(v._prof, [(vb, "3f", "p")])
        # points et normales de chaque face, une fois sur deux points de texture
        pts, nrm, reperes = [], [], []
        n0 = 0
        for f in faces:
            if f.source is not f:
                continue
            q = 2 if min(f.pw, f.ph) >= 8 else 1
            nx, ny = max(1, f.pw // q), max(1, f.ph // q)
            x, y = np.meshgrid((np.arange(nx) + 0.5) / nx * f.w, (np.arange(ny) + 0.5) / ny * f.h)
            p = f.tl + x[..., None] * f.eu + y[..., None] * f.ev
            w = mo[f.os]
            p = p.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; n = w[:3, :3] @ f.n
            pts.append(p); nrm.append(np.repeat(n[None], len(p), 0)); reperes.append((f, n0, nx, ny)); n0 += len(p)
        if not pts:
            fbo.release(); vb.release(); va.release(); return {}
        P_, N_ = np.concatenate(pts), np.concatenate(nrm)
        som, poids = np.zeros(n0), np.zeros(n0)
        g = math.pi * (3 - math.sqrt(5))
        for i in range(dirs):
            y = 1 - 2 * (i + 0.5) / dirs; r = math.sqrt(1 - y * y)
            d = np.array([math.cos(g * i) * r, y, math.sin(g * i) * r])
            a = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
            ex = np.cross(a, d); ex /= np.linalg.norm(ex); ey = np.cross(d, ex)
            R = np.stack([ex, ey, d]); m = np.eye(4); m[:3, :3] = R / ray; m[:3, 3] = -(R @ ctr) / ray; m[2] *= -1
            fbo.use(); v.ctx.viewport = (0, 0, taille, taille); v.ctx.enable(moderngl.DEPTH_TEST); v.ctx.disable(moderngl.CULL_FACE)
            fbo.clear(1.0, 1.0, 1.0, 1.0, depth=1.0)
            v._prof["m"].write(m.T.astype(np.float32).tobytes()); va.render(moderngl.TRIANGLES)
            z = np.frombuffer(fbo.color_attachments[0].read(), np.float32).reshape(taille, taille)
            cosn = N_ @ d
            k = cosn > 0.02
            q = (P_[k] + N_[k] * 0.045 - ctr) @ R.T / ray
            ix = np.clip(((q[:, 0] + 1) / 2 * taille).astype(int), 0, taille - 1); iy = np.clip(((q[:, 1] + 1) / 2 * taille).astype(int), 0, taille - 1)
            vis = (1 - q[:, 2]) / 2 <= z[iy, ix] + 0.004
            w = cosn[k] * (1.0 + 0.35 * d[1])
            som[k] += w * vis; poids[k] += w
        fbo.release(); vb.release(); va.release()
        o = np.where(poids > 0, som / np.maximum(poids, 1e-6), 1.0)
        out = {}
        for f, n0, nx, ny in reperes:
            a = o[n0:n0 + nx * ny].reshape(ny, nx)
            a = np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((f.pw, f.ph), Image.BICUBIC))
            out[id(f)] = np.clip(a, 0, 1)
        return out

    # --- fichiers
    def geo(self, identifiant=None):
        g = json.loads(json.dumps(self.base))
        q = g["minecraft:geometry"][0]
        W, H = self.taille
        q["description"].update({"texture_width": W, "texture_height": H})
        if identifiant:
            q["description"]["identifier"] = identifiant
        os_ = []
        for b in q["bones"]:
            os_.append(b)
            for nom, pv, R in self.cadres.get(b["name"], []):
                if self.cubes.get(nom):
                    e = euler(R)
                    os_.append({"name": nom, "parent": b["name"], "pivot": [net(-pv[0]), net(pv[1]), net(pv[2])], "rotation": [net(-e[0]), net(-e[1]), net(e[2])]})
        q["bones"] = os_
        for b in q["bones"]:
            n = b["name"]
            if n in ("righthand_pos", "lefthand_pos"):
                # uv ramenées à la nouvelle taille (os caché par le jeu : le bras du joueur est dessiné à la place)
                for c in b.get("cubes") or []:
                    if isinstance(c.get("uv"), dict):
                        for k_ in c["uv"]:
                            c["uv"][k_] = {"uv": [0, 0], "uv_size": [1, 1]}
                    else:
                        c["uv"] = [0, 0]
                continue
            if n in self.cubes:
                L = []
                for c, d in self.cubes[n]:
                    c = {k_: ([net(x) for x in v_] if isinstance(v_, list) else v_) for k_, v_ in c.items()}
                    c["uv"] = {k_: {"uv": [f.x, f.y], "uv_size": [f.pw, f.ph]} for k_, f in d.items()}
                    L.append(c)
                b["cubes"] = L
            elif b.get("cubes") and (n in self.vides or "*" in self.vides):
                b.pop("cubes")
        return g

    def ecrire(self, geo, tex, identifiant=None):
        Path(geo).parent.mkdir(parents=True, exist_ok=True); Path(tex).parent.mkdir(parents=True, exist_ok=True)
        g = self.geo(identifiant)
        Path(geo).write_text(texte_geo(g), encoding="utf-8")
        Image.fromarray(self.img, "RGBA").save(tex, optimize=True)
        return g

    def compte(self):
        n = sum(len(d) for l in self.cubes.values() for _, d in l)
        return n


def texte_geo(g):
    """Modèle Bedrock : un os par bloc, un pavé par ligne."""
    j = lambda x: json.dumps(x, separators=(", ", ": "), ensure_ascii=False)
    q = g["minecraft:geometry"][0]
    out = ["{", ' "format_version": %s,' % j(g["format_version"]), ' "minecraft:geometry": [{', '  "description": %s,' % j(q["description"]), '  "bones": [']
    for k, b in enumerate(q["bones"]):
        fin = "," if k < len(q["bones"]) - 1 else ""
        t = {a: v for a, v in b.items() if a != "cubes"}
        if b.get("cubes"):
            out.append("   " + j(t)[:-1] + ', "cubes": [')
            for i, c in enumerate(b["cubes"]):
                out.append("    " + j(c) + ("," if i < len(b["cubes"]) - 1 else ""))
            out.append("   ]}" + fin)
        else:
            out.append("   " + j(t) + fin)
    return "\n".join(out + ["  ]", " }]", "}"]) + "\n"


_VUE = None


def vue_commune():
    global _VUE
    if _VUE is None:
        import vue
        _VUE = vue.Vue(400, 400, 3)
    return _VUE


def net(x):
    y = round(float(x), 5)
    return int(y) if y == int(y) else y


def euler(R):
    """(x, y, z) degrés tels que Rz Ry Rx = R."""
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    if abs(math.cos(b)) > 1e-5:
        a, c = math.atan2(R[2, 1], R[2, 2]), math.atan2(R[1, 0], R[0, 0])
    else:
        a, c = math.atan2(-R[1, 2], R[1, 1]) if R[2, 0] < 0 else math.atan2(-R[1, 2], R[1, 1]), 0.0
    return [math.degrees(v) for v in (a, b, c)]


def faces_geo(chemin):
    """Faces dessinées d'un modèle Bedrock (hors bras du joueur)."""
    m = M.Modele(chemin); n = 0
    for o in m.ordre:
        if o in ("righthand_pos", "lefthand_pos"): continue
        for q in m.quads(o):
            e = np.linalg.norm(np.cross(q[0][2] - q[0][0], q[0][3] - q[0][1]))
            n += 1 if e > 1e-9 else 0
    return n
