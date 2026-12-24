"""Complément du moteur d'aperçu pour les modèles OBJ de Forge (équipe des props d'extérieur, 24/12), branché par apercu.py (brancher) :
- couleurs de sommets (« vc », où est cuite l'ombre des palmes et des troncs), interpolées par triangle comme la carte graphique ;
- lumière propre d'une matière (Ka 1 1 1) et « shade_quads » ;
- ombre de face du vrai jeu : le côté le plus proche de la normale (Embeddium 0.3.31, « useQuadNormalsForShading » coupé d'origine), normale « vn » du fichier ;
- plusieurs grands modèles qui se croisent dans une même case (palmes, auvents…) : avant, un seul était dessiné ;
- un bloc à plusieurs dessins (variantes au hasard) est tiré comme dans le jeu, même quand il dépasse de sa case."""
import inspect
import math
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
A = Mo = M = Sc = None                                                # apercu, rendu.modeles, rendu.moteur, rendu.scene
OMBRE = dict(down=0.5, up=1.0, north=0.8, south=0.8, west=0.6, east=0.6)
_CASES, _MORCEAUX = {}, {}
Quad2 = None


def _moteur2():
    """rendre() du dépôt avec trois tableaux de plus : couleur des sommets."""
    src = Path(M.__file__).read_text()
    t = src[src.index("@njit(cache=True, parallel=True)\ndef rendre("):]
    t = t.replace("q_lay, q_em,\n", "q_lay, q_em, q_c0, q_ca, q_cb,\n", 1)
    for i in range(3):
        v = "cc%d = c%d * teintes[ti, %d] * res[%d] * sh" % (i, i, i, i)
        if v not in t:
            raise RuntimeError("moteur changé : rendu_obj.py à revoir")
        t = t.replace(v, v + " * (q_c0[q, %d] + ms * q_ca[q, %d] + mt * q_cb[q, %d])" % (i, i, i))
    t = t.replace("if lay == 2 and tex[3] < 0.5:", "if lay == 2 and tex[3] < 0.1:")      # le jeu des joueurs (Embeddium 0.3.31) coupe à 0,1 dans les deux couches trouées
    # un point touché hors de la case en cours est laissé à sa vraie case (sinon le fond d'un meuble large passe devant sa façade : bande noire)
    a = "                                ex, ey, ez = t * d0 - qx, t * d1 - qy, t * d2 - qz\n"
    if a not in t:
        raise RuntimeError("moteur changé : rendu_obj.py à revoir")
    t = t.replace(a, "                                if max(abs(ox + t * d0 - bx - 0.5), abs(oy + t * d1 - by - 0.5), abs(oz + t * d2 - bz - 0.5)) > 0.525:\n                                    continue\n" + a, 1)
    t = ('"""Écrit par rendu_obj.py : ne pas modifier."""\nimport math\n\nimport numpy as np\nfrom numba import njit, prange\n'
         "from rendu.moteur import INF, DX, DY, DZ, carte, eclairage, graine, id_en, lire_tex, lisse, tirage\n\n\n" + t)
    f = ICI / "rendu_obj_moteur.py"
    if not f.exists() or f.read_text() != t:
        f.write_text(t)
    import rendu_obj_moteur
    return rendu_obj_moteur.rendre


def dir_proche(n):
    """Direction.getNearest de Minecraft (ordre bas, haut, nord, sud, ouest, est)."""
    b, m = "north", 1e-6
    for d in Mo.DIRS:
        v = float(np.dot(n, Mo.VEC[d]))
        if v > m + 1e-6:
            m, b = v, d
    return b


