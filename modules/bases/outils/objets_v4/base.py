#!/usr/bin/env python3
"""
Objets de base « v4 » (HeraliZ, 23/12) : ce que partagent la prise de vue (cuire.py, Blender) et le montage (monter.py) : un objet =
ses pavés du jeu (coffres_modeles.Modele : mêmes os, mêmes charnières qu'avant) et, pour chaque pavé, la fonction qui construit sa
version détaillée. Coordonnées en px de modèle, au quart de px (un point de texture) pour que rien ne tombe entre deux points.
Mode d'emploi : refaire.py.
"""
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
OUTILS = ICI.parent
DEPOT = OUTILS.parents[2]
# matières téléchargées, photos des faces, planches : hors de Git (work/ est ignoré)
TRAVAIL = Path(os.environ.get("OBJETS_V4_TRAVAIL") or DEPOT / "work" / "objets_v4").resolve()
sys.path.insert(0, str(OUTILS))
sys.path.insert(0, str(ICI))
sys.dont_write_bytecode = True          # rien d'écrit à côté des outils du dépôt
import coffres_modeles as cm  # noqa: E402
from explosifs import FACES, Cube  # noqa: E402

CUIT = TRAVAIL / "cuit"
DENSITE = 4


class Objet:
    def __init__(self, nom, rarete, blocs, forme, duree, texture=None):
        self.m = cm.Modele(nom, rarete, blocs, forme, duree)
        self.nom = nom
        self.texture = texture or nom
        self.reglage = {}             # retouche commune des photos : clarte, contraste, saturation
        self.scene = {}               # réglages de lumière de la scène
        self.ciel_ouvert = 1.7        # ciel plus fort pour les faces vues seulement objet ouvert
        self.decor = None             # fonction (atelier) : éléments en plus, sans pavé du jeu (ombres, lueurs)

    def P(self, nom, os_, a, b, detail, faces=FACES, ouvert="", lumineux=False, avec=(), sans=(), devant=0.6, gain=None, rot=None,
          pivot=None, libre=False, **k):
        """Un pavé du jeu. detail(atelier, pave) : sa version détaillée. ouvert : faces vues seulement objet ouvert (photographiées
        sans les pièces de l'autre côté). avec : autres pièces visibles sur ses photos. sans : pièces retirées pour ses photos.
        gain : {face: clarté en plus}. libre : cotes hors du quart de px permises (place imposée par le code du jeu)."""
        if isinstance(faces, str):
            faces = tuple(faces.split())
        for v in (*a, *b):
            if not libre and abs(v * 4 - round(v * 4)) > 1e-6:
                raise SystemExit(f"{self.nom}/{nom} : {v} n'est pas au quart de px")
        if any(q.nom == nom for q in self.m.cubes):
            raise SystemExit(f"{self.nom} : deux pièces nommées {nom}")
        c = Cube(os_, a, b, "cuit", faces=faces, rot=rot, pivot=pivot)
        c.nom, c.detail, c.ouvert = nom, detail, set(ouvert.split())
        c.lumineux, c.avec, c.sans, c.devant, c.gain, c.k = lumineux, tuple(avec), tuple(sans), devant, gain or {}, k
        self.m.cubes.append(c)
        return c

    def faces_vues(self):
        """(pavé, face) à photographier : celles qui seront dans le modèle."""
        cachees = cm.faces_cachees(self.m.cubes)
        return [(c, f) for i, c in enumerate(self.m.cubes) for f in c.faces if (i, f) not in cachees]


def fichier_photo(objet, c, f):
    return CUIT / objet.nom / f"{c.nom}_{f}.png"
