"""Planches « anciens bâtiments recolorés » contre « bâtiments fabriqués d'aujourd'hui », pour un lieu d'essai (28/12).

    python anciennes/planche_essai.py [clairval] [valdoree]

Pour chaque lieu : la vue de dessus, deux rues et deux entrées, la même vue dans les deux versions, côte à côte.
Les images brutes sont faites par anciennes/essai_ville.py (dessiner et plan du lieu d'abord) et gardées dans
cache/essai_anciens/images/ : effacer ce dossier pour les refaire. Planches : maquettes/batiments_anciens_28dec/.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE)]
import apercu as AP  # noqa: E402

BRUT = ILE / "cache" / "essai_anciens" / "images"
SORTIE = ILE.parent.parent / "maquettes" / "batiments_anciens_28dec"
MODES = (("anciens", "Avec les anciens bâtiments, recolorés"), ("fabriques", "Aujourd'hui : les bâtiments fabriqués"))
# carte : fenêtre vue de dessus ; vue : centre et rayon de la scène ; yeux : deux rues puis deux entrées (x, hauteur, z, lacet, tangage)
LIEUX = {
    "clairval": dict(nom="Clairval (ville moyenne)", carte=(-60, 270, 340, 660), vue=(215, 350, 110),
                     yeux=(("Grand-rue", "200,+1.7,412,75,-2"), ("Rue des écoles", "177,+1.7,280,5,-2"),
                           ("Entrée d'un bâtiment public", "231.5,+1.7,414.5,180,-8"), ("Entrée d'une maison", "252.5,+1.7,332.5,180,-4"))),
    "valdoree": dict(nom="Valdorée (hameau)", carte=(-275, 455, -110, 600), vue=(-190, 525, 80),
                     yeux=(("Rue du hameau, côté est", "-155.2,+1.7,521.2,80,0"), ("Rue du hameau, côté sud-ouest", "-213,+1.7,566,225,-2"),
                           ("Entrée d'une maison, au nord", "-182.5,+1.7,490.5,180,-4"), ("Entrée d'une maison, au sud", "-191.5,+1.7,548.5,180,-4"))),
}


def brut(lieu, mode, quoi):
    """Image brute d'un lieu (carte ou vues), faite une fois."""
    f = BRUT / ("%s_%s_%s.jpg" % (lieu, quoi, mode))
    if not f.exists():
        BRUT.mkdir(parents=True, exist_ok=True)
        d = LIEUX[lieu]
        if quoi == "carte":
            a = ["carte", *map(str, d["carte"]), str(f)]
        else:
            a = ["vue", *map(str, d["vue"]), str(f), "--oeil", ";".join(o for _, o in d["yeux"])]
        subprocess.run([sys.executable, str(ICI / "essai_ville.py"), lieu, mode, *a], cwd=ILE, check=True, stdout=subprocess.DEVNULL)
    return Image.open(f).convert("RGB")


def dessus(lieu, numero):
    d = LIEUX[lieu]
    ims = [brut(lieu, m, "carte") for m, _ in MODES]
    h = 1150
    ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
    L = sum(i.width for i in ims) + 12
    im = Image.new("RGB", (L, h + 96), (24, 24, 26))
    g = ImageDraw.Draw(im)
    g.text((12, 8), "%s, vue de dessus : les mêmes rues et les mêmes parcelles, seuls les bâtiments changent" % d["nom"], fill=(255, 255, 255), font=AP.police(28))
    x = 0
    for i, (_, t) in zip(ims, MODES):
        im.paste(i, (x, 96))
        g.text((x + 12, 56), t, fill=(240, 220, 150), font=AP.police(24))
        x += i.width + 12
    f = SORTIE / ("%d_%s_vue_de_dessus.jpg" % (numero, lieu))
    im.save(f, quality=88)
    print(f, im.size)


def rues(lieu, numero):
    d = LIEUX[lieu]
    ims = [brut(lieu, m, "vues") for m, _ in MODES]
    w, h = ims[0].width // 2, ims[0].height // 2
    im = Image.new("RGB", (2 * w + 12, 96 + 4 * (h + 34)), (24, 24, 26))
    g = ImageDraw.Draw(im)
    g.text((12, 8), "%s à hauteur de joueur : deux rues et deux entrées, la même vue dans les deux versions" % d["nom"], fill=(255, 255, 255), font=AP.police(28))
    for c, (_, t) in enumerate(MODES):
        g.text((c * (w + 12) + 12, 56), t, fill=(240, 220, 150), font=AP.police(24))
    for k, (titre, _) in enumerate(d["yeux"]):
        y = 96 + k * (h + 34)
        for c, i in enumerate(ims):
            im.paste(i.crop(((k % 2) * w, (k // 2) * h, (k % 2 + 1) * w, (k // 2 + 1) * h)), (c * (w + 12), y))
        g.text((12, y + h + 5), "%d. %s" % (k + 1, titre), fill=(235, 235, 235), font=AP.police(19, False))
    f = SORTIE / ("%d_%s_rues_et_entrees.jpg" % (numero, lieu))
    im.save(f, quality=88)
    print(f, im.size)


if __name__ == "__main__":
    SORTIE.mkdir(parents=True, exist_ok=True)
    for n, lieu in enumerate(sys.argv[1:] or list(LIEUX)):
        dessus(lieu, 2 + 2 * n)
        rues(lieu, 3 + 2 * n)
