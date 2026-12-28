#!/usr/bin/env python3
"""
Clarté des sols (28/12, demande du propriétaire : « texture herbe, gravier etc. bien trop clair »). Donne à chaque image de sol du pack heraliz_terrain la
clarté moyenne écrite dans CLARTE : tous les points sont multipliés par le même nombre, le dessin et la couleur ne changent pas. On peut le relancer, l'effet
ne s'ajoute pas. À relancer si une de ces images est refaite (herbe_sol.py et les autres programmes de sol redonnent la clarté d'avant).

    python modules/monde/outils/sols_clarte.py              règle les images
    python modules/monde/outils/sols_clarte.py --verifier   code 1 si une image s'en écarte de plus de 2 points
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A = Path(__file__).resolve().parents[1] / "src/client/resources/resourcepacks/heraliz_terrain/assets"
B, V, S = "minecraft/textures/block/", "heralisz_utils/textures/block/ville/", "heralisz_utils/textures/block/sol/"
# clarté moyenne voulue (0 à 255) ; avant le 28/12 : herbe 167 (grise, teintée par le jeu), gravier 133, terre 120, terre à racines 118, sable 192, neige 243
CLARTE = {
    144: [B + "grass_block_top", S + "herbe_2"],
    141: [B + "grass_block_side_overlay"],
    104: [B + "gravel"] + [V + "gravel_%d" % i for i in (2, 3, 4)],
    98: [B + "coarse_dirt"] + [V + "coarse_dirt_%d" % i for i in (2, 3, 4)] + [B + "rooted_dirt", V + "rooted_dirt_2", V + "rooted_dirt_3"],
    168: [B + "sand"] + [S + "sable_%d" % i for i in (1, 2, 3)],
    222: [B + "snow", S + "neige_2"],
    90: [B + "moss_block"],
}


def clarte(a):
    m = a[..., 3] > 127
    return float((a[m][:, :3] @ np.array([0.2126, 0.7152, 0.0722])).mean())


def main():
    faux = 0
    for voulue, noms in CLARTE.items():
        for n in noms:
            f = A / (n + ".png")
            a = np.asarray(Image.open(f).convert("RGBA")).astype(np.float32)
            c = clarte(a)
            if abs(c - voulue) <= 2:
                continue
            faux += 1
            if "--verifier" in sys.argv:
                print("[sols_clarte] %s : %.0f au lieu de %d" % (n, c, voulue))
                continue
            a[..., :3] = np.clip(a[..., :3] * voulue / c, 0, 255)
            Image.fromarray((a + 0.5).astype(np.uint8), "RGBA").save(f, optimize=True)
            print("[sols_clarte] %-55s %3.0f -> %3.0f" % (n, c, clarte(a)))
    print("[sols_clarte]", "%d à régler" % faux if "--verifier" in sys.argv and faux else "à jour" if not faux else "%d images réglées" % faux)
    return 1 if faux and "--verifier" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
