"""Sous-bois : des bosquets de 3 à 5 fourrés entre les arbres, pour casser les longues lignes de tir en forêt (demande du propriétaire, 26/12 : « ça manque, les bosquets de feuilles entre les
arbres, qu'on se fasse pas tirer dessus à l'autre bout de la map dans une forêt »). Appelé par vegetation.disposer, une fois les arbres, rochers et buissons semés.

But, mesuré le 26/12 sur les vrais blocs (médiane 14 blocs, 9 lignes sur 10 à moins de 44 ; ancienne carte 18 et 63) : en forêt, un joueur debout se voit à moins de 25 blocs une fois sur deux, à moins de 45 neuf fois sur dix, presque jamais au-delà
de 70. Un bosquet est une ligne courbe et irrégulière, tournée au hasard ; plus rapprochés là où les arbres sont rares, rien dans les clairières. On court toujours : les fourrés n'arrêtent ni les
joueurs, ni les zombies, ni les balles, une fondation les efface, et deux bosquets laissent un passage. Même idée, plus légère, en haies : lisières côté champ et bords des rivières.
Jamais : ville, route, chemin, rail, bâtiment, jardin, scène, replat de construction, extraction, pente raide, ni contre un tronc. Densité : au plus 150 par hectare, la valeur mesurée dans le vrai
jeu par l'équipe des arbres (6 % du temps d'une image en forêt). ACTIF = False : rien."""
import json
import math
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage as nd

ACTIF = True
ICI = Path(__file__).resolve().parent
O = 2048
ECART = (8.4, 12.4)                                                 # entre deux bosquets : forêt claire (60 arbres par hectare), forêt serrée (260)
SEC = 21.0                                                          # entre deux bosquets d'une palmeraie ou d'une oasis
HAIE = 22.0                                                         # entre deux bosquets d'une haie (bord de champ, de rivière)
PAS = 2.2                                                           # entre deux fourrés d'un même bosquet (ils font 3 à 5 blocs de large)
PASSAGE = 4.2                                                       # entre les pieds de deux bosquets différents, au moins : on court toujours entre eux
PIECES = (3, 5)                                                     # fourrés d'un bosquet
# fourrés modelés (équipe des arbres, 26/12 ; batiments/_arbres3d.py) selon la forêt : ceux du milieu du bosquet, plus hauts que l'œil (1,62), et les plus bas, mêlés vers les bouts
FOURRES = {"feuillu": (("noisetier_1", "noisetier_2", "houx_1", "ronce_1"), ("houx_2", "ronce_1", "ronce_2", "noisetier_2")),
           "sombre": (("jeune_sapin_1", "houx_1", "jeune_sapin_1", "ronce_1"), ("jeune_sapin_2", "houx_2", "ronce_2")),
           "frais": (("fougere_1", "noisetier_1", "ronce_1"), ("fougere_2", "fougere_1", "ronce_2")),
           "neige": (("jeune_sapin_neige_1", "fourre_neige_1"), ("jeune_sapin_neige_2", "fourre_neige_1")),
           "sec": (("fourre_sec_1", "fourre_sec_2"), ("fourre_sec_2",)),
           "haie": (("haie_1", "haie_1", "noisetier_1"), ("haie_2", "ronce_1"))}
# en pente, seulement des fourrés étroits : un large laisserait voir le jour dessous
ETROITS = {"feuillu": ("noisetier_2", "houx_1", "houx_2"), "sombre": ("jeune_sapin_2", "houx_1"), "frais": ("noisetier_2", "houx_1"), "neige": ("jeune_sapin_neige_2",), "sec": ("fourre_sec_2",), "haie": ("noisetier_2", "houx_2")}
# espèces à charger, une famille de formes par espèce (vegetation.MODELES)
ESPECES = ("noisetier", "ronce", "houx", "jeune_sapin", "fougere", "haie", "jeune_sapin_neige", "fourre_neige", "fourre_sec")


@njit(cache=True)
def _tirer(x, z, g):
    v = np.uint32(x * 374761393 + z * 668265263 + g * 2246822519)
    v = np.uint32((v ^ (v >> np.uint32(13))) * np.uint32(1274126177))
    return ((v ^ (v >> np.uint32(16))) & np.uint32(0xFFFFFF)) / 16777216.0


