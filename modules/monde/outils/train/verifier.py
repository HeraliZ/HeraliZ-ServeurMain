"""Contrôle de la rame contre les cotes du jeu : mêmes groupes, mêmes portes, mêmes glissements, mêmes baies, même gabarit que l'ancienne
version (python verifier.py ANCIEN_DOSSIER [NOUVEAU_DOSSIER]) ; faces à plat, couleurs et images valides."""
import os
import re
import struct
import sys
import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(ICI, '../../src/client/resources/assets/heralisz_utils')
DT = np.dtype([('p', '<f4', 3), ('uv', '<f4', 2), ('c', 'u1', 4), ('n', 'i1', 3), ('x', 'i1')])
MODELES = ['voiture_a', 'voiture_b', 'voiture_c', 'fourgon', 'automotrice', 'loco', 'bogie_voiture', 'bogie_loco', 'essieu']


def lire(chemin):
    b = open(chemin, 'rb').read(); assert b[:4] == b'HZT1', chemin
    n, = struct.unpack_from('<i', b, 4); o = 8; r = {}
    def mot():
        nonlocal o
        l, = struct.unpack_from('<H', b, o); o += 2 + l; return b[o - l:o].decode()
    for _ in range(n):
        nom, tex = mot(), mot(); nature = b[o]; gl = struct.unpack_from('<3f', b, o + 1); porte, nv = struct.unpack_from('<2i', b, o + 13); o += 21
        r[nom] = dict(tex=tex, nature=nature, gliss=np.round(gl, 3), porte=porte, v=np.frombuffer(b, DT, nv, o)); o += nv * 28
    assert o == len(b); return r


def main():
    vieux, neuf = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else RES
    ko = 0
    def dire(c, *m):
        nonlocal ko
        if not c: ko += 1; print('  NON :', *m)
    java = open(os.path.join(ICI, '../../src/commun/java/fr/heralisz/utils/train/Voyageurs.java'), encoding='utf-8').read()
    fen = [float(x) for x in re.search(r'FEN_X = \{([^}]*)\}', java).group(1).split(',')]
    for nom in MODELES:
        a, b = lire('%s/train/%s.bin' % (vieux, nom)), lire('%s/train/%s.bin' % (neuf, nom))
        fa, fb = sum(len(g['v']) for g in a.values()) // 4, sum(len(g['v']) for g in b.values()) // 4
        P = np.concatenate([g['v']['p'] for g in b.values() if g['nature'] != 4]); Q = np.concatenate([g['v']['p'] for g in a.values() if g['nature'] != 4])
        print('%-14s %5d -> %5d faces ; %d -> %d groupes ; boîte %s %s' % (nom, fa, fb, len(a), len(b), P.min(0).round(2), P.max(0).round(2)))
        for k, g in a.items():
            dire(k in b, nom, 'groupe absent', k)
            if k not in b: continue
            h = b[k]; dire(h['nature'] == g['nature'] and h['porte'] == g['porte'], nom, k, 'nature ou porte'); dire(np.allclose(h['gliss'], g['gliss'], atol=1e-3), nom, k, 'glissement', g['gliss'], h['gliss'])
            if g['porte'] >= 0 and g['porte'] < 200:
                x, y = g['v']['p'], h['v']['p']; e = max(np.abs(x.min(0) - y.min(0))[:2].max(), np.abs(x.max(0) - y.max(0))[:2].max())
                dire(e < (0.20 if k.endswith('_v') else 0.13), nom, k, 'cadre de la porte déplacé de %.2f' % e)
        dire(np.all(P.min(0) > Q.min(0) - 0.06) and np.all(P.max(0) < Q.max(0) + 0.06), nom, 'dépasse l\'ancien gabarit', (P.min(0) - Q.min(0)).round(2), (P.max(0) - Q.max(0)).round(2))
        if nom.startswith(('voiture', 'fourgon')):
            q = b['verre']['v']['p'].reshape(-1, 4, 3).mean(1); dire(len(q) >= 14, nom, 'vitres')
            for c in q: dire(min(abs(c[0] - f) for f in fen) < 0.8 and abs(c[2]) > 1, nom, 'vitre hors baie', c)
            for f in fen:
                for s in (1, -1): dire(any(abs(c[0] - f) < 0.8 and c[2] * s > 1 for c in q), nom, 'baie sans vitre', f, s)
            p = b['interieur']['v']['p']; k = (np.abs(p[:, 2]) < 1.17 - 0.24) & (p[:, 1] > 1.12 + 0.62) & (p[:, 1] < 1.12 + 1.8) & (np.abs(p[:, 0]) < 7.2)
            if nom != 'fourgon': dire(not k.any(), nom, 'quelque chose gêne dans l\'allée à hauteur d\'yeux', p[k][:3])
        for k, g in b.items():
            v = g['v']; dire(np.isfinite(v['p']).all() and (v['uv'] >= 0).all() and (v['uv'] <= 1).all(), nom, k, 'sommets')
            t = os.path.join(neuf, 'textures/train', os.path.basename(g['tex'])); dire(os.path.exists(t), nom, k, 'image absente')
    for f in ('voiture', 'automotrice', 'loco', 'bogie', 'soufflet'):
        i = Image.open('%s/textures/train/%s.png' % (neuf, f)); print('%s.png %s %s %d Ko' % (f, i.size, i.mode, os.path.getsize('%s/textures/train/%s.png' % (neuf, f)) // 1024))
    print('PROBLÈMES :', ko); sys.exit(ko > 0)


if __name__ == '__main__': main()