def objet(pile, loader, tex, rx, ry, ao, rt):
    """Modèle forge:obj complet : v, vt, vn, vc, Ka et shade_quads."""
    ns, p = pile.loc(loader["model"])
    b = pile.lire("%s/%s" % (ns, p))
    out, vs, vts, vns, vcs, mats, courant = [], [], [], [], [], {}, None
    ombre, propre = loader.get("shade_quads", True), loader.get("emissive_ambient", True)
    for l in (b or b"").decode("utf8", "replace").splitlines():
        t = l.split()
        if not t:
            continue
        if t[0] == "v":
            vs.append(tuple(float(x) * 16 for x in t[1:4]))
        elif t[0] == "vt":
            vts.append((float(t[1]), 1 - float(t[2]) if loader.get("flip_v") else float(t[2])))
        elif t[0] == "vn":
            vns.append(tuple(float(x) for x in t[1:4]))
        elif t[0] == "vc":
            vcs.append(tuple(float(x) for x in t[1:4]))
        elif t[0] == "mtllib":
            nom = None
            mb = pile.lire(t[1].replace(":", "/", 1) if ":" in t[1] else "%s/%s/%s" % (ns, p.rsplit("/", 1)[0], t[1]))
            for ml in (mb or b"").decode("utf8", "replace").splitlines():
                mt = ml.split()
                if mt and mt[0] == "newmtl":
                    nom = mt[1]
                    mats[nom] = [None, 0.0, 0]
                elif mt and mt[0] == "map_Kd" and nom:
                    mats[nom][0] = mt[1]
                elif mt and mt[0] == "forge_TintIndex" and nom:
                    mats[nom][2] = int(mt[1])
                elif mt and mt[0] == "Ka" and nom:
                    mats[nom][1] = sum(map(float, mt[1:4])) / 3
        elif t[0] == "usemtl":
            courant = mats.get(t[1])
        elif t[0] == "f" and courant and courant[0]:
            idx = [[int(k) if k else 0 for k in x.split("/")] for x in t[1:]]
            pts = [vs[i[0] - 1] for i in idx]
            uv = [vts[i[1] - 1] if len(i) > 1 and i[1] else (0, 0) for i in idx]
            vc = [vcs[i[3] - 1] if len(i) > 3 and vcs else (1, 1, 1) for i in idx]
            if len(pts) == 3:
                pts, uv, vc = pts + pts[2:], uv + uv[2:], vc + vc[2:]
            lum = int(courant[1] * 15) if propre else 0
            q = Quad2([[c / 16 for c in Mo._tourner_bloc(k, rx, ry)] for k in pts], uv, Mo._tex(courant[0], tex), ao=ao, rt=rt, em=lum, shade=ombre and not lum)
            q.vc = np.array(vc, float)
            q.ti = courant[2]
            n = np.cross(q.p[1] - q.p[0], q.p[2] - q.p[0])
            if len(idx[0]) > 2 and vns:
                n = np.array(Mo._tourner_bloc(np.array(vns[idx[0][2] - 1], float) * 8 + 8, rx, ry)) - 8
            q.dirn = dir_proche(n)
            out.append(q)
    return out


def _copie(x):
    y = Quad2.__new__(Quad2)
    for k in Mo.Quad.__slots__:
        setattr(y, k, getattr(x, k))
    y.vc, y.dirn, y.ti = getattr(x, "vc", None), getattr(x, "dirn", None), getattr(x, "ti", -1)
    return y


def _triangles(q):
    """Deux triangles pour une face gauchie, non carrée ou aux coins de couleurs différentes (comme la carte graphique)."""
    p, vc = q.p, getattr(q, "vc", None)
    if len(p) != 4 or np.allclose(p[2], p[3]) or np.allclose(p[3], p[0]):
        return [q]
    if np.abs(p[0] + p[2] - p[1] - p[3]).max() < 1e-4 and (vc is None or np.abs(vc - vc[0]).max() < 1e-4):
        return [q]
    out = []
    for t in ((0, 1, 2, 2), (0, 2, 3, 3)):
        n = np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]])
        l = np.linalg.norm(n)
        if l < 1e-9:
            continue
        r = _copie(q)
        r.p, r.uv, r.n = p[list(t)], q.uv[list(t)], n / l
        r.dirn = getattr(q, "dirn", None) or dir_proche(q.n)
        if vc is not None:
            r.vc = vc[list(t)]
        out.append(r)
    return out


def _cuire(P, m, rx=0, ry=0, uvlock=False, prof=0):
    if m.startswith("@cases:"):
        return _CASES[m]
    return [t for q in A._cuire(P, m, rx, ry, uvlock, prof) for t in _triangles(q)]


def _variantes(P, k):
    return [[(1, {"model": k})]] if k.startswith("@cases:") else A._variantes(P, k)


def _proprietes(k):
    if k.startswith("@cases:"):
        b = k.partition("|")[2]
        return A._proprietes(b) if b else ("heraliz_decors:cases", {})
    return A._proprietes(k)


