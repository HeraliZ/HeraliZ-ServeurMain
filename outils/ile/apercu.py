#!/usr/bin/env python3
"""Aperçu commun : dessine un bâtiment de la nouvelle carte comme un joueur le verrait (textures et lumière du jeu), dehors, étage par étage et pièce par pièce.

    python $S/ile/apercu.py batiments/mairie.py mairie [--graine 3] [--vues dehors|etages|pieces|tout] [--sortie x.jpg] [--biome desert] [--nuit]
    python $S/ile/apercu.py fichier.npz                          un volume déjà enregistré
    python $S/ile/apercu.py batiments/mairie.py mairie --oeil "12.5,2.62,8.5,180,5"      points de vue choisis : x, y des yeux, z, lacet, tangage (; entre deux)

Lacet comme F3 : 0 sud (+z), 90 ouest, 180 nord, 270 est ; tangage positif : vers le bas ; yeux d'un joueur : plancher + 2,62 (on marche à plancher + 1).
En Python :  from apercu import scene, vue, coupe, planche, piece_vues ; sc = scene(v) ; im = vue(sc, (12.5, 2.62, 8.5), 180, 5) ; planche(v, "x.jpg")
Les props pas encore livrés sont des boîtes gris-bleu à la bonne taille (bande claire = devant) ; leur vrai modèle est pris dès qu'il existe dans
le dépôt ou dans $S/ile/props/assets/heraliz_decors/ (blockstates, models, textures)."""
import os
import lzma
import sys
S = "atelier"
VENV = S + "/b15_visuel/venv/bin/python"
try:
    import numba  # noqa: F401
except ImportError:                                                  # lancé avec un autre Python : on repart avec le bon
    if not os.environ.get("APERCU_VENV") and __name__ == "__main__":
        os.environ["APERCU_VENV"] = "1"
        os.execv(VENV, [VENV] + sys.argv)
    raise
os.environ.setdefault("NUMBA_CACHE_DIR", S + "/ile/cache/nb")
import argparse
import copy
import json
import math
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = Path("/home/user/HeraliZ-ServeurMain")
for _p in (str(DEPOT / "maquettes/visuel_23dec/outils"), str(ICI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

numba.set_num_threads(min(2, int(os.environ.get("FILS", "2"))))
from rendu import modeles as _Mo, moteur as M, ressources as _R, scene as Sc  # noqa: E402
import blocs as B  # noqa: E402

PROPS = ICI / "props/assets"
AIR = "minecraft:air"
YF = dict(south=0, west=90, north=180, east=270)
_v0, _c0, _p0, _t0, _T0 = _R.variantes, _Mo.cuire, _R.proprietes, Sc._teinte, Sc.Scene.teintes
_r0 = _Mo._resoudre


def _res(pile, loc):                                               # véhicules (framework:open_model) : boîtes rangées dans « components »
    e, t, ao, rt, lo = _r0(pile, loc)
    if e is None and lo is not None and "components" in lo:
        e = lo["components"]
    return e, t, ao, rt, lo


_Mo._resoudre = _res
_pile = None


def pile():
    global _pile
    if _pile is None:
        _pile = _R.Pile(S + "/b15_visuel/mc/jeu", [str(PROPS)] if PROPS.is_dir() else ())
    return _pile


# ------------------------------------------------------------------------------------------ modèles : conteneurs fins, boîtes provisoires, lits
_ix = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(ICI / "donnees/conteneurs_dessin.txt")}
_ma = np.frombuffer(lzma.decompress((ICI / "donnees/conteneurs_dessin.bin.xz").read_bytes()), ">f4").reshape(-1, 25).astype(np.float64)
PAGES = ["loot_hd", "loot_hd_civil", "loot_hd_usure", "loot_hd_t1a", "loot_hd_t1b", "loot_hd_t2b", "loot_hd_t3b", "loot_hd_t4b", "loot_hd_t56"]
COUL, _cid, _mem, _ext, _reel = [], {}, {}, {}, {}


def _couleur(c):
    k = tuple(int(round(min(max(v, 0), 1.3) * 24)) for v in c)
    if k not in _cid:
        _cid[k] = len(COUL)
        COUL.append([v / 24 for v in k])
    return 1000 + _cid[k]


def _tourner(p, f):
    x, z = p[:, 0] - .5, p[:, 2] - .5
    if f == "north":
        x, z = -x, -z
    elif f == "east":
        x, z = z.copy(), -x
    elif f == "west":
        x, z = -z, x.copy()
    p[:, 0], p[:, 2] = x + .5, z + .5
    return p


def _maille(nom, f):
    """Conteneur de loot fin (maillage allégé, exporté du code du jeu), tourné vers f."""
    a, b = _ix[nom]
    out = []
    for r in _ma[a:b]:
        q, fl = r[:20].reshape(4, 5), int(r[24])
        out.append(_Mo.Quad(_tourner(q[:, :3].copy(), f), q[:, 3:5], "heraliz_loot:block/" + PAGES[int(r[23])], _couleur(r[20:23]), None, not fl & 2, False,
                            "translucent" if fl & 1 else "cutout_mipped", 15 if fl & 2 else 0))
    return out


def _boite(lo, hi, f, tex, c, devant=None):
    """Boîte simple (repère du modèle : devant vers +z) ; devant : couleur de la face avant."""
    out, a, b = [], [v * 16 for v in lo], [v * 16 for v in hi]
    for face in _Mo.DIRS:
        p = np.array(_Mo._coins(face, a, b), float) / 16
        uv = np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float)
        out.append(_Mo.Quad(_tourner(p, f), uv, tex, _couleur(devant if devant is not None and face == "south" else c), None, True, True, "solid", 0))
    return out


