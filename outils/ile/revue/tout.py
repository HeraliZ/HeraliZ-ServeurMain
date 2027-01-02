"""Relance toute la revue de logique sur une carte fabriquée, un programme à la fois (moins de 2 Go chacun, une demi-heure en tout).

    python3 revue/tout.py [premier programme]        depuis outils/ile, après `assembler.py regions`

Dossiers : HZ_CARTE (le monde, défaut sorties/monde ; `poses.json` dedans ou à côté), HZ_REVUE (où vont cache/, sorties/ et rapport.md, défaut ce dossier).
Efface le cache des régions si la carte est plus récente que lui. S'arrête au premier programme qui échoue.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
SUITE = ["lecteur.py cache", "modeles.py", "passe.py", "passe2.py", "c1_portes.py", "c2_acces.py", "c3_meubles.py", "c4_echelle.py", "c5_clotures.py", "c6_dehors.py",
         "c7_terrain.py", "c7b_chutes.py", "rapport.py", "c8_terrains.py"]      # c8 en dernier : le rapport est écrit, puis les terrains de clan rendent leur verdict (code 1 au moindre problème)

if __name__ == "__main__":
    carte = Path(os.environ.get("HZ_CARTE", ICI.parent / "sorties" / "monde"))
    cache = Path(os.environ.get("HZ_REVUE", ICI)) / "cache"
    regions = list((carte / "region").glob("r.*.mca"))
    if not regions:
        sys.exit("aucune région dans %s : lancer d'abord `assembler.py regions`, ou donner HZ_CARTE" % carte)
    debut = next((k for k, s in enumerate(SUITE) if sys.argv[1:] and s.startswith(sys.argv[1])), 0)
    if debut == 0 and cache.exists() and max(f.stat().st_mtime for f in regions) > min((f.stat().st_mtime for f in cache.glob("r.*.npz")), default=0):
        shutil.rmtree(cache)                                           # la carte a changé depuis la dernière lecture
    for s in SUITE[debut:]:
        t = time.time()
        r = subprocess.run([sys.executable, "-I", *s.split()], cwd=ICI)
        print("== %s : code %d, %d s" % (s, r.returncode, time.time() - t), flush=True)
        if r.returncode:
            sys.exit(r.returncode)
