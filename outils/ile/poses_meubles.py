"""Meubles et grands objets de la carte : sont-ils entiers, posés sur quelque chose, contre leur mur ou sous leur plafond ?

    python poses_meubles.py <carte.zip ou dossier qui contient region/> [--poses sorties/poses.json] [--json rapport.json] [--noms motif]
    python poses_meubles.py --batiments [nom ...] [--garder butin.json | --comparer butin.json]

Le second construit, sans attendre la carte, chaque variante de bâtiment posée par villes/*.py et la juge de la même façon (positions dans le bâtiment, y = 0 : le plancher).
--garder note ses conteneurs et ses portes ; --comparer dit lesquels ont bougé depuis : à encadrer toute retouche qui ne doit déplacer aucun butin.
Le premier lit les vrais blocs écrits dans les régions (rien n'est modifié) et regarde chaque meuble de la série « meubles2 ». La forme vient du modèle lui-même :
  posé au sol    un sommet touche le bas de sa première case : il faut un bloc dessous (creux de plus de 2/8 = il flotte) ;
  au mur         il ne touche pas le sol mais touche le dos de sa dernière case : il faut un mur plein derrière ;
  au plafond     il ne touche que le haut : il faut un bloc dessus.
Un objet de plusieurs cases dont une manque (un autre bloc l'a remplacée) est « coupé » : dans le jeu, il en manque un bout ou l'on passe au travers.
meubles_bien_poses(cm, monde, poses) rend les lignes, comme les autres contrôles de controles.py."""
import argparse
import contextlib
import importlib
import io
import json
import os
import re
import struct
import sys
import zipfile
import zlib
from collections import Counter, OrderedDict, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
ATELIER = Path(os.environ.get("ATELIER_ILE", ICI))
sys.path[:0] = [str(ATELIER)]
import blocs as B                                                                   # noqa: E402

ASSETS = "modules/monde/src/client/resources/assets/heraliz_decors"
CREUX = 0.26                                                                        # au-delà, on voit le jour sous l'objet
# accrochés au mur alors que leur modèle descend jusqu'au bas de leur case
AU_MUR = {"store_venitien", "ecran_mural", "ecran_mural_casse", "telephone_mural", "croix_pharmacie", "rideau_gauche", "rideau_droit"}
CONT = json.loads((ATELIER / "donnees/conteneurs.json").read_text(encoding="utf-8"))
PIECES = {o[0] for g in json.loads((ATELIER / "donnees/grands_objets.json").read_text(encoding="utf-8")).values() for o in g["objets"]}


def cellule(c, face):
    x, y, z = c
    return {"north": (-x, y, -z), "east": (z, y, -x), "west": (-z, y, x)}.get(face, (x, y, z))


# ------------------------------------------------------------------ forme des meubles, tirée de leurs modèles
def forme(depot, nom, taille):
    """{"sol": cases (i, k) qui touchent le sol, "mur": cases (i, j) qui touchent le dos, "plafond": cases (i, k)} ; vide pour un modèle introuvable."""
    a = Path(depot) / ASSETS
    f = a / "blockstates" / (nom + ".json")
    if not f.exists():
        return None
    v = json.loads(f.read_text(encoding="utf-8")).get("variants", {})
    l, h, p = taille
    cases = [(i, j, -k) for j in range(h) for k in range(p) for i in range(l)]
    pts = []
    for cle, m in v.items():
        q = dict(e.split("=") for e in cle.split(",") if "=" in e)
        if q.get("facing", "south") != "south" or any(k not in ("facing", "case") for k in q):
            continue
        m = m[0] if isinstance(m, list) else m
        chemin = m["model"].split(":")[-1]
        o = a / "models" / (chemin + ".obj")
        if not o.exists():
            continue
        c = cases[int(q.get("case", 0))]
        s = np.array([[float(t) for t in x.split()[1:4]] for x in o.read_text().splitlines() if x.startswith("v ")])
        if len(s):
            pts.append(s + np.array(c, float))
    if not pts:
        return None
    s = np.concatenate(pts)
    e = 0.045
    case = lambda x, n: np.clip(np.floor(x), 0, n - 1).astype(int)                  # noqa: E731
    bas, haut, dos = s[s[:, 1] < e], s[s[:, 1] > h - e], s[s[:, 2] < 1 - p + e]
    prof = lambda t: np.clip(np.floor(1 - t[:, 2] - 1e-6), 0, p - 1).astype(int)    # noqa: E731
    r = {"sol": set(), "mur": set(), "plafond": set()}
    if nom in AU_MUR:
        r["mur"] = set(zip(case(dos[:, 0] - 1e-6, l).tolist(), case(dos[:, 1], h).tolist()))
    elif len(bas):
        r["sol"] = set(zip(case(bas[:, 0] - 1e-6, l).tolist(), prof(bas).tolist()))
    elif nom in PIECES:                                                             # un morceau d'un grand objet : seul le sol compte
        pass
    elif len(dos):
        r["mur"] = set(zip(case(dos[:, 0] - 1e-6, l).tolist(), case(dos[:, 1], h).tolist()))
    elif len(haut):
        r["plafond"] = set(zip(case(haut[:, 0] - 1e-6, l).tolist(), prof(haut).tolist()))
    r["bas"] = float(s[:, 1].min())
    r["eau"] = r["bas"] < -0.2                                                      # il descend dans l'eau : il lui faut de l'eau dessous
    return r


