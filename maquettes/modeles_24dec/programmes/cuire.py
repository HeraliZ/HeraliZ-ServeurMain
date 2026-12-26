#!/usr/bin/env python3
"""Photographie les faces d'un objet : cuit/<objet>/<piece>_<face>.png.   FILS=2 python cuire.py <objet> [--brouillon] [--pieces a,b*] [--ech N]"""
import argparse
import fnmatch
import math
import time

from base import CUIT, fichier_photo
import atelier3d
import catalogue
from mathutils import Euler, Matrix, Vector


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("objet")
    ap.add_argument("--brouillon", action="store_true")
    ap.add_argument("--pieces")
    ap.add_argument("--ech", type=int)
    a = ap.parse_args()
    t0 = time.time()
    ob = catalogue.faire(a.objet)
    ech = a.ech or (5 if a.brouillon else 12)
    A = atelier3d.Scene(echantillons=ech, **ob.scene)
    import bpy
    cy = bpy.context.scene.cycles                                 # débruité : lisse sans perdre le grain des matières (12 passes = 48 sans)
    cy.use_denoising, cy.denoiser, cy.denoising_input_passes, cy.denoising_prefilter = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL", "ACCURATE"
    for c in ob.paves:
        A.piece(c.nom, c.os)
        if c.detail:
            c.detail(A, c)
            if c.rot:                                             # détail construit droit, tourné ensuite avec le pavé
                R = Euler([math.radians(v) for v in c.rot]).to_matrix().to_4x4()
                p = Vector(c.pivot)
                M = Matrix.Translation(p) @ R @ Matrix.Translation(-p)
                bpy.context.view_layer.update()
                for o in A.pieces[c.nom]:
                    o.matrix_world = M @ o.matrix_world
    fantomes = []
    for nom, (detail, k) in ob.groupes.items():
        A.piece(nom, "groupe")
        detail(A)
        if k.get("sans_ombre"):
            fantomes.append(nom)
    etats = {c.nom for c in ob.paves if c.etat}
    (CUIT / ob.nom).mkdir(parents=True, exist_ok=True)
    motifs = a.pieces.split(",") if a.pieces else ["*"]
    vues = [(c, f) for c, f in ob.vues() if not c.pareil and f not in c.face_de and any(fnmatch.fnmatch(q, m) for m in motifs for q in (c.nom, f"{c.nom}_{f}"))]
    D = ob.densite or 4
    print(f"[cuire] {ob.nom} : {len(ob.paves)} pavés, {len(vues)} faces, {sum(len(v) for v in A.pieces.values())} objets, scène {time.time() - t0:.1f} s", flush=True)
    for k, (c, f) in enumerate(vues):
        # au moins 2 points de photo par point de texture ; 16 par px au départ
        atelier3d.PX = max(12, min(40, round(2.5 * D * c.densite.get(f, 1.0))))
        autres = tuple(q for q in etats if q != c.nom and q not in c.avec) + tuple(q for q in fantomes if q not in c.avec) + c.sans
        A.photo(c.nom, c.a, c.b, f, fichier_photo(ob, c, f), avec=c.avec, devant=c.devant, sans_pieces=autres, rot=c.rot, pivot=c.pivot,
                ciel=c.ciel.get(f, 1.0), sol=c.sol)
        if k % 25 == 24:
            print(f"[cuire] {k + 1}/{len(vues)} ({time.time() - t0:.0f} s)", flush=True)
    print(f"[cuire] {ob.nom} : {len(vues)} photos en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
