"""Scène : blocs de la carte autour d'un point, modèles cuits, petites versions des textures (mipmaps), ciel et image finale.

Repris du code du jeu : lumière et ciel d'Ambiance / CielHeraliz / Ciel (module monde), réglages des profils de Qualite
(module interface). Ce n'est pas une capture : ni zombies, ni décors animés, ni armes, ni interface."""
import colorsys
import math
from pathlib import Path

import numpy as np
from PIL import Image

from . import anvil
from . import moteur as M
from .modeles import DIRS, cuire, est_cube
from .ressources import proprietes, variantes

IDF = {n: i for i, n in enumerate(DIRS)}
# biome -> (température, humidité) : couleur du ciel, de l'herbe et des feuilles
BIOMES = {"plains": (0.8, 0.4), "beach": (0.8, 0.4), "river": (0.5, 0.5), "ocean": (0.5, 0.5), "deep_ocean": (0.5, 0.5), "desert": (2.0, 0.0),
          "savanna": (2.0, 0.0), "snowy_plains": (0.0, 0.5), "snowy_beach": (0.05, 0.3), "frozen_ocean": (0.0, 0.5)}
EMISSION = {"torch": 14, "wall_torch": 14, "lantern": 15, "soul_lantern": 10, "glowstone": 15, "sea_lantern": 15, "shroomlight": 15,
            "jack_o_lantern": 15, "campfire": 15, "end_rod": 14, "light": 15, "lava": 15, "fire": 15, "magma_block": 3, "beacon": 15}
LAMPES = ("lampe", "lampadaire", "neon", "ampoule", "lustre", "applique", "projecteur", "baril_feu", "guirlande")
DECOUPES = ("grass", "fern", "dead_bush", "poppy", "dandelion", "flower", "sapling", "torch", "rail", "ladder", "door", "vine", "wheat", "carrots",
            "potatoes", "beetroots", "cobweb", "sugar_cane", "lantern", "chain", "bush", "azalea", "roots", "sprouts", "fungus", "mushroom", "glass",
            "campfire", "bed", "kelp", "coral", "bamboo", "cactus", "lily", "plant", "allium", "orchid", "bluet", "tulip", "daisy", "peony", "lilac",
            "stem", "wart", "repeater", "comparator", "wire", "hopper", "grindstone", "spawner", "candle", "scaffolding", "dripleaf", "pointed",
            "lightning", "moss", "lichen", "hanging", "iron_bars", "rose")
AJOURES = ("glass", "ice", "slime", "honey", "spawner", "grillage", "pane", "bars", "mangrove_roots")


def charger_blocs(regions, cx, cz, r):
    """(identifiants [y, z, x], états de bloc, origine, biome le plus présent près du centre) d'un carré de carte."""
    x0, z0 = (cx - r) & ~15, (cz - r) & ~15
    n, m = ((cx + r) // 16 + 1) * 16 - x0, ((cz + r) // 16 + 1) * 16 - z0
    b, table, bio = np.zeros((384, m, n), np.uint16), {"minecraft:air": 0}, {}
    for rx in range(x0 >> 9, ((x0 + n - 1) >> 9) + 1):
        for rz in range(z0 >> 9, ((z0 + m - 1) >> 9) + 1):
            f = Path(regions) / ("r.%d.%d.mca" % (rx, rz))
            for px, pz, brut in anvil.troncons(f) if f.exists() else ():
                gx, gz = rx * 512 + px * 16 - x0, rz * 512 + pz * 16 - z0
                if not (0 <= gx < n and 0 <= gz < m):
                    continue
                for s in anvil.troncon(brut)["sections"]:
                    y = (s["Y"] + 4) * 16
                    a = anvil.blocs_section(s, table) if 0 <= y < 384 else None
                    if a is not None:
                        b[y:y + 16, gz:gz + 16, gx:gx + 16] = a.reshape(16, 16, 16)
                    for q in s.get("biomes", {}).get("palette", [])[:1]:
                        if abs(gx + x0 - cx) < 20 and abs(gz + z0 - cz) < 20:
                            bio[q] = bio.get(q, 0) + 1
    return b, sorted(table, key=table.get), (x0, -64, z0), max(bio, key=bio.get) if bio else "minecraft:plains"


# ------------------------------------------------------------------------------------------------ mipmaps
LIN = np.array([(c / 255 / 12.92) if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in range(256)])


def _srgb(l):
    v = np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(np.maximum(l, 1e-12), 1 / 2.4) - 0.055) * 255.0
    return np.clip(v + 0.5, 0, 255).astype(np.uint8)


