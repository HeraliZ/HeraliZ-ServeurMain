"""Falaises en marches toutes droites (gradins.py, déblais des routes) rendues naturelles : bancs de roche qui montent, descendent et se rejoignent, vires herbeuses, couloirs d'éboulis au
pied, roche grise et roche brune mêlées, un peu de lierre.
    habiller(T, poses, extra, volume) -> points [n, 4]   appelé par assembler.py une fois tout posé : change h, n et mat sur place, seulement sur les grands murs (5 blocs de haut, 20 de long) qui se
    voient d'une route ou d'un lieu ; rien ne bouge sous une construction, une voie ou un objet, ni juste à côté ; jamais au bord de l'eau, à la carrière, au silo ou au barrage. terrain.npz ne change pas."""
import numpy as np
from scipy import ndimage as nd

import bord
import matieres as MA
import plan as PL

ACTIF = True                                                          # False : les murs restent comme avant
O = 2048; f32 = np.float32; CROIX = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool); C8 = np.ones((3, 3), bool)
CORNICHES = (MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE); NUES = (MA.GRES, MA.FALAISE, MA.ROCHE_BRUNE) + CORNICHES
DURS = NUES + (MA.GLACE,); VERTS = (MA.HERBE, MA.HERBE_SECHE, MA.HERBE_MORTE, MA.MOUSSE, MA.LITIERE)
INTACTS = ("carriere", "silo", "barrage", "mine", "vertigny")           # leurs murs sont voulus
VUE = 70                                                              # un mur se voit d'une voie ou d'un bâtiment à cette distance au plus
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # noqa: E704


def chute(h, eau):
    """Hauteur du plus grand à-pic qui part de chaque case (0 dans l'eau)."""
    s = np.where(eau > -90, np.maximum(h, eau), h).astype(np.int32); return np.where(eau > -90, 0, h - nd.minimum_filter(s, footprint=CROIX))


def grands(h, eau, haut=5, long_=20):
    """Cases des murs de `haut` blocs et plus, d'un seul tenant sur `long_` cases et plus."""
    lab, _ = nd.label(chute(h, eau) >= haut, C8); t = np.bincount(lab.ravel()); t[0] = 0; return (t >= long_)[lab]


def places(T, poses, extra, volume):
    """(ce qui ne bouge pas, hauteur sous laquelle le sol ne descend pas : dessus des salles enterrées, d'où l'on voit, bouche du passage : on peut tailler le mur juste derrière elle)."""
    oc = T["occupe"]; pris = (oc > 0) & (oc != 3); toit = np.full(oc.shape, -99, np.int16); voir = np.isin(oc, (1, 2, 4, 5)); bouche = np.zeros(oc.shape, bool)
    for p in poses:
        a, b = p["z"] + O, p["x"] + O; s = np.s_[max(0, a):a + p["p"], max(0, b):b + p["l"]]; voir[s] = True
        if p["nom"] != "chateau_passage": pris[s] = True; continue
        v = volume(p["nom"], p["graine"], p["quarts"], p["opts"]); q = v.a != 0; s = np.s_[a:a + v.p, b:b + v.l]; haut = np.where(q.any(0), q.shape[0] - 1 - q[::-1].argmax(0) - v.cave + p["y"], -99)      # passage : seulement sa bouche et ce qui affleure
        g = np.s_[a - 3:a + v.p + 3, b - 3:b + v.l + 3]; pris[g] &= oc[g] < 8
        bouche[s] = (haut > -90) & (haut >= T["h"][s] - 3); toit[s] = np.where(haut > -90, haut + 3, -99)
    e = np.asarray(extra, np.int64).reshape(-1, 4); x, z = e[:, 0] + O, e[:, 2] + O; k = (x >= 0) & (z >= 0) & (x < 4096) & (z < 4096); pris[z[k], x[k]] = True; bouche &= ~pris
    return pris | bouche, toit, voir, bouche


