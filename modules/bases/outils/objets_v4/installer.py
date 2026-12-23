#!/usr/bin/env python3
"""
Écrit les objets « v4 » (modèles et textures) dans maquettes/bases_v4/assets/crac/, avec les mêmes outils que le mod
(coffres_modeles.installer, coffres_simples.installer_caisse, adossement, tc_modele, coeur_simple), après contrôle :
  - aucune face confondue (faces_confondues.py), fermé, ouvert, pièces mobiles, variantes collées au mur ;
  - encombrement : dans la boîte de l'objet actuel ; mesures écrites en Java (CoffresDonnees) identiques ;
  - pièces mobiles : mêmes os, charnières, axes, angles ;
  - chaque fichier écrit remplace un fichier qui existe déjà dans le mod ; états de bloc inchangés.

    python installer.py [objet...] [--mod]       (sans objet : tous ; --mod : écrit directement dans le mod, une fois validé)
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

from base import DEPOT, TRAVAIL, cm
import adossement
import coeur_simple
import coffres_simples
import faces_confondues as fc
import monter
import objets
import tc_modele

MOD = DEPOT / "modules/bases/src/client/resources/assets/crac"
SORTIE = DEPOT / "maquettes/bases_v4/assets/crac"
ATELIER = TRAVAIL / "pack" / "assets" / "crac"
CREDIT = "HeraliZ, modules/bases/outils/objets_v4"
COFFRES = ("malle_chantier", "casier_metallique", "caisse_armes", "coffre_fort")
ACTUELS = {f.__name__: f for f in coffres_simples.COFFRES}


def ecrire(chemin, donnees):
    """Modèle lisible et court : une clé par ligne, un élément par ligne."""
    def j(v):
        return json.dumps(v, ensure_ascii=False, separators=(", ", ": "))
    lignes = []
    for k, v in donnees.items():
        if k == "elements" and v:
            lignes.append(f"  {j(k)}: [\n" + ",\n".join("    " + j(e) for e in v) + "\n  ]")
        else:
            lignes.append(f"  {j(k)}: {j(v)}")
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("{\n" + ",\n".join(lignes) + "\n}\n", encoding="utf-8", newline="\n")


adossement.ecrire = ecrire          # les outils du mod écrivent un nombre par ligne


def boite(cubes):
    return np.min([c.a for c in cubes], 0), np.max([c.b for c in cubes], 0)


def lire(chemin):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def limites(nom):
    """Boîte de l'objet actuel (px), d'après les modèles du mod."""
    B = MOD / "models/block"
    if nom == "caisse_metal":
        els = lire(B / "metal_crate_closed.json")["elements"]
    elif nom in ("claim_block", "coeur_clan"):
        els = lire(B / f"{nom}.json")["elements"]
    else:
        els = lire(MOD / f"models/item/{nom}.json")["elements"]
        d = (8.0, 0.0) if nom in ("malle_chantier", "caisse_armes") else (0.0, 8.0)
        els = cm.decaler_elements(els, d[0], d[1], 0.0)
    droits = [e for e in els if "rotation" not in e]
    return np.min([e["from"] for e in droits], 0), np.max([e["to"] for e in droits], 0)


def controler_encombrement(mo):
    a, b = boite(mo.m.cubes)
    la, lb = limites(mo.ob.nom)
    if mo.ob.nom == "claim_block":                       # l'armoire a le droit à toute sa boîte d'adossement
        x0, z0, x1, z1 = tc_modele.BOITE
        la, lb = np.array([x0, 0.0, z0]), np.array([x1, 32.0, z1])
    if (a < la - 1e-6).any() or (b > lb + 1e-6).any():
        raise SystemExit(f"{mo.ob.nom} sort de la boîte de l'objet actuel : {a} {b}, permis {la} {lb}")
    return a, b, la, lb


def controler_mobiles(mo):
    if mo.ob.nom in ACTUELS:
        ref = ACTUELS[mo.ob.nom]()
    elif mo.ob.nom == "caisse_metal":
        ref = coffres_simples.caisse_metal()
    else:
        return "fixe"
    A = {k: (tuple(map(float, p)), x, [tuple(map(float, t)) for t in c]) for k, (p, x, c) in ref.cles.items()}
    B = {k: (tuple(map(float, p)), x, [tuple(map(float, t)) for t in c]) for k, (p, x, c) in mo.m.cles.items()}
    par = {k: o.parent for k, o in ref.os.items()} == {k: o.parent for k, o in mo.m.os.items()}
    if A != B or not par or ref.duree != mo.m.duree:
        raise SystemExit(f"{mo.ob.nom} : pièces mobiles différentes de l'objet actuel\n{A}\n{B}")
    return ", ".join(A)


def ecrire_armoire(mo):
    tex = tc_modele.TEXTURE
    e, z = tc_modele.ECRAN, tc_modele.ECRAN["z"]
    ecran = [q for q in mo.m.cubes if q.nom == "ecran"][0]
    if tuple(ecran.a) != (e["x0"], e["y0"], z) or tuple(ecran.b[:2]) != (e["x1"], e["y1"]):
        raise SystemExit("écran de l'armoire déplacé")
    devant = [q.nom for q in mo.m.cubes if q.a[2] < z and q.a[0] < e["x1"] - 1e-6 and q.b[0] > e["x0"] + 1e-6 and q.a[1] < e["y1"] - 1e-6 and q.b[1] > e["y0"] + 1e-6]
    if devant:
        raise SystemExit(f"pièces devant l'écran de l'armoire : {devant}")
    modele = {"credit": CREDIT, "textures": {"0": tex, "particle": tex}, "elements": mo.groupes["corps"], "display": tc_modele.AFFICHAGE}
    adossement.ecrire(ATELIER / "models/block/claim_block.json", modele)
    mo.atlas.save(ATELIER / "textures/block/claim_block.png", optimize=True)
    adossement.ecrire(ATELIER / "models/block/claim_block_haut.json", {"credit": CREDIT, "textures": {"particle": tex}})
    adossement.ecrire(ATELIER / "models/item/claim_block.json", {"parent": "crac:block/claim_block"})
    adossement.armoire(modele)


def ecrire_coeur(mo):
    x0, x1, y0, y1, z = coeur_simple.PLAQUE
    p = [q for q in mo.m.cubes if q.nom == "plaque"][0]
    if abs(p.a[2] - z) > 1e-6 or p.a[0] > x0 or p.b[0] < x1 or p.a[1] > y0 or p.b[1] < y1:
        raise SystemExit("plaque des points du coeur déplacée")
    tex = "crac:block/coeur_clan"
    mo.atlas.save(ATELIER / "textures/block/coeur_clan.png", optimize=True)
    adossement.ecrire(ATELIER / "models/block/coeur_clan.json", {"credit": CREDIT, "textures": {"0": tex, "particle": tex}, "elements": mo.groupes["corps"],
                                                                 "display": coeur_simple.AFFICHAGE})


def main():
    noms = [v for v in sys.argv[1:] if not v.startswith("--")] or list(objets.OBJETS)
    sortie = MOD if "--mod" in sys.argv else SORTIE
    shutil.rmtree(TRAVAIL / "pack", ignore_errors=True)
    for d in ("models/block", "models/item", "textures/block", "blockstates"):
        (ATELIER / d).mkdir(parents=True)
    cm.ASSETS = adossement.ASSETS = ATELIER
    cm.CREDIT = CREDIT
    java = cm.JAVA_DONNEES
    cm.JAVA_DONNEES = TRAVAIL / "pack" / "CoffresDonnees.java"
    montes = {n: monter.monter(n) for n in noms}
    for n, mo in montes.items():
        a, b, la, lb = controler_encombrement(mo)
        mob = controler_mobiles(mo)
        cm.controler([mo])
        nb = sum(mo.nb_elements().values())
        faces = sum(len(e["faces"]) for els in mo.groupes.values() for e in els)
        if nb > (48 if n == "claim_block" else 60):
            raise SystemExit(f"{n} : {nb} pièces")
        print(f"[installer] {n} : {nb} pièces, {faces} faces, texture {mo.atlas.size[0]}, boîte {a.tolist()} {b.tolist()} (actuelle {la.tolist()} {lb.tolist()}), mobiles : {mob}")
    coffres = [montes[n] for n in COFFRES if n in montes]
    if coffres:
        cm.installer(coffres)
        if len(coffres) == 4 and cm.JAVA_DONNEES.read_text(encoding="utf-8") != java.read_text(encoding="utf-8"):
            raise SystemExit("CoffresDonnees.java changerait : l'encombrement ou les pièces mobiles ne sont plus ceux du jeu")
    if "caisse_metal" in montes:
        coffres_simples.installer_caisse(montes["caisse_metal"])
    if "claim_block" in montes:
        ecrire_armoire(montes["claim_block"])
    if "coeur_clan" in montes:
        ecrire_coeur(montes["coeur_clan"])

    # contrôle de tout ce qui est écrit, puis copie (les états de bloc doivent être ceux du mod : pas copiés)
    n = 0
    for f in sorted(ATELIER.rglob("*")):
        if f.is_dir():
            continue
        r = f.relative_to(ATELIER)
        if not (MOD / r).exists():
            raise SystemExit(f"{r} n'existe pas dans le mod")
        if r.parts[0] == "blockstates":
            if lire(f) != lire(MOD / r):
                raise SystemExit(f"{r} : états de bloc différents de ceux du mod")
            continue
        if f.suffix == ".json":
            els = lire(f).get("elements", [])
            for e in els:
                if min(e["from"] + e["to"]) < -16 or max(e["from"] + e["to"]) > 32 or any(p > q for p, q in zip(e["from"], e["to"])):
                    raise SystemExit(f"{r} : pièce hors des limites {e['from']} {e['to']}")
                for fd in e["faces"].values():
                    if min(fd["uv"]) < 0 or max(fd["uv"]) > 16:
                        raise SystemExit(f"{r} : texture hors limites {fd}")
            res = fc.recouvrements(els)
            if res:
                raise SystemExit(fc.texte(str(r), els, res))
        (sortie / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, sortie / r)
        n += 1
    print(f"[installer] {n} fichiers écrits dans {sortie.relative_to(DEPOT).as_posix()}")


if __name__ == "__main__":
    main()
