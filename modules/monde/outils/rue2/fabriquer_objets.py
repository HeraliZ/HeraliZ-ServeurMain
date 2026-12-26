#!/usr/bin/env python3
"""Refait les objets d'avant le 23/12 (objets_1.py, objets_2.py...) : une image par lot, maillages, modèles, états de bloc et objets. Identifiants, états,
place et collisions d'origine : rien à changer dans le Java ni sur la carte. Jamais à la main : changer les programmes de ce dossier.

    python modules/monde/outils/rue2/fabriquer_objets.py [objets_1 objets_2...]"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outils_rue2  # noqa: E402,F401
import atelier_meubles as A  # noqa: E402
import fabriquer_meubles as F  # noqa: E402
import fabriquer_rue2 as R  # noqa: E402

RACINES = {"heraliz_decors": A.ASSETS, "heralisz_utils": A.ASSETS.parent / "heralisz_utils", "heraliz_loot": A.ICI.parents[2] / "loot/src/client/resources/assets/heraliz_loot"}
LOTS = {"objets_1": (512, None), "objets_2": (512, None)}
AILLEURS = {"herisson": "heralisz_utils", "echaf_croix": "heralisz_utils", "vanne": "heralisz_utils", "panneau_radiation": "heralisz_utils"}                                       # blocs d'un autre mod
VIDE = "heraliz_decors:block/rue2/vide_metal"
COTES = {"north": 0, "east": 90, "south": 180, "west": 270}


def pose(nom): return lambda p: (f"{nom}_{p['pose']}", F.ANGLE[p["facing"]])


def partie(cle, qui, tour=True):
    """Objet de plusieurs cases, dessiné en entier par une seule : celle de devant, à gauche quand on le regarde."""
    return lambda p, nom=None: (None, 0) if p[cle] != qui else (nom, F.ANGLE[p["facing"]] if tour else 0)


# bloc -> règle : états -> (modèle ou None pour une case vide, quart de tour) ; sans règle : un seul modèle, tourné par « facing » s'il existe
ETATS = {"lampe_mineur": pose("lampe_mineur"), "projecteur": pose("projecteur"), "fenetre_volets": lambda p: ("fenetre_volets_" + p["partie"], F.ANGLE[p["facing"]]),
         "cuve_specimen": lambda p: ("cuve_specimen" + ("_cassee" if p["cassee"] == "true" else ""), F.ANGLE[p["facing"]]), "grand_groupe_ventilation": partie("partie", "so", False)}
BARRIERES = ("balustrade_fer", "barriere_file_attente")                                                          # poteau et côtés, comme une barrière de Minecraft
OBJET = {"balustrade_fer": "balustrade_fer_cote", "barriere_file_attente": "barriere_file_attente_poteau", "lampe_mineur": "lampe_mineur_sol", "projecteur": "projecteur_sol", "fenetre_volets": "fenetre_volets_seule"}    # modèle montré dans l'inventaire


def ecrire_modele(nom, m, pl, lot, faits):
    """Maillage (toujours dans heraliz_decors) et son fichier de modèle."""
    ns = AILLEURS.get(nom, "heraliz_decors"); M = A.ASSETS / f"models/block/rue2/{lot}"; o = M / f"{nom}.obj"; F.ecrire(o, m.obj(lot).replace("outils/meubles", "outils/rue2"))
    d = R.modele("heraliz_decors", f"rue2/{lot}/{nom}", pl, m, F.PARTICULE[m.matiere]); d["automatic_culling"] = m.cases == (1, 1, 1); d["display"] = F.affichage(m); j = RACINES[ns] / f"models/block/{nom}.json"; F.ecrire(j, json.dumps(d, indent=1) + "\n"); faits += [o, j]


def ecrire_bloc(nom, noms):
    """États de bloc et objet d'inventaire ; les états d'avant sont repris un par un."""
    ns = AILLEURS.get(nom, "heraliz_decors"); B = RACINES[ns]; e = B / f"blockstates/{nom}.json"; d = json.loads(e.read_text(encoding="utf-8")); i = B / f"models/item/{nom}.json"
    if nom in BARRIERES:
        c = f"{ns}:block/{nom}_cote"; q = {"multipart": [{"apply": {"model": f"{ns}:block/{nom}_poteau"}}] + [{"when": {k: "true"}, "apply": {"model": c, **({"y": y} if y else {})}} for k, y in COTES.items()]}
    else:
        v = {}
        for k in d["variants"]:
            p = dict(x.split("=") for x in k.split(",") if x); r = ETATS.get(nom); mod, y = (r(p) if r and r.__code__.co_argcount == 1 else r(p, nom)) if r else (nom, F.ANGLE[p["facing"]] if "facing" in p else 0)
            v[k] = {"model": VIDE if mod is None else f"{ns}:block/{mod}", **({"y": y} if y and mod else {})}
        q = {"variants": v}
    F.ecrire(e, json.dumps(q, indent=1) + "\n"); F.ecrire(i, json.dumps({"parent": f"{ns}:block/{OBJET.get(nom, nom)}"}, indent=1) + "\n")


def lot(nom_lot, taille):
    R.charger(nom_lot); L = [m() for m in A.FACES.values() if any(getattr(c.cell_contents, "__module__", "") == "rue2_" + nom_lot for c in m.__closure__)]      # seulement ceux de ce programme (il peut en lire d'autres)
    pl = R.planche(nom_lot, L, taille); faits = []; t = A.ASSETS / f"textures/block/rue2/{nom_lot}.png"
    Image.fromarray(pl.img, "RGBA").save(t, optimize=True); F.ecrire(A.ASSETS / f"models/block/rue2/{nom_lot}/{nom_lot}.mtl", F.MTL.format(t=f"heraliz_decors:block/rue2/{nom_lot}"))
    for m in L: ecrire_modele(m.nom, m, pl, nom_lot, faits)
    noms = {m.nom for m in L}; blocs = {n for n in noms if (RACINES[AILLEURS.get(n, "heraliz_decors")] / f"blockstates/{n}.json").exists()} | {b for b in list(BARRIERES) + ["lampe_mineur", "projecteur", "fenetre_volets"] if any(n.startswith(b + "_") for n in noms)}
    for b in sorted(blocs): ecrire_bloc(b, noms)
    print(f"[objets] {nom_lot} : {len(L)} modèles, {len(blocs)} blocs, {sum(m.compte() for m in L)} faces, image {pl.taille[0]} x {pl.taille[1]} remplie à {pl.plein:.0%} (finesse x {pl.k:.2f})"); print("   ", ", ".join(f"{m.nom} {m.compte()}" for m in L)); return L


def main():
    for n, t in LOTS.items():
        if len(sys.argv) < 2 or n in sys.argv[1:]: lot(n, t)


if __name__ == "__main__":
    main()
