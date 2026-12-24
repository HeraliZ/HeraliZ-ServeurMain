"""Écrit une tenue au format du jeu : armor/<nom>/<pièce>.json et textures/models/armor/<nom>.png.   python exporter.py <nom> <dossier « assets/heraliz_armory »>"""
import importlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
PIV = {"head": (0, 0, 0), "body": (0, 0, 0), "right_arm": (-5, 2, 0), "left_arm": (5, 2, 0), "right_leg": (-1.9, 12, 0), "left_leg": (1.9, 12, 0)}
# volumes de base (sans aucune face) : le jeu y lit l'épaisseur du haut pour poser une ghillie ou un brassard par-dessus
MESURES = {"chest": {"body": [-4.55, 0.0, -2.62, 9.1, 13.1, 5.24], "right_arm": [-3.45, -2.0, -2.42, 4.6, 10.5, 4.84], "left_arm": [-1.15, -2.0, -2.42, 4.6, 10.5, 4.84]},
           "legs": {"right_leg": [-2.46, -0.2, -2.42, 4.4, 7.6, 4.84], "left_leg": [-1.94, -0.2, -2.42, 4.4, 7.6, 4.84]}}


def exporter(nom, racine):
    o = importlib.import_module(nom).tenue(8)
    o.reserve = 128
    Q = o.quads()
    H, W = o.image.shape[:2]
    racine = Path(racine)
    f = racine / f"textures/models/armor/{nom}.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(o.image).save(f, optimize=True)
    P = {}
    for (q, n, u, verre, partie), item in zip(Q, o.items):
        n = np.broadcast_to(n, (4, 3))
        pv = PIV[partie]
        i = [0, 3, 2, 1]                                                            # haut gauche, haut droite, bas droite, bas gauche : le sens du jeu
        v = np.stack([-q[i, 0] - pv[0], 24 - q[i, 1] - pv[1], q[i, 2] - pv[2]], 1)
        m = np.stack([-n[i, 0], -n[i, 1], n[i, 2]], 1)
        d = {"name": f"{item}_{len(P.get(item, {}).get(partie, []))}", "v": [round(float(x), 3) for x in v.ravel()], "uv": [round(float(x), 2) for x in (u[i] * (W, H)).ravel()], "n": [round(float(x), 3) for x in m.ravel()]}
        if verre:
            d["verre"] = True
        P.setdefault(item, {}).setdefault(partie, []).append(d)
    for item, faces in P.items():
        verre = any(d.pop("verre", False) for l in faces.values() for d in l)
        j = {"texture": f"heraliz_armory:textures/models/armor/{nom}.png", "texture_size": [W, H],
             "parts": {k: [{"name": "mesure", "uv": [0, 0], "from": b[:3], "size": b[3:], "faces": []}] for k, b in MESURES.get(item, {}).items()}, "slim_parts": {}, "faces": faces}
        if verre:
            j["translucent"] = True
        if item in ("head", "face"):
            j["hide_hat"] = True
        g = racine / f"armor/{nom}/{item}.json"
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(json.dumps(j, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(nom, {k: sum(len(l) for l in v.values()) for k, v in P.items()}, (W, H), f.stat().st_size // 1024, "Ko")


if __name__ == "__main__":
    exporter(sys.argv[1], sys.argv[2])
