"""Images des terrains de clan pour le propriétaire (maquettes/bases_1jan/terrains/), d'après le dernier plan (cache/plan.pkl) :

    python outils/ile/terrains_planches.py carte          la carte de l'île, tous les terrains numérotés, une couleur par genre
    python outils/ile/terrains_planches.py vues [ids]     six terrains vus dans notre aperçu (pas le vrai jeu), puis la planche des six
    python outils/ile/terrains_planches.py captures [ids] écrit outils/capture/scripts/ci_terrains.json : les mêmes six terrains dans le vrai jeu (deux vues chacun)

Les arbres ne sont dessinés que si leurs modèles d'aperçu sont dans outils/ile/props/ (LISEZMOI, « Terrains de clan »).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI / "villes"), str(ICI / "terrain")]
SORTIE = ICI.parents[1] / "maquettes/bases_1jan/terrains"
O = 2048
COULEURS = {"ville": (235, 70, 60), "campagne": (250, 200, 40), "recule": (60, 150, 255)}
NOMS = {"ville": "près d'une ville", "campagne": "en campagne, au bord d'un chemin", "recule": "reculé (forêt, hauteurs, bord de lac)"}
# teintes du fond par matière du sol (terrain/matieres.py), vues du ciel
TEINTES = {0: (104, 140, 72), 1: (140, 150, 80), 2: (128, 100, 70), 3: (130, 128, 122), 4: (120, 120, 120), 5: (214, 200, 150), 6: (236, 240, 244), 7: (200, 180, 130), 8: (92, 110, 60),
           9: (100, 86, 66), 10: (205, 188, 140), 11: (150, 140, 90), 12: (140, 136, 128), 13: (200, 225, 240), 14: (110, 110, 110), 15: (70, 100, 56), 16: (120, 108, 96)}


def police(taille, gras=True):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if gras else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        try:
            return ImageFont.truetype(f, taille)
        except OSError:
            pass
    return ImageFont.load_default()


def terrains():
    return json.loads((ICI / "donnees/terrains.json").read_text(encoding="utf-8"))["terrains"]


def fond(P, pas=2):
    """L'île vue du ciel, au demi : matière du sol, relief en ombre légère, eau, forêt, voies, bâtiments."""
    T = P["T"]
    s = (T["h"].astype(np.float32) + 1 + T["n"].astype(np.float32) / 8)
    mat, eau, occ, foret = T["mat"], T["eau"], T["occupe"], T["foret"].astype(np.float32)
    pal = np.zeros((256, 3), np.float32) + 120
    for k, c in TEINTES.items():
        pal[k] = c
    C = pal[np.minimum(mat, 255)]
    C[np.isin(mat, (17, 18))] = TEINTES[0]
    C[np.isin(mat, (19, 20))] = TEINTES[6]
    C[mat == 21] = TEINTES[5]
    C[mat > 21] = (150, 146, 138)                                       # matières de route
    f = np.clip(foret / max(1.0, float(np.percentile(foret, 99))), 0, 1)[..., None]
    C = C * (1 - .55 * f) + np.array((44, 84, 44), np.float32) * (.55 * f)
    gz, gx = np.gradient(s)
    C *= np.clip(1 + (gx + gz) * .10, .72, 1.25)[..., None]
    mer = eau > -90
    C[mer] = (70, 120, 170)
    C[mer & (s < 58)] = (52, 96, 150)
    C[np.isin(occ, (1, 2))] = (236, 232, 222)
    C[occ == 4] = (60, 60, 60)
    C[occ == 9] = (110, 70, 60)
    from PIL import Image
    return Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)).resize((4096 // pas, 4096 // pas), Image.LANCZOS)


def carte():
    import assembler as AS
    from PIL import ImageDraw
    P = AS.charger_plan()
    pas = 2
    im = fond(P, pas)
    d = ImageDraw.Draw(im)
    L = terrains()
    f, fl, ft = police(18), police(26), police(40)
    for t in L:
        x, z = (t["x"] + O) / pas, (t["z"] + O) / pas
        c = COULEURS[t["genre"]]
        if t.get("chemin"):
            d.line([(x, z), ((t["chemin"][0] + O) / pas, (t["chemin"][1] + O) / pas)], fill=(90, 60, 30), width=3)
        d.rectangle([x - 16, z - 14, x + 16, z + 14], fill=c, outline=(0, 0, 0), width=2)   # le terrain fait 16 points à cette échelle ; grossi pour rester lisible
        dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[t["sens"]]
        d.polygon([(x + dx * 17 - dz * 7, z + dz * 15 - dx * 7), (x + dx * 17 + dz * 7, z + dz * 15 + dx * 7), (x + dx * 26, z + dz * 24)], fill=(0, 0, 0))
        n = t["id"][1:].lstrip("0")
        d.text((x, z), n, fill=(0, 0, 0) if t["genre"] == "campagne" else (255, 255, 255), font=f, anchor="mm")
    # légende, en haut à gauche (mer)
    x0, y0 = 30, 30
    d.rounded_rectangle([x0, y0, x0 + 900, y0 + 262], 14, fill=(16, 18, 24), outline=(255, 255, 255))
    d.text((x0 + 22, y0 + 14), "Terrains de clan : %d places de 31 × 31" % len(L), fill=(255, 255, 255), font=ft)
    for k, g in enumerate(("ville", "campagne", "recule")):
        y = y0 + 80 + 42 * k
        d.rectangle([x0 + 24, y, x0 + 52, y + 28], fill=COULEURS[g], outline=(0, 0, 0), width=2)
        d.text((x0 + 68, y - 2), "%s : %d" % (NOMS[g], sum(1 for t in L if t["genre"] == g)), fill=(255, 255, 255), font=fl)
    d.text((x0 + 24, y0 + 210), "Pointe noire : côté de l'entrée. Trait brun : chemin de terre vers la voie.", fill=(220, 220, 220), font=police(21, False))
    SORTIE.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(SORTIE / "carte_terrains.jpg", quality=90)
    print(SORTIE / "carte_terrains.jpg", im.size)


def choisir(L, ids):
    if ids:
        return [t for t in L if t["id"] in ids]
    out, vus = [], set()
    for g in ("ville", "campagne", "recule"):                           # deux par genre, de climats différents
        for t in sorted((t for t in L if t["genre"] == g), key=lambda t: (t["climat"] in vus, t["terrassement"])):
            if sum(1 for u in out if u["genre"] == g) < 2 and t["climat"] not in {u["climat"] for u in out if u["genre"] == g}:
                out.append(t)
                vus.add(t["climat"])
    return out


def oeil(t, recul=44, cote=28, haut=42):
    """Le point de vue d'un terrain : de biais, du côté de l'entrée, en hauteur. Rend (x, z, hauteur au-dessus du terrain, lacet, tangage)."""
    dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[t["sens"]]
    ox, oz = t["x"] + dx * recul - dz * cote, t["z"] + dz * recul + dx * cote
    la = (math.degrees(math.atan2(-(t["x"] - ox), t["z"] - oz)) + 360) % 360
    return ox + .5, oz + .5, haut, la, math.degrees(math.atan2(haut - 1, math.hypot(recul, cote)))


def captures(ids):
    """Script du vrai jeu (mod Capture, jamais livré) : chaque terrain vu de biais puis d'au-dessus. À relancer si la liste des terrains change."""
    sys.path.insert(0, str(ICI / "revue"))
    import captures as CA
    e = list(CA.DEBUT)
    for t in choisir(terrains(), ids):
        x, z, h, la, ta = oeil(t)
        for nom, (a, b, y, l, g) in (("biais", (x, z, t["y"] + 1 + h, la, ta)), ("dessus", (t["x"] + .5, t["z"] + 12.5, t["y"] + 46, 180, 75))):
            e += [{"console": "execute in minecraft:overworld run tp @j %.1f 150 %.1f %d %d" % (a, b, l, g)}, {"attendre": 150},
                  {"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %d %d" % (a, y, b, l, g)}, {"attendre": 20}, {"regard": [round(l), round(g)]}, {"attendre": 14},
                  {"capture": "terrain_%s_%s" % (t["id"], nom)}]
    e += [{"console": "diag etat"}, {"attendre": 40}, {"fin": True}]
    d = {"_lisez_moi": ["Terrains de clan (02/01) : six terrains vides de la carte, de climats et de genres différents, vus de biais puis d'au-dessus.",
                        "Écrit par outils/ile/terrains_planches.py captures d'après outils/ile/donnees/terrains.json : à relancer si la liste change."],
         "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": e}
    f = ICI.parent / "capture/scripts/ci_terrains.json"
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    print("%s : %d vues" % (f.name, sum("capture" in q for q in e)))


def vues(ids):
    import assembler as AS
    import _essai as ES
    import os
    from PIL import Image, ImageDraw
    os.chdir(ICI)                                                       # l'aperçu cherche son atelier (images de Minecraft) depuis outils/ile
    AS.R.charger()
    P = AS.charger_plan()
    L = choisir(terrains(), ids)
    SORTIE.mkdir(parents=True, exist_ok=True)
    ims = []
    for t in L:
        x, y, z = t["x"], t["y"], t["z"]
        for r in (96, 80, 68, 58):                                       # en forêt, chaque arbre a sa couleur : une trop grande scène dépasse ce que l'aperçu sait ranger
            try:
                sc = ES.scene(P, x - r, z - r, x + r, z + r, haut=150)
                break
            except OverflowError:
                continue
        ox, oz, h, la, ta = oeil(t)
        im = ES.photo(sc, (ox, y + 1 + h, oz), la, ta, 960, 540, 70, 1.5, 24).convert("RGB")
        d = ImageDraw.Draw(im)
        lieu = {"forêt": "clairière en forêt", "hauteurs": "sur les hauteurs", "bord de l'eau": "au bord de l'eau"}.get(t.get("cadre"), "dans un pré")
        if t["climat"] in ("désert", "savane", "terres sèches"):
            lieu = "dans le désert" if (t["climat"], lieu) == ("désert", "dans un pré") else "%s (%s)" % (lieu, t["climat"])
        titre = "Terrain %s — %s : %s%s" % (t["id"][1:].lstrip("0"), {"ville": "près d'une ville", "campagne": "en campagne", "recule": "reculé"}[t["genre"]], lieu,
                                            "" if not t.get("chemin") else ", chemin jusqu'à la voie")
        d.rectangle([0, 0, 960, 34], fill=(16, 18, 24))
        d.text((10, 5), titre, fill=(255, 255, 255), font=police(20))
        im.save(SORTIE / ("terrain_%s.jpg" % t["id"]), quality=88)
        ims.append(im)
        print(t["id"], flush=True)
    if ims:
        m = 10
        pl = Image.new("RGB", (960 * 2 + m * 3, (540 + m) * ((len(ims) + 1) // 2) + m + 40), "white")
        ImageDraw.Draw(pl).text((m, 8), "Six terrains de clan, vides (aperçu du programme, pas le vrai jeu) : quatre piquets aux coins, deux plus hauts à l'entrée", fill="black", font=police(22))
        for k, im in enumerate(ims):
            pl.paste(im, (m + (k % 2) * (960 + m), 40 + m + (k // 2) * (540 + m)))
        pl.save(SORTIE / "six_terrains.jpg", quality=88)
        print(SORTIE / "six_terrains.jpg")


if __name__ == "__main__":
    if sys.argv[1:2] == ["carte"]:
        carte()
    elif sys.argv[1:2] == ["vues"]:
        vues(sys.argv[2:])
    elif sys.argv[1:2] == ["captures"]:
        captures(sys.argv[2:])
    else:
        print(__doc__)
