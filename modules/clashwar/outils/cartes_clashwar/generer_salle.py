"""ClashWar waiting room "Hangar du blocus" (lobby_clashwar), 48 x 23 x 42, new and simple room of 24/12 (the former one, made in game, is kept in
maquettes/clashwar/salle_avant_24dec).

One bright hall: a stage under the big board at the north, an open floor for the teams, five display cases at the east, stands for the
public at the south, tall windows on both sides. Left and right halves are mirror images. Everything the game reads keeps its place: the
twenty arrival points, the board (tableau_mur), the podium, the stands, the display cases, the exit. Usage: python generer_salle.py
"""
import json
import os

import xl_lib as xl
import xl_carte as K
from chemins_cartes import DONNEES
from simple import *  # noqa: F401,F403

SX, SY, SZ = 48, 20, 42
MUR, BAS, PIERRE = D + "enduit_blanc", M + "smooth_stone", D + "beton_banche"
PARQUET, BOIS, CADRE = D + "parquet_clair", M + "spruce_planks", M + "dark_oak_planks"
FACE = {"east": "west", "west": "east"}


class Reflet:
    """Writer: every block twice, as given and reflected left to right (x -> 47 - x)."""

    def __init__(self, g):
        self.g = g

    def set(self, x, y, z, b, b_b="meme"):
        self.g.set(x, y, z, b)
        if b is not None:
            p = xl.props(b)
            if p.get("facing") in FACE:
                b = xl.avec(b, facing=FACE[p["facing"]])
        self.g.set(SX - 1 - x, y, z, b)

    def get(self, x, y, z):
        return self.g.get(x, y, z)

    def fill(self, x0, y0, z0, x1, y1, z1, b, b_b="meme"):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.set(x, y, z, b)

    def clear(self, x0, y0, z0, x1, y1, z1):
        self.fill(x0, y0, z0, x1, y1, z1, None)


def coque():
    """Floor, walls (stone base three high, white above), pilasters every six blocks, tall windows between them, glass roof."""
    bloc(0, 0, 0, 23, 0, 41, PARQUET)
    for z in range(0, 42):
        bloc(0, 1, z, 0, 3, z, BAS)
        bloc(0, 4, z, 0, 17, z, MUR)
    for x in range(0, 24):
        for z in (0, 1, 41):
            bloc(x, 1, z, x, 3, z, BAS)
            bloc(x, 4, z, x, 17, z, MUR)
    for z in (10, 16, 22, 28, 34, 40):
        bloc(1, 1, z, 1, 17, z, BAS)
    for z0 in (11, 17, 23, 29, 35):
        bloc(0, 7, z0 + 1, 0, 14, z0 + 3, M + "glass_pane")
        bloc(0, 6, z0 + 1, 0, 6, z0 + 3, BAS)
    # glass roof on wooden beams: in the arenas it is always noon, the day falls straight down and lights every wall evenly
    bloc(0, 18, 0, 23, 18, 41, MUR)
    bloc(1, 18, 2, 23, 18, 40, M + "glass")
    for z in (10, 16, 22, 28, 34, 40):
        bloc(1, 17, z, 23, 17, z, CADRE)


def scene():
    """Stage one block high under the board, wide steps in front, framed board, two flags, four trophies on plinths."""
    bloc(6, 1, 2, 23, 1, 9, BOIS)
    bloc(6, 1, 9, 23, 1, 9, BAS)
    bloc(6, 1, 2, 6, 1, 9, BAS)
    bloc(16, 1, 10, 23, 1, 10, dalle(M + "smooth_stone", "bottom"))
    # the board hangs in x 12..35, y 4..15, one block in front of the wall z = 1: a dark frame around it, a dark back behind it
    bloc(12, 4, 1, 23, 15, 1, M + "cyan_terracotta")
    bloc(11, 3, 2, 11, 16, 2, CADRE)
    bloc(12, 3, 2, 23, 3, 2, CADRE)
    bloc(12, 16, 2, 23, 16, 2, CADRE)
    pose(8, 2, 3, oriente(U + "drapeau_heraliz", "south"))


