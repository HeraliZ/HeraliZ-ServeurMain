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


DOSSIER = "terrains_essai"


def ecrire(nom, taille, blocs, **fiche):
    """Sans blocs : bâtiment en modèle 3D, ses cases sont dans la fiche."""
    fichier = os.path.join(DATA, "structures", DOSSIER, nom + ".nbt")
    palette, index, lb = [], {}, []
    for (x, y, z), etat in sorted((blocs or {}).items()):
        cle = json.dumps(etat, sort_keys=True)
        if cle not in index:
            index[cle] = len(palette)
            palette.append(etat)
        lb.append({"state": index[cle], "pos": [x, y, z]})
    if blocs is None:
        if os.path.exists(fichier):
            os.remove(fichier)
    nbt = b"\x0a" + chaine("") + corps({"DataVersion": 3465, "size": list(taille), "palette": palette, "blocks": lb, "entities": []})[1]
    for d in (DOSSIER, os.path.join("structures", DOSSIER)):
        os.makedirs(os.path.join(DATA, d), exist_ok=True)
    if blocs is not None:
        with open(fichier, "wb") as f:
            f.write(gzip.compress(nbt, mtime=0))
    base = {"nom": nom, "taille": list(taille), "origine": [0, 0, 0], "places": [], "portes": [], "boitier": None, "alarmes": [], "fenetres": [],
            "plan": None, "plan_interieur": None, "reapparition": None}
    base.update(fiche)
    with open(os.path.join(DATA, DOSSIER, nom + ".json"), "w", encoding="utf-8", newline="\n") as f:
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
    # entrepôt en modèle 3D (CaseBlock) : murs, sol et toit pleins (sorte 6), une plaque au nord (7), une lampe (11), porte et fenêtre de 2 x 1 au sud
    o = {c: 6 for c, e in boite(8, 5, 8, "minecraft:stone_bricks", 4).items() if e["Name"] not in ("minecraft:air", "minecraft:oak_door")}
    o[3, 3, 3], o[2, 3, 0] = 11, 7
    del o[1, 2, 7], o[2, 2, 7]
    ecrire("entrepot", (8, 5, 8), None, cases=[[s, 0, [v for c in sorted(o) if o[c] == s for v in c]] for s in sorted(set(o.values()))], origine={"gauche": [1, 0, 20], "droite": [22, 0, 20]},
           rotation={"gauche": 0, "droite": 180}, portes=[{"pos": [4, 1, 7], "bloc": "crac:porte_modele", "face": "south", "taille": [1, 2]}],
           fenetres=[{"id": "f1", "pos": [1, 2, 7], "bloc": "crac:fenetre_modele", "face": "south", "taille": [2, 1]}],
           places=[place("r1", "rangement", [5, 1, 1], "south")], boitier={"pos": [5, 2, 8], "face": "south"})


def grands():
    """Un terrain de 41 x 41 et des tailles que nos maquettes n'ont pas : portail de 7 x 4 décalé à vantaux de 3, maison à étage sur un plancher relevé,
    perron, marche, auvent, garage attenant (porte de 4 x 3), porte de 2 x 3, baie de 4 x 2. Sortes de crac_cases.json : 6 plein, 8 demi, 18 plaque ouest."""
    global DOSSIER
    DOSSIER = "terrains_grands"
    ecrire("terrain_vide", (41, 1, 41), {(x, 0, z): b("minecraft:grass_block", snowy="false") for x in range(41) for z in range(41)}, plan={"pos": [19, 1, 39], "face": "south"})
    mur = {(x, y, z): b("minecraft:oak_planks") for x in range(41) for z in range(40) for y in range(1, 5) if (x in (0, 40) or z in (0, 39)) and not (z == 39 and 5 <= x <= 11)}
    ecrire("contour_bois", (41, 5, 41), mur, portes=[{"pos": [5, 1, 39], "bloc": "crac:portail_modele", "face": "south", "taille": [7, 4], "rangs": [1, 3]}])
    o = {}

    def piece(x0, y0, z0, x1, y1, z1):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    if x in (x0, x1) or y in (y0, y1) or z in (z0, z1):
                        o[x, y, z] = 6
    piece(0, 1, 0, 9, 9, 10)                                         # la maison, plancher à 1, plafond à 9
    for x in range(1, 9):                                            # l'étage, et le trou de l'escalier
        for z in range(1, 10):
            if not (x == 8 and z <= 4):
                o[x, 5, z] = 6
    for k in range(4):
        o[8, 2 + k, 4 - k] = 6
    piece(9, 0, 1, 16, 5, 10)                                        # le garage attenant, un mur en commun
    porte = [{"pos": [4, 2, 10], "bloc": "crac:porte_modele", "face": "south", "taille": [2, 3]},
             {"pos": [11, 1, 10], "bloc": "crac:porte_garage_modele", "face": "south", "taille": [4, 3], "rangs": [2, 6]},
             {"pos": [9, 2, 6], "bloc": "crac:porte_modele", "face": "east", "taille": [1, 2]}]
    fenetres = [{"id": "baie", "pos": [3, 6, 10], "bloc": "crac:fenetre_modele", "face": "south", "taille": [4, 2]},
                {"id": "cote", "pos": [0, 3, 4], "bloc": "crac:fenetre_modele", "face": "west", "taille": [3, 1]}]
    for p in porte + fenetres:
        x, y, z = p["pos"]
        for i in range(p["taille"][0]):
            for j in range(p["taille"][1]):
                del o[(x + i, y + j, z) if p["face"] == "south" else (x, y + j, z + i)]
    for x in range(2, 8):                                            # perron, marche, auvent sur deux poteaux
        o[x, 1, 11] = o[x, 1, 12] = 6
        o[x, 1, 13] = 8
        for z in (11, 12, 13):
            o[x, 5, z] = 6
    for x in (2, 7):
        for y in (2, 3, 4):
            o[x, y, 12] = 18
    ecrire("maison_1", (17, 10, 14), None, cases=[[s, 0, [v for c in sorted(o) if o[c] == s for v in c]] for s in sorted(set(o.values()))], origine=[12, 0, 10],
           portes=porte, fenetres=fenetres, reapparition=[2, 6, 2], boitier={"pos": [8, 3, 11], "face": "south"}, alarmes=[{"pos": [1, 4, 11], "face": "south"}],
           plan={"pos": [1, 1, 12], "face": "south"},
           places=[place("c1", "coeur", [1, 2, 1], "south"), place("r1", "rangement", [3, 2, 1], "south"), place("r2", "rangement", [5, 6, 1], "south"),
                   place("t1", "etabli", [1, 6, 7], "east", 2), dict(place("v1", "vehicule", [12, 1, 3], "south", 3), taille=[3, 5])])


main()
grands()
