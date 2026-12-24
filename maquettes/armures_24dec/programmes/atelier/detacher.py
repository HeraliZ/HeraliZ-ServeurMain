"""Détache une pièce d'une tenue retirée : ses images seules, rangées dans une petite texture à elle, recolorée. Aucune face ajoutée."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
import monter as mo
AV_ = Path("TRAVAIL/armures/avant_repo/modules/equipement/src/client/resources/assets/heraliz_armory")
def hexa(c): c = c.lstrip("#"); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
def teindre(im, c, force=1.0, contraste=1.0, garder=None, sat=0.0):
    """Remplace la couleur en gardant ombres, coutures et usure. garder(rgb) -> masque des points à ne pas toucher (métal, boucles)."""
    a = np.asarray(im.convert("RGBA")).astype(float) / 255; r = a[..., :3]; ok = a[..., 3] > .1; l = r @ np.array([.3, .59, .11]); m = np.median(l[ok]) if ok.any() else .5; k = np.clip(l / max(m, .03), .12, 3.2) ** contraste; n = hexa(c)[None, None] * k[..., None]; n = np.where(k[..., None] > 1.35, n * .8 + .2 * np.clip(l, 0, 1)[..., None] * 1.0, n); q = np.full(l.shape, force)
    if garder is not None: q = np.where(garder(r), 0, q)
    a[..., :3] = np.clip(r * (1 - q[..., None]) + n * q[..., None], 0, 1); return Image.fromarray((a * 255 + .5).astype(np.uint8), "RGBA")
def detacher(src, piece, nom, sortie, recolorer=None, sous="", racine=AV_):
    d = json.loads((racine / "armor" / src / f"{piece}.json").read_text()); im = Image.open(racine / d["texture"].split(":")[1]).convert("RGBA"); tw, th = d["texture_size"]; kx, ky = im.width / tw, im.height / th; R = {}
    def cle(x0, y0, x1, y1): r = (math.floor(x0 + 1e-6), math.floor(y0 + 1e-6), math.ceil(x1 - 1e-6), math.ceil(y1 - 1e-6)); R.setdefault(r, None); return r      # cases entières de la texture
    cubes, faces = [], []
    for cs in list(d.get("parts", {}).values()) + list(d.get("slim_parts", {}).values()):
        for c in cs:
            if not c.get("faces"): continue
            x, y, z = c["size"]; u, v = c["uv"]; cubes.append((c, cle(u, v, u + 2 * (x + z), v + y + z)))
    for fs in d.get("faces", {}).values():
        for f in fs: u = f["uv"]; faces.append((f, cle(u[0], u[1], u[0] + u[2], u[1] + u[3]) if len(u) == 4 and u[2] >= 0 and u[3] >= 0 else cle(min(u[0], u[0] + u[2]), min(u[1], u[1] + u[3]), max(u[0], u[0] + u[2]), max(u[1], u[1] + u[3])) if len(u) == 4 else cle(min(u[::2]), min(u[1::2]), max(u[::2]), max(u[1::2]))))
    ks = list(R); garde = [r for r in ks if not any(q != r and q[0] <= r[0] and q[1] <= r[1] and q[2] >= r[2] and q[3] >= r[3] for q in ks)]; ta = [(r[2] - r[0], r[3] - r[1]) for r in garde]
    for W, H in ((8, 8), (16, 8), (16, 16), (32, 16), (32, 32), (64, 32), (64, 64), (128, 64), (128, 128)):
        ou = mo.ranger(ta, W, H, 0)
        if ou is not None: break
    kx, ky = int(kx), int(ky); o = Image.new("RGBA", (W * kx, H * ky), (0, 0, 0, 0)); P = {}
    for r, (x, y) in zip(garde, ou): o.paste(im.crop((r[0] * kx, r[1] * ky, r[2] * kx, r[3] * ky)), (x * kx, y * ky)); P[r] = (x, y)
    def dec(r): g = r if r in P else next(q for q in garde if q[0] <= r[0] and q[1] <= r[1] and q[2] >= r[2] and q[3] >= r[3]); return P[g][0] - g[0], P[g][1] - g[1]
    for c, r in cubes: dx, dy = dec(r); c["uv"] = [c["uv"][0] + dx, c["uv"][1] + dy]
    for f, r in faces: dx, dy = dec(r); u = f["uv"]; f["uv"] = [round(u[0] + dx, 4), round(u[1] + dy, 4), u[2], u[3]] if len(u) == 4 else [round(v + (dx if i % 2 == 0 else dy), 4) for i, v in enumerate(u)]
    tx, ty = W, H; W, H = W * kx, H * ky
    entier = all(float(v).is_integer() for c, _ in cubes for v in c["uv"]); o = recolorer(o) if recolorer else o; tn = f"{nom}_{piece}{sous}"; d["texture"] = f"heraliz_armory:textures/models/armor/{tn}.png"; d["texture_size"] = [int(tx) if float(tx).is_integer() else tx, int(ty) if float(ty).is_integer() else ty]
    (sortie / "armor" / nom).mkdir(parents=True, exist_ok=True); (sortie / "textures/models/armor").mkdir(parents=True, exist_ok=True); o.save(sortie / f"textures/models/armor/{tn}.png", optimize=True); (sortie / "armor" / nom / f"{piece}.json").write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8"); n = sum(len(c["faces"]) for cs in d.get("parts", {}).values() for c in cs) + len(faces); print(f"{nom} {piece} <- {src} : {n} faces, image {W} x {H}, uv {'entiers' if entier else 'DECIMAUX'}, densité {kx:g}"); return n
