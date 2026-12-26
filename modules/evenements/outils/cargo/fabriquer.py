"""Fabrique le dessin du cargo pour le jeu (assets/heraliz_evenements/cargo/) : images compressées pour la carte graphique, éclairage calculé, sommets.
  python fabriquer.py <photos> <objets cuits> <dossier de travail> <sortie> [images|lumiere|tout] [aperçus…]
Étapes gardées dans le dossier de travail : images.npz (carreaux dessinés et objets cuits, rangés), navire.npz (faces et éclairage)."""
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
PORTEE = {"dehors": (0, 1e9), "details": (0, 130), "volets": (62, 1e9), "n1": (0, 62), "n2": (0, 62), "n3": (0, 62), "passerelle": (0, 70)}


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


def images(photos, objets, travail):
    with mp.Pool(3) as p:
        tous = [t for L in p.map(_dessiner, [(f.__name__, photos, travail) for f in matieres.TOUS], 1) for t in L]
    G, V, O = assembler.Planche(4096), assembler.Planche(2048), {}
    for n, c, m, l, h in tous:
        if n not in REMPLACES and n != "ecume":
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
    return dict(P=P[q], N=N[q], UV=UV[q], C=np.clip(C[q], 0, 1.35), G=G[q], M=M[q], Z=Z[q], zones=F.zones, voile=voile[q])


def eclairer(F, T, J, couleur):
    noms = F.noms
    alb = assembler.clartes(T, couleur, [n if J[n][0] == "dehors" else noms[0] for n in noms], J)
    aire = np.linalg.norm(np.cross(T["P"][:, 2] - T["P"][:, 0], T["P"][:, 3] - T["P"][:, 1]), axis=1) / 2
    dehors = T["Z"] == F.zones.index("dehors")
    troue = np.isin(T["M"], [F.idx[n] for n in ("caillebotis", "filet_d") if n in F.idx])
    bouche = (T["G"] == OPAQUE) & ~troue
    dens = np.where(dehors, np.where(aire > .5, 2.5, 3.0), np.where(aire > .5, 6.0, 6.0))
    L = []
    for l in F.lampes:
        x, y, z, portee = l[:4]
        chaud = .75 if len(l) > 5 and l[5] is not None else .30
        L.append((x, y, z, portee * .95, .10, 1.15 + portee * .52, chaud))
    t = time.time()
    im, LU, n = lumiere.eclairer(T["P"], T["N"], L, bouche, alb, dens, rayons=64)
    print("éclairage : %d points, image %s, %.0f s" % (n, im.shape, time.time() - t))
    T["LU"] = LU
    return lumiere.coder(im)


def parties(T):
    """Rangement : dehors (grandes faces), détails, intérieurs, par genre."""
    aire = np.linalg.norm(np.cross(T["P"][:, 2] - T["P"][:, 0], T["P"][:, 3] - T["P"][:, 1]), axis=1) / 2
    noms = np.array(T["zones"], object)[T["Z"]]
    petit = (noms == "dehors") & (aire < .30)
    noms[petit] = "details"
    R = []
    for n in sorted(set(noms), key=lambda n: (n != "dehors", n)):
        for g in (OPAQUE, LUMIERE, DECALQUE, VERRE):
            k = np.where((noms == n) & (T["G"] == g))[0]
            if len(k):
                R.append((n, g, k))
    return R


def ecrire_navire(T, sortie):
    R = parties(T)
    b = [struct.pack("<II", 0x314E5A48, len(R))]
    d = np.dtype([("p", "<f4", 3), ("c", "u1", 4), ("uv", "<f4", 2), ("l", "<i2", 2), ("n", "i1", 3), ("_", "u1")])
    assert d.itemsize == 32
    for n, g, k in R:
        P = T["P"][k].reshape(-1, 3)
        v = np.zeros(len(P), d)
        v["p"], v["uv"] = P, T["UV"][k].reshape(-1, 2)
        v["c"][:, :3], v["c"][:, 3] = np.repeat(np.clip(T["C"][k] / 1.35 * 255 + .5, 0, 255), 4, 0), 255
        v["l"] = np.round(T["LU"][k].reshape(-1, 2) * 2)
        v["n"] = np.round(np.clip(T["N"][k].reshape(-1, 3), -1, 1) * 127)
        a, z = PORTEE.get(n, (0, 36))
        b.append(bytes([len(n)]) + n.encode() + bytes([g]) + struct.pack("<8fI", a, z, *P.min(0), *P.max(0), len(P)) + v.tobytes())
    b = b"".join(b)
    (sortie / "navire.bin").write_bytes(gzip.compress(b, 9, mtime=0))
    print("%d faces, %d morceaux, %.1f Mo à la carte graphique" % (len(T["P"]), len(R), len(b) / 1e6))
    return len(b)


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


def matiere_jeu(r):
    """Rugosité, relief y, métal, relief x (le relief x dans la transparence, mieux gardée) ; moitié moins fine que la couleur."""
    h, l = r.shape[0] // 2 * 2, r.shape[1] // 2 * 2
    q = (r[0:h:2, 0:l:2] + r[1:h:2, 0:l:2] + r[0:h:2, 1:l:2] + r[1:h:2, 1:l:2]) / 4
    return np.stack([q[..., 2], q[..., 1], q[..., 3], q[..., 0]], -1)


def main():
    photos, objets, travail, sortie = [Path(a) for a in sys.argv[1:5]]
    quoi = sys.argv[5] if len(sys.argv) > 5 else "tout"
    travail.mkdir(parents=True, exist_ok=True)
    sortie.mkdir(parents=True, exist_ok=True)
    if quoi in ("images", "tout"):
        images(photos, objets, travail)
        J, c, r, c2, _, _ = pickle.load(open(travail / "images.pkl", "rb"))
        n = ecrire_image(c, sortie / "couleur.bin", 1, 5) + ecrire_image(matiere_jeu(r), sortie / "matiere.bin", 2, 4) + ecrire_image(c2, sortie / "voile.bin", 2, 4)
        print("images : %.1f Mo" % (n / 1e6))
    if quoi in ("lumiere", "tout"):
        J, c, r, c2, r2, O = pickle.load(open(travail / "images.pkl", "rb"))
        F = construire(J, O)
        T = tableaux(F, J)
        lum = eclairer(F, T, J, c)
        n = ecrire_navire(T, sortie) + ecrire_image(lum.astype(np.float32) / 255, sortie / "eclairage.bin", 0, 1)
        print("navire et éclairage : %.1f Mo" % (n / 1e6))
        pickle.dump((T, lum), open(travail / "navire.pkl", "wb"), 4)


if __name__ == "__main__":
    main()
