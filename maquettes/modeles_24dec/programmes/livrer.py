#!/usr/bin/env python3
"""Écrit les fichiers proposés (maquettes/modeles_24dec/assets/<modid>/...) et les planches avant / après.   python3 livrer.py <objet> [...]"""
import json
import shutil
import sys

from voir import *  # noqa: F401,F403
from base import DEPOT
import catalogue
import ecrire_geo
import monter

SORTIE = DEPOT / "maquettes/modeles_24dec"
ASSETS = SORTIE / "assets"
FOND = (20, 22, 25)
ROUGE, VERT = (236, 150, 120), (130, 220, 140)
CREDIT = "HeraliZ, atelier des modèles du 24/12"


def actuel(espace, chemin):
    mod = {"heraliz_quetes": "pnj", "crac": "bases", "heraliz_loot": "loot", "airstrike": "monde", "heraliz_extraction": "monde", "heraliz_usure": "monde", "heralisz_clans": "clans",
           "heraliz_evenements": "evenements"}[espace]
    return DEPOT / "modules" / mod / "src/client/resources/assets" / espace / chemin


def ecrire_image(im, espace, chemin):
    f = ASSETS / espace / chemin
    f.parent.mkdir(parents=True, exist_ok=True)
    if (np.asarray(im)[..., 3] == 255).all():
        im = im.convert("RGB")
    im.save(f, optimize=True)
    return f


def modele_bloc(mm, espace, nom, tex, etat=None, garder=("display", "ambientocclusion", "gui_light")):
    """Modèle de bloc : mêmes clés d'affichage qu'aujourd'hui, nouvelles pièces."""
    f = actuel(espace, f"models/block/{nom}.json")
    vieux = json.loads(f.read_text(encoding="utf-8-sig"))
    d = {"credit": CREDIT}
    if monter.a_trous(mm.ob):
        d["render_type"] = "minecraft:cutout_mipped"
    d["textures"] = {"0": tex, "particle": tex}
    els = mm.elements(etat)
    n, faces = monter.controler(els, nom)
    if n:
        raise SystemExit(f"{nom} : {n} faces confondues")
    d["elements"] = els
    for k in garder:
        if k in vieux:
            d[k] = vieux[k]
    monter.ecrire_json(ASSETS / espace / f"models/block/{nom}.json", d)
    av = sum(len(e["faces"]) for e in vieux.get("elements", []))
    print(f"[livrer] {espace}:{nom} : {av} faces avant, {faces} après, densité {mm.D}, texture {mm.image.size[0]}")
    return d


def planche_ab(fichier, titre, sous, rangs, taille=(790, 520)):
    """rangs : [(légende, avant, après)] : images ; deux colonnes AVANT / APRÈS, 1600 px de large."""
    W, H = taille
    im = Image.new("RGB", (1600, 92 + len(rangs) * (H + 10)), FOND)
    d = ImageDraw.Draw(im)
    d.text((22, 12), titre, font=police(32), fill=(238, 238, 238))
    x = 22 + d.textlength(titre, font=police(32)) + 18
    d.text((x, 23), sous, font=police(20, True), fill=(165, 170, 176))
    d.text((22, 56), "AVANT", font=police(22), fill=ROUGE)
    d.text((826, 56), "APRÈS", font=police(22), fill=VERT)
    for j, (leg, a, b) in enumerate(rangs):
        y = 92 + j * (H + 10)
        im.paste(a, (4, y))
        im.paste(b, (806, y))
        if leg:
            d.text((18, y + 8), leg, font=police(18, True), fill=(245, 245, 245), stroke_width=2, stroke_fill=(20, 20, 20))
    f = SORTIE / "planches" / fichier
    f.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(f, quality=90)
    print("[planche]", f, im.size)
    return im


def livrer_recycleur(nom):
    ob = catalogue.faire(nom)
    mm = monter.Monte(ob)
    tex = f"heraliz_quetes:block/{nom}"
    ecrire_image(mm.image, "heraliz_quetes", f"textures/block/{nom}.png")
    etats = [(nom, "arret")] + ([("recycleur_carte_marche", "marche")] if nom.endswith("carte") else [])
    for n, e in etats:
        modele_bloc(mm, "heraliz_quetes", n, tex, e)
    P = Lecteur([ASSETS])
    fond = decor(-96, 128, -96, 128, teinte=HERBE)
    T = (790, 520)
    n2 = etats[-1][0]
    av, ap, avm, apm = L.modele(f"heraliz_quetes:block/{nom}"), P.modele(f"heraliz_quetes:block/{nom}"), L.modele(f"heraliz_quetes:block/{n2}"), P.modele(f"heraliz_quetes:block/{n2}")
    V = [("côté pupitre", (-14, 34, -44), (16.5, 11.5, 7), 33, av, ap), ("de face, " + ("en marche" if nom.endswith("carte") else "à deux blocs"), (16, 22, -46), (16, 12.5, 7), 31, avm, apm),
         ("la trémie, vue du dessus", (12, 42, -18), (14, 16, 8), 52, av, ap), ("de dos", (50, 34, 52), (16, 11, 8), 32, av, ap)]
    planche_ab(f"{nom}.jpg", "Recycleur de la carte" if nom.endswith("carte") else "Recycleur du spawn", f"{len(av)} faces avant, {len(ap)} après",
               [(l, vue([fond, a], o, c, T, ch, 3), vue([fond, b], o, c, T, ch, 3)) for l, o, c, ch, a, b in V], T)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        f = {"recycleur": livrer_recycleur, "recycleur_carte": livrer_recycleur}.get(n)
        if f is None:
            import livrer_decors
            if n in livrer_decors.OBJETS:
                livrer_decors.OBJETS[n]()
                continue
            import livrer_suite
            livrer_suite.livrer(n)
        else:
            f(n)
