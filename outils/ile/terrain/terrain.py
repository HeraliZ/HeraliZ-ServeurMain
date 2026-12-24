"""Terrain de la nouvelle île : terrain.npz (4096 x 4096, indice [z + 2048, x + 2048]).

    python terrain.py [refaire | etape2 | matieres] : recalcule tout, depuis l'étape 2, depuis l'étape 3 (sans rien), ou seulement les falaises, matières, forêts et biomes
h : y du dernier bloc PLEIN ; n : 0 à 7 huitièmes au-dessus (couche fine) ; eau : y du dernier bloc d'eau au-dessus du sol (-99 : aucune) ;
mat, bio, foret, essence : voir matieres.py. Routes, rails et plateformes : retoucher.py. Après chaque nouvelle version : python coffre.py ranger."""
import pickle

from base import *  # noqa: F401,F403
from base import B, E, PL, CACHE, GRAINE, ICI, MER, RECT, agrandir, cibles, dire, erosion, f32, image, lisse, mix, noms, ombre, plan, sdf, zones, etape1  # noqa: F401
import math, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import rivieres as R
import matieres as MA

N = 4096
# x, z, demi-axes, nom ; le lac se cale sur la rivière qui le traverse
LACS = [(40, 800, 125, 72, "camping"), (-660, -330, 62, 88, "combe"), (-1010, -330, 80, 60, "marbois"), (720, -260, 90, 60, "est"), (-150, -1610, 85, 50, "arctique"), (-330, 560, 95, 62, "centre")]
SOURCES = [(-930, 1090), (-540, 1075), (-900, -560), (-160, -420), (640, -560), (1180, -260), (-1240, 1180), (870, 820)]
BARRAGE = dict(amont=(395, -200), voulu=30)                    # le lac de barrage : point dans la cuvette, hauteur d'eau voulue au-dessus de la mer


def etape2(refaire=False, n_it=12):
    f = CACHE / "e2.npz"
    if f.exists() and not refaire: return dict(np.load(f))
    a = etape1()
    P = plan(2048); dire("plan 2048")
    h = agrandir(a["h"], 2048)
    pl = cibles(P, h)
    pente = np.hypot(*np.gradient(h, 2.0))
    h = np.maximum(h + (B.champ(2048, 2.0, 70.0, GRAINE + 60, 5, gain=0.55) * (0.8 + 8.0 * np.clip(pente, 0, 0.8))).astype(f32), 0)
    h, A, r, mer = erosion(P, h, n_it, 0.5, GRAINE + 1000, seuil=900.0, D0=0.10, places=pl, force=0.30); dire("relief 2048, sommet %.0f" % h.max())
    d = dict(h=h, A=A, r=r.astype(np.int32), mer=mer, **{k: v for k, v in P.items() if k not in ("pas", "u")})
    np.savez(f, **d)
    return d


def barrage(h, riv, lacs):
    """Cherche la gorge la plus étroite en aval de la cuvette, y met une digue de terre provisoire, et remplit derrière. Le bâtisseur met son ouvrage à la place."""
    x0, z0 = 60, -520; s = (slice(z0 + 2048, 220 + 2048), slice(x0 + 2048, 680 + 2048)); g = h[s]
    ax, az = BARRAGE["amont"]
    v = min((q for q in riv if q is not None), key=lambda q: np.hypot(q["x"] - ax, q["z"] - az).min())
    ia = int(np.hypot(v["x"] - ax, v["z"] - az).argmin())
    best = None
    for i in range(max(12, ia - 130), ia - 10, 2):                    # vers l'aval (indices plus petits)
        x, z = v["x"][i], v["z"][i]; tx, tz = v["x"][i + 6] - v["x"][i - 6], v["z"][i + 6] - v["z"][i - 6]; l = math.hypot(tx, tz)
        for a in np.radians(np.arange(-30, 31, 10)):
            ux, uz = (-tz * math.cos(a) - tx * math.sin(a)) / l, (tx * math.cos(a) - tz * math.sin(a)) / l
            for niv in range(BARRAGE["voulu"], 14, -2):
                b = []
                for sg in (1, -1):
                    for k in range(4, 130):
                        X, Z = int(x + sg * ux * k), int(z + sg * uz * k)
                        if not (x0 + 2 < X < 678 and z0 + 2 < Z < 218): break
                        if g[Z - z0, X - x0] >= niv + 1.5: b.append((X, Z, k)); break
                if len(b) == 2:
                    w = b[0][2] + b[1][2]; n = w - 5.0 * (niv - v["h"][i])
                    if best is None or n < best[0]: best = (n, i, niv, b, w)
                    break
    if best is None: print("   pas de gorge pour le barrage"); return None
    _, i, niv, (p, q), w = best
    zz, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]].astype(f32); xx += x0; zz += z0
    dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz)
    t = np.clip(((xx - p[0]) * dx + (zz - p[1]) * dz) / L ** 2, 0, 1); dist = np.hypot(xx - p[0] - t * dx, zz - p[1] - t * dz)
    while niv > 12:
        libre = (g < niv + 0.4) & (dist > 4.5)
        lab, k = nd.label(libre); c = lab[int(v["z"][ia]) - z0, int(v["x"][ia]) - x0]
        m = lab == c if c else np.zeros_like(libre)
        if m.any() and not (m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()) and m.sum() < 75000: break
        niv -= 1
    if niv <= 12: print("   cuvette du barrage ouverte"); return None
    g[:] = np.maximum(g, np.where(dist < 4.5, niv + 1.6, -99)); talus = niv + 1.6 - (dist - 4.5) * 0.7
    g[:] = np.where((dist < 40) & ~m, np.maximum(g, np.where((dist >= 4.5), np.where(np.hypot(xx - v["x"][i], zz - v["z"][i]) < L * 0.75, talus, -99), g)), g)
    m = nd.binary_fill_holes(m)
    for v2 in riv:
        if v2 is None: continue
        a, b = np.rint(v2["z"]).astype(int) - z0, np.rint(v2["x"]).astype(int) - x0
        ok = np.flatnonzero((a >= 0) & (b >= 0) & (a < m.shape[0]) & (b < m.shape[1])); ok = ok[m[a[ok], b[ok]]]
        v2["n"][ok] = niv
    lacs.append((s, m, niv, "barrage"))
    print("   barrage : digue de", p[:2], "à", q[:2], "longueur %.0f" % L, "eau y", niv + MER, "fond au pied y %.0f" % (v["h"][i] + MER), "lac", int(m.sum()), "blocs")
    return dict(de=p[:2], a=q[:2], eau=niv + MER, pied=int(v["h"][i] + MER), couronne=niv + MER + 2, epaisseur=9)


