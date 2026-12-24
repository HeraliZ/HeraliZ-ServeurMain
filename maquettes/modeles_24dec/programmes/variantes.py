"""La même Vipère avec et sans chèche, même pose et même lumière.   python variantes.py [largeur] [passes]"""
import math
import sys

import bpy

import couper_casque
import fiche

racine, nom = couper_casque.couper()


def source(version, tenue, piece, _s=fiche.source):
    if piece in ("head", "face"):
        return racine / f"armor/{nom}/{piece}.json", racine
    return _s(version, tenue, piece)


fiche.source = source
W, passes = int(sys.argv[1]) if len(sys.argv) > 1 else 470, int(sys.argv[2]) if len(sys.argv) > 2 else 14
for v, pieces in (("couvert", ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet")), ("decouvert", ("head", "chest", "vest", "hands", "legs", "knees", "feet"))):
    H = int(W * 1.42)
    fiche.scene(passes, W, H)
    l, n = fiche.personnage(fiche.BASSE), 0
    for p in pieces:
        m, k = fiche.mailles("nouvelle", "vipere", p, fiche.BASSE)
        l += m
        n += k
    l.append(fiche.arme_en_main(fiche.BASSE))
    Y = min(o.data.vertices[i].co.y for o in l for i in range(len(o.data.vertices)))
    fiche.tourner(l, 0)
    fiche.eclairer(1.0, 16)
    fiche.sol(Y)
    fiche.camera(l, W, H, haut=6, cadre=((0, 16.6, 0), 41.5))
    l[0].parent.rotation_euler = (0, math.radians(-34), 0)
    bpy.context.scene.render.filepath = str(fiche.VUES / f"var_{v}_face.png")
    bpy.ops.render.render(write_still=True)
    print("[variante]", v, n, "faces", flush=True)