def _touche(q, d):
    p = q.p - np.array(d, float)
    if (p.max(0) < -1e-4).any() or (p.min(0) > 1.0001).any():
        return False
    if np.abs((p - p[0]) @ q.n).max() > 1e-3:
        return True
    s = (_COINS - p[0]) @ q.n
    return not (s.min() > 1e-4 or s.max() < -1e-4)


_COINS = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float)


_ARBRES = {}


def ton_arbre(k, x, y, z):
    """Couleur du feuillage d'un arbre modelé posé en (x, y, z) : une par arbre, d'après la place du pied (Arbre.ton) ; None si ce n'est pas un arbre."""
    if not k.startswith("heraliz_decors:arbre_") or "case=" not in k:
        return None
    if not _ARBRES:
        import json
        f = ICI / "donnees/arbres3d.json"
        for l in (json.loads(f.read_text()) if f.exists() else {}).values():
            for d in l:
                _ARBRES["heraliz_decors:arbre_" + d["nom"]] = d
        _ARBRES[""] = None
    n, pr = A._p0(k)
    d = _ARBRES.get(n)
    if not d or not d.get("tons"):
        return None
    c = d["blocs"][("north", "east", "south", "west").index(pr["facing"])][int(pr["case"]) + 10 * int(pr.get("dizaine", 0))]      # grandes formes : numéro en « dizaine » et « case »
    a, b = x - c[0], z - c[2]
    h = (int(np.int32(np.int64(a) * 3129871)) ^ (b * 116129781)) & 0xFFFFFFFFFFFFFFFF         # Mth.getSeed(x, 0, z)
    h = (h * h * 42317861 + h * 11) & 0xFFFFFFFFFFFFFFFF
    h = (h - (1 << 64) if h >> 63 else h) >> 16
    return tuple(d["tons"][h % len(d["tons"])])


def morceaux(k, tirage, ton=None):
    """{décalage de case: [faces]} d'un état (tirage : numéro de variante de chaque partie ; ton : couleur du feuillage)."""
    c = (k, tirage, ton)
    if c not in _MORCEAUX:
        o = {}
        for l, r in zip(A._variantes(A.pile(), k), tirage):
            v = l[r][1]
            for q in A._cuire(A.pile(), v["model"], v.get("x", 0), v.get("y", 0), v.get("uvlock", False), brut=True):
                lo, hi = np.floor(q.p.min(0) + 1e-4).astype(int), np.ceil(q.p.max(0) - 1e-4).astype(int)
                hi = np.maximum(hi, lo + 1)
                for dx in range(max(lo[0], -9), min(hi[0], 10)):
                    for dy in range(max(lo[1], -9), min(hi[1], 10)):
                        for dz in range(max(lo[2], -9), min(hi[2], 10)):
                            d = (dx, dy, dz)
                            if _touche(q, d):
                                r_ = _copie(q)
                                if ton is not None and r_.ti == 0 and r_.vc is not None:
                                    r_.vc = r_.vc * np.array(ton)
                                if d != (0, 0, 0):
                                    r_.p, r_.cull = q.p - np.array(d, float), None
                                o.setdefault(d, []).extend(_triangles(r_))
        _MORCEAUX[c] = o
    return _MORCEAUX[c]


def oublier():
    """À appeler après avoir réécrit des modèles ou des images dans le même programme : tout est relu."""
    A._pile = None
    for d in (A._mem, A._ext, A._reel, _CASES, _MORCEAUX):
        d.clear()


