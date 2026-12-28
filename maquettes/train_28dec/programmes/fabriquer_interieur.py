"""Fabrique les voitures avec les nouvelles matières, HORS du module : python fabriquer_interieur.py 1|2 DOSSIER [--vite]
--vite : la voiture a seule, pour juger ; sinon les quatre voitures et la motrice, images trouées, fond des baies, épaves et versions de loin."""
import shutil
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[3]; T = R / 'modules/monde/outils/train'; A = R / 'modules/monde/src/client/resources/assets/heralisz_utils'
sys.dont_write_bytecode = True; sys.path[:0] = [str(T), str(Path(__file__).parent)]

if __name__ == '__main__':
    v, vers, vite = int(sys.argv[1]), Path(sys.argv[2]).resolve(), '--vite' in sys.argv; assert R / 'modules' not in vers.parents, 'jamais dans modules/'
    (vers / 'train').mkdir(parents=True, exist_ok=True); (vers / 'textures/train').mkdir(parents=True, exist_ok=True); t = time.time()
    import matieres_neuves as N, voitures as V
    N.poser(v)

    def finir(at, ms):
        at.cuire(); at.image.save(vers / ('textures/train/%s.png' % at.tex), optimize=not vite)
        for m in ms: print('  %-14s %5d faces, %4d Ko' % (m.nom, m.faces(), m.ecrire(str(vers / ('train/%s.bin' % m.nom))) // 1024), flush=True)
    if vite: at, ms = V.construire(('voiture_a',)); finir(at, ms.values())
    else:
        import motrice
        atv, ms = V.construire(); at, m = motrice.construire(atv); finir(atv, ms.values()); finir(at, [m])
        for f in ('loco.bin', 'bogie_loco.bin', 'bogie_voiture.bin', 'essieu.bin'): shutil.copy(A / 'train' / f, vers / 'train' / f)
        for f in ('loco.png', 'bogie.png', 'soufflet.png'): shutil.copy(A / 'textures/train' / f, vers / 'textures/train' / f)
        import epave, leger
        leger.tout(str(vers)); epave.tout(str(vers))
    print('fini en %.0f s' % (time.time() - t))
