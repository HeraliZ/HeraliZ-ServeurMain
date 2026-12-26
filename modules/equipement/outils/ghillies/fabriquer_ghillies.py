#!/usr/bin/env python3
"""Écrit les 18 ghillies : deux formes (geo/ghillie_full, ghillie_leafy), neuf images chacune (textures/armor) et leurs icônes 64 x 64 (textures/item).
python modules/equipement/outils/ghillies/fabriquer_ghillies.py [dossier]   (sans dossier : dans les images du mod)
Rien ne se retouche à la main : couleurs et plantes dans milieux.py, formes dans formes.py. Les identifiants sont figés."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parent / 'tenues')]
import formes
from milieux import MILIEUX
MOD = ICI.parents[1] / 'src/client/resources/assets/heraliz_armory'
SORTES = (('ghillie_full', formes.integrale), ('ghillie_leafy', formes.incomplete))


def quads(geo, caches=('_cap', '_bandshort')):
    """Faces du modèle écrit, dans le repère de l'atelier, avec l'éclairage du jeu pour les cartes (normale vers le haut)."""
    g = json.loads(Path(geo).read_text(encoding='utf-8'))['minecraft:geometry'][0]; TW, TH = g['description']['texture_width'], g['description']['texture_height']; Q = []
    F = {'north': ((1, 1, 0), (1, 0, 0), (0, 0, 0), (0, 1, 0), (0, 0, -1)), 'south': ((0, 1, 1), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 0, 1)), 'east': ((1, 1, 1), (1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 0, 0)),
         'west': ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1), (-1, 0, 0)), 'up': ((1, 1, 1), (1, 1, 0), (0, 1, 0), (0, 1, 1), (0, 1, 0)), 'down': ((1, 0, 0), (1, 0, 1), (0, 0, 1), (0, 0, 0), (0, -1, 0))}
    for b in g['bones']:
        if any(c in b['name'] for c in caches): continue
        for c in b['cubes']:
            s = np.array(c['size'], float); o = np.array((-c['origin'][0] - s[0], c['origin'][1], c['origin'][2])); R = np.eye(3); p = np.zeros(3)
            if 'rotation' in c: rx, ry, rz = np.radians(c['rotation']); R = formes.Rz(rz) @ formes.Ry(-ry) @ formes.Rx(-rx); p = np.array((-c['pivot'][0], c['pivot'][1], c['pivot'][2]))
            for k, f in c['uv'].items():
                (u, v), (w, h) = f['uv'], f['uv_size']; q = np.array([o + s * np.array(e) for e in F[k][:4]]); n = R @ np.array(F[k][4], float)
                if len(c['uv']) == 1: n = np.array((n[0], abs(n[1]) + .35, n[2])); n /= np.linalg.norm(n)
                Q.append(((q - p) @ R.T + p, n, np.array([(u, v), (u, v + h), (u + w, v + h), (u + w, v)], float) / (TW, TH)))
    return Q


def icone(geo, image, sortie, clarte=1.0):
    """Tenue seule, de trois quarts, avec le contour sombre d'un point des anciennes icônes : elle reste lisible sur le fond des cases."""
    from icones import cadrer
    a = cadrer([(quads(geo), Image.open(image).convert('RGBA'))], 26, 8, 62); b = np.zeros((64, 64, 4), np.uint8); b[1:63, 1:63] = a; p = b[..., 3] > 0; v = np.zeros_like(p)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): v |= np.roll(p, (dy, dx), (0, 1))
    v &= ~p; b[v] = (*(b[p][:, :3].mean(0) * .28).astype(np.uint8), 255); b[..., :3] = b[..., :3] * clarte; Image.fromarray(b).save(sortie, optimize=True)


def main(racine=MOD, avec_icones=True):
    racine = Path(racine)
    for nom, forme in SORTES:
        f = forme()
        for i, (m, couleurs) in enumerate(MILIEUX.items()):
            t = formes.ecrire(f, couleurs, racine, nom, f'{nom}_{m}', forme=i == 0)
            if avec_icones: (racine / 'textures/item').mkdir(parents=True, exist_ok=True); icone(racine / f'geo/{nom}.geo.json', racine / f'textures/armor/{nom}_{m}.png', racine / f'textures/item/{nom}_{m}.png', .62 if m == 'black' else 1.0)      # la noire reste noire dans l'inventaire
        print(nom, 'image', t, 'cartes et boîtes', sum(len(v) for v in f.os.values()))


if __name__ == '__main__':
    main(*sys.argv[1:2])
