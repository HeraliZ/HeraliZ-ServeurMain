"""Écriture GeckoLib (geo.json, texture, masque lumineux) d'un objet monté. Placement des images : celui de GeoQuad (GeckoLib 4.4.7)."""
import json

import numpy as np
from PIL import Image


def geo(mm, ident, bornes=(2, 2)):
    """Coordonnées Bedrock (x opposé). UV en points de texture ; dessus et dessous : image tournée d'un demi-tour."""
    ob, T = mm.ob, mm.ob.cote
    os_ = []
    par = {}
    for c, f in mm.vues:
        par.setdefault(c.nom, []).append(f)
    r = lambda v: round(float(v), 4) + 0.0
    for nom, parent, pivot, rot in ob.os_geo:
        b = {"name": nom}
        if parent:
            b["parent"] = parent
        b["pivot"] = [r(-pivot[0]), r(pivot[1]), r(pivot[2])]
        if rot:
            b["rotation"] = [r(-rot[0]), r(-rot[1]), r(rot[2])]
        cs = []
        for c in ob.paves:
            if c.os != nom or c.nom not in par:
                continue
            e = {"origin": [r(-c.b[0]), r(c.a[1]), r(c.a[2])], "size": [r(q - p) for p, q in zip(c.a, c.b)]}
            if c.rot:
                e["pivot"] = [r(-c.pivot[0]), r(c.pivot[1]), r(c.pivot[2])]
                e["rotation"] = [r(-c.rot[0]), r(-c.rot[1]), r(c.rot[2])]
            e["uv"] = {}
            for f in par[c.nom]:
                u0, v0, u1, v1 = (v * T for v in mm.uv[(c.pareil or c.nom, f)])
                if f in ("up", "down"):
                    u0, v0, u1, v1 = u1, v1, u0, v0
                e["uv"][f] = {"uv": [r(u0), r(v0)], "uv_size": [r(u1 - u0), r(v1 - v0)]}
            cs.append(e)
        if cs:
            b["cubes"] = cs
        os_.append(b)
    perdus = {c.os for c in ob.paves} - {n for n, *_ in ob.os_geo}
    if perdus:
        raise SystemExit(f"os inconnus : {perdus}")
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": ident, "texture_width": T, "texture_height": T, "visible_bounds_width": bornes[0],
            "visible_bounds_height": bornes[1], "visible_bounds_offset": [0, 0.5, 0]}, "bones": os_}]}


def masque(mm):
    """Masque lumineux : points des pièces lumineuses (GeckoLib prend la couleur de la texture de base et y fait un trou)."""
    T = mm.ob.cote
    m = np.zeros((T, T, 4), np.uint8)
    base = np.asarray(mm.image)
    for c, f in mm.vues:
        if not c.lumineux:
            continue
        u0, v0, u1, v1 = (int(round(v * T)) for v in mm.uv[(c.pareil or c.nom, f)])
        z = base[v0:v1, u0:u1]
        m[v0:v1, u0:u1] = np.where(z[..., 3:] > 127, z, 0)
    return Image.fromarray(m, "RGBA")


def texte(d):
    """JSON court : un cube par ligne."""
    g = d["minecraft:geometry"][0]
    j = lambda v: json.dumps(v, ensure_ascii=False, separators=(", ", ": "))
    out = ['{', f' "format_version": {j(d["format_version"])},', ' "minecraft:geometry": [{', f'  "description": {j(g["description"])},', '  "bones": [']
    bs = []
    for b in g["bones"]:
        t = "   {" + ", ".join(f"{j(k)}: {j(v)}" for k, v in b.items() if k != "cubes")
        if "cubes" in b:
            t += ', "cubes": [\n' + ",\n".join("    " + j(c) for c in b["cubes"]) + "\n   ]"
        bs.append(t + "}")
    out.append(",\n".join(bs))
    out += ["  ]", " }]", "}"]
    return "\n".join(out) + "\n"
