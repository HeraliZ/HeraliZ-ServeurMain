"""Vues de la vraie carte pour juger la lumière, le ciel et les textures du 24/12 : huit points de vue de référence, à midi, le
matin, le soir et sous la pluie. Rendu logiciel, hors du jeu (ni zombies, ni armes, ni gouttes de pluie)."""
import os
import pickle
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import ambiance24 as A  # noqa: E402
from rendu import scene as S  # noqa: E402
from rendu.ressources import Pile  # noqa: E402

LOTS = ICI.parents[1]                                                   # maquettes/visuel_24dec
VUES = {"foret": (560.5, 440.5, 200, -4), "plage": (-1690.5, -160.5, 150, 3), "pente": (-1699.5, -476.5, -75, 2), "riviere": (-1060.5, 80.5, 40, 4),
        "neige": (-160.5, -1660.5, 20, 0), "zone_morte": (1345.5, 1345.5, 200, 4), "desert": (1340.5, -459.5, 300, 2), "ville": (-1000.5, 770.5, 90, -4),
        "houppier": (560.5, 440.5, 215, -38), "neige_pres": (-1115.5, -1836.5, 180, -22), "lisiere": (-730.5, 30.5, 240, -12), "lisiere2": (590.5, 380.5, 105, -10),
        "buisson": (492.5, 575.0, 180, 14), "buisson2": (-645.5, -27.5, 180, 14), "buisson3": (553.5, 325.5, 180, 14), "rameaux": (492.5, 331.5, 0, -14), "rameaux2": (540.5, 340.5, 0, -14), "rameaux3": (537.5, 364.5, 180, -14), "rameaux4": (639.5, 481.5, 140, -14), "rocher": (889.5, -770.5, 180, -6), "ruisseau": (1122.5, -940.5, 150, -2)}
NOMS = {"foret": "Forêt", "plage": "Plage et mer", "pente": "Pente herbeuse", "riviere": "Rivière", "neige": "Île arctique", "zone_morte": "Zone morte",
        "desert": "Désert", "ville": "Ville", "houppier": "Sous les arbres", "neige_pres": "Neige, de près", "lisiere": "Lisière, de loin", "lisiere2": "Lisière, de loin", "buisson": "Buissons, de près", "buisson2": "Buissons, de près", "buisson3": "Buissons, de près", "rameaux": "Dans la forêt", "rameaux2": "Dans la forêt", "rameaux3": "Dans la forêt", "rameaux4": "Dans la forêt", "rocher": "Arche de pierre", "ruisseau": "Côte et rocher"}
MATIN, SOIR = 24000 - 60, 12000                                          # soleil à 11° : 6 h 00 environ, 18 h 00


class SceneRapide(S.Scene):
    """Scène dont la carte et la lumière sont gardées sur le disque (dossier cache) : seules les textures sont refaites."""

    def __init__(self, pile, regions, x, z, r=128, detaille=False, mip=2, cache=None, branches=False):
        f = Path(cache or regions) / ("sc_%d_%d_%d.pkl" % (x, z, r))
        if cache and f.exists():
            self.pile, self.detaille, self.mip = pile, detaille, mip
            self.b, self.noms, self.org, self.biome, self.ciel, self.blocs = pickle.loads(f.read_bytes())
        else:
            super().__init__(pile, regions, x, z, r, detaille, mip)
            if cache:
                f.write_bytes(pickle.dumps((self.b, self.noms, self.org, self.biome, self.ciel, self.blocs), 4))
        if branches:                                                     # vraies branches : ce que fera Branches.java
            import apercu24
            self.nb_branches = apercu24.poser(self)
        self._cuire()


def pile(minecraft, lots=()):
    """Pack en ligne, avec ces lots posés par-dessus (noms de dossiers de maquettes/visuel_24dec)."""
    return Pile(minecraft, [LOTS / n / "assets" for n in lots])


def etat(sc, x, z, zones, moment="midi", neuf=True, **o):
    r = {"midi": dict(tick=6000), "matin": dict(tick=MATIN), "soir": dict(tick=SOIR), "pluie": dict(tick=6000, pluie=1.0), "couvert": dict(tick=6000, nuages=0.8),
         "couchant": dict(tick=12400), "nuit": dict(tick=18000, lune=0.5)}[moment]
    return A.Etat(neuf=neuf, zone=zones.niveau(x, z), froid=float("snowy" in sc.biome or "frozen" in sc.biome), **{**r, **o})


def chemins():
    """Copie de la carte de loot (son dossier region), jar de Minecraft 1.20.1, dossier de travail (scènes gardées d'une fois à l'autre)."""
    v = [os.environ.get(k) for k in ("HZ_CARTE", "HZ_MINECRAFT", "HZ_CACHE")]
    if not all(v):
        raise SystemExit("À donner : HZ_CARTE (dossier region d'une copie de la carte), HZ_MINECRAFT (jar de Minecraft 1.20.1), HZ_CACHE (dossier de travail)")
    return tuple(v)


def nuages_defaut():
    f = Path(chemins()[2]) / "nuages.npy"
    return np.load(f) if f.exists() else None
