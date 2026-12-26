"""Épave du refuge : les mêmes caisses que la rame (voiture_b, automotrice), tordues, enfoncées, brûlées ; mêmes images, aucune de plus.

    python epave.py [--vers DOSSIER]     écrit train/epave_voiture.bin, train/epave_motrice.bin, et les versions de loin
    (train/voiture_loin.bin, loco_loin.bin, epave_voiture_loin.bin, epave_motrice_loin.bin : 600 faces au plus)."""
import os
import struct
import sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from matieres import fbm, bruit, pas

DT = np.dtype([('p', '<f4', 3), ('uv', '<f4', 2), ('c', 'u1', 4), ('n', 'i1', 3), ('x', 'i1')])


def lire(f):
    b = open(f, 'rb').read(); assert b[:4] == b'HZT1'; n, = struct.unpack_from('<i', b, 4); o = 8; G = []
    def mot():
        nonlocal o
        l, = struct.unpack_from('<H', b, o); r = b[o + 2:o + 2 + l].decode(); o += 2 + l; return r
    for _ in range(n):
        nom, tex = mot(), mot(); nat = b[o]; o += 1; gl = struct.unpack_from('<3f', b, o); o += 12; porte, nv = struct.unpack_from('<2i', b, o); o += 8; v = np.frombuffer(b, DT, nv, o).copy(); o += nv * 28; G.append([nom, tex, nat, gl, porte, v.reshape(-1, 4)])
    return G


def ecrire(f, G):
    b = bytearray(b'HZT1' + struct.pack('<i', len(G)))
    for nom, tex, nat, gl, porte, v in G:
        for m in (nom, tex): b += struct.pack('<H', len(m)) + m.encode()
        b += bytes([nat]) + struct.pack('<3f', *gl) + struct.pack('<2i', porte, v.size) + v.tobytes()
    open(f, 'wb').write(b); print(os.path.basename(f), sum(len(g[5]) for g in G), 'faces,', len(b) // 1024, 'Ko')


def couper(v, long=1.45):
    """Grandes faces coupées : la tôle peut plier."""
    P, U, C = v['p'].astype(float), v['uv'].astype(float), v['c'].astype(float); out = []; a = np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 3], axis=1)); b = np.maximum(np.linalg.norm(P[:, 3] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 1], axis=1)); na, nb = np.clip(np.ceil(a / long).astype(int), 1, 8), np.clip(np.ceil(b / long).astype(int), 1, 8)
    for x, y in set(zip(na.tolist(), nb.tolist())):
        k = (na == x) & (nb == y); Q = np.concatenate([P[k], U[k], C[k]], 2)
        for i in range(x):
            for j in range(y):
                f = lambda s, t: Q[:, 0] * (1 - s) * (1 - t) + Q[:, 1] * s * (1 - t) + Q[:, 2] * s * t + Q[:, 3] * (1 - s) * t; out.append(np.stack([f(i / x, j / y), f((i + 1) / x, j / y), f((i + 1) / x, (j + 1) / y), f(i / x, (j + 1) / y)], 1))
    return np.concatenate(out)


def bruits(P, t, g): return np.stack([fbm(P[..., 0] + 0.4 * P[..., 2], P[..., 1] + 0.3 * P[..., 0], t, g + k, 4) - 0.5 for k in range(3)], -1)