LISSER = [(-1190, -776, 40)]                                         # (x, z, rayon) : petites marches rectilignes à gommer à la main, hors zones gelées


def libres(n=N, marge=(45, 95)):
    """0 dans les zones gelées depuis le 24/12 à 8 h 13 (cercle + 40 blocs : les villes sont dessinées dessus), 1 dehors, fondu sur 50 blocs."""
    zz, xx = np.mgrid[0:n, 0:n].astype(f32) - f32(2048); o = np.ones((n, n), f32)
    for q in PL.ZONES + PL.HAMEAUX:
        r = q["r"]; i, j = q["z"] + 2048, q["x"] + 2048; k = r + 100; s = (slice(max(0, i - k), min(n, i + k)), slice(max(0, j - k), min(n, j + k)))
        o[s] = np.minimum(o[s], lisse(r + marge[0], r + marge[1], np.hypot(xx[s] - q["x"], zz[s] - q["z"])))
    return o


def elargir(s, m, marge=120, n=N):
    """Fenêtre d'un lac agrandie : sinon la pente des berges s'arrête net au bord de la fenêtre (une falaise toute droite)."""
    a, b, c, d = s[0].start, s[0].stop, s[1].start, s[1].stop
    u, v, w, q = max(0, a - marge), min(n, b + marge), max(0, c - marge), min(n, d + marge)
    return (slice(u, v), slice(w, q)), np.pad(m, ((a - u, v - b), (c - w, q - d)))


def ruisseaux(h, eau, L, n2, libre):
    """Second passage : les filets d'eau en amont des rivières (rien d'autre ne bouge à plus de 24 blocs d'eux)."""
    n = h.shape[0]; ident = np.zeros((n, n), np.int32); W, V, LS = [0.0], [0], [0.0]
    for q in L:
        i, j = np.floor(q["z"] + 2048).astype(int), np.floor(q["x"] + 2048).astype(int); o = len(W); W += q["w"].tolist(); V += q["n"].tolist(); LS += nd.gaussian_filter1d(q["n"].astype(float), 9, mode="nearest").tolist()
        c = ident[i, j] == 0; ident[i[c], j[c]] = np.arange(o, o + len(i))[c]
    if not L: return h, eau
    W, V, LS = np.array(W, f32), np.array(V, np.int16), np.array(LS, f32)
    dist, (ii, jj) = nd.distance_transform_edt(ident == 0, return_indices=True); q = ident[ii, jj]; w, wl, ws = W[q], V[q].astype(f32), LS[q]
    e = dist.astype(f32) - w * (1 + 0.20 * n2); ec = np.clip(e, 0, None); pres = (e < 24) & (eau < -90) & (libre > 0.01)
    wt = wl + (ws - wl) * lisse(1.0, 9.0, e); rive = wt + 0.125 * ec + 0.09 * np.clip(ec - 3, 0, None); t = np.clip((e - 1.0) / 11, 0, 1); t = t * t * (3 - 2 * t)
    berge = np.minimum(rive, wt + 0.8) + (np.minimum(h, rive + 0.75 * np.clip(ec - 3, 0, None)) - np.minimum(rive, wt + 0.8)) * t
    berge = berge + (h - berge) * lisse(11, 24, e)
    neuf = np.where(e > 0, berge, wl - np.maximum((0.55 + 0.42 * w) * np.clip(1 - (dist / np.maximum(w * 1.1, 0.5)) ** 2, 0, 1), 0.5))
    h = np.where(pres, h + (neuf - h) * libre, h).astype(f32); eau = np.where(pres & (e <= 0) & (libre > 0.99), wl, eau).astype(np.int16)
    return h, eau


def quais(h, e_, bras, n1):
    """Vertigny (demande de son équipe, 24/12) : terrasse 4 blocs au-dessus de l'eau des deux côtés de la rivière, place plate de 50 x 40 à l'est, bras mort en creux."""
    v = PL.ZONE["vertigny"]; k = 215; s = (slice(v["z"] + 2048 - k, v["z"] + 2048 + k), slice(v["x"] + 2048 - k, v["x"] + 2048 + k)); zz, xx = np.mgrid[s].astype(f32) - f32(2048)
    w = lisse(205, 160, np.hypot(xx - v["x"], zz - v["z"])); e, g = e_[s], h[s]; eau = np.float32(66 - MER); haut = 70 - MER
    m = np.zeros(h.shape, bool); m[bras[0]] = bras[1]; do = nd.distance_transform_edt(~m[s]).astype(f32)
    rive = eau + 0.10 + (haut - eau) * lisse(0.0, 5.0, e); arm = eau + 0.12 + 0.10 * np.minimum(do, 3) + 0.34 * np.clip(do - 3, 0, None)
    c = np.minimum(np.minimum(rive, arm), haut + 0.5 * n1[s] * lisse(12, 40, e)); sec = (e > 0) & (do > 0)
    neuf = np.where(sec, np.maximum(g, c), g)
    x0, z0, x1, z1 = PLACE; q = np.hypot(np.maximum(np.maximum(x0 - xx, xx - x1), 0), np.maximum(np.maximum(z0 - zz, zz - z1), 0)); t = lisse(9, 0.5, q)
    neuf = np.where(sec, neuf + (haut - neuf) * t, neuf); h[s] = np.where(sec, g + (neuf - g) * np.maximum(w, t), g)


