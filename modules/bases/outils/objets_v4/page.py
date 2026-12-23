#!/usr/bin/env python3
"""Images de la page de validation : page/<objet>_avant.jpg, _apres.jpg (même caméra, trois quarts, fermé) et _ouvert_apres.jpg,
1280 x 720, sans texte.

    python page.py [objet...]
"""
import sys

from base import TRAVAIL
import monter
import objets
import planches
import vues

SERRE = {"coeur_clan": 1.08, "claim_block": 0.92, "casier_metallique": 0.92, "coffre_fort": 0.92}      # cadrage plus serré que les planches


def main():
    noms = sys.argv[1:] or planches.ORDRE
    D = TRAVAIL / "page"
    D.mkdir(exist_ok=True)
    fond = planches.decor()
    for n in noms:
        ob = objets.faire(n)
        mo, ac = monter.ObjetMonte(ob), vues.Actuel(ob)
        pv = planches.points_de_vue(n)
        _, oeil, cible, champ, _, _ = pv[0]
        for suf, cf, t in (("avant", ac, 0.0), ("apres", mo, 0.0)):
            vues.photo(fond + vues.quads_objet(cf, t), oeil, cible, (1280, 720), champ * SERRE.get(n, 0.80), 2).save(D / f"{n}_{suf}.jpg", quality=92)
        if ob.m.cles:
            _, oeil, cible, champ, _, _ = pv[1]
            vues.photo(fond + vues.quads_objet(mo, 1.0), oeil, cible, (1280, 720), champ * SERRE.get(n, 0.80) * 1.24, 2).save(D / f"{n}_ouvert_apres.jpg", quality=92)
        print("page", n, flush=True)


if __name__ == "__main__":
    main()
