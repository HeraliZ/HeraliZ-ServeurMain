"""Modèles des blocs et des fusibles des terrains de clan : copiés des maquettes validées (maquettes/bases_1jan/modeles) vers
assets/crac, avec leurs états (facing, principal, open, etat). À relancer après chaque retouche des maquettes :
    python modules/bases/outils/terrains/modeles_en_jeu.py [dossier des modeles]"""
import json
import math
import os
import shutil
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..", "..", "..", "..")
SOURCE = os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RACINE, "maquettes", "bases_1jan", "modeles"), "maquette_bases")
ASSETS = os.path.join(ICI, "..", "..", "src", "client", "resources", "assets", "crac")
TOURS = {"south": 0, "west": 90, "north": 180, "east": 270}
TAILLES = ("petit", "moyen", "grand"), ("petite", "moyenne", "grande")

MEUBLES = ["%s_%s" % (m, t) for m in ("rangement", "coffre_fort") for t in TAILLES[0]] \
    + ["%s_%s" % (m, t) for m in ("etagere", "armoire_securisee") for t in TAILLES[1]] + ["trousse"]
SIMPLES = MEUBLES + ["alarme", "table_plan", "plan_mural", "panneau_terrain"]
PORTAILS = ["portail_grillage", "portail_tole", "portail_blinde", "porte_garage"]
BOITIERS = ["vide", "peu", "plein", "force", "attaque"]
FUSIBLES = ["fusible_petit", "fusible_moyen", "fusible_gros", "fusible_rare"]
textures = set()


def ecrire(chemin, o):
    chemin = os.path.join(ASSETS, chemin)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        json.dump(o, f, ensure_ascii=False, indent=2)
        f.write("\n")


def texte(chemin):
    with open(os.path.join(SOURCE, chemin), encoding="utf-8") as f:
        return f.read().replace("maquette_bases:", "crac:terrains/").replace("crac:terrains/block/", "crac:block/terrains/") \
            .replace("crac:terrains/models/block/", "crac:models/block/terrains/")


def modele(nom):
    """Copie le modèle {nom} (json, obj, mtl) et note sa texture ; rend son identifiant."""
    d = os.path.join(ASSETS, "models", "block", "terrains")
    os.makedirs(d, exist_ok=True)
    obj = texte("models/block/%s.obj" % nom)
    mtl = [l.split()[1] for l in obj.splitlines() if l.startswith("mtllib")][0]
    for n in ("%s.json" % nom, "%s.obj" % nom, mtl):
        with open(os.path.join(d, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(texte("models/block/" + n))
    for l in texte("models/block/" + mtl).splitlines():
        if "crac:block/terrains/" in l:
            textures.add(l.split("crac:block/terrains/")[1].strip())
    return "crac:block/terrains/" + nom


def etats(bloc, choix):
    """choix : {propriétés en plus : modèle}. Les cases qui ne portent pas le modèle sont vides."""
    v = {}
    for plus, nom in choix.items():
        m = modele(nom)
        for face, y in TOURS.items():
            for principal in ("true", "false"):
                p = dict(x.split("=") for x in plus.split(",") if x)
                p.update(facing=face, principal=principal)
                cle = ",".join("%s=%s" % k for k in sorted(p.items()))
                v[cle] = {"model": m if principal == "true" else "crac:block/terrains/vide"}
                if y and principal == "true":
                    v[cle]["y"] = y
    ecrire("blockstates/%s.json" % bloc, {"variants": v})


def fusible(nom):
    m = json.loads(texte("models/block/%s.json" % nom))
    modele(nom)
    ys = [float(l.split()[2]) for l in texte("models/block/%s.obj" % nom).splitlines() if l.startswith("v ")]
    haut, milieu = max(ys) - min(ys), (max(ys) + min(ys)) / 2 - 0.5

    def vue(taille, tour, dx=0.0, dy=0.0):
        """Le fusible centré, {taille} de haut (en cases), penché de {tour} degrés."""
        e = round(min(4.0, taille / haut), 3)
        a = math.radians(tour)
        return {"rotation": [0, 0, tour], "scale": [e] * 3,
                "translation": [round(16 * (math.sin(a) * milieu * e + dx), 2), round(16 * (-math.cos(a) * milieu * e + dy), 2), 0]}
    main = vue(0.5, 0, 0, 0.15)
    m["gui_light"] = "front"
    m["display"] = {"gui": vue(1.05, -40), "fixed": vue(0.9, -40), "ground": vue(0.4, 0, 0, 0.1),
                    "thirdperson_righthand": main, "thirdperson_lefthand": main, "firstperson_righthand": main, "firstperson_lefthand": main}
    ecrire("models/item/%s.json" % nom, m)


def main():
    shutil.rmtree(os.path.join(ASSETS, "models", "block", "terrains"), ignore_errors=True)
    for b in SIMPLES:
        etats(b, {"": b})
    for b in PORTAILS:
        etats(b, {"open=false": b, "open=true": b + "_ouvert"})
    etats("boitier", {"etat=" + e: "boitier_" + e for e in BOITIERS})
    for f in FUSIBLES:
        fusible(f)
    ecrire("blockstates/limite_terrain.json", {"variants": {"": {"model": "crac:block/terrains/vide"}}})
    ecrire("models/block/terrains/vide.json", {"textures": {"particle": "crac:block/terrains/caisses"}})
    textures.add("caisses")
    os.makedirs(os.path.join(ASSETS, "textures", "block", "terrains"), exist_ok=True)
    for t in sorted(textures):
        shutil.copyfile(os.path.join(SOURCE, "textures", "block", t + ".png"), os.path.join(ASSETS, "textures", "block", "terrains", t + ".png"))
    print("textures :", ", ".join(sorted(textures)))


main()
