"""Fabrique le dessin du cargo pour le jeu (assets/heraliz_evenements/cargo/) : images compressées pour la carte graphique, éclairage calculé, sommets.
  python fabriquer.py <photos> <objets cuits> <dossier de travail> <sortie> [images|lumiere|paquets|tout]
Étapes gardées dans le dossier de travail : images.pkl (carreaux dessinés et objets cuits, rangés), navire.pkl (faces et éclairage).
Ensuite : grille.py (le corps solide), puis vues.py (ce qu'on voit de chaque endroit du bord)."""
import gzip
import hashlib
import inspect
import json
import multiprocessing as mp
import pickle
import struct
import sys
import time
from pathlib import Path

import numba as nb
import numpy as np

import assembler
import lumiere
import matieres
import plan
from forme import DECALQUE, LUMIERE, OPAQUE, VERRE, Forme

OBJETS = ("lit", "bureau", "chaise", "casier", "porte", "hublot", "applique", "tuyaux", "sac", "bottes", "lampe_bureau", "livres3d", "tasse", "console", "console2", "barre", "transmetteur", "siege",
          "baie", "table_cartes", "extincteur", "gilet", "neon")
# carreaux cuits (une face) : nom dans le plan, objet, largeur et hauteur en blocs
CUITS = (("mur", "mur", 2, 3.1), ("lino", "sol", 2, 2), ("lino_marine", "sol_marine", 2, 2), ("plafond", "plafond", 2, 2), ("lambris", "lambris", 2, 1.05))
REMPLACES = {"mur_0", "mur_1", "lino", "plafond"}
VOILE = ("coulure_", "nom", "tirants", "flaque_", "verre")            # transparences : une petite image à part
# distance où une partie se dessine (blocs, de l'oeil à sa boîte) : au moins, au plus
LOIN, DETAILS = 120, 64                                                # au-delà de LOIN : la version simple, seule
# un intérieur se dessine quand l'oeil est dedans ou à moins de tant de blocs ; au-delà, ses ouvertures sont bouchées
DEDANS = {"cale1": 9, "cale2": 9, "passerelle": 7}
TROUE = 4                                                              # genre des images trouées, à côté de ceux de forme.py
# finesse des images : 1 = 128 points par bloc ; ce qu'on voit de près garde tout
FINESSE = {"ocre": .7, "noir": .5, "gris": .7, "rouille": .5, "rouille_d": .5, "carrelage": .7, "bache": .7, "carene_": .5, "cont_sol": .7, "cont_dedans": .7, "canot": .5, "bois": .7, "bois_clair": .6,
           "uni": .5, "uni_d": .7, "cale_sol": .8, "strie": .8, "moteur": .8, "inox": .7, "skai": .6, "gris_d": .7, "noir_d": .5, "coque_": .8, "blanc_": .85}


def _dessiner(a):
    """Une famille de carreaux, gardée d'une fois sur l'autre tant que son dessin ne change pas."""
    nom, photos, travail = a
    f = next(g for g in matieres.TOUS if g.__name__ == nom)
    source = Path(matieres.__file__).read_text(encoding="utf-8")
    commun = source[:source.index("# ====================================================================== les carreaux")]
    cle = hashlib.sha1((commun + inspect.getsource(f) + str(sorted((k, str(v)) for k, v in vars(matieres).items() if k.isupper() and k not in ("PHOTOS", "SORTIE", "TOUS")))).encode()).hexdigest()
    g = travail / ("carreaux_%s.pkl" % nom)
    if g.exists():
        q = pickle.load(open(g, "rb"))
        if q[0] == cle:
            return q[1]
    matieres.PHOTOS = Path(photos)
    A, t = matieres.Atlas(), time.time()
    f(A)
    pickle.dump((cle, A.L), open(g, "wb"), 4)
    print(nom, round(time.time() - t, 1), "s", flush=True)
    return A.L


def reduire(a, f):
    """Image moins fine (chaque canal à part)."""
    from PIL import Image
    t = max(8, round(a.shape[1] * f)), max(8, round(a.shape[0] * f))
    return np.stack([np.asarray(Image.fromarray(a[..., k], "F").resize(t, Image.BOX)) for k in range(a.shape[2])], 2)


