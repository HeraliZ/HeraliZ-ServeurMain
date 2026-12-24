"""Montage d'une tenue : relevé du relief, couleurs, ombres, texture unique, fichiers du jeu (armor/<tenue>/<pièce>.json + texture)."""
import ctypes, json, math, os, sys, time
import numpy as np
from PIL import Image
from coupe import L, _p, F, Piece, Facette, PARTIES, PIVOT, bruit, norm
import matieres as mt
from matieres import M, hx, lisse, mix

NOIR = M(mt.uni("#101113"), usure=0, crasse=0)
class Tenue:
    def __init__(s, nom, cote=(512, 512), matieres=None, graine=1, clarte=1.0, satur=1.0, contraste=1.0, plis=1.0):
        s.nom, s.cote, s.pieces, s.mats, s.noms, s.fils, s.graine, s.clarte, s.satur, s.contraste, s.plis = nom, cote, {}, [], {}, [], graine, clarte, satur, contraste, plis
        for k, v in (matieres or {}).items(): s.matiere(k, v)
        for k in ("noir",):
            if k not in s.noms: s.matiere(k, NOIR)
    def matiere(s, nom, m): s.noms[nom] = len(s.mats); s.mats.append(m); return nom
    def m(s, nom):
        if nom not in s.noms: raise SystemExit(f"{s.nom} : matière inconnue {nom}")
        return s.noms[nom]
    def fil(s, c):
        c = c or "#000000"
        if c not in s.fils: s.fils.append(c)
        return s.fils.index(c)
    def piece(s, nom, **k): p = Piece(s, nom, **k); s.pieces[nom] = p; return p

def coins(f, S, Tt):
    """Points 3D (et tissu) d'une grille s, t : mêmes deux triangles que le jeu (0 1 2, 2 3 0)."""
    p, u = f.p, f.uc; A = np.concatenate([p, u], 1); a = (S >= Tt)[:, None]; S, Tt = S[:, None], Tt[:, None]
    return np.where(a, A[0] + S * (A[1] - A[0]) + Tt * (A[2] - A[1]), A[0] + Tt * (A[3] - A[0]) + S * (A[2] - A[3]))

def normales(fs):
    """Normales douces : moyenne par aire des facettes d'un même groupe qui partagent le point (moins de 75°)."""
    par = {}
    for f in fs:
        if f.lisse and f.lisse[0] != "=":
            for k in range(4): par.setdefault((f.part, f.lisse, *np.round(f.p[k] * 50).astype(int)), []).append((f.n, f.aire()))
    for f in fs:
        v = np.repeat(f.n[None], 4, 0)
        if f.lisse and f.lisse[0] != "=":
            for k in range(4):
                w = sum((n * a for n, a in par[(f.part, f.lisse, *np.round(f.p[k] * 50).astype(int))] if n @ f.n > 0.26), np.zeros(3)); v[k] = w / np.linalg.norm(w)
        f.vn = v

def aretes(fs):
    """Vivacité des quatre bords de chaque facette : 1 pour une arête saillante ou libre, 0 si la surface continue tout droit."""
    par = {}; cle = lambda f, i: tuple(sorted((tuple(np.round(f.p[i] * 40).astype(int)), tuple(np.round(f.p[(i + 1) % 4] * 40).astype(int)))))
    for f in fs:
        for i in range(4): par.setdefault((f.part, f.lisse or f.nom.rsplit("_", 1)[0], cle(f, i)), []).append(f)
    for f in fs:
        b = []; c = f.p.mean(0)
        for i in range(4):
            v = [g for g in par[(f.part, f.lisse or f.nom.rsplit("_", 1)[0], cle(f, i))] if g is not f]
            if np.linalg.norm(f.p[i] - f.p[(i + 1) % 4]) < .05: b.append(0.0)
            elif not v: b.append(.8 if not (f.lisse or '').startswith('=') else .12)
            else: g = v[0]; b.append(float(np.clip((1 - f.n @ g.n) * (1.75 if (f.lisse or '').startswith('=') else 3.2), 0, 1)) if (g.p.mean(0) - c) @ f.n < .02 else 0.0)
        f.bords = b

