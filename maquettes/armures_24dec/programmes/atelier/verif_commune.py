"""Livraison commune (dossier de l'autre relecteur) : mes faces de près y sont-elles intactes ? Totaux de près et de loin comptés dans les fichiers livrés."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
F = Path(sys.argv[1]); M = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); O = Path('TRAVAIL/armures/avant_repo/modules/equipement/src/client/resources/assets/heraliz_armory')
P = ('head', 'face', 'chest', 'vest', 'hands', 'legs', 'knees', 'feet'); ONZE = 'citadin ranger gardien cobra siberie vipere belier blizzard ours mastodonte meute'.split(); pb = 0
FAC = ("DOWN", "UP", "WEST", "NORTH", "EAST", "SOUTH")
def pres(d, cle):
    out = {}
    for p, l in (d.get(cle) or {}).items():
        l = [{k: (sorted(v) if k == 'faces' and isinstance(v, list) else v) for k, v in c.items() if k not in ('detail', 'petit')} for c in l if not c.get('loin')]
        if l: out[p] = l
    return out
def petit(d, cle):
    neuf = 'loin_de' in d; return {p: [bool(c.get('petit') if neuf else c.get('detail')) for c in l if not c.get('loin')] for p, l in (d.get(cle) or {}).items() if any(not c.get('loin') for c in l)}
def compter(d, loin):
    n = 0
    for l in (d.get('parts') or {}).values():
        for c in l:
            if (loin and c.get('detail')) or (not loin and c.get('loin')): continue
            n += len(c.get('faces', FAC))
    for l in (d.get('faces') or {}).values():
        for c in l:
            if (loin and c.get('detail')) or (not loin and c.get('loin')): continue
            n += 1
    return n
sys.path.insert(0, str(Path(__file__).parent)); from mesures_fn import mesurer, interieur_
T = {}
for n in ONZE + ['rescape', 'woodland']:
    a = [0, 0]; o = [0, 0]; k = 0
    for p in P:
        f, m = F / f'armor/{n}/{p}.json', M / f'armor/{n}/{p}.json'; v = O / f'armor/{n}/{p}.json'
        if v.exists(): d = json.loads(v.read_text()); o[0] += compter(d, False); o[1] += compter(d, True)
        if not m.exists() and not f.exists(): continue
        if not f.exists():
            dep = Path('DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory') / f'armor/{n}/{p}.json'
            if dep.exists() and dep.read_bytes() == m.read_bytes(): f = m
            else: pb += 1; print('MANQUE dans la livraison commune :', n, p); continue
        x, y = json.loads(f.read_text()), json.loads(m.read_text()); k += 1; a[0] += compter(x, False); a[1] += compter(x, True)
        for cle in ('parts', 'slim_parts', 'faces'):
            if pres(x, cle) != pres(y, cle): pb += 1; print('DIFFÉRENT de près :', n, p, cle)
            if petit(x, cle) != petit(y, cle): pb += 1; print('repère « petit » différent :', n, p, cle)
        if p == 'vest' and max(abs(i - j) for i, j in zip(interieur_(x), interieur_(y))) > .002: pb += 1; print('INTÉRIEUR DU GILET lu par le jeu :', n, interieur_(y), '->', interieur_(x))
        for fin in (False, True):
            u, v = mesurer(x, fin), mesurer(y, fin)
            for q in v:
                for i, nom in enumerate(('boîte', 'base')):
                    g, h = u.get(q, (None, None))[i], v[q][i]
                    if i == 0 and (p != 'chest' or v[q][1] is not None): continue      # le jeu ne lit la boîte que pour un torse sans « base » (GearLayering.centered)
                    if (g is None) != (h is None) or (g is not None and np.abs(g - h).max() > (.6 if i == 0 else .002)): pb += 1; print('MESURE', nom, n, p, q, None if h is None else h.tolist(), '->', None if g is None else g.tolist())
        for c in ('texture', 'texture_size', 'hide_hat', 'translucent', 'groups'):
            if x.get(c) != y.get(c): pb += 1; print('clé différente :', n, p, c)
    T[n] = (*o, *a); print(f'{n:11s} {k} pièces | avant {o[0]} / {o[1]} | livré {a[0]} / {a[1]}')
for t in sorted((M / 'textures/models/armor').glob('*.png')):
    g = F / f'textures/models/armor/{t.name}'
    if not g.exists(): pb += 1; print('IMAGE MANQUANTE', t.name); continue
    a, b = np.asarray(Image.open(t).convert('RGBA')), np.asarray(Image.open(g).convert('RGBA')); e = ((a != b).any(2) & (a[..., 3] > 0)).sum(); pb += e > 0; print(f'image {t.stem}: points peints modifiés {e}, ajoutés {((a != b).any(2)).mean():.1%}')
for s in ('textures/item', 'models/item'):
    for t in sorted((M / s).glob('*')):
        r = Path('DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory') / s / t.name
        if not ((F / s / t.name).exists() or r.exists()): pb += 1; print('ICÔNE MANQUANTE', t.name)
dix = ONZE[:10]; print('moyenne des dix', [round(sum(T[n][i] for n in dix) / 10) for i in range(4)]); print('PROBLÈMES :', pb)