def gradins():
    """Stands: five steps of three blocks, a bench along the back of each, three stairs."""
    for k in range(5):
        z0 = 23 + 3 * k
        bloc(6, 1, z0, 23, 1 + k, z0 + 2, BAS)
        bloc(8, 2 + k, z0 + 2, 21, 2 + k, z0 + 2, dalle(M + "spruce", "bottom"))
        # stairs: half steps along the sides and in the middle
        for x in (6, 7, 22, 23):
            pose(x, 1 + k, z0 - 1, dalle(M + "smooth_stone", "bottom"))
    bloc(6, 1, 38, 23, 5, 40, BAS)
    for z in range(23, 41):
        for y in range(1, min(6, 2 + (z - 23) // 3)):
            pose(5, y, z, BAS)
    for z in range(23, 41):
        k = min(4, (z - 23) // 3)
        pose(5, 2 + k, z, garde_corps("west"))


def cote_ouest(g):
    """West side: the closed exit gate and two benches (written on this side only)."""
    for y in range(1, 5):
        for z in range(12, 16):
            g.set(0, y, z, D + "bardage_gris")
    for z in (11, 16):
        for y in range(1, 6):
            g.set(1 if z == 16 else 0, y, z, BAS)
    for z in range(11, 17):
        g.set(0, 5, z, CADRE)
    for z in (19, 20):
        g.set(2, 1, z, oriente(D + "banc_parc", "east"))


def cote_est(g):
    """East side: five display cases, one per class, two blocks high in a stone front, a tube lamp in each."""
    x0, x1 = 44, 46
    for z in range(6, 22):
        for y in range(1, 6):
            for x in range(x0, x1 + 1):
                g.set(x, y, z, BAS)
        g.set(x0, 6, z, dalle(M + "smooth_stone", "bottom"))
        for x in range(x0 + 1, x1 + 1):
            g.set(x, 6, z, None)
    objets = {7: D + "armoire_fusils_ouverte", 10: C + "hunting_gun_shelf", 13: C + "hunting_long_gun_shelf", 16: D + "casier_militaire_ouvert",
              19: D + "armoire_pharmacie"}
    for z, objet in objets.items():
        for zz in (z, z + 1):
            for y in (2, 3, 4):
                for x in (x0, x1 - 1):
                    g.set(x, y, zz, None)
                g.set(x1, y, zz, D + "enduit_gris")
        g.set(45, 4, z, oriente(D + "neon_plafonnier", "east"))
        if objet.startswith(D):                                            # our cabinets: two cells high
            g.set(45, 2, z, etat(objet, facing="west", case="0"))
            g.set(45, 3, z, etat(objet, facing="west", case="1"))
        else:
            g.set(45, 2, z, oriente(objet, "west"))


def trophees(g):
    """The four season trophies, two on each side of the stage, on stone plinths."""
    for x, nom in ((8, "gold_trophy_season_1"), (10, "gold_trophy_season_2"), (37, "gold_trophy_season_3"), (39, "gold_trophy_season_5")):
        g.set(x, 2, 7, BAS)
        g.set(x, 3, 7, oriente(C + nom, "south"))


def meta(n):
    spawns = [[x, 1.0, z, 180.0] for x in (19.5, 22.5, 25.5, 28.5) for z in (11.5, 13.5, 15.5, 17.5, 19.5)]
    return {
        "id": "lobby_clashwar", "nom_fr": "Hangar du blocus", "nom_en": "Blockade hangar", "type": "lobby_clashwar",
        "dimension": "heraliz_clashwar:arenes", "taille": [SX, SY, SZ], "bornes": [1, 1, 1, SX - 2, SY - 1, SZ - 2],
        "points": {"spawn": spawns, "sortie": [[3.5, 1.0, 14.5, 90.0]], "tableau": [[12.0, 4.0, 1.0, 0.0]]},
        "tableau_mur": {"coin_bas_gauche": [12, 4, 1], "largeur": 24, "hauteur": 12, "face": "south", "sens_largeur": "+x",
                        "blocs": [12, 4, 1, 35, 15, 1],
                        "note": "le tableau se pose sur la face sud des blocs z = 1 ; cadre en bois tout autour en z = 2"},
        "podium": [[22, 2, 6, 4, 3], [18, 2, 6, 4, 2], [26, 2, 6, 4, 1]],
        "gradins": [6, 1, 23, 41, 6, 40], "estrade": [6, 1, 2, 41, 2, 9],
        "vitrines_classes": [[45, 2, z, 90.0] for z in (7, 10, 13, 16, 19)],
        "blocs": n, "generateur": "modules/clashwar/outils/cartes_clashwar/generer_salle.py",
    }


def main():
    g = xl.Grille(SX, SY, SZ, graine=5)
    K.W, K.g, K.SX, K.SY, K.SZ = Reflet(g), g, SX, SY, SZ
    coque()
    scene()
    gradins()
    cote_ouest(g)
    cote_est(g)
    trophees(g)
    n, npal = g.ecrire(os.path.join(str(DONNEES), "structures", "lobby_clashwar.nbt"))
    with open(os.path.join(str(DONNEES), "cartes", "lobby_clashwar.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta(n), f, ensure_ascii=False, indent=1)
    print("lobby_clashwar:", n, "blocs,", npal, "états")


if __name__ == "__main__":
    main()
