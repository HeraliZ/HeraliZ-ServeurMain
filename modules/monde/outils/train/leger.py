"""Ce que le dessin rapide de la rame (RameRendu, RameMaille) attend en plus des modèles : python leger.py [--vers DOSSIER]

1. Images trouées à part : lettres de la caisse (groupe « lettres ») et sang au sol (« taches »), dessinés avec les vitres, en fondu ; tout le reste est
   plein, la carte graphique n'a plus à regarder chaque point pour savoir s'il est troué.
2. Fond des baies : au-delà de 18 blocs, l'intérieur d'une voiture vide n'est plus dessiné ; une image de cet intérieur, vu de chaque côté et de chaque
   bout, est tendue derrière les baies et les portes (train/fond.bin, textures/train/fond.png). Les baies d'en face y sont vides : on voit au travers."""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import differe
from epave import DT, ecrire, lire

ICI = os.path.dirname(os.path.abspath(__file__)); VOITURES = ('voiture_a', 'voiture_b', 'voiture_c', 'fourgon')
X, Y0, Y1, Z, BX, BZ, BY = 10.95, 1.13, 4.03, 2.0, 10.60, 0.80, 3.75; D = 48                 # panneau, bouts, points par bloc
OY, OZ = 3.25, 17.0                                                                              # l'œil du passant : un peu plus haut que les baies, pour voir les banquettes
L0, L1 = np.array([0.2, 1, -0.7]) / 1.237, np.array([-0.2, 1, 0.7]) / 1.237


def trouees(dossier, nom):
    f = '%s/train/%s.bin' % (dossier, nom); G = []; A = {}; T = {}
    for g in lire(f):
        if g[2] in (1, 4): G.append(g); continue
        if g[1] not in A: A[g[1]] = np.asarray(Image.open(dossier + '/textures/train/' + g[1].rsplit('/', 1)[1]).convert('RGBA'))[..., 3]
        a, v = A[g[1]], g[5]; h, w = a.shape; lo = np.floor(v['uv'].min(1) * (w, h)).astype(int); hi = np.ceil(v['uv'].max(1) * (w, h)).astype(int)
        t = np.array([(a[l[1]:max(b[1], l[1] + 1), l[0]:max(b[0], l[0] + 1)] < 128).mean() > 0.05 for l, b in zip(lo, hi)], bool)
        if t.any(): T.setdefault(('taches' if g[2] == 2 else 'lettres', g[1]), []).append(v[t]); g = list(g); g[5] = v[~t]
        G.append(g)
    if not T: return 0
    G += [[n, t, 1, (0, 0, 0), -1, np.concatenate(L)] for (n, t), L in T.items()]; ecrire(f, G); return sum(len(v) for L in T.values() for v in L)


def vue(dossier, G, oeil, vise, l, y0, y1, w, portes=()):
    """Intérieur vu par une ouverture de y0 à y1, à w blocs de l'œil : couleur telle que le jeu l'éclairerait, transparent là où il n'y a rien."""
    oy = oeil[1]; h = 2 * max(oy - y0, y1 - oy); H = int(round(h * D / 2)) * 2; h = H / D; V = differe.Vue(int(round(l * D)), H, oeil, vise, np.degrees(2 * np.arctan(h / 2 / w)), sur=2)
    for nom, tex, nat, gl, porte, v in G:
        if not (nat in (2, 3) and nom != 'feux' or nom == 'taches' or (porte in portes or porte >= 100) and nat == 0): continue
        i = np.array([0, 1, 2, 0, 2, 3]); T = v[:, i].reshape(-1, 3); c = T['c'] / 255.0; n = T['n'][..., :3] / 127.0; k = np.minimum(1, (np.maximum(0, n @ L0) + np.maximum(0, n @ L1)) * 0.6 + 0.4) if nat != 3 else 1.0
        c = c.copy(); c[..., :3] *= k[..., None] if nat != 3 else 1.0; V.ajouter(T['p'], T['uv'], n, c, Image.open(dossier + '/textures/train/' + tex.rsplit('/', 1)[1]), cull=True)
    col = V.matieres()[0]; a = (V.id >= 0).astype(np.float32); s = V.sur; f = lambda q: q.reshape(V.h // s, s, V.w // s, s, -1).mean((1, 3)); a2 = f(a)[..., 0]; c = f(col * a[..., None]) / np.maximum(a2, 1e-6)[..., None]
    p = ndimage.distance_transform_edt(a2 < 0.02, return_distances=False, return_indices=True); c = c[p[0], p[1]]                                               # pas de liseré noir autour des trous
    haut = int(round((oy + h / 2 - y1) * D)); return np.concatenate([c, a2[..., None]], -1)[haut:haut + int(round((y1 - y0) * D))]


def fond(dossier):
    l, h, b, bh = 2 * X, Y1 - Y0, 2 * BZ, BY - Y0; W1, H1, W2, H2 = [int(round(q * D)) for q in (l, h, b, bh)]; W, H = W1 + W2 + 8, 8 * (H1 + 4); im = np.zeros((H, W, 4), np.float32); G = []; mb = (Y0 + BY) / 2
    for i, n in enumerate(VOITURES):
        g = lire('%s/train/%s.bin' % (dossier, n)); q = np.zeros((4, 4), DT); q['c'] = 255; q['n'] = [0, 127, 0, 0][:q['n'].shape[-1]]
        for k, s in enumerate((1, -1)):
            y = (2 * i + k) * (H1 + 4); a = vue(dossier, g, (0, OY, OZ * s), (0, OY, 0), l, Y0, Y1, OZ - Z, (0, 2) if s > 0 else (1, 3)); im[y:y + H1, :W1] = a; im[y + H1:y + H1 + 4, :W1] = a[-1:]
            e = vue(dossier, g, (400 * s, mb, 0), (0, mb, 0), b, Y0, BY, 400 - BX); im[y:y + H2, W1 + 8:W1 + 8 + W2] = e
            q['p'][k] = [(-X * s, Y0, Z * s), (X * s, Y0, Z * s), (X * s, Y1, Z * s), (-X * s, Y1, Z * s)]; q['uv'][k] = [(0, (y + H1) / H), (W1 / W, (y + H1) / H), (W1 / W, y / H), (0, y / H)]
            u0, u1 = (W1 + 8) / W, (W1 + 8 + W2) / W; q['p'][2 + k] = [(BX * s, Y0, BZ * s), (BX * s, Y0, -BZ * s), (BX * s, BY, -BZ * s), (BX * s, BY, BZ * s)]; q['uv'][2 + k] = [(u0, (y + H2) / H), (u1, (y + H2) / H), (u1, y / H), (u0, y / H)]
        G.append([n, 'heralisz_utils:textures/train/fond.png', 1, (0, 0, 0), -1, q])
    Image.fromarray((np.clip(im, 0, 1) * 255).round().astype(np.uint8), 'RGBA').save(dossier + '/textures/train/fond.png', optimize=True); ecrire(dossier + '/train/fond.bin', G); print('fond %dx%d' % (W, H))


def tout(dossier):
    for n in VOITURES + ('automotrice', 'loco'): print('%-12s %d faces trouées à part' % (n, trouees(dossier, n)))
    fond(dossier)


if __name__ == '__main__':
    a = sys.argv[1:]; tout(a[a.index('--vers') + 1] if '--vers' in a else os.path.join(ICI, '../../src/client/resources/assets/heralisz_utils'))