GRIS = "minecraft:block/light_gray_concrete"


def _provisoire(nom, f, case):
    """Boîte gris-bleu d'un prop annoncé, à sa taille ; la case 0 porte tout."""
    if case:
        return []
    d = B.PREVUS.get(nom) or {}
    l, h, p = d.get("taille") or (1, 1, 1)
    n, c = (d.get("note") or "") + " " + nom, (0.62, 0.74, 0.92)
    lo, hi = [0.06, 0.0, 1 - p + 0.06], [l - 0.06, h - 0.06, 0.94]
    petit = l * h * p == 1
    if petit and any(k in n for k in ("à plat", "au_sol", "tombee", "au sol", "egout", "tapis", "renversee")):
        hi[1] = 0.08 if "à plat" in n or "au_sol" in n or "egout" in n else 0.4
    elif "tapis" in n and h == 1 and "convoyeur" not in n:
        hi[1] = 0.05
    elif any(k in n for k in ("plafond", "plafonnier", "scialytique", "goulotte", "hotte")):
        lo[1] = 0.8 if "hotte" not in n else 0.4
        hi[1] = 1.0
    elif any(k in n for k in ("mural", "murale", "miroir")) and "colonne" not in n:
        hi[2] = 1 - p + 0.35 if "placard" in n else 1 - p + 0.14
        lo[1], lo[2] = 0.35 if "placard" in n else 0.15, 1 - p
        hi[1] = h - (0.0 if "placard" in n else 0.1)
    elif any(k in nom for k in ("chaise", "tabouret", "lavabo", "toilettes", "borne", "poubelle", "plante", "pied_perf", "lampadaire", "mannequin", "panneau", "feu_", "parcmetre", "poteau", "pupitre_ecole")):
        lo[0], hi[0], lo[2], hi[2] = 0.2, l - 0.2, 1 - p + 0.2, 0.8
    elif any(k in nom for k in ("lit_", "baignoire", "table_basse", "canape", "matelas")) and h == 1:
        hi[1] = 0.6
    return _boite(lo, hi, f, GRIS, c, (0.95, 1.08, 1.25))


_LITS = {"white": (1.0, 0.98, 0.94), "light_gray": (.62, .62, .6), "gray": (.3, .31, .33), "black": (.12, .12, .13), "brown": (.42, .3, .2), "red": (.6, .16, .14), "orange": (.8, .45, .15),
         "yellow": (.85, .7, .25), "lime": (.45, .62, .2), "green": (.25, .36, .18), "cyan": (.15, .45, .48), "light_blue": (.4, .62, .78), "blue": (.2, .26, .5), "purple": (.4, .22, .5),
         "magenta": (.6, .3, .55), "pink": (.85, .55, .6)}


def _lit(nom, pr):
    """Lit de Minecraft (dessiné par une entité dans le jeu) : cadre et couverture. facing : vers la tête."""
    c, tete = _LITS.get(nom.split(":")[1][:-4], (1, 1, 1)), pr.get("part") == "head"
    f = {"south": "north", "north": "south", "east": "west", "west": "east"}[pr["facing"]]        # la tête est derrière
    q = _boite((0, .19, 0), (1, .36, 1), f, "minecraft:block/spruce_planks", (.9, .85, .8)) + _boite((0, .36, 0), (1, .56, 1), f, GRIS, c)
    if tete:
        q += _boite((.1, .56, .06), (.9, .64, .5), f, GRIS, (1.25, 1.22, 1.15))
    return q


def _connu(n):
    """Le vrai état de bloc existe-t-il (jeu, dépôt ou dossier des props) ?"""
    if n not in _reel:
        a, b = n.split(":")
        _reel[n] = pile().qui("%s/blockstates/%s.json" % (a, b)) is not None
    return _reel[n]


def _proprietes(k):
    return _p0(k.split("#")[0])


