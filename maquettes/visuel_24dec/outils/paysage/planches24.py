#!/usr/bin/env python3
"""
Planches avant / après du paysage (24/12) : vraie carte, hors du jeu, en français simple.

    python maquettes/visuel_24dec/outils/paysage/planches24.py --planche ciel_midi,ciel_soir... [--sortie DOSSIER]
Besoin : numpy, scipy, numba, Pillow, une copie de la carte et le jar de Minecraft (variable HZ_ESSAI, voir vues24.chemins).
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
import vues24 as V  # noqa: E402
from etiquettes import coller, etiquette, titre  # noqa: E402

NOTE = "Image calculée hors du jeu sur la vraie carte, réglage Performance (celui de tout le monde)."
OUEST = {"riviere_ouest": (-1060.5, 80.5, 75, -6), "ville_ouest": (-1000.5, 770.5, 90, -4)}
# planche : (titre, sous-titre, lots posés dans « après », lignes [(titre, vue, moment, réglages)], lumière et ciel neufs ?)
PLANCHES = {
    "1_ciel_et_lumiere_midi": ("1. Ciel et lumière, à midi", "Un vrai ciel profond avec des nuages, soleil un peu chaud, ombres un peu bleutées. " + NOTE, (),
                               [("Plage", "plage", "midi", {}), ("Rivière", "riviere", "midi", {}), ("Ville", "ville", "midi", {}), ("Pente", "pente", "midi", {})]),
    "2_matin_soir_pluie": ("2. Ciel et lumière : matin, soir, couchant, pluie", "Matin et soir dorés, couchers de soleil riches, pluie bleu ardoise au lieu du gris. " + NOTE, (),
                           [("Matin, plage", "plage", "matin", {}), ("Soir, ville", "ville_ouest", "x", {"tick": 12200}), ("Couchant, rivière", "riviere_ouest", "x", {"tick": 12600}),
                            ("Pluie, rivière", "riviere", "pluie", {})]),
}


def paire(piles, zones, nuages, vue, moment, reglages, L=1200, large=796, seulement=None):
    R, _, cache = V.chemins()
    x, z, lacet, tangage = {**V.VUES, **OUEST}[vue]
    ims, mes = [], []
    for i, p in enumerate(piles):
        sc = V.SceneRapide(p, R, int(x), int(z), cache=cache)
        n = zones.niveau(x, z)
        e = A.Etat(neuf=bool(i), zone=n, **reglages) if moment == "x" else V.etat(sc, x, z, zones, moment, bool(i), **reglages)
        a = A.image(sc, (x, sc.sol(x, z) + 1.62, z), lacet, tangage, e, L=L, H=L * 9 // 16, tex_nuages=nuages)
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
    for nom, (t, sous, lots, lignes) in PLANCHES.items():
        if o.planche and not any(q in nom for q in o.planche.split(",")):
            continue
        piles, blocs = (V.pile(MC), V.pile(MC, lots)), []
        for lt, vue, moment, reg in lignes:
            ims, m = paire(piles, zones, nuages, vue, moment, reg)
            print("%-26s %-22s clarté %.3f -> %.3f (%+.0f %%)  saturation %.3f -> %.3f (%+.0f %%)" % (nom, lt, m[0][0], m[1][0], 100 * (m[1][0] / m[0][0] - 1),
                                                                                                m[0][1], m[1][1], 100 * (m[1][1] / m[0][1] - 1)), flush=True)
            blocs.append([coller([[titre(1600, lt, hauteur=34)], [coller([ims])]], 0)])
        ecrire(coller([[titre(1600, t, sous, 76)], *blocs], 4), o.sortie / (nom + ".jpg"))


if __name__ == "__main__":
    main()
