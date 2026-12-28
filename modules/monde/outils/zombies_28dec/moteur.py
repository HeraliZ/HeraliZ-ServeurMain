"""Petit moteur de rendu (repris de maquettes/perso_28dec/programmes/moteur.py) : des boîtes de Minecraft, leurs os (pivots du modèle de joueur), une perspective, une lumière.

Le même moteur, la même lumière et la même caméra dessinent « aujourd'hui » et « proposé ». Les textures sont lues au plus proche (pixels francs, comme
en jeu). Ce sont des rendus de programme, pas des captures du jeu.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True                       # rien d'écrit dans modules/
RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE / "modules/monde/outils/zombies"))

DESSUS, DESSOUS, DROITE, AVANT, GAUCHE, ARRIERE = 1, 2, 4, 8, 16, 32
COTES = 60
TOUT = 63
PIVOTS = {"head": (0, 0, 0), "body": (0, 0, 0), "right_arm": (-5, 2, 0), "left_arm": (5, 2, 0), "right_leg": (-1.9, 12, 0), "left_leg": (1.9, 12, 0)}


def rot(rx, ry, rz):
    """Rotation de Minecraft : X, puis Y, puis Z (radians)."""
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


class Boite:
    """Une boîte : os, coin (x, y, z), taille (w, h, d), faces dessinées, et une image par face."""

    def __init__(self, os, x, y, z, w, h, d, faces=TOUT, img=None, piv=(0, 0, 0), r=(0, 0, 0), lueur=False, nom=""):
        self.os, self.b, self.faces, self.img = os, (x, y, z, w, h, d), faces, img or {}
        self.piv, self.r, self.lueur, self.nom = np.array(piv, float), r, lueur, nom

    def nb(self):
        return bin(self.faces).count("1")

    def quads(self):
        x0, y0, z0, w, h, d = self.b
        x1, y1, z1 = x0 + w, y0 + h, z0 + d
        t = {DESSUS: ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0), (0, -1, 0)), DESSOUS: ((x0, y1, z1), (x1, y1, z1), (x0, y1, z0), (0, 1, 0)),
             DROITE: ((x0, y0, z1), (x0, y0, z0), (x0, y1, z1), (-1, 0, 0)), AVANT: ((x0, y0, z0), (x1, y0, z0), (x0, y1, z0), (0, 0, -1)),
             GAUCHE: ((x1, y0, z0), (x1, y0, z1), (x1, y1, z0), (1, 0, 0)), ARRIERE: ((x1, y0, z1), (x0, y0, z1), (x1, y1, z1), (0, 0, 1))}
        for f, q in t.items():
            if self.faces & f and f in self.img:
                yield q, self.img[f]


def deplier(a, u, v, w, h, d, n=1):
    """Les six images d'une boîte dépliée à la façon de Minecraft (coin u, v et taille en points)."""
    u, v, w, h, d = [int(round(k)) for k in (u, v, w, h, d)]
    return {DESSUS: a[v:v + d, u + d:u + d + w], DESSOUS: a[v:v + d, u + d + w:u + d + 2 * w], DROITE: a[v + d:v + d + h, u:u + d],
            AVANT: a[v + d:v + d + h, u + d:u + d + w], GAUCHE: a[v + d:v + d + h, u + d + w:u + 2 * d + w], ARRIERE: a[v + d:v + d + h, u + 2 * d + w:u + 2 * d + 2 * w]}


def lire(f):
    return np.asarray(Image.open(f).convert("RGBA"), np.float32) / 255


def perso_du_jeu(dossier, nom):
    """Le corps 3D d'un joueur aujourd'hui (boîtes de CharacterModelSpec, atlas peint par SkinPainter), sorti par Export.java."""
    a, out = lire(f"{dossier}/{nom}_atlas.png"), []
    for b in json.load(open(f"{dossier}/{nom}.json")):
        out.append(Boite(b["os"], *b["b"], faces=b["faces"], img=deplier(a, *b["uv"]), piv=b["piv"], r=b["rot"], nom=b["nom"]))
    return out