def _variantes(P, k):
    k, _, o = k.partition("#")
    n, pr = _p0(k)
    if n in B.FOUILLABLES:                                          # meuble à fouiller : même dessin que le prop
        q = B.FOUILLABLES[n]
        return _variantes(P, B.ecrire(q, {"facing": pr.get("facing", "south"), **({"case": "0"} if "case" in B.DEFS[q]["p"] else {})}) + ("#" + o if o else ""))
    if n.startswith("heraliz_loot:") and "facing" in pr:
        c = n[13:]
        v = [[(1, {"model": "@%s,%s" % (c, pr["facing"])})]] if c in _ix else [[(p, dict(q, y=(q.get("y", 0) + YF[pr["facing"]]) % 360)) for p, q in l] for l in _v0(P, k)]
    elif n.endswith("_bed") and n.startswith("minecraft:"):
        v = [[(1, {"model": "@lit:" + k})]]
    elif n in B.NEUFS and not _connu(n):                           # nouveau bloc de construction : un bloc proche en attendant sa texture
        q = B.decouper(B.NEUFS[n]["apercu"])[0]
        q = q if q in B.DEFS else "minecraft:stone"
        return _variantes(P, B.ecrire(q, {x: y for x, y in pr.items() if x in B.DEFS[q]["p"]}) + ("#" + o if o else ""))
    elif n not in ("minecraft:air",) and not _connu(n):
        v = [[(1, {"model": "@prevu:%s,%s,%s" % (n, pr.get("facing", "south"), pr.get("case", "0"))})]]
    else:
        v = _v0(P, k)
    if o:
        v = [[(p, dict(q, model=q["model"] + "#" + o)) for p, q in l] for l in v]
    return v


def _copie(x):
    y = _Mo.Quad.__new__(_Mo.Quad)
    for k in _Mo.Quad.__slots__:
        setattr(y, k, getattr(x, k))
    return y


def _cuire(P, m, rx=0, ry=0, uvlock=False, prof=0, brut=False):
    m, _, o = m.partition("#")
    k = (m, rx, ry, uvlock)
    if k not in _mem:
        if m.startswith("@lit:"):
            _mem[k] = _lit(*_p0(m[5:]))
        elif m.startswith("@prevu:"):
            n, f, c = m[7:].split(",")
            _mem[k] = _provisoire(n, f, int(c))
        elif m[0] == "@":
            _mem[k] = _maille(*m[1:].split(","))
        else:
            _mem[k] = _c0(P, m, rx, ry, uvlock, prof)
    q = _mem[k]
    if brut:
        return q
    if o or m[0] == "@":
        if o:
            d = np.array([float(t) for t in o.split(",")])
            q = [_copie(x) for x in q]
            for x in q:
                x.p, x.cull = x.p - d, None
        q = [x for x in q if (x.p.max(0) > -0.005).all() and (x.p.min(0) < 1.005).all()]     # seulement ce qui touche la case : rendu rapide
    return q




def _couper(P, m, rx=0, ry=0, uvlock=False, prof=0, brut=False):
    """Faces non carrées des modèles OBJ (arcs, lanternes) : coupées en deux triangles, sinon le moteur les dessine avec des trous."""
    out = []
    for q in _cuire(P, m, rx, ry, uvlock, prof, brut):
        p = q.p
        if len(p) == 4 and not np.allclose(p[2], p[3]) and not np.allclose(p[3], p[0]) and np.abs(p[0] + p[2] - p[1] - p[3]).max() > 1e-4:
            for t in ((0, 1, 2, 2), (0, 2, 3, 3)):
                if np.allclose(p[t[0]], p[t[1]]) or np.allclose(p[t[1]], p[t[2]]) or np.allclose(p[t[0]], p[t[2]]):
                    continue
                r = _copie(q)
                r.p, r.uv = p[list(t)], q.uv[list(t)]
                out.append(r)
        else:
            out.append(q)
    return out


Sc.variantes, Sc.cuire, Sc.proprietes = _variantes, _couper, _proprietes
Sc._teinte = lambda n, ti: ti - 1000 + 6 if ti >= 1000 else _t0(n, ti)
Sc.Scene.teintes = lambda s: np.concatenate([_T0(s), np.array(COUL).reshape(-1, 3)])


def etendue(e):
    """Boîte du modèle d'un état (en blocs), None s'il n'en a pas."""
    if e not in _ext:
        q = [c for l in _variantes(pile(), e) for p, v in l[:1] for c in _cuire(pile(), v["model"], v.get("x", 0), v.get("y", 0), brut=True)]
        a = np.concatenate([c.p for c in q]) if q else None
        _ext[e] = None if a is None else (a.min(0), a.max(0))
    return _ext[e]