def _moyenne(a, b):
    """Moyenne d'Embeddium : couleurs en lumière réelle, pesées par l'opacité."""
    aa, ab = a[..., 3].astype(int), b[..., 3].astype(int)
    la, lb, egal, s = LIN[a[..., :3]], LIN[b[..., :3]], aa == ab, np.maximum(aa + ab, 1)[..., None]
    rgb = _srgb(np.where(egal[..., None], (la + lb) * 0.5, la * (aa[..., None] / s) + lb * (ab[..., None] / s)))
    za, zb = (aa == 0) & ~egal, (ab == 0) & ~egal
    rgb = np.where(za[..., None], b[..., :3], np.where(zb[..., None], a[..., :3], rgb))
    al = np.where(za, ab >> 2, np.where(zb, aa >> 2, np.where(egal, aa, (aa + ab) >> 1)))
    return np.dstack([rgb, al]).astype(np.uint8)


def mips(a, n, nom):
    """L'image et ses n petites versions. Points transparents remplis de la couleur moyenne, sauf les feuilles (Embeddium)."""
    a = a.copy()
    vide = a[..., 3] == 0
    if n > 0 and "leaves" not in nom and vide.any() and not vide.all():
        w = a[..., 3][~vide].astype(float)
        a[vide] = [*_srgb((LIN[a[..., :3][~vide]] * w[:, None]).sum(0) / w.sum()), 0]
    out = [a]
    while len(out) <= n and min(out[-1].shape[:2]) >= 2 and not (out[-1].shape[0] % 2 or out[-1].shape[1] % 2):
        p = out[-1]
        out.append(_moyenne(_moyenne(p[0::2, 0::2], p[0::2, 1::2]), _moyenne(p[1::2, 0::2], p[1::2, 1::2])))
    return out


def _teinte(n, ti):
    """Teinte posée par le jeu : 0 aucune, 1 herbe, 2 feuilles, 3 bouleau, 4 épicéa (azalées : aucune)."""
    if ti < 0:
        return 0
    if n in ("grass_block", "grass", "fern", "tall_grass", "large_fern", "sugar_cane", "potted_fern", "couche_herbe", "couche_touffe"):
        return 1
    return {"birch_leaves": 3, "spruce_leaves": 4}.get(n, 2 if n in ("oak_leaves", "jungle_leaves", "acacia_leaves", "dark_oak_leaves",
                                                                     "mangrove_leaves", "vine") else 0)


