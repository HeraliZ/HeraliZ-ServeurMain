"""Planche maquettes/train_28dec/interieur.jpg : l'intérieur d'aujourd'hui et deux propositions, avec les vrais modèles (rendu calculé, pas une capture du jeu).

    python planche_interieur.py DOSSIER_1 DOSSIER_2      dossiers écrits par fabriquer_interieur.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True; R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'modules/monde/outils/train'))
from epave import lire  # noqa: E402
from rendu import Rendu  # noqa: E402

A = R / 'modules/monde/src/client/resources/assets/heralisz_utils'
VUES = (("L'allée", (-6.5, 2.95, .1), (6, 2.35, 0), 66), ('Une banquette de près', (2.75, 2.45, .42), (1.12, 1.90, 1.62), 58), ('La paroi et le sol', (0.75, 2.38, -.30), (0.15, 1.82, 2.07), 60), ('Le sol et la porte', (5.62, 2.42, -.36), (7.25, 1.42, .78), 64))
COLS = (("Aujourd'hui", 'acajou rouge, velours à côtes, tapis à losanges, laque jaunie'), ('1. Train soigné', 'chêne clair, lin tendu, tissu natté bleu nuit, cuir ivoire, laiton'), ('2. Train actuel', 'panneaux blancs, caoutchouc à pastilles, tissu à damier, cuir orange, alu'))


def rendre(G, im, oeil, vise, champ, W, H):
    r = Rendu(W, H, oeil, vise, champ, fond=(.60, .70, .80), sur=2); sol = np.zeros(4, G[0][5].dtype); sol['p'] = [(-60, -.05, 60), (60, -.05, 60), (60, -.05, -60), (-60, -.05, -60)]; sol['c'] = 255; sol['n'] = (0, 127, 0); r.dessiner(sol, Image.new('RGBA', (4, 4), (104, 118, 84, 255)), lumiere=(0, 15), cull=False)
    for verre in (False, True):
        for nom, tex, nat, gl, porte, v in G:
            if (nat in (1, 4)) == verre: r.dessiner(v.reshape(-1), im, None, lumiere=(12, 15), mode=int(verre))           # le jeu, de jour : bloc 12 au moins, ciel 15
    return r.image()


f = lambda s: ImageFont.truetype(str(R / 'modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf'), s)  # noqa: E731
W, H, B = 1000, 640, 12; X0, Y0 = 20, 200; o = Image.new('RGB', (2 * X0 + 3 * W + 2 * B, Y0 + 4 * (H + 44) + 6), (17, 19, 23)); D = ImageDraw.Draw(o)
D.text((X0, 14), "Intérieur du train : aujourd'hui et deux propositions de matières", font=f(42), fill=(242, 242, 242))
D.text((X0, 72), "Images calculées avec les vrais modèles du train : ce n'est PAS une capture du jeu. Mêmes formes, mêmes faces, images de même taille : rien de plus lourd. Rien n'est installé.", font=f(24), fill=(170, 176, 186))
for i, d in enumerate((A, Path(sys.argv[1]), Path(sys.argv[2]))):
    G = lire(str(d / 'train/voiture_a.bin')); im = Image.open(d / 'textures/train/voiture.png').convert('RGBA'); x = X0 + i * (W + B); D.text((x, 114), COLS[i][0], font=f(34), fill=(245, 200, 90)); D.text((x, 160), COLS[i][1], font=f(23), fill=(205, 210, 218)); n = sum(len(g[5]) for g in G); print(COLS[i][0], im.size, n, 'faces', flush=True)
    for j, (nom, oeil, vise, champ) in enumerate(VUES):
        y = Y0 + j * (H + 44); o.paste(rendre(G, im, oeil, vise, champ, W, H), (x, y))
        if i == 0: D.text((x, y + H + 5), nom, font=f(24), fill=(225, 228, 234))
o.save(Path(__file__).resolve().parents[1] / 'interieur.jpg', quality=91)