# ------------------------------------------------------------------------------------------ scène
SANS = ("minecraft:air", "minecraft:cave_air", "minecraft:light", "minecraft:barrier", "minecraft:structure_void", "heraliz_loot:partie")


class Scene(Sc.Scene):
    """b [y, z, x] et ses noms, l'air en 0 ; les grands modèles sont prolongés dans les cases vides voisines (sinon coupés à un bloc)."""

    def __init__(self, b, noms, org, biome="minecraft:plains", mip=2):
        b, noms = b.copy(), list(noms)
        t = {k: i for i, k in enumerate(noms)}
        pres, vide, grands = np.flatnonzero(np.bincount(b.ravel(), minlength=len(noms))), {0}, []
        for i in pres:
            k = noms[i]
            n = k.split("[")[0]
            if n in SANS:
                vide.add(int(i))
                continue
            if n.startswith("minecraft:") and not n.endswith(("_bed", "bell")):
                continue
            x = etendue(k)
            if x is None:
                vide.add(int(i))
                continue
            lo, hi = np.floor(x[0] + 0.02).astype(int), np.ceil(x[1] - 0.02).astype(int) - 1
            if (lo < 0).any() or (hi > 0).any():
                grands.append((i, k, lo, hi))
        neuf = b.copy()
        for i, k, lo, hi in grands:
            for y, z, x in np.argwhere(b == i):
                for dx in range(max(lo[0], -5), min(hi[0], 5) + 1):
                    for dy in range(max(lo[1], -3), min(hi[1], 5) + 1):
                        for dz in range(max(lo[2], -5), min(hi[2], 5) + 1):
                            Y, Z, X = y + dy, z + dz, x + dx
                            if (dx or dy or dz) and 0 <= Y < b.shape[0] and 0 <= Z < b.shape[1] and 0 <= X < b.shape[2] and int(neuf[Y, Z, X]) in vide:
                                n = "%s#%d,%d,%d" % (k, dx, dy, dz)
                                if n not in t:
                                    t[n] = len(noms)
                                    noms.append(n)
                                neuf[Y, Z, X] = t[n]
        self.pile, self.detaille, self.mip = pile(), False, mip
        self.b, self.noms, self.org, self.biome = neuf, noms, org, biome
        self._cuire()
        self.eclairer()

    def eclairer(self, mini=0):
        """mini : clarté minimale partout (pour voir une pièce sans lampe) ; 0 : comme dans le jeu."""
        self.ciel = M.lumiere_ciel(self.b, self.s_opac)
        self.blocs = M.lumiere_blocs(self.b, self.s_opac, self.s_lum.astype(np.uint8)) if self.s_lum.any() else np.zeros_like(self.ciel)
        if mini:
            self.blocs = np.maximum(self.blocs, np.uint8(mini))
        return self

    def clair(self, mini=9):
        s = copy.copy(self)
        s.blocs = np.maximum(self.blocs, np.uint8(mini))
        return s


SOLS = {"plains": ("grass_block", "dirt"), "desert": ("sand", "sandstone"), "snowy_plains": ("snow_block", "dirt")}


def scene(v, biome="plains", marge=None, rue=True):
    """Scène d'un Volume (ou du chemin d'un .npz), posé sur une pelouse, avec un trottoir et une chaussée devant la façade sud."""
    if isinstance(v, (str, Path)):
        f = np.load(v, allow_pickle=False)
        b, pal, cave = f["b"], [str(p) for p in f["palette"]], -int(f["origine"][1])
        rien = {int(i) for i in f["rien"]}
        a = np.zeros(b.shape, np.uint16)
        for i, k in enumerate(pal):
            if i not in rien:
                a[b == i] = B.ID(k)
    else:
        a, cave = v.a, v.cave
    H, P, L = a.shape
    m = marge or int(26 + max(L, P) * 0.75 + H * 0.35)
    u = np.unique(a)
    noms, t = [AIR], {AIR: 0}

    def nid(k):
        if k not in t:
            t[k] = len(noms)
            noms.append(k)
        return t[k]
    lut = np.zeros(int(u.max()) + 1, np.uint16)
    for i in u:
        lut[i] = nid(B.NOMS[i] or AIR)
    haut, terre = (B.etat(k) for k in SOLS.get(biome, SOLS["plains"]))
    s = np.zeros((H + 6, P + 2 * m, L + 2 * m), np.uint16)
    s[:cave] = nid(terre)
    s[cave] = nid(haut)
    if rue:
        z = m + P
        s[cave, z:z + 3] = nid("minecraft:smooth_stone")
        s[cave, z + 3:z + 11] = nid("minecraft:black_wool")
        s[cave, z + 7, ::1] = nid("minecraft:black_wool")
        for x in range(0, s.shape[2], 6):
            s[cave, z + 7, x:x + 3] = nid("heraliz_decors:marquage_blanc")
        s[cave, z + 11:z + 14] = nid("minecraft:smooth_stone")
    w = a != 0
    s[:H, m:m + P, m:m + L][w] = lut[a][w]
    sc = Scene(s, noms, (-m, -cave, -m), "minecraft:" + biome)
    sc.boite = (0, -cave, 0, L, H - cave, P)
    return sc


