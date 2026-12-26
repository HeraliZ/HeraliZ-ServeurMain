"""Où lire chaque pièce, sans Blender."""
from pathlib import Path

import jeu

NOUV = Path("TRAVAIL/modeles/armures/jeu")
CASQUES = Path("TRAVAIL/armures/sortie5")


def source(version, tenue, piece):
    if version == "actuelle":
        return jeu.EQ / f"armor/{tenue}/{piece}.json", jeu.EQ
    if piece in ("head", "face") and tenue == "vipere":                        # casque et chèche en deux pièces
        import couper_casque
        r, n = couper_casque.couper()
        return r / f"armor/{n}/{piece}.json", r
    if piece in ("head", "face"):
        b = CASQUES / f"armor/{tenue}_b/{piece}.json"
        return (b if b.exists() else CASQUES / f"armor/{tenue}/{piece}.json"), CASQUES
    return NOUV / f"armor/{tenue}/{piece}.json", NOUV