def images(photos, objets, travail):
    with mp.Pool(3) as p:
        tous = [t for L in p.map(_dessiner, [(f.__name__, photos, travail) for f in matieres.TOUS], 1) for t in L]
    G, V, O = assembler.Planche(4096), assembler.Planche(2048), {}
    for n, c, m, l, h in tous:
        if n not in REMPLACES and n != "ecume":
            f = FINESSE.get(n) or next((v for k, v in FINESSE.items() if k.endswith("_") and n.startswith(k)), 1)
            if f != 1:
                c, m = [reduire(q, f) for q in (c, m)]
            (V if n.startswith(VOILE) else G).mettre(n, c, m, l, h)
        if n == "ecume":
            np.save(travail / "ecume.npy", c)
    for n in OBJETS:
        if (Path(objets) / (n + ".npz")).exists():
            O[n] = G.objet(objets, n)
        else:
            print("objet absent :", n)
    for n, o, l, h in CUITS:
        _, c, r = assembler.charger(objets, o)
        u = O.get("_", None) or assembler.charger(objets, o)[0]["U"][0]
        x0, y0, x1, y1 = [round(v) for v in (*u.min(0), *u.max(0))]
        G.mettre(n, c, r, l, h, coupe=(x0, y0, x1 - x0, y1 - y0))
    J, c, r = G.ranger("dehors")
    J2, c2, r2 = V.ranger("voile")
    J.update(J2)
    pickle.dump((J, c, r, c2, r2, O), open(travail / "images.pkl", "wb"), 4)
    (travail / "carreaux.json").write_text(json.dumps({**J, "*dedans": J["*dehors"]}), encoding="utf-8")
    print("image %s, voile %s" % (c.shape, c2.shape))


# ====================================================================== faces
def construire(J, O):
    F = Forme({**J, "*dedans": J["*dehors"]})
    F.O = O
    plan.construire(F)
    return F


def tableaux(F, J):
    P, N, AB = np.array(F.P, np.float32), np.array(F.N, np.float32), np.array(F.AB, np.float32)
    M, C, Z, G = np.array(F.M), np.array(F.C, np.float32), np.array(F.Z), np.array(F.G)
    t = np.array([J[n][1:5] for n in F.noms], np.float32)[M]
    W = np.array([J["*" + J[n][0]] for n in F.noms], np.float32)[M]
    UV = np.stack([(t[:, None, 0] + AB[..., 0] * t[:, None, 2]) / W[:, None, 0], (t[:, None, 1] + AB[..., 1] * t[:, None, 3]) / W[:, None, 1]], -1)
    s = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
    q = np.linalg.norm(s, axis=1) > 1e-7
    faux = q & ((s * N.mean(1)).sum(1) < -1e-7)
    for a in (P, N, UV):
        a[faux] = a[faux][:, ::-1]
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    # ce qui est dans l'image « voile » se dessine en transparence, quel que soit son genre d'origine
    voile = np.array([J[n][0] == "voile" for n in F.noms])[M]
    G[voile & (G == OPAQUE)] = DECALQUE
    return dict(P=P[q], N=N[q], UV=UV[q], C=np.clip(C[q], 0, 1.35), G=G[q], M=M[q], Z=Z[q], zones=F.zones, images=list(F.noms), voile=voile[q])


def lampes(F):
    """Lampes du bord : (x, y, z, portée, taille, force, chaleur) ; les grands volumes en ont besoin de plus."""
    L = []
    for l in F.lampes:
        x, y, z, portee = l[:4]
        chaude = len(l) > 6 and l[6] < .6
        f = 1.0
        if y < 7 and -41.6 < x < -20.7 and abs(z) < 7:
            f = 2.6 if y < 5.4 else 1.25                              # machines ; niveau 1
        elif y < 7 and -20.7 < x < 36:
            f = 2.0                                                   # cales
        elif y > 19 and x < -24:
            f = 2.4                                                   # passerelle
        elif chaude:
            f = 1.35
        L.append((x, y, z, portee * (1.15 if f > 1.5 else 1), .10, (1.15 + portee * .52) * f, .62 if chaude else .24))
    return L


