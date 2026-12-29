"""Barème du butin par lieu : le nombre de conteneurs T1 à T6 que chaque lieu avait avec ses bâtiments fabriqués (anciennes/bareme_butin.json).
Les anciens bâtiments gardent tous leurs meubles d'origine, souvent plus nombreux : jeu.py s'en sert pour remplir moins de conteneurs à la fois dans un lieu qui
dépasse son barème (aucun bâtiment n'est vidé, le lieu ne donne pas plus qu'avant). À refaire seulement si le barème voulu change :

    HZ_ANCIENS=0 HZ_VILLES=villes/fabriques python assembler.py plan && HZ_ANCIENS=0 HZ_VILLES=villes/fabriques python jeu.py > journal.txt
    python anciennes/bareme.py journal.txt          (puis refaire le plan normal)
"""
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
FICHIER = ICI / "bareme_butin.json"


def lire():
    return json.loads(FICHIER.read_text())["lieux"] if FICHIER.exists() else {}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    import plan as PL
    noms = {q["nom"]: q["id"] for q in PL.ZONES + PL.LIEUX + PL.HAMEAUX}
    out = {}
    for l in Path(sys.argv[1]).read_text().splitlines():
        m = re.match(r"- (.+?) : \d+ conteneurs \((\d+) (\d+) (\d+) (\d+) (\d+) (\d+)\)", l)
        if m and m[1] in noms:
            out[noms[m[1]]] = [int(m[k]) for k in range(2, 8)]
    FICHIER.write_text(json.dumps({"lisez": ["Conteneurs T1 à T6 de chaque lieu avec ses bâtiments fabriqués (plan du 28/12) : le barème du butin par lieu.",
                                             "Écrit par anciennes/bareme.py, lu par jeu.py (zones_de_loot)."], "lieux": out}, ensure_ascii=False, indent=1) + "\n")
    print(FICHIER, len(out), "lieux")