PLACE = (492, 312, 541, 351)                                         # place de Vertigny : y 70, 50 x 40


def etape3(seuil=60000.0):
    e = etape2()
    n = N
    rng = np.random.default_rng(GRAINE + 3)
    brut = R.extraire(e["A"], e["r"], e["mer"], e["h"], seuil, 2.0, SOURCES)
    riv = R.adoucir(brut, rng, 2.0)
    # pas de petit ruisseau perdu dans une ville (sauf Valmont, traversé par sa rivière)
    for k, q in enumerate(riv):
        if q is None: continue
        for v in PL.ZONES:
            if v["id"] in ("valmont", "port"): continue
            a, c = RECT.get(v["id"], (v["r"], v["r"]))
            dd = (np.abs(q["x"] - v["x"]) < a + 10) & (np.abs(q["z"] - v["z"]) < c + 10) if v["id"] in RECT else np.hypot(q["x"] - v["x"], q["z"] - v["z"]) < 0.95 * v["r"]
            if dd.mean() > 0.35 and q["A"].max() < 700000: riv[k] = None; break
    for q in riv:
        if q and q["aval"] is not None and riv[q["aval"][0]] is None: q["aval"] = None
    dire("%d rivières, la plus longue %d blocs" % (sum(q is not None for q in riv), max(len(q["x"]) * 2 for q in riv if q)))
    for q in riv:
        if q and q["aval"] is None: q["w"] = q["w"] * (1 + 1.3 * np.exp(-np.arange(len(q["w"])) * 2 / 110.0) * lisse(3, 7, q["w"].max()))
    ve = PL.ZONE["vertigny"]
    for q in riv:
        if q is None: continue
        g = lisse(230, 150, np.hypot(q["x"] - ve["x"], q["z"] - ve["z"])) * (q["A"] > 60000); q["w"] = np.maximum(q["w"], g * (6.0 + 0.8 * np.sin(np.arange(len(q["x"])) / 17.0)))
    R.niveaux(riv)
    zz, xx = np.mgrid[0:n, 0:n].astype(f32) - f32(2048)
    b = lambda l, o, g, **k: B.champ(n, 1.0, l, GRAINE + g, o, **k)  # noqa: E731
    h, d, des, fal, mor, froid = (agrandir(e[k], n) for k in ("h", "d", "des", "fal", "mor", "froid"))
    des, fal, mor, froid = (np.clip(v, 0, 1) for v in (des, fal, mor, froid)); dire("agrandi")
    PZ = {}
    zw = np.zeros((n, n), f32)
    for q, s, w, x, z in zones(n, b(170.0, 3, 90)): PZ[q["id"]] = (q, s, w); zw[s] = np.maximum(zw[s], w)
    pente = nd.gaussian_filter(np.hypot(*np.gradient(h)), 6)
    # désert : plateaux à gradins, dunes
    ond = 7 * b(150.0, 3, 70); st = 15.0; hn = (h + ond) / st
    k = np.floor(hn); ter = st * (k + lisse(0.34, 0.62, hn - k)) - ond
    m = lisse(0.35, 0.8, des) * lisse(6, 14, h) * (1 - zw)
    h = h * (1 - m) + ter * m
    ang = math.radians(62); ph = (xx * math.cos(ang) + zz * math.sin(ang)) / 58.0 + 1.9 * b(260.0, 3, 71)
    p = ph - np.floor(ph); dune = np.where(p < 0.72, p / 0.72, (1 - p) / 0.28); dune = dune * dune * (3 - 2 * dune)
    h += dune * 6.0 * np.clip(0.5 + 1.6 * b(300.0, 3, 72), 0, 1) * lisse(0.6, 0.95, des) * lisse(0.16, 0.05, pente) * lisse(20, 60, d) * (1 - zw)
    del ph, p, dune, hn, k, ter, m, ond
    # détail : petites bosses, plus fortes sur les pentes ; douces dans les zones
    h += b(52.0, 4, 73, gain=0.50) * (0.9 + 4.5 * np.clip(pente, 0, 0.7)) * lisse(0, 30, d) * (1 - 0.55 * zw)
    for v in PL.HAMEAUX:                                              # hameaux : le relief reste, les bosses s'effacent
        r = v["r"] + 40; i, j = v["z"] + 2048, v["x"] + 2048; s = (slice(i - r - 30, i + r + 30), slice(j - r - 30, j + r + 30))
        w = lisse(r, v["r"] * 0.7, np.hypot(xx[s] - v["x"], zz[s] - v["z"])); h[s] += 0.85 * w * (nd.gaussian_filter(h[s], 17, mode="nearest") - h[s])
    q, s, w = PZ["aerodrome"]; h[s] = h[s] + lisse(0.80, 1.0, w) * (q["y"] - MER - h[s])
    dire("désert et détail")
    # ---------------------------------------------------------------- lacs : calés sur les rivières
    lacs = []
    n1, n2 = b(120.0, 4, 74), b(36.0, 3, 75)
    for x, z, a, c, nom in LACS:
        # recentrage sur la rivière la plus proche
        best = None
        for v in riv:
            if v is None: continue
            t = np.hypot(v["x"] - x, v["z"] - z); i = int(t.argmin())
            if best is None or t[i] < best[0]: best = (float(t[i]), v, i)
        if nom != "camping" and best and best[0] < 170: x, z = float(best[1]["x"][best[2]]), float(best[1]["z"][best[2]])
        x0, z0 = int(x - 1.7 * a + 2048), int(z - 1.7 * c + 2048); s = (slice(z0, int(z + 1.7 * c + 2048)), slice(x0, int(x + 1.7 * a + 2048)))
        m = np.hypot((xx[s] - x) / a, (zz[s] - z) / c) + 0.42 * n1[s] + 0.16 * n2[s] < 0.95
        lab, k = nd.label(m)
        if not k: continue
        m = nd.binary_fill_holes(lab == (np.bincount(lab.ravel())[1:].argmax() + 1))
        niv = []
        for v in riv:
            if v is None: continue
            i, j = np.rint(v["z"] + 2048).astype(int) - z0, np.rint(v["x"] + 2048).astype(int) - x0
            ii = np.flatnonzero((i >= 0) & (j >= 0) & (i < m.shape[0]) & (j < m.shape[1])); ii = ii[m[i[ii], j[ii]]]
            if len(ii): niv.append((v, ii, int(v["n"][ii].min())))
        bord = nd.binary_dilation(m, iterations=6) & ~m
        lv = min(t[2] for t in niv) if niv else int(np.floor(np.percentile(h[s][bord], 8))) - 1
        for v, ii, _ in niv: v["n"][ii] = lv
        lacs.append((s, m, lv, nom)); print("   lac", nom, (int(x), int(z)), "eau y", lv + MER, "rivières", len(niv), "surface", int(m.sum()))
    # bras mort de Vertigny : un ancien méandre en croissant
    cx, cz, la = ve["x"] + 62, ve["z"] - 46, 5.5; s = (slice(cz + 2048 - 60, cz + 2048 + 60), slice(cx + 2048 - 60, cx + 2048 + 60))
    a_ = np.arctan2(zz[s] - cz, xx[s] - cx); rr = 43 * (1 + 0.15 * np.sin(2 * a_ + 0.7) + 0.09 * np.sin(3 * a_ + 2.1)) + 5 * n2[s]; la = la * (0.85 + 0.35 * np.sin(4 * a_ + 1.0)); m = (np.abs(np.hypot(xx[s] - cx, zz[s] - cz) - rr) < la * np.clip(1.25 - np.abs(a_) / 2.4, 0, 1) + 2 * n2[s]) & (np.abs(a_) < 2.3)
    v = min((q for q in riv if q is not None), key=lambda q: np.hypot(q["x"] - cx, q["z"] - cz).min()); lv = int(v["n"][np.hypot(v["x"] - cx, v["z"] - cz).argmin()])
    lacs.append((s, m, lv, "bras mort")); print("   bras mort", (cx, cz), "eau y", lv + MER, "surface", int(m.sum()))
    # ---------------------------------------------------------------- lac de barrage
    ouvrages = {}
    r_ = barrage(h, riv, lacs)
    if r_: ouvrages["barrage"] = r_
    # ---------------------------------------------------------------- rivières
    libre = libres(); hors = libres(marge=(40, 52))
    ident = np.zeros((n, n), np.int32); W, L, PE, LS = [0.0], [0], [0.0], [0.0]
    for q in riv:
        if q is None: continue
        i, j = np.clip(np.rint(q["z"] + 2048).astype(int), 0, n - 1), np.clip(np.rint(q["x"] + 2048).astype(int), 0, n - 1)
        o = len(W); W += q["w"].tolist(); L += q["n"].tolist(); PE += q["pente"].tolist(); LS += nd.gaussian_filter1d(q["n"].astype(float), 11, mode="nearest").tolist()
        v = np.arange(o, o + len(i)); vide = ident[i, j] == 0; ident[i[vide], j[vide]] = v[vide]
    W, L, PE, LS = np.array(W, f32), np.array(L, np.int16), np.array(PE, f32), np.array(LS, f32)
    dist, (ii, jj) = nd.distance_transform_edt(ident == 0, return_indices=True); dist = dist.astype(f32)
    q = ident[ii, jj]; del ii, jj, ident
    w, wl, pe, ws = W[q], L[q].astype(f32), PE[q], LS[q]; del q
    e_ = dist - w * (1 + 0.25 * n2); F = np.clip(7 + 4.2 * w * lisse(0.05, 0.006, pe), 7, 75)
    prof = (1.3 + 0.36 * w) * np.clip(1 - (dist / np.maximum(w * 1.1, 0.5)) ** 2, 0, 1) ** 0.8
    gorge = lisse(0.80, 1.15, nd.gaussian_filter(np.hypot(*np.gradient(h)), 9))
    bl = np.clip((e_ - 1.5) / F, 0, 1); bl = bl * bl * (3 - 2 * bl)
    ec = np.clip(e_, 0, None); rive = 0.125 * ec + 0.05 * np.clip(ec - 3, 0, None)                       # un huitième par bloc au bord
    wt = wl + (ws - wl) * lisse(1.0, 12.0, e_) * libre; del ws
    plaine = wt + np.minimum(rive, 0.9 + 0.045 * ec)
    h = np.where((e_ > 0) & (e_ < 95), np.minimum(h, wt + rive + mix(0.52, 1.9, gorge) * np.clip(ec - 4.0, 0, None)), h)
    h = np.where(e_ < F + 2, np.where(e_ > 0, plaine + (h - plaine) * bl, wl - np.maximum(prof, 0.6)), h).astype(f32)
    eau = np.where(e_ <= 0, wl, -99).astype(np.int16)
    axe = 1.6 * nd.gaussian_filter(((np.hypot(*np.gradient(nd.gaussian_filter(dist, 1.6))) < 0.94) & (e_ > 8) & (e_ < 95)).astype(f32), 4) * libre       # crête trop droite entre deux versants : adoucie
    h = (h + (nd.gaussian_filter(h, 6) - h) * np.clip(axe * 3.5, 0, 1)).astype(f32); del axe, wt
    for x, z, r in LISSER: s = (slice(z + 2048 - r, z + 2048 + r), slice(x + 2048 - r, x + 2048 + r)); h[s] += (nd.gaussian_filter(h[s], 5, mode="nearest") - h[s]) * lisse(r, r * 0.6, np.hypot(xx[s] - x, zz[s] - z)) * hors[s]
    del plaine, bl, F, prof, pe, rive, ec, gorge; dire("rivières creusées")
    for s, m, lv, nom in lacs:
        s, m = elargir(s, m)
        di, do = nd.distance_transform_edt(m), nd.distance_transform_edt(~m)
        g = np.clip((do - 1.5) / 42, 0, 1); g = g * g * (3 - 2 * g)
        hs = h[s]; pl = lv + 0.10 * np.minimum(do, 9) + 0.05 * np.clip(do - 9, 0, None); cours = eau[s] > -90
        hs = np.where(~m & ~cours, np.minimum(hs, lv + 0.12 * do + (0.62 if nom != "barrage" else 1.15) * np.clip(do - 5, 0, None)), hs)
        h[s] = np.where(m, lv - np.clip(0.8 + 0.22 * di, 0.8, 11), np.where(cours, hs, pl + (hs - pl) * g)); ea = eau[s]; ea[m] = lv; eau[s] = ea
    # ---------------------------------------------------------------- hors des zones gelées : sources qui s'amincissent, cratères de la zone morte
    quais(h, e_, next((s, m) for s, m, _, nom in lacs if nom == "bras mort"), n1)
    filets = R.tetes(e, brut, riv, h, libre); h, eau = ruisseaux(h, eau, filets, n2, libre)
    print("  ", len(filets), "ruisseaux en tête,", sum(len(q["x"]) for q in filets), "blocs")
    rg = np.random.default_rng(GRAINE + 95); trous = []; crat = np.zeros((n, n), f32); n3 = b(40.0, 3, 94)
    for _ in range(1500):
        x, z = rg.uniform(480, 1750), rg.uniform(780, 1700); i, j = int(z) + 2048, int(x) + 2048; r = float(rg.choice([5, 6, 7, 9, 11, 14], p=[.2, .25, .2, .17, .12, .06])); k = int(3 * r)
        s = (slice(i - k, i + k), slice(j - k, j + k))
        if mor[i, j] < 0.55 or d[i, j] < 45 or libre[s].min() < 0.999 or (eau[s] > -90).any() or any(math.hypot(x - a, z - c) < 40 + 3 * q for a, c, q in trous): continue
        trous.append((x, z, r)); t = np.hypot(xx[s] - x, zz[s] - z) / r * (1 + 0.25 * n3[s])
        h[s] += -0.30 * r * np.clip(1 - t * t, 0, 1) + 0.10 * r * np.exp(-((t - 1.12) / 0.28) ** 2); crat[s] = np.maximum(crat[s], lisse(1.5, 0.6, t))
        if len(trous) >= 40: break
    print("  ", len(trous), "cratères")
    # ---------------------------------------------------------------- côte
    larg = np.clip(30 + 60 * b(340.0, 3, 76), 9, 60) * (1 - lisse(0.35, 0.75, fal)) + 2.0
    t = lisse(0, 1, d / larg); terre = d > 0; lit = eau > -90
    h = np.where(terre & ~lit, np.where(t < 1, 0.15 + (h - 0.15) * t, h), h)
    ad = -d
    fond = -(0.9 + 4.5 * lisse(0.4, 0.8, fal) + np.where(ad < 95, 0.105 * ad, 10 + 0.075 * (ad - 95)) + 1.6 * b(70.0, 4, 77)); fond = np.clip(fond, -34, -1)
    la = PL.ZONE["labo"]; g = lisse(150, 70, np.hypot(xx - la["x"], zz - la["z"])); fond = fond + g * (la["y"] - MER - 1 - fond)
    pf = PL.ZONE["plateforme"]; g = lisse(120, 60, np.hypot(xx - pf["x"], zz - pf["z"])); fond = fond + g * (np.minimum(fond, -26) - fond)
    h = np.where(terre, h, fond).astype(f32)
    eau = np.where(terre, eau, 0).astype(np.int16); dire("côte")
    # une berge pleine partout : la terre qui touche une eau plus haute qu'elle est relevée
    haute = nd.maximum_filter(np.where(eau > -90, eau, -99), 3); q = (eau < -90) & (haute > -90); h[q] = np.maximum(h[q], haute[q] + 0.02)
    o = dict(h=h, eau=eau, d=d, des=des, fal=fal, mor=mor, froid=froid, e=e_.astype(f32), larg=larg.astype(f32), zw=zw, crat=crat, libre=libre)
    return o, riv + filets, ouvrages


