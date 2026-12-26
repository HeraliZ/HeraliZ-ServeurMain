"""Écorces des troncs du 24/12 : le même relief d'une écorce à l'autre, dans des bruns proches et chauds. Un tronc bâti d'une rangée de
bois, d'une rangée de murets puis d'une rangée d'acacia n'est plus en tranches brunes et noires : les côtes du bois continuent.

Seulement des images et deux modèles (bois d'acacia, bois de chêne : 99 et 100 % de ces blocs sont dans les arbres de la carte, mesuré
par mesures_carte.py arbres). Mêmes faces, mêmes tailles. Essayé et écarté : murets fondus en une seule forme (13 % de faces en moins
seulement, pour 249 fichiers)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "visuel_23dec/outils"))
from commun import NS  # noqa: E402
from ecorces import bouleau, ecorce  # noqa: E402

PIN = [(0.10, (76, 57, 41)), (0.26, (104, 80, 57)), (0.42, (132, 104, 75)), (0.58, (156, 125, 92)), (0.74, (179, 147, 110)), (0.90, (201, 170, 131))]
SOMBRE = [(0.10, (68, 53, 41)), (0.26, (92, 73, 57)), (0.42, (117, 95, 74)), (0.58, (139, 115, 90)), (0.74, (160, 135, 108)), (0.90, (181, 156, 127))]
ROUX = [(0.10, (78, 55, 39)), (0.26, (106, 76, 53)), (0.42, (133, 99, 69)), (0.58, (157, 120, 85)), (0.74, (179, 141, 103)), (0.90, (200, 164, 124))]
# même graine, même dessin : les côtes du bois continuent dans le bloc posé dessus
ECORCES = {"pin": lambda: ecorce(5, PIN), "sombre": lambda: ecorce(5, SOMBRE), "sombre_mousse": lambda: ecorce(5, SOMBRE, mousse=0.38),
           "rousse": lambda: ecorce(5, ROUX), "bouleau": bouleau}
BOIS = {"acacia_wood": "sombre", "oak_wood": "rousse"}


def dessiner(lot):
    for nom, f in ECORCES.items():
        lot.image(NS + "/textures/block/ecorces/" + nom, f())
    for bloc, ec in BOIS.items():
        t = "%s:block/ecorces/%s" % (NS, ec)
        lot.json("minecraft/models/block/%s.json" % bloc, {"parent": "minecraft:block/cube_column", "textures": {"end": t, "side": t}})