@njit(cache=True)
def _semer(X, Z, ecart, cap0, etire, permis, pas, passage, mini, maxi):
    """Bosquets l'un après l'autre : centre refusé trop près d'un autre, puis une ligne courbe de fourrés. -> [x, z, bosquet, rang depuis le milieu, sens de la ligne en quarts de tour]"""
    N = permis.shape[0]
    c = 16
    tete, suite = np.full((N // c + 1, N // c + 1), -1, np.int64), np.full(len(X), -1, np.int64)
    a_qui = np.full((N, N), -1, np.int32)                           # à quel bosquet appartient la case (et celles d'à côté)
    out = np.zeros((len(X) * maxi, 5), np.int32)
    n = 0
    for i in range(len(X)):
        x, z, e = X[i], Z[i], ecart[i]
        u, v = z // c, x // c
        ok = True
        for a in range(max(0, u - 2), min(tete.shape[0], u + 3)):
            for b in range(max(0, v - 2), min(tete.shape[1], v + 3)):
                k = tete[a, b]
                while k >= 0:
                    m = min(e, ecart[k])
                    if (X[k] - x) ** 2 + (Z[k] - z) ** 2 < m * m:
                        ok = False
                        break
                    k = suite[k]
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            continue
        combien = mini + int(_tirer(x, z, 41) * (maxi - mini + 0.999))
        cap = cap0[i] if cap0[i] > -9 else _tirer(x, z, 42) * math.pi
        faits = 0
        for sens in (1, -1):
            px, pz, a = float(x), float(z), cap + (0.0 if sens > 0 else math.pi)
            courbe = (_tirer(x, z, 43 + sens) - 0.5) * 0.55
            m = (combien + 1) // 2 if sens > 0 else combien // 2
            for r in range(m):
                if sens < 0 or r > 0:
                    a += courbe + (_tirer(x + r * 7, z, 46 + sens) - 0.5) * 0.7
                    p = pas * (0.85 + 0.45 * _tirer(x, z + r * 5, 49 + sens)) * etire
                    px, pz = px + math.cos(a) * p, pz + math.sin(a) * p
                qx, qz = int(round(px)), int(round(pz))
                if qx < 8 or qz < 8 or qx >= N - 8 or qz >= N - 8:
                    break
                bon = False
                for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    tx, tz = qx + dx, qz + dz
                    if permis[tz, tx] and (a_qui[tz, tx] < 0 or a_qui[tz, tx] == i):
                        bon = True
                        break
                if not bon:
                    continue
                deja = False
                for k in range(n - 1, max(-1, n - 10), -1):
                    if out[k, 2] != i:
                        break
                    if (out[k, 0] - tx) ** 2 + (out[k, 1] - tz) ** 2 < 4:                        # au moins 2 blocs : le pied de l'un n'est jamais dans le feuillage de l'autre
                        deja = True
                if deja:
                    continue
                out[n, 0], out[n, 1], out[n, 2], out[n, 3], out[n, 4] = tx, tz, i, r, int(round(math.atan2(math.sin(a), math.cos(a)) / (math.pi / 2)))
                n += 1
                faits += 1
        if faits:
            suite[i] = tete[u, v]
            tete[u, v] = i
            R = int(passage)
            for k in range(n - faits, n):
                for a in range(-R, R + 1):
                    for b in range(-R, R + 1):
                        if a * a + b * b <= passage * passage and a_qui[out[k, 1] + a, out[k, 0] + b] < 0:
                            a_qui[out[k, 1] + a, out[k, 0] + b] = i
    return out[:n]


def replats():
    """Cases des replats de construction (villes/zy_replats.py), avec deux blocs de marge."""
    f = ICI.parent / "donnees/replats.json"
    out = np.zeros((4096, 4096), bool)
    if not f.exists():
        return out
    import sys
    sys.path.insert(0, str(ICI.parent / "villes"))
    import zy_replats as RP
    for x, z, r, _, _ in json.loads(f.read_text(encoding="utf-8")):
        w = r + 24
        c = np.s_[z + O - w:z + O + w + 1, x + O - w:x + O + w + 1]
        out[c] |= RP.forme(x, z, r, 5, w) < 2
    return out


def extractions(r=13):
    """Autour des zones d'extraction, choisies juste avant par jeu.py : terrain dégagé."""
    f = ICI.parent / "sorties/points.json"
    out = np.zeros((4096, 4096), bool)
    for q in json.loads(f.read_text(encoding="utf-8")).get("extractions", ()) if f.exists() else ():
        x, z = int(q[2]), int(q[4])
        zz, xx = np.ogrid[-r:r + 1, -r:r + 1]
        a, b = z + O - r, x + O - r
        if 0 <= a < 4096 - 2 * r and 0 <= b < 4096 - 2 * r:
            out[a:a + 2 * r + 1, b:b + 2 * r + 1] |= xx * xx + zz * zz <= r * r
    return out


def placer(T, F, pris, bruit, dvoie, dbat, deau, pente):
    """-> [x, z, forme, 0, 1] (indices du terrain), dans le même format que vegetation.disposer. bruit(longueur, graine) : champ lisse 4096 // 4."""
    if not ACTIF:
        return np.zeros((0, 5), np.int32)
    import matieres as MA
    N = 4096
    oc, mat, es, bio = T["occupe"], T["mat"], T["essence"], T["bio"]
    d = nd.uniform_filter(T["foret"].astype(np.float32) / 255, 9)
    import bosquets as BQ
    bq = BQ.champ(); d = np.maximum(d, 0.24 * bq)                    # bosquets semés dans les étendues nues (29/12) : fourrés au cœur, haie en lisière
    tronc = nd.distance_transform_edt(pris == 0) > 1.5                # pris : pieds des troncs, rochers et buissons, un bloc autour
    neige = np.isin(mat, (MA.NEIGE,))
    vert = np.isin(mat, (MA.HERBE, MA.HERBE_SECHE, MA.TERRE, MA.LITIERE, MA.MOUSSE, MA.BOUE, MA.HERBE_MORTE)) | neige
    bosse = nd.maximum_filter(T["h"], 3) - nd.minimum_filter(T["h"], 3)                    # deux blocs d'écart sous un large fourré : on verrait le jour dessous
    vert |= np.isin(mat, (MA.SABLE, MA.SABLE_TASSE)) & np.isin(bio, (8, 9, 14))             # palmeraies et oasis
    permis = (bosse <= 2) & (T["eau"] < -90) & (oc == 0) & vert & tronc & (dvoie > 3.0) & (dbat > 6) & (pente < 2.1) & ~replats() & ~extractions()
    clair = np.kron(bruit(26.0, 401), np.ones((4, 4), np.float32)) > 0.30                 # clairières : 5 à 10 % de la forêt, jamais grandes
    zone = T.get("_ville")
    M = N // 4
    zz, xx = np.mgrid[0:M, 0:M].astype(np.int32) * 4
    rx = np.array([_tirer_l(xx, zz, 51), _tirer_l(xx, zz, 52), _tirer_l(xx, zz, 53)])
    x, z = np.clip(xx + (rx[0] * 4).astype(np.int32), 9, N - 10), np.clip(zz + (rx[1] * 4).astype(np.int32), 9, N - 10)
    D = d[z, x]
    foret = (D > 0.16) & permis[z, x] & ~clair[z, x]
    if zone is not None:
        foret &= ~zone[z, x] | (bq[z, x] > 0.3)                       # un bosquet semé au large de la piste de l'aérodrome garde ses fourrés
    P = T["_arbres"] if "_arbres" in T else np.zeros((0, 5), int)     # arbres par hectare autour : là où ils sont rares, les longues lignes passent, les bosquets se resserrent
    A = np.zeros((N, N), np.float32)
    np.add.at(A, (P[:, 1], P[:, 0]), 1)
    A = nd.uniform_filter(A, 41)[z, x] * 1e4
    sec = np.isin(bio[z, x], (8, 9, 14))
    ec = np.where(foret, np.where(sec, SEC, np.interp(A, (60, 260), ECART)), HAIE)
    # haies : lisière côté champ, et rives (5 à 9 blocs de l'eau) ; le bosquet suit le bord
    gz, gx = np.gradient(nd.gaussian_filter(d, 4))
    champ = (D > 0.05) & (D <= 0.16) & ~foret
    we = np.minimum(deau, 40)
    wz, wx = np.gradient(nd.gaussian_filter(we.astype(np.float32), 3))
    rive = (deau[z, x] > 4.5) & (deau[z, x] < 9) & (D <= 0.16) & (bio[z, x] != 2)
    haie = (champ | rive) & ~sec & permis[z, x] & (rx[2] < 0.75)
    if zone is not None:
        haie &= ~zone[z, x]
    cap = np.where(foret, -99.0, np.where(rive, np.arctan2(wx[z, x], -wz[z, x]), np.arctan2(gx[z, x], -gz[z, x])))
    ok = foret | haie
    X, Z, E, C, H = x[ok], z[ok], ec[ok], cap[ok], haie[ok]
    o = np.lexsort((_tirer_l(X, Z, 54), H))                          # la forêt d'abord, dans un ordre tiré au sort
    P = _semer(X[o].astype(np.int64), Z[o].astype(np.int64), E[o].astype(np.float64), C[o].astype(np.float64), 1.0, permis, PAS, PASSAGE, *PIECES)
    # formes : le milieu du bosquet plus haut que ses bouts ; famille selon la forêt, deux ou trois sortes mêlées
    par = noms(F)
    fx, fz, t = P[:, 0], P[:, 1], _tirer_l(P[:, 0], P[:, 1], 55)
    e, b = es[fz, fx], bio[fz, fx]
    est_haie = H[o][P[:, 2]]
    fam = np.where(neige[fz, fx] | np.isin(b, (10, 11)), "neige", np.where(np.isin(b, (8, 9, 14)) | (e == 6), "sec", np.where(est_haie, "haie", np.where(deau[fz, fx] < 14, "frais", np.where(np.isin(e, (3, 4)), "sombre", "feuillu")))))
    out = np.full((len(P), 5), -1, np.int32)
    out[:, 0], out[:, 1], out[:, 3], out[:, 4] = fx, fz, 0, 1
    quart = np.where(fam == "haie", (P[:, 4] + 4) % 2 + 2 * (_tirer_l(P[:, 1], P[:, 0], 58) < .5), (_tirer_l(P[:, 1], P[:, 0], 58) * 4).astype(int))
    haut = (P[:, 3] == 0) | (_tirer_l(P[:, 0], P[:, 1], 59) < 0.6)
    for k, (milieu, bouts) in FOURRES.items():
        for dedans, l in ((True, milieu), (False, bouts)):
            l = [par[n] for n in l if n in par]
            m = (fam == k) & (haut == dedans)
            if l and m.any():
                out[m, 2] = np.array(l)[(t[m] * len(l)).astype(int)] + quart[m]
        l = [par[n] for n in ETROITS[k] if n in par]
        m = (fam == k) & (bosse[fz, fx] > 1)
        if l and m.any():
            out[m, 2] = np.array(l)[(t[m] * len(l)).astype(int)] + quart[m]
    # la petite fougère ne cache un joueur debout qu'à 71 % à 48 blocs : en remplissage seulement, jamais dans un bosquet réduit à un ou deux fourrés
    if "fougere_2" in par:
        petit = np.bincount(P[:, 2], minlength=len(X))[P[:, 2]] < 3
        m = petit & (out[:, 2] >= par["fougere_2"]) & (out[:, 2] < par["fougere_2"] + 4)
        out[m, 2] += par["ronce_1"] - par["fougere_2"]
    return out[out[:, 2] >= 0]


def noms(F):
    """{nom de la forme : son premier numéro} des fourrés présents dans vegetation.formes() (absents tant qu'ils ne sont pas dans le mod : rien n'est semé)."""
    import blocs as B
    o = {}
    for k in ESPECES:
        for i in F["idx"].get("fourre_" + k, ()):
            o[B.NOMS[F["b"][F["deb"][i], 3]].split(":arbre_")[1].split("[")[0]] = i
    return o


def _tirer_l(x, z, g):
    return _tirer_v(np.asarray(x, np.int64).ravel(), np.asarray(z, np.int64).ravel(), g).reshape(np.shape(x))


@njit(cache=True)
def _tirer_v(x, z, g):
    o = np.zeros(len(x))
    for i in range(len(x)):
        o[i] = _tirer(x[i], z[i], g)
    return o
