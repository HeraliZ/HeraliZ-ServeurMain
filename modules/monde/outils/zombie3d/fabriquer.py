"""Refabrique les morts : python fabriquer.py [noms...] [--loin] [--vers DOSSIER] [--taille 1024]

<nom>_simple : version stylisée ; --loin : version de moins de 1 500 triangles pour la horde (écrit mort_<nom>_loin).

Sculpture (corps.py) -> réduction et dépliage dans Blender (maille_blender.py, Python donné par BLENDER_PY) -> peinture point par point (peau.py) :
image de couleur (ombres comprises), image des normales de la sculpture fine (alpha : brillance). Écrit cine/mort_<nom>.bin et
textures/cine/mort_<nom>.png, mort_<nom>_n.png. Format HZS1 : nombre d'os, puis nom, parent, pivot de chaque os ; nombre de sommets (triangles),
sommets de 36 octets : place (3 f), image (2 f), couleur (4 o), normale (4 o), os 1, os 2, poids 1 (3 o + 1 o vide)."""
import os
import struct
import subprocess
import sys
import tempfile
import time
import numpy as np
from PIL import Image
from scipy import ndimage

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '../train'))
import corps as K
import peau as S
from formes import *
from corps import OS, NUM, PIV, Personne, V
from peau import C

MORTS = {
    'chauffeur': Personne(travers=dict(machoire=0.006, oeil=0.0015, nez=0.004, long=1.05, front=0.96, menton=1.04, paup_g=0.42), graine=4, teint='livide', haut='uniforme', manche=0.93, bas='toile', pieds='bottes', tissu=C(42, 48, 68), tissu2=C(20, 24, 40), jean=C(38, 42, 56), cuir=C(46, 34, 30), sang=0.95, trous=1, joue=-1, nez=True, barbe=True, poil=C(92, 74, 58), cheveux=None, iris=C(120, 150, 160), voile=0.55, ventre=0.35, maigre=0.6, casquette=True),
    'sweat': Personne(travers=dict(machoire=-0.010, penche=0.05, large=1.07, long=0.94, front=0.93, menton=1.10, paup_d=0.55, oeil=-0.003), graine=11, teint='vert', haut='sweat', manche=(0.86, 0.62), bas='jean', tissu=C(134, 132, 128), tissu2=C(60, 60, 64), jean=C(52, 78, 122), cuir=C(150, 40, 36), sang=0.85, trous=2, joue=1, nez=True, poil=C(58, 42, 30), cheveux=C(62, 44, 32), iris=C(170, 160, 90), voile=0.6),
    'bucheron': Personne(travers=dict(machoire=0.004, nez=-0.003, large=1.10, long=1.03, front=0.92, menton=1.16, pommette=0.004, paup_g=0.75, paup_d=0.35), graine=22, teint='livide', haut='chemise', manche=(0.58, 0.90), bas='jean', tissu=C(176, 30, 26), tissu2=C(236, 220, 190), jean=C(78, 66, 50), cuir=C(104, 66, 38), sang=1.0, trous=3, joue=-1, nez=False, barbe=True, poil=C(74, 46, 28), cheveux=C(78, 48, 28), iris=C(150, 160, 150), voile=0.8),
    'femme': Personne(travers=dict(machoire=-0.004, penche=-0.04, large=0.93, long=0.97, front=1.02, menton=0.86, paup_g=1.15, paup_d=0.70, oeil=0.002), graine=37, teint='gris', femme=True, haut='pull', manche=(0.90, 0.76), bas='jean', tissu=C(196, 158, 84), tissu2=C(120, 44, 40), jean=C(40, 56, 84), cuir=C(72, 56, 48), sang=0.8, trous=2, joue=1, nez=True, poil=C(96, 58, 34), cheveux=C(118, 66, 34), iris=C(140, 170, 150), voile=0.5, maigre=1.2),
    'motard': Personne(travers=dict(machoire=0.012, penche=0.07, large=0.97, long=1.10, front=1.06, menton=0.95, oeil=0.0045, paup_g=0.50, paup_d=1.25, pommette=0.005), graine=45, teint='gris', haut='veste', manche=(0.94, 0.70), bas='jean', tissu=C(42, 38, 40), tissu2=C(30, 28, 30), jean=C(46, 50, 58), cuir=C(40, 34, 32), sang=0.9, trous=1, joue=1, nez=False, poil=C(40, 34, 32), cheveux=None, iris=C(196, 140, 60), voile=0.35),
}