def coupe(sc, y):
    """La même scène sans rien à partir de la hauteur y (étage vu d'en haut)."""
    s = copy.copy(sc)
    s.b = sc.b.copy()
    s.b[max(1, int(y) - sc.org[1]):] = 0
    return s.eclairer(4)


def vue(sc, oeil, lacet, tangage, L=960, H=540, champ=70, heure=6000, distance=9, sur=1.4):
    """Image de la scène depuis un point (x, y des yeux, z)."""
    a = Sc.image(sc, tuple(map(float, oeil)), lacet, tangage, int(L * sur), int(H * sur), champ, Sc.Heure(heure), distance)
    im = Sc.en_image(a)
    return im.resize((L, H), Image.LANCZOS) if sur != 1 else im


# ------------------------------------------------------------------------------------------ cadrages
def _dir(la, ta):
    a, b = math.radians(la), math.radians(ta)
    av = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)])
    dr = np.array([-math.cos(a), 0.0, -math.sin(a)])
    return av, dr, np.cross(dr, av)


def cadrer(boite, la, ta, champ, ratio, air=1.04):
    """Position de la caméra pour que toute la boîte (x0, y0, z0, x1, y1, z1) tienne dans l'image."""
    x0, y0, z0, x1, y1, z1 = map(float, boite)
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    pts = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]) - c
    av, dr, ht = _dir(la, ta)
    ty = math.tan(math.radians(champ) / 2)
    tx = ty * ratio
    a, d, h = pts @ av, pts @ dr, pts @ ht
    # recentrage : on décale la caméra dans son plan jusqu'à équilibrer les bords
    dx = dy = 0.0
    dist = 1.0
    for _ in range(30):
        dist = max((np.abs(d - dx) / tx - a).max(), (np.abs(h - dy) / ty - a).max()) * air
        e = a + dist
        gx, gy = (d - dx) / e, (h - dy) / e
        dx += (gx.max() + gx.min()) / 2 * dist * 0.5
        dy += (gy.max() + gy.min()) / 2 * dist * 0.5
    return tuple(c - av * dist + dr * dx + ht * dy)


def utile(v):
    """Boîte des blocs vraiment bâtis au-dessus du sol (sans pelouse ni arbres)."""
    a = v.a[v.cave:]
    u = [int(i) for i in np.unique(a) if i > 1 and not any(k in B.NOMS[i] for k in ("leaves", "_log", "grass", "fern", "dirt", "flower", ":sand", "gravel", "podzol", "vine"))]
    w = np.argwhere(np.isin(a, u))
    if not len(w):
        return 0, 0, 0, v.l, v.h, v.p
    p0, p1 = w.min(0), w.max(0) + 1
    return p0[2], 0, p0[1], p1[2], p1[0], p1[1]


def facade(sc, b, la, L, H, heure=6000, champ=75):
    """Une façade à hauteur d'yeux : la: 180 (façade sud, vue de la rue), 0 (arrière), 90, 270."""
    x0, y0, z0, x1, y1, z1 = b
    ns = la % 180 == 0
    l, h = (x1 - x0, y1) if ns else (z1 - z0, y1)
    tv = math.radians(champ) / 2
    d = max(l / 2 * 1.08 / (math.tan(tv) * L / H), 4.5)
    while math.atan2(h * 1.06 - 1.62, d) + math.atan2(1.62, d) > 2 * tv * 0.94:
        d += 0.5
    ta = -math.degrees((math.atan2(h * 1.06 - 1.62, d) - math.atan2(1.62 + 0.4, d)) / 2)
    a = math.radians(la)
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    r = (z1 - z0) / 2 if ns else (x1 - x0) / 2
    d = min(d, -sc.org[2] - 3)
    o = (cx + math.sin(a) * (r + d) - (l * 0.10 if la == 180 else 0), 2.62, cz - math.cos(a) * (r + d))
    return vue(sc, o, la + (4 if la == 180 else 0), ta, L, H, champ, heure, 14)


def dehors(sc, v, L=796, H=480, heure=6000, arriere=False):
    """[(titre, image)] : angle avant, angle arrière, façade à hauteur d'yeux [, façade arrière]."""
    b, out = utile(v), []
    for t, la, ta in (("Angle avant", 215, 17), ("Angle arrière", 40, 24)):
        out.append((t, vue(sc, cadrer(b, la, ta, 55, L / H, 1.06), la, ta, L, H, 55, heure, 14)))
    out.append(("Façade, à hauteur d'yeux", facade(sc, b, 180, L, H, heure)))
    if arriere:
        out.append(("Arrière, à hauteur d'yeux", facade(sc, b, 0, L, H, heure)))
    return out


