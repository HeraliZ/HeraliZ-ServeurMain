"""Livraison : chaque face lit une zone peinte, aucune zone déjà peinte n'est touchée, fichiers et icônes au complet."""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
sys.path.insert(0, 'TRAVAIL/armures/atelier'); from loger import rects
L = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); A = Path('TRAVAIL/armures/avant_repo/modules/equipement/src/client/resources/assets/heraliz_armory')
for t in sorted((L / 'textures/models/armor').glob('*.png')):
    a, b = np.asarray(Image.open(A / f'textures/models/armor/{t.name}').convert('RGBA')), np.asarray(Image.open(t).convert('RGBA')); ch = (a != b).any(2); print(t.stem, b.shape[:2], Image.open(t).mode, f'ajouté {ch.mean():.1%}, déjà peint touché : {(ch & (a[..., 3] > 0)).sum()} points')
v = n = 0
for f in sorted((L / 'armor').rglob('*.json')):
    d = json.loads(f.read_text()); q = L / d['texture'].split(':')[1]; q = q if q.exists() else A / d['texture'].split(':')[1]; im = np.asarray(Image.open(q).convert('RGBA'))[..., 3]; k = im.shape[1] // d['texture_size'][0]; n += 1; o0 = json.loads((A / f.relative_to(L)).read_text()) if (A / f.relative_to(L)).exists() else None
    if o0: assert {x: o0[x] for x in o0 if x not in ('parts', 'faces', 'slim_parts')} == {x: d[x] for x in d if x not in ('parts', 'faces', 'slim_parts')}, f
    for o, (x0, y0, x1, y1) in rects(d):
        if im[y0 * k:y1 * k, x0 * k:x1 * k].max(initial=0) == 0: v += 1; print('zone vide', f.parent.name, f.stem, o.get('name'))
    for cs in list(d.get('parts', {}).values()) + list(d.get('slim_parts', {}).values()):
        for c in cs: assert all(float(x).is_integer() for x in c['uv']), (f, c)
P = ('head', 'face', 'chest', 'vest', 'hands', 'legs', 'knees', 'feet')
for t in 'citadin ranger gardien cobra siberie vipere belier blizzard ours mastodonte meute'.split():
    for p in P:
        for s in (f'armor/{t}/{p}.json', f'textures/item/{t}_{p}.png', f'models/item/{t}_{p}.json'): assert (L / s).exists() or (A / s).exists(), s
print(n, 'modèles, zones vides :', v, '; les 88 pièces ont modèle, icône et fiche')