class Scene:
    """detaille : graphismes « Détaillés » (feuilles à trous) ; sinon « Rapides » (feuilles pleines : profil Performance)."""

    def __init__(self, pile, regions, cx, cz, r=128, detaille=False, mip=2, carre=None):
        self.pile, self.detaille, self.mip = pile, detaille, mip
        self.b, self.noms, self.org, self.biome = carre or charger_blocs(regions, cx, cz, r)
        self._cuire()
        self.ciel = M.lumiere_ciel(self.b, self.s_opac)
        self.blocs = M.lumiere_blocs(self.b, self.s_opac, self.s_lum.astype(np.uint8)) if self.s_lum.any() else np.zeros_like(self.ciel)

    def _image(self, loc):
        if loc not in self.noms_tex:
            t = self.pile.texture(loc)
            if t is None:                                               # damier violet du jeu : texture manquante
                a = np.zeros((16, 16, 4), np.uint8)
                a[..., 3] = 255
                a[:8, :8] = a[8:, 8:] = (248, 0, 248, 255)
                if loc:
                    print("[rendu] texture manquante :", loc)
            self.noms_tex[loc] = len(self.textures)
            self.textures.append(mips(t[0] if t else a, self.mip, loc))
        return self.noms_tex[loc]

    def _cuire(self):
        P, n = self.pile, len(self.noms)
        ar = lambda t: np.zeros(n, t)  # noqa: E731
        self.s_nv, self.s_v0, self.s_wt, self.s_off, self.s_lum, self.s_verre = (ar(np.int64) for _ in range(6))
        self.s_full, self.s_op, self.s_eau = (ar(np.bool_) for _ in range(3))
        self.s_ao, self.s_opac = np.ones(n), ar(np.uint8)
        self.textures, self.noms_tex, V, Q = [], {}, [], []
        ombre = (0.5, 1.0, 0.8, 0.8, 0.6, 0.6)
        for i, k in enumerate(self.noms):
            nom, pr = proprietes(k)
            court = nom.split(":")[1]
            if court in ("air", "cave_air", "void_air", "barrier", "structure_void"):
                continue
            self.s_lum[i] = EMISSION.get(court, 0) if nom.startswith("minecraft") else 13 if any(m in court for m in LAMPES) else 0
            if pr.get("lit") == "false":
                self.s_lum[i] = 0
            if court == "light":
                self.s_lum[i] = int(pr.get("level", 15))
                continue
            if nom == "minecraft:water":
                self.s_eau[i], self.s_opac[i] = True, 1
                continue
            vs = variantes(P, k)
            if not vs:
                continue
            lots = [(p, [v]) for p, v in vs[0]] if len(vs) == 1 else [(1, [part[0][1] for part in vs])]
            feuilles, premier = court.endswith("leaves"), None
            self.s_v0[i], self.s_nv[i], self.s_wt[i] = len(V), len(lots), sum(p for p, _ in lots)
            for poids, vv in lots:
                q0, tous = len(Q), [q for v in vv for q in cuire(P, v["model"], v.get("x", 0), v.get("y", 0), v.get("uvlock", False))]
                premier = tous if premier is None else premier
                for q in tous:
                    p0, tri = q.p[0], np.allclose(q.p[2], q.p[3]) or np.linalg.norm(q.p[3] - q.p[0]) < 1e-6
                    a = 2 if tri else 3
                    e1, e2, du, dv = q.p[a] - p0, q.p[1] - p0, q.uv[a] - q.uv[0], q.uv[1] - q.uv[0]
                    c1, c2 = np.cross(e2, q.n), np.cross(q.n, e1)
                    d1, d2 = float(np.dot(e1, c1)), float(np.dot(e2, c2))
                    if abs(d1) < 1e-9 or abs(d2) < 1e-9:
                        continue
                    f, droit = IDF[q.face], float(np.abs(q.n).max()) > 0.9999
                    x, y, z = q.n
                    sh = 1.0 if not q.shade else ombre[f] if droit else min(x * x * 0.6 + y * y * ((3 + y) / 4) + z * z * 0.8, 1.0)
                    align = -1 if not droit else int(np.allclose(q.p[:, (1, 1, 2, 2, 0, 0)[f]], float(f in (1, 3, 5)), atol=1e-3))
                    if q.rt:
                        lay = {"solid": 0, "cutout": 1, "cutout_mipped": 2, "cutout_mipped_all": 2, "translucent": 3, "tripwire": 3}.get(str(q.rt).split(":")[-1], 1)
                    elif feuilles:
                        lay = 2 if self.detaille else 0
                    elif "stained_glass" in court or court in ("ice", "slime_block", "honey_block", "tinted_glass", "frosted_ice"):
                        lay = 3
                    elif court in ("grass_block", "iron_bars", "hopper", "chain") or court.endswith("_pane"):
                        lay = 2
                    else:
                        lay = 1 if not nom.startswith("minecraft:") or any(m in court for m in DECOUPES) else 0
                    Q.append((p0, c1 / d1, c2 / d2, q.n, q.uv[0], du, dv, self._image(q.tex), _teinte(court, q.teinte), IDF[q.cull] if q.cull else -1,
                              f, sh, bool(q.ao), align, tri, lay, q.em))
                V.append((poids, q0, len(Q) - q0))
            if est_cube(premier or []) and not feuilles and (court in ("packed_ice", "blue_ice") or not any(m in court for m in AJOURES)):
                trou = any(q.cull and abs(q.aire - 1) < 1e-3 and q.teinte < 0 and "sol/" not in q.tex and P.texture(q.tex)
                           and (P.texture(q.tex)[0][..., 3] < 20).mean() > 0.02 for q in premier)
                if not trou:
                    self.s_full[i] = self.s_op[i] = True
                    self.s_opac[i], self.s_ao[i] = 15, 0.2
            if feuilles:
                self.s_opac[i], self.s_ao[i] = 1, 0.2
            if "glass" in court:
                self.s_verre[i] = 1000 + sum(map(ord, nom))
            self.s_off[i] = 2 if court in ("grass", "fern") else int(court in ("tall_grass", "large_fern", "poppy", "dandelion", "bamboo"))
        self.v_w, self.v_q0, self.v_qn = (np.array([v[j] for v in V], np.int64) for j in range(3))
        types = [np.float64] * 7 + [np.int64] * 4 + [np.float64, np.bool_, np.int64, np.bool_, np.int64, np.int64]
        self.q = tuple(np.array([q[j] for q in Q], t) for j, t in enumerate(types))
        self.tex_eau = self._image("minecraft:block/water_still")
        self.tw, self.th = (np.array([t[0].shape[j] for t in self.textures], np.int64) for j in (1, 0))
        self.tnl = np.array([len(t) for t in self.textures], np.int64)
        self.toff, o, lot = np.zeros((len(self.textures), self.tnl.max() + 1), np.int64), 0, []
        for i, t in enumerate(self.textures):
            for l, m in enumerate(t):
                self.toff[i, l] = o
                lot.append(m.reshape(-1, 4))
                o += m.shape[0] * m.shape[1]
        self.td = np.concatenate(lot).astype(np.float32) / 255.0

    def teintes(self):
        t, h = (min(max(v, 0), 1) for v in BIOMES.get(self.biome.split(":")[-1], (0.8, 0.4)))
        i, j = int((1 - t) * 255), int((1 - h * t) * 255)
        g, f = (self.pile.texture("minecraft:colormap/" + c)[0][j, i, :3] / 255.0 for c in ("grass", "foliage"))
        return np.array([(1, 1, 1), g, f, np.array((0x80, 0xA7, 0x55)) / 255, np.array((0x61, 0x99, 0x61)) / 255, np.array((0x3F, 0x76, 0xE4)) / 255])

    def sol(self, x, z):
        """Hauteur du sol (premier bloc plein ou eau sous le ciel ; feuilles et herbe ignorées)."""
        ix, iz = math.floor(x) - self.org[0], math.floor(z) - self.org[2]
        pleins = np.flatnonzero((self.s_full | self.s_eau)[self.b[:, iz, ix]])
        return int(pleins[-1]) - 63 if len(pleins) else 64