def niveaux(v, mini=6, au_plus=9):
    """Hauteurs des planchers où l'on marche (d'après controler), du bas vers le haut, étages identiques une seule fois."""
    n = _debout(v).sum((1, 2))
    pris = []
    for y in np.argsort(-n):
        if n[y] >= max(mini, n.max() * 0.06) and all(abs(int(y) - q) > 2 for q in pris):
            pris.append(int(y))
    out, vus = [], []
    for y in sorted(pris):
        s = v.a[y:y + 2]
        if any(q.shape == s.shape and (q != s).mean() < 0.004 for q in vus):
            continue
        vus.append(s)
        out.append(y - 1 - v.cave)
    return out[:au_plus]


def _debout(v):
    """Cases atteintes à pied, avec un appui (là où un joueur se tient)."""
    if not hasattr(v, "vu"):
        v.controler(False)
    d = np.zeros(len(B.NOMS), bool)
    for i in np.unique(v.a):
        if i > 1:
            d[i] = B.DEFS[B.base(int(i))]["dur"]
    A = d[v.a]
    s = v.vu.copy()
    s[1:] &= A[:-1]
    s[0] = False
    return s


def etages(sc, v, L=796, H=480):
    """[(titre, image)] : chaque plancher vu d'en haut en biais, tout ce qui dépasse plancher + 2 enlevé."""
    out, deb = [], _debout(v)
    for y in niveaux(v):
        w = np.argwhere(deb[max(0, y + 1 + v.cave)])
        w0, w1 = w.min(0), w.max(0)
        b = (max(0, w0[1] - 2), y, max(0, w0[0] - 2), min(v.l, w1[1] + 3), y + 2, min(v.p, w1[0] + 3))
        s = coupe(sc, y + 3)
        o = cadrer(b, 180, 60, 26, L / H, 1.03)
        t = "Rez-de-chaussée" if y == 0 else "Sous-sol (plancher %d)" % y if y < 0 else "Plancher à %d" % y
        out.append((t, vue(s, o, 180, 60, L, H, 26, 6000, 60, 1.6)))
    return out


@njit(cache=True)
def _portees(mur, zs, xs, n):
    """Longueur vue dans n directions depuis chaque point (plan à hauteur des yeux) ; négative si le regard sort du volume (dehors)."""
    Z, X = mur.shape
    r = np.zeros((len(zs), n), np.float32)
    for i in range(len(zs)):
        for k in range(n):
            a = 2 * math.pi * k / n
            dx, dz = -math.sin(a) * 0.25, math.cos(a) * 0.25
            x, z, d = xs[i] + .5, zs[i] + .5, 0.0
            while d < 30:
                x += dx
                z += dz
                d += 0.25
                a_, b_ = int(math.floor(z)), int(math.floor(x))
                if a_ < 0 or b_ < 0 or a_ >= Z or b_ >= X:
                    d = -d
                    break
                if mur[a_, b_]:
                    break
            r[i, k] = d
    return r