# ------------------------------------------------------------------ lecture des régions, avec les propriétés des blocs
class Nbt:
    __slots__ = ("d", "i")
    FIXE = {1: 1, 2: 2, 3: 4, 4: 8, 5: 4, 6: 8}

    def __init__(self, d, i=0):
        self.d, self.i = d, i

    def nom(self):
        n = struct.unpack_from(">H", self.d, self.i)[0]
        s = self.d[self.i + 2:self.i + 2 + n]
        self.i += 2 + n
        return s

    def sauter(self, t):
        d = self.d
        if t in self.FIXE:
            self.i += self.FIXE[t]
        elif t == 8:
            self.i += 2 + struct.unpack_from(">H", d, self.i)[0]
        elif t in (7, 11, 12):
            self.i += 4 + {7: 1, 11: 4, 12: 8}[t] * struct.unpack_from(">i", d, self.i)[0]
        elif t == 9:
            e, n = d[self.i], struct.unpack_from(">i", d, self.i + 1)[0]
            self.i += 5
            if e in self.FIXE:
                self.i += self.FIXE[e] * max(0, n)
            else:
                for _ in range(n):
                    self.sauter(e)
        elif t == 10:
            while d[self.i]:
                q = d[self.i]
                self.i += 1
                self.i += 2 + struct.unpack_from(">H", d, self.i)[0]
                self.sauter(q)
            self.i += 1

    def champs(self):
        while self.d[self.i]:
            t = self.d[self.i]
            self.i += 1
            yield t, self.nom()
        self.i += 1

    def liste(self):
        e, n = self.d[self.i], struct.unpack_from(">i", self.d, self.i + 1)[0]
        self.i += 5
        for _ in range(n):
            yield e


def lire_troncon(d):
    """{Y: (palette de (nom, propriétés), indices)}."""
    r = Nbt(d, 1)
    r.nom()
    out = {}
    for t, n in r.champs():
        if n != b"sections":
            r.sauter(t)
            continue
        for _ in r.liste():
            y, pal, data = None, [], None
            for t2, n2 in r.champs():
                if n2 == b"Y":
                    y = struct.unpack_from(">b", d, r.i)[0]
                    r.sauter(t2)
                elif n2 == b"block_states":
                    for t3, n3 in r.champs():
                        if n3 == b"palette":
                            for _ in r.liste():
                                nom, pr = "", {}
                                for t4, n4 in r.champs():
                                    if n4 == b"Name":
                                        nom = r.nom().decode()
                                    elif n4 == b"Properties":
                                        for t5, n5 in r.champs():
                                            pr[n5.decode()] = r.nom().decode()
                                    else:
                                        r.sauter(t4)
                                pal.append((nom, pr))
                        elif n3 == b"data":
                            n8 = struct.unpack_from(">i", d, r.i)[0]
                            data = d[r.i + 4:r.i + 4 + 8 * n8]
                            r.i += 4 + 8 * n8
                        else:
                            r.sauter(t3)
                else:
                    r.sauter(t2)
            if y is not None:
                out[y] = (pal, _indices(data, len(pal)))
    return out


def _indices(data, n):
    if n <= 1 or not data:
        return np.zeros(4096, np.int32)
    bits = max(4, (n - 1).bit_length())
    par = 64 // bits
    v = (np.frombuffer(data, ">u8").astype(np.uint64)[:, None] >> (np.arange(par, dtype=np.uint64) * np.uint64(bits))) & np.uint64((1 << bits) - 1)
    return np.minimum(v.reshape(-1)[:4096].astype(np.int32), n - 1)


