#!/usr/bin/env python3
"""
Planches avant / après du paysage (24/12) : vraie carte, hors du jeu, en français simple.

    python maquettes/visuel_24dec/outils/paysage/planches24.py --planche ciel_midi,ciel_soir... [--sortie DOSSIER]
Besoin : numpy, scipy, numba, Pillow, une copie de la carte et le jar de Minecraft (variables HZ_CARTE, HZ_MINECRAFT et HZ_CACHE, voir vues24.chemins).
"""
import argparse
import sys
from pathlib import Path

import numba
import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import ambiance24 as A  # noqa: E402
import verdure24  # noqa: E402
import vues24 as V  # noqa: E402
from etiquettes import coller, etiquette, titre  # noqa: E402

NOTE = "Calculé hors du jeu, vraie carte, réglage Performance."
OUEST = {"riviere_ouest": (-1060.5, 80.5, 75, -6), "ville_ouest": (-1000.5, 770.5, 90, -4), "foret_est": (560.5, 440.5, 290, -2), "neige_ouest": (-160.5, -1660.5, 60, 2)}
VEGETATION = ("paysage_teintes", "paysage_feuillages", "paysage_herbes", "paysage_sols")
BRANCHES = VEGETATION + ("paysage_troncs", "paysage_branches")
# planche : (titre, sous-titre, lots posés dans « après », lignes [(titre, vue, moment, réglages)], lots déjà posés dans « avant ») ; sans le
# dernier, « avant » est le jeu d'origine (ancien ciel, anciennes images)
PLANCHES = {
    "1_ciel_et_lumiere_midi": ("1. Ciel et lumière, à midi", "Un vrai ciel profond avec des nuages, soleil un peu chaud, ombres un peu bleutées. " + NOTE, (),
                               [("Plage", "plage", "midi", {}), ("Rivière", "riviere", "midi", {}), ("Ville", "ville", "midi", {}), ("Pente", "pente", "midi", {})]),
    "2_matin_soir_pluie": ("2. Ciel et lumière : matin, soir, couchant, pluie", "Matin et soir dorés, couchers de soleil riches, pluie bleu ardoise au lieu du gris. " + NOTE, (),
                           [("Matin, plage", "plage", "matin", {}), ("Soir, ville", "ville_ouest", "x", {"tick": 12200}), ("Couchant, rivière", "riviere_ouest", "x", {"tick": 12600}),
                            ("Pluie, rivière", "riviere", "pluie", {})]),
    "3_foret_et_herbe": ("3. Forêt, herbe et pentes", "Mêmes arbres, en plus vivant : plus de noir, herbe plus fine, un peu dorée, quelques fleurs. " + NOTE, VEGETATION,
                         [("Forêt, midi", "foret", "midi", {}), ("Forêt, brume du matin", "foret_est", "x", {"tick": 1000, "brume": 0.8}), ("Pente", "pente", "midi", {}),
                          ("Rivière", "riviere", "midi", {})]),
    "4_rochers_neige_mer": ("4. Rochers, neige et mer", "Pierre plus chaude avec ses couches, neige bleutée avec des reliefs, eau moins violette. " + NOTE, VEGETATION,
                            [("Arche de pierre", "rocher", "midi", {}), ("Île arctique, midi", "neige", "midi", {}), ("Île arctique, soir", "neige_ouest", "x", {"tick": 12000, "froid": 1.0}),
                             ("Côte", "ruisseau", "midi", {})]),
    "5_troncs_et_branches": ("5. Troncs et vraies branches", "Les portillons en « H », les planches et les tranches de pierre deviennent des rameaux et de l'écorce. " + NOTE, BRANCHES,
                             [("Dans la forêt", "rameaux4", "midi", {}), ("Sous les arbres", "houppier", "midi", {}), ("Pied des arbres", "rameaux3", "midi", {}),
                              ("Arbres morts, zone morte", "zone_morte", "midi", {})], VEGETATION),
    "6_vraies_feuilles": ("6. Vraies feuilles", "Plus de cubes : des rameaux ajourés. On voit le ciel, les troncs et les branches à travers. " + NOTE, BRANCHES,
                          [("Dans la forêt", "rameaux2", "midi", {}), ("Sous les arbres", "houppier", "midi", {}), ("Lisière, de loin", "lisiere2", "midi", {}),
                           ("Buissons, de près", "buisson", "midi", {})], BRANCHES),
}


