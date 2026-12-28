"""Refabrique la rame : python fabriquer.py [voitures] [motrice] [loco] [bogies] [soufflet] [--vers DOSSIER]

Écrit train/<véhicule>.bin (HZT1) et textures/train/<image>.png dans les ressources du module Monde (ou DOSSIER). Matières : dossiers
de photos CC0 (ambientCG, fichiers « 1K-JPG ») donnés par la variable MATIERES, séparés par « : ». Compter deux à quatre minutes. Contrôle : verifier.py.
Depuis le 28/12 : intérieur « train soigné » (matieres_28dec.py, version 1) et peinture remise à neuf (matieres.py : couleurs de la livrée, USURE)."""
import os
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))


def main():
    a = sys.argv[1:]; vers = os.path.join(ICI, '../../src/client/resources/assets/heralisz_utils')
    if '--vers' in a:
        i = a.index('--vers'); vers = a[i + 1]; del a[i:i + 2]
    quoi = a or ['voitures', 'motrice', 'loco', 'bogies', 'soufflet']
    v = int(os.environ.get('TRAIN_INTERIEUR', '1'))                              # 1 : « train soigné » (28/12, chêne clair, lin, bleu nuit, laiton) ; 2 : « train actuel » ; 0 : l'intérieur d'avant
    if v: import matieres_28dec; matieres_28dec.poser(v)
    import voitures, motrice, loco, bogies, soufflet
    os.makedirs(vers + '/train', exist_ok=True); os.makedirs(vers + '/textures/train', exist_ok=True)
    t = time.time()

    def finir(at, ms):
        at.cuire(); at.image.save(vers + '/textures/train/%s.png' % at.tex, optimize=True)
        for m in ms: print('  %-14s %5d faces, %4d Ko' % (m.nom, m.faces(), m.ecrire(vers + '/train/%s.bin' % m.nom) // 1024), flush=True)
    if 'voitures' in quoi or 'motrice' in quoi:                                  # la motrice reprend l'image des voitures : toujours ensemble
        atv, ms = voitures.construire(); at, m = motrice.construire(atv)
        finir(atv, ms.values()); finir(at, [m])
    if 'loco' in quoi: at, m = loco.construire(); finir(at, [m])
    if 'bogies' in quoi: at, ms = bogies.construire(); finir(at, ms.values())
    if 'soufflet' in quoi: soufflet.construire().save(vers + '/textures/train/soufflet.png', optimize=True)
    if os.path.exists(vers + '/train/loco.bin') and os.path.exists(vers + '/train/automotrice.bin'): import epave, leger; leger.tout(vers); epave.tout(vers)      # images trouées à part, fond des baies, épaves et versions de loin
    print('fini en %.0f s' % (time.time() - t))


if __name__ == '__main__': main()