class Regions:
    def __init__(self, source):
        s = Path(source)
        self.z = zipfile.ZipFile(s) if s.is_file() else None
        noms = self.z.namelist() if self.z else [str(f) for f in (s / "region").glob("r.*.mca")]
        self.f = {tuple(map(int, re.search(r"r\.(-?\d+)\.(-?\d+)\.mca$", n).groups())): n for n in noms if re.search(r"region/r\.-?\d+\.-?\d+\.mca$", n) and "/entities/" not in n and "/poi/" not in n}
        self.octets, self.t = OrderedDict(), OrderedDict()

    def region(self, r):
        if r not in self.octets:
            n = self.f.get(r)
            self.octets[r] = (self.z.read(n) if self.z else Path(n).read_bytes()) if n else b""
            while len(self.octets) > 6:
                self.octets.popitem(last=False)
        self.octets.move_to_end(r)
        return self.octets[r]

    def brut(self, cx, cz):
        o = self.region((cx >> 5, cz >> 5))
        if len(o) < 8192:
            return None
        loc = struct.unpack_from(">I", o, 4 * ((cz & 31) * 32 + (cx & 31)))[0]
        p = (loc >> 8) * 4096
        if not p:
            return None
        n, c = struct.unpack_from(">IB", o, p)
        q = o[p + 5:p + 4 + n]
        return zlib.decompress(q) if c == 2 else q

    def troncon(self, cx, cz, brut=None):
        k = (cx, cz)
        if k not in self.t:
            b = brut if brut is not None else self.brut(cx, cz)
            self.t[k] = lire_troncon(b) if b else {}
            while len(self.t) > 600:
                self.t.popitem(last=False)
        self.t.move_to_end(k)
        return self.t[k]

    def __call__(self, x, y, z):
        s = self.troncon(x >> 4, z >> 4).get(y >> 4)
        return s[0][s[1][(y & 15) << 8 | (z & 15) << 4 | (x & 15)]] if s else ("minecraft:air", {})


# ------------------------------------------------------------------ appuis
RIEN = re.compile(r":(air|cave_air|void_air|water|light|fire|vine|.*grass|.*fern|dead_bush|dandelion|poppy|.*_tulip|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|glow_lichen|cobweb|"
                  r"tache.*|jonchee.*|papiers.*|flaque.*|lierre.*|herbe.*|fleur.*|toile.*|.*_button|.*_sign|.*torch|lever|rail|redstone_wire|point_lumiere)$")


def dessus(b):
    """Hauteur du dessus d'un bloc dans sa case (0 : rien, 1 : plein)."""
    n, p = b
    c = n.split(":")[1]
    if RIEN.search(n):
        return 0.0
    if n.startswith("hors:"):                                                       # bâtiment jugé seul : on ne sait pas ce qu'il y a autour
        return 1.0
    if "layers" in p:
        return min(1.0, int(p["layers"]) / 8)
    if c.endswith(("_slab", "_dalle")):
        return 0.5 if p.get("type") == "bottom" else 1.0
    if c.endswith("_carpet"):
        return 0.0625
    return 1.0


def plein(b):
    n, p = b
    if n.split(":")[1].endswith(("_slab", "_dalle")):
        return p.get("type") == "double"
    d = B.DEFS.get(n)
    if d is None:
        return not RIEN.search(n)
    return bool(d["plein"]) or n.split(":")[1].endswith(("_stairs", "_escalier", "glass", "_pane", "_wall")) or "part_role" in d["p"]


def ouvert(b):
    """Rien où s'accrocher : air, eau, plante."""
    return bool(RIEN.search(b[0]))


# ------------------------------------------------------------------ contrôle
def tailles(depot):
    t = {}
    for n, v in B.PREVUS.items():
        n = n.split(":")[-1]
        if (Path(depot) / ASSETS / "models/block/meubles2" / (n + ".json")).exists():
            t[n] = tuple(v.get("taille") or (1, 1, 1))
    return t