def piece_vues(v, au_plus=12, mini=7):
    """Points de vue d'intérieur : une photo par pièce, prise du coin d'où l'on voit le plus. [(titre, (x, y yeux, z), lacet, tangage, surface)]"""
    deb = _debout(v)
    dur, porte = np.zeros(len(B.NOMS), bool), np.zeros(len(B.NOMS), bool)
    for i in np.unique(v.a):
        if i > 1:
            n = B.base(int(i))
            porte[i] = "hinge" in B.DEFS[n]["p"]
            dur[i] = (B.DEFS[n]["dur"] and not any(k in n for k in ("pane", "bars", "grillage", "garde_corps", "balustrade", "fence", "chair", "chaise"))) or porte[i]
    A, F = dur[v.a], porte[v.a]
    out = []
    for y in range(1, deb.shape[0] - 2):
        m = deb[y] & ~F[y]
        if m.sum() < mini:
            continue
        toit = A[y + 2:min(A.shape[0], y + 14)].any(0)                # seulement sous un toit
        m &= toit
        yeux = A[y + 1]
        # passages d'un bloc entre deux murs : ils séparent les pièces
        g = np.pad(yeux, 1, constant_values=True)
        etroit = (g[1:-1, :-2] & g[1:-1, 2:]) | (g[:-2, 1:-1] & g[2:, 1:-1])
        lab = np.zeros(m.shape, np.int32)
        k = 0
        for z, x in np.argwhere(m & ~etroit):
            if lab[z, x]:
                continue
            k += 1
            pile_, lab[z, x] = [(z, x)], k
            while pile_:
                c, a = pile_.pop()
                for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    p, q = c + dz, a + dx
                    if 0 <= p < m.shape[0] and 0 <= q < m.shape[1] and m[p, q] and not etroit[p, q] and not lab[p, q]:
                        lab[p, q] = k
                        pile_.append((p, q))
        for i in range(1, k + 1):
            w = np.argwhere(lab == i)
            if len(w) < mini:
                continue
            c = w if len(w) < 90 else w[np.linspace(0, len(w) - 1, 90).astype(int)]
            r = _portees(yeux, c[:, 0].astype(np.int64), c[:, 1].astype(np.int64), 48)
            if (r < 0).mean() > 0.3:                                  # dehors, sous un balcon ou un auvent
                continue
            r = np.abs(r)
            f = np.concatenate([r, r], 1)
            note = np.stack([(np.minimum(f[:, j:j + 11], 14) ** 1.6).sum(1) for j in range(48)], 1)      # un éventail de 80 degrés
            j = np.unravel_index(note.argmax(), note.shape)
            z, x = c[j[0]]
            la = (j[1] + 5) * 360 / 48 % 360
            a = math.radians(la)
            rec = min(0.32, r[j[0], int(round((la + 180) % 360 / 7.5)) % 48] - 0.3)
            out.append((len(w), (x + .5 + math.sin(a) * rec, y - v.cave + 1.62, z + .5 - math.cos(a) * rec), la, y - 1 - v.cave))
    out.sort(key=lambda e: -e[0])
    out = out[:au_plus]
    out.sort(key=lambda e: (e[3], -e[0]))
    return [("Pièce de %d m², plancher %d" % (n, y), o, la, 12, n) for n, o, la, y in out]


def pieces(sc, v, L=528, H=330, au_plus=12, vraie=False):
    s = sc if vraie else sc.clair(8)
    return [(t, vue(s, o, la, ta, L, H, 82, 6000, 8)) for t, o, la, ta, _ in piece_vues(v, au_plus)]


# ------------------------------------------------------------------------------------------ planche
_POL = DEPOT / "launcher/app/assets/fonts"


def police(t, gras=True):
    f = _POL / "DMSans-Regular.ttf"
    return ImageFont.truetype(str(f if not gras and f.is_file() else _POL / "DMSans-Bold.ttf"), t)


def cartouche(im, t, taille=17):
    d = ImageDraw.Draw(im, "RGBA")
    p = police(taille)
    d.rectangle((8, 8, 8 + d.textlength(t, font=p) + 18, 8 + taille * 1.55), fill=(24, 26, 30, 205))
    d.text((17, 8 + taille * 0.78), t, font=p, fill=(240, 242, 245), anchor="lm")
    return im


def assembler(lignes, sortie, titre="", sous="", largeur=1600, qualite=88, maxi=2_400_000):
    """lignes : [[(titre, image), ...], ...] ; planche JPEG d'au plus `maxi` octets."""
    F, e = (24, 26, 30), 6
    r = []
    for l in lignes:
        w = sum(i.width for _, i in l) + e * (len(l) - 1)
        k = largeur / w if len(l) > 1 and abs(w - largeur) < 60 else 1
        r.append([(t, i if k == 1 else i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)) for t, i in l])
    h0 = 74 if titre else 0
    im = Image.new("RGB", (largeur, h0 + sum(max(i.height for _, i in l) + e for l in r)), F)
    if titre:
        d = ImageDraw.Draw(im)
        d.text((18, 26), titre, font=police(28), fill=(240, 242, 245), anchor="lm")
        d.text((18, 56), sous, font=police(16, False), fill=(165, 171, 181), anchor="lm")
    y = h0
    for l in r:
        x = 0
        for t, i in l:
            im.paste(cartouche(i.copy(), t), (x, y))
            x += i.width + e
        y += max(i.height for _, i in l) + e
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    while True:
        im.save(sortie, quality=qualite, optimize=True, progressive=True)
        if os.path.getsize(sortie) < maxi or qualite <= 60:
            return im
        qualite -= 6


def _par(l, n):
    return [l[i:i + n] for i in range(0, len(l), n)]


def planche(v, sortie, vues="tout", titre=None, biome="plains", nuit=False, defauts=None, sc=None):
    """Planche complète d'un Volume. Renvoie la scène (pour d'autres vues)."""
    if defauts is None:
        defauts = v.controler(False)
    sc = sc or scene(v, biome)
    L = []
    r = etages(sc, v) if vues in ("etages", "tout") else []
    if vues in ("dehors", "tout"):
        r = dehors(sc, v, heure=13500 if nuit else 6000, arriere=len(r) % 2 == 0) + r
    L += _par(r, 2)
    if vues in ("pieces", "tout"):
        L += _par(pieces(sc, v), 3)
    b = v.bilan()
    assembler([l for l in L if l], sortie, titre or v.nom or "Volume", "%d x %d m, %d de haut%s ; %d blocs ; %d conteneurs %s ; %s" % (
        v.l, v.p, v.h, ", cave de %d" % v.cave if v.cave else "", b["blocs"], b["conteneurs"], " ".join("%s:%d" % q for q in b["niveaux"].items()),
        "aucun défaut" if not defauts else "%d défaut(s) à corriger" % len(defauts)))
    return sc