def eclairer(F, T, J, couleur):
    """Éclairage des trois ensembles à part : le navire, sa version de loin (les deux occupent la même place)."""
    noms = F.noms
    alb = assembler.clartes(T, couleur, [n if J[n][0] == "dehors" else noms[0] for n in noms], J)
    aire = np.linalg.norm(np.cross(T["P"][:, 2] - T["P"][:, 0], T["P"][:, 3] - T["P"][:, 1]), axis=1) / 2
    zones = np.array(T["zones"], object)[T["Z"]]
    loin = zones == "loin"
    volets = np.array([str(z).startswith("volets") for z in zones])
    dehors = (zones == "dehors") | volets
    troue = np.isin(T["M"], [F.idx[n] for n in ("caillebotis", "filet_d", "lisse", "echelle", "echelle_corde", "treillis", "volant", "bouee", "chaine", "sangle", "hublot", "baie", "neon", "applique") if n in F.idx])
    bouche = (T["G"] == OPAQUE) & ~troue & ~volets
    dens = np.where(dehors, 2.0, np.where(aire > .5, 4.5, 5.0))
    LU, ims, y = np.zeros((len(aire), 4, 2), np.float32), [], 0
    t = time.time()
    for k, d, r in ((~loin, dens, 72), (loin, np.full(len(aire), .8), 48)):
        if k.any():
            im, u, n = lumiere.eclairer(T["P"][k], T["N"][k], lampes(F) if k is not loin else [], bouche[k], alb[k], d[k], rayons=r)
            LU[k] = u + (0, y)
            ims.append(im)
            y += im.shape[0]
            print("éclairage : %d points, %.0f s" % (n, time.time() - t), flush=True)
    ims = lumiere.coder(np.concatenate(ims))
    LU[T["G"] == LUMIERE] = 2, len(ims) + 2                            # ce qui éclaire : toujours en pleine lumière
    T["LU"] = LU
    return np.concatenate([ims, np.full((4, *ims.shape[1:]), (255, 255, 255, 0), np.uint8)])


# coque, ponts et murs : jamais rangés avec les détails, même en petits morceaux (sinon des trous à plus de 64 blocs)
STRUCTURE = ("coque", "carene", "filet", "pont", "blanc", "cont", "verre", "fenetre")


def trouees(T, couleur):
    """Faces dont l'image a des points vides (grilles, échelles, objets détourés) : dessinées à part, après tout ce qui est plein."""
    h, l = couleur.shape[:2]
    S = np.zeros((h + 1, l + 1), np.int64)
    S[1:, 1:] = (couleur[..., 3] < .5).cumsum(0).cumsum(1)
    a, b = T["UV"].min(1) * (l, h) + .75, T["UV"].max(1) * (l, h) - .75
    m = (a + b) / 2
    x0, y0 = np.floor(np.minimum(a, m)).astype(int).clip(0).T
    x1, y1 = np.ceil(np.maximum(b, m)).astype(int).T
    x1, y1 = np.maximum(x1, x0 + 1).clip(None, l), np.maximum(y1, y0 + 1).clip(None, h)
    return (S[y1, x1] - S[y0, x1] - S[y1, x0] + S[y0, x0] > 0) & ~T["voile"]


def blocs(P, k, n=24):
    """Faces k coupées en petits paquets de voisines (n au plus)."""
    if len(k) <= n:
        return [k]
    c = P[k].mean(1)
    a = np.argmax(c.max(0) - c.min(0))
    o = k[np.argsort(c[:, a], kind="stable")]
    m = len(o) // 2
    return blocs(P, o[:m], n) + blocs(P, o[m:], n)


def parties(T, couleur):
    """Rangement en morceaux : (partie, genre, faces, distance au moins, au plus, boîte qui sert à la distance)."""
    aire = np.linalg.norm(np.cross(T["P"][:, 2] - T["P"][:, 0], T["P"][:, 3] - T["P"][:, 1]), axis=1) / 2
    noms = np.array(T["zones"], object)[T["Z"]]
    menu = (aire < .45) & ~np.array([str(n).split("_")[0] in STRUCTURE for n in T["images"]])[T["M"]]
    noms[(noms == "dehors") & menu] = "details"
    troue = trouees(T, couleur)
    genre = np.select([T["G"] == DECALQUE, T["G"] == VERRE, troue], [DECALQUE, VERRE, TROUE], OPAQUE)
    R = []
    for n in sorted(set(noms), key=lambda n: (not n.startswith("dehors"), n)):
        q = T["P"][noms == (n[7:] if n.startswith("volets_") else n)].reshape(-1, 3)
        d = q.min(0), q.max(0)
        # « loin » ou tout le reste, jamais les deux ; le reste se borne ici
        p = (LOIN, 1e9) if n == "loin" else (0, 1e9) if n == "dehors" else (0, DETAILS) if n == "details" else (DEDANS.get(n[7:], 4), 1e9) if n.startswith("volets") else (0, DEDANS.get(n, 4))
        for g in (OPAQUE, TROUE, DECALQUE, VERRE):
            k = np.where((noms == n) & (genre == g))[0]
            if len(k):
                R.append((n, g, k, *p, d))
    return R