def stylise(p, **k):
    """Le même mort, en plus simple : visage lisible, presque pas de sang, volumes francs (à côté de nos personnages en blocs)."""
    d = dict(p.__dict__); d.update(simple=True, sang=0.28, joue=0, trous=1, maigre=0.7, nez=True, **k); return Personne(**d)


for _n in ('chauffeur', 'sweat', 'bucheron', 'femme', 'motard'): MORTS[_n + '_simple'] = stylise(MORTS[_n])


def casquette(P, p):
    """Casquette de cheminot : bandeau, calotte affaissée, visière, insigne."""
    q = P - K.TC; r = np.hypot(q[..., 0] / 0.0835, (q[..., 2] + 0.010) / 0.1030); y = q[..., 1] - 0.10 * q[..., 2]; d = np.maximum((r - 1.0) * 0.09, np.abs(y - 0.052) - 0.018); d = union(d, oeuf(np.stack([q[..., 0], y, q[..., 2]], -1), (0, 0.094, -0.004), (0.107, 0.030, 0.120)), 0.012)
    v = np.maximum(np.hypot(q[..., 0] / 0.078, (q[..., 2] - 0.070) / 0.082) * 0.08 - 0.08, np.abs(y - 0.036 + 0.35 * (q[..., 2] - 0.09)) - 0.0035); v = np.maximum(v, 0.076 - q[..., 2]); d = union(d, v, 0.002); d = union(d, boule(q, (0, 0.062, 0.096), 0.0105), 0.001)
    return np.maximum(d - 0.0012 * crete(q, 0.03, 5), -np.maximum(oeuf(q, (0, 0.036, -0.014), (0.0775, 0.086, 0.0965)), y - 0.108) - 0.001)


def peindre_casquette(P, p, creux):
    q = P - K.TC; un = np.zeros(P.shape); y = q[..., 1] - 0.10 * q[..., 2]; r = np.hypot(q[..., 0], q[..., 2]); c = un + p.tissu * (0.86 + 0.28 * fbm(P, 0.004, 1, 2))[..., None]; b = 0.06 + 0 * y; h = 0 * y
    vi = (q[..., 2] > 0.078) & (y < 0.040); c = np.where(vi[..., None], un + C(26, 24, 26), c); b = np.where(vi, 0.45, b); ga = S.pas(0.0065, 0.0050, np.abs(y - 0.0415)) * ~vi; c = S.mel(c, un + C(214, 164, 66), ga * (0.7 + 0.3 * (np.sin(np.arctan2(q[..., 0], q[..., 2]) * 160) > 0))); b = np.maximum(b, 0.35 * ga)
    d = lg(q - V(0, 0.062, 0.096)); k = S.pas(0.0125, 0.0110, d); c = S.mel(c, un + C(226, 176, 74), k); b = np.maximum(b, 0.9 * k); n = fbm(P, 0.03, 7, 4); c = S.mel(c, S.sang(P, n, 3), 0.9 * S.pas(0.60, 0.68, n)); return c * (0.85 + 0.3 * fbm(P, 0.05, 8))[..., None], h, b


CT, KT = V(0, 1.560, -0.020), 1.13                                              # tête un peu forte (lisible de loin) : agrandie depuis le cou
TETE = ('tete', 'dents_h', 'dents_b', 'cheveux', 'casquette', 'oeil_g', 'oeil_d')


def loin(p, L):
    """Version de loin (horde) : sans dents, moins de facettes."""
    k = {'tete': 330, 'haut': 280, 'bas': 200, 'bras_g': 56, 'bras_d': 56, 'main_g': 90, 'main_d': 90, 'pied_g': 56, 'pied_d': 56, 'cheveux': 130, 'casquette': 110}; return [(n, f, lo, hi, e, k[n], ech, m) for n, f, lo, hi, e, but, ech, m in L if n in k]


def simple(p, L):
    """Version stylisée : facettes larges, tête et mains un peu plus fortes."""
    k = {'tete': 760, 'haut': 380, 'bas': 240, 'bras_g': 70, 'bras_d': 70, 'main_g': 190, 'main_d': 190, 'pied_g': 80, 'pied_d': 80, 'cheveux': 170, 'casquette': 170, 'dents_h': 90, 'dents_b': 90}; return [(n, f, lo, hi, e, k[n], ech, m) for n, f, lo, hi, e, but, ech, m in L]


def grandir(f, p, tordu=True): return lambda P: f(K.visage(CT + (P - CT) / KT, p) if tordu else CT + (P - CT) / KT) * KT