def tordre(P, nez, base, torsion, sens):
    """Place d'un point de la caisse après l'accident. nez : bout enfoncé (+1 avant, -1 arrière) ; base, torsion : roulis ajouté (la caisse montre son flanc) et ce qu'il change d'un bout à l'autre, en degrés."""
    x, y, z = P[..., 0].copy(), P[..., 1].copy(), P[..., 2].copy(); L = 11.4; u = x * nez
    d = np.maximum(0, u - 6.2); k = pas(5.5, 9.0, u); q = bruits(P, 1.1, 900) * 1.5 + bruits(P, 0.38, 910) * 0.55; u = np.where(u > 6.2, 6.2 + d * 0.60, u); x = u * nez                                                                   # accordéon : le bout rentre d'un tiers, la tôle froisse
    x, y, z = x + q[..., 0] * 0.55 * k, y + q[..., 1] * 0.75 * k, z + q[..., 2] * 0.70 * k; y = y - 0.75 * k * pas(2.4, 3.9, y); z = z * (1 + 0.10 * k)
    for cx, cy, cz, r, f in ((-3.0, 3.3, -1.5, 1.9, 0.75), (2.4, 4.1, 0.6, 2.3, 0.95), (-7.5, 2.0, 1.5, 1.7, 0.55), (4.6, 1.9, -1.5, 1.6, 0.50), (-1.0, 1.5, 1.5, 1.5, 0.42)):    # enfoncements : roche, étais
        w = np.exp(-(((P[..., 0] - cx) ** 2 + (P[..., 1] - cy) ** 2 + (P[..., 2] - cz) ** 2) / (r * r))); n = np.array([0, 2.2 - cy, -cz * 1.0]); n = n / np.linalg.norm(n); y, z = y + n[1] * f * w, z + n[2] * f * w
    q2 = bruits(P, 2.6, 920) * 0.22 + bruits(P, 0.7, 930) * 0.07; x, y, z = x + q2[..., 0], y + q2[..., 1], z + q2[..., 2]
    a = np.radians(base + torsion * (pas(-L, L, x * sens) - 0.5)); yc, zc = 1.9, 0.0; Y, Z = y - yc, z - zc; y, z = yc + Y * np.cos(a) - Z * np.sin(a), zc + Y * np.sin(a) + Z * np.cos(a); z = z + 0.55 * np.sin(x / L * 1.9); return np.stack([x, y, z], -1)


def suie(P, nez):
    """Brûlé : autour du bout enfoncé, au-dessus des baies, sous le toit ; reste clair par plaques."""
    n = fbm(P[..., 0] + 0.5 * P[..., 2], P[..., 1], 2.2, 940, 5); u = P[..., 0] * nez; k = pas(0.50, 0.80, n + 0.30 * pas(4.5, 9.8, u) + 0.12 * pas(2.7, 3.8, P[..., 1])); f = 1 - 0.74 * k; return np.stack([f, f * (1 - 0.05 * k), f * (1 - 0.10 * k)], -1)


def aire(v): return np.linalg.norm(np.cross(v['p'][:, 2] - v['p'][:, 0], v['p'][:, 3] - v['p'][:, 1]), axis=1) / 2


def loin(source, dest, voulu=440):
    """Version de loin (au-delà de 48 blocs) : les plus grandes faces du dehors ; baies : aplats clairs sur l'épave et la loco, fond peint pour les voitures."""
    G = {}; baies = []; ep = 'epave' in dest
    for nom, tex, nat, gl, porte, v in lire(source):
        if nat == 1:
            if nom == 'verre' or nom.endswith('_v') and 0 <= porte < 100: baies.append(v)
        elif nat == 4: G.setdefault((nom, tex, 4), []).append(v)
        elif not (nat in (2, 3) and not ep or nom.startswith('soufflet') or porte >= 100 or nom == 'fauteuil'): G.setdefault(('caisse', tex, 2 if nat == 2 else 0), []).append(v)
    G = {k: np.concatenate(L) for k, L in G.items()}; fixe = sum(len(v) for v in baies) + sum(len(v) for k, v in G.items() if k[2] == 4); A = np.concatenate([aire(v) for k, v in G.items() if k[2] != 4]); seuil = np.sort(A)[max(0, len(A) - (voulu - fixe - 4))]
    out = [[k[0], k[1], k[2], (0, 0, 0), -1, v if k[2] == 4 else v[aire(v) >= seuil]] for k, v in G.items()]; g = [q for q in lire(source) if q[0] == 'interieur']
    if (ep or 'loco' in dest) and baies and g:                                                              # l'intérieur éclairé, vu de loin : un aplat chaud dans chaque baie
        v = g[0][5]; a = aire(v); h = (v['p'][:, :, 1].min(1) > 3.4) & (a > 0.2); i = int(np.nonzero(h)[0][0]) if h.any() else int(a.argmax()); w = np.concatenate(baies).copy(); w['uv'] = v[i]['uv'].mean(0); w['c'][..., :3] = (232, 176, 104); w['c'][..., 3] = 255
        w['n'] = (0, 127, 0); w['p'][..., 2] *= 0.985; c = np.cross(w['p'][:, 1] - w['p'][:, 0], w['p'][:, 2] - w['p'][:, 0])[:, 2] * w['p'][:, :, 2].mean(1); w = np.where((c > 0)[:, None], w, w[:, ::-1]); out.append(['baies', g[0][1], 2, (0, 0, 0), -1, w])
    b = os.path.join(os.path.dirname(source), 'bogie_%s.bin' % ('loco' if 'loco' in dest else 'voiture'))
    if not ep and os.path.exists(b):                                             # bogies posés avec la caisse : longerons et disques des roues
        v = lire(b)[0][5]; v = v[np.argsort(-aire(v))[:18 if 'loco' in dest else 34]]; r = lire(os.path.join(os.path.dirname(source), 'essieu.bin'))[0][5]; r = r[(np.abs(r['p'][:, :, 2]).min(1) > 1.04) & (np.hypot(r['p'][:, :, 0], r['p'][:, :, 1]).min(1) < 0.1)]; L = []
        for x in ((6.4, -6.4) if 'loco' in dest else (8.0, -8.0)):
            w = v.copy(); w['p'][..., 0] += x; L.append(w)
            for e in ((-1.9, 0, 1.9) if 'loco' in dest else (-1.25, 1.25)): w = r.copy(); w['p'] += (x + e, 0.46, 0); L.append(w)
        out.append(['bogies', lire(b)[0][1], 0, (0, 0, 0), -1, np.concatenate(L)])
    ecrire(dest, out)