def ecrire_navire(T, couleur, sortie):
    """« HZN2 » : les parties (nom, distances, boîte), les paquets (partie, genre, première face, nombre, boîte), puis quatre sommets de 32 octets par face, rangés comme ceux des blocs du jeu."""
    R = parties(T, couleur)
    noms = list(dict.fromkeys(q[0] for q in R))
    B, ordre = [], []
    for n, g, k, a, z, boite in R:
        for q in blocs(T["P"], k):
            p = T["P"][q].reshape(-1, 3)
            B.append(struct.pack("<BBHI6f", noms.index(n), g, len(q), len(ordre), *p.min(0), *p.max(0)))
            ordre.extend(q)
    k = np.array(ordre)
    d = np.dtype([("p", "<f4", 3), ("c", "u1", 4), ("uv", "<f4", 2), ("l", "<i2", 2), ("n", "i1", 3), ("_", "u1")])
    assert d.itemsize == 32
    v = np.zeros(len(k) * 4, d)
    v["p"], v["uv"] = T["P"][k].reshape(-1, 3), T["UV"][k].reshape(-1, 2)
    v["c"][:, :3], v["c"][:, 3] = np.repeat(np.clip(T["C"][k] / 1.35 * 255 + .5, 0, 255), 4, 0), 255
    v["l"] = np.round(T["LU"][k].reshape(-1, 2) * 2)
    v["n"] = np.round(np.clip(T["N"][k].reshape(-1, 3), -1, 1) * 127)
    b = [struct.pack("<4I", 0x324E5A48, len(noms), len(B), len(k))]
    for n in noms:
        a, z, boite = next(q[3:] for q in R if q[0] == n)
        b.append(bytes([len(n)]) + n.encode() + struct.pack("<8f", a, z, *boite[0], *boite[1]))
    b = b"".join(b + B) + v.tobytes()
    (sortie / "navire.bin").write_bytes(gzip.compress(b, 9, mtime=0))
    compte, genres = {}, {}
    for n, g, q, *_ in R:
        compte[n] = compte.get(n, 0) + len(q)
        genres[g] = genres.get(g, 0) + len(q)
    print("%d faces en %d paquets, %.1f Mo à la carte graphique ; pleines %d, trouées %d, inscriptions %d, vitres %d" % (len(k), len(B), v.nbytes / 1e6, *[genres.get(g, 0) for g in (OPAQUE, TROUE, DECALQUE, VERRE)]))
    print("faces par partie :", ", ".join("%s %d" % q for q in compte.items()))
    print("dehors %d (dont détails %d) ; de loin %d ; intérieurs %d" % (compte["dehors"] + compte["details"], compte["details"], compte.get("loin", 0), sum(v for n, v in compte.items() if n[:3] not in ("deh", "det", "loi", "vol"))))
    return v.nbytes


