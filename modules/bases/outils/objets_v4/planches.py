#!/usr/bin/env python3
"""Planches avant / après (planches/<objet>.png du dossier de travail) et toute la gamme (planches/gamme.png), 1600 px de large.

    python planches.py [objet...] [--gamme]
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from base import TRAVAIL, cm
import monter
import objets
import vues

NOMS = {"malle_chantier": ("Malle de chantier", "peu_commune"), "coeur_clan": ("Cœur de clan", None), "claim_block": ("Armoire à outils", None),
        "casier_metallique": ("Casier métallique", "rare"), "caisse_armes": ("Caisse d'armes", "epique"), "coffre_fort": ("Coffre-fort", "legendaire"),
        "caisse_metal": ("Caisse en métal", "commune")}
FOND = (20, 22, 25)
ROUGE, VERT = (236, 150, 120), (130, 220, 140)


def points_de_vue(nom):
    """(titre, œil, cible, champ, ouverture, lumière)."""
    if nom == "coeur_clan":
        return [("trois quarts", (-12, 21, -19), (8, 5.6, 8), 34, 0, 1), ("d'en face", (8, 15, -23), (8, 5.8, 8), 34, 0, 1), ("la nuit", (26, 19, -18), (8, 5.8, 8), 36, 0, 0.16)]
    if nom == "claim_block":
        return [("côté hache", (-13, 27, -34), (8, 15.2, 8), 48, 0, 1), ("côté batterie", (29, 27, -34), (8, 15.2, 8), 48, 0, 1), ("la nuit", (4, 25, -34), (8, 15.8, 8), 44, 0, 0.16)]
    if nom == "caisse_metal":
        return [("fermée", (-12, 19, -20), (8, 3.6, 8), 36, 0, 1), ("ouverte", (-7, 25, -22), (8, 5.5, 8), 40, 1, 1), ("de face", (8, 11, -23), (8, 4.6, 8), 34, 0, 1)]
    if nom in ("malle_chantier", "caisse_armes"):
        return [("fermé", (-11, 25, -31), (15.5, 5.2, 8), 42, 0, 1), ("ouvert", (1, 36, -31), (16, 9.5, 9), 46, 1, 1), ("de face", (16, 13, -33), (16, 6.3, 8), 38, 0, 1)]
    return [("fermé", (-19, 27, -31), (8, 15.2, 8), 48, 0, 1), ("ouvert", (-2, 27, -36), (4.5, 15.2, 4), 50, 1, 1), ("de face", (8, 21, -38), (8, 15.8, 8), 44, 0, 1)]


def decor(palier="stone", sol="wood"):
    return vues.decor(-96, 144, -96, 16, mur_z=15.75, palier=palier, sol=sol, haut=64)


def avant_apres(nom, monte=None):
    ob = objets.faire(nom)
    mo = monte or monter.ObjetMonte(ob)
    ac = vues.Actuel(ob)
    W, H = 796, 540
    pv = points_de_vue(nom)
    im = Image.new("RGB", (1600, 84 + len(pv) * (H + 8)), FOND)
    d = ImageDraw.Draw(im)
    titre, rar = NOMS[nom]
    d.text((22, 10), titre, font=cm.police(32), fill=(238, 238, 238))
    if rar:
        nom_r, rgb = cm.RARETES[rar]
        d.text((22 + d.textlength(titre, font=cm.police(32)) + 18, 19), nom_r, font=cm.police(22, True), fill=rgb)
    d.text((22, 52), "AVANT", font=cm.police(22), fill=ROUGE)
    d.text((826, 52), "APRÈS", font=cm.police(22), fill=VERT)
    fond = decor()
    for j, (vn, oeil, cible, champ, ouv, lum) in enumerate(pv):
        for i, cf in enumerate((ac, mo)):
            ciel = ((150, 176, 205), (186, 203, 220))
            r = vues.photo(fond + vues.quads_objet(cf, ouv), oeil, cible, (W, H), champ, 2, fond=ciel, lumiere=lum)
            im.paste(r, (i * 804, 84 + j * (H + 8)))
        d.text((14, 84 + j * (H + 8) + 8), vn, font=cm.police(18, True), fill=(235, 235, 235))
    (TRAVAIL / "planches").mkdir(exist_ok=True)
    im.save(TRAVAIL / "planches" / f"{nom}.png", optimize=True)
    print("planches", nom, im.size, flush=True)
    return mo


ORDRE = ["caisse_metal", "malle_chantier", "casier_metallique", "caisse_armes", "coffre_fort", "coeur_clan", "claim_block"]


def gamme(montes=None):
    """Toute la gamme contre un mur, avant puis après, de la moins rare (à gauche) à la plus rare."""
    montes = montes or {}
    larg = {"malle_chantier": 32, "caisse_armes": 32}
    x, places = 0.0, {}
    for n in reversed(ORDRE):                                  # vu de face, l'est (x grand) est à gauche
        places[n] = x
        x += larg.get(n, 16) + 9
    xfin = x - 9
    W, H = 1600, 560
    im = Image.new("RGB", (W, 2 * (H + 44) + 34), FOND)
    d = ImageDraw.Draw(im)
    fond = vues.decor(-96, 288, -96, 16, mur_z=15.75, palier="stone", sol="wood", haut=80)
    oeil, cible, champ = (xfin / 2, 44, -112), (xfin / 2, 12.5, 8), 38
    for j, (titre, coul) in enumerate((("AVANT", ROUGE), ("APRÈS", VERT))):
        qs = list(fond)
        for n in ORDRE:
            ob = objets.faire(n)
            cf = vues.Actuel(ob) if j == 0 else montes.get(n) or monter.ObjetMonte(ob)
            if j:
                montes[n] = cf
            qs += vues.quads_objet(cf, 0.0, (places[n], 0, 0))
        r = vues.photo(qs, oeil, cible, (W, H), champ, 2)
        y = j * (H + 44)
        d.text((22, y + 6), titre, font=cm.police(26), fill=coul)
        im.paste(r, (0, y + 40))
    foc = (H / 2) / np.tan(np.radians(champ) / 2)
    for n in ORDRE:
        nom, rar = NOMS[n]
        xm = places[n] + larg.get(n, 16) / 2
        px = W / 2 - foc * (xm - oeil[0]) / (8 - oeil[2])
        rgb = cm.RARETES[rar][1] if rar else (120, 215, 235)
        tw = d.textlength(nom, font=cm.police(19))
        d.text((px - tw / 2, 2 * (H + 44) + 2), nom, font=cm.police(19), fill=rgb)
    im.save(TRAVAIL / "planches" / "gamme.png", optimize=True)
    print("planches gamme", im.size, flush=True)


if __name__ == "__main__":
    a = [v for v in sys.argv[1:] if not v.startswith("--")]
    if a or "--gamme" not in sys.argv:
        for n in a or ORDRE:
            avant_apres(n)
    if "--gamme" in sys.argv:
        gamme()
