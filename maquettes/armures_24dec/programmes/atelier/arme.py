"""Arme du jeu (modèle Bedrock simplifié de TaCZ) lue pour les planches : pavés, rotations d'os, une texture."""
import json, math
from pathlib import Path
import numpy as np
from coupe import rot, norm
TZ = Path("DEPOT/serveur/tacz/heraliz_1_base_tacz/assets/tacz")
def lire(nom, dossier="lod", sauf=("camera", "762", "bullet", "flash", "shell")):
    """Facettes (points n x 4 x 3 en px, y vers le haut, x comme Bedrock), uv 0..1."""
    j = json.loads((TZ / f"geo_models/gun/{dossier}/{nom}.json").read_text()); g = j["minecraft:geometry"][0]; W, H = g["description"]["texture_width"], g["description"]["texture_height"]; B = {b["name"]: b for b in g["bones"]}; Q, U = [], []
    def mats(n):
        L = []
        while n: b = B[n]; L.append((np.array(b.get("pivot", (0, 0, 0)), float), b.get("rotation", (0, 0, 0)))); n = b.get("parent")
        return L
    R = lambda r: rot(0, 0, r[2]) @ rot(0, -r[1], 0) @ rot(-r[0], 0, 0)
    for b in g["bones"]:
        if any(s in b["name"] for s in sauf): continue
        M = mats(b["name"])
        for c in b.get("cubes", []):
            o, s = np.array(c["origin"], float) - c.get("inflate", 0), np.array(c["size"], float) + 2 * c.get("inflate", 0); a, z = o, o + s; F_ = {"north": [(z[0], z[1], a[2]), (a[0], z[1], a[2]), (a[0], a[1], a[2]), (z[0], a[1], a[2])], "south": [(a[0], z[1], z[2]), (z[0], z[1], z[2]), (z[0], a[1], z[2]), (a[0], a[1], z[2])], "east": [(z[0], z[1], z[2]), (z[0], z[1], a[2]), (z[0], a[1], a[2]), (z[0], a[1], z[2])], "west": [(a[0], z[1], a[2]), (a[0], z[1], z[2]), (a[0], a[1], z[2]), (a[0], a[1], a[2])], "up": [(a[0], z[1], a[2]), (z[0], z[1], a[2]), (z[0], z[1], z[2]), (a[0], z[1], z[2])], "down": [(a[0], a[1], z[2]), (z[0], a[1], z[2]), (z[0], a[1], a[2]), (a[0], a[1], a[2])]}
            uv = c["uv"]
            for f, q in F_.items():
                if f not in uv: continue
                (u, v), (us, vs) = uv[f]["uv"], uv[f].get("uv_size", (0, 0)); q = np.array(q, float)
                if "rotation" in c: pv = np.array(c.get("pivot", (0, 0, 0)), float); q = (q - pv) @ R(c["rotation"]).T + pv
                for pv, r in M:
                    if any(r): q = (q - pv) @ R(r).T + pv
                Q.append(q); U.append(np.array([(u, v), (u + us, v), (u + us, v + vs), (u, v + vs)]) / (W, H))
    return np.array(Q), np.array(U)
if __name__ == "__main__":
    import sys; sys.argv = ["x"]
    from planche_dz import *
    L = ("ak47", "m249", "rpk"); W, H = 460, 260; im = Image.new("RGB", (W * 3, H * len(L)))
    for k, n in enumerate(L):
        Q, U = lire(n); tex = image(TZ / f"textures/gun/lod/{n}.png"); sc = Scene()
        for q, u in zip(Q, U): m = -np.cross(q[1] - q[0], q[3] - q[0]); sc.add(q * (1, 1, 1), u, np.repeat((m / (np.linalg.norm(m) + 1e-9))[None], 4, 0) * -1, tex)
        c = (Q.min((0, 1)) + Q.max((0, 1))) / 2; sc.v = [v - c for v in sc.v]
        for i, a in enumerate((0, 90, 60)): im.paste(jour(sc, W, H, a, 0, 28), (i * W, k * H))
        print(n, len(Q), c, Q.min((0, 1)), Q.max((0, 1)))
    im.save(S5 / "z_armes.png")