def clairieres(h):
    """1 partout, 0 dans des clairières de 26 à 50 blocs, une par carré de 150, à l'endroit le plus plat : les joueurs y posent leurs bases."""
    rg = np.random.default_rng(GRAINE + 97); o = np.ones((N, N), f32); b_ = B.champ(N, 1.0, 34.0, GRAINE + 98, 3)
    bosse = np.sqrt(np.clip(nd.uniform_filter(h * h, 27) - nd.uniform_filter(h, 27) ** 2, 0, None))
    for i in range(0, N, 150):
        for j in range(0, N, 150):
            z, x = i + rg.integers(20, 130, 12), j + rg.integers(20, 130, 12); r = rg.uniform(13, 25); k = (z < N - 60) & (x < N - 60) & (z > 60) & (x > 60)
            if not k.any(): continue
            z, x = z[k], x[k]; q = int(bosse[z, x].argmin()); z, x = int(z[q]), int(x[q]); s = (slice(z - 50, z + 50), slice(x - 50, x + 50)); zz, xx = np.mgrid[s].astype(f32)
            o[s] = np.minimum(o[s], lisse(r - 5, r + 9, np.hypot(xx - x, zz - z) + 16 * b_[s]))
    return o


def matieres(o, y):
    """Matière, biome, forêt, essence de chaque colonne. y : dernier bloc plein (0 = mer). Un seul bloc par nappe ; roche nue seulement sur de vraies parois."""
    h, d, eau = o["h"], o["d"], o["eau"]
    b = lambda l, oc, g, **k: B.champ(N, 1.0, l, GRAINE + g, oc, **k)  # noqa: E731
    g = nd.uniform_filter(np.hypot(*np.gradient(h)), 3).astype(f32); gm = np.hypot(*np.gradient(nd.gaussian_filter(h, 6))).astype(f32)        # pente ici ; pente du versant
    br, mo = b(26.0, 4, 80), b(170.0, 4, 81)
    froid = o["froid"] + 0.3 * br > 0.5; des = o["des"] + 0.30 * br + 0.2 * mo
    mo2 = o["mor"] + 0.55 * br + 0.35 * mo; mort = mo2 > 0.62; friche = (mo2 > 0.16) & ~mort & (o["mor"] > 0.04)
    H = nd.gaussian_filter(h, 22); gz_, _ = np.gradient(H); creux = nd.gaussian_filter(h, 70) - H
    sec = 0.55 * b(520.0, 3, 86) - 3.2 * np.clip(gz_, -0.08, 0.08) - 0.018 * np.clip(creux, -9, 9) + 0.0016 * np.clip(o["e"], 0, 130) - 0.12; del H, gz_, creux
    terre = d > 0
    # forêt : taches larges, clairières, jamais dans les zones, moins haut en montagne ; les corniches portent des arbres
    fo = lisse(-0.10, 0.16, b(330.0, 4, 82) + 0.10 * lisse(20, 60, h) + 0.05) * (0.65 + 0.6 * np.clip(b(60.0, 3, 83) + 0.45, 0, 1))
    ma = PL.ZONE["marbois"]; c_ = np.arange(N, dtype=f32) - f32(2048); dma = np.hypot(c_[None, :] - f32(ma["x"]), c_[:, None] - f32(ma["z"]))
    fo = np.maximum(fo, 0.95 * lisse(520, 300, dma) * lisse(1.3, 0.8, gm))
    fo *= lisse(1.5, 0.95, gm) * lisse(112, 84, h) * (1 - o["zw"]) * lisse(3, 12, d) * lisse(0.8, 6, o["e"])
    fo *= clairieres(h); fo = np.where(des > 0.5, 0.0, fo); fo = np.where(mort, np.maximum(fo * 0.6, 0.22), fo)
    m = np.full((N, N), MA.HERBE, np.uint8)
    m[(fo > 0.35) & (o["e"] > 0) & (o["e"] < 14) & (gm < 0.6) & (b(38.0, 3, 101) + 0.10 * br > 0.14)] = MA.MOUSSE   # mousse : seulement dans les creux boisés, au bord des ruisseaux                      # la litière est posée par vegetation.py, au pied des arbres
    m[(sec + 0.16 * br > 0.13) & (fo < 0.35)] = MA.HERBE_SECHE
    nu = h + 34 * br + 22 * mo > 85; m[nu] = MA.ROCHE                                      # haute montagne : roche, puis neige
    m[(h + 30 * br + 16 * mo > 112) | ((h + 34 * br + 22 * mo > 101) & (gm < 0.75))] = MA.NEIGE
    q = des > 0.5; m[q] = MA.SABLE; m[q & (mo + 0.6 * br > 0.12)] = MA.SABLE_TASSE
    m[q & (o["e"] > 0) & (o["e"] < 4 + 11 * np.clip(br + 0.7 * mo + 0.32, 0, 1)) & (gm < 0.8)] = MA.HERBE_SECHE       # ruban d'herbe le long des rivières du désert
    pr_ = np.isin(m, (MA.HERBE, MA.HERBE_SECHE, MA.MOUSSE)); m[mort & pr_] = MA.HERBE_MORTE
    ta, tb = b(165.0, 4, 88), b(105.0, 4, 89)                              # brûlis et cendre par grandes taches douces
    m[mort & pr_ & (ta + 0.15 * br > 0.17)] = MA.TERRE; m[mort & pr_ & (tb - 0.4 * ta + 0.12 * br > 0.235)] = MA.GRAVIER
    m[mort & pr_ & (o["crat"] + 0.5 * br > 0.45)] = MA.TERRE; m[mort & pr_ & (o["crat"] + 0.5 * br > 0.92)] = MA.GRAVIER
    fr = friche & pr_ & ~mort; m[fr] = MA.HERBE_SECHE; t = ta + 0.15 * br; m[fr & (t + 0.10 * mo2 > 0.22)] = MA.TERRE; m[fr & (tb - 0.4 * ta > 0.29)] = MA.GRAVIER; m[fr & (mo2 + 0.5 * ta > 0.50) & (m == MA.HERBE_SECHE)] = MA.HERBE_MORTE
    m[froid & terre] = MA.NEIGE
    # parois : roche nue ; une seule roche par banc, en grandes veines horizontales
    brune = np.where(o["falaise"] > 0.3, o["banc"] % 3 == 0, np.floor((h + 9 * mo) / 9.0) % 3 == 0)
    paroi = terre & (g > 1.6) & (o["falaise"] < 0.35); m[paroi] = np.where(des[paroi] > 0.5, MA.GRES, MA.FALAISE)
    pied = terre & (o["pied"] > 0.42) & (m != MA.NEIGE) & (des < 0.5); m[pied & (br > -0.06)] = MA.GRAVIER; m[pied & (br <= -0.06) & (br > -0.20)] = MA.ROCHE       # éboulis
    ys = np.where(eau > -90, eau, y); chute = y - nd.minimum_filter(ys, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); bord = terre & (eau < -90) & (chute >= 3); del ys
    herbes = np.isin(m, (MA.HERBE, MA.HERBE_SECHE, MA.MOUSSE, MA.HERBE_MORTE, MA.TERRE, MA.LITIERE))
    m[bord & herbes] = np.where(brune[bord & herbes], MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_HERBE); n_ = bord & (m == MA.NEIGE); m[n_] = np.where(brune[n_], MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_NEIGE)
    m[bord & np.isin(m, (MA.SABLE, MA.SABLE_TASSE))] = MA.CORNICHE_SABLE; m[bord & (m == MA.GRAVIER)] = MA.ROCHE
    m[brune & np.isin(m, (MA.ROCHE, MA.FALAISE))] = MA.ROCHE_BRUNE
    pl = terre & (d < o["larg"] * (0.75 + 0.8 * br)) & (h < 3.6) & (o["fal"] < 0.62) & ~froid & ~bord; m[pl] = MA.SABLE
    m[~terre] = MA.SABLE; m[~terre & (h < -9 + 6 * br)] = MA.GRAVIER; m[~terre & (o["fal"] > 0.6) & (d > -40)] = MA.GALETS
    lit = terre & (eau > -90); m[lit] = MA.GRAVIER; m[lit & (br > 0.05)] = MA.SABLE; m[lit & (h > eau - 1.6)] = MA.GALETS
    e = o["e"]; bd = terre & ~lit & (e > 0) & np.isin(m, (MA.HERBE, MA.HERBE_SECHE, MA.MOUSSE)); k = b(75.0, 3, 87)
    m[bd & (e < 1.4 + 3.2 * np.clip(2.4 * k + 0.45, 0, 1) + 0.6 * br) & (k > -0.10) & (g < 0.7)] = MA.SABLE; m[bd & (e < 1.4 + 2.8 * np.clip(-2.4 * k, 0, 1) + 0.6 * br) & (k <= -0.10) & (g < 0.9)] = MA.GALETS        # longues plages de sable ou de galets, jamais en damier
    # essences : pins et sapins en altitude et au nord-ouest, bouleaux par taches, feuillus en plaine, saules au bord de l'eau
    alt = h + 26 * mo; es = np.full((N, N), 1, np.uint8)
    es[b(210.0, 3, 84) > 0.13] = 2; es[b(260.0, 3, 85) > 0.10] = 5
    es[alt > 34] = 3; es[alt > 52] = 4; es[dma < 470 + 200 * mo] = 4
    es[(e < 14 + 10 * br) & (e > 0) & (h < 45)] = 9
    es[des > 0.5] = 7; es[mort] = 6; es[froid] = 8; es[~terre | lit | (fo < 0.02)] = 0
    bi = np.full((N, N), 4, np.uint8)
    bi[fo > 0.25] = 5; bi[(fo > 0.25) & (es == 2)] = 6
    bi[des > 0.5] = 8; bi[(des > 0.28) & (des <= 0.5)] = 9; bi[(m == MA.HERBE_SECHE) & (des <= 0.28)] = 15; bi[mort | (m == MA.HERBE_MORTE)] = 14
    bi[lit] = 3; bi[pl] = 2; bi[~terre] = 0; bi[~terre & (h < -22)] = 1
    fro = o["froid"] > 0.5; bi[fro & terre] = 10; bi[fro & terre & (d < 14)] = 11; bi[q & (m == MA.HERBE_SECHE)] = 9
    return m, bi, (np.clip(fo, 0, 1) * 255).astype(np.uint8), es