def controler(source, depot, motif=None, dire=print):
    T = tailles(depot)
    if motif:
        T = {n: t for n, t in T.items() if re.search(motif, n)}
    F = {n: forme(depot, n, t) for n, t in T.items()}
    R = Regions(source)
    cherche = re.compile(rb"(?:decors|loot):(?:t[1-6]_)?(?:" + b"|".join(sorted((n.encode() for n in T), key=len, reverse=True)) + rb")")
    vus = {}
    for r in sorted(R.f):
        for k in range(1024):
            cx, cz = r[0] * 32 + (k & 31), r[1] * 32 + (k >> 5)
            b = R.brut(cx, cz)
            if not b or not cherche.search(b):
                continue
            for y, (pal, ix) in R.troncon(cx, cz, b).items():
                for q, (n, p) in enumerate(pal):
                    c = re.sub(r"^t[1-6]_", "", n.split(":")[1]) if n.startswith(("heraliz_decors:", "heraliz_loot:")) else ""
                    if c in T:
                        for w in np.flatnonzero(ix == q).tolist():
                            vus[cx * 16 + (w & 15), y * 16 + (w >> 8), cz * 16 + (w >> 4 & 15)] = (n, c, p.get("facing", "south"), int(p.get("case", 0)))
    return (*juger(vus, R, T, F), F)


