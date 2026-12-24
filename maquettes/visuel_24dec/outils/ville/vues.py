"""Vues de la vraie carte pour les textures des villes : morceaux de carte (gardés en cache), points de rue et d'intérieur,
image brute avec, pour chaque point de l'écran, la texture, le bloc et le côté vus. Le rendu est celui de l'étude du 23/12
(maquettes/visuel_23dec/outils/rendu) : couleurs et lumière du jeu, hors du jeu."""
import json
import math
import random
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT / "maquettes/visuel_23dec/outils"))
from rendu import anvil, moteur as M, scene as S  # noqa: E402
from rendu.modeles import DIRS  # noqa: E402
from rendu.ressources import Pile  # noqa: E402,F401


def charger(regions, cx, cz, r=112, cache=None):
    """Comme scene.charger_blocs, mais ne déplie que les tronçons utiles ; cache : dossier où garder le résultat."""
    f = Path(cache) / ("c_%d_%d_%d.npz" % (cx, cz, r)) if cache else None
    if f and f.exists():
        d = np.load(f, allow_pickle=False)
        return d["b"], [str(n) for n in d["n"]], tuple(int(v) for v in d["o"]), str(d["bio"])
    x0, z0 = (cx - r) & ~15, (cz - r) & ~15
    n, m = ((cx + r) // 16 + 1) * 16 - x0, ((cz + r) // 16 + 1) * 16 - z0
    b, table, bio = np.zeros((384, m, n), np.uint16), {"minecraft:air": 0}, {}
    for rx in range(x0 >> 9, ((x0 + n - 1) >> 9) + 1):
        for rz in range(z0 >> 9, ((z0 + m - 1) >> 9) + 1):
            g = Path(regions) / ("r.%d.%d.mca" % (rx, rz))
            if not g.exists():
                continue
            d = g.read_bytes()
            for i in range(1024):
                gx, gz = rx * 512 + (i & 31) * 16 - x0, rz * 512 + (i >> 5) * 16 - z0
                if not (0 <= gx < n and 0 <= gz < m):
                    continue
                o = ((d[4 * i] << 16) | (d[4 * i + 1] << 8) | d[4 * i + 2]) * 4096
                if not o:
                    continue
                k = struct.unpack_from(">i", d, o)[0]
                brut = zlib.decompress(d[o + 5:o + 4 + k])
                for s in anvil.troncon(brut)["sections"]:
                    y = (s["Y"] + 4) * 16
                    a = anvil.blocs_section(s, table) if 0 <= y < 384 else None
                    if a is not None:
                        b[y:y + 16, gz:gz + 16, gx:gx + 16] = a.reshape(16, 16, 16)
                    for q in s.get("biomes", {}).get("palette", [])[:1]:
                        if abs(gx + x0 - cx) < 20 and abs(gz + z0 - cz) < 20:
                            bio[q] = bio.get(q, 0) + 1
    r_ = b, sorted(table, key=table.get), (x0, -64, z0), max(bio, key=bio.get) if bio else "minecraft:plains"
    if f:
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, b=r_[0], n=np.array(r_[1]), o=np.array(r_[2]), bio=r_[3])
    return r_


class Scene(S.Scene):
    """Scène dont la lumière est gardée sur le disque (elle ne dépend pas des textures) : on ne recalcule que les textures."""

    def __init__(self, pile, regions, cx, cz, r=144, cache=None, carre=None, mip=2):
        f = Path(cache) / ("l_%d_%d_%d.npy" % (cx, cz, r)) if cache else None
        if not (f and f.exists()):
            super().__init__(pile, regions, cx, cz, r, mip=mip, carre=carre or charger(regions, cx, cz, r, cache))
            if f:
                np.save(f, np.stack([self.ciel, self.blocs]).astype(np.uint8))
            return
        self.pile, self.detaille, self.mip = pile, False, mip
        self.b, self.noms, self.org, self.biome = carre or charger(regions, cx, cz, r, cache)
        self._cuire()
        self.ciel, self.blocs = np.load(f)