# ====================================================================== images compressées (DXT)
@nb.njit(cache=True, fastmath=True)
def _bc1(q, a, troue, out, o):
    """Un bloc 4 × 4 : q (16, 3) couleurs 0..255, a (16) pleins ; axe principal, bornes, puis une correction par moindres carrés."""
    m = np.zeros(3)
    n = 0
    for i in range(16):
        if a[i]:
            for k in range(3):
                m[k] += q[i, k]
            n += 1
    trous = troue and n < 16
    if n == 0:
        out[o:o + 4] = 0
        out[o + 4:o + 8] = 255
        return
    m /= n
    c = np.zeros((3, 3))
    for i in range(16):
        if a[i]:
            for k in range(3):
                for l in range(3):
                    c[k, l] += (q[i, k] - m[k]) * (q[i, l] - m[l])
    v = np.array([1.0, 1.0, 1.0])
    for _ in range(6):
        w = np.zeros(3)
        for k in range(3):
            for l in range(3):
                w[k] += c[k, l] * v[l]
        s = math_max(w)
        if s < 1e-9:
            break
        v = w / s
    s = (v ** 2).sum()
    if s < 1e-9:
        v[:] = 0
    else:
        v /= s ** .5
    lo, hi = 1e9, -1e9
    for i in range(16):
        if a[i]:
            t = 0.0
            for k in range(3):
                t += (q[i, k] - m[k]) * v[k]
            lo, hi = min(lo, t), max(hi, t)
    e0, e1 = m + v * hi, m + v * lo
    ix = np.zeros(16, np.int64)
    c0 = c1 = 0
    for tour in range(3):
        c0, c1 = _565(e0), _565(e1)
        if trous:
            if c0 > c1:
                c0, c1 = c1, c0
        elif c0 < c1:
            c0, c1 = c1, c0
        p = np.zeros((4, 3))
        _rvb(c0, p[0])
        _rvb(c1, p[1])
        np_ = 3 if trous else 4
        if trous:
            p[2] = (p[0] + p[1]) / 2
        else:
            p[2], p[3] = (2 * p[0] + p[1]) / 3, (p[0] + 2 * p[1]) / 3
        aa = ab = bb = 0.0
        ax, bx = np.zeros(3), np.zeros(3)
        for i in range(16):
            if not a[i]:
                ix[i] = 3
                continue
            d, j = 1e18, 0
            for k in range(np_):
                e = (q[i, 0] - p[k, 0]) ** 2 * .9 + (q[i, 1] - p[k, 1]) ** 2 * 1.4 + (q[i, 2] - p[k, 2]) ** 2 * .7
                if e < d:
                    d, j = e, k
            ix[i] = j
            f = (1.0, 0.0, .5, 0.0)[j] if trous else (1.0, 0.0, 2 / 3, 1 / 3)[j]
            aa += f * f
            ab += f * (1 - f)
            bb += (1 - f) ** 2
            for k in range(3):
                ax[k] += f * q[i, k]
                bx[k] += (1 - f) * q[i, k]
        det = aa * bb - ab * ab
        if tour == 2 or abs(det) < 1e-6:
            break
        for k in range(3):
            e0[k], e1[k] = min(255, max(0, (ax[k] * bb - bx[k] * ab) / det)), min(255, max(0, (bx[k] * aa - ax[k] * ab) / det))
    out[o], out[o + 1], out[o + 2], out[o + 3] = c0 & 255, c0 >> 8, c1 & 255, c1 >> 8
    if c0 == c1 and not trous:
        ix[:] = 0
    for j in range(4):
        out[o + 4 + j] = ix[j * 4] | ix[j * 4 + 1] << 2 | ix[j * 4 + 2] << 4 | ix[j * 4 + 3] << 6


@nb.njit(cache=True)
def math_max(w):
    return max(abs(w[0]), abs(w[1]), abs(w[2]))


@nb.njit(cache=True)
def _565(e):
    r, g, b = [min(255.0, max(0.0, e[k])) for k in range(3)]
    return int(r / 255 * 31 + .5) << 11 | int(g / 255 * 63 + .5) << 5 | int(b / 255 * 31 + .5)


@nb.njit(cache=True)
def _rvb(c, p):
    p[0], p[1], p[2] = (c >> 11 & 31) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31


@nb.njit(cache=True)
def _bc4(a, out, o):
    lo, hi = 255.0, 0.0
    for i in range(16):
        lo, hi = min(lo, a[i]), max(hi, a[i])
    a0, a1 = int(hi + .5), int(lo + .5)
    out[o], out[o + 1] = a0, a1
    bits = 0
    if a0 > a1:
        for i in range(16):
            t = int(round((a0 - a[i]) * 7 / (a0 - a1)))
            t = min(7, max(0, t))
            j = 0 if t == 0 else 1 if t == 7 else t + 1
            bits |= j << 3 * i
    for k in range(6):
        out[o + 2 + k] = bits >> 8 * k & 255


@nb.njit(parallel=True, cache=True)
def _dxt(im, dxt5):
    h, w = im.shape[:2]
    bh, bw = (h + 3) // 4, (w + 3) // 4
    t = 16 if dxt5 else 8
    out = np.zeros(bh * bw * t, np.uint8)
    for y in nb.prange(bh):
        q, a, pl = np.zeros((16, 3)), np.zeros(16), np.ones(16, np.bool_)
        for x in range(bw):
            for j in range(4):
                for i in range(4):
                    p = im[min(h - 1, y * 4 + j), min(w - 1, x * 4 + i)]
                    k = j * 4 + i
                    q[k, 0], q[k, 1], q[k, 2], a[k] = p[0], p[1], p[2], p[3]
                    pl[k] = dxt5 or p[3] > 127
            o = (y * bw + x) * t
            if dxt5:
                _bc4(a, out, o)
                _bc1(q, pl, False, out, o + 8)
            else:
                _bc1(q, pl, True, out, o)
    return out


