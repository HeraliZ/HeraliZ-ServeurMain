"""Outil d'urbanisme : à partir de rues en courbes douces, pose les bâtiments face à leur rue, découpe les parcelles, dessine jardins, clôtures,
cours, parkings et mobilier de rue. Chaque ville est un fichier villes/<zone>.py :

  python villes/<zone>.py            recalcule le plan et l'écrit (villes/_<zone>.json et .npz), puis l'image planches/villes/<zone>_plan.jpg
  import (par l'assembleur)          relit seulement VOIES, POSES et amenager(T, poses)

Repères : x vers l'est, z vers le sud ; quarts de tour : 0 façade au sud, 1 à l'ouest, 2 au nord, 3 à l'est."""
import json
import math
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

    # -------------------------------------------------------------------------------------------- rues
    def porte(s, route, i=0):
        """Point d'arrivée de la route générale à la porte de la ville, et direction vers la ville : (x, z), (dx, dz)."""
        l = [p for p in s.reseau.get("portes", []) if p["zone"] == s.id and p["route"] == route]
        if not l:
            return None
        p = l[min(i, len(l) - 1)]
        a = math.radians(p["cap"])
        return (p["x"], p["z"]), (math.cos(a), math.sin(a))

    def rue(s, nom, classe, pts, R=None, onde=None):
        from courbes import courbe, reechantillonner, tangentes
        P = []
        for p in pts:
            if isinstance(p, tuple) and isinstance(p[0], str):        # ("autre rue", x, z) : point de l'axe de l'autre rue
                o = s.rues[p[0]]
                P.append(tuple(o.P[int(o.pres(p[1], p[2]) * 2)]))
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
        return r

    def place(s, nom, poly, mat="pave", y=None):
        s.places.append(dict(nom=nom, poly=[[float(a), float(b)] for a, b in poly], mat=mat, y=y))

    def masque(s, poly):
        from PIL import Image, ImageDraw
        im = Image.new("L", (s.W, s.H))
        ImageDraw.Draw(im).polygon([(float(x - s.x0), float(z - s.z0)) for x, z in poly], fill=1)
        return np.asarray(im).astype(bool)

    def interdire(s, poly):
        s.defense |= s.masque(poly)

    def tracer(s, bavard=True):
        """Calcule l'emprise exacte des voies avec l'outil de l'équipe des routes (coins arrondis, trottoirs, talus)."""
        import voirie as VO
        import warnings
        v = VO.Voirie(s.h0, s.x0, s.z0, s.yeau, None, None)
        for q in s.reseau.get("routes", []):                          # routes générales qui passent par là
            P = np.asarray(q["points"], float)
            m = (P[:, 0] > s.x0 - 20) & (P[:, 0] < s.x0 + s.W + 20) & (P[:, 1] > s.z0 - 20) & (P[:, 1] < s.z0 + s.H + 20)
            i = np.flatnonzero(m)
            if len(i) < 12:
                continue
            for g in np.split(i, np.flatnonzero(np.diff(i) > 1) + 1):
                if len(g) > 11:
                    from courbes import reechantillonner
                    v.route(q["nom"], q["classe"] if q["classe"] in VO.GENRES else "chemin", axe=reechantillonner(P[g], 0.5))
        for r in s.rues.values():
            v.route(r.nom, r.classe, axe=r.P)
        for p in s.places:
            v.place(p["poly"], p["mat"], p["y"])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            v.calculer()
        s.vo = v
        s.zv = v.zone.astype(np.uint8)
        s.sol = v.sol.astype(np.float32)
        s.top = np.where(v.zone > 0, v.top, v.sol).astype(np.float32)
        s.D = nd.distance_transform_edt(s.zv == 0).astype(np.float32)
        s.noneau = nd.distance_transform_edt(~s.eau).astype(np.float32)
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
        opts = {k: v for k, v in o.items() if k in ("y", "degats", "chevauche", "route") or k.startswith("o_")}
        opts = {k[2:] if k.startswith("o_") else k: v for k, v in opts.items()}
        x, z = int(x), int(z)
        if graine is None:
            graine = s.choisir_graine(nom, x, z)
        f = fiche(nom, graine, q, {k: v for k, v in opts.items() if k not in ("chevauche", "route")})
        if verifier:
            r = s.rect_ok(x, z, f.l, f.p, ecart, retrait, 99)
            if r:
                s.avis.append("%s en (%d, %d) : %s" % (nom, x, z, r))
        n = len(s.b)
        i, j = x - s.x0, z - s.z0
        s.pris[max(0, j):j + f.p, max(0, i):i + f.l] = n + 1
        d = dict(n=n, nom=nom, graine=graine, x=x, z=z, q=q % 4, l=f.l, p=f.p, h=f.h, style=style, opts=opts, genre=f.genre, sig=signature(nom, graine), o={k: v for k, v in o.items() if k not in opts})
        s.b.append(d)
        return d

    def choisir_graine(s, nom, x, z, n=6):
        """Variante dont le toit et le mur diffèrent des voisines."""
        import random
        a = random.Random(graine_de(s.id, nom, x, z))
        l = list(range(n))
        a.shuffle(l)
        v = [b for b in s.b if abs(b["x"] - x) + abs(b["z"] - z) < 75]
        def note(g):  # noqa: E306
            t, m = signature(nom, g)
            return sum((t == b["sig"][0]) * 1.0 + (m == b["sig"][1]) * 1.4 + (nom == b["nom"] and g == b["graine"]) * 5 for b in v)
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
        for b in s.b:
            if b["nom"] == nom:
                d = math.hypot(b["x"] - x, b["z"] - z)
                if d < loin:
                    t += 3 + 14 * (1 - d / loin)
        return t

    def sur(s, nom, rue, d, cote, retrait=3, ecart=3, **o):
        """Pose un bâtiment face à une rue, centré à l'abscisse d (nombre, ou (x, z) : point le plus proche), du côté « g » ou « d »."""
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
        c = s.glisser(f.l, f.p, q, lat, P[0], P[1], retrait, 90)
        if c is None:
            s.avis.append("%s : pas de place sur %s à %.0f" % (nom, rue, d))
            return None
        return s.poser(nom, c[0], c[1], q, ecart=0, **o)

    def remplir(s, rue, cote, d0, d1, noms, style="pavillon", ecart=(6, 9), retrait=(2, 4), dmax=4.5, loin=120, limite=99, bord=4, tol=7.5, degats=0.22, graine=0, **o):
        """Remplit un côté de rue de d0 à d1 (négatif : depuis la fin). noms : liste de bâtiments ; `ecart` entre voisins, `retrait` du trottoir."""
        import random
        r = s.rues[rue]
        al = random.Random(graine_de(s.id, rue, cote, d0, graine))
        d1 = r.L + d1 if d1 <= 0 else min(d1, r.L)
        d = float(d0)
        poses, av = [], None
        R = registre()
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
        return poses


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


Ville.image = image_plan
SOLS, CLOTURES = [], []
