#!/usr/bin/env python3
"""Refait les portes de l'île (portes.py) : une seule image pour les dix-sept (textures/block/rue2/portes.png), deux maillages par porte (poignée à
gauche ou à droite), dessinés en entier par le bloc du bas, états de bloc et icônes. Identifiants, états, collisions et sens d'ouverture inchangés.
Refait aussi, en images seulement, les portes et trappes de Minecraft posées sur la carte (paquet heraliz_terrain) : mêmes points vides qu'avant.

    python modules/monde/outils/rue2/fabriquer_portes.py [--sans-minecraft]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outils_rue2  # noqa: E402,F401
import atelier_meubles as A  # noqa: E402
import fabriquer_meubles as F  # noqa: E402
import fabriquer_rue2 as R  # noqa: E402
import portes as P  # noqa: E402

B = A.ASSETS
D = B / "models/block/rue2/portes"
QUART = {"south": 0, "west": 90, "north": 180, "east": 270}
BOIS = {"bois": "minecraft:block/oak_planks", "metal": "minecraft:block/iron_block"}


CENTREE = {"porte_grille"}                                               # fermée au milieu de l'embrasure (PorteGrille.java), ouverte contre le mur


def obj(nom, quads, miroir, dy, dz=0.0):
    """Maillage de la porte ; miroir : poignée à droite ; dz : recul dans l'embrasure."""
    L = [f"# {nom}, écrit par modules/monde/outils/rue2/fabriquer_portes.py", "mtllib portes.mtl", "o " + nom]; vs, vt, vn, C = {}, {}, {}, []; e = lambda d, x: d.setdefault(x, len(d) + 1)
    for q, n, uv, _ in quads:
        q = q + np.array([0, dy, dz]); n = np.array(n, float); I = [0, 3, 2, 1]
        if miroir: q = q * np.array([-1, 1, 1]) + np.array([16, 0, 0]); n = n * np.array([-1, 1, 1]); I = [0, 1, 2, 3]
        k = e(vn, tuple("%.4f" % (v + 0.0) for v in n)); w = [e(vs, tuple("%.5f" % (v / 16 + 0.0) for v in q[i])) for i in I]; t = [e(vt, tuple("%.6f" % v for v in uv[i])) for i in I]
        C.append("f " + " ".join("%d/%d/%d" % (a, b, k) for a, b in zip(w, t)))
    return "\n".join(L + ["v " + " ".join(v) for v in vs] + ["vt " + " ".join(v) for v in vt] + ["vn " + " ".join(v) for v in vn] + ["usemtl corps"] + C) + "\n"


def icone(im):
    """Icône 32 x 32 : la porte vue de face, à sa place d'objet."""
    q = Image.fromarray(im, "RGBA"); q = q.resize((15, 30), Image.LANCZOS); a = np.asarray(q).copy(); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); o = Image.new("RGBA", (32, 32)); o.paste(Image.fromarray(a, "RGBA"), (8, 1)); return o


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--sans-minecraft", action="store_true"); a = ap.parse_args()
    L = [A.FACES[n]() for n in P.PORTES]; [setattr(f, "D", f.D * 2) for m in L for f in m.faces]; pl = R.planche("portes", L, (1024, None)); D.mkdir(parents=True, exist_ok=True); Image.fromarray(pl.img, "RGBA").save(B / "textures/block/rue2/portes.png", optimize=True); F.ecrire(D / "portes.mtl", F.MTL.format(t="heraliz_decors:block/rue2/portes")); tot = 0   # 128 points par bloc : une porte est toujours sous les yeux
    for m in L:
        Q = m.quads(); tot += len(Q); troue = any((pl.img[f.source.y:f.source.y + f.source.ph, f.source.x:f.source.x + f.source.pw, 3] < 128).any() for f in m.faces)
        for s, mi in (("left", False), ("right", True)):                    # tout est dessiné par le bloc du bas
            for suite, k, dz in ((("", mi, 6.5), ("_open", not mi, 0.0)) if m.nom in CENTREE else (("", mi, 0.0),)):
                n = f"{m.nom}_bottom_{s}{suite}"; F.ecrire(D / f"{n}.obj", obj(n, Q, k, 0, dz))
                F.ecrire(B / f"models/block/{n}.json", json.dumps({"loader": "forge:obj", "model": f"heraliz_decors:models/block/rue2/portes/{n}.obj", "flip_v": False, "automatic_culling": False, "shade_quads": True, "emissive_ambient": True, "ambientocclusion": False,
                                                                  "render_type": "minecraft:cutout_mipped" if troue else "minecraft:solid", "textures": {"particle": BOIS[m.matiere]}}, indent=1) + "\n")
            for f in [B / f"models/block/{m.nom}_top_{s}{x}.json" for x in ("", "_open")] + [D / f"{m.nom}_top_{s}{x}.obj" for x in ("", "_open")] + ([B / f"models/block/{m.nom}_bottom_{s}_open.json"] if m.nom not in CENTREE else []):
                if f.exists(): f.unlink()
        e = {}
        for fa, y in QUART.items():
            for h in ("lower", "upper"):
                for s in ("left", "right"):
                    for o in (False, True):                             # ouverte : l'autre poignée, tournée d'un quart de tour vers les gonds
                        k = s if not o else s + "_open" if m.nom in CENTREE else ("right" if s == "left" else "left"); t = (y + (0 if not o else 90 if s == "left" else 270)) % 360; e[f"facing={fa},half={h},hinge={s},open={'true' if o else 'false'}"] = {"model": f"heraliz_decors:block/{m.nom}_bottom_{k}", **({"y": t} if t else {})} if h == "lower" else {"model": f"heraliz_decors:block/rue2/vide_{m.matiere}"}
        F.ecrire(B / f"blockstates/{m.nom}.json", json.dumps({"variants": dict(sorted(e.items()))}, indent=1) + "\n")
        f = next(f.source for f in m.faces if f.cle == (m.nom, ("face",))); ic = pl.img[f.y:f.y + f.ph, f.x:f.x + f.pw]; i = B / f"textures/item/{m.nom}.png"
        icone(ic).save(i, optimize=True); F.ecrire(B / f"models/item/{m.nom}.json", json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"heraliz_decors:item/{m.nom}"}}, indent=1) + "\n")
        for q in ("bas", "haut", "chant"):
            f = B / f"textures/block/{m.nom}_{q}.png"
            if f.exists(): f.unlink()
        print("[portes]", m.nom, len(Q), "faces", "percée" if troue else "pleine")
    print("[portes]", len(L), "portes,", tot, "faces ; image", pl.taille, "remplie à %.0f %%, finesse x %.2f" % (100 * pl.plein, pl.k))
    if not a.sans_minecraft:
        import portes_minecraft
        portes_minecraft.main()


if __name__ == "__main__":
    main()
