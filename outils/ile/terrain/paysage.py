"""Grands morceaux de nature posés sur le terrain : icebergs et banquise brisée autour de l'Arctique, îlots bas et ronds au large des côtes hautes (les aiguilles de roche d'avant le 29/12, refusées), arches naturelles.

    paysage(T, x0, z0, L, D) -> tableau [x, y, z, identifiant] ; appelé par vegetation.planter. Tout est tiré de la position : même résultat quel que soit le découpage.
Rien dans une zone de plan.py ni à moins de 14 blocs d'une voie, d'un pont ou d'un bâtiment ; roche et glace pleines, sans rien d'animé ni de transparent."""
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage as nd

for _p in (str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)):
    if _p not in sys.path: sys.path.insert(0, _p)
import blocs as B  # noqa: E402
import bruit as BR  # noqa: E402
import plan as PL  # noqa: E402

N, O, MER = 4096, 2048, 62
NEIGE = "d:couche_neige[niveau=%d]" if "heraliz_decors:couche_neige" in B.DEFS else "snow[layers=%d]"
f32 = np.float32


def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # noqa: E704


def _onde(r, n=5):
    """Contour irrégulier d'un tour : somme de quelques sinus."""
    p, a = r.uniform(0, 6.28, n), r.uniform(0.4, 1.0, n) / np.arange(1, n + 1) ** 0.8
    return lambda t: sum(a[k] * np.sin((k + 2) * t + p[k]) for k in range(n)) / a.sum()


def iceberg(g, R, H, fond):
    """Bloc de glace penché, taillé en facettes : neige sur les replats, glace compacte sur les flancs, bandes bleues ; un tiers au-dessus de l'eau, le reste dessous (fond : profondeur permise)."""
    r = np.random.default_rng(g); on, n2 = _onde(r), int(R * 1.35) + 3; z, x = np.mgrid[-n2:n2 + 1, -n2:n2 + 1].astype(float)
    al, an = r.uniform(0.62, 0.95), r.uniform(0, math.pi); u, v = x * math.cos(an) + z * math.sin(an), (-x * math.sin(an) + z * math.cos(an)) / al
    d = np.hypot(u, v) / (R * (1 + 0.20 * on(np.arctan2(v, u)))); inc = r.uniform(-0.30, 0.30, 2); haut = np.full(d.shape, H * 1.25)
    for k in range(int(r.integers(5, 8))):                              # facettes : des plans qui coupent le bloc
        t, p, c = r.uniform(0, 6.28), r.uniform(0.5, 1.9), r.uniform(0.35, 0.95) * R; haut = np.minimum(haut, H * r.uniform(0.75, 1.15) - p * np.maximum(0, u * math.cos(t) + v * math.sin(t) - c))
    haut = haut * np.clip(1.15 - d ** 6, 0, 1) + inc[0] * u + inc[1] * v; haut = nd.gaussian_filter(haut, 0.8); pe = np.hypot(*np.gradient(haut))
    bas = -np.minimum(fond, 1.7 * H) * np.clip(1 - d ** 2.4, 0, 1) ** 0.6; m = (d < 1) & (haut > 0.8); L = []; ph = r.uniform(0, 6.28)
    NE, GL, BL = B.ID("snow_block"), B.ID("packed_ice"), B.ID("blue_ice")
    for i, j in np.argwhere(m):
        t, f = int(round(haut[i, j])), int(round(bas[i, j]))
        for y in range(f, t + 1): L.append((x[i, j], y, z[i, j], NE if y > t - (2 if pe[i, j] < 0.7 else 1) and pe[i, j] < 1.6 else BL if (-3 < y <= 0) or (y + int(0.35 * u[i, j] + ph)) % 8 == 0 else GL))
    return np.array(L, np.int32)


