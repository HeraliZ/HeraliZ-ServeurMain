"""Range une pièce nouvelle dans les cases libres de la texture de sa tenue : aucune image en plus, aucun appel de dessin en plus."""
import json, math, re
from pathlib import Path
import numpy as np
from PIL import Image
from detacher import AV_
SORT = Path("TRAVAIL/armures/dix/assets/heraliz_armory")
def rects(d):
    """[(objet, rectangle en cases entières)] de toutes les faces et pavés."""
    out = []
    for cs in list(d.get("parts", {}).values()) + list(d.get("slim_parts", {}).values()):
        for c in cs:
            if not c.get("faces"): continue
            x, y, z = c["size"]; u, v = c["uv"]; out.append((c, (math.floor(u), math.floor(v), math.ceil(u + 2 * (x + z) - 1e-6), math.ceil(v + y + z - 1e-6))))
    for fs in d.get("faces", {}).values():
        for f in fs:
            u = f["uv"]; xs, ys = ((u[0], u[0] + u[2]), (u[1], u[1] + u[3])) if len(u) == 4 else (u[::2], u[1::2]); out.append((f, (math.floor(min(xs) + 1e-6), math.floor(min(ys) + 1e-6), math.ceil(max(xs) - 1e-6), math.ceil(max(ys) - 1e-6))))
    return out
def occupe(tenue, racine=AV_, sauf=()):
    im = Image.open(racine / f"textures/models/armor/{tenue}.png").convert("RGBA"); O = None
    for f in sorted((racine / "armor" / tenue).glob("*.json")):
        d = json.loads(f.read_text()); tw, th = d["texture_size"]; assert d["texture"].endswith(f"/{tenue}.png"), f; O = np.zeros((th, tw), bool) if O is None else O
        for _, (a, b, c, e) in rects(d): O[max(0, b):e, max(0, a):c] = True
    a = np.asarray(im)[..., 3]; k = im.width // O.shape[1]; peint = a.reshape(O.shape[0], k, O.shape[1], k).max((1, 3)) > 0; return im, O, peint, k
def en_facettes(d):
    """Pavés -> facettes libres (même place, même image) : chaque face se range alors seule, un grand pavé tient dans une texture presque pleine."""
    from voir import pave_mc
    assert not d.get("slim_parts"), "bras fins : à garder en pavés"
    d = json.loads(json.dumps(d)); tw, th = d["texture_size"]
    for part, cs in list(d.get("parts", {}).items()):
        reste = []
        for c in cs:
            if "rotation" in c or not c["faces"]: reste.append(c); continue
            for nom, (q, uv, n) in zip([f for f in ("DOWN", "UP", "WEST", "NORTH", "EAST", "SOUTH") if f in c["faces"]], pave_mc(c["from"], c["size"], *c["uv"], tw, th, c["faces"])):
                q, uv, n = q[[1, 0, 3, 2]], uv[[1, 0, 3, 2]] * (tw, th), n[0]
                if -np.cross(q[1] - q[0], q[3] - q[0]) @ n < 0: q, uv = q[[3, 2, 1, 0]], uv[[3, 2, 1, 0]]
                e = {"name": c.get("name", "face"), "v": [round(float(x), 4) for x in q.ravel()], "uv": [round(float(x), 4) for x in (uv[0][0], uv[0][1], uv[1][0] - uv[0][0], uv[3][1] - uv[0][1])]}
                if c.get("detail"): e["detail"] = True
                d.setdefault("faces", {}).setdefault(part, []).append(e)
        d["parts"][part] = reste
    return d
def loger(tenue, piece, im, O, k, facettes=False):
    """Déplace les images de la pièce détachée (SORT) dans la texture de la tenue ; renvoie le nouveau fichier."""
    f = SORT / f"armor/{tenue}/{piece}.json"; d = json.loads(f.read_text()); d = en_facettes(d) if facettes else d; O0 = O.copy(); src = Image.open(SORT / d["texture"].split(":")[1]).convert("RGBA"); ks = src.width // d["texture_size"][0]; assert ks == k, (ks, k); L = rects(d); R = {}
    for _, r in L: R[r] = None
    tete = [r for r in R if not any(q != r and q[0] <= r[0] and q[1] <= r[1] and q[2] >= r[2] and q[3] >= r[3] for q in R)]
    for r in sorted(tete, key=lambda r: (-(r[3] - r[1]), -(r[2] - r[0]))):
        w, h = r[2] - r[0], r[3] - r[1]; I = np.zeros((O.shape[0] + 1, O.shape[1] + 1), int); I[1:, 1:] = O.cumsum(0).cumsum(1); S = I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w]; ys, xs = np.nonzero(S == 0)
        if not len(ys): O[:] = O0; return None if facettes else loger(tenue, piece, im, O, k, True)
        x, y = int(xs[0]), int(ys[0]); O[y:y + h, x:x + w] = True; im.paste(src.crop((r[0] * k, r[1] * k, r[2] * k, r[3] * k)), (x * k, y * k)); R[r] = (x - r[0], y - r[1])
    for o, r in L:
        q = r if R.get(r) else next(t for t in tete if t[0] <= r[0] and t[1] <= r[1] and t[2] >= r[2] and t[3] >= r[3]); dx, dy = R[q]; u = o["uv"]; o["uv"] = [round(v + (dx if i % 2 == 0 else dy), 4) if (len(u) != 4 or i < 2) else v for i, v in enumerate(u)]; o["uv"] = [int(v) if float(v).is_integer() else v for v in o["uv"]]
    d["texture"] = f"heraliz_armory:textures/models/armor/{tenue}.png"; d["texture_size"] = [O.shape[1], O.shape[0]]; return d
if __name__ == "__main__":
    for t in ("citadin", "ranger", "gardien", "siberie", "vipere", "belier", "blizzard", "mastodonte"): im, O, peint, k = occupe(t); print(f"{t:11s} image {im.size}, {k} points par case, cases utilisées {O.mean():.0%}, peintes {peint.mean():.0%}, peintes sans être utilisées {(peint & ~O).mean():.1%}")
