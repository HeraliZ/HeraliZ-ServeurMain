#!/usr/bin/env python3
"""
Lecteurs de carte du bunker (24/12) : boîtier d'acier aux arêtes éclairées, plaque à la couleur du niveau avec un pictogramme (la carte et
trois flèches vers la fente), numéro de niveau plus grand, bandes de danger nettes. L'écran change de fond selon l'état : accordé en vert plein,
refusé en rouge plein, lecture en ambre, pour se lire de loin. La lumière propre de l'écran et des voyants, déjà dans le modèle, ne change pas.

Mêmes noms, mêmes tailles d'image et même nombre de faces qu'avant. Écrit textures/block/keycard/*.png (cinq lecteurs : vert, bleu, rouge,
Bois, Pic) et retouche models/block/keycard/card_reader.json (repères d'image des arêtes).

    python modules/bunker/outils/lecteurs.py [--sortie DOSSIER]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE / "modules/boutique/outils/caisses"))
from peinture import bruit, doux, flou, grille, mel, relief, rvb   # noqa: E402

ASSETS = ICI.parent / "src/client/resources/assets/heralisz_bunker"
OSWALD = RACINE / "outils/polices/oswald-700.ttf"
F = 4   # peinture quatre fois plus fine que l'image finale

# identifiant : (texte du panneau, couleur de la carte, écritures, voyant allumé)
NIVEAUX = {
    "green": ("LVL 1", (30, 158, 78), (104, 240, 146), (44, 226, 108)),
    "blue": ("LVL 2", (30, 98, 216), (108, 176, 255), (52, 144, 255)),
    "red": ("LVL 3", (204, 32, 42), (255, 104, 100), (255, 54, 58)),
    "bunker_bois": ("BOIS", (208, 114, 26), (255, 176, 88), (255, 152, 40)),
    "bunker_pic": ("PIC", (128, 40, 212), (196, 124, 255), (172, 78, 255)),
}
ETATS = {"reading": (255, 186, 36), "granted": (70, 226, 112), "denied": (232, 38, 40)}


def petit(a, w, h):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((w, h), Image.LANCZOS)


def masque(h, w, f):
    """Dessin au trait net, deux fois plus fin que la peinture. f(ImageDraw, échelle)."""
    im = Image.new("L", (w * 2, h * 2), 0)
    f(ImageDraw.Draw(im), F * 2)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def texte(h, w, s, x, y, cap, largeur=None, centre=False):
    """Texte en capitales : haut des lettres à y, hauteur cap (points de l'image finale)."""
    k = F * 2
    t = int(cap * k)
    for _ in range(60):
        p = ImageFont.truetype(str(OSWALD), t)
        b = p.getbbox("H")
        if b[3] - b[1] >= cap * k:
            break
        t += 1
    im = Image.new("L", (w * 2, h * 2), 0)
    l = p.getlength(s)
    if largeur and l > largeur * k:                                      # trop long : resserré, jamais plus petit
        q = Image.new("L", (int(l) + 8, h * 2), 0)
        ImageDraw.Draw(q).text((0, y * k - b[1]), s, font=p, fill=255)
        q = q.resize((int(largeur * k), h * 2), Image.LANCZOS)
        im.paste(q, (int((x - (largeur / 2 if centre else 0)) * k), 0))
    else:
        ImageDraw.Draw(im).text((x * k - (l / 2 if centre else 0), y * k - b[1]), s, font=p, fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def uni(h, w, c):
    return np.ones((h, w, 3), np.float32) * (rvb(*c) if isinstance(c, tuple) else c)


def acier(h, w, c, g):
    n, f = bruit(h, w, 3, 3, g, 3), bruit(h, w, 40, 6, g + 1, 2)
    return uni(h, w, c) * (1 + (n - .5) * .16 + (f - .5) * .08)[..., None]


def rim():
    """Acier du boîtier ; les quatre premières lignes sont le profil d'une arête : reflet en haut, ombre en bas."""
    h = w = 16 * F
    c = acier(h, w, (70, 74, 84), 1)
    x, y = grille(h, w)
    p = np.interp(y * 16, [0, .7, 1.4, 2.6, 4], [1.95, 1.75, 1.25, .95, .48])
    return petit(c * np.where(y * 16 < 4, p, 1)[..., None], 16, 16)


def corps(c):
    """Tôle peinte à la couleur du niveau ; ombre portée des pièces posées dessus."""
    h = w = 64 * F
    x, y = grille(h, w)
    a = uni(h, w, c) * (1.22 - .50 * y - .12 * x)[..., None] * (1 + (bruit(h, w, 60, 60, 5, 2) - .5) * .06)[..., None]
    s = masque(h, w, lambda d, k: [d.rectangle([q * k for q in r], fill=255) for r in ((3.8, 5.5, 41, 23), (5.8, 24, 39, 26.6), (5.8, 28.8, 39, 58.5), (44.2, 3.7, 58.2, 62))])
    return petit(a * (1 - .55 * np.clip(np.roll(flou(s, 5), (6, 0), (0, 1)), 0, 1))[..., None], 64, 64)


def cadre_ecran():
    h = w = 32 * F
    x, y = grille(h, w)
    b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * 32
    c = relief(uni(h, w, (26, 28, 33)), np.minimum(b, 1.6) * F * 1.3, .9, brille=.25)
    return petit(c * (1 - .7 * doux(1.9, 2.5, b))[..., None], 32, 32)


def vis():
    h = w = 16 * F
    x, y = grille(h, w)
    u, v = x * 2 - 1, y * 2 - 1
    c = uni(h, w, (150, 156, 168)) * (1.18 - .30 * (u * .5 + v))[..., None]
    a, b = (u + v) / 1.414, (u - v) / 1.414
    m = np.maximum(doux(.20, .12, np.abs(a)) * doux(.72, .62, np.abs(b)), doux(.20, .12, np.abs(b)) * doux(.72, .62, np.abs(a)))
    return petit(mel(c, rvb(30, 32, 38), m), 16, 16)


def voyant(c):
    """Tube allumé : cœur clair, bords saturés."""
    h = w = 16 * F
    x, y = grille(h, w)
    k = np.exp(-((y - .5) / .30) ** 2)
    t = rvb(*c)
    return petit(uni(h, w, c) * (.62 + .42 * k)[..., None] + (.50 * k ** 2)[..., None] * (1 - t), 16, 16)


def panneau(nom, c, clair):
    h = w = 64 * F
    x, y = grille(h, w)
    px, py = x * 64, y * 64
    b = np.minimum(np.minimum(px, 64 - px), np.minimum(py, 64 - py))
    a = relief(uni(h, w, (20, 22, 27)), np.minimum(b, 1.3) * F * 1.2, .9, brille=.2)
    # plaque du niveau : la carte, trois flèches vers la fente (à droite du lecteur)
    pl = masque(h, w, lambda d, k: d.rounded_rectangle([3 * k, 3 * k, 61 * k, 29 * k], 2.2 * k, fill=255))
    col = uni(h, w, c) * (1.24 - .52 * np.clip((py - 3) / 26, 0, 1))[..., None]
    a = mel(a, relief(col, flou(pl, 3) * 9, .8, brille=.18), pl)
    carte = masque(h, w, lambda d, k: d.rounded_rectangle([8 * k, 7.6 * k, 34 * k, 24.4 * k], 2 * k, fill=255))
    a = a * (1 - .45 * np.clip(np.roll(flou(carte, 5), (6, 4), (0, 1)), 0, 1) * (1 - carte) * pl)[..., None]
    a = mel(a, rvb(248, 249, 252), carte)
    a = mel(a, rvb(26, 28, 34), masque(h, w, lambda d, k: d.rectangle([8 * k, 11 * k, 34 * k, 14.6 * k], fill=255)))
    a = mel(a, rvb(*c) * .92, masque(h, w, lambda d, k: d.rounded_rectangle([11 * k, 17.6 * k, 17 * k, 21.6 * k], .8 * k, fill=255)))
    a = mel(a, rvb(150, 156, 168), masque(h, w, lambda d, k: d.rectangle([20 * k, 18.8 * k, 31 * k, 20.4 * k], fill=255)))
    for i, o in enumerate((.45, .72, 1.0)):
        x0 = 38.5 + i * 6.6
        f = masque(h, w, lambda d, k: d.line([(x0 * k, 10 * k), ((x0 + 4.8) * k, 16 * k), (x0 * k, 22 * k)], fill=255, width=int(2.7 * k), joint="curve"))
        a = mel(a, 1.0, f * o)
    # niveau : même place que cartes_bunker.py, qui réécrit cette case pour les bunkers
    a[int(31.5 * F):int(47 * F), int(3 * F):int(61 * F)] = rvb(12, 12, 14)
    a = mel(a, rvb(*clair), texte(h, w, nom, 7.5, 33.2, 11.6, 34))
    r = np.hypot(px - 53, py - 39)
    a = mel(a, rvb(62, 66, 76), doux(5.6, 5.0, r))
    a = mel(a, np.clip(uni(h, w, c) * (1.5 - .12 * r)[..., None] + (.55 * np.exp(-(np.hypot(px - 51.8, py - 37.8) / 1.7) ** 2))[..., None], 0, 1), doux(4.2, 3.7, r))
    # bandes de danger
    m = (py > 50) & (py < 61.2) & (px > 2.8) & (px < 61.2)
    s = doux(-.10, .10, np.sin(2 * np.pi * (px + py) / 11.0)) * m
    a = mel(a, rvb(10, 10, 12), m.astype(np.float32))
    return petit(mel(a, uni(h, w, c) * 1.18, s), 64, 64)


def ecran(lignes, fond, encre, cadre, barre=None):
    h, w = 64 * F, 128 * F
    x, y = grille(h, w)
    px, py = x * 128, y * 64
    b = np.minimum(np.minimum(px, 128 - px), np.minimum(py, 64 - py))
    a = uni(h, w, fond) * (1.12 - .26 * y)[..., None]
    a = mel(a, rvb(*cadre), doux(1.0, 1.4, b) * doux(5.0, 4.6, b))
    t = np.zeros((h, w), np.float32)
    for s, v in zip(lignes, {1: [12], 2: [7.6, 34.6]}[len(lignes)]):
        t = np.maximum(t, texte(h, w, s, 64, v, 22, 106, True))
    if barre:                                                              # huit cases qui se remplissent
        for i in range(8):
            t = np.maximum(t, masque(h, w, lambda d, k: d.rectangle([(17 + i * 12) * k, 43 * k, (25.6 + i * 12) * k, 53 * k], fill=255)) * (1 if i < barre else .28))
    a = a + rvb(*encre) * (.22 * np.clip(flou(t, 5), 0, 1) * (1 - t))[..., None]
    return petit(mel(a, rvb(*encre), t), 128, 64)


def images():
    r = {"rim": rim(), "bezel": cadre_ecran(), "screw": vis()}
    for n, (nom, c, clair, allume) in NIVEAUX.items():
        r[f"body_{n}"], r[f"panel_{n}"] = corps(c), panneau(nom, c, clair)
        r[f"screen_{n}_idle"] = ecran(("INSERT", "CARD"), tuple(int(v * .16 + 6) for v in c), clair, tuple(int(v * .95) for v in c))
        r[f"led_{n}_idle"] = voyant(allume)
        if n.startswith("bunker"):
            continue                                                       # ces deux lecteurs reprennent les états du rouge
        r[f"screen_{n}_reading"] = ecran(("READING",), (255, 180, 28), (34, 20, 0), (120, 76, 0), 5)
        r[f"screen_{n}_granted"] = ecran(("ACCESS", "GRANTED"), (62, 214, 104), (2, 34, 12), (10, 92, 38))
        r[f"screen_{n}_denied"] = ecran(("ACCESS", "DENIED"), (214, 26, 30), (255, 246, 244), (110, 4, 8))
        for e, k in ETATS.items():
            r[f"led_{n}_{e}"] = voyant(k)
    return r


def modele(chemin):
    """Arêtes du cadre sur la bande éclairée de l'image d'acier, le reste sur l'acier uni."""
    m = json.loads(chemin.read_text(encoding="utf-8"))
    for i, e in enumerate(m["elements"]):
        for cote, f in e["faces"].items():
            if f["texture"] == "#rim":
                f["uv"] = [0, 0, 16, 4] if i in (1, 2, 3, 4) and cote == "north" else [0, 5, 16, 16]
                if i in (3, 4) and cote == "north":
                    f["rotation"] = 270
    return json.dumps(m, indent=1) + "\n"


def main():
    p = argparse.ArgumentParser(description="Lecteurs de carte du bunker")
    p.add_argument("--sortie", type=Path, default=ASSETS)
    d = p.parse_args().sortie
    for q in ("textures/block/keycard", "models/block/keycard"):
        (d / q).mkdir(parents=True, exist_ok=True)
    for n, im in images().items():
        im.save(d / f"textures/block/keycard/{n}.png", optimize=True)
    (d / "models/block/keycard/card_reader.json").write_text(modele(ASSETS / "models/block/keycard/card_reader.json"), encoding="utf-8", newline="\n")
    print("[lecteurs] écrits")


if __name__ == "__main__":
    main()
