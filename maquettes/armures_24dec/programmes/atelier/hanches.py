"""Hanches et profils, comme sur les photos du jeu : origine | version fautive | version corrigée."""
import sys
from eclats import *
S_ = Path('TRAVAIL/armures'); R = []
for n, la, ha in (("cobra", 0, 4), ("blizzard", 195, 4), ("rescape", 5, 4), ("siberie", 185, 4)):
    for L in (AVANT, S_ / "dix/livraison_avant/assets/heraliz_armory", S_ / "dix/livraison/assets/heraliz_armory"): voir._ims.clear(); R.append(rendu(prep(L, n), n, la, ha, W=600, H=1200)[700:1000, 80:520])
Image.fromarray(np.vstack([np.hstack(R[:6]), np.hstack(R[6:])]).astype(np.uint8)).save(sys.argv[1])
