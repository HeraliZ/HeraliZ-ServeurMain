#!/usr/bin/env python3
"""
Objets de base « v4 » (malle, casier, caisse d'armes, coffre-fort, caisse en métal, armoire à outils, cœur de clan) : tout refaire.

Chaque objet est décrit une fois, dans objets.py : ses pavés du jeu et, pour chaque pavé, sa version détaillée (planches, rivets,
soudures, matières photo). On modifie objets.py, puis on relance ; rien n'est dessiné ni retouché à la main.

Une fois : un Python 3.13 à part avec Blender en module (les autres outils du dépôt n'en ont pas besoin) :
    python3.13 -m venv work/objets_v4/env
    work/objets_v4/env/bin/pip install bpy==5.3.1 numpy pillow          (Windows : work\\objets_v4\\env\\Scripts\\pip)

Puis, depuis la racine du dépôt, avec ce Python-là :
    python modules/bases/outils/objets_v4/refaire.py                     tous les objets (20 à 30 minutes)
    python modules/bases/outils/objets_v4/refaire.py malle_chantier      un seul (3 à 5 minutes)
    python modules/bases/outils/objets_v4/refaire.py --mod               la même chose, écrit directement dans le mod
Résultat : maquettes/bases_v4/assets/crac/ (modèles et textures ; --mod : modules/bases/.../assets/crac/) et, dans le dossier de
travail (work/objets_v4/, ou la variable OBJETS_V4_TRAVAIL), planches/ (avant / après) et page/ (images sans texte).

Étapes, à lancer aussi une par une :
    matieres.py                  photos CC0 d'ambientCG (une fois)
    cuire.py <objet>             Blender photographie chaque face (FILS : nombre de cœurs, 2 par défaut ; --brouillon : essai rapide ;
                                 --pieces couvercle*,cadenas : seulement ces pièces)
    monter.py <objet>            réduit les photos à 64 points par bloc et les range dans la texture (fait aussi par les suivants)
    planches.py <objet>          avant / après ; page.py : images sans texte
    installer.py [objet...]      contrôles (faces confondues, encombrement, pièces mobiles et mesures du Java inchangées, noms de
                                 fichiers déjà dans le mod) puis écriture des modèles et des textures
"""
import subprocess
import sys

from base import ICI
import objets


def lancer(programme, *args):
    subprocess.run([sys.executable, str(ICI / programme), *args], check=True)


def main():
    options = [a for a in sys.argv[1:] if a.startswith("--")]
    noms = [a for a in sys.argv[1:] if not a.startswith("--")] or list(objets.OBJETS)
    inconnus = [n for n in noms if n not in objets.OBJETS]
    if inconnus or any(o != "--mod" for o in options):
        raise SystemExit(__doc__)
    lancer("matieres.py")
    for n in noms:
        lancer("cuire.py", n)
    lancer("planches.py", *noms)
    lancer("page.py", *noms)
    lancer("installer.py", *noms, *options)


if __name__ == "__main__":
    main()
