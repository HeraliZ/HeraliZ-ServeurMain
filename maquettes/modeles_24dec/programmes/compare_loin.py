"""Vue à distance : actuelle et nouvelle, version de près et version lointaine, même pose.   python compare_loin.py [hauteur en points]"""
import math
import sys
from pathlib import Path

import bpy

import fiche
import jeu

FINAL = Path("TRAVAIL/modeles/armures/final")
fiche.source = lambda v, t, p, _s=fiche.source: (FINAL / f"armor/{t}/{p}.json", FINAL) if v == "nouvelle" else _s(v, t, p)


def vue(version, loin, W, nom, passes=12):
    jeu.LOIN = loin
    H = int(W * 1.42)
    fiche.scene(passes, W, H)
    l = fiche.personnage(fiche.TIR)
    n = 0
    for p in fiche.PIECES + (("face",) if version == "nouvelle" else ()):
        m, k = fiche.mailles(version, "vipere", p, fiche.TIR)
        l += m
        n += k
    l.append(fiche.arme_en_main(fiche.TIR))
    fiche.tourner(l, 0)
    r = l[0].parent
    fiche.eclairer(1.0, 16)
    fiche.camera(l, W, H, haut=6, cadre=((0, 16.6, 0), 41.5))
    r.rotation_euler = (0, math.radians(-34), 0)
    bpy.context.scene.render.filepath = str(fiche.VUES / f"{nom}.png")
    bpy.ops.render.render(write_still=True)
    print("[loin]", nom, n, "faces", flush=True)


if __name__ == "__main__":
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 340
    vue("actuelle", True, W, "dist_actuelle_loin")
    vue("nouvelle", False, W, "dist_nouvelle_pres")
    vue("nouvelle", True, W, "dist_nouvelle_loin")