def aiguille(g, R, H, fond, sable=False):
    """Pilier de roche battu par la mer : pied large, entaille au ras de l'eau, fût qui s'amincit par bancs, replat d'herbe au sommet."""
    r = np.random.default_rng(g); on, n2 = _onde(r), int(R * 1.9) + 2; L = []; ph = r.uniform(0, 6.28, 3); inc = r.uniform(-0.12, 0.12, 2); banc = int(r.integers(3, 5)); larg = r.uniform(-0.07, 0.07, 40)
    RO, RB, HE, MO = B.ID("sandstone" if sable else "stone"), B.ID("sandstone" if sable else "andesite"), B.ID("d:couche_herbe[niveau=8]"), B.ID("moss_block")
    for y in range(-fond, H + 1):
        t = max(0.0, y / H); k = R * (1.32 + 0.04 * min(8, -y)) if y < 0 else R * (1.02 if y < 2 else (1.24 - 0.42 * t ** 0.8 - 0.26 * t ** 4) * (1 + larg[(y // banc) % 40]))         # un même rayon sur toute la hauteur d'un banc
        cx, cz = inc[0] * (y // banc) * banc + 0.4 * math.sin(0.9 * (y // banc) + ph[1]), inc[1] * (y // banc) * banc + 0.4 * math.cos(0.8 * (y // banc) + ph[2]); roche = RB if (y // banc + int(ph[0] * 3)) % 4 == 0 else RO
        for a in range(-n2, n2 + 1):
            for b in range(-n2, n2 + 1):
                if math.hypot(a - cx, b - cz) < k * (1 + 0.20 * on(math.atan2(b - cz, a - cx))): L.append((a, y, b, HE if y == H and not sable else MO if y == H - 1 and not sable else roche))
    return np.array(L, np.int32)


def ilot(g, R, fond, sable=False):
    """Îlot bas et rond à la place d'une aiguille (29/12 : plus aucun pic, même en mer) : un dos de roche de deux ou trois blocs, plus large que haut, herbe ou sable dessus."""
    r = np.random.default_rng(g); on = _onde(r); Rr = R * 1.7 + 3; Hm = 2.0 + 0.25 * R; n2 = int(Rr * 1.5) + 2; L = []
    RO, RB, DE = B.ID("sandstone" if sable else "stone"), B.ID("sandstone" if sable else "andesite"), B.ID("sand" if sable else "moss_block")
    for a in range(-n2, n2 + 1):
        for b in range(-n2, n2 + 1):
            d = math.hypot(a, b) / (Rr * (1 + 0.18 * on(math.atan2(b, a))))
            if d >= 1.3: continue
            t = int(math.floor(Hm * (1 - d * d))) if d < 1 else int(-1 - (d - 1) * 3 * fond)                  # un dôme, puis le pied qui plonge
            for y in range(-fond, min(t, int(Hm)) + 1): L.append((a, y, b, DE if y == t and y >= 1 else RB if y <= 0 else RO))
    return np.array(L, np.int32)


def arche(g, A, H, ep, sable):
    """Arche naturelle : deux pieds et une voûte cabossée, plus épaisse en bas ; ouverture de A blocs, posée dans le sens x."""
    r = np.random.default_rng(g); ph = r.uniform(0, 6.28, 6); L = []; RO, RB = B.ID("sandstone" if sable else "stone"), B.ID("smooth_sandstone" if sable else "andesite"); a = A / 2 + ep / 2; n = int(A / 2 + ep * 2.2) + 2
    for y in range(-5, H + ep + 3):
        for x in range(-n, n + 1):
            e = ep * (0.62 + 0.55 * max(0.0, 1 - max(y, 0) / H) + 0.16 * math.sin(0.5 * x + ph[0]) + 0.12 * math.sin(0.8 * y + ph[1]))
            q = math.hypot(x / a, max(y, 0) / (H - ep / 2.0)) if y >= 0 else abs(x) / a
            if abs(q - 1) * min(a, H) > e: continue
            lz = ep * (0.58 + 0.34 * max(0.0, 1 - max(y, 0) / H) + 0.14 * math.sin(0.45 * x + ph[2]) + 0.10 * math.sin(0.7 * y + ph[3])); dz = 0.8 * math.sin(0.22 * x + ph[4])
            for z in range(-ep - 3, ep + 4):
                if abs(z - dz) <= lz: L.append((x, y, z, RB if (y + int(ph[5] * 3)) % 7 in (0, 1) else RO))
    return np.array(L, np.int32)


def _tourner(a, q):
    a = a.copy()
    for _ in range(q % 4): a[:, 0], a[:, 2] = -a[:, 2].copy(), a[:, 0].copy()
    return a


# arches : x, z, taille, hauteur ; choisies le 24/12 sur de petites hauteurs, à 45 blocs au moins de tout ce qui est posé, en vue d'une route : cinq dans le désert, une dans un pré
ARCHES = [(1438, -430, 15, 13), (742, 414, 13, 14), (782, 6, 11, 11), (1074, -174, 15, 13), (986, 798, 13, 14), (858, -958, 12, 12)]


def places(T):
    """[(x, z, y de base, blocs)] pour toute l'île, gardé dans T["_paysage"]."""
    if "_paysage" in T: return T["_paysage"]
    h, eau, oc, bio = T["h"], T["eau"], T["occupe"], T["bio"]; k = 4
    H, E, OC, BI = h[2::k, 2::k].astype(int), eau[2::k, 2::k], nd.maximum_filter(oc, 5)[2::k, 2::k], bio[2::k, 2::k]; mer = (E == MER) & (H < MER); terre = E < -90; prof = MER - H
    zz, xx = np.mgrid[0:1024, 0:1024] * k + 2 - O; dc = nd.distance_transform_edt(mer) * k; dl = nd.distance_transform_edt(OC == 0) * k
    libre = np.ones((1024, 1024), bool)
    for q in PL.ZONES + PL.HAMEAUX: libre &= np.hypot(xx - q["x"], zz - q["z"]) > q["r"] + 48
    for q in PL.LIEUX: libre &= np.hypot(xx - q["x"], zz - q["z"]) > q["r"] + 60
    froid = np.isin(BI, (10, 11)); df = nd.distance_transform_edt(~froid) * k; out, pris, tour = [], [], [0]
    def essayer(masque, n, ecart, tailles, fab):                        # ordre et taille tirés de la position de chaque case, pour chaque famille à part : une route de plus ne déplace rien d'autre
        tour[0] += 1; rg = np.random.default_rng(2412 + tour[0]); rang, quel = rg.random((1024, 1024)), rg.integers(0, len(tailles), (1024, 1024)); i, j = np.nonzero(masque); c = 0
        for q in np.argsort(rang[i, j], kind="stable")[:4000]:
            x, z = int(xx[i[q], j[q]]), int(zz[i[q], j[q]]); R, Ht = tailles[int(quel[i[q], j[q]])]
            if any(math.hypot(x - a, z - b) < ecart + R + s for a, b, s in pris): continue
            w = (slice(max(0, i[q] - R // k - 1), i[q] + R // k + 2), slice(max(0, j[q] - R // k - 1), j[q] + R // k + 2))
            o = fab(x, z, R, Ht, w)
            if o is None: continue
            out.append(o); pris.append((x, z, R)); c += 1
            if c >= n: break
    def berg(x, z, R, Ht, w):
        if not mer[w].all() or prof[w].min() < 4 or OC[w].any() or dl[w].min() < R + 14: return None
        return (x, z, MER, _tourner(iceberg(x * 7919 + z * 104729 & 0x7FFFFFF, R, Ht, int(prof[w].min()) + 1), 0))
    large = mer & (df < 330) & (dc > 26) & libre & (zz < -1190)
    essayer(large, 6, 90, [(15, 11), (18, 13), (13, 15)], berg); essayer(large, 14, 46, [(8, 7), (9, 9), (10, 6)], berg); essayer(large, 34, 20, [(3, 3), (4, 4), (5, 3), (5, 5)], berg)
    haut = nd.maximum_filter(np.where(terre, H, 0), 9) - MER; doux = ~froid & (df > 160)
    def pilier(x, z, R, Ht, w):
        if not mer[w].all() or OC[w].any() or dl[w].min() < R + 14 or prof[w].min() < 2: return None
        g = x * 7919 + z * 104729 & 0x7FFFFFF                             # plus d'aiguille plantée en mer : un îlot bas (la hauteur tirée ne sert plus)
        return (x, z, MER, ilot(g, R, int(prof[w].max()) + 2, bool(np.isin(BI[max(0, w[0].start - 12):w[0].stop + 12, max(0, w[1].start - 12):w[1].stop + 12], 8).mean() > 0.12)))
    essayer(mer & doux & (dc > 6) & (dc < 40) & (haut > 9) & libre, 26, 34, [(3, 12), (4, 17), (5, 15), (4, 10), (6, 21), (3, 8)], pilier)
    def voute(x, z, R, Ht, w):
        s = (slice(w[0].start - 2, w[0].stop + 2), slice(w[1].start - 2, w[1].stop + 2))
        if not terre[s].all() or OC[s].any() or dl[s].min() < 10: return None            # une cabane à dix blocs ne la chasse pas
        g = x * 7919 + z * 104729 & 0x7FFFFFF; sab = BI[w[0].start, w[1].start] == 8; a = _tourner(arche(g, R * 2 - 8, Ht, 4 + g % 2, bool(sab)), g % 4)
        return (x, z, int(np.median(H[w])), a)
    for x, z, R, Ht in ARCHES:                                         # places fixes : rien de ce qu'une équipe ajoute ailleurs ne les fait bouger
        i, j = (z + O) // k, (x + O) // k; o = voute(x, z, R, Ht, (slice(i - R // k - 1, i + R // k + 2), slice(j - R // k - 1, j + R // k + 2)))
        if o is not None: out.append(o)
    T["_paysage"] = out
    return out


@njit(cache=True)
def _banquise(x0, z0, L, D, h, eau, dens, oc, ids, out, ecrire):
    """Plaques de glace brisées : pavage irrégulier, joints d'eau libre, de moins en moins de plaques vers le large."""
    c = 0
    for Z in range(z0, z0 + D):
        for X in range(x0, x0 + L):
            if eau[Z, X] != 62 or h[Z, X] >= 61 or oc[Z, X] != 0: continue
            p = dens[Z // 4, X // 4]
            if p <= 0.01: continue
            a, b = Z // 8, X // 8; d1 = d2 = 1e9; ha = 0.0
            for i in range(a - 2, a + 3):
                for j in range(b - 2, b + 3):
                    v = np.uint32(np.uint32(j + 5000) * np.uint32(374761393) + np.uint32(i + 5000) * np.uint32(668265263)); v = np.uint32((v ^ (v >> np.uint32(13))) * np.uint32(1274126177)); v = np.uint32(v ^ (v >> np.uint32(16)))
                    fx, fz = j * 8 + float(v & np.uint32(1023)) / 128.0, i * 8 + float((v >> np.uint32(10)) & np.uint32(1023)) / 128.0
                    d = math.sqrt((X - fx) ** 2 + (Z - fz) ** 2)
                    if d < d1: d2 = d1; d1 = d; ha = float((v >> np.uint32(20)) & np.uint32(1023)) / 1024.0
                    elif d < d2: d2 = d
            if ha > p or d2 - d1 < 1.1 + 2.2 * (1 - p): continue
            if ecrire:
                out[c, 0], out[c, 1], out[c, 2], out[c, 3] = X, 62, Z, ids[0] if ha * 97 % 1 > 0.18 else ids[1]
                out[c + 1, 0], out[c + 1, 1], out[c + 1, 2], out[c + 1, 3] = X, 63, Z, ids[2] if ha * 31 % 1 > 0.45 else ids[3]
            c += 2
    return c


def banquise(T):
    """Densité des plaques (0..0,85), un point pour 4 blocs : le long de la côte arctique, loin des ponts, du port et des bâtiments."""
    if "_banquise" not in T:
        BI, E, H = T["bio"][2::4, 2::4], T["eau"][2::4, 2::4], T["h"][2::4, 2::4]; froid = np.isin(BI, (10, 11)); df = nd.distance_transform_edt(~froid) * 4.0; lib = nd.distance_transform_edt(T["occupe"][2::4, 2::4] == 0) * 4.0
        p = 0.92 * lisse(105, 8, df + 95 * BR.champ(1024, 4.0, 190.0, 331, 4)) * (E == MER) * lisse(18, 46, lib); zz, xx = np.mgrid[0:1024, 0:1024] * 4 + 2 - O; q = PL.ZONE["arctique"]
        p *= lisse(-0.02, 0.10, BR.champ(1024, 4.0, 260.0, 332, 3) + 0.06); p *= (zz < -1190); T["_banquise"] = p.astype(f32)
    return T["_banquise"]


def paysage(T, x0, z0, L, D):
    a, b = x0 + O, z0 + O; l = []; u, v, w, q = max(0, a), max(0, b), min(N, a + L), min(N, b + D)
    if w > u and q > v:
        ids = np.array([B.ID("packed_ice"), B.ID("blue_ice"), B.ID(NEIGE % 1), B.ID(NEIGE % 2)], np.int64); k = (u, v, w - u, q - v, T["h"], T["eau"], banquise(T), T["occupe"], ids)
        n = _banquise(*k, np.zeros((1, 4), np.int64), False)
        if n: A = np.zeros((n, 4), np.int64); _banquise(*k, A, True); A[:, 0] -= O; A[:, 2] -= O; l.append(A)
    for x, z, y, f in places(T):
        if x + 34 < x0 or x - 34 >= x0 + L or z + 34 < z0 or z - 34 >= z0 + D: continue
        A = np.stack([f[:, 0] + x, f[:, 1] + y, f[:, 2] + z, f[:, 3]], 1).astype(np.int64); A = A[(A[:, 0] >= x0) & (A[:, 0] < x0 + L) & (A[:, 2] >= z0) & (A[:, 2] < z0 + D)]
        s = T["h"][np.clip(A[:, 2] + O, 0, N - 1), np.clip(A[:, 0] + O, 0, N - 1)]; l.append(A[A[:, 1] > s])
    return np.concatenate(l) if l else np.zeros((0, 4), np.int64)


if __name__ == "__main__":
    import time
    q = np.load(Path(__file__).resolve().parent / "terrain.npz"); T = {k: q[k] for k in q.files}; T["occupe"] = np.zeros_like(T["mat"], np.uint8); t = time.time(); P = places(T); print(len(P), "grands morceaux en %.1f s" % (time.time() - t))
    for x, z, y, f in P: print((x, z), "y", y, len(f), "blocs, hauteur", int(f[:, 1].max()), "rayon", int(np.abs(f[:, [0, 2]]).max()), B.NOMS[f[len(f) // 2, 3]])
    p = banquise(T); print("banquise : %.0f %% de la mer à moins de 100 blocs" % (100 * (p > 0.3).sum() / max(1, (p > 0).sum())))
