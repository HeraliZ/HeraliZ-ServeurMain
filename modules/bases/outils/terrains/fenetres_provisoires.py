"""Modèles provisoires des fenêtres de terrain (blocs crac:fenetre_<l>x<h>), en attendant ceux des maisons en 3D : store plein,
vitre, cadre vide. Chaque case dessine son morceau. Relancer : python modules/bases/outils/terrains/fenetres_provisoires.py"""
import json
import os

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "client", "resources", "assets", "crac")
COINS = {"south": 0, "west": 90, "north": 180, "east": 270}


def ecrire(chemin, o):
    with open(os.path.join(A, chemin), "w", encoding="utf-8", newline="\n") as f:
        json.dump(o, f, indent=1)
        f.write("\n")


def modele(nom, texture, rendu):
    face = {"texture": "#t", "uv": [0, 0, 16, 16]}
    ecrire("models/block/terrains/fenetre_%s.json" % nom, {
        "render_type": rendu, "ambientocclusion": False, "textures": {"t": texture, "particle": texture},
        "elements": [{"from": [0, 0, 7], "to": [16, 16, 9], "faces": {"north": face, "south": face}}]})


def main():
    modele("fermee", "minecraft:block/spruce_trapdoor", "minecraft:cutout")
    modele("store_leve", "minecraft:block/glass", "minecraft:cutout")
    for l in (1, 2, 3):
        for h in (1, 2):
            v = {}
            for face, y in COINS.items():
                for etat in ("fermee", "store_leve", "ouverte", "forcee"):
                    m = "fenetre_" + etat if etat in ("fermee", "store_leve") else "vide"
                    v["etat=%s,facing=%s" % (etat, face)] = dict({"model": "crac:block/terrains/" + m}, **({"y": y} if y else {}))
            ecrire("blockstates/fenetre_%dx%d.json" % (l, h), {"variants": v})


main()