def finir(o):
    """Hauteurs entières et couches fines (huitièmes) : (y, n, eau) au-dessus de la mer."""
    h = o["h"]; terre = o["d"] > 0; eau = o["eau"]; ga = o["falaise"]; g = nd.uniform_filter(np.hypot(*np.gradient(h)), 3).astype(f32)
    doux = nd.gaussian_filter(h, 1.3); k = lisse(1.1, 0.5, g) * (1 - lisse(0.05, 0.3, ga)); lisse_ = h + (doux - h) * k
    lisse_ = np.where((eau > -90), h, lisse_)
    S = lisse_
    y = np.floor(S).astype(np.int16); fr = S - y
    n = np.floor(fr * 8 + 0.5).astype(np.int16); y[n == 8] += 1; n[n == 8] = 0
    raide = (g > 1.0) & (ga < 0.35)
    y = np.where(raide, np.floor(S + 0.5), y).astype(np.int16); n[raide] = 0
    sous = eau > -90; y = np.where(sous, np.minimum(np.floor(S + 0.5), eau - 1), y).astype(np.int16); n[sous] = 0
    y = np.where(terre & ~sous, np.maximum(y, 0), y).astype(np.int16)
    # berge : jamais plus basse que l'eau voisine
    haute = nd.maximum_filter(np.where(sous, eau, -99), footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); q = ~sous & (haute > y); y[q] = haute[q]; n[q] = 0
    return y, n.astype(np.uint8), np.where(sous, eau + MER, -99).astype(np.int16)