def habiller(T, poses, extra, volume, graine=77, dire=print):
    if not ACTIF: return np.zeros((0, 4), np.int64)
    pris, toit, voir, bouche = places(T, poses, extra, volume); mur = grands(T["h"], T["eau"]); avant = int(mur.sum()); c = np.arange(4096, dtype=f32) - O; voie = np.isin(T["occupe"], (1, 2, 4, 5))      # voies : le pied des murs n'avance pas à moins de 2 cases d'une route
    for q in list(PL.ZONES) + list(PL.LIEUX):
        if q["id"] in INTACTS or q["id"].startswith(INTACTS): mur &= np.hypot(c[None, :] - q["x"], c[:, None] - q["z"]) > q["r"] + 30
    des = np.isin(T["bio"], (8, 9)); mur &= ~des; pris |= des               # désert : ses falaises de grès restent, le grès taillé ainsi ferait des colonnes
    mur &= nd.distance_transform_edt(T["eau"] < -90) > 5                  # les falaises de la côte et les berges restent comme elles sont
    lab, _ = nd.label(mur, C8); pres = nd.minimum(nd.distance_transform_edt(~voir), lab, np.arange(lab.max() + 1)) if lab.max() else np.zeros(1); bon = pres <= VUE; bon[0] = False; mur = bon[lab] & (np.bincount(lab.ravel()) >= 12)[lab]
    lab, k = nd.label(nd.distance_transform_edt(~mur) <= 11, C8); pts = []; faits = []
    for i, w in enumerate(nd.find_objects(lab), 1):
        s = tuple(slice(max(0, a.start - 14), min(4096, a.stop + 14)) for a in w); r = naturel({k_: T[k_][s] for k_ in ("h", "n", "eau", "mat")}, mur[s] & (lab[s] == i), pris[s], bouche[s], voie[s], toit[s], (graine, s[1].start, s[0].start), lab[s] == i); faits.append((r[0], s[1].start - O, s[0].start - O))
        if len(r[1]): pts.append(r[1] + np.array([s[1].start - O, 0, s[0].start - O, 0]))
    dire("murs droits : %d cases sur l'île, %d visibles d'une voie ou d'un lieu (%d endroits), %d cases reprises ; reste %d" % (avant, int(mur.sum()), k, sum(q[0] for q in faits), int((grands(T["h"], T["eau"]) & nd.binary_dilation(mur, C8, iterations=8)).sum())))
    return np.concatenate(pts).astype(np.int64) if pts else np.zeros((0, 4), np.int64)