# ------------------------------------------------------------------------------------------------ ambiance HeraliZ
def mix(a, b, t):
    return a + (b - a) * t


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Heure:
    """Heure du jour (6000 : midi) et couverture nuageuse (0..1) : mêmes calculs qu'Ambiance et CielHeraliz.
    lisible : PROPOSITION (pas dans le jeu), nuit bleutée où l'on distingue le sol même sans lune, lampes un peu plus chaudes."""

    def __init__(self, tick=6000, nuages=0.0, lune=1.0, lisible=False):
        self.lisible = lisible
        d = (tick / 24000.0 - 0.25) % 1.0
        self.jour = (d * 2.0 + 0.5 - math.cos(d * math.pi) / 2.0) / 3.0       # DimensionType.timeOfDay
        self.soleil, self.nuages, self.lune = math.cos(self.jour * 2 * math.pi), nuages, lune
        self.nuit = float(lisse(0, 1, (0.12 - self.soleil) / 0.42))
        self.clair = max(0.0, min(1.0, self.soleil * 2.0 + 0.5))

    def teinte(self, c):
        c = np.array(c, float)
        l = float(c @ (0.2126, 0.7152, 0.0722))
        sat = mix(mix(0.86, 0.45, self.nuages), 0.55, self.nuit)
        lum = mix(mix(0.97, 0.84, self.nuages), mix(0.42, 0.62, 1 - self.nuages) * mix(0.75, 1.0, self.lune), self.nuit)
        c = (l + (c - l) * sat) * lum
        return np.maximum(c, self.nuit * np.array([0.032, 0.050, 0.100])) if self.lisible else c

    def ciel(self, biome):
        f = max(-1.0, min(1.0, BIOMES.get(biome.split(":")[-1], (0.8, 0.4))[0] / 3.0))
        return np.array(colorsys.hsv_to_rgb(0.62222224 - f * 0.05, 0.5 + f * 0.1, 1.0)) * self.clair

    def leve(self):
        """Couleur du lever ou du coucher (r, v, b, force) ou None."""
        if abs(self.soleil) > 0.4:
            return None
        f = self.soleil / 0.4 * 0.5 + 0.5
        return f * 0.3 + 0.7, f * f * 0.7 + 0.2, 0.2, (1.0 - (1.0 - math.sin(f * math.pi)) * 0.99) ** 2

    def brouillard(self, biome, vue):
        fog = np.array([0xC0, 0xD8, 0xFF]) / 255.0 * (np.array([0.94, 0.94, 0.91]) * self.clair + (0.06, 0.06, 0.09))
        return self.teinte(mix(fog, self.ciel(biome), 1.0 - (0.25 + 0.75 * vue / 32.0) ** 0.25))

    def lumiere(self, scintille=1.5, gamma=0.5):
        """Carte 16 x 16 (ciel, blocs) avec CielHeraliz.adjustLightmapColors ; gamma 0,5 : luminosité par défaut."""
        f = max(0.0, min(1.0, self.soleil * 2.0 + 0.2)) * 0.8 + 0.2
        n = float(lisse(0, 1, (0.62 - f) / 0.38))
        nuit = mix(0.80, 1.05, self.lune) * mix(0.85, 1.0, 1 - self.nuages) if self.lisible else mix(0.08, 0.50, self.lune) * mix(0.6, 1.0, 1 - self.nuages)
        att, chaud = mix(mix(0.96, 0.88, self.nuages), nuit, n), 0.30 if self.lisible else 0.0
        br, out = np.array([(i / 15) / (4 - 3 * i / 15) for i in range(16)]), np.zeros((16, 16, 3))
        for i in range(16):
            for j in range(16):
                b, k = br[j] * scintille, br[i] * (f * 0.95 + 0.05) * att
                c = np.array([b, b * ((b * 0.6 + 0.4) * 0.6 + 0.4), b * (b * b * 0.6 + 0.4)])
                c = c * (1 + np.array([0.35, 0.18, -1.0]) * chaud * max(0.0, 1 - b))      # moins de bleu loin de la lampe, clarté gardée
                c = c + np.array([(f + (1 - f) * 0.35) * k * (1 - 0.12 * n)] * 2 + [k * (1 + 0.08 * n)]) * (1, 1 + 0.18 * n * self.lisible, 1)
                c = np.clip(c + (0.75 - c) * 0.04 * (1 - 0.8 * n), 0, 1)
                c = c + (1 - (1 - c) ** 4 - c) * gamma
                out[i, j] = np.clip(c + (0.75 - c) * 0.04, 0, 1)
        return out