def peau_de_joueur(f, couche=True):
    """Le modèle de joueur de Minecraft (12 boîtes, seconde couche gonflée) avec une peau 64 x 64 à n points par unité : zombies et PNJ d'aujourd'hui."""
    a = lire(f)
    k = a.shape[1] // 64
    T = [("head", -4, -8, -4, 8, 8, 8, (0, 0), (32, 0), .5), ("body", -4, 0, -2, 8, 12, 4, (16, 16), (16, 32), .25), ("right_arm", -3, -2, -2, 4, 12, 4, (40, 16), (40, 32), .25),
         ("left_arm", -1, -2, -2, 4, 12, 4, (32, 48), (48, 48), .25), ("right_leg", -2, 0, -2, 4, 12, 4, (0, 16), (0, 32), .25), ("left_leg", -2, 0, -2, 4, 12, 4, (16, 48), (0, 48), .25)]
    out = []
    for os, x, y, z, w, h, d, b, c, g in T:
        out.append(Boite(os, x, y, z, w, h, d, img=deplier(a, b[0] * k, b[1] * k, w * k, h * k, d * k)))
        if couche:
            out.append(Boite(os, x - g, y - g, z - g, w + 2 * g, h + 2 * g, d + 2 * g, img=deplier(a, c[0] * k, c[1] * k, w * k, h * k, d * k)))
    return out


def machoire_du_jeu(f, ouvre=.12):
    a = lire(f)
    k = a.shape[1] // 32
    return Boite("head", -3, -2, -4.35, 6, 2, 3, img=deplier(a, 0, 0, 6 * k, 2 * k, 3 * k), piv=(0, -1.6, -1.2), r=(ouvre, 0, 0))


# ------------------------------------------------------------------------------------------------ rendu
JOUR = dict(amb=(.50, .52, .56), cle=(.60, .56, .50), sens=(-.42, -.62, -.72), contre=(.16, .19, .25), sens2=(.85, -.25, .55), haut=.14, lueur=0.0)
NUIT = dict(amb=(.105, .125, .175), cle=(.10, .13, .20), sens=(-.42, -.62, -.72), contre=(.30, .40, .58), sens2=(.80, -.45, .50), haut=.05, lueur=1.0)