def repos(nom, P, p): return P if nom not in TETE else CT + (P - CT) / KT if nom == 'casquette' else K.visage(CT + (P - CT) / KT, p)


def pieces(p):
    """(nom, distance, boîte, finesse, triangles, grandeur dans l'image, peinture)."""
    L = []
    L.append(('tete', lambda P: K.tete(P, p), (-0.115, 1.452, -0.135), (0.115, 1.83, 0.135), 0.0026, 1900, 2.6, S.tete))
    for h in (True, False): L.append(('dents_h' if h else 'dents_b', lambda P, h=h: K.dents(P, p, h), (-0.036, 1.60, 0.03), (0.036, 1.66, 0.092), 0.0010, 170, 1.9, lambda P, q, c, h=h: S.dents(P, q, c, h)))
    if p.femme: L.append(('cheveux', lambda P: K.cheveux(P, p), (-0.10, 1.66, -0.13), (0.10, 1.84, 0.10), 0.0028, 640, 1.3, S.cheveux))
    if p.casquette: L.append(('casquette', lambda P: casquette(P, p), (-0.13, 1.68, -0.15), (0.13, 1.83, 0.17), 0.0030, 420, 1.3, peindre_casquette))
    for c, n in ((1, 'g'), (-1, 'd')):
        m = p.manche if np.isscalar(p.manche) else p.manche[0 if c > 0 else 1]; x0, x1 = sorted((0.16 * c, 0.36 * c))
        L.append(('bras_' + n, lambda P, c=c, m=m: np.maximum(K.avant_bras(P, c, p), (m - 0.14 - K.long_bras(P, c)) * 0.30), (x0, 0.86, -0.08), (x1, 1.40, 0.08), 0.0040, 190, 1.15, lambda P, q, k, c=c: S.bras(P, q, k, c)))
        x0, x1 = sorted((0.24 * c, 0.40 * c)); L.append(('main_' + n, lambda P, c=c: K.main(P, c, p), (x0, 0.68, -0.09), (x1, 0.95, 0.09), 0.0024, 460, 1.35, lambda P, q, k, c=c: S.main(P, q, k, c)))
        x0, x1 = sorted((0.03 * c, 0.21 * c)); L.append(('pied_' + n, lambda P, c=c: K.chaussure(P, c, p), (x0, -0.01, -0.12), (x1, 0.17, 0.23), 0.0044, 200, 0.75, lambda P, q, k, c=c: S.pied(P, q, k, c)))
    L.append(('haut', lambda P: K.haut(P, p), (-0.40, 0.84, -0.22), (0.40, 1.56, 0.20), 0.0058, 1100, 1.0, S.haut)); L.append(('bas', lambda P: K.pantalon(P, p), (-0.24, 0.03, -0.18), (0.24, 1.05, 0.18), 0.0058, 700, 0.85, S.bas)); return L


def oeil_facettes(c):
    """Œil : demi-sphère tournée vers l'avant."""
    o = K.TC + V(0.0310 * c, 0.0010, 0.0660); n, m = 10, 5; v = [o + V(0, 0, 0.0144)]; f = []
    for i in range(1, m + 1):
        a = i / m * 1.75
        for j in range(n): b = 2 * np.pi * j / n; v.append(o + 0.0144 * V(np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)))
    for j in range(n): f.append((0, 1 + j, 1 + (j + 1) % n))
    for i in range(m - 1):
        for j in range(n): a, b, e, d = 1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j; f += [(a, d, e), (a, e, b)]
    return np.array(v), np.array(f)


