#!/usr/bin/env python3
"""Soins, grenades et bouclier tenus en main (24/12) : refait le modèle, l'image et l'icône de chaque objet, puis les pose dans le module.

    python modules/armes/outils/objets_main/fabriquer.py                       tout
    python modules/armes/outils/objets_main/fabriquer.py bandage m67           seulement ceux-là
    python modules/armes/outils/objets_main/fabriquer.py --vers DOSSIER ...    ailleurs que dans le module, pour comparer

Il faut numpy, Pillow et moderngl (ombre de contact et icônes, dessinées sans écran). Os, pivots et animations ne changent jamais : le
modèle en place donne le squelette. Signe des premiers secours : croix blanche sur rouge ou vert, jamais une croix rouge sur fond blanc
(emblème protégé). Emballages et marques inventés."""
import argparse
import json
from pathlib import Path

from atelier import M, vue_commune
import bouclier
import grenades
import soins_1
import soins_2
import soins_3
from icones import icone

ASSETS = M.DEPOT / "modules/armes/src/client/resources/assets"
OBJETS = {**{n: ("heralisz_heal", "consumable", getattr(m, n)) for m, l in ((soins_1, "bandage attelle attelle_bandage ai2 carfak blood_pack"), (soins_2, "ibuprofen amoxycillin vaseline goldenstar condensed_milk"),
                                                                            (soins_3, "cms surv12")) for n in l.split()},
          **{n: ("heralisz_grenade", "throwable", getattr(grenades, n)) for n in "m67 rgn flash_grenade smoke_grenade molotov".split()},
          "flash_shield": ("heralisz_tactical", "shield", bouclier.flash_shield)}


def poser(p, b):
    """Écrit en gardant les fins de ligne du fichier remplacé."""
    if isinstance(b, str):
        b = b.encode("utf-8")
        if p.exists() and b"\r\n" in p.read_bytes(): b = b.replace(b"\n", b"\r\n")
    p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("objets", nargs="*", default=[]); ap.add_argument("--vers", type=Path, default=ASSETS)
    a = ap.parse_args(); v = vue_commune()
    for n in a.objets or OBJETS:
        mod, d, f = OBJETS[n]; aff = json.loads((ASSETS / mod / f"display/{d}/{n}.json").read_text(encoding="utf-8"))
        o, r = f(); o.groupes = r.get("groupes", []); o.peindre()
        ou = lambda cle, dossier, fin: a.vers / mod / dossier / (aff[cle].split(":")[1] + fin)
        geo, tex, ico = ou("model", "geo_models", ".json"), ou("texture", "textures", ".png"), ou("slot_texture", "textures", ".png")
        for p in (geo, tex, ico): p.parent.mkdir(parents=True, exist_ok=True)
        if a.vers != ASSETS and not geo.exists(): poser(geo, (ASSETS / geo.relative_to(a.vers)).read_bytes())      # pour les fins de ligne
        o.ecrire(tex.with_suffix(".tmp"), tex, "geometry.heralisz_heal.attelle_bandage" if n == "attelle_bandage" else None)
        t = tex.with_suffix(".tmp"); poser(geo, t.read_text(encoding="utf-8")); t.unlink()
        icone(v, n, geo, tex).save(ico, optimize=True)
        print(n, ":", o.compte(), "faces, image", o.taille[0], "x", o.taille[1], flush=True)


if __name__ == "__main__":
    main()