def _lire(t, u, v):
    """Lecture bilinéaire d'une image (H, L, canaux) aux points (u, v) en pixels, sans sortir du bord."""
    H, L = t.shape[:2]
    x0, y0 = np.floor(u - 0.5).astype(int), np.floor(v - 0.5).astype(int)
    fx, fy = (u - 0.5 - x0)[..., None], (v - 0.5 - y0)[..., None]
    g = lambda y, x: t[np.clip(y, 0, H - 1), np.clip(x, 0, L - 1)]  # noqa: E731
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy


def ciel(D, h, biome, vue, fog, cam, pile, nuages=False):
    """Ciel de Ciel.java, D : direction de chaque point de l'écran ; nuages : nos nuages doux (coupés en Performance)."""
    y = D[..., 1]
    r = np.where(y > 1e-4, 16.0 * np.hypot(D[..., 0], D[..., 2]) / np.maximum(y, 1e-4), 1e9)
    c = mix(h.teinte(h.ciel(biome)), fog, lisse(0.0, vue * 16.0, np.where(r < 512, 16 + 496 * r / 512, 1e9))[..., None])
    lv = h.leve()
    if lv is not None:                                                   # éventail du lever et du coucher
        x = D[..., 0] * (-1.0 if math.sin(h.jour * 2 * math.pi) >= 0 else 1.0)
        k = np.where(x <= 0, 1.0, np.clip(np.tan(np.minimum(np.arctan2(np.hypot(y, D[..., 2]), x), 1.5)) / 1.2, 0, 1))
        c = mix(c, np.array(lv[:3]), (lv[3] * (1 - 0.55 * h.nuages) * (1 - k))[..., None])
    a = h.jour * 2 * math.pi                                             # soleil : image ajoutée au ciel
    ys, xs = y * math.cos(a) - D[..., 0] * math.sin(a), y * math.sin(a) + D[..., 0] * math.cos(a)
    t = pile.texture("heralisz_utils:environment/soleil")[0].astype(float) / 255
    u, v = (np.where(ys > 1e-3, q / np.maximum(ys, 1e-3) * 100 / 34.0, 9) * 0.5 + 0.5 for q in (xs, D[..., 2]))
    ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    p = _lire(t, np.where(ok, u, 0) * t.shape[1], np.where(ok, v, 0) * t.shape[0])
    c = np.clip(c + p[..., :3] * p[..., 3:4] * (ok * (1 - 0.9 * h.nuages))[..., None], 0, 1)
    if nuages:                                                           # nuages_doux.fsh : un carré à 250 de haut, 2 lectures
        t = pile.texture("heralisz_utils:environment/nuages")[0][..., :1].astype(float) / 255
        t = np.pad(t, ((1, 1), (1, 1), (0, 0)), mode="wrap")
        rayon, n = min(1150.0, max(320.0, vue * 16 * 1.7)), t.shape[0] - 2
        k = np.where(y > 1e-3, (250.0 - cam[1]) / np.maximum(y, 1e-3), 1e9)
        r = np.hypot(D[..., 0] * k, D[..., 2] * k)
        lx, lz = np.where(r < rayon, D[..., 0] * k, 0) + cam[0], np.where(r < rayon, D[..., 2] * k, 0) + cam[2]
        d = sum(p * _lire(t, (lx / e) % 1.0 * n + 1, (lz / e) % 1.0 * n + 1)[..., 0] for e, p in ((512, 0.68), (190, 0.32)))
        s = mix(0.66, 0.20, h.nuages)
        blanc = np.array([h.clair * 0.9 + 0.1, h.clair * 0.9 + 0.1, h.clair * 0.85 + 0.15]) * mix(1.0, 0.86, h.nuages)
        if lv is not None:
            blanc = mix(blanc, np.array([lv[0], lv[1] * 0.92, lv[2] * 0.88]), lv[3] * 0.5)
        al = lisse(s, s + 0.20, d) * (1 - lisse(rayon * 0.5, rayon, r)) * 0.92 * (r < rayon)
        c = mix(c, blanc * mix(1.04, 0.70, lisse(s, s + 0.45, d))[..., None], al[..., None])
    return np.clip(c, 0, 1)