def casser(source, dest, nez, base, torsion, sens, perdues):
    G = []; r = np.random.default_rng(5)
    for nom, tex, nat, gl, porte, v in lire(source):
        if nom in ('lettres', 'taches'): nat = 0 if nom == 'lettres' else 2          # l'épave se dessine en une passe, trous compris
        if nat in (1, 4) or nom in perdues: continue
        a = np.linalg.norm(np.cross(v['p'][:, 1] - v['p'][:, 0], v['p'][:, 2] - v['p'][:, 0]), axis=1); v = v[a > (0.095 if nat == 2 else 0.014)]                  # au fond des baies, on ne voit que les grandes pièces
        if not len(v): continue
        Q = couper(v); P0 = Q[..., :3].copy()
        if 0 <= porte < 200 and nom not in perdues: a = r.uniform(0.15, 0.9); P0 = P0 + np.array(gl) * a                                      # portes restées à moitié ouvertes, de travers
        P = tordre(P0, nez, base, torsion, sens); C = Q[..., 5:9].copy(); s = suie(P0, nez); C[..., :3] *= s * (0.16 if nat == 3 else 1.0); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; w = np.zeros((len(Q), 4), DT); w['p'] = P; w['uv'] = Q[..., 3:5]; w['c'] = np.clip(C, 0, 255).round(); w['n'] = (np.array([0, 1.0, 0]) * 127 if nat == 2 else np.repeat(n[:, None] * 127, 4, 1)).round() if nat != 2 else np.array([0, 127, 0]); G.append([nom, tex, 2 if nat == 2 else 0, (0, 0, 0), -1, w])
    ecrire(dest, G)


def tout(vers):
    """Épaves et versions de loin, après toute refabrication de la rame."""
    t = vers + '/train/'
    casser(t + 'voiture_b.bin', t + 'epave_voiture.bin', -1, -44, 46, 1, ('porte_1', 'porte_0', 'faisceau', 'soufflet_av', 'soufflet_ar', 'feux')); casser(t + 'automotrice.bin', t + 'epave_motrice.bin', 1, -38, -40, 1, ('faisceau', 'soufflet_av', 'soufflet_ar', 'feux'))
    for n in ('voiture_a', 'loco', 'epave_voiture', 'epave_motrice'): loin(t + n + '.bin', t + {'voiture_a': 'voiture'}.get(n, n) + '_loin.bin', 590 if 'epave' in n else 424)


if __name__ == '__main__':
    a = sys.argv[1:]; vers = os.path.join(ICI, '../../src/client/resources/assets/heralisz_utils')
    if '--vers' in a: vers = a[a.index('--vers') + 1]
    tout(vers)
