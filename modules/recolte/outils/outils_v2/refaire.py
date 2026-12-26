#!/usr/bin/env python3
"""Outils de récolte (hache, pioche, hache-pioche) : tout refaire.

Chaque outil est décrit une fois (trois_outils.py : cotes et facettes du jeu ; cuisson.py : pièces détaillées et matières). On modifie ces
fichiers, puis on relance ; rien n'est dessiné ni retouché à la main. Depuis le 24/12, ces trois modèles ne sont plus écrits par
recolte_blockbench.py (qui garde les arbres et les icônes des matières). Les gisements : gisements.py.

Une fois : un Python 3.13 à part avec Blender en module (les autres outils du dépôt n'en ont pas besoin) :
    python3.13 -m venv work/outils_recolte/env
    work/outils_recolte/env/bin/pip install bpy==5.3.1 numpy pillow          (Windows : work\\outils_recolte\\env\\Scripts\\pip)

Puis, depuis la racine du dépôt, avec ce Python-là :
    python modules/recolte/outils/outils_v2/refaire.py                 les trois outils (15 à 30 minutes)
    python modules/recolte/outils/outils_v2/refaire.py hache           un seul
Résultat : directement dans le mod (modeles/<outil>.json, textures/item/modele/<outil>.png, textures/item/<outil>.png) et
modules/recolte/blockbench/<outil>.bbmodel. Dossier de travail (matières, photos) : work/outils_recolte/ ou OUTILS_RECOLTE_TRAVAIL.

Étapes, à lancer aussi une par une :
    matieres.py                photos CC0 d'ambientCG (une fois)
    cuisson.py <outil>         Blender photographie le modèle détaillé (FILS : nombre de cœurs ; --brouillon : essai rapide)
    poser.py [outil...]        lumière, texture, modèle du jeu, icône, projet Blockbench (quelques secondes : à relancer seul pour
                               changer une teinte dans lumiere.py)
Un outil change de longueur, de prise ou de point qui frappe : revoir aussi client/enmain (TenueOutil, GestesOutils).
"""
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent


def main():
    outils = [a for a in sys.argv[1:] if not a.startswith("-")] or ["hache", "pioche", "hache_pioche"]
    options = [a for a in sys.argv[1:] if a.startswith("-")]
    subprocess.run([sys.executable, str(ICI / "matieres.py")], check=True)
    for o in outils:
        subprocess.run([sys.executable, str(ICI / "cuisson.py"), o, *options], check=True)
    subprocess.run([sys.executable, str(ICI / "poser.py"), *outils], check=True)


if __name__ == "__main__":
    main()