def naturel(t, mur, pris, bouche, voie, toit, graine, dans):
    """Un endroit : t : tableaux découpés (h, n, eau, mat), changés sur place. Renvoie (cases changées, points de lierre [x, y, z, bloc] depuis le coin de la découpe)."""
    h, n, eau, m = t["h"], t["n"], t["eau"], t["mat"]; F = h.shape; al = np.random.default_rng(graine); sec = eau < -90

    def B(p):
        q = nd.gaussian_filter(al.normal(size=F).astype(f32), p / 3.0); return np.clip(q / (2.0 * q.std() + 1e-9), -1.2, 1.2)
    y = h + n / f32(8)
    dv, (iz, ix) = nd.distance_transform_edt(~voie, return_indices=True) if voie.any() else (np.full(F, 999.0), np.zeros((2,) + F, int)); hv = h[iz, ix].astype(f32) if voie.any() else np.full(F, -99.0); domine = (dv < 25) & (y > hv + 2.5)
    monte = lisse(1.0, 4.2, nd.distance_transform_edt(~pris)) * lisse(1.5, 4.0, dv); baisse = lisse(1.0, 4.2, nd.distance_transform_edt(~(pris & ~bouche & ~voie))) * np.where(domine, lisse(1.0, 2.6, dv), lisse(1.0, 4.2, dv))      # un mur qui domine une route est taillé jusqu'au pied, en banquettes ; sous une route, rien n'est creusé
    W0 = lisse(10, 4, nd.distance_transform_edt(~mur)) * lisse(3, 10, nd.distance_transform_edt(sec)) * dans
    S = nd.gaussian_filter(y, 4.0); S = S - np.maximum(0, S - (hv + 1.35 * np.maximum(0, dv - 1.2))) * domine * lisse(15, 8, dv); K = 9.0;      # déblai d'une route : la pente repart de la route, à recul
    S0 = float(np.median(S)); ph = 0.85 * B(26) + 0.42 * B(11); u = (S - S0) / K + ph; k = np.floor(u); fr = u - k
    r0 = np.clip(0.40 + 0.22 * B(14), 0.10, 0.62); rl = np.clip(0.13 + 0.17 * B(9), 0.05, 0.32); vire = np.clip(0.05 + 0.17 * B(11), 0.0, 0.24); part = np.clip(0.5 + 0.3 * B(13), 0.25, 0.8); a = 0.28
    f2 = fr + 0.17 * B(6.5) + 0.12 * B(3.2)                                  # le mur avance et recule d'un ou deux blocs, et se coupe en deux bancs séparés par une vire étroite
    mont = part * lisse(0, 1, (f2 - r0) / rl) + (1 - part) * lisse(0, 1, (f2 - r0 - rl - vire) / rl); mont = np.maximum(mont, lisse(0.93, 1.0, fr)); Y = S0 + K * (k + a * fr + (1 - a) * mont - 0.6 * ph)
    roc = (f2 > r0 - 0.08) & (f2 < r0 + 2 * rl + vire + 0.08); Y = Y + np.where(roc, 0.9 * B(5.5) + 0.8 * B(2.8), 0.4 * B(6))                  # bord et face ébréchés
    cou = lisse(0.50, 0.95, B(17)); Y = Y + (S + 0.8 * B(5) - Y) * 0.8 * cou                                                            # couloirs : le mur s'interrompt en pente raide
    W = W0 * np.where(Y > y, monte, baisse);
    v = np.maximum(np.maximum(y + (Y - y) * W, np.where(domine, np.minimum(y, hv + 0.35 * dv), -99)), np.where(toit > -90, np.minimum(toit, y), -99)); q = np.floor(v * 8 + 0.5).astype(int); chg = (W > 0.02) & sec & ~pris & (q != np.floor(y * 8 + 0.5).astype(int)); h[chg] = (q >> 3)[chg]; n[chg] = (q & 7)[chg]
    V4 = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool); hs = np.where(sec, h, eau); g = chg & (hs - nd.maximum_filter(hs, footprint=V4) >= 2); h[g] = nd.maximum_filter(hs, footprint=V4)[g] + 1; n[g] = 0                    # ni colonne d'une case, ni trou d'une case
    hs = np.where(sec, h, eau); g = chg & (nd.minimum_filter(hs, footprint=V4) - hs >= 2); h[g] = nd.minimum_filter(hs, footprint=V4)[g]; n[g] = 0
    # ---- matières : roche nue ou coiffée d'herbe sur les à-pics, éboulis au pied, sol du lieu sur les vires
    z = (W > 0.10) & sec & ~pris; ch = chute(h, eau); mou = sec & ~np.isin(m, NUES + (MA.GALETS, MA.GRAVIER, MA.ROCHE)) & (m < 40)
    if not mou.any(): mou = sec & (m < 40)
    i = nd.distance_transform_edt(~mou, return_distances=False, return_indices=True); proche = nd.distance_transform_edt(~mou) < 9; sol = np.where(np.isin(m, NUES), np.where(proche, m[i[0], i[1]], MA.GRAVIER), m)
    raide = z & (ch >= 3); lb, _ = nd.label(ch >= 3, C8); raide &= (np.bincount(lb.ravel()) >= 4)[lb]; dessus = nd.maximum_filter(h, footprint=CROIX) - h; plat = dessus <= 1; gris = B(13) + 0.40 * np.where(k % 2 == 0, 1, -1) + 0.45 * B(4) > 0.0; neige, sable = sol == MA.NEIGE, np.isin(sol, (MA.SABLE, MA.SABLE_TASSE, MA.GRES)); vert = np.isin(sol, VERTS)
    nue = np.where(gris, MA.FALAISE, MA.ROCHE_BRUNE); coif = np.where(neige, np.where(gris, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE), np.where(vert, np.where(gris, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE), nue))
    pied = nd.maximum_filter(np.where(raide, h, -99), 5) >= h + 3; ebou = z & ~raide & ((pied & (B(7) > 0.0)) | ((cou > 0.45) & (B(6) > 0.1) & (dessus >= 1)))
    m[z] = sol[z]; m[ebou] = np.where(sable, MA.SABLE_TASSE, np.where(neige & (B(5) > 0), MA.NEIGE, MA.GALETS))[ebou]; m[raide] = np.where(plat & (B(5) > -0.8), coif, nue)[raide]; n[raide & ~plat] = 0
    g = bord.sans_case_seule(m.copy(), sec); q = z & ~raide & ~np.isin(g, DURS); m[q] = g[q]                                              # pas de caillou ou de brin d'herbe isolé
    # ---- lierre : quelques rideaux accrochés au bord des vires herbeuses, un à cinq blocs vers le bas
    pts = []; tou = B(8) > 0.75; tir = al.random(F)
    if vert.any():
        import blocs
        for dz, dx, face in ((0, 1, "west"), (0, -1, "east"), (1, 0, "north"), (-1, 0, "south")):
            bas = np.roll(np.roll(h, -dz, 0), -dx, 1); g = raide & tou & vert & (h - bas >= 4) & (tir < 0.55); g[:2] = g[-2:] = False; g[:, :2] = g[:, -2:] = False; num = blocs.ID("minecraft:vine[%s=true]" % face)
            for a_, b_ in zip(*np.nonzero(g)):
                if pris[a_ + dz, b_ + dx] or eau[a_ + dz, b_ + dx] > -90: continue
                for y_ in range(int(h[a_, b_]), max(int(bas[a_, b_]) + 1, int(h[a_, b_]) - 1 - int(tir[a_, b_] * 9)), -1): pts.append((b_ + dx, y_, a_ + dz, num))
    return int(chg.sum()), np.array(pts, np.int64).reshape(-1, 4)
