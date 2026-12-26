#!/usr/bin/env python3
"""Fabrique les soldats d'événement : un seul modèle par soldat (tenue, cagoule et regard réunis), de près et de loin, et son image.

    python modules/evenements/outils/soldats/fabriquer_soldats.py [--vers DOSSIER]

Volumes et dessin : uniforme.py, avec les patrons des tenues des joueurs. Version de loin : modules/equipement/outils/tenues_loin.py. Sorties :
assets/heraliz_evenements/soldats/<nom>.bin (« HZS1 », puis de près et de loin, pour chacune des six parties du corps : nombre de faces, puis quatre sommets de
huit nombres par face : place en blocs dans le repère de la partie, image, normale) et textures/entity/soldat/<nom>.png. Demande numpy et Pillow."""
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import uniforme  # noqa: E402  (ajoute aussi le dossier des tenues des joueurs)
import fabriquer  # noqa: E402  (tenues des joueurs : même écriture des pièces)

EQ = Path(fabriquer.__file__).resolve().parents[1]
RES = ICI.parents[1] / "src/client/resources/assets/heraliz_evenements"
PARTIES = ("head", "body", "right_arm", "left_arm", "right_leg", "left_leg")
PIECES = ("feet", "legs", "chest", "hands", "knees", "vest", "face", "head")


class _Module:
    def __init__(self, f):
        self.tenue = lambda D: f()


def main():
    a = sys.argv[1:]
    res = Path(a[1]).resolve() if a[:1] == ["--vers"] else RES
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        for nom, f in uniforme.TENUES.items():
            sys.modules["soldat_" + nom] = _Module(f)
            fabriquer.exporter("soldat_" + nom, tmp)
        noms = ["soldat_" + n for n in uniforme.TENUES]
        subprocess.run([sys.executable, str(EQ / "tenues_loin.py"), ",".join(noms), "--source", str(tmp), "--sortie", str(tmp)], check=True)
        for nom in uniforme.TENUES:
            L = [{p: [] for p in PARTIES}, {p: [] for p in PARTIES}]
            for piece in PIECES:
                g = tmp / f"armor/soldat_{nom}/{piece}.json"
                if not g.exists():
                    continue
                j = json.loads(g.read_text())
                W, H = j["texture_size"]
                for partie, l in j["faces"].items():
                    for q in l:
                        v = np.array(q["v"], float).reshape(4, 3) / 16
                        u = np.array(q["uv"], float)
                        u = u.reshape(4, 2) if len(u) == 8 else np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])])
                        n = np.array(q["n"], float).reshape(4, 3) if "n" in q else None
                        if n is None:
                            m = -(np.cross(v[1] - v[0], v[3] - v[0]) + np.cross(v[3] - v[2], v[1] - v[2]))
                            n = np.tile(m / max(np.linalg.norm(m), 1e-9), (4, 1))
                        if np.dot(np.cross(v[2] - v[0], v[3] - v[1]), n.mean(0)) < 0:       # bord dans le sens de la normale : le jeu ne dessine pas le dos
                            v, u, n = v[::-1], u[::-1], n[::-1]
                        s = np.concatenate([v, u / (W, H), n], 1).astype("<f4").tobytes()
                        if not q.get("loin"):
                            L[0][partie].append(s)
                        if not q.get("detail"):
                            L[1][partie].append(s)
            b = b"HZS1" + b"".join(struct.pack("<i", len(e[p])) + b"".join(e[p]) for e in L for p in PARTIES)
            (res / "soldats").mkdir(parents=True, exist_ok=True)
            (res / "textures/entity/soldat").mkdir(parents=True, exist_ok=True)
            (res / f"soldats/{nom}.bin").write_bytes(b)
            im = Image.open(tmp / f"textures/models/armor/soldat_{nom}.png").convert("RGBA")
            im.save(res / f"textures/entity/soldat/{nom}.png", optimize=True)
            print(f"[soldats] {nom:8s} de pres {sum(map(len, L[0].values()))} faces, de loin {sum(map(len, L[1].values()))}, image {im.size}, {len(b)} + "
                  f"{(res / f'textures/entity/soldat/{nom}.png').stat().st_size} octets", flush=True)


if __name__ == "__main__":
    main()
