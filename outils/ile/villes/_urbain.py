"""Outil d'urbanisme : à partir de rues en courbes douces, pose les bâtiments face à leur rue, découpe les parcelles, dessine jardins, clôtures,
cours, parkings et mobilier de rue. Chaque ville est un fichier villes/<zone>.py :

  python villes/<zone>.py            recalcule le plan et l'écrit (villes/_<zone>.json et .npz), puis l'image planches/villes/<zone>_plan.jpg
  import (par l'assembleur)          relit seulement VOIES, POSES et amenager(T, poses)

Repères : x vers l'est, z vers le sud ; quarts de tour : 0 façade au sud, 1 à l'ouest, 2 au nord, 3 à l'est."""
import json
import math
import os
import sys
import zlib
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
for _p in (str(ILE / "terrain"), str(ILE / "routes"), str(ILE), str(ICI)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import blocs as B  # noqa: E402
import plan as PLAN  # noqa: E402
import _anciens as A  # noqa: E402

O = 2048
FACES = ("south", "west", "north", "east")                           # façade pour 0, 1, 2, 3 quarts de tour
DEHORS = ((0, 1), (-1, 0), (0, -1), (1, 0))                          # vers la rue
DROITE = ((1, 0), (0, 1), (-1, 0), (0, -1))                          # le long de la façade (sens local i croissant)
CLASSES = {"avenue": (4.5, 3.5, 45), "rue": (3.5, 2.5, 20), "ruelle": (2.0, 1.0, 8), "chemin": (2.0, 1.0, 16), "sentier": (1.0, 0.0, 8), "nationale": (4.5, 2.0, 70),
           "departementale": (3.5, 1.5, 45), "piste": (3.0, 1.5, 50)}


def graine_de(*a):
    return zlib.crc32(repr(a).encode())


# ================================================================================================ bâtiments : ce que le registre en dit
class Fiche:
    """Un bâtiment du registre, dans une variante, tourné : taille, entrées, emprise au sol, toit et mur dominants."""
    __slots__ = ("nom", "graine", "q", "l", "p", "h", "entrees", "bati", "couvert", "sol", "genre", "notes")


_F, _VOL, _SIG = {}, {}, None
_SIGF = ILE / "cache" / "urbain_signatures.json"


def registre():
    import registre as R
    if not R.TOUS:
        R.charger()
    return R


def _volume(nom, graine, opts=None):
    k = (nom, graine, json.dumps(opts or {}, sort_keys=True))
    if k not in _VOL:
        if len(_VOL) > 80:
            _VOL.pop(next(iter(_VOL)))
        _VOL[k] = registre().construire(nom, graine, **{a: b for a, b in (opts or {}).items() if a != "y"})
    return _VOL[k]


def fiche(nom, graine=0, q=0, opts=None):
    k = (nom, graine, q % 4, json.dumps(opts or {}, sort_keys=True))
    if k in _F:
        return _F[k]
    v = _volume(nom, graine, opts)
    if q % 4:
        v = v.tourne(q)
    f = Fiche()
    f.nom, f.graine, f.q, f.l, f.p, f.h = nom, graine, q % 4, v.l, v.p, v.h
    f.genre = registre().TOUS[nom]["genre"]
    c = v.cave
    f.bati = (v.a[c:c + 4] > 1).any(0)
    f.couvert = (v.a[c + 1:] > 1).any(0)
    f.entrees = [(e["p"][0], e["p"][2], e.get("face", "south"), e.get("principale", True)) for e in v.notes.get("entrees", [])]
    f.sol = v.notes.get("sol", "")
    f.notes = v.notes
    _F[k] = f
    return f


def signature(nom, graine):
    """(toit, mur) dominants, vus de dehors : deux voisines ne doivent pas avoir les mêmes."""
    global _SIG
    R = registre()
    if _SIG is None:
        _SIG = json.loads(_SIGF.read_text()) if _SIGF.exists() else {}
    m = sys.modules.get(R.TOUS[nom]["fichier"])
    age = int(Path(m.__file__).stat().st_mtime) if m is not None and getattr(m, "__file__", None) else 0
    k = "%s|%d" % (nom, graine)
    e = _SIG.get(k)
    if e is None or e[0] != age:
        v = _volume(nom, graine)
        a = v.a[v.cave + 1:]
        H = a.shape[0]
        plein = a > 1
        haut = H - 1 - np.argmax(plein[::-1], 0)
        ok = plein.any(0) & (haut > 3)
        zz, xx = np.nonzero(ok)
        fam = lambda i: B.base(int(i)).split(":")[1].replace("_stairs", "").replace("_escalier", "").replace("_slab", "").replace("_dalle", "").replace("_planks", "").rstrip("s")  # noqa: E731
        t = {}
        for i, n in zip(*np.unique(a[haut[zz, xx], zz, xx], return_counts=True)):
            t[fam(i)] = t.get(fam(i), 0) + int(n)
        w = {}
        cube = np.array([i > 1 and B.DEFS[B.base(i)]["plein"] for i in range(len(B.NOMS))])
        for s in (a[1:8], a[1:8].transpose(0, 2, 1)):                 # première case pleine vue de chaque côté, étages bas
            for r in (s, s[:, ::-1]):
                pl = cube[r]
                j = np.argmax(pl, 1)
                m_ = pl.any(1)
                y, x = np.nonzero(m_)
                for i, n in zip(*np.unique(r[y, j[y, x], x], return_counts=True)):
                    w[fam(i)] = w.get(fam(i), 0) + int(n)
        e = _SIG[k] = [age, max(t, key=t.get) if t else "", max(w, key=w.get) if w else ""]
        _SIG["_modifie"] = True
    return e[1], e[2]


def garder_signatures():
    if _SIG and _SIG.pop("_modifie", None):
        _SIGF.parent.mkdir(exist_ok=True)
        _SIGF.write_text(json.dumps(_SIG))


# ================================================================================================ la ville
class Rue:
    def __init__(s, nom, classe, P):
        from courbes import tangentes
        s.nom, s.classe, s.P = nom, classe, np.asarray(P, float)
        s.T = tangentes(s.P, 3)
        s.N = np.stack([-s.T[:, 1], s.T[:, 0]], 1)                   # vers la droite du sens de marche
        s.n = len(s.P)
        s.L = (s.n - 1) * 0.5
        s.ch, s.tr, _ = CLASSES[classe]
        s.demi = s.ch + s.tr

    def a(s, d):
        i = int(np.clip(round(d * 2), 0, s.n - 1))
        return s.P[i], s.T[i], s.N[i]

    def pres(s, x, z):
        """Abscisse du point de l'axe le plus proche."""
        return float(np.hypot(s.P[:, 0] - x, s.P[:, 1] - z).argmin()) / 2

    def droit(s, tol=0.6):
        """Plus long tronçon qui reste à moins de `tol` d'une ligne droite."""
        P, mieux = s.P[::4], 0
        for i in range(len(P)):
            j = i + 2
            while j < len(P):
                c = P[j] - P[i]
                l = math.hypot(*c)
                e = np.abs((P[i:j + 1, 0] - P[i, 0]) * c[1] - (P[i:j + 1, 1] - P[i, 1]) * c[0]) / max(l, 1e-9)
                if e.max() > tol:
                    break
                j += 1
            mieux = max(mieux, (j - 1 - i) * 2)
        return mieux


class Ville:
    def __init__(s, ident, marge=70, graine=1):
        z = PLAN.ZONE[ident]
        s.id, s.zone, r = ident, z, z["r"] + marge
        s.x0, s.z0, s.W, s.H = z["x"] - r, z["z"] - r, 2 * r, 2 * r
        s.r = np.random.default_rng(graine)
        T = np.load(ILE / "terrain/terrain.npz")
        s.T = T = {k: T[k] for k in T.files}
        c = (slice(s.z0 + O, s.z0 + O + s.H), slice(s.x0 + O, s.x0 + O + s.W))
        s.h0 = T["h"][c].astype(np.float32) + 1 + T["n"][c].astype(np.float32) / 8
        s.eau = T["eau"][c] > T["h"][c]
        s.yeau = np.where(T["eau"][c] > -90, T["eau"][c] + 0.9, -99.0).astype(np.float32)
        s.bio, s.mat0 = T["bio"][c], T["mat"][c]
        s.rues, s.places, s.b, s.interdits, s.surfaces = {}, [], [], [], []
        s.defense = np.zeros((s.H, s.W), bool)
        s.pris = np.zeros((s.H, s.W), np.int16)                      # numéro + 1 du bâtiment
        s.reserve = np.zeros((s.H, s.W), np.uint8)
        s.reseau = json.loads((ILE / "routes/reseau.json").read_text()) if (ILE / "routes/reseau.json").exists() else {}
        s.vo = None
        s.avis = []
        s.anciens = {"poses": [], "gardes": [], "vides": []}         # bâtiments de l'ancienne carte (HZ_ANCIENS) : remplacés, gardés fabriqués, parcelles laissées vides
        s.ailleurs, s._fab = None, False
        if A.actif():
            s.ailleurs = np.zeros((s.H, s.W), bool)
            A.reserver(s, registre())

    # -------------------------------------------------------------------------------------------- rues
    def porte(s, route, i=0):
        """Point d'arrivée de la route générale à la porte de la ville, et direction vers la ville : (x, z), (dx, dz)."""
        l = [p for p in s.reseau.get("portes", []) if p["zone"] == s.id and p["route"] == route]
        if not l:
            return None
        p = l[min(i, len(l) - 1)]
        a = math.radians(p["cap"])
        return (p["x"], p["z"]), (math.cos(a), math.sin(a))

    def rue(s, nom, classe, pts, R=None, onde=None, **o):
        from courbes import courbe, reechantillonner, tangentes
        P = []
        for p in pts:
            if isinstance(p, tuple) and isinstance(p[0], str):        # ("autre rue", x, z) : point de l'axe de l'autre rue
                autre = s.rues[p[0]]
                P.append(tuple(autre.P[int(autre.pres(p[1], p[2]) * 2)]))
            else:
                P.append((float(p[0]), float(p[1])))
        Q = courbe(P, R or CLASSES[classe][2], 0.5)
        if onde:                                                      # ondulation douce
            am, lo = onde
            u = np.arange(len(Q)) * 0.5
            t = tangentes(Q, 6)
            f = np.clip(np.minimum(u, u[::-1]) / 30, 0, 1)
            ph = (graine_de(nom) % 628) / 100
            Q = Q + np.stack([-t[:, 1], t[:, 0]], 1) * (am * f * np.sin(u / lo * 2 * math.pi + ph))[:, None]
            Q = reechantillonner(Q, 0.5)
        r = s.rues[nom] = Rue(nom, classe, Q)
        r.o = o
        return r

    def place(s, nom, poly, mat="paves", y=None):
        s.places.append(dict(nom=nom, poly=[[float(a), float(b)] for a, b in poly], mat=mat, y=y))

    def masque(s, poly):
        from PIL import Image, ImageDraw
        im = Image.new("L", (s.W, s.H))
        ImageDraw.Draw(im).polygon([(float(x - s.x0), float(z - s.z0)) for x, z in poly], fill=1)
        return np.asarray(im).astype(bool)

    def interdire(s, poly):
        s.defense |= s.masque(poly)

    def voies(s):
        """Les voies de la ville, au format de l'assembleur (axes déjà lissés, un point tous les deux blocs)."""
        l = [{"classe": r.classe, "nom": r.nom, "points": [[round(float(a), 2), round(float(b), 2)] for a, b in np.concatenate([r.P[:-1:4], r.P[-1:]])], **r.o} for r in s.rues.values()]
        return l

    def tracer(s, bavard=True):
        """Calcule l'emprise exacte des voies avec l'outil de l'équipe des routes (coins arrondis, trottoirs, talus, ponts, voie ferrée)."""
        import appliquer as AP
        T = s.T
        v = AP.chantier(T, {"general": s.reseau, "villes": s.voies()}, (s.x0, s.z0, s.x0 + s.W, s.z0 + s.H))
        s.vo = v
        s.zv = np.where(v.pont & (v.zone == 0), 3, v.zone).astype(np.uint8)
        s.sol = v.sol.astype(np.float32)
        s.top = np.where(v.zone > 0, v.top, v.sol).astype(np.float32)
        s.rail = np.zeros((s.H, s.W), bool)
        if v.rail is not None:
            s.rail = np.abs(v.rlat) < 5.2
        s.D = nd.distance_transform_edt((s.zv == 0) & ~s.rail).astype(np.float32)
        s.noneau = nd.distance_transform_edt(~s.eau).astype(np.float32)
        s.zv[s.rail & (s.zv == 0)] = 5
        for p in s.places:                                            # places : dallées par nous, en nappe souple entre les trottoirs
            p["m"] = s.masque(p["poly"]) & ((s.zv == 0) | (s.zv == 4)) & ~s.eau
            s.zv[p["m"]] = 7
        s.D = nd.distance_transform_edt(s.zv == 0).astype(np.float32)
        if bavard:
            for r in s.rues.values():
                d = r.droit()
                if d > 60:
                    s.avis.append("rue %s : %d blocs tout droit" % (r.nom, d))
        return v

    # -------------------------------------------------------------------------------------------- pose des bâtiments
    def ix(s, x, z):
        return int(x) - s.x0, int(z) - s.z0

    def rect_ok(s, x, z, l, p, ecart, retrait, dmax=4.0, qui=None):
        """Le rectangle tient-il ? Renvoie None ou une petite raison."""
        i, j = x - s.x0, z - s.z0
        if i < 1 or j < 1 or i + l >= s.W - 1 or j + p >= s.H - 1:
            return "bord"
        c = (slice(j, j + p), slice(i, i + l))
        if s.defense[c].any() or s.reserve[c].any():
            return "réservé"
        if s.ailleurs is not None and not s._fab and s.ailleurs[c].any():      # un ancien bâtiment ne se pose pas sur un autre lieu (cave, gare, Vertigny…)
            return "autre lieu"
        if s.D[c].min() < retrait:
            return "voie"
        if s.noneau[c].min() < 3:
            return "eau"
        e = int(ecart)
        g = s.pris[max(0, j - e):j + p + e, max(0, i - e):i + l + e]
        if g.any():
            return "voisin"
        a = s.sol[c]
        if np.percentile(a, 96) - np.percentile(a, 4) > dmax:
            return "pente"
        return None

    def poser(s, nom, x, z, q=0, graine=None, style="maison", verifier=True, ecart=0, retrait=0, **o):
        """Pose un bâtiment : x, z = coin nord-ouest une fois tourné."""
        if A.actif():                                                  # bâtiments de l'ancienne carte (villes/_anciens.py)
            r = A.remplacable(registre(), nom, style, o, A.lieu(s)[0], verifier, s.id)
            if r is None:
                d = A.poser(s, registre(), sys.modules[__name__], nom, int(x), int(z), q, style, o)
                if d is not None or not A.tenu(registre(), nom, A.lieu(s)[0]):
                    return d
                r = "aucun ancien bâtiment de ce genre ne tient à sa place"      # bâtiment public, maison du désert : plutôt le fabriqué qu'un vide au milieu du bourg
            if r != "ancien":
                s.anciens["gardes"].append((nom, r))
            else:
                o.pop("degats", None)
        opts = {k: v for k, v in o.items() if k in ("y", "degats", "chevauche", "route") or k.startswith("o_")}
        opts = {k[2:] if k.startswith("o_") else k: v for k, v in opts.items()}
        x, z = int(x), int(z)
        if graine is None:
            graine = s.choisir_graine(nom, x, z)
        f = fiche(nom, graine, q, {k: v for k, v in opts.items() if k not in ("chevauche", "route")})
        if verifier:
            s._fab = not nom.startswith("ancien_")
            r = s.rect_ok(x, z, f.l, f.p, ecart, retrait, 99)
            s._fab = False
            if r:
                s.avis.append("%s en (%d, %d) : %s" % (nom, x, z, r))
        n = len(s.b)
        i, j = x - s.x0, z - s.z0
        s.pris[max(0, j):j + f.p, max(0, i):i + f.l] = n + 1
        d = dict(n=n, nom=nom, graine=graine, x=x, z=z, q=q % 4, l=f.l, p=f.p, h=f.h, style=style, opts=opts, genre=f.genre, sig=signature(nom, graine), o={k: v for k, v in o.items() if k not in opts})
        s.b.append(d)
        return d

    def choisir_graine(s, nom, x, z, n=8):
        """Variante dont le toit et le mur diffèrent des voisines."""
        import random
        a = random.Random(graine_de(s.id, nom, x, z))
        l = list(range(n))
        a.shuffle(l)
        v = [b for b in s.b if abs(b["x"] - x) + abs(b["z"] - z) < 75]
        jumeaux = [b["graine"] for b in s.b if b["nom"] == nom and abs(b["x"] - x) + abs(b["z"] - z) < 220]
        def note(g):  # noqa: E306
            t, m = signature(nom, g)
            return sum((t == b["sig"][0]) * 1.0 + (m == b["sig"][1]) * 1.4 + (nom == b["nom"] and g == b["graine"]) * 5 for b in v) + 2.2 * jumeaux.count(g)
        return min(l, key=note)

    def glisser(s, l, p, q, lat, x, z, retrait, port=46):
        """Pousse un rectangle depuis l'axe de la rue (x, z) jusqu'à `retrait` du trottoir. lat : début le long de la façade (x ou z, bord inférieur). Renvoie le coin ou None."""
        for k in range(port):
            if q == 0:
                a, b = lat, int(z) - k - p + 1
            elif q == 2:
                a, b = lat, int(z) + k
            elif q == 1:
                a, b = int(x) + k, lat
            else:
                a, b = int(x) - k - l + 1, lat
            i, j = a - s.x0, b - s.z0
            if i < 1 or j < 1 or i + l >= s.W - 1 or j + p >= s.H - 1:
                return None
            if s.D[j:j + p, i:i + l].min() >= retrait:
                return a, b
        return None

    def penalite(s, nom, x, z, loin=120):
        """Le même modèle trop près : grosse pénalité."""
        t = 0.0
        fam = A.famille(nom)
        for b in s.b:
            if b["nom"] == nom or A.famille(b["nom"]) == fam:         # un jumeau (même bâtiment découpé deux fois) compte comme le même
                d = math.hypot(b["x"] - x, b["z"] - z)
                if d < loin:
                    t += 3 + 14 * (1 - d / loin)
        return t

    def sur(s, nom, rue, d, cote, retrait=3, ecart=3, strict=False, **o):
        """Pose un bâtiment face à une rue, centré à l'abscisse d (nombre, ou (x, z) : point le plus proche), du côté « g » ou « d ».
        strict : rien n'est posé (None, sans avis) si le bâtiment ne tient nulle part à 16 blocs près."""
        if A.actif() and A.remplacable(registre(), nom, o.get("style", "maison"), o, A.lieu(s)[0], True, s.id) is None:
            return A.sur(s, registre(), nom, rue, d, cote, retrait, ecart, o)
        r = s.rues[rue]
        if isinstance(d, tuple):
            d = r.pres(*d)
        P, T, N = r.a(d)
        n = N if cote == "d" else -N
        q = max(range(4), key=lambda k: -(DEHORS[k][0] * n[0] + DEHORS[k][1] * n[1]))
        if "q" in o:
            q = o.pop("q")
        f = fiche(nom, 0, q, {k[2:]: v for k, v in o.items() if k.startswith("o_")})
        lat = int(round((P[0] - f.l / 2) if q % 2 == 0 else (P[1] - f.p / 2)))
        c = None
        for k in sorted(range(-16, 17), key=abs):                     # si ça coince, on glisse un peu le long de la rue
            P2 = r.a(np.clip(d + k, 0, r.L))[0]
            lat2 = int(round((P2[0] - f.l / 2) if q % 2 == 0 else (P2[1] - f.p / 2)))
            c = s.glisser(f.l, f.p, q, lat2, P2[0], P2[1], retrait, 40 + int(retrait) + (f.p if q % 2 == 0 else f.l) // 3)
            if c is not None and not s.rect_ok(c[0], c[1], f.l, f.p, 1 if strict else 0, retrait, 99):
                break
            if abs(k) == 16:
                if strict:
                    return None
                if c is not None:
                    break
        if c is None:
            s.avis.append("%s : pas de place sur %s à %.0f" % (nom, rue, d))
            return None
        return s.poser(nom, c[0], c[1], q, ecart=0, **o)

    def remplir(s, rue, cote, d0, d1, noms, style="pavillon", ecart=(6, 9), retrait=(2, 4), dmax=4.5, loin=120, limite=99, bord=4, tol=7.5, degats=0.22, graine=0, rangee=3, arriere=0, **o):
        """Remplit un côté de rue de d0 à d1 (négatif : depuis la fin). noms : liste de bâtiments ; `ecart` entre voisins, `retrait` du trottoir."""
        import random
        r = s.rues[rue]
        debut = len(s.b)
        al = random.Random(graine_de(s.id, rue, cote, d0, graine))
        d1 = r.L + d1 if d1 <= 0 else min(d1, r.L)
        d = float(d0)
        poses, av = [], None
        R = registre()
        if A.actif():                                                  # bâtiments de l'ancienne carte du même genre, avec leurs vraies emprises
            noms, ecart, o = A.liste(s, R, noms, style, ecart, o)
            degats = 0
        noms = [n for n in noms if n in R.TOUS]
        if not noms:
            s.avis.append("%s : aucun bâtiment connu pour %s" % (rue, style))
            return poses
        while d < d1 and len(poses) < limite:
            P, T, N = r.a(d)
            n = N if cote == "d" else -N
            mieux = None
            for q in sorted(range(4), key=lambda k: (DEHORS[k][0] * n[0] + DEHORS[k][1] * n[1]))[:1]:
                droite = DROITE[q]
                va = T[0] * droite[0] + T[1] * droite[1]              # on avance dans le sens local i croissant ?
                for nom in noms:
                    if A.actif() and av is not None and A.famille(av["nom"]) == A.famille(nom):      # jamais deux fois le même ancien bâtiment côte à côte (ni son jumeau)
                        continue
                    L, _, Pz = R.TOUS[nom]["taille"]
                    l, p = (L, Pz) if q % 2 == 0 else (Pz, L)
                    larg = l if q % 2 == 0 else p
                    c0 = P[0] if q % 2 == 0 else P[1]
                    monte = (T[0] if q % 2 == 0 else T[1]) >= 0
                    lat = int(math.ceil(c0)) if monte else int(math.floor(c0)) - larg + 1
                    # l'abscisse où la façade finit
                    fin = c0 + larg if monte else c0 - larg
                    k = int(d * 2)
                    X = r.P[k:k + 160, q % 2 and 1 or 0]
                    m = np.flatnonzero(X >= fin) if monte else np.flatnonzero(X <= fin)
                    e = (d + m[0] / 2) if len(m) else 1e9
                    if e > d1 + bord:
                        continue
                    re = al.uniform(*retrait) if isinstance(retrait, tuple) else retrait
                    c = s.glisser(l, p, q, lat, P[0], P[1], re)
                    if c is None:
                        continue
                    ec = ecart[0] if isinstance(ecart, tuple) else ecart
                    if s.rect_ok(c[0], c[1], l, p, ec, min(re, 2), dmax):
                        continue
                    i, j = c[0] - s.x0, c[1] - s.z0
                    if arriere:                                        # venelle derrière : jamais deux maisons dos contre dos
                        dos = {0: (slice(max(0, j - arriere), j), slice(i, i + l)), 2: (slice(j + p, j + p + arriere), slice(i, i + l)), 1: (slice(j, j + p), slice(i + l, i + l + arriere)), 3: (slice(j, j + p), slice(max(0, i - arriere), i))}[q]
                        if s.pris[dos].any():
                            continue
                    fa = {0: s.D[j + p - 1, i:i + l], 2: s.D[j, i:i + l], 1: s.D[j:j + p, i], 3: s.D[j:j + p, i + l - 1]}[q]
                    moy = float(fa.mean())
                    if moy > tol + re:
                        continue
                    a = s.sol[j:j + p, i:i + l]
                    note = s.penalite(nom, c[0], c[1], loin) + abs(moy - re) * 0.35 + float(np.percentile(a, 95) - np.percentile(a, 5)) * 0.5 + al.random() * 2.5
                    if av is not None and av["q"] != q:
                        note += 1
                    if mieux is None or note < mieux[0]:
                        mieux = (note, nom, c, q, e)
            if mieux is None:
                d += 1.0
                continue
            _, nom, c, q, e = mieux
            kw = dict(o)
            if al.random() < degats:
                kw["degats"] = al.choice((1, 1, 2, 2, 3))
            av = s.poser(nom, c[0], c[1], q, style=style, verifier=False, **kw)
            av["rue"], av["cote"], av["d"] = rue, cote, (d + e) / 2
            poses.append(av)
            d = e + (al.randint(*ecart) if isinstance(ecart, tuple) else ecart)
        if style in ("mitoyen", "centre") and (ecart if not isinstance(ecart, tuple) else ecart[0]) == 0:
            poses = s.rangees(debut, rangee)
        return poses

    def rangees(s, debut, mini=3):
        """Une maison mitoyenne n'est jamais seule entre deux pignons nus : les bouts de rangée trop courts sont ôtés (un pavillon prendra la place)."""
        l = s.b[debut:]

        def colles(a, b):
            dx = max(b["x"] - a["x"] - a["l"], a["x"] - b["x"] - b["l"])
            dz = max(b["z"] - a["z"] - a["p"], a["z"] - b["z"] - b["p"])
            return dx <= 1 and dz <= 1 and (dx < 0 or dz < 0)
        anciens = [b for b in s.b[:debut] if b["style"] in ("mitoyen", "centre")]
        vus, garde = set(), []
        for k in range(len(l)):
            if k in vus:
                continue
            pile, g = [k], []
            vus.add(k)
            while pile:
                q = pile.pop()
                g.append(q)
                for w in range(len(l)):
                    if w not in vus and colles(l[q], l[w]):
                        vus.add(w)
                        pile.append(w)
            poids = sum(1.5 if min(l[q]["l"], l[q]["p"]) >= 18 and max(l[q]["l"], l[q]["p"]) >= 21 else 1 for q in g) + sum(any(colles(l[q], b) for q in g) for b in anciens)
            if poids >= mini:
                garde += g
        garde = [l[k] for k in sorted(garde)]
        for b in l:
            c = s.pris[max(0, b["z"] - s.z0):b["z"] - s.z0 + b["p"], max(0, b["x"] - s.x0):b["x"] - s.x0 + b["l"]]
            c[c == b["n"] + 1] = 0
        del s.b[debut:]
        for b in garde:
            b["n"] = len(s.b)
            s.b.append(b)
            s.pris[max(0, b["z"] - s.z0):b["z"] - s.z0 + b["p"], max(0, b["x"] - s.x0):b["x"] - s.x0 + b["l"]] = b["n"] + 1
        return garde


# ================================================================================================ image du plan
COULG = {"maison": (196, 120, 90), "immeuble": (176, 96, 80), "commerce": (210, 160, 70), "public": (90, 120, 190), "industrie": (130, 130, 140), "maritime": (80, 150, 160), "chalet": (150, 100, 60),
         "ferme": (170, 130, 70), "petit": (120, 100, 70), "ruine": (110, 90, 90), "gare": (120, 80, 160), "militaire": (90, 110, 70)}
COULM = {0: (120, 150, 82), 1: (152, 150, 92), 2: (132, 112, 84), 3: (150, 145, 135), 4: (125, 122, 118), 5: (224, 208, 165), 6: (240, 244, 248), 8: (98, 114, 66), 9: (112, 100, 80), 12: (160, 158, 150)}


def image_plan(s, f, k=3, noms=True, cadre=None):
    """Plan vu d'en haut : relief, voies, bâtiments nommés, jardins et clôtures."""
    from PIL import Image, ImageDraw, ImageFont
    h = s.sol if s.vo is not None else s.h0
    g = nd.gaussian_filter(h, 1.0)
    gz, gx = np.gradient(g * 2.0)
    o = np.clip((gx * .5 + .70 + gz * .5) / np.sqrt(gx * gx + gz * gz + 1), 0, 1.2)
    im = np.zeros(h.shape + (3,), np.float32)
    im[...] = (120, 150, 82)
    for m, c in COULM.items():
        im[s.mat0 == m] = c
    des = getattr(s, "des", None)
    if des is not None:
        for c, (_, _, _, coul) in enumerate(SOLS):
            if coul:
                im[des.sol == c] = coul
    im *= (.5 + .75 * o)[..., None]
    q = np.floor(g / 2).astype(int)
    c = ((q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)))
    im[c] *= .86
    im[s.eau] = (70, 115, 150)
    if s.vo is not None:
        z = s.zv
        im[z == 1] = (74, 74, 78)
        im[z == 2] = (186, 184, 178)
        im[z == 3] = (160, 156, 148)
        im[z == 4] = (140, 132, 116)
        im[z == 6] = (110, 145, 80)
        im[z == 7] = (176, 160, 138)
        im[s.vo.pont] = (200, 190, 170)
    if des is not None:
        im[des.cloture > 0] = np.array([(0, 0, 0)] + [c[1] for c in CLOTURES], np.float32)[des.cloture[des.cloture > 0]]
    I = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((s.W * k, s.H * k), Image.NEAREST)  # noqa: E741
    d = ImageDraw.Draw(I)
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
    G = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
    for b in s.b:
        x, z = (b["x"] - s.x0) * k, (b["z"] - s.z0) * k
        l, p = b["l"] * k, b["p"] * k
        d.rectangle((x, z, x + l - 1, z + p - 1), fill=COULG.get(b["genre"], (150, 150, 150)), outline=(30, 20, 20), width=2)
        a, c = {0: ((x, z + p - 2), (x + l, z + p - 2)), 1: ((x + 1, z), (x + 1, z + p)), 2: ((x, z + 1), (x + l, z + 1)), 3: ((x + l - 2, z), (x + l - 2, z + p))}[b["q"]]
        d.line([a, c], fill=(255, 240, 120), width=3)
        if b["opts"].get("degats"):
            d.line([(x + 3, z + 3), (x + 12, z + 12)], fill=(255, 40, 40), width=3)
        if noms:
            t = b["nom"].replace("ville_", "").replace("maison_", "").replace("immeuble_", "im ").replace("mitoyenne_", "mit ").replace("pavillon_", "pav ").replace("urbain_", "")
            for i, w in enumerate(t.replace("_", " ").split(" ")[:3]):
                d.text((x + l / 2, z + p / 2 - 10 + i * 10), w, fill=(255, 255, 255), font=F, anchor="mm", stroke_width=1, stroke_fill=(0, 0, 0))
    if des is not None:
        for e in des.obj:
            x, z = (e[1] - s.x0 + .5) * k, (e[2] - s.z0 + .5) * k
            if e[0] == "arbre":
                r = e[5] * k
                d.ellipse((x - r, z - r, x + r, z + r), outline=(30, 70, 20), width=2)
            elif noms:
                d.rectangle((x - 1, z - 1, x + 1, z + 1), fill=(255, 210, 60) if e[0] == "c" else (240, 240, 240))
    for r in s.rues.values():
        i = r.n // 2
        x, z = (r.P[i] - (s.x0, s.z0)) * k
        d.text((x, z), "%s (%d)" % (r.nom, r.L), fill=(255, 255, 255), font=G, anchor="mm", stroke_width=2, stroke_fill=(20, 20, 60))
        for a in range(0, int(r.L), 50):
            p = (r.P[a * 2] - (s.x0, s.z0)) * k
            d.text(tuple(p), str(a), fill=(255, 200, 120), font=F, anchor="mm", stroke_width=1, stroke_fill=(0, 0, 0))
    for a in range((s.x0 // 50 + 1) * 50, s.x0 + s.W, 50):
        d.text(((a - s.x0) * k, 2), str(a), fill=(255, 255, 0), font=G, stroke_width=2, stroke_fill=(0, 0, 0))
        d.line([((a - s.x0) * k, 0), ((a - s.x0) * k, I.height)], fill=(255, 255, 255), width=1) if noms else None
    for a in range((s.z0 // 50 + 1) * 50, s.z0 + s.H, 50):
        d.text((2, (a - s.z0) * k), str(a), fill=(255, 255, 0), font=G, stroke_width=2, stroke_fill=(0, 0, 0))
        d.line([(0, (a - s.z0) * k), (I.width, (a - s.z0) * k)], fill=(255, 255, 255), width=1) if noms else None
    if cadre:
        x0, z0, x1, z1 = cadre
        I = I.crop(((x0 - s.x0) * k, (z0 - s.z0) * k, (x1 - s.x0) * k, (z1 - s.z0) * k))  # noqa: E741
    I.save(f, quality=86)
    return I.size




# ================================================================================================ matières de sol et clôtures
# (nom, matière du terrain ou None, (bloc plein, couche fine) ou None, couleur du plan)
SOLS = [
    ("rien", None, None, None),
    ("pelouse", 0, None, (118, 156, 80)),
    ("gravier", 3, None, (164, 158, 146)),
    ("terre", 2, None, (134, 112, 84)),
    ("dalles", None, ("d:couche_trottoir[niveau=8]", "d:couche_trottoir"), (186, 182, 172)),
    ("paves", None, ("d:couche_pave[niveau=8]", "d:couche_pave"), (150, 146, 138)),
    ("beton", None, ("d:couche_beton[niveau=8]", "d:couche_beton"), (170, 166, 154)),
    ("asphalte", None, ("d:couche_asphalte_use[niveau=8]", "d:couche_asphalte_use"), (92, 92, 94)),
    ("labour", None, ("farmland[moisture=7]", None), (92, 66, 44)),
    ("litiere", 8, None, (104, 110, 66)),
    ("sable", 5, None, (222, 206, 160)),
    ("pave_rond", None, ("cobblestone", "d:couche_pave"), (140, 136, 130)),
    ("herbe_haute", 1, None, (140, 150, 84)),
    ("pierre", None, ("stone_bricks", None), (160, 154, 142)),
    ("planches", None, ("spruce_planks", None), (128, 100, 70)),
    ("terrain_sport", 0, None, (104, 160, 74)),
    ("piste_stade", None, ("purple_concrete", None), (176, 92, 80)),
    ("dalle_sable", None, ("d:dallage_sable", None), (205, 180, 130)),
    ("eau", None, None, (80, 128, 160)),
    ("neuf", None, ("d:couche_asphalte[niveau=8]", "d:couche_asphalte"), (70, 70, 74)),
]
SOL = {n[0]: i for i, n in enumerate(SOLS)}
# (nom, couleur du plan) ; la pile de blocs est donnée par `pile_cloture`
CLOTURES = [("haie", (52, 92, 40)), ("haie_sombre", (38, 66, 38)), ("haie_claire", (82, 124, 52)), ("haie_basse", (66, 110, 48)), ("muret", (120, 118, 112)), ("muret_mousse", (104, 116, 92)),
            ("mur_grille", (90, 90, 96)), ("palissade", (110, 84, 58)), ("cloture_bois", (134, 104, 70)), ("grillage", (128, 134, 138)), ("mur_haut", (100, 96, 90)), ("pilier", (70, 66, 62)),
            ("barbele", (90, 80, 70)), ("grille", (60, 62, 68)), ("mur_brique", (140, 74, 60)), ("haie_folle", (60, 104, 44)), ("garde_corps", (90, 70, 60)), ("muret_beton", (150, 148, 140)),
            ("mur_enduit", (196, 186, 164)), ("parapet", (112, 108, 100)), ("balustrade", (140, 110, 74)), ("grillage_haut", (110, 118, 122)), ("pilier_brique", (120, 60, 50)), ("portillon", (150, 120, 80)), ("pilier_haut", (60, 56, 52))]
CLO = {c[0]: i + 1 for i, c in enumerate(CLOTURES)}
F_ = "[distance=1,persistent=true]"


def pile_cloture(nom, h):
    """Blocs empilés d'une clôture (de bas en haut) ; h : nombre pseudo-aléatoire 0..1 de la case."""
    if nom == "haie":
        return ["oak_leaves" + F_] * 2
    if nom == "haie_sombre":
        return ["spruce_leaves" + F_] * 2
    if nom == "haie_claire":
        return ["azalea_leaves" + F_] * 2
    if nom == "haie_basse":
        return ["oak_leaves" + F_]
    if nom == "haie_folle":
        return ["oak_leaves" + F_] * (1 if h < .12 else 3 if h > .55 else 2)
    if nom == "muret":
        return ["stone_brick_wall"]
    if nom == "muret_mousse":
        return ["mossy_stone_brick_wall" if h < .4 else "stone_brick_wall"]
    if nom == "muret_beton":
        return ["d:beton_banche_mur"]
    if nom == "mur_grille":
        return ["stone_bricks", "d:balustrade_fer"]
    if nom == "grille":
        return ["d:balustrade_fer"]
    if nom == "palissade":
        return ["d:bardage_gris"] * 2
    if nom == "cloture_bois":
        return ["spruce_fence"]
    if nom == "balustrade":
        return ["d:balustrade_bois"]
    if nom == "grillage":
        return ["d:grillage"]
    if nom == "grillage_haut":                                          # cour d'entrepôt, d'usine ou de dépôt : trois blocs au moins, comme une enceinte (29/12)
        return ["d:grillage", "d:grillage", "d:grillage_haut"]
    if nom == "mur_haut":
        return ["stone_bricks", "stone_bricks" if h > .25 else "cracked_stone_bricks", "stone_brick_slab"]
    if nom == "mur_brique":                                           # brun sombre, comme les murs de brique des bâtiments repris : la terre cuite grise du pack est une brique rouge orangé (29/12)
        return ["brown_terracotta", "brown_terracotta", "stone_brick_slab"]
    if nom == "mur_enduit":
        return ["stone_bricks", "white_concrete", "stone_brick_slab"]
    if nom == "pilier":                                               # à côté d'un muret d'un bloc : à peine plus haut que lui
        return ["stone_bricks", "stone_brick_slab"]
    if nom == "pilier_haut":                                          # à côté d'une grille ou d'un mur de deux blocs
        return ["stone_bricks", "stone_bricks", "stone_brick_slab"]
    if nom == "pilier_brique":
        return ["brown_terracotta", "brown_terracotta", "stone_brick_slab"]
    if nom == "barbele":
        return ["spruce_fence"]
    if nom == "garde_corps":
        return ["d:garde_corps"]
    if nom == "parapet":
        return ["stone_brick_wall"]
    if nom == "portillon":
        return []
    raise KeyError(nom)


def hachage(x, z, g=0):
    v = (int(x) * 374761393 + int(z) * 668265263 + g * 2246822519) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF) / 65536.0


# ================================================================================================ dessin des jardins et de la rue (en plan)
class Dessin:
    """Tout ce qui n'est pas un bâtiment : sol par case, clôtures par case, objets [type, x, z, …], surfaces à aplanir."""

    def __init__(s, v):
        s.v = v
        s.sol = np.zeros((v.H, v.W), np.uint8)
        s.cloture = np.zeros((v.H, v.W), np.uint8)
        s.libre = np.ones((v.H, v.W), bool)                         # rien de posé dans la case
        s.nappe = np.zeros((v.H, v.W), bool)                         # sol tendu entre ses bords (places, parkings, cours)
        s.fixe = np.zeros((v.H, v.W), bool)                          # déjà mis à niveau : la nappe s'y accroche
        s.obj, s.plats, s.canaux = [], [], []

    def objet(s, *e):
        s.obj.append([a if isinstance(a, (str, dict, list)) or a is None else (int(a) if float(a).is_integer() else float(a)) for a in e])


class Lot:
    """Parcelle d'un bâtiment, en repère local : i le long de la façade (0..w-1), j vers la rue (0 : dernier rang du volume, > 0 : dehors devant, < 0 : dans et derrière)."""

    def __init__(s, v, b):
        s.v, s.b, s.q = v, b, b["q"]
        s.w = b["l"] if s.q % 2 == 0 else b["p"]
        s.p = b["p"] if s.q % 2 == 0 else b["l"]
        s.f = fiche(b["nom"], b["graine"], s.q, {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        s.n = b["n"] + 1

    def m(s, i, j):
        b, q = s.b, s.q
        if q == 0:
            return b["x"] + i, b["z"] + b["p"] - 1 + j
        if q == 1:
            return b["x"] - j, b["z"] + i
        if q == 2:
            return b["x"] + b["l"] - 1 - i, b["z"] - j
        return b["x"] + b["l"] - 1 + j, b["z"] + b["p"] - 1 - i

    def inv(s, x, z):
        b, q = s.b, s.q
        if q == 0:
            return x - b["x"], z - b["z"] - b["p"] + 1
        if q == 1:
            return z - b["z"], b["x"] - x
        if q == 2:
            return b["x"] + b["l"] - 1 - x, b["z"] - z
        return b["z"] + b["p"] - 1 - z, x - b["x"] - b["l"] + 1

    def face(s, f):
        """Face locale (« south » = vers la rue) -> face du monde."""
        return FACES[(FACES.index(f) + s.q) % 4]

    def ok(s, i, j):
        """Case de la parcelle, libre ?"""
        x, z = s.m(i, j)
        a, c = x - s.v.x0, z - s.v.z0
        return 0 <= a < s.v.W and 0 <= c < s.v.H and s.v.lot[c, a] == s.n and s.v.des.libre[c, a]

    def dedans(s, i, j):
        x, z = s.m(i, j)
        a, c = x - s.v.x0, z - s.v.z0
        return 0 <= a < s.v.W and 0 <= c < s.v.H and s.v.lot[c, a] == s.n

    def rect(s, i0, j0, i1, j1, marge=0):
        """Tout le rectangle local (et sa marge) est libre et dans la parcelle."""
        return all(s.ok(i, j) for i in range(i0 - marge, i1 + marge + 1) for j in range(j0 - marge, j1 + marge + 1))

    def prendre(s, i0, j0, i1, j1):
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                x, z = s.m(i, j)
                s.v.des.libre[z - s.v.z0, x - s.v.x0] = False

    def sol(s, i0, j0, i1, j1, code, prendre=False, seulement=True):
        for i in range(min(i0, i1), max(i0, i1) + 1):
            for j in range(min(j0, j1), max(j0, j1) + 1):
                if seulement and not s.dedans(i, j):
                    continue
                x, z = s.m(i, j)
                a, c = x - s.v.x0, z - s.v.z0
                if s.v.zv[c, a] and s.v.zv[c, a] != 4:
                    continue
                s.v.des.sol[c, a] = SOL[code]
                if prendre:
                    s.v.des.libre[c, a] = False

    def objet(s, t, i, j, nom, face="south", *reste, prendre=True):
        x, z = s.m(i, j)
        s.v.des.objet(t, x, z, nom, s.face(face) if face in FACES else face, *reste)
        if prendre:
            s.v.des.libre[z - s.v.z0, x - s.v.x0] = False

    def prop(s, i, j, nom, face="south", l=1, p=1):
        """Prop de l × p cases : (i, j) case en bas à gauche devant pour celui qui le regarde de la face."""
        s.objet("m", i, j, nom, face)
        from volume import cellule
        for a in range(l):
            for c in range(p):
                d = cellule((a, 0, -c), s.face(face))
                x, z = s.m(i, j)
                u, w = z + d[2] - s.v.z0, x + d[0] - s.v.x0
                if 0 <= u < s.v.H and 0 <= w < s.v.W:
                    s.v.des.libre[u, w] = False

    def loot(s, i, j, nom, face="south"):
        s.objet("c", i, j, nom, face)
        from volume import CONT, cellule
        x, z = s.m(i, j)
        for k in CONT[nom]["cellules"]:
            d = cellule(k, s.face(face))
            u, w = z + d[2] - s.v.z0, x + d[0] - s.v.x0
            if 0 <= u < s.v.H and 0 <= w < s.v.W:
                s.v.des.libre[u, w] = False

    def arbre(s, i, j, fam, k, rayon):
        x, z = s.m(i, j)
        s.v.des.objet("arbre", x, z, fam, k, rayon)
        s.v.des.libre[z - s.v.z0, x - s.v.x0] = False

    def chercher(s, l, p, i0, i1, j0, j1, marge=1, note=None, al=None):
        """Cherche une place libre l × p (local) dont le coin (i, j) mini est dans [i0..i1] × [j0..j1]. note(i, j) : plus petit = mieux."""
        c = [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]
        if al is not None:
            al.shuffle(c)
        if note is not None:
            c.sort(key=lambda t: note(*t))
        for i, j in c:
            if s.rect(i, j, i + l - 1, j + p - 1, marge):
                return i, j
        return None


# parcelle selon le style : profondeur devant, derrière, de côté
ETENDUES = {"pavillon": (14, 17, 8), "maison": (12, 15, 7), "village": (8, 14, 6), "mitoyen": (5, 16, 0), "centre": (4, 14, 1), "public": (14, 10, 9), "commerce": (10, 8, 6), "ferme": (16, 16, 14),
            "chalet": (12, 14, 10), "barre": (14, 14, 12), "industrie": (10, 10, 8), "rien": (0, 0, 0), "annexe": (0, 0, 0)}


def parcelles(s, reste_max=170):
    """Partage le sol entre les bâtiments : chaque case va au plus proche (mesure rectangulaire selon le style), jusqu'à la rue ; les petits restes vont au voisin."""
    H, W = s.H, s.W
    mieux = np.full((H, W), 1.0, np.float32)
    lot = np.zeros((H, W), np.int16)
    for b in s.b:
        if b.get("parent") is not None or b["style"] == "rien":
            continue
        av, ar, co = b["o"].get("etendue") or ETENDUES[b["style"]]
        q = b["q"]
        i0, j0, i1, j1 = b["x"] - s.x0, b["z"] - s.z0, b["x"] - s.x0 + b["l"] - 1, b["z"] - s.z0 + b["p"] - 1
        haut, bas, gauche, droite = {0: (ar, av, co, co), 1: (co, co, av, ar), 2: (av, ar, co, co), 3: (co, co, ar, av)}[q]   # nord, sud, ouest, est
        a0, a1, c0, c1 = max(0, j0 - haut), min(H, j1 + bas + 1), max(0, i0 - gauche), min(W, i1 + droite + 1)
        zz, xx = np.mgrid[a0:a1, c0:c1]
        dn = np.maximum(j0 - zz, 0) / (haut + .5)
        ds = np.maximum(zz - j1, 0) / (bas + .5)
        dw = np.maximum(i0 - xx, 0) / (gauche + .5)
        de = np.maximum(xx - i1, 0) / (droite + .5)
        m = np.maximum(np.maximum(dn, ds), np.maximum(dw, de)) * .98
        t = (m < mieux[a0:a1, c0:c1]) & (s.zv[a0:a1, c0:c1] == 0) & (s.noneau[a0:a1, c0:c1] > 1.5) & ~s.defense[a0:a1, c0:c1]
        lab, k = nd.label(t | ((zz >= j0) & (zz <= j1) & (xx >= i0) & (xx <= i1)))
        t &= lab == lab[(j0 + j1) // 2 - a0, (i0 + i1) // 2 - c0]
        mieux[a0:a1, c0:c1][t] = m[t]
        lot[a0:a1, c0:c1][t] = b["n"] + 1
    for b in s.b:                                                     # les annexes (garage, abri) dans la parcelle de leur maison
        if b.get("parent") is not None:
            i, j = b["x"] - s.x0, b["z"] - s.z0
            z = lot[max(0, j - 1):j + b["p"] + 1, max(0, i - 1):i + b["l"] + 1]
            z[(z == 0) | (z == b["n"] + 1)] = b["parent"] + 1
    # jusqu'à la rue, puis les petits restes entre parcelles
    for tour in range(2):
        vide = (lot == 0) & (s.zv == 0) & (s.noneau > 1.5) & ~s.defense
        d, (jj, ii) = nd.distance_transform_edt(lot == 0, return_indices=True)
        if tour == 0:
            m = vide & (s.D < 9) & (d < 9)
        else:
            lab, k = nd.label(vide)
            n = np.bincount(lab.ravel(), minlength=k + 1)
            m = vide & (n[lab] < reste_max) & (d < 14)
        lot[m] = lot[jj[m], ii[m]]
    # une parcelle d'un seul tenant
    for b in s.b:
        n = b["n"] + 1
        i, j = b["x"] - s.x0, b["z"] - s.z0
        c = (slice(max(0, j - 60), j + b["p"] + 60), slice(max(0, i - 60), i + b["l"] + 60))
        t = lot[c] == n
        if not t.any():
            continue
        lab, k = nd.label(t)
        if k > 1:
            y, x = min(b["p"] // 2 + min(60, j), t.shape[0] - 1), min(b["l"] // 2 + min(60, i), t.shape[1] - 1)
            g = lab[y, x] or int(np.bincount(lab[lab > 0]).argmax())
            lot[c][t & (lab != g)] = 0
    s.lot = lot
    s.des = Dessin(s)
    for p in s.places:
        s.des.sol[p["m"]] = SOL[p["mat"]]
        s.des.nappe[p["m"]] = True
    for b in s.b:                                                     # cases tenues par les murs
        f = fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        i, j = b["x"] - s.x0, b["z"] - s.z0
        s.des.libre[j:j + b["p"], i:i + b["l"]] &= ~f.bati
        b["_bati"] = f.bati
    return lot


def cloturer(s, choix):
    """Clôtures au bord des parcelles. choix(b) -> dict(rue=…, cote=…, fond=…) : noms de clôture ou None. Une ligne entre voisins, une au bord de la rue."""
    lot, H, W = s.lot, s.H, s.W
    g = np.pad(lot, 1)
    r = np.pad(s.zv > 0, 1)
    vo = [(dz, dx) for dz in (-1, 0, 1) for dx in (-1, 0, 1) if dz or dx]
    par = {b["n"] + 1: choix(b) for b in s.b if b.get("parent") is None}
    mi = np.zeros((H, W), bool)
    for b in s.b:
        i, j = b["x"] - s.x0, b["z"] - s.z0
        mi[j:j + b["p"], i:i + b["l"]] |= b["_bati"]
    for n, c in par.items():
        if not c:
            continue
        m = lot == n
        if not m.any():
            continue
        jj, ii = np.nonzero(m)
        a0, a1, c0, c1 = jj.min(), jj.max() + 1, ii.min(), ii.max() + 1
        t = m[a0:a1, c0:c1]
        rue = np.zeros(t.shape, bool)
        cote = np.zeros(t.shape, bool)
        fond = np.zeros(t.shape, bool)
        for dz, dx in vo:
            q = g[a0 + 1 + dz:a1 + 1 + dz, c0 + 1 + dx:c1 + 1 + dx]
            w = r[a0 + 1 + dz:a1 + 1 + dz, c0 + 1 + dx:c1 + 1 + dx]
            rue |= w
            autre = (q != n) & ~w & (q > 0)
            pc = np.vectorize(lambda k: bool(par.get(int(k))), otypes=[bool])(q) if autre.any() else autre
            cote |= autre & ((q > n) | ~pc)
            fond |= (q == 0) & ~w
        for masque, cle in ((fond, "fond"), (cote, "cote"), (rue, "rue")):
            k = c.get(cle)
            if not k:
                continue
            z = masque & t & ~mi[a0:a1, c0:c1] & s.des.libre[a0:a1, c0:c1]
            s.des.cloture[a0:a1, c0:c1][z] = CLO[k]


Ville.parcelles, Ville.cloturer, Ville.image = parcelles, cloturer, image_plan


# ================================================================================================ enregistrement et relecture
def sauver(s):
    """Écrit villes/_<ville>.json (voies, poses, objets) et .npz (sol, clôtures, parcelles)."""
    garder_signatures()
    if A.actif():
        A.degager_portes(s)
    voies = s.voies()
    poses = []
    for b in s.b:
        o = dict(b["opts"])
        poses.append([b["nom"], int(b["graine"]), int(b["x"]), int(b["z"]), int(b["q"]), o])
    d = {"voies": voies, "poses": poses, "x0": s.x0, "z0": s.z0, "objets": s.des.obj, "plats": s.des.plats, "canaux": s.des.canaux, "pignons": getattr(s.des, "pignons", []), "fini": time_()}
    if A.actif():
        d["anciens"] = s.anciens
    d["cle"] = "%08x" % (zlib.crc32(json.dumps([voies, poses, s.des.obj], ensure_ascii=False, default=float).encode()) & 0xffffffff)      # la même dans les deux fichiers : une ville dépareillée est refusée
    q = getattr(s.des, "quai", np.zeros((1, 1), np.uint8))
    import os                                                         # les deux fichiers d'un coup : l'assembleur ne lit jamais une ville à moitié écrite
    f, g = fichiers(s.id, True)
    np.savez_compressed(str(g) + ".tmp.npz", sol=s.des.sol, cloture=s.des.cloture, lot=s.lot, nappe=s.des.nappe, fixe=s.des.fixe, quai=q, quai_y=getattr(s.des, "quai_y", np.zeros((1, 1), np.int16)), cle=np.array(d["cle"]))
    Path(str(f) + ".tmp").write_text(json.dumps(d, ensure_ascii=False))
    os.replace(str(g) + ".tmp.npz", g)
    os.replace(str(f) + ".tmp", f)


def time_():
    import time
    return time.strftime("%H:%M")


Ville.sauver = sauver


def fichiers(ident, ecrire=False):
    """Les deux fichiers d'un lieu. HZ_VILLES=<dossier> : ceux d'un essai mis de côté (lus là s'ils y sont, écrits là), sans toucher à la version en place."""
    d = os.environ.get("HZ_VILLES")
    if d and not Path(d).is_absolute():
        d = ICI.parent / d                                              # « villes/fabriques » : compté depuis outils/ile, d'où que l'on lance
    if d and (ecrire or (Path(d) / ("_%s.json" % ident)).exists()):
        return Path(d) / ("_%s.json" % ident), Path(d) / ("_%s.npz" % ident)
    return ICI / ("_%s.json" % ident), ICI / ("_%s.npz" % ident)


def depareille(ident):
    """None si les deux fichiers d'un lieu viennent du même calcul, sinon la phrase qui le dit. Une ville = _<lieu>.json (maisons, rues, objets) + _<lieu>.npz (sols, clôtures, parcelles)."""
    f, g = fichiers(ident)
    if not f.exists():
        return None
    if not g.exists():
        return "_%s.npz manque : relancer « villes/%s.py noms »" % (ident, ident)
    a = json.loads(f.read_text()).get("cle")
    with np.load(g) as z:
        b = str(z["cle"]) if "cle" in z.files else None
    if a is None and b is None:                                       # calculés avant la clé : au moins écrits ensemble
        if abs(f.stat().st_mtime - g.stat().st_mtime) < 180:
            return None
    elif a == b:
        return None
    return "_%s.json et _%s.npz ne viennent pas du même calcul (maisons d'un plan, jardins et clôtures d'un autre) : relancer « villes/%s.py noms »" % (ident, ident, ident)


def lire(ident):
    """(VOIES, POSES) d'une ville déjà calculée."""
    f = fichiers(ident)[0]
    if not f.exists():
        return [], []
    d = json.loads(f.read_text())
    return d["voies"], d["poses"]


class Pinceau:
    """Pose des objets sur le sol final ; garde les points pour l'assembleur."""

    def __init__(s, T):
        s.T, s.pts, s.loot, s.tete = T, [], [], {}

    def ligne(s, x, z, y, *blocs):
        for k, e in enumerate(blocs):
            if e:
                s.pts.append((x, y + k, z, B.ID(e)))

    def base(s, x, z):
        """y de la première case libre au-dessus du sol ; la couche fine de la case est ôtée (ou arrondie au bloc du dessus)."""
        T, a, c = s.T, z + O, x + O
        if T["n"][a, c] >= 5:
            T["h"][a, c] += 1
        T["n"][a, c] = 0
        return int(T["h"][a, c]) + 1

    def dessus(s, x, z):
        return float(s.T["h"][z + O, x + O]) + 1 + float(s.T["n"][z + O, x + O]) / 8

    def aplanir(s, x0, z0, x1, z1, y=None):
        """Met une petite surface à la même hauteur (médiane), arrondie au huitième."""
        c = (slice(z0 + O, z1 + O + 1), slice(x0 + O, x1 + O + 1))
        h = s.T["h"][c] + 1 + s.T["n"][c] / 8.0
        y = float(np.median(h)) if y is None else y
        e = int(round(y * 8))
        s.T["h"][c] = e // 8 - 1
        s.T["n"][c] = e % 8
        return e / 8

    def asseoir(s, x, z, y):
        """Le sol d'une case arrive juste sous un objet posé à y (jamais de trou à côté d'un objet de plusieurs cases)."""
        a, c = z + O, x + O
        if abs(int(s.T["h"][a, c]) + 1 - y) <= 1 and s.T["occupe"][a, c] not in (5, 9):
            s.T["h"][a, c], s.T["n"][a, c] = y - 1, 0

    def planer(s, x0, z0, x1, z1):
        """Remplace le relief d'une grande surface par un plan incliné très doux (parking)."""
        c = (slice(z0 + O, z1 + O + 1), slice(x0 + O, x1 + O + 1))
        h = s.T["h"][c] + 1 + s.T["n"][c] / 8.0
        zz, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]
        A = np.stack([np.ones(h.size), xx.ravel() - xx.mean(), zz.ravel() - zz.mean()], 1)
        k = np.linalg.lstsq(A, h.ravel(), rcond=None)[0]
        k[1:] = np.clip(k[1:], -.045, .045)
        e = np.round((A @ k).reshape(h.shape) * 8).astype(int)
        lib = ~np.isin(s.T["occupe"][c], (1, 2, 4, 5, 9))
        s.T["h"][c] = np.where(lib, e // 8 - 1, s.T["h"][c])
        s.T["n"][c] = np.where(lib, e % 8, s.T["n"][c])

    def conteneur(s, x, y, z, nom, face):
        from volume import CONT, cellule
        for k in CONT[nom]["cellules"]:
            d = cellule(k, face)
            if d[1] == 0:
                s.asseoir(x + d[0], z + d[2], y)
            if d == (0, 0, 0):
                s.pts.append((x, y, z, B.ID("l:%s[facing=%s]" % (nom, face))))
            elif abs(d[0]) <= 3 and abs(d[2]) <= 3 and 0 <= d[1] <= 3:
                s.pts.append((x + d[0], y + d[1], z + d[2], B.ID("l:partie[dx=%d,dy=%d,dz=%d]" % (d[0] + 3, d[1], d[2] + 3))))
        if not nom.startswith("vehicules_"):
            s.loot.append((x, y, z, nom))

    def meuble(s, x, y, z, nom, face, **props):
        from volume import PROPS, cellule
        full = nom if ":" in nom else "heraliz_decors:" + nom
        full = B.decouper(full)[0]
        d = B.DEFS.get(full)
        if d is None:
            B.etat(full)
        t = (B.PREVUS.get(full) or PROPS.get(full) or {}).get("taille") or [1, 1, 1]
        cases = [(i, j, -k) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])]
        for n, c in enumerate(cases):
            e = cellule(c, face)
            if e[1] == 0:
                s.asseoir(x + e[0], z + e[2], y)
            pr = dict(props)
            if "facing" in d["p"]:
                pr["facing"] = face
            if len(cases) > 1 and "case" in d["p"]:
                pr["case"] = n
            s.pts.append((x + e[0], y + e[1], z + e[2], B.ID(B.avec(full, **pr) if pr else full)))


def habiller_pignon(P, p, face, quoi, graine):
    """Mur mitoyen nu : lierre en grandes langues, tags au pied, ou échelle de secours jusqu'au toit. face : côté du monde où le mur se voit."""
    import registre as R
    v = R.construire(p["nom"], p["graine"], **{k: w for k, w in p["opts"].items() if k not in ("chevauche", "route", "y")})
    v = v.tourne(p["quarts"]) if p["quarts"] else v
    rg = np.random.default_rng(graine)
    a = v.a[v.cave:]
    plein = np.array([i > 1 and B.DEFS[B.base(i)]["plein"] for i in range(len(B.NOMS))])
    dx, dz = dict(south=(0, 1), north=(0, -1), east=(1, 0), west=(-1, 0))[face]
    n = v.l if dz else v.p
    mur = {}
    for u in range(n):
        for y in range(1, v.h):
            r = a[y, ::-1 if dz > 0 else 1, u] if dz else a[y, u, ::-1 if dx > 0 else 1]
            k = np.flatnonzero(plein[r])
            if len(k) and k[0] <= 1:                                    # mur au ras du volume (ou un bloc en retrait)
                mur[u, y] = int(k[0])
    if len(mur) < 40:
        return
    accroche = {"south": "north", "north": "south", "east": "west", "west": "east"}[face]

    def monde(u, y, k):
        e = 1 - k                                                       # juste devant le mur
        if dz:
            return p["x"] + u, p["y"] + y, (p["z"] + v.p - 1 + e if dz > 0 else p["z"] - e)
        return (p["x"] + v.l - 1 + e if dx > 0 else p["x"] - e), p["y"] + y, p["z"] + u
    haut = {}
    for (u, y) in mur:
        haut[u] = max(haut.get(u, 0), y)
    q_, pris = set(quoi.replace("+", "_").split("_")), set()
    H0 = max(haut.values())
    if "volets" in q_ and H0 >= 6 and n >= 6:                              # fenêtres aux volets fermés, bien alignées d'un étage à l'autre
        bois = ("spruce", "spruce", "dark_oak")[int(rg.integers(3))]
        tour = int(rg.integers(2))                                       # une fenêtre sur deux : volets ouverts, store baissé
        cols = [n // 2 - 1] if n < 10 else [round(n * .27) - 1, round(n * .73) - 1]
        for f in range((H0 - 1) // 4):
            y0 = 2 + 4 * f
            for ku, u0 in enumerate(cols):
                c = [(u0 + i, y0 + j) for i in (0, 1) for j in (0, 1)]
                if rg.random() < (.45 if f == 0 else .12) or not all((u, y + j) in mur and mur[u, y] == mur[c[0]] for u, y in c for j in (0, 1)):
                    continue
                battants = [(u0 + i, y0 + j) for i in (-1, 2) for j in (0, 1)]
                if (f + ku + tour) % 2 == 0 and all(mur.get(q) == mur[c[0]] for q in battants):
                    for u, y in c:
                        P.pts.append((*monde(u, y, mur[u, y]), B.ID("d:store_venitien[facing=%s]" % face)))
                    c = battants + c
                else:
                    battants = c
                for u, y in battants:
                    P.pts.append((*monde(u, y, mur[u, y]), B.ID("%s_trapdoor[facing=%s,half=bottom,open=true]" % (bois, face))))
                pris.update(c)
                if "clim" in q_ and f and rg.random() < .3 and (u0 + 3, y0) in mur:
                    P.pts.append((*monde(u0 + 3, y0, mur[u0 + 3, y0]), B.ID("d:climatiseur[facing=%s]" % face)))
                    pris.add((u0 + 3, y0))
    if "echafaud" in q_ and n >= 10:                                       # échafaudage de bois : deux planches de large, une échelle, on monte jusqu'au toit
        w = min(9, n - 3)
        u0 = int(rg.integers(1, n - w))
        col = list(range(u0, u0 + w))
        ech = u0 + w - 2
        H1 = min(haut.get(u, 0) for u in col)
        T = P.T
        case = {(u, e): (lambda q: (q[0] + dx * (e - 1), q[2] + dz * (e - 1)))(monde(u, 0, 0)) for u in col for e in (1, 2)}
        libre = all(T["occupe"][z + O, x + O] not in (1, 4, 5) and T["eau"][z + O, x + O] <= T["h"][z + O, x + O] for x, z in case.values())
        etages = [y for y in (4, 8, 12, 16) if y <= H1 + 1]
        if libre and etages:
            haut_ = etages[-1]
            for u in col:
                (x1, z1), (x2, z2) = case[u, 1], case[u, 2]
                g1, g2 = int(T["h"][z1 + O, x1 + O]) + 1, int(T["h"][z2 + O, x2 + O]) + 1
                poteau = (u - u0) % 4 == 0 or u == col[-1]
                if poteau:
                    for y in range(g2, p["y"] + haut_ + 3):
                        P.pts.append((x2, y, z2, B.ID("spruce_fence")))
                for y in etages:
                    Y = p["y"] + y
                    if u != ech:
                        if rg.random() < .93:
                            P.pts.append((x1, Y, z1, B.ID("spruce_slab[type=top]")))
                    if not poteau:
                        P.pts.append((x2, Y, z2, B.ID("spruce_slab[type=top]")))
                        r_ = rg.random()
                        if r_ < .9:                                        # garde-corps : croisillons et barres
                            P.pts.append((x2, Y + 1, z2, B.ID("u:echaf_croix[facing=%s]" % face if r_ < .55 else "spruce_fence")))
                if u == ech:
                    for y in range(g1, p["y"] + haut_ + 1):
                        P.pts.append((x1, y, z1, B.ID("ladder[facing=%s]" % face)))
                if not poteau and rg.random() < .5 and p["y"] + etages[0] - g2 >= 2:
                    P.pts.append((x2, p["y"] + etages[0] - 1, z2, B.ID("u:echaf_croix[facing=%s]" % face)))
            u = u0 + int(rg.integers(1, max(2, w - 3)))
            x1, z1 = case[u, 1]
            P.conteneur(x1, p["y"] + etages[-1] + 1, z1, ("t2_caisse_outils", "t1_pots_peinture", "t3_sac_police", "t2_sac_randonnee")[int(rg.integers(4))], face)
            pris.update((u, y) for u in col for y in range(0, haut_ + 2))
    if "echelle" in q_:
        us = [u for u in range(1, n - 1) if haut.get(u, 0) >= 5 and all((u, y) in mur and (u, y) not in pris for y in range(1, haut[u] + 1))]
        if us:
            u = us[int(rg.integers(len(us)))]
            for y in range(1, haut[u] + 1):
                P.pts.append((*monde(u, y, mur[u, y]), B.ID("ladder[facing=%s]" % face)))
                pris.add((u, y))
    if "lierre" in q_:
        liane = B.ID("vine[%s=true]" % accroche)
        force = {}
        for _ in range(3 + n // 5):
            u0, large = rg.uniform(1, n - 1), rg.uniform(1.5, 4.2)
            bas = rg.random() < .7
            lon = H0 * (rg.uniform(.35, .95) if bas else rg.uniform(.2, .5))
            ph, am, der = rg.uniform(0, 6), rg.uniform(.5, 1.6), rg.uniform(-.16, .16)
            for k in range(int(lon)):
                t = k / lon
                c = u0 + der * k + am * math.sin(k * .35 + ph) * min(1, k / 5)
                w = large * (1 - t) ** .6 + .3
                y = 1 + k if bas else H0 - k
                for q in range(int(c - w), int(c + w) + 1):
                    if abs(q - c) < w * rg.uniform(.75, 1.05):
                        force[q, y] = max(force.get((q, y), 0), 1 - abs(q - c) / w)
        for (u, y), f in force.items():
            if (u, y) in mur and (u, y) not in pris:
                P.pts.append((*monde(u, y, mur[u, y]), liane))
    if "tag" in q_:
        for _ in range(1 + n // 11):
            u, y = int(rg.integers(1, n - 1)), int(rg.integers(1, 4))
            if (u, y) in mur and (u, y) not in pris:
                pris.add((u, y))
                P.pts.append((*monde(u, y, mur[u, y]), B.ID("d:tag_mur[facing=%s,motif=%s]" % (face, B.DEFS["heraliz_decors:tag_mur"]["p"]["motif"][int(rg.integers(len(B.DEFS["heraliz_decors:tag_mur"]["p"]["motif"])))]))))


_A3 = None
REMPLACE = {"chene": ("chene",), "hetre": ("hetre", "chene"), "tilleul": ("tilleul", "hetre", "chene"), "platane": ("platane", "hetre", "chene"), "marronnier": ("marronnier", "chene"), "pommier": ("pommier", "bouleau"),
            "cypres": ("cypres", "epicea"), "bouleau": ("bouleau", "chene"), "pin": ("pin", "epicea"), "sapin": ("epicea",), "sapin_neige": ("epicea_neige", "epicea"), "saule": ("saule", "chene"), "mort": ("arbre_mort",),
            "buisson_vert": ("buisson",), "buisson_clair": ("buisson",), "buisson_fleuri": ("buisson",), "buisson_sombre": ("buisson",), "buisson_bouleau": ("buisson",)}
DEPOT = Path("modules")
_LIVRE = {}


def livre(espece):
    """L'essence est-elle déjà dans le jeu (dépôt) ? Une ville ne part jamais avec un arbre que les joueurs n'ont pas encore."""
    if espece not in _LIVRE:
        nom = _A3.FICHES[espece][0]["nom"]                             # nom du bloc : arbre_<nom>
        _LIVRE[espece] = not DEPOT.is_dir() or any(DEPOT.glob("*/src/client/resources/assets/heraliz_decors/blockstates/arbre_%s.json" % nom))
    return _LIVRE[espece]


def modele(fam):
    """Espèce modelée (batiments/_arbres3d.py) qui remplace une famille d'arbres en blocs, ou None (buissons, souches, troncs couchés)."""
    global _A3
    if _A3 is None:
        try:
            if str(ILE / "batiments") not in sys.path:
                sys.path.insert(1, str(ILE / "batiments"))
            import _arbres3d
            _A3 = _arbres3d
        except Exception:  # noqa: BLE001
            _A3 = False
    if not _A3:
        return None
    return next((e for e in REMPLACE.get(fam, ()) if e in _A3.ESPECES and livre(e)), None)


def arbre3d(fam, k, x, z):
    """Blocs d'un arbre modelé : [(dx, dy, dz, état)], nombre de cases du tronc. k petit : arbre plus petit ; forme et sens tirés de la place."""
    e = modele(fam)
    F = _A3.FICHES[e]
    ordre = {"petit": 0, "moyen": 1, "grand": 2, "geant": 3}
    veut = 0 if k <= 0 else 1 if k <= 2 else 2
    poids = [max(0.0, 1.0 - .62 * abs(ordre.get(f["taille"], veut) - veut)) for f in F]      # la bonne taille surtout, un cran d'écart parfois : jamais deux arbres pareils côte à côte
    if not any(poids):
        poids = [1.0] * len(F)
    u, i = hachage(x, z, 77) * sum(poids), 0
    while i < len(F) - 1 and u >= poids[i]:
        u -= poids[i]
        i += 1
    return _A3.blocs(e, i, int(hachage(x, z, 78) * 4)), F[i]["troncs"]


def tendre_nappe(h, n, m, eau=None):
    """Remplace les hauteurs des cases du masque par une membrane accrochée à tout ce qui l'entoure (équation de Laplace)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    m = m.copy()
    m[0] = m[-1] = False
    m[:, 0] = m[:, -1] = False
    lab, k = nd.label(m)
    s = h.astype(np.float64) + 1 + n / 8.0
    if eau is not None:
        s = np.maximum(s, eau)
    for q, ob in enumerate(nd.find_objects(lab)):
        jj, ii = np.nonzero(lab[ob] == q + 1)
        jj, ii = jj + ob[0].start, ii + ob[1].start
        N = len(jj)
        if N < 4 or N > 60000:
            continue
        num = np.full(h.shape, -1, np.int64)
        num[jj, ii] = np.arange(N)
        L, C, V, b = [np.arange(N)], [np.arange(N)], [np.full(N, 4.0)], np.zeros(N)
        for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            v = num[jj + dj, ii + di]
            d = v >= 0
            L.append(np.arange(N)[d])
            C.append(v[d])
            V.append(np.full(int(d.sum()), -1.0))
            b[~d] += s[jj[~d] + dj, ii[~d] + di]
        A = coo_matrix((np.concatenate(V), (np.concatenate(L), np.concatenate(C))), shape=(N, N)).tocsc()
        r = spsolve(A, b)
        e = np.round(r * 8).astype(np.int64)
        h[jj, ii] = e // 8 - 1
        n[jj, ii] = e % 8


def soutenements(T, c, x0, z0, zone, bati, bloc="stone_bricks"):
    """Petits murs de pierre là où le sol fait une marche de plus d'un bloc (au lieu de terre ou de gravier à nu)."""
    h, n, eau = T["h"][c], T["n"][c], T["eau"][c]
    s = np.where(eau > h, eau - 2, h).astype(np.int32)
    v = np.full(s.shape, 9999, np.int32)
    v[1:] = np.minimum(v[1:], s[:-1])
    v[:-1] = np.minimum(v[:-1], s[1:])
    v[:, 1:] = np.minimum(v[:, 1:], s[:, :-1])
    v[:, :-1] = np.minimum(v[:, :-1], s[:, 1:])
    t = (h - v >= 2) & zone & ~bati & (eau <= h)
    i = B.ID(bloc)
    out = []
    for j, k in np.argwhere(t):
        for y in range(int(v[j, k]), int(h[j, k])):
            out.append((k + x0, y, j + z0, i))
    return out


_ARBRES = None


def formes():
    global _ARBRES
    if _ARBRES is None:
        import arbres
        _ARBRES = arbres.tout()
    return _ARBRES


SENS = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
_NOM_SENS = {v: k for k, v in SENS.items()}


def desservir(P, poses, bati, voie, eau):
    """Aucune porte ne donne sur un mur de terre ni sur un vide : là où le sol saute de plus d'un bloc devant une porte, une petite cour est creusée si besoin, puis un escalier de pierre monte le long du mur
    (ou droit devant, s'il y a la place), ou descend. bati, voie : masques de la fenêtre. Rend (cases prises {(x, z)}, points à poser en dernier, nombre d'escaliers)."""
    T, x0, z0 = P.T, P.x0, P.z0
    H, W = bati.shape
    pris, pts, n_esc = set(), [], 0

    def dedans(x, z):
        return 0 <= z - z0 < H and 0 <= x - x0 < W

    def libre(x, z):
        return dedans(x, z) and not bati[z - z0, x - x0] and not voie[z - z0, x - x0] and T["eau"][z + O, x + O] <= T["h"][z + O, x + O] and T["occupe"][z + O, x + O] not in (1, 2, 4, 5) and (x, z) not in pris

    def haut(x, z):
        return float(T["h"][z + O, x + O]) + 1 + float(T["n"][z + O, x + O]) / 8

    def marche(x, z, dessus, vers):
        """Une marche dont le haut arrive à `dessus` (entier), qui monte vers `vers`. En grès dans le désert, en pierre ailleurs."""
        sol = int(T["h"][z + O, x + O])
        gres = int(T["mat"][z + O, x + O]) in (5, 7, 10)
        for y in range(min(sol, dessus - 2), dessus - 1):
            pts.append((x, y, z, B.ID("cut_sandstone" if gres else "stone_bricks")))
        pts.append((x, dessus - 1, z, B.ID("%s[facing=%s,half=bottom]" % ("sandstone_stairs" if gres else "stone_brick_stairs", vers))))
        for y in range(dessus, dessus + 3):
            pts.append((x, y, z, 1))
        T["h"][z + O, x + O], T["n"][z + O, x + O] = dessus - 1, 0      # la marche est le bloc du dessus
        pris.add((x, z))
    for p in poses:
        if p.get("sol", "") != "" or p["nom"].startswith(("petit_", "urbain_pont", "urbain_arbre", "jetee", "voilier", "feu_")):
            continue
        fi = fiche(p["nom"], p["graine"], p["quarts"], {k: v for k, v in p["opts"].items() if k not in ("chevauche", "route", "y", "recycleur")})
        sol, faites = p["y"] + 1, []
        for ex, ez, face, _ in fi.entrees:
            dx, dz = SENS[face]
            X, Z = p["x"] + int(ex), p["z"] + int(ez)
            if any(f == face and abs(X - a) + abs(Z - b) < 7 for a, b, f in faites):
                continue
            k = 0
            while k < 8 and dedans(X + dx * k, Z + dz * k) and bati[Z + dz * k - z0, X + dx * k - x0]:      # porche, auvent
                k += 1
            if k >= 8:
                continue
            avant, m, saut = float(sol), 0, None
            for q in range(k, k + 6):
                x, z = X + dx * q, Z + dz * q
                if not dedans(x, z) or bati[z - z0, x - x0]:
                    break
                e = haut(x, z) - avant
                if abs(e) > (.6 if p["nom"].startswith("ancien_") else 1.2):      # ancien bâtiment : de plain-pied, une vraie marche dès qu'il faudrait sauter
                    saut = q
                    break
                avant, m = haut(x, z), m + 1
            if saut is None:
                continue
            xs, zs = X + dx * saut, Z + dz * saut
            monte = haut(xs, zs) - avant
            if abs(monte) > 5.5:
                continue
            faites.append((X, Z, face))
            lx, lz = dz, dx                                             # le long du mur
            if monte > 0:
                if m == 0:                                            # la terre touche la porte : petite cour de trois sur deux au niveau du seuil
                    c = [(X + dx * q + lx * w, Z + dz * q + lz * w) for q in (k, k + 1) for w in (-1, 0, 1)]
                    if not all(libre(*q) or bati[q[1] - z0, q[0] - x0] for q in c[:3] if dedans(*q)) or not libre(*c[1]):
                        continue
                    for x, z in c:
                        if libre(x, z):
                            T["h"][z + O, x + O], T["n"][z + O, x + O] = sol - 1, 0
                            pts.append((x, sol - 1, z, B.ID("cut_sandstone" if int(T["mat"][z + O, x + O]) in (5, 7, 10) else "stone_bricks")))
                            pris.add((x, z))
                    m = 2 if libre_ou(c[4], pris) else 1
                    saut = k + m
                    xs, zs = X + dx * saut, Z + dz * saut
                    if not dedans(xs, zs) or bati[zs - z0, xs - x0]:
                        continue
                    avant = float(sol)
                    monte = haut(xs, zs) - avant
                    if monte <= 1.2:
                        n_esc += 1
                        continue
                bas = int(round(avant))
                n = max(1, int(math.ceil(monte - .35)))
                fait = False
                if m >= n + 1 or m == n and k > 0:                     # droit devant
                    c = [(X + dx * (saut - n + q), Z + dz * (saut - n + q)) for q in range(n)]
                    if all(libre(*q) or q in pris for q in c):
                        for q, (x, z) in enumerate(c):
                            marche(x, z, bas + q + 1, face)
                        fait = True
                if not fait:                                          # le long du mur, d'un côté ou de l'autre ; on débouche en haut par une case dégagée
                    q0 = saut - 1
                    for sens in (1, -1):
                        debut = 1
                        c = [(X + dx * q0 + lx * sens * (debut + q), Z + dz * q0 + lz * sens * (debut + q)) for q in range(n)]
                        if not all((libre(*q) or q in pris) and abs(haut(*q) - avant) < 1.3 for q in c if dedans(*q)) or not all(dedans(*q) for q in c):
                            continue
                        sx, sz = c[-1][0] + dx, c[-1][1] + dz
                        if not dedans(sx, sz) or bati[sz - z0, sx - x0] or not -.7 <= haut(sx, sz) - (bas + n) <= .7:
                            continue
                        for q, (x, z) in enumerate(c):
                            marche(x, z, bas + q + 1, _NOM_SENS[lx * sens, lz * sens])
                        for y in range(1, 3):                         # la clôture s'ouvre en haut
                            pts.append((sx, int(math.floor(haut(sx, sz))) + y, sz, 1))
                        pris.add((sx, sz))
                        fait = True
                        break
                n_esc += fait
            else:                                                     # un vide devant la porte : descendre tout droit
                bas = int(round(avant))
                n = max(1, int(math.ceil(-monte - .35)))
                c = [(X + dx * (saut + q), Z + dz * (saut + q)) for q in range(n)]
                if all(dedans(*q) and libre(*q) for q in c) and haut(*c[-1]) < bas:
                    for q, (x, z) in enumerate(c):
                        if haut(x, z) >= bas - q:
                            break
                        marche(x, z, bas - q, _NOM_SENS[-dx, -dz])
                    n_esc += 1
    return pris, pts, n_esc


def libre_ou(c, pris):
    return c in pris


def amenager(ident, T, poses=()):
    """Appelé par l'assembleur quand le sol est fini : jardins, clôtures, mobilier de rue. Rend (points [n, 4], butin)."""
    f = fichiers(ident)[0]
    if not f.exists():
        return np.zeros((0, 4), np.int64), []
    d = json.loads(f.read_text())
    e = depareille(ident)
    if e:
        raise RuntimeError(e)
    z = np.load(fichiers(ident)[1])
    sol, clo, lot = z["sol"], z["cloture"], z["lot"]
    x0, z0 = d["x0"], d["z0"]
    ici, plan_ = {(p[0], int(p[2]), int(p[3])) for p in d["poses"]}, {(p["nom"], p["x"], p["z"]) for p in poses}
    if plan_ and len(plan_ - ici) > .05 * len(plan_):                 # le plan a lu une version de la ville, les jardins en liraient une autre
        raise RuntimeError("_%s.json a été réécrit pendant la fabrication (%d bâtiments du plan n'y sont plus) : relancer le plan" % (ident, len(plan_ - ici)))
    H, W = sol.shape
    c = (slice(z0 + O, z0 + O + H), slice(x0 + O, x0 + O + W))
    occ, h, n, mat = T["occupe"][c], T["h"][c], T["n"][c], T["mat"][c]
    P = Pinceau(T)
    voie = (occ == 1) | (occ == 2) | (occ == 4) | (occ == 5)
    if (occ == 1).any():                                              # accotement d'herbe d'une ruelle pavée : pavé lui aussi (un trottoir d'une dalle sort par bouts sous la rive lisse du jeu)
        _, (jj, ii) = nd.distance_transform_edt(occ != 1, return_indices=True)
        loin_ = nd.distance_transform_edt(~((occ == 1) & np.isin(mat, (40, 41, 45)))) > 4.5      # bouts de trottoir égarés le long d'une ruelle
        t = (occ == 2) & ((mat < 40) | np.isin(mat, (43, 44)) & loin_) & np.isin(mat[jj, ii], (42, 56))
        mat[t] = mat[jj, ii][t]
    bati = np.zeros((H, W), bool)                                     # cases tenues par un bâtiment posé
    for p in poses:
        fi = fiche(p["nom"], p["graine"], p["quarts"], {k: v for k, v in p["opts"].items() if k not in ("chevauche", "route", "y")})
        a, b = p["z"] - z0, p["x"] - x0
        r = bati[max(0, a):a + p["p"], max(0, b):b + p["l"]]
        r |= fi.bati[max(0, -a):max(0, -a) + r.shape[0], max(0, -b):max(0, -b) + r.shape[1]]
    # surfaces à aplanir
    for e in d["plats"]:
        if len(e) > 5 and e[5] == "entier":                          # au bloc près : lignes peintes, objets bien assis
            a = [int(q) for q in e[:4]]
            s_ = T["h"][a[1] + O:a[3] + O + 1, a[0] + O:a[2] + O + 1] + 1 + T["n"][a[1] + O:a[3] + O + 1, a[0] + O:a[2] + O + 1] / 8.0
            P.aplanir(*a, int(round(float(np.median(s_)))))
        elif len(e) > 5 and e[5] == "pente":
            P.planer(*[int(q) for q in e[:4]])
        else:
            P.aplanir(*[int(q) for q in e[:4]], *(e[4:5] or [None]))
    # biefs et bassins reliés à la rivière : lit, berges de pierre
    for k in d.get("canaux", ()):
        Q = np.asarray(k["pts"], float)
        L = [Q[0]]
        for a, b in zip(Q, Q[1:]):
            m = max(1, int(np.hypot(*(b - a)) * 2))
            L += [a + (b - a) * (i + 1) / m for i in range(m)]
        zz, xx = np.mgrid[0:H, 0:W]
        dd, _ = cKDTree(np.asarray(L)).query(np.stack([xx.ravel() + x0 + .5, zz.ravel() + z0 + .5], 1), distance_upper_bound=k["demi"] + 3)
        dd = dd.reshape(H, W)
        lit = (dd <= k["demi"]) & ~voie & ~bati
        deja = T["eau"][c] > h
        t = lit & ~deja
        h[t], n[t], mat[t] = k["y"] - k.get("prof", 2), 0, 12
        T["eau"][c][t] = k["y"]
        t = (dd > k["demi"]) & (dd <= k["demi"] + 1.3) & ~deja & ~lit & ~voie
        y = np.maximum(h, k["y"] + k.get("bord", 0))
        n[t & (y > h)] = 0
        h[t] = y[t]
        n[t] = 0
        jj, ii = np.nonzero(t & ~bati)
        for q in range(3):
            P.pts.append(np.stack([ii + x0, h[jj, ii] - q, jj + z0, np.full(len(ii), B.ID("stone_bricks" if q else "d:pierre_seche"))], 1))
        occ[(dd <= k["demi"] + 1.3) & (occ == 0)] = 7
    # quais : plateau à la hauteur du trottoir, mur jusqu'au lit de la rivière
    if z["quai"].shape == (H, W):
        qu, qy = z["quai"], z["quai_y"]
        t = (qu > 0) & ~voie & ~bati
        T["eau"][c][t] = -99
        bas = nd.minimum_filter(np.where(t, 999, h), 3)
        h[t], n[t] = qy[t] // 8 - 1, qy[t] % 8
        r = t & (qu == 2)                                             # sous le parapet : un bloc entier
        h[r] += n[r] >= 4
        n[r] = 0
        i1, i2 = B.ID("stone_bricks"), B.ID("mossy_stone_bricks")
        for j, i in np.argwhere(t & (qu == 2)):
            lit = int(bas[j, i])
            if lit > 900:
                lit = int(h[j, i]) - 3
            for y in range(lit - 1, int(h[j, i]) + 1):
                P.pts.append((i + x0, y, j + z0, i2 if hachage(i, j, y) < .35 and y <= int(h[j, i]) - 2 else i1))
    # nappes : places, parkings et cours tendus entre trottoirs et bâtiments, sans marche ni creux
    if "nappe" in z.files:
        plat = np.zeros((H, W), bool)
        for p in poses:
            if p.get("sol", "") == "":
                a, b = p["z"] - z0, p["x"] - x0
                plat[max(0, a - 1):max(0, a + p["p"] + 1), max(0, b - 1):max(0, b + p["l"] + 1)] = True
        mouille = T["eau"][c] > h
        deja = np.zeros((H, W), bool) if z["quai"].shape != (H, W) else z["quai"] > 0
        pres = nd.distance_transform_edt(~voie) < 9                       # talus des rues : lissés avec les jardins
        m = (z["nappe"] | (lot > 0) | (pres & (occ != 9))) & ~voie & ~plat & ~mouille & ~deja & (occ != 5)
        if "fixe" in z.files:
            m &= ~z["fixe"]
        for k in d.get("canaux", ()):
            m &= ~(T["occupe"][c] == 7)
        tendre_nappe(h, n, m, np.where(mouille, T["eau"][c] + .6, -999))
    # grande étendue de gravier (ou cour de béton) sur un talus : herbe et terre à la place ; le gravier reste sur les allées, étroites, et sur le plat
    # (seulement dans les parcelles des maisons, et loin de l'eau : le béton d'un quai ou d'un terrain militaire ne change jamais)
    chez = (lot > 0) & ~voie & ~bati & (nd.distance_transform_edt(~(T["eau"][c] > h)) > 6)
    dur_ = np.isin(sol, [SOL[q] for q in ("gravier", "beton", "pave_rond")]) & chez
    if dur_.any():
        y_, x_ = np.mgrid[-3:4, -3:4]
        vaste = nd.binary_dilation(nd.binary_opening(dur_, y_ ** 2 + x_ ** 2 <= 7), np.ones((3, 3)), 2) & dur_
        raide = np.hypot(*np.gradient(nd.gaussian_filter((h + n / 8.0).astype(np.float32), 1.5)))
        pend = nd.maximum_filter(raide, 3) > .30
        t = vaste & nd.binary_closing(np.pad(pend, 6), np.ones((3, 3)), iterations=3)[6:-6, 6:-6] & (sol == SOL["gravier"]) | vaste & pend & (nd.distance_transform_edt(~bati) >= 4)
        if t.any():
            b_ = nd.gaussian_filter(np.random.default_rng(graine_de(ident, "talus")).normal(size=(H, W)), 2.2)
            sol[t] = np.where(np.isin(mat[t], (5, 6, 7, 10)), 0,                    # désert et neige : le sol du pays revient, jamais une tache d'herbe verte
                              np.where(b_[t] > 1.05 * b_.std(), SOL["terre"], np.where(b_[t] < -.7 * b_.std(), SOL["herbe_haute"], SOL["pelouse"])))
        # allée de voiture en gravier qui grimpe : deux ornières de terre dans l'herbe, comme un vrai chemin de campagne
        gr = (sol == SOL["gravier"]) & chez & ~np.isin(mat, (5, 6, 7, 10))
        dedans_ = gr | voie | bati
        lab, k = nd.label(gr & nd.binary_opening(np.pad(dedans_, 4, constant_values=False), np.ones((4, 4)))[4:-4, 4:-4])
        if k:
            t = np.concatenate([[False], nd.mean((raide > .17).astype(np.float32), lab, np.arange(1, k + 1)) >= .35])[lab]      # l'allée entière, ou rien
            d_ = nd.distance_transform_cdt(np.pad(dedans_, 1, constant_values=False), "chessboard")[1:-1, 1:-1]
            sol[t] = np.where(d_[t] == 2, SOL["terre"], SOL["pelouse"])
    # le long d'une ruelle pavée, les devants de porte sont en pavés comme elle, jamais en dalles pâles
    d_rue, (jr, ir) = nd.distance_transform_edt(~voie, return_indices=True)
    ruelle = np.isin(mat[jr, ir], (42, 56)) & np.isin(occ[jr, ir], (1, 2))
    sol[(sol == SOL["dalles"]) & ruelle & (d_rue <= 7.5) & ~voie] = SOL["paves"]
    # sols
    for k, (nom, m, blocs, _) in enumerate(SOLS):
        t = (sol == k) & ~voie
        if k == 0 or not t.any():
            continue
        if m is not None:
            mat[t] = m
        if blocs:
            plein, couche = blocs
            if couche is None:
                up = t & (n >= 4)
                h[up] += 1
                n[t] = 0
            i = B.ID(plein)
            jj, ii = np.nonzero(t)
            P.pts.append(np.stack([ii + x0, h[jj, ii], jj + z0, np.full(len(ii), i)], 1))
            if couche:
                ids = np.array([0] + [B.ID("%s[niveau=%d]" % (couche, q)) for q in range(1, 9)])
                w = n[jj, ii] > 0
                P.pts.append(np.stack([ii[w] + x0, h[jj[w], ii[w]] + 1, jj[w] + z0, ids[n[jj[w], ii[w]]]], 1))
    DURS = [SOL[q] for q in ("dalles", "paves", "beton", "asphalte", "pave_rond", "pierre", "planches", "dalle_sable", "neuf")]
    dur = np.isin(sol, DURS)
    acc = (occ == 2) & (mat < 40)                                     # filet d'herbe que les routes laissent au bord du trottoir
    molle = voie & np.isin(mat, (46, 47, 48, 49, 50, 51, 52, 53))       # chemins de gravier, de terre, de neige, de sable : pas une surface dure, rien n'est dallé contre eux
    voie_dure = voie & ~molle
    A = (voie_dure & ~acc) | dur | bati
    f = np.zeros_like(A)                                              # bande d'herbe d'un à quatre blocs prise entre deux surfaces dures (trottoir, place, dallage, façade)
    for e in (np.ones((1, 5), bool), np.ones((5, 1), bool), np.eye(4, dtype=bool), np.eye(4, dtype=bool)[::-1]):
        f |= nd.binary_closing(np.pad(A, 4), e)[4:-4, 4:-4]
    penche = np.hypot(*np.gradient(nd.gaussian_filter((h + n / 8.0).astype(np.float32), 1.2))) >= .45      # jamais de dalles sur un talus
    f &= ~A & ~molle & ~penche & (clo == 0) & (nd.distance_transform_edt(~voie_dure) <= 4.5) & ~(T["eau"][c] > h) & (occ != 5)
    herbe = np.isin(sol, (0, SOL["pelouse"], SOL["herbe_haute"]))          # plates-bandes et pieds d'arbres restent en terre
    f &= herbe
    reste = ~(A | f) & (clo == 0) & (occ != 5) & ~(T["eau"][c] > h)       # un chemin de terre fait partie du reste : l'herbe qui le borde n'est pas enfermée
    lab, k = nd.label(reste)                                           # petit reste d'herbe enfermé entre des trottoirs, des dalles et des murs : dallé en entier
    if k:
        aire = np.bincount(lab.ravel(), minlength=k + 1)
        aire[0] = 10 ** 9
        f |= (aire[lab] < 48) & herbe & ~molle & ~penche & (nd.distance_transform_edt(~voie_dure) <= 9)
    mat[f & acc] = 43                                                 # le trottoir va jusqu'au dallage
    f &= ~voie
    if f.any():
        _, (jj, ii) = nd.distance_transform_edt(~dur, return_indices=True)
        code = sol[jj, ii][f]
        sol[f] = np.where(ruelle[f], SOL["paves"], np.where(np.isin(code, DURS) & (nd.distance_transform_edt(~dur)[f] <= 6), code, SOL["dalles"]))
        i8 = {k: (B.ID(SOLS[k][2][0]), np.array([0] + [B.ID("%s[niveau=%d]" % (SOLS[k][2][1], q)) for q in range(1, 9)]) if SOLS[k][2][1] else None) for k in np.unique(sol[f])}
        for j, i in np.argwhere(f):
            pl, co = i8[sol[j, i]]
            if co is None and n[j, i]:
                h[j, i] += n[j, i] >= 4
                n[j, i] = 0
            P.pts.append((i + x0, int(h[j, i]), j + z0, pl))
            if co is not None and n[j, i]:
                P.pts.append((i + x0, int(h[j, i]) + 1, j + z0, int(co[n[j, i]])))
    T["foret"][c][(lot > 0) | (sol > 0) | (clo > 0)] = 0
    # portes contre un mur de terre ou au-dessus d'un vide : cour et escalier
    P.x0, P.z0 = x0, z0
    cages, marches_, n_esc = desservir(P, poses, bati, voie, T["eau"][c])
    if n_esc:
        print("[%s] %d escaliers de cour" % (ident, n_esc))
    prises = np.zeros((H, W), bool)
    for x, z_ in cages:
        if 0 <= z_ - z0 < H and 0 <= x - x0 < W:
            prises[z_ - z0, x - x0] = True
    # clôtures
    t = (clo > 0) & ~voie & ~bati & ~prises
    up = t & (n >= 4)
    h[up] += 1
    n[t] = 0
    bas_ = t & np.isin(clo, [CLO[q] for q in ("muret", "muret_mousse", "muret_beton", "parapet")])
    murs = bas_ | t & np.isin(clo, [CLO[q] for q in ("mur_haut", "mur_brique", "mur_enduit", "mur_grille", "palissade", "pilier", "pilier_haut", "pilier_brique")])
    lab, k = nd.label(nd.binary_dilation(murs, np.ones((3, 3)), 2), np.ones((3, 3)))      # les deux bouts d'un muret coupé par une entrée vont ensemble
    pente = np.zeros(k + 1, bool)                                      # muret en pente ou en biais : blocs pleins et dessus lissé, sinon chaque marche et chaque décalage fait un créneau
    faite = None
    if k:
        l = np.arange(1, k + 1)
        g = np.where(murs, h, 0).astype(float)
        bas, haut_ = np.where(murs, h, 9999), np.where(murs, h, -9999)
        a_, b_ = np.pad(murs, 1), slice(1, -1)
        ew, ns = a_[1:-1, :-2] | a_[1:-1, 2:], a_[:-2, 1:-1] | a_[2:, 1:-1]
        nb, coins = nd.sum(bas_, lab, l), nd.sum(bas_ & ew & ns, lab, l)
        pente[1:] = (nd.maximum(haut_, lab, l) > nd.minimum(bas, lab, l)) | (coins > np.maximum(5, .16 * nb))
        pds = nd.gaussian_filter(murs.astype(float), 3.0)
        faite = np.where(murs, np.floor(nd.gaussian_filter(g, 3.0) / np.maximum(pds, 1e-6) + .5), 0).astype(int) + 1      # dessus du muret
    for j, i in np.argwhere(t):
        nom = CLOTURES[clo[j, i] - 1][0]
        y = int(h[j, i]) + 1
        if murs[j, i] and not bas_[j, i] and pente[lab[j, i]]:             # mur haut dans une pente : le chaperon file droit, le pied descend jusqu'au sol
            pile = pile_cloture(nom, hachage(i + x0, j + z0, 3))
            y_ = max(y - 1, min(y + 1, int(faite[j, i])))
            for q in range(y, y_):
                P.pts.append((i + x0, q, j + z0, B.ID(pile[0] if "slab" not in pile[0] else "stone_bricks")))
            for q, e in enumerate(pile):
                if y_ + q >= y:
                    P.pts.append((i + x0, y_ + q, j + z0, B.ID(e)))
            occ[j, i] = 7
            continue
        if murs[j, i] and pente[lab[j, i]]:
            for y_ in range(y, max(y, min(y + 1, int(faite[j, i]))) + 1):
                P.pts.append((i + x0, y_, j + z0, B.ID("stone_bricks" if nom != "muret_mousse" or hachage(i + x0, j + z0, 3) > .4 else "mossy_stone_bricks")))
            occ[j, i] = 7
            continue
        for q, e in enumerate(pile_cloture(nom, hachage(i + x0, j + z0, 3))):
            P.pts.append((i + x0, y + q, j + z0, B.ID(e)))
        occ[j, i] = 7
    # herbes et fleurs des pelouses
    libre = np.ones((H, W), bool)
    for e in d["objets"]:
        a, b = int(e[2]) - z0, int(e[1]) - x0
        if 0 <= a < H and 0 <= b < W:
            libre[max(0, a - 1):a + 2, max(0, b - 1):b + 2] = False
    libre &= ~prises
    t = ((sol == SOL["pelouse"]) | (sol == SOL["herbe_haute"])) & ~voie & ~bati & (clo == 0) & libre & (n <= 1)
    rg = np.random.default_rng(graine_de(ident, "herbes"))
    tache = nd.gaussian_filter(rg.normal(size=(H, W)), 3.0)
    tache /= tache.std()
    u = rg.random((H, W))
    haute = sol == SOL["herbe_haute"]
    dens = np.clip(0.10 + 0.09 * tache, 0.01, 0.32) + haute * 0.30
    fleurs = ["poppy", "dandelion", "oxeye_daisy", "azure_bluet", "cornflower"]
    for j, i in np.argwhere(t & (u < dens)):
        n[j, i] = 0
        y = int(h[j, i]) + 1
        v = u[j, i] / dens[j, i]
        if v < .80 or tache[j, i] < .2:
            P.pts.append((i + x0, y, j + z0, B.ID("grass" if v < .74 else "fern")))
        elif v < .90 and haute[j, i]:
            P.ligne(i + x0, j + z0, y, "tall_grass[half=lower]", "tall_grass[half=upper]")
        else:
            P.pts.append((i + x0, y, j + z0, B.ID(fleurs[int(hachage((i + x0) // 7, (j + z0) // 7, 5) * 5) % 5])))
    # objets : jamais deux dans la même case
    rate, feuilles, tenu = 0, [], set(cages)
    from volume import CONT, PROPS, cellule

    def emprise(t, x, z_, e):
        if t == "c" or t == "voiture" and e[3] in CONT:
            l = {(x + q[0], z_ + q[2]) for q in (cellule(k, e[4]) for k in CONT[e[3]]["cellules"])}
        elif t == "m":
            n_ = B.decouper(e[3] if ":" in e[3] else "heraliz_decors:" + e[3])[0]
            ta = (B.PREVUS.get(n_) or PROPS.get(n_) or {}).get("taille") or [1, 1, 1]
            l = {(x + q[0], z_ + q[2]) for q in (cellule((i_, 0, -k_), e[4]) for i_ in range(ta[0]) for k_ in range(ta[2]))}
        elif t in ("b", "arbre", "plaque"):
            l = {(x, z_)}
        elif t == "voiture":
            l = {(x + a_, z_ + b_) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)}
        else:
            l = set()
        return l

    def place_prise(t, x, z_, e):
        l = emprise(t, x, z_, e)
        if l & tenu:
            return True
        tenu.update(l)
        return False

    def ecart_sol(l, x, z_):
        """Trou ou socle que laisserait l'objet (en blocs) : le sol monte par huitièmes, l'objet se pose sur un bloc entier."""
        s_ = [float(T["h"][w + O, u + O]) + 1 + float(T["n"][w + O, u + O]) / 8 for u, w in l]
        s0 = float(T["h"][z_ + O, x + O]) + 1 + float(T["n"][z_ + O, x + O]) / 8
        return max(abs(q - math.floor(s0 + .375 + 1e-6)) for q in s_)

    import _anciens as ANC                                              # (ici, A est un tableau)
    devant = ANC.couloirs(poses, sys.modules[__name__]) if ANC.actif() else set()      # devant la porte d'un ancien bâtiment : rien n'y glisse

    def glisser(t, x, z_, e):
        """L'objet va au plus près (trois cases) là où le sol tombe juste, sur le même genre de sol : ni trou ni socle sous lui dans une rue en pente. Les groupes (tables, chaises) ne bougent pas."""
        nom = str(e[3])
        if t == "m" and any(q in nom for q in ("chaise", "table", "parasol", "transat", "but_football", "mat_stade", "panneau_publicitaire", "kiosque")) or t == "b" and not nom.startswith("u:lampadaire"):
            return x, z_
        l0 = emprise(t, x, z_, e)
        if not l0 or l0 & tenu or ecart_sol(l0, x, z_) <= .2:
            return x, z_
        a, b = z_ - z0, x - x0
        cle_ = (bool(voie[a, b]), int(T["occupe"][z_ + O, x + O]) in (1,), int(sol[a, b]), int(lot[a, b]))
        mieux = (ecart_sol(l0, x, z_) - .1, x, z_)
        for u, w in sorted(((u, w) for u in range(-3, 4) for w in range(-3, 4)), key=lambda q: q[0] ** 2 + q[1] ** 2)[1:]:
            X, Z = x + u, z_ + w
            l = {(q[0] + u, q[1] + w) for q in l0}
            if l & tenu or l & devant or not all(1 <= k_ - z0 < H - 1 and 1 <= i_ - x0 < W - 1 and not bati[k_ - z0, i_ - x0] and clo[k_ - z0, i_ - x0] == 0
                                   and (bool(voie[k_ - z0, i_ - x0]), int(T["occupe"][k_ + O, i_ + O]) in (1,), int(sol[k_ - z0, i_ - x0]), int(lot[k_ - z0, i_ - x0])) == cle_ for i_, k_ in l):
                continue
            c_ = ecart_sol(l, X, Z)
            if c_ <= .13:
                return X, Z
            if c_ < mieux[0]:
                mieux = (c_, X, Z)
        return mieux[1], mieux[2]
    for e in d["objets"]:
        t, x, z_ = e[0], int(e[1]), int(e[2])
        a, b = z_ - z0, x - x0
        rue_ok = isinstance(e[-1], dict) and e[-1].get("rue")
        if not (0 <= a < H and 0 <= b < W) or (voie[a, b] and not rue_ok) or (bati[a, b] and t != "arbre"):
            rate += 1
            continue
        try:
            if t in ("c", "m", "b"):
                x, z_ = glisser(t, x, z_, e)
                a, b = z_ - z0, x - x0
            if t != "voiture" and place_prise(t, x, z_, e):
                rate += 1
                continue
            if t == "arbre" and modele(e[3]):
                y = P.base(x, z_)
                l, nt = arbre3d(e[3], int(e[4]), x, z_)
                feuilles += [(x + a_, y + b_, z_ + c_, B.ID(s_)) for a_, b_, c_, s_ in l[nt:]]
                P.pts += [(x + a_, y + b_, z_ + c_, B.ID(s_)) for a_, b_, c_, s_ in l[:nt]]
                occ[a, b] = 7
            elif t == "arbre":
                F = formes().get(e[3])
                if not F:
                    rate += 1
                    continue
                F = F[min(int(e[4]), len(F) - 1)]
                y = P.base(x, z_)
                q = F[:, :4].astype(np.int64).copy()
                r = F[:, 4] == 3
                xx, zz = q[:, 0] + x, q[:, 2] + z_
                yy = q[:, 1] + y
                if r.any():                                             # racines à la hauteur de leur propre case
                    for k in np.flatnonzero(r):
                        yy[k] = int(T["h"][zz[k] + O, xx[k] + O]) + 1 + q[k, 1] - (T["n"][zz[k] + O, xx[k] + O] == 0) * 0
                        w = (zz[k] + O, xx[k] + O)
                        if T["occupe"][w] in (1, 2, 4, 5) or (0 <= zz[k] - z0 < H and 0 <= xx[k] - x0 < W and bati[zz[k] - z0, xx[k] - x0]):
                            yy[k] = -999
                k = yy > -900
                P.pts.append(np.stack([xx[k], yy[k], zz[k], q[k, 3]], 1))
                occ[a, b] = 7
            elif t == "c":
                y = P.base(x, z_)
                P.conteneur(x, y, z_, e[3], e[4])
            elif t == "m":
                P.meuble(x, P.base(x, z_), z_, e[3], e[4])
            elif t == "plaque":                                         # à plat dans la chaussée : là où le sol est un bloc entier
                for q in sorted(range(-9, 10), key=abs):
                    X, Z = (x + q, z_) if e[4] in ("east", "west") else (x, z_ + q)
                    if T["occupe"][Z + O, X + O] == 1 and T["n"][Z + O, X + O] <= 1:
                        T["n"][Z + O, X + O] = 0
                        P.meuble(X, int(T["h"][Z + O, X + O]) + 1, Z, e[3], e[4])
                        break
            elif t == "b":                                              # pile de blocs : "a|b|c", face facultative (%s)
                y = P.base(x, z_)
                P.ligne(x, z_, y, *[q.replace("%s", str(e[4]) if len(e) > 4 else "north") for q in e[3].split("|")])
            elif t == "passerelle":                                     # x, z = coin mini ; e[3], e[4] : largeur et profondeur ; e[5] : sens ; planches et garde-corps
                l, p, sens = int(e[3]), int(e[4]), e[5]
                y = max(int(T["h"][z_ + O, x + O]), int(T["h"][z_ + p - 1 + O, x + l - 1 + O]))
                for a in range(l):
                    for b in range(p):
                        P.pts.append((x + a, y, z_ + b, B.ID("spruce_planks")))
                        if (sens == "z" and a in (0, l - 1)) or (sens == "x" and b in (0, p - 1)):
                            P.pts.append((x + a, y + 1, z_ + b, B.ID("spruce_fence")))
                        else:
                            P.pts.append((x + a, y + 1, z_ + b, 1))
            elif t == "descente":                                       # escalier de pierre droit, depuis un quai ou une promenade, vers (dx, dz)
                dx, dz, larg, loin = float(e[3]), float(e[4]), int(e[5]), int(e[6])
                f = max(("south", "west", "north", "east"), key=lambda q: dict(south=dz, north=-dz, east=dx, west=-dx)[q])
                ux, uz = dict(south=(0, 1), north=(0, -1), east=(1, 0), west=(-1, 0))[f]
                reste = [q for q in e[7:] if not isinstance(q, dict)]    # murets de chaque côté, hauteur imposée du palier
                muret, haut = bool(reste and reste[0]), int(reste[1]) if len(reste) > 1 else None
                if haut is None:
                    haut = -99
                    for q in range(-3, 1):                               # hauteur du quai juste derrière
                        haut = max(haut, int(T["h"][z_ + uz * q + O, x + ux * q + O]))
                y, q = haut, 0
                while q < loin:
                    a, b_ = x + ux * q, z_ + uz * q
                    if q > 0 and int(T["h"][b_ + O, a + O]) >= y:
                        break
                    for w in range(larg):
                        X, Z = a + uz * (w - larg // 2), b_ + ux * (w - larg // 2)
                        if T["occupe"][Z + O, X + O] in (1, 2):
                            continue
                        P.pts.append((X, y, Z, B.ID("stone_brick_stairs[facing=%s,half=bottom]" % dict(south="north", north="south", east="west", west="east")[f] if q else "stone_bricks")))
                        for r in range(1, 4):
                            P.pts.append((X, y + r, Z, 1))
                        for r in range(int(T["h"][Z + O, X + O]), y):
                            P.pts.append((X, r, Z, B.ID("stone_bricks")))
                    if muret and q:
                        for w in (-1, larg):
                            X, Z = a + uz * (w - larg // 2), b_ + ux * (w - larg // 2)
                            if T["occupe"][Z + O, X + O] in (1, 2):
                                continue
                            for r in range(int(T["h"][Z + O, X + O]) - 1, y + 1):
                                P.pts.append((X, r, Z, B.ID("stone_bricks")))
                            P.pts.append((X, y + 1, Z, B.ID("stone_brick_slab[type=bottom]")))
                    y -= 1
                    q += 1
            elif t == "sol":                                            # bloc du sol lui-même
                P.pts.append((x, int(T["h"][z_ + O, x + O]), z_, B.ID(e[3])))
            elif t == "voiture":
                from volume import CONT, cellule
                cs = [cellule(k, e[4]) for k in CONT[e[3]]["cellules"]] if e[3] in CONT else [(0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)]
                xs, zs = [q[0] for q in cs], [q[2] for q in cs]
                if rue_ok:                                            # sur la chaussée : la place la plus proche où le sol tombe juste sur un bloc entier
                    ax, az = (1, 0) if e[4] in ("east", "west") else (0, 1)
                    mieux = None
                    for q in sorted(range(-18, 19), key=abs):
                        X, Z = x + ax * q, z_ + az * q
                        c2 = (slice(Z + min(zs) + O, Z + max(zs) + O + 1), slice(X + min(xs) + O, X + max(xs) + O + 1))
                        if not np.isin(T["occupe"][c2], (1, 2)).all() or (T["occupe"][Z + O, X + O] != 1):
                            continue
                        s2 = T["h"][c2] + 1 + T["n"][c2] / 8.0
                        m2 = float(np.median(s2))
                        co = abs(m2 - round(m2)) + float(s2.max() - s2.min()) * .5 + abs(q) * .008
                        if mieux is None or co < mieux[0]:
                            mieux = (co, X, Z, int(round(m2)))
                    if mieux is None or mieux[0] > .62:
                        rate += 1
                        continue
                    _, x, z_, y = mieux
                    if place_prise(t, x, z_, e):
                        rate += 1
                        continue
                    c2 = (slice(z_ + min(zs) + O, z_ + max(zs) + O + 1), slice(x + min(xs) + O, x + max(xs) + O + 1))
                    T["h"][c2], T["n"][c2] = y - 1, 0                  # la chaussée affleure sous la voiture
                else:
                    if place_prise(t, x, z_, e):
                        rate += 1
                        continue
                    P.aplanir(x + min(xs), z_ + min(zs), x + max(xs), z_ + max(zs))
                    y = P.base(x, z_)
                if e[3] in CONT:
                    P.conteneur(x, y, z_, e[3], e[4])
                else:
                    P.pts.append((x, y, z_, B.ID("%s[facing=%s]" % (e[3], e[4]))))
        except Exception as ex:  # noqa: BLE001
            print("[%s] %s : %s: %s" % (ident, e, type(ex).__name__, ex))
    # pignons aveugles : lierre, tags, échelle de secours
    par = {(p["nom"], p["x"], p["z"]): p for p in poses}
    for e in d.get("pignons", ()):
        p = par.get((e[0], e[1], e[2]))
        if p is not None:
            habiller_pignon(P, p, e[3], e[4], e[5])
    occ[((lot > 0) | (sol > 0)) & ((occ == 0) | (occ == 3))] = 7
    P.pts += marches_
    P.pts += soutenements(T, c, x0, z0, (lot > 0) | (z["nappe"] if "nappe" in z.files else False) | voie, bati)
    if feuilles:                                                      # le feuillage d'abord : tout le reste passe devant
        P.pts.insert(0, np.array(feuilles, np.int64))
    out = [np.asarray(q, np.int64).reshape(-1, 4) if isinstance(q, np.ndarray) else np.array([q], np.int64) for q in P.pts]
    pts = np.concatenate(out) if out else np.zeros((0, 4), np.int64)
    import _ouest as W
    pts, _ = W.marches(T, pts)                                         # un sol dur qui saute d'un bloc devient une vraie marche
    return pts, P.loot