def rendre(boites, W, H, yaw=0., pitch=6., cadre=36., centre=(0, 8, 0), pose=None, lum=JOUR, ss=3, loin=95., buste=None, racine=None):
    """Image W x H (RGBA). cadre : hauteur vue en unités ; pose : {os: (rx, ry, rz[, dx, dy, dz])} ; buste : rotation du haut du corps autour des hanches."""
    pose = pose or {}
    w, h = W * ss, H * ss
    prof = np.full((h, w), 1e9, np.float32)
    col = np.zeros((h, w, 3), np.float32)
    plein = np.zeros((h, w), bool)
    cam = rot(np.radians(pitch), 0, 0) @ rot(0, np.radians(yaw), 0)
    f = h / cadre * loin
    c = np.asarray(centre, float)
    Rb = rot(*buste) if buste else np.eye(3)
    Rr, dr = (rot(*racine[:3]), np.array(racine[3:] or (0, 0, 0), float)) if racine else (np.eye(3), np.zeros(3))
    hanche = np.array([0, 12., 0])
    for b in boites:
        p = tuple(pose.get(b.os, (0, 0, 0))) + (0, 0, 0)
        Ro, po = rot(*p[:3]), np.array(PIVOTS[b.os], float) + p[3:6]
        Rl = rot(*b.r)
        haut = b.os in ("head", "body", "right_arm", "left_arm")

        def monde(q, vect=False):
            q = np.asarray(q, float)
            q = Rl @ q if vect else Rl @ (q - b.piv) + b.piv
            q = Ro @ q if vect else Ro @ q + po
            if haut:
                q = Rb @ q if vect else Rb @ (q - hanche) + hanche
            q = Rr @ q if vect else Rr @ (q - (0, 24, 0)) + (0, 24, 0) + dr
            return cam @ q if vect else cam @ (q - c)
        for (o, s, t, n), img in b.quads():
            O, S, T, N = monde(o), monde(s), monde(t), monde(n, True)
            A, B = S - O, T - O
            O = O + (0, 0, loin)
            if np.dot(N, O) >= 0:
                dos = True                              # vue de l'intérieur : dessinée quand même (sans tri des faces, comme en jeu), plus sombre
                N = -N
            else:
                dos = False
            P = np.array([O, O + A, O + B, O + A + B])
            sx, sy = w / 2 + f * P[:, 0] / P[:, 2], h / 2 + f * P[:, 1] / P[:, 2]
            x0, x1 = max(0, int(np.floor(sx.min()))), min(w, int(np.ceil(sx.max())) + 1)
            y0, y1 = max(0, int(np.floor(sy.min()))), min(h, int(np.ceil(sy.max())) + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            M = np.array([A, B, O]).T
            if abs(np.linalg.det(M)) < 1e-6:
                continue
            I = np.linalg.inv(M)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            dx, dy = (xx + .5 - w / 2) / f, (yy + .5 - h / 2) / f
            q = I[0, 0] * dx + I[0, 1] * dy + I[0, 2]
            r = I[1, 0] * dx + I[1, 1] * dy + I[1, 2]
            k = I[2, 0] * dx + I[2, 1] * dy + I[2, 2]
            with np.errstate(divide="ignore", invalid="ignore"):
                q, r, z = q / k, r / k, 1 / k
            ok = (q >= 0) & (q < 1) & (r >= 0) & (r < 1) & (z > 1) & (z < prof[y0:y1, x0:x1])
            if not ok.any():
                continue
            th, tw = img.shape[:2]
            iu = np.clip((q[ok] * tw).astype(int), 0, tw - 1)
            iv = np.clip((r[ok] * th).astype(int), 0, th - 1)
            tx = img[iv, iu]
            vis = tx[:, 3] > .1
            ii = np.nonzero(ok)
            ii = (ii[0][vis] + y0, ii[1][vis] + x0)
            Lk, L2 = np.array(lum["sens"]), np.array(lum["sens2"])
            Nn = N / np.linalg.norm(N)
            kk = max(0, Nn @ (Lk / np.linalg.norm(Lk)))
            k2 = max(0, Nn @ (L2 / np.linalg.norm(L2)))
            I0 = np.array(lum["amb"]) + kk * np.array(lum["cle"]) + k2 * np.array(lum["contre"]) + lum["haut"] * max(0, -Nn[1])
            if dos:
                I0 = I0 * .45
            t3 = tx[vis, :3]
            if b.lueur:
                I0 = np.maximum(I0, np.ones(3) * (1.0 if lum["lueur"] else .9))
            col[ii] = t3 * I0
            prof[ii] = z[ok][vis]
            plein[ii] = True
    a = plein.reshape(H, ss, W, ss).mean((1, 3))
    m = (col * plein[..., None]).reshape(H, ss, W, ss, 3).sum((1, 3)) / np.maximum(plein.reshape(H, ss, W, ss).sum((1, 3)), 1)[..., None]
    return Image.fromarray((np.clip(np.dstack([m, a]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


def faces(boites):
    return sum(b.nb() for b in boites)


# ------------------------------------------------------------------------------------------------ planches
POL = RACINE / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"


def pol(t, gras=False):
    return ImageFont.truetype(str(POL / ("dmsans_bold.ttf" if gras else "dmsans_medium.ttf")), t)


def fond(W, H, haut=(52, 57, 66), bas=(33, 36, 43), sol=None, ombres=(), centre=(.5, .42)):
    """Fond commun : dégradé calme, ombre douce sous les pieds [(x, y, demi-largeur)]."""
    y, x = np.mgrid[0:H, 0:W]
    k = np.clip(1.25 - 1.1 * np.hypot((x / W - centre[0]) * .8, y / H - centre[1]), .55, 1.3)[..., None]
    t = (y / H)[..., None]
    a = (np.array(haut) * (1 - t) + np.array(bas) * t) * k
    for sx, sy, l in ombres:
        e = ((x - sx) / l) ** 2 + ((y - sy) / (l * .20)) ** 2
        a *= (1 - .62 * np.clip(1 - e, 0, 1) ** .7)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def etiquette(d, xy, texte, p, c=(236, 238, 242), centre=False):
    x, y = xy
    if centre:
        x -= d.textlength(texte, font=p) / 2
    d.text((x, y), texte, font=p, fill=c)
