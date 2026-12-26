"""Garde-corps de HeraliZ Décors (18/10, demande du propriétaire : « poser deux model 240 sur le même bloc pour faire un
angle ») : le garde-corps en métal du « Model 240 » du mod de meubles (même forme, même texture, lue dans le mod de
meubles : rien n'est copié), mais un même bloc peut en porter un sur chacun de ses 4 côtés (nord, est, sud, ouest). Le
garde-corps est posé à l'intérieur du bloc, contre le bord (le Model 240 dépasse de 1 px chez le voisin) : deux côtés se
rejoignent en angle sans trou.

    import garde_corps ; garde_corps.ecrire(A)        (appelé par gen_assets.py)
"""
import json
import os

NS = "heraliz_decors"
BLOC = "garde_corps"
NOMS = {BLOC: ("Garde-corps (métal)", "Railing (metal)")}
TEX = "cfm:block/blocks/iron_block"
GRIS = BLOC + "_gris"

# boîtes du Model 240 (côté nord), décalées de 1 px vers l'intérieur du bloc (z de 0 à 1) ; mêmes UV
BOITES = (
    ((0, 0, 0), (0.5, 16, 1), {"north": [3.125, 0, 3.625, 16], "east": [4.25, 0, 5.25, 16], "south": [3.5, 0, 4, 16],
                               "west": [4.25, 0, 5.25, 16], "up": [4.25, 14.75, 5.25, 16], "down": [4.25, 0, 5.25, 16]}),
    ((15.5, 0, 0), (16, 16, 1), {"north": [15, 0, 15.5, 16], "east": [15, 0, 16, 16], "south": [15, 0, 15.5, 16],
                                 "west": [15, 0, 16, 16], "up": [15, 14.5, 16, 16], "down": [15, 0, 16, 16]}),
    ((0.5, 15, 0), (15.5, 16, 1), {"north": [1, 2.625, 16, 3.625], "east": [1.5, 2.625, 15.5, 3.625],
                                   "south": [1, 2.625, 16, 3.625], "west": [1.5, 2.625, 15.5, 3.625],
                                   "up": [1.5, 2.625, 15.5, 3.625], "down": [1.5, 2.625, 15.5, 3.625]}),
    ((0.5, 12, 0), (15.5, 12.8, 0.8), {"north": [1, 2.625, 16, 3.425], "east": [1.5, 2.625, 15.5, 3.625],
                                       "south": [1, 2.625, 16, 3.425], "west": [1.5, 2.625, 15.5, 3.625],
                                       "up": [1.5, 2.625, 15.5, 3.625], "down": [1.5, 2.625, 15.5, 3.625]}),
    ((0.5, 5, 0), (15.5, 6, 1), {"north": [1.5, 2.625, 15.5, 3.625], "east": [1.5, 2.625, 15.5, 3.625],
                                 "south": [1, 2.625, 16, 3.625], "west": [1.5, 2.625, 15.5, 3.625],
                                 "up": [1.5, 2.625, 15.5, 3.625], "down": [1.5, 2.625, 15.5, 3.625]}),
)
DIRS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))


def modele():
    el = [{"from": list(a), "to": list(b), "faces": {f: {"uv": uv, "texture": "#0"} for f, uv in faces.items()}}
          for a, b, faces in BOITES]
    return {"textures": {"0": TEX, "particle": TEX}, "elements": el}


def objet():
    return {"parent": f"{NS}:block/{BLOC}", "display": {
        "gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.625, 0.625, 0.625]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
        "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]}}}


def etat():
    return {"multipart": [{"when": {d: "true"}, "apply": {"model": f"{NS}:block/{BLOC}", "y": y}} for d, y in DIRS]}


def ecrire(A):
    for sous, obj in (("models/block", modele()), ("models/item", objet()), ("blockstates", etat())):
        os.makedirs(os.path.join(A, sous), exist_ok=True)
        chemin = os.path.join(A, sous, BLOC + ".json")
        if os.path.exists(chemin) and "atelier des modèles du 24/12" in open(chemin, encoding="utf-8").read():
            continue                                                 # modèle refait (maquettes/modeles_24dec) : gardé
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1)


def ecrire_gris(A):
    """garde_corps_gris (24/12, nouvelle carte) : même modèle et mêmes raccords, métal gris propre pour les bunkers, la tour et la base arctique.
    L'image est celle du garde-corps, la rouille en moins : chaque point rouillé reprend le métal nu le plus proche, le long de la barre."""
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(os.path.join(A, "textures/block", BLOC + ".png")).convert("RGBA")).astype(float)
    c, al = im[..., :3], im[..., 3] > 127
    net = al & ((c.max(-1) - c.min(-1)) < 22)
    out, h, w = c.copy(), *al.shape
    for y in range(h):
        for x in range(w):
            if al[y, x] and not net[y, x]:
                for dy, dx in ((0, 1), (1, 0)):                      # le long de la ligne (barres), sinon de la colonne (montants)
                    l, t = [], 1
                    while len(l) < 4 and t < 48:
                        for s in (t, -t):
                            a, b = y + s * dy, x + s * dx
                            if 0 <= a < h and 0 <= b < w and net[a, b]:
                                l.append(c[a, b])
                        t += 1
                    if len(l) >= 3:
                        out[y, x] = np.median(l, 0)
                        break
                else:
                    out[y, x] = (92, 93, 94)
    g = out.mean(-1, keepdims=True)
    r = np.random.default_rng(7).normal(0, 2.2, (h, w, 1))
    out = np.clip((g * 1.12 + 10 + r) * np.array([0.985, 1.0, 1.02]), 0, 255)       # un peu plus clair, à peine bleuté
    Image.fromarray(np.dstack([out, im[..., 3]]).astype("uint8")).save(os.path.join(A, "textures/block", GRIS + ".png"), optimize=True)
    for sous in ("models/block", "models/item", "blockstates"):
        t = open(os.path.join(A, sous, BLOC + ".json"), encoding="utf-8").read()
        with open(os.path.join(A, sous, GRIS + ".json"), "w", encoding="utf-8") as f:
            f.write(t.replace(NS + ":block/" + BLOC + '"', NS + ":block/" + GRIS + '"'))


if __name__ == "__main__":
    ecrire(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "client", "resources", "assets", NS))
    ecrire_gris(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "client", "resources", "assets", NS))