COUL = np.array([(0.36, 0.49, 0.23), (0.50, 0.52, 0.28), (0.44, 0.34, 0.24), (0.52, 0.49, 0.45), (0.50, 0.49, 0.47), (0.82, 0.74, 0.55), (0.93, 0.95, 0.99), (0.76, 0.62, 0.42), (0.30, 0.40, 0.19), (0.38, 0.36, 0.25),
                 (0.74, 0.65, 0.46), (0.47, 0.42, 0.25), (0.56, 0.56, 0.54), (0.75, 0.86, 0.95), (0.47, 0.46, 0.45), (0.30, 0.42, 0.16), (0.45, 0.41, 0.38), (0.42, 0.47, 0.32), (0.40, 0.43, 0.30), (0.80, 0.82, 0.85), (0.76, 0.77, 0.79), (0.74, 0.62, 0.43)], f32)


def empreinte(T, libre=None):
    """Écrit terrain/empreinte.txt et prévient si le terrain, ou les zones gelées, ont changé."""
    import hashlib
    q = lambda *a: hashlib.sha256(b"".join(np.ascontiguousarray(v).tobytes() for v in a)).hexdigest()  # noqa: E731
    f = ICI / "empreinte.txt"; av = dict(l.split(" = ") for l in f.read_text().splitlines() if " = " in l) if f.exists() else {}
    g = libres() < 1e-6 if libre is None else libre < 1e-6
    ne = {"h, n, eau (toute l'île)": q(T["h"], T["n"], T["eau"]), "h, n, eau (zones gelées)": q(T["h"][g], T["n"][g], T["eau"][g]), "matières, biomes, forêts": q(T["mat"], T["bio"], T["foret"], T["essence"])}
    for k, v in ne.items():
        if k in av and av[k] != v: print("ATTENTION : empreinte changée :", k)
    f.write_text("\n".join("%s = %s" % c for c in ne.items()) + "\n")
    return ne