def ranger(tailles, W, H, b=1):
    """MaxRects (meilleur petit côté)."""
    libres = [(0, 0, W, H)]; ou = [None] * len(tailles)
    for i in sorted(range(len(tailles)), key=lambda i: (-max(tailles[i]), -min(tailles[i]))):
        w, h = tailles[i][0] + 2 * b, tailles[i][1] + 2 * b; best = None
        for x, y, lw, lh in libres:
            if w <= lw and h <= lh:
                k = (min(lw - w, lh - h), max(lw - w, lh - h), y, x)
                if best is None or k < best[0]: best = (k, x, y)
        if best is None: return None
        _, x, y = best; ou[i] = (x + b, y + b); N = []
        for r in libres:
            rx, ry, rw, rh = r
            if x >= rx + rw or x + w <= rx or y >= ry + rh or y + h <= ry: N.append(r); continue
            if x > rx: N.append((rx, ry, x - rx, rh))
            if x + w < rx + rw: N.append((x + w, ry, rx + rw - x - w, rh))
            if y > ry: N.append((rx, ry, rw, y - ry))
            if y + h < ry + rh: N.append((rx, y + h, rw, ry + rh - y - h))
        N = [r for r in N if r[2] > 3 and r[3] > 3]
        libres = [r for k, r in enumerate(N) if not any((q[0] <= r[0] and q[1] <= r[1] and q[0] + q[2] >= r[0] + r[2] and q[1] + q[3] >= r[1] + r[3]) and (q != r or j < k) for j, q in enumerate(N) if j != k)]
    return ou

# ---------------------------------------------------------------- plis de l'étoffe
def plis(genre, P, U, amp, g):
    """Hauteur des plis (creux négatifs)."""
    from coupe import bruit as b
    y = P[:, 1]; u3 = lambda fx, fy, k=0.0: np.column_stack([U[:, 0] * fx, U[:, 1] * fy, np.full(len(U), k)]).astype(F)
    def cr(q, gr, o=2): return (b(q, 1.0, o, .5, 1, gr) - .55) * 1.25
    if genre == "manche":                                          # coude et poignet : plis qui tournent autour du bras
        w = b(P, .3, 2, .5, 0, g + 3); co = np.exp(-((y - 4.2) / 1.7) ** 2) + .8 * np.exp(-((y - 8.6) / 1.2) ** 2) + .55 * np.exp(-((y + .6) / 1.3) ** 2)
        return amp * (cr(u3(.16, .62, 1) + np.column_stack([w * .3, w * .55, w * 0]), g) * (.22 + co) + .25 * cr(u3(.3, .16, 5), g + 1))
    if genre == "torse":
        w = b(P, .25, 2, .5, 0, g + 3); ta = np.exp(-((y - 10.6) / 2.0) ** 2); ha = np.exp(-((y - 1.5) / 2.2) ** 2)
        return amp * (cr(u3(.34, .10, 1) + np.column_stack([w * .7, w * .2, w * 0]), g) * (.55 + .5 * ha) + cr(u3(.14, .55, 4) + np.column_stack([w * .3, w * .6, w * 0]), g + 1) * ta * .9)
    if genre == "jambe":
        w = b(P, .3, 2, .5, 0, g + 3); ge = np.exp(-((y - 5.6) / 1.7) ** 2); ch = np.clip((y - 7.4) / 3, 0, 1); ai = np.exp(-((y - .3) / 1.6) ** 2)
        return amp * (cr(u3(.15, .58, 1) + np.column_stack([w * .35, w * .6, w * 0]), g) * (.2 + ge + 1.1 * ch + .5 * ai) + .32 * cr(u3(.3, .12, 5), g + 1))
    if genre == "libre": w = b(P, .3, 2, .5, 0, g + 3); return amp * cr(u3(.3, .3, 1) + np.column_stack([w, w * .8, w * 0]), g)
    if genre == "drape": w = b(P, .3, 2, .5, 0, g + 3); return amp * cr(u3(.42, .07, 1) + np.column_stack([w * .6, w * .3, w * 0]), g)
    if genre == "tour": w = b(P, .3, 2, .5, 0, g + 3); return amp * cr(u3(.10, .8, 1) + np.column_stack([w * .3, w * .8, w * 0]), g)
    raise SystemExit("plis : " + genre)