def brute(sc, cam, lacet, tangage, L, H, champ=70.0, heure=None, vue=6, doux=False):
    """(image 0..1, distance, texture, bloc, côté vu : 0 bas, 1 haut, 2 nord, 3 sud, 4 ouest, 5 est, point touché)."""
    h = heure or S.Heure()
    im, prof = S.image(sc, cam, lacet, tangage, L, H, champ, h, vue, doux), None
    qtex, qbloc = sc.vus
    a, b = math.radians(lacet), math.radians(tangage)
    av = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)])
    dr = np.array([-math.cos(a), 0.0, -math.sin(a)])
    ht = np.cross(dr, av)
    ty = math.tan(math.radians(champ) / 2)
    tx = ty * L / H
    jj, ii = np.mgrid[0:H, 0:L]
    D = av + ((2 * (ii + 0.5) / L - 1) * tx)[..., None] * dr + ((1 - 2 * (jj + 0.5) / H) * ty)[..., None] * ht
    D /= np.linalg.norm(D, axis=-1, keepdims=True)
    return im, D, qtex, qbloc


def conteneurs(carte):
    """[(zone, nom, x, y, z, objet)] d'après les listes de loot de la carte."""
    out = []
    for d in sorted((Path(carte) / "datapacks/heraliz_carte/data/heraliz_loot/zones").iterdir()):
        for f in sorted(d.glob("*.json")):
            j = json.loads(f.read_text(encoding="utf8"))
            out += [(d.name, j["nom"].split(" - ")[0], c[0], c[1], c[2], c[3]) for c in j["conteneurs"]]
    return out


class Lieu:
    """Morceau de carte prêt à regarder, et recherche de points où un joueur peut se tenir debout."""

    def __init__(self, pile, regions, cx, cz, r=112, cache=None):
        self.sc = S.Scene(pile, regions, cx, cz, carre=charger(regions, cx, cz, r, cache))
        sc = self.sc
        self.pleins = sc.s_full
        # blocs qu'on ne traverse pas : tout ce qui a un modèle et n'est pas une petite plante, un tapis, une tache
        doux = ("grass", "fern", "bush", "carpet", "flower", "poppy", "dandelion", "vine", "torch", "tache", "jonchee", "flaque", "marquage",
                "cobweb", "light", "air", "snow", "rail", "sprouts", "roots", "tag_", "wheat", "carrots", "potatoes", "beetroots", "mousse", "cables",
                "lichen", "plant", "door", "partie", "fronde", "bouquet", "palmes")
        self.dur = np.array([bool(sc.s_nv[i]) and (not any(d in n.split("[")[0] for d in doux) or "grass_block" in n or "snow_block" in n)
                             for i, n in enumerate(sc.noms)])

    def b(self, x, y, z):
        o, b = self.sc.org, self.sc.b
        i, j, k = y - o[1], z - o[2], x - o[0]
        return int(b[i, j, k]) if 0 <= i < 384 and 0 <= j < b.shape[1] and 0 <= k < b.shape[2] else 0

    def debout(self, x, y, z):
        """Un joueur tient-il debout les pieds en (x, y, z) ? (sol plein ou presque sous les pieds, deux blocs libres)"""
        return bool(self.dur[self.b(x, y - 1, z)] and not self.dur[self.b(x, y, z)] and not self.dur[self.b(x, y + 1, z)])

    def abri(self, x, y, z):
        """Lumière du ciel à hauteur de tête (15 : dehors)."""
        o = self.sc.org
        return int(self.sc.ciel[y + 1 - o[1], z - o[2], x - o[0]])

    def toit(self, x, y, z, h=24):
        return any(self.dur[self.b(x, y + k, z)] for k in range(2, h))


def points_rue(lieu, rng, x, y, z, n=1, rayon=16, essais=600):
    """Points dehors, au sol, près d'un conteneur : pas sur un toit (au plus 4 blocs au-dessus de lui)."""
    out = []
    for _ in range(essais):
        if len(out) >= n:
            break
        a, b = x + rng.randint(-rayon, rayon), z + rng.randint(-rayon, rayon)
        for c in range(y + 3, y - 12, -1):
            if lieu.debout(a, c, b):
                if lieu.abri(a, c, b) == 15 and not lieu.toit(a, c, b):
                    out.append((a + 0.5, c, b + 0.5))
                break
    return out


def points_dedans(lieu, rng, x, y, z, n=1, rayon=5, essais=400):
    """Points sous un toit, au même étage qu'un conteneur."""
    out = []
    for _ in range(essais):
        if len(out) >= n:
            break
        a, b, c = x + rng.randint(-rayon, rayon), z + rng.randint(-rayon, rayon), y + rng.choice((0, 0, 0, 1, -1))
        if lieu.debout(a, c, b) and lieu.toit(a, c, b) and lieu.abri(a, c, b) < 14:
            out.append((a + 0.5, c, b + 0.5))
    return out


__all__ = ["Pile", "S", "M", "DIRS", "charger", "Scene", "brute", "conteneurs", "Lieu", "points_rue", "points_dedans", "random", "DEPOT"]