def paire(piles, zones, nuages, vue, moment, reglages, L=1200, large=796, verts=None, deja=False, branches=False, touffes=False):
    R, _, cache = V.chemins()
    x, z, lacet, tangage = {**V.VUES, **OUEST}[vue]
    ims, mes = [], []
    for i, p in enumerate(piles):
        sc = V.SceneRapide(p, R, int(x), int(z), cache=cache, branches=branches and (bool(i) or touffes))
        neuf = bool(i) or deja
        n = zones.niveau(x, z)
        e = A.Etat(neuf=neuf, zone=n, **reglages) if moment == "x" else V.etat(sc, x, z, zones, moment, neuf, **reglages)
        cam = (x, sc.sol(x, z) + 1.62, z)
        if touffes and i:
            import touffes24
            st = touffes24.SceneTouffes(sc)
            a = st.image(cam, lacet, tangage, e, L=L, H=L * 9 // 16, tex_nuages=nuages, verdure=verts)
            print("couches de feuilles par point de l'écran : %.2f en moyenne, %d au plus" % (st.couches.mean(), st.couches.max()))
        else:
            a = A.image(sc, cam, lacet, tangage, e, L=L, H=L * 9 // 16, tex_nuages=nuages, verdure=verts if neuf else None)
        mes.append(A.mesures(a))
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((large, large * 9 // 16), Image.LANCZOS)
        ims.append(etiquette(im, ("AVANT", "APRÈS")[i], 18))
    return ims, mes


def ecrire(im, f, limite=690_000):
    q = 90
    while True:
        im.save(f, quality=q, optimize=True, progressive=True)
        if f.stat().st_size <= limite or q <= 60:
            break
        q -= 4
    print("[planche] %s %s %d Ko (qualité %d)" % (f.name, im.size, f.stat().st_size // 1024, q), flush=True)


def main():
    ap = argparse.ArgumentParser(description="Planches avant / après du paysage")
    ap.add_argument("--planche", default="")
    ap.add_argument("--sortie", type=Path, default=ICI.parents[1] / "planches")
    o = ap.parse_args()
    numba.set_num_threads(2)
    o.sortie.mkdir(parents=True, exist_ok=True)
    R, MC, _ = V.chemins()
    zones, nuages = A.Zones(R.replace("region", "data/heraliz_zones.json")), V.nuages_defaut()
    for nom, (t, sous, lots, lignes, *deja) in PLANCHES.items():
        if o.planche and not any(q in nom for q in o.planche.split(",")):
            continue
        piles, blocs = (V.pile(MC, deja[0] if deja else ()), V.pile(MC, lots)), []
        for lt, vue, moment, reg in lignes:
            ims, m = paire(piles, zones, nuages, vue, moment, reg, verts=verdure24.tables() if lots else None, deja=bool(deja), branches="paysage_branches" in lots, touffes=nom[:2] == "6_")
            print("%-26s %-22s clarté %.3f -> %.3f (%+.0f %%)  saturation %.3f -> %.3f (%+.0f %%)" % (nom, lt, m[0][0], m[1][0], 100 * (m[1][0] / m[0][0] - 1),
                                                                                                m[0][1], m[1][1], 100 * (m[1][1] / m[0][1] - 1)), flush=True)
            blocs.append([coller([[titre(1600, lt, hauteur=44)], [coller([ims])]], 0)])
        ecrire(coller([[titre(1600, t, sous, 76)], *blocs], 4), o.sortie / (nom + ".jpg"))


if __name__ == "__main__":
    main()