def ecrire_image(im, f, sorte, n):
    """im : (h, l, 4) en 0..1 ; n réductions."""
    b, a, octets = [], im, 0
    for k in range(n):
        q = np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
        b.append(q.tobytes() if sorte == 0 else _dxt(q.astype(np.float64), sorte == 2).tobytes())
        octets += len(b[-1])
        if k < n - 1:
            h, l = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
            # couleur moyenne des points pleins seulement : pas de liseré
            p = a[:h, :l, 3:] * (1 if sorte else 0) + 1e-3
            s = lambda x: x[0::2, 0::2] + x[1::2, 0::2] + x[0::2, 1::2] + x[1::2, 1::2]
            al = s(a[:h, :l, 3:]) / 4
            a = np.concatenate([s(a[:h, :l, :3] * p) / s(p) if sorte == 1 else s(a[:h, :l, :3]) / 4, np.where(al >= .5, 1, 0) if sorte == 1 else al], 2)
    f.write_bytes(gzip.compress(struct.pack("<5I", 0x31495A48, sorte, im.shape[1], im.shape[0], n) + b"".join(b), 9, mtime=0))
    print("%s : %d × %d, %.1f Mo à la carte graphique, %.1f Mo dans le jar" % (f.name, im.shape[1], im.shape[0], octets / 1e6, f.stat().st_size / 1e6), flush=True)
    return octets


def cuire_matiere(c, r):
    """Relief et brillance fondus dans la couleur : le jeu ne lit qu'une image de matière par point. Même calcul que l'ancien programme du navire, l'oeil face à la tôle.
    r : relief x, relief y, rugosité, métal."""
    x, y, brillant, metal = r[..., 0] * 2 - 1, r[..., 1] * 2 - 1, 1 - r[..., 2], r[..., 3]
    n = 1 / np.sqrt(1 + x * x + y * y)
    h = np.clip(2 * n * n * y * (.55 + .9 * brillant) + .42 - .12 * brillant, 0, 1)
    h = h * h * (3 - 2 * h)
    k = 1 - .55 * metal + metal * (.25 + 1.55 * h)
    s = .04 * h * (.55 + .85 * brillant) * (1 - metal)
    return np.concatenate([np.clip(c[..., :3] * k[..., None] + s[..., None], 0, 1), c[..., 3:]], 2).astype(np.float32)


def main():
    photos, objets, travail, sortie = [Path(a) for a in sys.argv[1:5]]
    quoi = sys.argv[5] if len(sys.argv) > 5 else "tout"
    travail.mkdir(parents=True, exist_ok=True)
    sortie.mkdir(parents=True, exist_ok=True)
    if quoi in ("images", "tout"):
        images(photos, objets, travail)
        J, c, r, c2, _, _ = pickle.load(open(travail / "images.pkl", "rb"))
        n = ecrire_image(cuire_matiere(c, r), sortie / "couleur.bin", 1, 5) + ecrire_image(c2, sortie / "voile.bin", 2, 4)
        print("images : %.1f Mo" % (n / 1e6))
    if quoi in ("lumiere", "tout"):
        J, c, r, c2, r2, O = pickle.load(open(travail / "images.pkl", "rb"))
        F = construire(J, O)
        T = tableaux(F, J)
        lum = eclairer(F, T, J, c)
        n = ecrire_navire(T, c, sortie) + ecrire_image(lum.astype(np.float32) / 255, sortie / "eclairage.bin", 0, 1)
        print("navire et éclairage : %.1f Mo" % (n / 1e6))
        pickle.dump((T, lum), open(travail / "navire.pkl", "wb"), 4)
    if quoi == "paquets":                                              # seulement le rangement des faces (distances, paquets) : ni image ni lumière refaites
        ecrire_navire(pickle.load(open(travail / "navire.pkl", "rb"))[0], pickle.load(open(travail / "images.pkl", "rb"))[1], sortie)


if __name__ == "__main__":
    main()
