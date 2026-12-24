#!/usr/bin/env python3
"""Parois et toits de conteneurs (heraliz_decors:conteneur_paroi_* et conteneur_toit_*) : une seule image qui se répète à chaque bloc, donc aucune tache de rouille voyante.

Repart des images d'origine (maquettes/modeles_24dec/assets) : chaque point trop différent de sa colonne (la tôle est ondulée de haut en bas ; de gauche à
droite pour les toits) est ramené vers elle ; il reste les ondes, la lumière et une usure à peine visible. Même taille.

    python modules/monde/outils/parois_calmes.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

RACINE = Path(__file__).resolve().parents[3]
ORIGINE = RACINE / "maquettes/modeles_24dec/assets/heraliz_decors/textures/block"
SORTIE = RACINE / "modules/monde/src/client/resources/assets/heraliz_decors/textures/block"
RESTE = .22                                                                  # part de la tache qui reste


def calmer(a):
    a = a.astype(np.float32)
    m = np.median(a, 0, keepdims=True)                                       # ton de chaque colonne
    e = np.linalg.norm(a - m, axis=-1, keepdims=True)
    k = np.clip((e - 9) / 16, 0, 1)                                          # 0 : grain de la tôle, 1 : tache
    b = m + (a - m) * (1 - k * (1 - RESTE))
    haut = b.mean((1, 2), keepdims=True)                                     # lumière du haut vers le bas : gardée
    return np.clip(b + (a.mean((1, 2), keepdims=True) - haut) * .5 + .5, 0, 255).astype(np.uint8)


def main():
    n = 0
    for f in sorted(ORIGINE.glob("conteneur_paroi_*.png")) + sorted(ORIGINE.glob("conteneur_toit_*.png")):
        a = np.asarray(Image.open(f).convert("RGB"))
        couche = np.median(a, 0).std(0).mean() < np.median(a, 1).std(0).mean()                                # ondes couchées
        a = calmer(a.swapaxes(0, 1)).swapaxes(0, 1) if couche else calmer(a)
        Image.fromarray(a).quantize(48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB").save(SORTIE / f.name, "PNG", optimize=True)
        n += 1
    print("[parois] %d images" % n)


if __name__ == "__main__":
    main()