def poids(nom, P):
    """Deux os et leur part, pour chaque sommet."""
    n = len(P); a = np.zeros(n, int); b = np.zeros(n, int); w = np.ones(n); y = P[:, 1]; q = P - K.TC
    if nom == 'tete':
        cou = pas(1.600, 1.525, y) * pas(0.030, 0.005, P[:, 2] + 0.35 * (1.575 - y)); m = pas(-0.0470, -0.0680, q[:, 1] + 0.10 * np.maximum(0, 0.05 - q[:, 2])) * pas(-0.015, 0.045, q[:, 2]) * pas(1.545, 1.572, y)
        a[:] = NUM['tete']; b[:] = np.where(m > cou, NUM['machoire'], NUM['cou']); w = 1 - np.maximum(m, cou); t = pas(1.500, 1.455, y); k = (cou > 0.98); a[k] = NUM['cou']; b[k] = NUM['torse']; w[k] = 1 - t[k]
    elif nom in ('dents_h', 'cheveux', 'casquette', 'oeil_g', 'oeil_d'): a[:] = b[:] = NUM['tete']
    elif nom == 'dents_b': a[:] = b[:] = NUM['machoire']
    elif nom[:4] in ('bras', 'main'):
        c = 1 if nom[-1] == 'g' else -1; s = nom[-1]; l = K.long_bras(P, c)
        if nom[:4] == 'bras': k = pas(0.44, 0.56, l); a[:] = NUM['bras_' + s]; b[:] = NUM['avantbras_' + s]; w = 1 - k; m = l > 0.90; a[m] = NUM['avantbras_' + s]; b[m] = NUM['main_' + s]; w[m] = 1 - pas(0.94, 1.03, l[m])
        else: k = pas(0.915, 0.885, y); a[:] = NUM['avantbras_' + s]; b[:] = NUM['main_' + s]; w = 1 - k; d = pas(0.838, 0.800, y); m = y < 0.845; a[m] = NUM['main_' + s]; b[m] = NUM['doigts_' + s]; w[m] = 1 - d[m]
    elif nom == 'haut':
        a[:] = NUM['torse']; k = pas(1.070, 0.980, y); b[:] = NUM['hanches']; w = 1 - k
        for c, s in ((1, 'g'), (-1, 'd')):
            x = P[:, 0] * c; l = K.long_bras(P, c); ep = pas(0.125, 0.205, x + 0.10 * (1.42 - y) * 0) * ((y > 1.16) | (x > 0.20)); m = ep > 0.01; a[m] = NUM['bras_' + s]; b[m] = NUM['torse']; w[m] = ep[m]; e = (x > 0.19) & (l > 0.40); a[e] = NUM['bras_' + s]; b[e] = NUM['avantbras_' + s]; w[e] = 1 - pas(0.44, 0.56, l[e]); m = (x > 0.19) & (l > 0.92); a[m] = NUM['avantbras_' + s]; b[m] = NUM['main_' + s]; w[m] = 1 - 0.4 * pas(0.96, 1.05, l[m])
    elif nom == 'bas':
        for c, s in ((1, 'g'), (-1, 'd')):
            m = P[:, 0] * c >= 0; h = pas(0.84, 0.97, y + 0.35 * np.maximum(0, 0.03 - np.abs(P[:, 0]))); a[m] = NUM['cuisse_' + s]; b[m] = NUM['hanches']; w[m] = 1 - h[m]; g = m & (y < 0.62); a[g] = NUM['cuisse_' + s]; b[g] = NUM['tibia_' + s]; w[g] = pas(0.44, 0.56, y[g])
    elif nom[:4] == 'pied': s = nom[-1]; a[:] = NUM['pied_' + s]; b[:] = NUM['tibia_' + s]; w = 1 - pas(0.075, 0.125, y)
    return a, b, w


