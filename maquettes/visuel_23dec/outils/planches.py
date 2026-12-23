#!/usr/bin/env python3
"""
Planches des textures en damier 4 x 4, avant et après : raccords et répétition, avec les couleurs, la lumière et les tirages
au hasard du jeu (vrai rendu d'un mur ou d'un sol de 16 blocs).

    python maquettes/visuel_23dec/outils/planches.py --sortie DOSSIER [--minecraft 1.20.1.jar] [--lots A,B,C,D,E,F]
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from ecorces import BARRIERES, BOIS, MURS, TRAPPES  # noqa: E402
from etiquettes import agrandir, coller, etiquette, titre  # noqa: E402
from fabriquer import choisir  # noqa: E402
from rendu import scene as S  # noqa: E402
from rendu.ressources import Pile  # noqa: E402

COTE = 384                                                             # côté d'un damier à l'écran : 3 points par point de texture
FEUILLES = [("Bouleau", "birch_leaves"), ("Épicéa", "spruce_leaves"), ("Chêne", "oak_leaves"), ("Azalée", "azalea_leaves"), ("Azalée en fleurs", "flowering_azalea_leaves"),
            ("Chêne noir", "dark_oak_leaves"), ("Jungle", "jungle_leaves"), ("Acacia", "acacia_leaves"), ("Palétuvier", "mangrove_leaves")]
SOLS = [("Sable, dessus", "sand", True), ("Sable, côté", "sand", False), ("Bord du bloc d'herbe", "grass_block[snowy=false]", False), ("Terre", "dirt", True),
        ("Litière (podzol)", "podzol[snowy=false]", True), ("Eau (sur 3 blocs de fond)", "water", True)]
NOMS_BOIS = {"stripped_birch_wood": "Bois de bouleau écorcé", "stripped_spruce_wood": "Bois de sapin écorcé", "andesite_wall": "Muret d'andésite",
             "mud_brick_wall": "Muret de briques de terre", "diorite_wall": "Muret de diorite", "mossy_cobblestone_wall": "Muret moussu",
             "spruce": "Barrière de sapin", "dark_oak": "Barrière de chêne noir", "jungle": "Barrière de jungle", "birch": "Barrière de bouleau",
             "oak": "Barrière de chêne", "spruce_trapdoor": "Trappe de sapin"}


def damier(pile, bloc, dessus, detaille=False):
    """Seize blocs vus bien en face : un sol (dessus) ou un mur."""
    b, noms = np.zeros((384, 80, 32), np.uint16), ["minecraft:air", "minecraft:" + bloc, "minecraft:sand"]
    if bloc == "water":
        b[124:128, 8:24, 8:24], b[128:131, 8:24, 8:24] = 2, 1
        haut = 131
    elif dessus:
        b[127:131, 13:17, 13:17] = 1
        haut = 131
    else:
        b[128:132, 14:15, 13:17] = 1
        haut = 0
    sc = S.Scene(pile, None, 0, 0, detaille=detaille, mip=4 if detaille else 2, carre=(b, noms, (0, -64, 0), "minecraft:plains"))
    d = 40.0
    cam, lac, tan = ((15.0, haut - 64 + d, 15.0), 180.0, 90.0) if dessus else ((15.0, 66.0, 15.0 + d), 180.0, 0.0)
    return S.en_image(S.image(sc, cam, lac, tan, COTE, COTE, champ=2 * math.degrees(math.atan(2.0 / d))))


def tuile(pile, tex):
    """Texture nue répétée 4 x 4 (murets, barrières : leur forme ne remplit pas un bloc)."""
    a = pile.texture(tex)[0][..., :3]
    k = COTE // (4 * a.shape[0])
    return agrandir(np.tile(a, (4, 4, 1)), k)


def modele_tex(pile, nom):
    return next(iter(pile.modele("minecraft:block/" + nom)["textures"].values()))


def planche(nom, sous, cases, par_ligne, sortie):
    """cases : [(titre, [(étiquette, image), ...]), ...]"""
    lignes = []
    for i in range(0, len(cases), par_ligne):
        blocs = []
        for t, ims in cases[i:i + par_ligne]:
            corps = coller([[etiquette(im, e, 18) for e, im in ims]], 4)
            blocs.append(coller([[titre(corps.width, t, hauteur=52)], [corps]], 0))
        lignes.append(blocs)
    corps = coller(lignes, 16)
    im = coller([[titre(corps.width, nom, sous)], [corps]], 0)
    im.save(sortie, optimize=True)
    print("[visuel]", sortie, im.size)


def main():
    ap = argparse.ArgumentParser(description="Planches de textures en damier 4 x 4")
    ap.add_argument("--sortie", type=Path, required=True)
    ap.add_argument("--minecraft", type=Path)
    ap.add_argument("--lots", default="A,B,C,D,E,F")
    o = ap.parse_args()
    o.sortie.mkdir(parents=True, exist_ok=True)
    P0 = Pile(o.minecraft)
    P1 = Pile(o.minecraft, [ICI.parent / "textures_proposees" / n / "assets" for n in choisir(o.lots)])
    paire = lambda f: [("AVANT", f(P0)), ("APRÈS", f(P1))]  # noqa: E731
    planche("Feuillages, damier 4 x 4 (profil Performance : feuilles pleines)", "Avant : le fond des trous est noir. Après : des feuilles à l'ombre.",
            [(t, paire(lambda p, b=b: damier(p, b, False))) for t, b in FEUILLES], 3, o.sortie / "planche_A_feuillages.png")
    planche("Feuillages, damier 4 x 4 (profils Équilibré et Qualité : feuilles à trous)", "On voit le ciel à travers.",
            [(t, paire(lambda p, b=b: damier(p, b, False, True))) for t, b in FEUILLES], 3, o.sortie / "planche_A_feuillages_a_trous.png")
    bois = [(b, b) for b in BOIS] + [(b, b + "_post") for b in MURS] + [(b, b + "_fence_post") for b in BARRIERES] + [(b, b + "_bottom") for b in TRAPPES]
    planche("Blocs dont sont faits les arbres, damier 4 x 4", "Le bloc de la carte ne change pas, seulement son image.",
            [(NOMS_BOIS[b], paire(lambda p, m=m: tuile(p, modele_tex(p, m)))) for b, m in bois], 3, o.sortie / "planche_B_ecorces.png")
    planche("Sable, terre, litière et eau, damier 4 x 4", "Mêmes blocs, vus de dessus ou de côté, à midi.",
            [(t, paire(lambda p, b=b, d=d: damier(p, b, d))) for t, b, d in SOLS], 3, o.sortie / "planche_CDEF_eau_sols.png")


if __name__ == "__main__":
    main()
