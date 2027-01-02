"""Passe-partout, lingots, four de la fonderie et sirène d'alarme : images, modèles et son, dessinés ici (aucune maquette).
À relancer après une retouche (ffmpeg pour la sirène) :
    python modules/bases/outils/terrains/objets_du_raid.py"""
import json
import math
import os
import random
import struct
import subprocess
import tempfile
import wave

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, "..", "..", "src", "client", "resources", "assets", "crac")


def chemin(c):
    c = os.path.join(ASSETS, c)
    os.makedirs(os.path.dirname(c), exist_ok=True)
    return c


def ecrire(c, o):
    with open(chemin(c), "w", encoding="utf-8", newline="\n") as f:
        json.dump(o, f, ensure_ascii=False, indent=2)
        f.write("\n")


def dessin(lignes, teintes):
    """Une lettre par pixel ; « . » : rien."""
    im = Image.new("RGBA", (len(lignes[0]), len(lignes)))
    for y, l in enumerate(lignes):
        assert len(l) == im.width, (y, l)
        for x, c in enumerate(l):
            if c != ".":
                im.putpixel((x, y), teintes[c] + (255,))
    return im


def objet(nom, im):
    im.save(chemin("textures/item/%s.png" % nom))
    ecrire("models/item/%s.json" % nom, {"parent": "minecraft:item/generated", "textures": {"layer0": "crac:item/" + nom}})


# ------------------------------------------------------------------------------------------------------- passe-partout, lingots

ROSSIGNOL = [
    "................",
    "...abb..........",
    "..a...b.........",
    "..b...c.........",
    "..b...c...ab....",
    "...bcc.....bb...",
    "....rR......c...",
    "....rRR....bc...",
    ".....rRR..b.....",
    "......rRRb......",
    ".......bRR......",
    "......b.rRR.....",
    "....bb...rRR....",
    "...bc.....rRk...",
    "...c.......kk...",
    "................"]
LINGOT = [
    "................",
    "................",
    "................",
    "................",
    "......aaaaaaa...",
    ".....abbbbbbbd..",
    "....abbbabbbdd..",
    "...abbbbbbbddd..",
    "..aaaaaaaaddde..",
    "..bbbbbbbbdde...",
    "..bcccbbbbde....",
    "..cccccccce.....",
    "..eeeeeeee......",
    "................",
    "................",
    "................"]


