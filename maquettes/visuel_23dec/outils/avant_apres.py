#!/usr/bin/env python3
"""
Images avant / après de l'étude visuelle : vraie carte, vue d'un joueur debout, couleurs et lumière du jeu (rendu logiciel, hors
du jeu : ce ne sont pas des captures ; ni zombies, ni armes, ni interface).

    python maquettes/visuel_23dec/outils/avant_apres.py --regions DOSSIER/region --sortie DOSSIER [--minecraft 1.20.1.jar]
        [--images 1_feuillages,3_eau...]   images à refaire (défaut : toutes) ; « ensemble » : toutes les textures ensemble
        [--vue nom,x,z,lacet,tangage]      un autre endroit (F3), avec toutes les textures proposées
        [--capture image.jpg,x,z,lacet,tangage,heure]   contrôle : une vraie capture du jeu à côté de l'image calculée au même endroit
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from etiquettes import coller, etiquette, titre  # noqa: E402
from fabriquer import choisir  # noqa: E402
from rendu import scene as S  # noqa: E402
from rendu.ressources import Pile  # noqa: E402

LARGE, HAUT = 1280, 720                                                # taille de chaque moitié ; calcul en 1920 x 1080
NUIT = {"heure": 18000, "lisible": (False, True)}                      # un couple : valeur avant, valeur après
# nom : (x, z, lacet, tangage, titre, réglages)
VUES = {
    "foret": (560.5, 440.5, 200, -4, "Forêt", {}),
    "plage": (-1690.5, -160.5, 150, 3, "Plage et mer", {}),
    "pente": (-1699.5, -476.5, -75, 2, "Pente herbeuse", {}),
    "riviere": (-1060.5, 80.5, 40, 4, "Rivière", {}),
    "neige": (-160.5, -1660.5, 20, 0, "Île arctique", {}),
    "zone_morte": (1345.5, 1345.5, 200, 4, "Zone morte", {}),
    "desert": (1340.5, -459.5, 300, 2, "Désert", {}),
    "ville": (-1000.5, 770.5, 90, -4, "Ville : rien ne change", {}),
    "nuit_foret": (560.5, 440.5, 200, -4, "Nuit sans lune en forêt", {**NUIT, "lune": 0.0}),
    "nuit_ville": (-1000.5, 770.5, 90, -4, "Nuit de demi-lune en ville", {**NUIT, "lune": 0.5}),
    "foret_qualite": (560.5, 440.5, 200, -4, "Forêt, profil Qualité", {"detaille": True, "doux": True}),
    "lumiere_douce": (-1000.5, 770.5, 90, -4, "Réglage « lumière douce »", {"doux": (False, True)}),
}
# image : (titre, ce qu'il faut regarder, lots posés dans « après », vues)
PROPOSITIONS = {
    "1_feuillages": ("1. Feuillages", "Les trous des feuilles ne sont plus noirs, les arbres sont plus clairs et moins répétitifs.", "A", ("foret",)),
    "2_ecorces": ("2. Écorce des arbres", "Troncs et branches en écorce, au lieu de bois pelé jaune, de murets et de barrières.", "B", ("foret",)),
    "3_eau_et_sable": ("3. Eau et sable", "Eau plus claire, sans quadrillage ; sable à petites rides, sans taches.", "C,D", ("plage",)),
    "4_terre_et_litiere": ("4. Terre et litière", "Terre douce au bord de l'herbe au lieu de bandes noires ; litière brune au lieu du jaune et noir.", "E,F",
                           ("pente", "zone_morte")),
    "5_nuit": ("5. Nuit bleutée et lisible (code à changer)", "La nuit reste sombre, mais on distingue le sol, les troncs et les murs. Étoiles et lune non dessinées ici.", "",
               ("nuit_foret", "nuit_ville")),
}
ENSEMBLE = ("foret", "plage", "pente", "riviere", "neige", "zone_morte", "desert", "ville")
NOTE = " Image calculée hors du jeu sur la vraie carte, profil Performance."


def paire(o, piles, nom):
    x, z, lacet, tangage, _, reg = VUES[nom]
    ims = []
    for i, p in enumerate(piles):
        q = {k: (w[i] if isinstance(w, tuple) else w) for k, w in reg.items()}
        fin = q.get("detaille", False)
        sc = S.Scene(p, o.regions, int(x), int(z), 128, detaille=fin, mip=4 if fin else 2)
        a = S.image(sc, (x, sc.sol(x, z) + 1.62, z), lacet, tangage, 1920, 1080, vue=8 if fin else 6, doux=q.get("doux", False),
                    heure=S.Heure(q.get("heure", 6000), 0.0, q.get("lune", 1.0), q.get("lisible", False)))
        ims.append(S.en_image(a).resize((LARGE, HAUT), Image.LANCZOS))
        print("[visuel] %-14s %s clarté moyenne %.4f" % (nom, ("avant", "après")[i], a.mean()), flush=True)
    return coller([[etiquette(ims[0], "AVANT"), etiquette(ims[1], "APRÈS")]])


def main():
    ap = argparse.ArgumentParser(description="Images avant / après, hors du jeu")
    ap.add_argument("--regions", type=Path, required=True)
    ap.add_argument("--minecraft", type=Path)
    ap.add_argument("--sortie", type=Path, required=True)
    ap.add_argument("--images", default="")
    ap.add_argument("--vue", action="append", default=[])
    ap.add_argument("--capture", default="")
    o = ap.parse_args()
    o.sortie.mkdir(parents=True, exist_ok=True)
    pile = lambda lots: Pile(o.minecraft, [ICI.parent / "textures_proposees" / n / "assets" for n in choisir(lots)] if lots else ())  # noqa: E731
    ecrire = lambda im, nom: im.save(o.sortie / (nom + ".jpg"), quality=88, optimize=True, subsampling=0)  # noqa: E731
    veut = lambda nom: not (o.vue or o.capture) and (not o.images or any(q in nom for q in o.images.split(",")))  # noqa: E731
    avant, tout = pile(""), "A,B,C,D,E,F"
    for nom, (t, texte, lots, vues) in PROPOSITIONS.items():
        if veut(nom):
            lignes = [[paire(o, (avant, pile(lots)), v)] for v in vues]
            ecrire(coller([[titre(lignes[0][0].width, t, texte + NOTE, 122)], [coller(lignes, 8)]], 0), nom)
    if veut("ensemble"):
        cases = []
        for v in ENSEMBLE:
            im = paire(o, (avant, pile(tout)), v)
            cases.append(coller([[titre(LARGE, VUES[v][4], hauteur=46)], [im.resize((LARGE, round(im.height * LARGE / im.width)), Image.LANCZOS)]], 0))
        ecrire(coller([cases[i:i + 2] for i in range(0, len(cases), 2)], 14), "0_ensemble")
    if o.capture:
        f, *n = o.capture.rsplit(",", 5)
        x, z, lacet, tangage, heure = map(float, n)
        ims = [Image.open(f).convert("RGB").resize((960, 540), Image.LANCZOS)]
        for q in (avant, pile(tout)):
            sc = S.Scene(q, o.regions, int(x), int(z), 128)
            a = S.image(sc, (x, sc.sol(x, z) + 1.62, z), lacet, tangage, 1920, 1080, vue=6, heure=S.Heure(heure))
            ims.append(S.en_image(a).resize((960, 540), Image.LANCZOS))
        im = coller([[etiquette(i, t, 22) for i, t in zip(ims, ("VRAIE CAPTURE DU JEU", "IMAGE CALCULÉE, AUJOURD'HUI", "IMAGE CALCULÉE, AVEC 1 À 4"))]])
        ecrire(coller([[titre(im.width, "Les images calculées ressemblent-elles au vrai jeu ?", "Même endroit de la carte (%d, %d), profil Performance. "
                             "À gauche, une vraie capture ; au milieu et à droite, nos images calculées." % (x, z), 122)], [im]], 0), "0_vraie_capture_et_calcul")
    for q in o.vue:
        nom, *r = q.split(",")
        VUES[nom] = (*map(float, r[:4]), nom, {})
        ecrire(paire(o, (avant, pile(tout)), nom), nom)


if __name__ == "__main__":
    main()