def juger(vus, R, T, F):
    """vus : {(x, y, z): (nom, prop, sens, case)} ; R(x, y, z) rend (nom, propriétés) ; T : tailles ; F : formes. Rend (défauts, nombre posé de chaque sorte)."""
    # objets : la case 0 de chacun ; un conteneur à fouiller tient dans un bloc principal et des parties invisibles
    objets = defaultdict(set)
    for (x, y, z), (n, c, f, k) in vus.items():
        l, h, p = T[c]
        if n.startswith("heraliz_loot:"):
            cel = CONT[n.split(":")[1]]["cellules"]
            a, b, d = cellule((min(q[0] for q in cel), 0, max(q[2] for q in cel)), f)
            objets[x + a, y, z + d, n, f] = {i for i, q in enumerate(cel) if q == [0, 0, 0] or R(*(u + v for u, v in zip((x, y, z), cellule(q, f))))[0] == "heraliz_loot:partie"}
            continue
        a, b, d = cellule((k % l, k // (l * p), -(k // l % p)), f)
        objets[x - a, y - b, z - d, n, f].add(k)
    defauts, compte = [], Counter()
    for (x, y, z, n, f), ks in sorted(objets.items(), key=lambda e: e[0][3]):
        c = re.sub(r"^t[1-6]_", "", n.split(":")[1])
        l, h, p = T[c]
        compte[c] += 1
        cases = CONT[n.split(":")[1]]["cellules"] if n.startswith("heraliz_loot:") else [(i, j, -k) for j in range(h) for k in range(p) for i in range(l)]
        manque = [k for k in range(len(cases)) if k not in ks]
        if manque:
            u = min(q[0] for q in cases), max(q[2] for q in cases)
            q = cases[manque[0]]
            a, b, d = cellule((q[0] - u[0], q[1], q[2] - u[1]), f)
            defauts.append(("coupé", n, x, y, z, f, "%d case(s) sur %d remplacée(s), par exemple par %s" % (len(manque), len(cases), R(x + a, y + b, z + d)[0])))
        g = F[c]
        if not g:
            continue
        pire = []
        for i, k in g["sol"]:
            a, _, d = cellule((i, 0, -k), f)
            s = R(x + a, y - 1, z + d)
            pire.append(((0.0 if "water" in s[0] or s[1].get("waterlogged") == "true" or s[0].startswith("hors:") else 1.0) if g["eau"] else 1 - dessus(s), s[0]))
        if pire and max(pire)[0] > CREUX:
            m = [e for e in pire if e[0] > CREUX]
            defauts.append(("flotte", n, x, y, z, f, "%d appui(s) sur %d au-dessus du vide, creux de %.2f bloc (%s dessous)" % (len(m), len(pire), max(m)[0], Counter(e[1] for e in m).most_common(1)[0][0])))
        for quoi, cote, faute in (("mur", (0, 0, -1), "sans mur"), ("plafond", (0, 1, 0), "sans plafond")):
            v = []
            for i, j in g[quoi]:
                a, b, d = cellule(((i, j, -(p - 1)) if quoi == "mur" else (i, h - 1, -j)), f)
                e = cellule(cote, f)
                s = R(x + a + e[0], y + b + e[1], z + d + e[2])
                if ouvert(s) if quoi == "plafond" else not plein(s):
                    v.append(s[0])
            if v:
                defauts.append((faute, n, x, y, z, f, "%d case(s) sur %d devant %s" % (len(v), len(g[quoi]), Counter(v).most_common(1)[0][0])))
    return defauts, compte


def lieu(poses, x, y, z):
    """Bâtiment de poses.json qui contient ce point."""
    m = None
    for e in poses:
        t = e.get("taille") or [0, 0, 0, 0]
        l, p = (t[0], t[2]) if e.get("quarts", 0) % 2 == 0 else (t[2], t[0])
        if l and e["x"] <= x < e["x"] + l and e["z"] <= z < e["z"] + p and (m is None or l * p < m[0]):
            m = (l * p, e)
    if m:
        return "%s (%s)" % (m[1]["nom"], m[1].get("ville") or m[1].get("zone"))
    q = min((e for e in poses if (e.get("taille") or [0])[0]), key=lambda e: (e["x"] - x) ** 2 + (e["z"] - z) ** 2, default=None)
    return "dehors, vers %s (%s)" % (q["nom"], q.get("ville") or q.get("zone")) if q else "dehors"


# ------------------------------------------------------------------ bâtiment par bâtiment, avant la fabrication de la carte
def variantes_posees():
    """{bâtiment : {(graine, options) : [(lieu, x, z, quarts), ...]}}, d'après les listes POSES de villes/*.py."""
    out = {}
    for f in sorted((ATELIER / "villes").glob("*.py")):
        if f.name.startswith("_"):
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            L = getattr(importlib.import_module(f.stem), "POSES", [])
        for q in L:
            o = {k: v for k, v in (q[5] if len(q) > 5 and isinstance(q[5], dict) else {}).items() if k not in ("y", "route")}
            out.setdefault(q[0], {}).setdefault((q[1], json.dumps(o, sort_keys=True)), []).append((f.stem, q[2], q[3], q[4]))
    return out


class Volumes:
    """Un bâtiment construit, lu comme les régions : (nom, propriétés) du bloc en (x, y, z)."""

    def __init__(self, v):
        self.v = v
        self.n = {i: decouper(B.NOMS[i]) for i in np.unique(v.a).tolist() if i > 1}

    def __call__(self, x, y, z):
        i = self.v.lire(x, y, z)
        if i == 0 or not self.v.dedans(x, y, z):                                    # hors du bâtiment : le terrain, que l'on ne connaît pas ici
            return ("minecraft:dirt" if y in (0, -1) else "hors:terrain", {})
        return self.n.get(i, ("minecraft:air", {}))


def decouper(n):
    m = re.match(r"([^\[]+)(?:\[(.*)\])?$", n)
    return m[1], dict(e.split("=") for e in m[2].split(",")) if m[2] else {}


def juger_batiment(v, T, F):
    R, vus = Volumes(v), {}
    for i, (n, p) in R.n.items():
        c = re.sub(r"^t[1-6]_", "", n.split(":")[1]) if n.startswith(("heraliz_decors:", "heraliz_loot:")) else ""
        if c in T:
            for y, z, x in np.argwhere(v.a == i).tolist():
                vus[x, y - v.cave, z] = (n, c, p.get("facing", "south"), int(p.get("case", 0)))
    return juger(vus, R, T, F)


def butin(v):
    """Conteneurs et portes d'un bâtiment construit."""
    portes = [(x, y - v.cave, z, B.base(i)) for i in np.unique(v.a).tolist() if i > 1 and re.search("porte|door|clavier|keypad|lecteur", B.NOMS[i]) for y, z, x in np.argwhere(v.a == i).tolist()]
    return {"conteneurs": sorted(map(list, v.loot)), "portes": sorted(map(list, portes))}


def batiments(depot, noms=(), garder=None, comparer=None):
    sys.path[:0] = [str(ATELIER / "batiments"), str(ATELIER / "villes")]
    import registre
    V = variantes_posees()
    with contextlib.redirect_stdout(io.StringIO()):
        registre.charger()
    T = tailles(depot)
    F = {c: forme(depot, c, t) for c, t in T.items()}
    avant = json.loads(Path(comparer).read_text(encoding="utf-8")) if comparer else {}
    total = change = n = 0
    note = {}
    for nom in noms or sorted(V):
        for (g, o), ou in V.get(nom, {(0, "{}"): []}).items():
            with contextlib.redirect_stdout(io.StringIO()):
                v = registre.construire(nom, g, **json.loads(o))
            v = v[0] if isinstance(v, tuple) else v
            d, _ = juger_batiment(v, T, F)
            n, total = n + 1, total + len(d)
            cle = "%s|%d|%s" % (nom, g, o)
            if d:
                print("%s, graine %d %s : %s" % (nom, g, o if o != "{}" else "", " ; ".join("%s %d %d (%d quarts)" % q for q in ou[:4])))
            for e in d:
                print("    %-12s %-24s en %d %d %d, vers %s : %s" % (e[0], e[1].split(":")[1], *e[2:6], e[6]))
            if garder or comparer:
                note[cle] = b = json.loads(json.dumps(butin(v)))
                a = avant.get(cle)
                if a and a != b:
                    change += 1
                    for k in b:
                        print("  %s : %s partis %s, venus %s" % (cle[:60], k, [q for q in a[k] if q not in b[k]][:4], [q for q in b[k] if q not in a[k]][:4]))
    if garder:
        Path(garder).write_text(json.dumps(note), encoding="utf-8")
    print("%d variantes, %d défauts%s" % (n, total, ", %d au butin changé" % change if comparer else ""))
    return total + change


def depot_du_jeu():
    for d in (ATELIER, ICI, ICI.parents[1]):
        if (d / ASSETS).exists():
            return d
    raise SystemExit("modèles des meubles introuvables")


def resume(defauts, compte, poses, maxi=60):
    """Lignes lisibles : un défaut par sorte d'objet et par lieu, avec un exemple où aller voir."""
    L = [(*e, lieu(poses, *e[2:5])) for e in defauts]
    r = ["Meubles et grands objets : %d posés, de %d sortes ; %s" % (
        sum(compte.values()), len(compte), ", ".join("%d %s" % (n, q) for q, n in Counter(e[0] for e in L).most_common()) or "aucun défaut")]
    par = defaultdict(list)
    for e in L:
        par[e[0], e[1].split(":")[1], e[7]].append(e)
    for (q, n, ou), es in sorted(par.items(), key=lambda k: -len(k[1]))[:maxi]:
        e = es[0]
        ou_ca = " ; ".join("%d %d %d" % k[2:5] for k in es[:8]) + (" ..." if len(es) > 8 else "")
        r.append("  %-12s %3d x %-24s %-58s %s : %s" % (q, len(es), n, ou, ou_ca, e[6]))
    if len(par) > maxi:
        r.append("  ... et %d autres lignes" % (len(par) - maxi))
    return r


def meubles_bien_poses(cm, monde, poses):
    d, c, _ = controler(monde, depot_du_jeu())
    return resume(d, c, poses)


def principal():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("source", nargs="*", help="la carte ; avec --batiments, les noms voulus (tous si aucun)")
    a.add_argument("--batiments", action="store_true")
    a.add_argument("--garder")
    a.add_argument("--comparer")
    a.add_argument("--depot", type=Path)
    a.add_argument("--poses")
    a.add_argument("--noms")
    a.add_argument("--json")
    a.add_argument("--formes", action="store_true")
    o = a.parse_args()
    o.depot = o.depot or depot_du_jeu()
    if o.formes:
        for n, t in tailles(o.depot).items():
            g = forme(o.depot, n, t)
            print("%-30s %-10s %s" % (n, "x".join(map(str, t)), {k: sorted(v) if isinstance(v, set) else round(v, 3) for k, v in g.items() if v} if g else None))
        return
    if o.batiments:
        sys.exit(1 if batiments(o.depot, o.source, o.garder, o.comparer) else 0)
    if len(o.source) != 1:
        a.error("il faut la carte (un zip ou un dossier), ou --batiments")
    s = Path(o.source[0])
    d, c, _ = controler(s, o.depot, o.noms)
    dedans = [n for n in zipfile.ZipFile(s).namelist() if n.endswith("/poses.json")] if s.is_file() else []
    if o.poses or not dedans:
        p = Path(o.poses or ATELIER / "sorties/poses.json")
        poses = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    else:                                                                           # la carte publiée porte sa propre liste de bâtiments
        poses = json.loads(zipfile.ZipFile(s).read(dedans[0]))
    L = [(*e, lieu(poses, *e[2:5])) for e in d]
    print("\n".join(resume(d, c, poses, 200)))
    if o.json:
        Path(o.json).write_text(json.dumps({"defauts": L, "compte": c}, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    principal()
