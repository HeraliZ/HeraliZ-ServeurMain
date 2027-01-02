"""Petits bâtiments des essais automatiques des terrains (src/essais, jamais livrés) : mêmes fichiers que ceux de exporter.py,
en minuscule. Relancer après un changement du format : python modules/bases/outils/terrains/petits_batiments.py"""
import gzip
import json
import os
import struct

ICI = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ICI, "..", "..", "src", "essais", "resources", "data", "crac")


def chaine(s):
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def corps(v):
    """(type, octets) d'une valeur NBT : entier, texte, liste ou dictionnaire."""
    if isinstance(v, int):
        return 3, struct.pack(">i", v)
    if isinstance(v, str):
        return 8, chaine(v)
    if isinstance(v, list):
        c = [corps(x) for x in v]
        return 9, struct.pack(">bi", c[0][0] if c else 0, len(c)) + b"".join(x[1] for x in c)
    out = b""
    for k, x in v.items():
        t, b = corps(x)
        out += struct.pack(">b", t) + chaine(k) + b
    return 10, out + b"\0"


def ecrire(nom, taille, blocs, **fiche):
    palette, index, lb = [], {}, []
    for (x, y, z), etat in sorted(blocs.items()):
        cle = json.dumps(etat, sort_keys=True)
        if cle not in index:
            index[cle] = len(palette)
            palette.append(etat)
        lb.append({"state": index[cle], "pos": [x, y, z]})
    nbt = b"\x0a" + chaine("") + corps({"DataVersion": 3465, "size": list(taille), "palette": palette, "blocks": lb, "entities": []})[1]
    for d in ("terrains_essai", os.path.join("structures", "terrains_essai")):
        os.makedirs(os.path.join(DATA, d), exist_ok=True)
    with open(os.path.join(DATA, "structures", "terrains_essai", nom + ".nbt"), "wb") as f:
        f.write(gzip.compress(nbt, mtime=0))
    base = {"nom": nom, "taille": list(taille), "origine": [0, 0, 0], "places": [], "portes": [], "boitier": None, "alarmes": [], "fenetres": [],
            "plan": None, "plan_interieur": None, "reapparition": None}
    base.update(fiche)
    with open(os.path.join(DATA, "terrains_essai", nom + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(base, f, ensure_ascii=False, indent=1)
        f.write("\n")


def b(nom, **p):
    return {"Name": nom, "Properties": p} if p else {"Name": nom}


def boite(l, h, p, mur, porte):
    """Une pièce : sol, murs, toit, et une porte au sud."""
    o = {}
    for x in range(l):
        for z in range(p):
            o[x, 0, z] = b("minecraft:stone")
            o[x, h - 1, z] = b("minecraft:stone")
            for y in range(1, h - 1):
                o[x, y, z] = b(mur) if x in (0, l - 1) or z in (0, p - 1) else b("minecraft:air")
    for y, moitie in ((1, "lower"), (2, "upper")):
        o[porte, y, p - 1] = b("minecraft:oak_door", facing="north", half=moitie, hinge="left", open="false", powered="false")
    return o


def place(i, t, pos, face, l=1):
    return {"id": i, "type": t, "pos": pos, "face": face, "taille": [l, 1]}


def main():
    sol = {(x, 0, z): b("minecraft:grass_block", snowy="false") for x in range(31) for z in range(31)}
    ecrire("terrain_vide", (31, 1, 31), sol, plan={"pos": [14, 1, 29], "face": "south"})
    porte = [{"pos": [4, 1, 8], "bloc": "minecraft:oak_door", "face": "south", "taille": [1, 2]}]
    ecrire("maison_1", (9, 5, 9), boite(9, 5, 9, "minecraft:oak_planks", 4), origine=[11, 0, 11], portes=porte,
           places=[place("r1", "rangement", [1, 1, 1], "south"), place("r2", "rangement", [2, 1, 1], "south"),
                   place("e1", "etagere", [4, 1, 1], "south", 2), place("c1", "coeur", [7, 1, 1], "south"),
                   place("t1", "etabli", [1, 1, 4], "east", 2), place("s1", "trousse", [7, 1, 5], "west")],
           alarmes=[{"pos": [6, 3, 9], "face": "south"}], boitier={"pos": [2, 2, 9], "face": "south"}, plan={"pos": [6, 1, 10], "face": "south"}, reapparition=[4, 1, 5])
    # r2 devient r5 et la trousse n'a plus de place : le meuble change de place, l'autre va dans la réserve
    ecrire("maison_2", (9, 6, 9), boite(9, 6, 9, "minecraft:bricks", 4), origine=[11, 0, 11], portes=porte,
           places=[place("r1", "rangement", [1, 1, 1], "south"), place("r5", "rangement", [2, 1, 1], "south"),
                   place("r6", "rangement", [3, 1, 1], "south"), place("e1", "etagere", [5, 1, 1], "south", 2),
                   place("c1", "coeur", [7, 1, 6], "west"), place("t1", "etabli", [1, 1, 4], "east", 2)],
           boitier={"pos": [2, 2, 9], "face": "south"}, plan={"pos": [6, 1, 10], "face": "south"}, reapparition=[4, 1, 5])
    for nom, mur, portail in (("contour_bois", "minecraft:oak_planks", None), ("contour_grillage", "minecraft:iron_bars", "crac:portail_grillage")):
        o = {}
        for x in range(31):
            for z in range(30):
                if (x in (0, 30) or z in (0, 29)) and not (z == 29 and 14 <= x <= 16):
                    for y in (1, 2, 3):
                        o[x, y, z] = b(mur)
        ecrire(nom, (31, 4, 31), o, boitier=None if portail is None else {"pos": [18, 2, 30], "face": "south"},
               portes=[] if portail is None else [{"pos": [14, 1, 29], "bloc": portail, "face": "south", "taille": [3, 3]}])
    ecrire("garage", (8, 5, 8), boite(8, 5, 8, "minecraft:stone_bricks", 4), origine={"gauche": [1, 0, 20], "droite": [22, 0, 20]},
           rotation={"gauche": 0, "droite": 180}, portes=[{"pos": [4, 1, 7], "bloc": "minecraft:oak_door", "face": "south", "taille": [1, 2]}],
           places=[place("r1", "rangement", [1, 1, 1], "south"), place("e1", "etagere", [3, 1, 1], "south", 2)],
           boitier={"pos": [2, 2, 8], "face": "south"})
    ecrire("fonderie", (8, 5, 8), boite(8, 5, 8, "minecraft:bricks", 4), origine={"gauche": [1, 0, 20], "droite": [22, 0, 20]},
           rotation={"gauche": 0, "droite": 180}, portes=[{"pos": [4, 1, 7], "bloc": "minecraft:oak_door", "face": "south", "taille": [1, 2]}],
           places=[dict(place("f1", "four", [1, 1, 2], "south", 2), taille=[2, 2])], boitier={"pos": [2, 2, 8], "face": "south"})
    # entrepôt d'un tenant (MorceauBlock) : murs et toit en cases 0 (pleine), 13 (moitié nord) et 105 (lampe), une fenêtre de 2 x 1 au sud
    def case(k):
        return b("crac:batiment_essai", facing="south", centaine=str(k // 100), dizaine=str(k // 10 % 10), case=str(k % 10))
    o = {c: case(0) if e["Name"] == "minecraft:stone_bricks" else e for c, e in boite(8, 5, 8, "minecraft:stone_bricks", 4).items()}
    o[3, 3, 3], o[2, 3, 0] = case(105), case(13)
    del o[1, 2, 7], o[2, 2, 7]
    ecrire("entrepot", (8, 5, 8), o, origine={"gauche": [1, 0, 20], "droite": [22, 0, 20]},
           rotation={"gauche": 0, "droite": 180}, portes=[{"pos": [4, 1, 7], "bloc": "minecraft:oak_door", "face": "south", "taille": [1, 2]}],
           fenetres=[{"id": "f1", "pos": [1, 2, 7], "face": "south", "taille": [2, 1]}],
           places=[place("r1", "rangement", [5, 1, 1], "south")], boitier={"pos": [5, 2, 8], "face": "south"})
    cases = [{"boites": [[0, 0, 0, 16, 16, 16]], "opaque": True}] + [{"boites": []} for _ in range(105)]
    cases[13] = {"boites": [[0, 0, 0, 16, 16, 8]], "opaque": False}
    cases[105] = {"boites": [[6, 10, 6, 10, 16, 10]], "lumiere": 12}
    with open(os.path.join(DATA, "..", "..", "crac_batiments_essai.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"essai": {"cases": cases}}, f)
        f.write("\n")


main()