# portes à carte (modèle spécial du mod bunker) : dessinées par l'aide de l'équipe des bunkers
try:
    sys.path.insert(0, str(ICI / "batiments"))
    import _portes_apercu
    _portes_apercu.brancher(sys.modules[__name__])
except Exception as _e:  # noqa: BLE001
    print("[aperçu] portes à carte pas dessinées :", _e)


# ------------------------------------------------------------------------------------------ modèles OBJ
# 24/12, à l'attention de villes_est : ajouté par l'équipe des props d'extérieur, avec l'accord du coordinateur. rendu_obj.py remplace la classe Scene et complète
# le moteur : ombre cuite dans la couleur des sommets (palmiers), palmes et auvents qui se croisent dans une même case, ombre de face du vrai jeu, matières lumineuses.
# Rien d'autre ne change (mêmes fonctions, mêmes images à 0,3 % près sur une maison, scène un peu plus rapide). En cas de souci : enlever ces six lignes.
try:
    import rendu_obj  # noqa: E402
    rendu_obj.brancher(sys.modules[__name__])
except Exception as _e:
    print("[aperçu] rendu_obj non branché :", _e)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fichier")
    ap.add_argument("nom", nargs="?")
    ap.add_argument("--graine", type=int, default=0)
    ap.add_argument("--vues", default="tout", choices=("dehors", "etages", "pieces", "tout", "aucune"))
    ap.add_argument("--sortie")
    ap.add_argument("--biome", default="plains", choices=tuple(SOLS))
    ap.add_argument("--nuit", action="store_true")
    ap.add_argument("--oeil", help="x,y,z,lacet,tangage[,champ] ; plusieurs séparés par ;")
    ap.add_argument("--vraie-lumiere", action="store_true", help="intérieurs avec la seule lumière du jeu")
    o = ap.parse_args()
    t0 = time.time()
    f = Path(o.fichier)
    f = f if f.exists() else ICI / o.fichier
    if f.suffix == ".npz":
        sc = scene(f, o.biome)
        d = np.load(f)
        pal, b = [str(p) for p in d["palette"]], d["b"]
        w = np.argwhere(b != (pal.index(AIR) if AIR in pal else 0))
        p0, p1, c = w.min(0), w.max(0) + 1, -int(d["origine"][1])
        bo = (p0[2], max(0, p0[0] - c), p0[1], p1[2], p1[0] - c, p1[1])
        im = [("Angle %d" % la, vue(sc, cadrer(bo, la, 20, 55, 796 / 448, 1.06), la, 20, 796, 448, 55, 6000, 14)) for la in (215, 145, 40, 320)]
        assembler(_par(im, 2), o.sortie or str(ICI / "sorties" / (f.stem + ".jpg")), f.stem)
        return 0
    import registre as R
    R.charger([f])
    if not o.nom or o.nom not in R.TOUS:
        print("bâtiments de ce fichier :", ", ".join(R.TOUS) or "aucun")
        return 1
    v = R.construire(o.nom, o.graine)
    t1 = time.time()
    print("[%s] %s" % (o.nom, json.dumps(v.bilan(), ensure_ascii=False)))
    d = v.controler(True)
    print("[%s] %s" % (o.nom, "aucun défaut" if not d else "%d défaut(s)" % len(d)))
    if o.vues != "aucune" or o.oeil:
        out = o.sortie or str(ICI / "sorties" / ("%s_%d.jpg" % (o.nom, o.graine)))
        if o.oeil:
            sc = scene(v, o.biome)
            sc = sc if o.vraie_lumiere or o.nuit else sc.clair(7)
            V = [tuple(map(float, q.split(","))) for q in o.oeil.split(";") if q.strip()]
            assembler(_par([("%.1f %.1f %.1f  %d/%d" % q[:5], vue(sc, q[:3], q[3], q[4], 796, 448, q[5] if len(q) > 5 else 75, 13500 if o.nuit else 6000, 12)) for q in V], 2), out, o.nom)
        else:
            planche(v, out, o.vues, "%s (variante %d)" % (o.nom, o.graine), o.biome, o.nuit, d)
        print("[%s] %s  (construit en %.1f s, dessiné en %.1f s)" % (o.nom, out, t1 - t0, time.time() - t1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
