#!/usr/bin/env python3
"""Fabrique le Kukri et le Katana HeraliZ (dessins à nous) : modèle, texture et animations, écrits dans les ressources du mod.

    HERALIZ_MATIERES=<dossier des photos CC0> python modules/armes/outils/lames/fabriquer.py [kukri] [katana]

  1. <arme>_modele.py    la géométrie, pièce par pièce (repère de la lame : fabrique.py) ;
  2. <arme>_peinture.py  la texture ; l'éclat du métal est écrit dans la transparence (1,0 : mat ; 0,5 : poli), lu par le
                         programme acier_origine (client/AcierOrigine.java) ;
  3. <arme>_gestes.py    les animations de la vue du joueur, décrites dans le repère des yeux, puis mises en clés (rig.py).
Contrôle des gestes (bras traversés, coude visible, sauts) : controle.py <arme>. Il faut numpy, scipy, pillow et moderngl
(cartes de profondeur des ombres de la texture)."""
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moteur as M  # noqa: E402
import pieces  # noqa: E402
from PIL import Image  # noqa: E402


def fabriquer(arme):
    modele = importlib.import_module(arme + "_modele")
    lame = getattr(modele, arme.capitalize())()
    toile = importlib.import_module(arme + "_peinture").peindre(lame)
    c = lame.F.cote
    tete, queue = pieces.squelette((c - 6, c - 6, 4, 4))
    geo = M.MELEE / ("geo_models/melee/%s_geo.json" % arme)
    geo.write_text(json.dumps(lame.F.json_geo(arme, tete, queue), separators=(",", ":")), encoding="utf-8", newline="\n")
    peinture = importlib.import_module(arme + "_peinture")
    Image.fromarray(toile.image()).save(M.MELEE / ("textures/melee/%s_uv.png" % arme), optimize=True)
    Image.fromarray(toile.image(eclat=False)).save(M.MELEE / ("textures/melee/%s_skin_uv.png" % arme), optimize=True)
    for soie in getattr(modele, "SOIES", ()):        # manches assortis à quelques skins
        Image.fromarray(peinture.peindre(lame, soie=soie, deja=toile).image(eclat=False)).save(M.MELEE / ("textures/melee/%s_%s_uv.png" % (arme, soie)), optimize=True)
    anim = importlib.import_module(arme + "_gestes").tout(geo)
    (M.MELEE / ("animations/melee/%s.animation.json" % arme)).write_text(json.dumps(anim, separators=(",", ":")), encoding="utf-8", newline="\n")
    print("[lames] %s : %d faces, %d animations" % (arme, len(lame.F.faces), len(anim["animations"])))


if __name__ == "__main__":
    for a in sys.argv[1:] or ("kukri", "katana"):
        fabriquer(a)
