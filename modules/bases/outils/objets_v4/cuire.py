#!/usr/bin/env python3
"""
Photographie les faces d'un objet (Blender) : cuit/<objet>/<piece>_<face>.png du dossier de travail, à 16 points par px.

    FILS=2 python cuire.py malle_chantier [--brouillon] [--pieces nom1,nom2*]       (Python avec bpy : voir refaire.py)
"""
import argparse
import fnmatch
import time

from base import CUIT, fichier_photo
import atelier3d
import objets


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("objet")
    ap.add_argument("--brouillon", action="store_true", help="moins d'échantillons (essais)")
    ap.add_argument("--pieces", help="seulement ces pièces (motifs séparés par des virgules ; « piece_face » permis)")
    ap.add_argument("--echantillons", type=int)
    args = ap.parse_args()
    t0 = time.time()
    ob = objets.faire(args.objet)
    ech = args.echantillons or (6 if args.brouillon else 24)
    A = atelier3d.Scene(echantillons=ech, **ob.scene)
    for c in ob.m.cubes:
        A.piece(c.nom, c.os)
        c.detail(A, c)
    if ob.decor:
        A.piece("decor", "decor")
        ob.decor(A)
    (CUIT / ob.nom).mkdir(parents=True, exist_ok=True)
    motifs = args.pieces.split(",") if args.pieces else ["*"]
    faces = [(c, f) for c, f in ob.faces_vues() if any(fnmatch.fnmatch(q, m) for m in motifs for q in (c.nom, f"{c.nom}_{f}"))]
    os_ = list(ob.m.os)
    print(f"[cuire] {ob.nom} : {len(ob.m.cubes)} pièces, {len(faces)} faces, scène prête en {time.time() - t0:.1f} s", flush=True)
    for k, (c, f) in enumerate(faces):
        sans = ()
        if f in c.ouvert:
            sans = tuple(o for o in os_ if o != "corps") if c.os == "corps" else ("corps",)
        A.photo(c.nom, c.a, c.b, f, fichier_photo(ob, c, f), sans=sans, avec=c.avec, devant=c.devant, sans_pieces=c.sans,
                sol="corps" not in sans, rot=c.rot, pivot=c.pivot, ciel=c.k.get("ciel", ob.ciel_ouvert) if f in c.ouvert else 1.0)
        if k % 20 == 19:
            print(f"[cuire] {k + 1}/{len(faces)} ({time.time() - t0:.0f} s)", flush=True)
    print(f"[cuire] {ob.nom} : {len(faces)} photos en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