def monter(t, sortie, ss=2, densite=None, dessus=True, bavard=True):
    """Texture et fichiers de la tenue. sortie : dossier assets/heraliz_armory."""
    t0 = time.time(); W, H = t.cote; fs = [f for p in t.pieces.values() for f in p.f]
    for p in t.pieces.values(): normales(p.f); aretes(p.f)
    def pts(D): return [tuple(max(2, int(round(v * D * f.dens))) for v in f.taille()) for f in fs]
    if densite is None:
        a, b = 3.0, 22.0
        for _ in range(9):
            m = (a + b) / 2
            if ranger(pts(m), W, H) is None: b = m
            else: a = m
        densite = a
    ta = pts(densite); ou = ranger(ta, W, H)
    if ou is None: raise SystemExit(f"{t.nom} : texture trop petite")
    tex = np.zeros((H, W, 4), F); plein_ = sum((a + 2) * (b + 2) for a, b in ta) / W / H
    for nomp, p in t.pieces.items():
        idx = [i for i, f in enumerate(fs) if f in p.f] if False else [i for i, f in enumerate(fs) if any(f is q for q in p.f)]
        peindre(t, p, [(fs[i], ta[i], ou[i]) for i in idx], tex, ss)
    # bords répétés et fond de la couleur moyenne (pas de liseré)
    for f, (w, h), (x, y) in zip(fs, ta, ou):
        z = tex[y:y + h, x:x + w].copy(); q = np.pad(z, ((1, 1), (1, 1), (0, 0)), mode="edge"); tex[y - 1:y + h + 1, x - 1:x + w + 1] = q
        f.uv = np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float)
    vide = tex[..., 3] == 0; masque = np.zeros((H, W), bool)
    for (w, h), (x, y) in zip(ta, ou): masque[y - 1:y + h + 1, x - 1:x + w + 1] = True
    tex[~masque] = (*tex[masque & ~vide][:, :3].mean(0), 1.0)
    im = Image.fromarray((np.clip(tex, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    d = sortie / "textures/models/armor"; d.mkdir(parents=True, exist_ok=True); im.save(d / f"{t.nom}.png", optimize=True)
    ecrire(t, sortie); n = compte(t)
    if bavard: print(f"[{t.nom}] {sum(n.values())} faces {n} loin {sum(compte(t, True).values())} ; {densite:.1f} points par unité, rempli {plein_:.0%} ; {time.time() - t0:.1f} s", flush=True)
    return im

def compte(t, loin=False): return {k: sum((2 if f.miroir else 1) for f in p.f if not (loin and f.detail)) for k, p in t.pieces.items()}

def peindre(t, p, lot, tex, ss):
    """Relève et peint les facettes d'une pièce."""
    if not lot: return
    G = []; o = 0
    for f, (w, h), _ in lot:
        s, v = np.meshgrid((np.arange(w * ss) + .5) / (w * ss), (np.arange(h * ss) + .5) / (h * ss)); q = coins(f, s.ravel(), v.ravel()); G.append(q); f.grille = (o, len(q)); o += len(q)
    n = o; bo = np.zeros(n, F)
    for f, (w, h), _ in lot:                                       # distance aux bords vifs (métal, cuir : arêtes claires)
        if max(f.bords) > 0 and t.mats[t.m(f.mat)].aretes:
            a, k = f.grille; q = G[len([1 for x in lot if x[0].grille[0] < a])][:, :3]; v = np.zeros(k)
            for i in range(4):
                if f.bords[i] > 0: d = norm(f.p[(i + 1) % 4] - f.p[i]); z = q - f.p[i]; v = np.maximum(v, f.bords[i] * (1 - lisse(np.linalg.norm(z - (z @ d)[:, None] * d, axis=1), .02, .19)))
            bo[a:a + k] = v
    A = np.concatenate(G).astype(F); P0, U = np.ascontiguousarray(A[:, :3]), np.ascontiguousarray(A[:, 3:5]); R = np.empty((n, 10), F); Nf = np.empty((n, 3), F); mat = np.empty(n, np.int32); occ = np.ones(n, F); quoi = np.empty(n, np.int32)
    qd = np.concatenate([f.p.ravel() for f in p.f]).astype(F).reshape(-1, 12); parts = [f.part for f in p.f]
    for i, (f, (w, h), _) in enumerate(lot):
        a, k = f.grille; sl = slice(a, a + k); N = f.n.astype(F); quoi[sl] = i; Nf[sl] = N; mat[sl] = t.m(f.mat)
        d = norm(f.p[1] - f.p[0] + f.p[2] - f.p[3]); e = norm(np.cross(d, f.n)); e = e if e @ (f.p[3] - f.p[0]) > 0 else -e; d, e = d.astype(F), e.astype(F)
        hb = np.full(k, f.base, F); gb = np.zeros((k, 2), F); m = t.mats[t.m(f.mat)]
        if f.pli or m.hauteur:
            J = np.linalg.lstsq(np.column_stack([(f.p[1:] - f.p[0]) @ d, (f.p[1:] - f.p[0]) @ e]), f.uc[1:] - f.uc[0], rcond=None)[0].astype(F); g = t.graine * 13 + hash_(f.lisse or f.nom) % 97; ep = 0.06
            def haut(dp, du): 
                z = np.zeros(k, F)
                if f.pli: z = z + plis(f.pli[0], P0[sl] + dp, U[sl] + du, f.pli[1] * t.plis, g)
                if m.hauteur: z = z + m.hauteur(P0[sl] + dp, U[sl] + du)
                return z
            h0 = haut(0, 0); gb[:, 0], gb[:, 1] = (haut(d * ep, J[0] * ep) - h0) / ep, (haut(e * ep, J[1] * ep) - h0) / ep; hb = hb + h0.astype(F)
        # formes proches de la facette
        li = []; c = f.p.mean(0); lu, lv = np.abs((f.p - c) @ d).max(), np.abs((f.p - c) @ e).max()
        for j, (pa, _, v) in enumerate(p.prims):
            if pa != f.part or f.nu: continue
            q = v[4:7] - c; rb = v[23] + 0.5
            if abs(q @ d) > lu + rb or abs(q @ e) > lv + rb or q @ N > f.dev + rb + .6 or q @ N < -f.prof - rb: continue
            li.append(j)
        pr = np.array([p.prims[j][2] for j in li], F).reshape(-1, 24); ix = np.arange(len(li), dtype=np.int32); so = np.empty((k, 10), F)
        L.relever(k, _p(np.ascontiguousarray(P0[sl])), _p(N), _p(d), _p(e), _p(np.ascontiguousarray(hb)), _p(gb), 1, ctypes.c_float(f.dev), ctypes.c_float(f.prof), _p(pr), _p(ix), len(li), _p(so)); R[sl] = so
        # ombre des grandes formes de la pièce (une fois par point de texture)
        mm = [j for j, q in enumerate(p.f) if q.part == f.part and q is not f and not (f.miroir and not q.miroir)]      # une pièce d'un seul côté n'ombre pas la texture commune
        if mm:
            pas = np.arange(k).reshape(h * ss, w * ss)[ss // 2::ss, ss // 2::ss].ravel(); Q = np.ascontiguousarray(qd[mm]); oc = np.empty(len(pas), F)
            Pq, Nq = np.ascontiguousarray(so[pas, :3]), np.ascontiguousarray(np.where((so[pas, 3:6] @ N)[:, None] > .5, so[pas, 3:6], N))
            L.ombrer(len(pas), _p(Pq), _p(np.ascontiguousarray(Nq, F)), len(mm), _p(Q), None, ctypes.c_float(3.2), 14, _p(oc)); occ[sl] = np.repeat(np.repeat(oc.reshape(h, w), ss, 0), ss, 1).ravel()
    mat0 = mat.copy(); m2 = R[:, 8].astype(int); mat = np.where(m2 >= 0, m2, mat); P, N = R[:, :3], R[:, 3:6]; ao, cb = R[:, 6], R[:, 7]; relief = N - Nf
    base = m2 < 0
    # tissu des formes posées : coordonnées à plat du plan le plus proche
    if (~base).any():
        q = np.abs(N[~base]); a = q.argmax(1); Pb = P[~base]; U = U.copy(); Uf = U[~base]; plat_ = np.where((a == 0)[:, None], Pb[:, [2, 1]], np.where((a == 1)[:, None], Pb[:, [0, 2]], Pb[:, [0, 1]])); U[~base] = np.where(((N[~base] * Nf[~base]).sum(1) > .72)[:, None], Uf, plat_)
    # reprise d'une ancienne tenue : couleur d'origine et relief de ses coutures, grain de la matière
    CO, AL, mic = np.zeros((n, 3), F), np.ones(n, F), np.zeros(n, F)
    if any(getattr(m, "lec", None) for m in t.mats):
        Df, Ef = np.empty((n, 3), F), np.empty((n, 3), F)
        for f, _, _ in lot: a, k = f.grille; dd = norm(f.p[1] - f.p[0] + f.p[2] - f.p[3]); ee = np.cross(dd, f.n); ee = ee if ee @ (f.p[3] - f.p[0]) > 0 else -ee; Df[a:a + k] = dd; Ef[a:a + k] = ee
        for k, m in enumerate(t.mats):
            if not getattr(m, "lec", None): continue
            z = np.nonzero(mat == k)[0]
            if not len(z): continue
            Pz, Nz = P[z].astype(np.float64), N[z]; u = m.UL(Pz, Nz, U[z]); q = m.lec(Pz, Nz); CO[z] = q[:, :3]; AL[z] = q[:, 3]; g0, h0 = m_micro(m.genre, P[z], u.astype(F)); mic[z] = g0
            lu = lambda c: c[:, :3] @ np.array([.3, .59, .11], F); e = .07; l0 = lu(q); gd = []
            for V in (Df[z], Ef[z]):                               # les lignes sombres de l'ancienne image deviennent des creux
                P1, P2 = Pz + V * e, Pz - V * e; l1, l2 = lu(m.lec(P1, Nz)), lu(m.lec(P2, Nz)); h1 = m_micro(m.genre, P1.astype(F), m.UL(P1, Nz, U[z] + e * 0).astype(F))[1]; gd.append(np.clip((l1 - l2) / (2 * e * np.maximum(l0, .10)) * m.lignes, -.8, .8) + (h1 - h0) / e * .5)
            Nn = Nz - gd[0][:, None] * Df[z] - gd[1][:, None] * Ef[z]; N[z] = (Nn / (np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9)).astype(F)
        relief = N - Nf
    # couleurs matière par matière
    C = np.zeros((n, 3), F); metal, bril, dur, lum = np.zeros(n, F), np.zeros(n, F), np.full(n, 20, F), np.zeros(n, F); rel, cre = np.ones(n, F), np.ones(n, F); al = np.ones(n, F)
    fin = bruit(P, 9.0, 1, .5, 3, 5) - .5; gros = bruit(P, .38, 3, .55, 0, t.graine + 40); moy = bruit(P, 1.6, 3, .6, 0, t.graine + 41)
    for k, m in enumerate(t.mats):
        z = np.nonzero(mat == k)[0]
        if not len(z): continue
        if getattr(m, "lec", None):
            c, al_ = CO[z], AL[z]; al[z] = al_; c = c * (1 + mic[z] + m.grain * 2 * fin[z] + m.tache * 2 * gros[z])[:, None]
        else: c = m.coul(P[z], N[z], U[z]) * (1 + m.grain * 2 * fin[z] + m.tache * 2 * gros[z] + m.grain * moy[z])[:, None]
        if m.usure:                                                # arêtes frottées
            u = lisse(np.maximum(cb[z], bo[z] * m.aretes * .3 * (mat[z] == mat0[z])) + .10 * moy[z], m.seuil, m.seuil + .22) * m.usure * (.22 + 1.15 * lisse(moy[z] + .6 * gros[z], -.25, .45)); c = mix(c, hx(m.uc) if m.uc is not None else np.clip(c * m.ulum + .03, 0, 1), np.clip(u, 0, 1))
        if getattr(m, "an", 0): c = mix(c, np.clip(c * m.ulum + .035, 0, 1), np.clip(lisse(np.maximum(cb[z] * 1.1, bo[z] * (mat[z] == mat0[z])), .15, .95) * m.an * (.28 + .85 * lisse(moy[z] + .7 * gros[z], -.30, .42)) * lisse(occ[z] * ao[z], .55, .92), 0, 1))      # arête saillante frottée, absente des creux
        if m.crasse: c = mix(c, hx(m.cc), np.clip((lisse(1 - ao[z], .12, .75) * .75 + lisse(-cb[z], .05, .4) * .4) * m.crasse * (.75 + .6 * moy[z]), 0, .85))
        if m.boue: y = P[z, 1]; c = mix(c, hx("#6b5538"), np.clip(lisse(y + 2.2 * gros[z] + moy[z] * .9, 7.5, 12.8) * m.boue, 0, .8))
        C[z] = c; metal[z], bril[z], dur[z], lum[z], rel[z], cre[z] = m.metal, m.brillant, m.dur, m.lueur, m.relief, m.creux
        if m.alpha is not None: al[z] = m.alpha
    # dessins projetés
    for pa, c, Rm, l, h, fn, prof in p.dec:
        for f, _, _ in lot:
            if f.part != pa or f.n @ (-Rm[:, 2]) < .25: continue
            a, k = f.grille; q = (P[a:a + k] - c) @ Rm; z = np.nonzero((np.abs(q[:, 0]) < l) & (np.abs(q[:, 1]) < h) & (np.abs(q[:, 2]) < prof))[0]
            if len(z): co, op = fn(q[z, 0] / l, q[z, 1] / h); C[a + z] = mix(C[a + z], np.asarray(co, F), np.clip(op, 0, 1))
    # coutures
    for pa in {c[0] for c in p.cout}:
        z = np.nonzero(np.isin(quoi, [i for i, (f, _, _) in enumerate(lot) if f.part == pa]))[0]
        if not len(z): continue
        S = np.array([c[1] for c in p.cout if c[0] == pa], F); so = np.empty((len(z), 3), F); L.coudre(len(z), _p(np.ascontiguousarray(P[z])), len(S), _p(S), _p(so)); g, f_ = so[:, 0], so[:, 1]
        C[z] *= (1 - (.30 if getattr(t, "anc", None) else .42) * g)[:, None]; ao[z] *= 1 - .22 * g; co = np.array([hx(c) for c in t.fils], F)[np.clip(so[:, 2].astype(int), 0, None)]; C[z] = mix(C[z], co, f_ * .8)
    # lumière du dessin : douce, d'en haut, chaude ; creux bleutés (la lumière du jeu s'y ajoute)
    haut = np.array([0, -1, 0], F); dessus = np.abs(Nf[:, 1]) > .85
    K = norm(np.where(dessus[:, None], Nf * 1.0 + np.array([-.25, 0, -.35], F), haut * .78 + Nf * .62 + np.cross(np.broadcast_to(haut, Nf.shape), Nf) * .22)).astype(F)
    plat = np.maximum(.3, (Nf * K).sum(1)); dif = np.clip((N * K).sum(1), 0, None) / plat; e = 1 + (dif - 1) * .72 * rel
    if True:                                                       # creux et bosses de l'étoffe
        e = e * (1 + np.clip((R[:, 9] - 0) * .9, -.22, .12) * base * (1 - (np.abs(relief).sum(1) < 1e-4)))
    oc = np.clip(ao, 0, 1) ** (1.05 * t.contraste) * np.clip(occ, 0, 1) ** (.9 * t.contraste); e = e * (.30 + .70 * oc)
    V = Nf; Hh = norm(K + V); sp = np.clip((N * Hh).sum(1), 0, 1) ** dur; C = C * e[:, None]
    re = 2 * (N * V).sum(1)[:, None] * N - V; ry = -re[:, 1]           # reflet du ciel et du sol sur le métal et le verre
    ciel = np.where((ry > 0)[:, None], mix(np.full((n, 3), .62, F) * np.array([1.0, 1.0, 1.02], F), hx("#e9f3ff"), lisse(ry, .0, .75)), mix(np.full((n, 3), .34, F) * np.array([1.05, .98, .88], F), hx("#4a3f33"), lisse(-ry, 0, .7))); hz = np.exp(-(ry / .10) ** 2) * .22
    C = mix(C, C * (.55 + 1.05 * ciel) * (1 - hz)[:, None] * 1.12, metal); C = C + (sp * bril * (.35 + .65 * oc))[:, None] * np.array([1.0, .97, .9], F)
    ch = np.clip(e - 1, 0, .6)[:, None]; fr = np.clip(1 - e, 0, .7)[:, None]; C = C * (1 + ch * np.array([.10, .03, -.10], F)) * (1 + fr * np.array([-.13, -.04, .14], F)); C = mix(C, R[:, :3] * 0 + C * 1.0, 0)
    if t.satur != 1: C = mt.sat(C, t.satur)
    C = np.clip(C * t.clarte, 0, 1)
    net = getattr(t, "net", False)
    for i, (f, (w, h), (x, y)) in enumerate(lot):
        a, k = f.grille
        if net:                                                    # matière majoritaire du point, couleur moyenne de cette seule matière
            z = mat[a:a + k].reshape(h, ss, w, ss).transpose(0, 2, 1, 3).reshape(h * w, ss * ss); cc = C[a:a + k].reshape(h, ss, w, ss, 3).transpose(0, 2, 1, 3, 4).reshape(h * w, ss * ss, 3); v = (z[:, :, None] == z[:, None, :]).sum(2); m_ = np.take_along_axis(z, v.argmax(1)[:, None], 1); g = (z == m_)[..., None]; c = ((cc * g).sum(1) / g.sum(1)).reshape(h, w, 3) * f.gain
        else: c = C[a:a + k].reshape(h, ss, w, ss, 3).mean((1, 3)) * f.gain
        q = al[a:a + k].reshape(h, ss, w, ss).mean((1, 3))
        if min(w, h) >= 4:                                         # un rien plus net après réduction
            z = np.pad(c, ((1, 1), (1, 1), (0, 0)), mode="edge"); fl = (z[:-2, 1:-1] + z[2:, 1:-1] + z[1:-1, :-2] + z[1:-1, 2:]) / 4; c = c + (c - fl) * (.55 if net else .38)
        if f.ajour is not None:
            s, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); q = f.ajour(s, v, w, h).astype(F)
        if f.peint: c, q = f.peint(c, q, w, h)
        tex[y:y + h, x:x + w, :3] = np.clip(c, 0, 1); tex[y:y + h, x:x + w, 3] = q
        f.grille = None

def m_micro(*a):
    import reprise; return reprise.micro(*a)

def hash_(s):
    h = 7
    for c in str(s): h = (h * 131 + ord(c)) % 1000003
    return h

def ecrire(t, sortie):
    W, H = t.cote; r = lambda v: [round(float(x), 3) for x in v]
    for nom, p in t.pieces.items():
        faces, trans = {}, False
        for f in p.f:
            for g in ((False, True) if f.miroir else (False,)):
                part, q, n = f.part, f.p, f.vn; uv = f.uv
                if g: part = part.replace("right", "left"); m = np.array([-1, 1, 1.0]); o = [0, 3, 2, 1]; q, n, uv = q[o] * m, n[o] * m, uv[o]
                if g and part == "left_leg": q = q * (1, 1, 1.046) - (0, .12, 0)      # comme avant : jambe gauche un rien plus épaisse, les deux devants ne scintillent pas
                x0, y0 = uv.min(0); x1, y1 = uv.max(0); droit = np.array_equal(uv, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
                e = {"v": r(q.ravel()), "uv": r((x0, y0, x1 - x0, y1 - y0) if droit else uv.ravel())}
                if f.lisse and np.abs(n - f.n * (np.array([-1, 1, 1]) if g else 1)).max() > .02: e["n"] = r(n.ravel())
                if f.detail: e["detail"] = True
                if f.groupe and f.groupe in p.groupes: e["group"] = f.groupe
                if f.lueur: e["glow"] = True
                faces.setdefault(part, []).append(e)
        parts = {}
        for part, l in p.mes.items(): parts[part] = [{"name": "mesure", "uv": [0, 0], "from": r(a), "size": r(b - a), "faces": [], "detail": False} for a, b in l]
        d = {"texture": f"heraliz_armory:textures/models/armor/{getattr(t, 'image', t.nom)}.png", "texture_size": [W, H], "parts": parts}
        if p.cache: d["hide_hat"] = True
        if any(t.mats[t.m(f.mat)].alpha is not None for f in p.f) or getattr(p, "orig", {}).get("translucent"): d["translucent"] = True
        if p.groupes: d["groups"] = p.groupes
        d["faces"] = faces; c = sortie / "armor" / t.nom; c.mkdir(parents=True, exist_ok=True); (c / f"{nom}.json").write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