def fabriquer(nom, p, vers, taille, blender, leger=1.0, de_loin=False):
    global KT; KT = p.tete_forte; t0 = time.time(); Ps = pieces(p); Ps = loin(p, Ps) if de_loin else simple(p, Ps) if p.simple else Ps; brut = nom; nom = nom + '_loin' if de_loin else nom; D = dict(noms=[], marge=2.5 / taille); fonc = {}
    Ps = [(n, grandir(f, p, n != 'casquette'), tuple(CT + (V(*lo) - CT) * KT), tuple(CT + (V(*hi) - CT) * KT), e, b, ech, m) if n in TETE else (n, f, lo, hi, e, b, ech, m) for n, f, lo, hi, e, b, ech, m in Ps]
    for (n, f, lo, hi, e, but, ech, mat) in Ps:
        D['noms'].append(n); D[n + '_but'] = max(24, int(but * leger)); D[n + '_ech'] = ech; fonc[n] = (f, mat)
    for c, s in ((1, 'oeil_g'), (-1, 'oeil_d')):
        v, q = oeil_facettes(c); v = CT + (K.visage(v, p, True) - CT) * KT; D['noms'].append(s); D[s + '_v'] = v; D[s + '_f'] = q; D[s + '_but'] = 24 if de_loin else 200; D[s + '_ech'] = 2.6 if de_loin else 3.4; fonc[s] = (grandir(lambda P, c=c: K.oeil(P, c), p), lambda P, q, k, c=c: S.oeil(P, q, k, c))
    garde = os.environ.get('MORTS_FORMES'); g = garde and os.path.join(garde, 'formes_%s.npz' % nom)          # formes gardées : pour ne refaire que la peinture
    if g and os.path.exists(g): B = np.load(g)
    else:
        gs = garde and os.path.join(garde, 'sculpture_%s.npz' % brut); sc0 = np.load(gs) if gs and os.path.exists(gs) else None
        for (n, f, lo_, hi_, e, but, ech, mat) in Ps: v, q = (sc0[n + '_v'], sc0[n + '_f']) if sc0 is not None and n + '_v' in sc0 else facettes(f, lo_, hi_, e); D[n + '_v'] = v; D[n + '_f'] = q
        if gs and sc0 is None and not de_loin: np.savez(gs, **D)
        print('  %s : sculpté en %.0f s' % (nom, time.time() - t0), flush=True); tmp = tempfile.mkdtemp(prefix='mort_'); np.savez(tmp + '/a.npz', **D)
        env = dict(os.environ); env.pop('PYTHONPATH', None); r = subprocess.run([blender, os.path.join(ICI, 'maille_blender.py'), tmp + '/a.npz', g or tmp + '/b.npz'], env=env, capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-1500:])
        B = dict(np.load(g or tmp + '/b.npz')); [os.unlink(tmp + '/' + f) for f in os.listdir(tmp)]; os.rmdir(tmp); print('  réduit et déplié en %.0f s' % (time.time() - t0), flush=True)
    from atelier import Scene, _remplir
    tris = {n: (B[n + '_p'], B[n + '_n'], B[n + '_uv']) for n in D['noms']}; tout = np.concatenate([t[0] for t in tris.values()]); sc = Scene(np.concatenate([tout, tout[:, 2:]], 1))
    H = W = taille; coul = np.zeros((H, W, 3)); norm = np.zeros((H, W, 4)); plein = np.zeros((H, W), bool); som = []
    for n in D['noms']:
        P, N, uv = tris[n]; f, mat = fonc[n]; uvp = np.stack([uv[..., 0] * W, (1 - uv[..., 1]) * H], -1); PP, NN, ID = np.zeros((H, W, 3)), np.zeros((H, W, 3)), np.full((H, W), -1, np.int64)
        _remplir(np.concatenate([uvp, uvp[:, 2:]], 1), np.concatenate([P, P[:, 2:]], 1), np.concatenate([N, N[:, 2:]], 1), PP, NN, ID, 0); m = (ID >= 0) & ~plein; q = PP[m]; nb = NN[m]; nb /= np.linalg.norm(nb, axis=1, keepdims=True) + 1e-9
        rp = repos(n, q, p) - K.TC; mince = (np.abs(rp[:, 0]) > 0.064) & (np.abs(rp[:, 1] + 0.004) < 0.042) & (np.abs(rp[:, 2] + 0.010) < 0.030) & (n == 'tete')             # l'oreille, trop mince : on garde le maillage
        for _ in range(3): g = gradient(f, q, 0.0010); d = np.where(mince, 0, f(q)); q = q - g * np.clip(d, -0.006, 0.006)[:, None]
        g = gradient(f, q, 0.0010); bad = (g * nb).sum(1) < 0.35; bad |= mince; g[bad] = nb[bad]; creux = np.clip(1 - f(q + g * 0.010) / 0.010, 0, 1); creux2 = np.clip(1 - f(q + g * 0.003) / 0.003, 0, 1)
        c, h, b = mat(repos(n, q, p), p, creux)
        # relief fin : pente de h lue entre points voisins de l'image
        Q, HI = np.zeros((H, W, 3)), np.zeros((H, W)); Q[m] = q; HI[m] = h; ok = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1); a1, a2 = np.roll(Q, -1, 1) - np.roll(Q, 1, 1), np.roll(Q, -1, 0) - np.roll(Q, 1, 0); d1, d2 = np.roll(HI, -1, 1) - np.roll(HI, 1, 1), np.roll(HI, -1, 0) - np.roll(HI, 1, 0)
        a1, a2, d1, d2 = a1[m], a2[m], d1[m], d2[m]; g11, g22, g12 = (a1 * a1).sum(1), (a2 * a2).sum(1), (a1 * a2).sum(1); de = np.maximum(g11 * g22 - g12 ** 2, 1e-16); u1, u2 = (g22 * d1 - g12 * d2) / de, (g11 * d2 - g12 * d1) / de
        pente = a1 * u1[:, None] + a2 * u2[:, None]; lp = np.linalg.norm(pente, axis=1, keepdims=True); pente = np.where((ok[m] & (np.sqrt(np.maximum(g11, g22)) < 0.02))[:, None], pente * np.minimum(1, 0.9 / (lp + 1e-9)), 0); nh = g - pente; nh /= np.linalg.norm(nh, axis=1, keepdims=True)
        o = np.maximum(sc.voir(q + g * 0.002, g, 16, 0.22, -99)[:, 2], sc.voir(PP[m] + nb * 0.0035, nb, 12, 0.22, -99)[:, 2]); om = np.maximum(0.36, (0.30 + 0.70 * np.clip(o, 0, 1) ** 1.1) * (1 - 0.40 * creux2 - 0.15 * creux))
        om = np.where(mince, np.maximum(om, 0.78), om)
        c = c * om[:, None]
        relief = np.clip(1 + 0.30 * ((nh - g) @ V(-0.25, 0.80, 0.45)), 0.6, 1.35); c = c * relief[:, None]                # un peu de relief déjà cuit : l'image se tient seule, sans le shader
        coul[m] = c; norm[m] = np.concatenate([nh * 0.5 + 0.5, np.clip(b, 0, 1)[:, None]], 1); plein |= m
        i, j, w = poids(n, repos(n, P.reshape(-1, 3), p)); v = np.zeros(len(w), [('p', '<f4', 3), ('uv', '<f4', 2), ('c', 'u1', 4), ('n', 'i1', 4), ('o', 'u1', 4)]); v['p'] = P.reshape(-1, 3); v['uv'] = (uvp / [W, H]).reshape(-1, 2); v['c'] = 255; nn = N.reshape(-1, 3); v['n'][:, :3] = np.round(nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9) * 127); v['o'][:, 0] = i; v['o'][:, 1] = j; v['o'][:, 2] = np.round(w * 255); som.append(v)
    ix = ndimage.distance_transform_edt(~plein, return_distances=False, return_indices=True); coul, norm = coul[tuple(ix)], norm[tuple(ix)]; os.makedirs(vers + '/cine', exist_ok=True); os.makedirs(vers + '/textures/cine', exist_ok=True)
    Image.fromarray((np.clip(coul, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB').save(vers + '/textures/cine/mort_%s.png' % nom, optimize=True); Image.fromarray((np.clip(norm, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').resize((max(256, taille // 2), max(256, taille // 2)), Image.BOX).save(vers + '/textures/cine/mort_%s_n.png' % nom, optimize=True)
    v = np.concatenate(som); CO, TE = V(1.24, 0.885, 1.32), V(2.30, 1.86, 2.05) / KT; CB = CT * CO if p.simple else CT
    if p.simple: t = np.concatenate([np.full(len(tris[n][0]) * 3, n in TETE) for n in D['noms']]); v['p'] = np.where(t[:, None], CB + (v['p'] - CT) * TE, v['p'] * CO)       # carrure des personnages en blocs : tête forte, corps trapu
    b = bytearray(b'HZS1' + struct.pack('<i', len(OS)))
    for n, par, pv in OS:
        if n in ('tete', 'machoire'): pv = tuple(CB + (V(*pv) - CT) * KT * (TE if p.simple else 1)) if p.simple or n == 'machoire' else pv
        elif p.simple: pv = tuple(V(*pv) * CO)
        b += struct.pack('<H', len(n)) + n.encode() + struct.pack('<b3f', -1 if par is None else NUM[par], *pv)
    b += struct.pack('<i', len(v)) + v.tobytes(); open(vers + '/cine/mort_%s.bin' % nom, 'wb').write(b); print('  %s : %d triangles, %d Ko, %.0f s' % (nom, len(v) // 3, len(b) // 1024, time.time() - t0), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]; vers = os.path.join(ICI, '../../src/client/resources/assets/heralisz_utils'); taille = 1024; leger = 1.0; dl = '--loin' in a; a = [x for x in a if x != '--loin']
    for o in ('--vers', '--taille', '--leger'):
        if o in a: i = a.index(o); val = a[i + 1]; del a[i:i + 2]; vers, taille, leger = (val, taille, leger) if o == '--vers' else (vers, int(val), leger) if o == '--taille' else (vers, taille, float(val))
    for n in a or MORTS: fabriquer(n, MORTS[n], vers, taille, os.environ.get('BLENDER_PY', 'python3'), leger, dl)