def _classe(Base):
    class Scene(Base):
        """b [y, z, x] et ses noms, l'air en 0 ; les grands modèles sont prolongés dans les cases vides voisines, où ils peuvent se croiser."""

        def __init__(self, b, noms, org, biome="minecraft:plains", mip=2):
            b, noms = b.copy(), list(noms)
            vide, grands = {0}, []
            for i in np.flatnonzero(np.bincount(b.ravel(), minlength=len(noms))):
                k = noms[i]
                n = k.split("[")[0]
                if n in A.SANS:
                    vide.add(int(i))
                    continue
                if n.startswith("minecraft:") and not n.endswith(("_bed", "bell")):
                    continue
                x = A.etendue(k)
                if x is None:
                    vide.add(int(i))
                elif n.startswith("heraliz_decors:arbre_"):
                    grands.append(int(i))
                elif (np.floor(x[0] + 0.02) < 0).any() or (np.ceil(x[1] - 0.02) > 1).any():
                    grands.append(int(i))
            neuf, lots = b.copy(), {}
            for i in grands:
                vs = A._variantes(A.pile(), noms[i])
                for y, z, x in np.argwhere(b == i):
                    t = tuple(self._tirage(l, int(x + org[0]), int(y + org[1]), int(z + org[2])) for l in vs)
                    t = (t, ton_arbre(noms[i], int(x + org[0]), int(y + org[1]), int(z + org[2])))
                    for d in morceaux(noms[i], *t):
                        c = (y + d[1], z + d[2], x + d[0])
                        if all(0 <= c[j] < b.shape[j] for j in range(3)) and (d == (0, 0, 0) or int(b[c]) in vide or int(b[c]) in grands):
                            lots.setdefault(c, []).append((i, t, d))
            vus = {}
            for c, l in lots.items():
                i = int(b[c])
                cle = (i if i in grands else -1, tuple(sorted(l, key=repr)))
                if cle not in vus:
                    nom = "@cases:%d|%s" % (len(_CASES), noms[i] if i in grands else "")
                    _CASES[nom] = [q for j, t, d in l for q in morceaux(noms[j], *t)[d]]
                    vus[cle] = len(noms)
                    noms.append(nom)
                neuf[c] = vus[cle]
            self.pile, self.detaille, self.mip = A.pile(), False, mip
            self.b, self.noms, self.org, self.biome = neuf, noms, org, biome
            self._cuire()
            self.eclairer()

        @staticmethod
        def _tirage(l, x, y, z):
            r = 0
            if len(l) > 1:
                t = int(M.tirage(x, y, z, sum(p for p, _ in l)))
                while t >= l[r][0]:
                    t -= l[r][0]
                    r += 1
            return r
    return Scene


def _ombre(q):
    vc = getattr(q, "vc", None)
    return 1.0 if not q.shade else OMBRE[getattr(q, "dirn", None) or dir_proche(q.n)], np.ones((4, 3)) if vc is None else vc


def _cuire_scene():
    """Scene._cuire du dépôt, avec l'ombre de face du jeu et les couleurs de sommets (trois tableaux de plus dans self.q)."""
    t = inspect.getsource(Sc.Scene._cuire)
    l = t.split("\n")
    dec = len(l[0]) - len(l[0].lstrip())
    t = "\n".join(x[dec:] for x in l)

    def change(a, b):
        nonlocal t
        if a not in t:
            raise RuntimeError("scène changée : rendu_obj.py à revoir (%s)" % a[:40])
        t = t.replace(a, b, 1)
    change("sh = 1.0 if not q.shade else ombre[f] if droit else min(x * x * 0.6 + y * y * ((3 + y) / 4) + z * z * 0.8, 1.0)",
           "sh, vc = _ombre(q)")
    change("tri, lay, q.em))", "tri, lay, q.em, vc[0], vc[a] - vc[0], vc[1] - vc[0]))")
    change("types = [np.float64] * 7 + [np.int64] * 4 + [np.float64, np.bool_, np.int64, np.bool_, np.int64, np.int64]",
           "types = [np.float64] * 7 + [np.int64] * 4 + [np.float64, np.bool_, np.int64, np.bool_, np.int64, np.int64] + [np.float64] * 3")
    g = dict(vars(Sc), _ombre=_ombre, variantes=_variantes, cuire=_cuire, proprietes=_proprietes)
    exec(t, g)
    return g["_cuire"]


def brancher(module):
    """Remplace Scene dans apercu.py et le moteur ; rien d'autre ne change."""
    global A, Mo, M, Sc, Quad2
    A, Mo, M, Sc = module, module._Mo, module.M, module.Sc

    class Q2(Mo.Quad):
        __slots__ = ("vc", "dirn", "ti")

        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.vc = self.dirn = None
            self.ti = -1
    Quad2 = Q2
    if not hasattr(M, "_avant_obj"):                                  # une seule fois, même si apercu est chargé deux fois
        M._avant_obj, neuf = M.rendre, _moteur2()
        nb = len(inspect.signature(getattr(M.rendre, "py_func", M.rendre)).parameters)
        M.rendre = lambda *a: M._avant_obj(*a) if len(a) == nb else neuf(*a)
    Mo._objet = objet
    A._copie = _copie
    C = _classe(A.Scene)
    C._cuire = _cuire_scene()
    A.Scene = C