def image(sc, cam, lacet, tangage, L=1920, H=1080, champ=70.0, heure=None, vue=6, doux=False, nuages=False):
    """Image (H, L, 3) en 0..1. Lacet et tangage de Minecraft (F3) ; vue en tronçons ; doux : lumière douce."""
    h = heure or Heure()
    a, b = math.radians(lacet), math.radians(tangage)
    av = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)])
    dr = np.array([-math.cos(a), 0.0, -math.sin(a)])
    ht = np.cross(dr, av)
    ty = math.tan(math.radians(champ) / 2)
    tx, far, fog = ty * L / H, vue * 16.0, h.brouillard(sc.biome, vue)
    debut, fin = mix(far * mix(0.62, 0.36, h.nuages), far * 0.10, h.nuit), mix(far, far * 0.88, h.nuit)
    img, prof, masque = np.zeros((H, L, 4)), np.full((H, L), 1e9), np.zeros((H, L), np.uint8)
    qtex, qbloc, t = np.full((H, L), -1, np.int32), np.zeros((H, L), np.int32), sc.teintes()
    M.rendre(L, H, np.array(cam, float), av, dr, ht, tx, ty, sc.b, np.array(sc.org, float), sc.ciel, sc.blocs, h.lumiere(),
             sc.s_nv, sc.s_v0, sc.s_wt, sc.s_full, sc.s_op, sc.s_ao, sc.s_eau, sc.s_off, sc.s_lum, sc.s_verre, sc.v_w, sc.v_q0, sc.v_qn, *sc.q,
             sc.td, sc.toff, sc.tw, sc.th, sc.tnl, t, sc.tex_eau, 1.0, t[5], 8 / 9, doux, debut, fin, fog, (vue + 1.5) * 16.0,
             img, prof, masque, qtex, qbloc)
    sc.vus = (qtex, qbloc)                                               # texture et bloc vus à chaque point (mesures)
    jj, ii = np.mgrid[0:H, 0:L]
    D = av + ((2 * (ii + 0.5) / L - 1) * tx)[..., None] * dr + ((1 - 2 * (jj + 0.5) / H) * ty)[..., None] * ht
    D /= np.linalg.norm(D, axis=-1, keepdims=True)
    return np.clip(img[..., :3] + img[..., 3:4] * ciel(D, h, sc.biome, vue, fog, cam, sc.pile, nuages), 0, 1)


def en_image(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