def lingots():
    acier = {"a": (186, 190, 194), "b": (142, 147, 153), "c": (104, 109, 116), "d": (82, 86, 93), "e": (47, 50, 56)}
    titane = {"a": (214, 222, 232), "b": (158, 174, 194), "c": (116, 132, 156), "d": (88, 102, 126), "e": (48, 58, 78)}
    for nom, t in (("lingot_metal", acier), ("lingot_titane", titane)):
        im = dessin(LINGOT, t)
        objet(nom, im)
        grand = Image.new("RGBA", (256, 256))   # écran de la fonderie
        vu = im.crop((1, 3, 15, 14)).resize((14 * 17, 11 * 17), Image.NEAREST)
        grand.paste(vu, ((256 - vu.width) // 2, (256 - vu.height) // 2))
        grand.save(chemin("textures/gui/terrains/%s.png" % nom))


# ------------------------------------------------------------------------------------------------------- four

def grain(im, force, graine):
    a = random.Random(graine)
    for y in range(im.height):
        for x in range(im.width):
            r, v, b, o = im.getpixel((x, y))
            k = a.randint(-force, force)
            im.putpixel((x, y), tuple(max(0, min(255, c + k)) for c in (r, v, b)) + (o,))
    return im


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            im.putpixel((x, y), c + (255,))


def tole():
    im = Image.new("RGBA", (32, 32), (78, 80, 82, 255))
    for x in (0, 31):
        rect(im, x, 0, x + 1, 32, (52, 54, 57))
    rect(im, 0, 0, 32, 1, (108, 110, 112))
    rect(im, 0, 15, 32, 16, (50, 52, 55))
    rect(im, 0, 16, 32, 17, (102, 104, 106))
    rect(im, 0, 31, 32, 32, (44, 46, 49))
    for y in (3, 12, 19, 28):
        for x in (3, 28):
            rect(im, x, y, x + 1, y + 1, (132, 133, 134))
            rect(im, x, y + 1, x + 1, y + 2, (44, 46, 49))
    a = random.Random(7)
    for _ in range(9):   # coulures de rouille, sous les joints
        x, y = a.randint(2, 29), a.choice((1, 17))
        for k in range(a.randint(3, 9)):
            if y + k < 31:
                im.putpixel((x, y + k), (118 - 4 * k, 74 - 2 * k, 46, 255))
    return grain(im, 5, 1)


def brique():
    im = Image.new("RGBA", (16, 16), (58, 52, 48, 255))
    for r in range(4):
        for k in range(-1, 3):
            x0 = k * 8 + (4 if r % 2 else 0)
            for y in range(r * 4, r * 4 + 3):
                for x in range(max(0, x0), min(16, x0 + 7)):
                    im.putpixel((x, y), (112, 84, 68, 255) if y > r * 4 else (130, 99, 80, 255))
    return grain(im, 7, 2)


def braise():
    im = Image.new("RGBA", (16, 16))
    a = random.Random(3)
    for y in range(16):
        for x in range(16):
            k = a.random() * 0.45 + y / 16 * 0.65
            im.putpixel((x, y), (min(255, int(120 + 150 * k)), int(40 + 130 * k * k), int(14 + 40 * k ** 3), 255))
    return im


def face(t, uv=None, **plus):
    o = {"texture": "#" + t}
    if uv:
        o["uv"] = uv
    o.update(plus)
    return o


def boite(de, a, t, **faces):
    """Une boîte ; l'image garde la même taille partout (32 pixels pour deux cases, ou 16 pour une)."""
    x0, y0, z0 = de
    x1, y1, z1 = a

    def coupe(n):
        return max(0, min(16, n / 2 if t == "tole" else n))
    l, h, p = coupe(x1 - x0), coupe(y1 - y0), coupe(z1 - z0)
    f = {"north": face(t, [0, 0, l, h]), "south": face(t, [0, 0, l, h]), "west": face(t, [0, 0, p, h]), "east": face(t, [0, 0, p, h]),
         "up": face(t, [0, 0, l, p]), "down": face(t, [0, 0, l, p])}
    for k, v in faces.items():
        if v is None:
            f.pop(k)
        else:
            f[k] = v
    return {"from": de, "to": a, "faces": f}


def four():
    for nom, im in (("four_tole", tole()), ("four_brique", brique()), ("four_braise", braise())):
        im.save(chemin("textures/block/%s.png" % nom))
    # vu de face (sud) : deux cases de large, deux de haut, une case de plus vers le mur
    elements = [
        boite([0, 0, -14], [32, 9, 15], "brique"),                       # socle
        boite([1, 9, -13], [7, 23, 14], "tole"),                         # joue gauche
        boite([25, 9, -13], [31, 23, 14], "tole"),                       # joue droite
        boite([1, 23, -13], [31, 28, 14], "tole"),                       # dessus
        boite([7, 9, -13], [25, 23, 4], "tole", south=face("braise", [0, 0, 16, 12])),   # foyer, braises au fond
        boite([7, 9, 4], [25, 10, 13], "brique", up=face("braise", [0, 8, 16, 16]), south=None, down=None),
        boite([6, 22, 13], [26, 24, 15.5], "tole"),                      # porte relevée
        boite([11, 28, -11], [21, 32, -1], "tole", down=None),           # départ de la cheminée
        boite([26, 28, 2], [30, 31, 10], "brique"),                      # moule posé dessus
    ]
    ecrire("models/block/four.json", {"textures": {"tole": "crac:block/four_tole", "brique": "crac:block/four_brique", "braise": "crac:block/four_braise",
                                                   "particle": "crac:block/four_tole"}, "elements": elements})
    v = {}
    for f, y in {"south": 0, "west": 90, "north": 180, "east": 270}.items():
        v["facing=%s,principal=true" % f] = {"model": "crac:block/four", **({"y": y} if y else {})}
        v["facing=%s,principal=false" % f] = {"model": "crac:block/terrains/vide"}
    ecrire("blockstates/four.json", {"variants": v})


# ------------------------------------------------------------------------------------------------------- sirène

def sirene():
    """Une alarme de bâtiment : deux notes qui alternent, sourdes, huit secondes, avec un fondu à la fin."""
    hz, duree = 44100, 8.0
    n, ph, bas, son = int(hz * duree), 0.0, 0.0, []
    for i in range(n):
        t = i / hz
        pas = (t % 0.9) / 0.9
        f = 640 + 210 * (1 / (1 + math.exp(-40 * (pas - 0.08))) - 1 / (1 + math.exp(-40 * (pas - 0.55))))
        ph += 2 * math.pi * f / hz
        brut = sum(math.sin(ph * k) / k for k in (1, 3, 5, 7))
        bas += 0.22 * (brut - bas)   # pavillon en tôle : aigus mangés
        son.append(bas * min(1, t / 0.05) * min(1, (duree - t) / 1.2))
    haut = max(abs(x) for x in son)
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "s.wav")
        with wave.open(w, "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(hz)
            f.writeframes(b"".join(struct.pack("<h", int(x / haut * 26000)) for x in son))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "2", chemin("sounds/sirene.ogg")], check=True)
    c = chemin("sounds.json")
    with open(c, encoding="utf-8") as f:
        o = json.load(f)
    o["sirene"] = {"subtitle": "subtitles.crac.sirene", "sounds": [{"name": "crac:sirene", "attenuation_distance": 48}]}
    ecrire("sounds.json", o)


objet("passe_partout", dessin(ROSSIGNOL, {"a": (206, 210, 214), "b": (150, 156, 162), "c": (98, 104, 112), "r": (150, 44, 36), "R": (108, 28, 26), "k": (54, 20, 20)}))
lingots()
four()
sirene()