def rendu(T, nom="rendu_dessus", taille=1800, cercles=False):
    """Image vue de haut, calculée par bandes (peu de mémoire)."""
    ton = np.array([(0.36, 0.49, 0.23), (0.25, 0.38, 0.14), (0.38, 0.50, 0.22), (0.20, 0.32, 0.17), (0.15, 0.27, 0.16), (0.23, 0.36, 0.15), (0.36, 0.30, 0.24), (0.40, 0.48, 0.24), (0.60, 0.68, 0.68), (0.33, 0.45, 0.22)], f32)
    o = np.zeros((N, N, 3), np.uint8)
    for u in range(0, N, 512):
        s0, s1 = max(0, u - 2), min(N, u + 514); k = slice(u - s0, u - s0 + 512)
        h = T["h"][s0:s1].astype(f32) + T["n"][s0:s1] / f32(8); eau = T["eau"][s0:s1]; ea = eau > -90
        s = ombre(np.where(ea, eau, h).astype(f32), 1.0, haut=1.5).astype(f32)[k]; h, eau, ea = h[k], eau[k], ea[k]
        f = T["foret"][u:u + 512].astype(f32)[..., None] / f32(255) * f32(0.75); c = COUL[T["mat"][u:u + 512]]; c = c * (1 - f) + ton[T["essence"][u:u + 512]] * f
        im = c * (f32(0.30) + f32(0.98) * s[..., None]); p = np.clip((eau - h) / 26, 0, 1)[..., None].astype(f32)
        w = np.array([0.36, 0.60, 0.66], f32) * (1 - p) + np.array([0.09, 0.23, 0.42], f32) * p
        o[u:u + 512] = (np.clip(np.where(ea[..., None], w * f32(0.78) + im * f32(0.22) * (1 - p), im), 0, 1) * 255).astype(np.uint8)
    a = Image.fromarray(o)
    if not cercles: a.save(CACHE / (nom + "_1.png"))
    r = a.resize((taille, taille), Image.LANCZOS)
    if cercles: r = noms(r, taille / 4096)
    r.save(ICI / (nom + ".jpg"), quality=92)


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    if "refaire" in sys.argv: etape1(True)
    if "refaire" in sys.argv or "etape2" in sys.argv: etape2(True)
    if "matieres" in sys.argv:                                           # matières, forêts et biomes seulement : le relief gardé
        o = {f.stem: np.load(f, mmap_mode="r") for f in sorted((CACHE / "relief").glob("*.npy"))}; riv = pickle.load(open(CACHE / "rivieres.pkl", "rb")); ouvrages = None
    else:
        o, riv, ouvrages = etape3(); (CACHE / "relief").mkdir(exist_ok=True)
        for k in list(o): np.save(CACHE / "relief" / (k + ".npy"), o.pop(k))      # relu sans être chargé en entier : moins de 2 Go
        o = {f.stem: np.load(f, mmap_mode="r") for f in sorted((CACHE / "relief").glob("*.npy"))}
    import gradins as GR, voies as VO
    GR.gradins(o, VO.lire()); dire("falaises : %.1f %% des terres" % (100 * (o["falaise"][o["d"] > 0] > 0.3).mean()))
    y, n, eau = finir(o); m, bi, fo, es = matieres(o, y); dire("matières"); n[(m == MA.GLACE) | (m == MA.FALAISE)] = 0; y = (y + MER).astype(np.int16)
    T = dict(h=y, n=n, eau=eau, mat=m, bio=bi, foret=fo, essence=es)
    from bord import bord_de_carte, combler, nappes, parois, pointes
    print("   bord de la carte :", bord_de_carte(T), "colonnes de fond marin raccordées ; trous", combler(T), "; pointes", pointes(T), "; parois (gardées, isolées)", parois(T)); print("   sol (cases changées, seules avant, après)", nappes(T, o["crat"]))
    np.savez_compressed(ICI / "terrain.npz", **T); pickle.dump(riv, open(CACHE / "rivieres.pkl", "wb"))
    import json
    if ouvrages is not None: json.dump(ouvrages, open(ICI / "ouvrages.json", "w"), indent=1)
    empreinte(T, o["libre"])
    dire("terrain.npz : sommet y %d, terre %.1f %%" % (y.max(), 100 * (o["d"] > 0).mean()))
    del o; rendu(T); rendu(T, "rendu_zones", 1800, True)
    dire("images ; mémoire au plus %s" % next(l.split(":")[1].strip() for l in open("/proc/self/status") if l.startswith("VmHWM")))
