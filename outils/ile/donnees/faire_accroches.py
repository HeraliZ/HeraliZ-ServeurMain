#!/usr/bin/env python3
"""Forme de chaque état de bloc posé sur l'île, pour accroches.py : donnees/accroches.json.

    python donnees/faire_accroches.py <dossier qui contient region/> [autres états…]

À relancer sur un PC d'atelier (il lui faut les modèles du jeu et de nos mods, comme apercu.py) quand un bloc nouveau est posé sur la carte."""
import base64
import io
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ICI), "outils"]
import numpy as np  # noqa: E402
import apercu as AP  # noqa: E402
import accroches as AC  # noqa: E402
import carte_monde as cm  # noqa: E402


def points(e):
    """Points de la surface du modèle, en seizièmes de bloc ; None : pas de modèle."""
    l = []
    for v in AP._variantes(AP.pile(), e):
        for _, q in v[:1]:
            if q["model"].startswith("@prevu:"):
                return None
            l += AP._cuire(AP.pile(), q["model"], q.get("x", 0), q.get("y", 0), brut=True)
    out = []
    for q in l:
        p = np.asarray(q.p, float) * 16
        a, b = max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[3])), max(np.linalg.norm(p[3] - p[0]), np.linalg.norm(p[2] - p[1]))
        u, w = np.meshgrid(np.linspace(0, 1, min(160, int(a / .7) + 2)), np.linspace(0, 1, min(160, int(b / .7) + 2)))
        u, w = u.reshape(-1, 1), w.reshape(-1, 1)
        out.append(p[0] * (1 - u) * (1 - w) + p[1] * u * (1 - w) + p[2] * u * w + p[3] * (1 - u) * w)
    return np.concatenate(out) if out else None


def masque(q):
    """Cases de 2 points d'une face (deux colonnes, 0 à 16), épaissies d'une case."""
    m = np.zeros((10, 10), bool)
    i = np.clip((q / 2).astype(int), 0, 7) + 1
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            m[i[:, 0] + a, i[:, 1] + b] = True
    return np.packbits(m[1:9, 1:9].reshape(-1)).view(">u8")[0]


def forme(p):
    pres, ras, sort, loin, coin = np.zeros(6, np.uint64), np.zeros(6, np.uint64), np.zeros(6, np.uint64), np.zeros(6, np.uint64), np.zeros(12, np.uint8)
    for f, d in enumerate(AC.FACES):
        k = next(i for i in range(3) if d[i])
        o = [i for i in range(3) if i != k]
        h = 16 - p[:, k] if d[k] > 0 else p[:, k]                      # distance à la face
        dans = ((p[:, o] > -2) & (p[:, o] < 18)).all(1)
        for t, m in ((pres, (h < 2.6) & (h > -4)), (ras, (h < .9) & (h > -4)), (sort, (h < -.9) & (h > -9)), (loin, (h < 7) & (h > -4))):
            q = p[dans & m][:, o]
            if len(q):
                t[f] = masque(q)
    for f, d in enumerate(AC.ARETES):
        o = next(i for i in range(3) if not d[i])
        m = np.ones(len(p), bool)
        for i in range(3):
            if d[i]:
                m &= (16 - p[:, i] if d[i] > 0 else p[:, i]) < 1.7
        q = p[m & (p[:, o] > -1) & (p[:, o] < 17), o]
        for i in np.unique(np.clip((q / 2).astype(int), 0, 7)).tolist():
            for j in (i - 1, i, i + 1):
                if 0 <= j < 8:
                    coin[f] |= np.uint8(1 << j)
    i = np.floor(p).astype(int)
    i = np.where(p == 16, 15, i)
    i = i[((i >= 0) & (i < 16)).all(1)]
    g = np.zeros((16, 16, 16), bool)
    g[i[:, 1], i[:, 2], i[:, 0]] = True
    return pres, ras, sort, loin, coin, np.packbits(g.reshape(-1))


def main():
    noms = set(sys.argv[2:])
    for f in sorted((Path(sys.argv[1]) / "region").glob("*.mca")):
        noms |= set(AC.lire(cm, f)[1])
    from itertools import product
    from blocs import DEFS, ecrire
    for n, d in DEFS.items():                                          # les pièces que asseoir.py pose ou tourne lui-même
        if any(k in n for k in (":poutre_pente_", ":treillis_pente_", ":cable_pente", ":passerelle_", "s:conduit")) or n == "minecraft:chain" or n.endswith(("_slab", "_dalle")):
            p = {k: (["false"] if k == "waterlogged" else v) for k, v in d["p"].items()}
            noms |= {ecrire(n, dict(zip(p, v))) for v in product(*p.values())}
    noms = sorted(n for n in noms if n not in AC.AIR and not n.startswith("heraliz_decors:arbre_"))
    N, F, rate = [], [], {}
    for e in noms:
        try:
            p = points(e)
        except Exception as ex:                                        # noqa: BLE001
            p = None
            rate[e.split("[")[0]] = str(ex)[:80]
        if p is None or not len(p):
            continue
        N.append(e)
        F.append(forme(p))
    b = io.BytesIO()
    np.savez_compressed(b, **{k: np.array([f[i] for f in F]) for i, k in enumerate(("pres", "ras", "sort", "loin", "coin", "grille"))})
    (ICI / "donnees/accroches.json").write_text(json.dumps({"noms": N, "formes": base64.b64encode(b.getvalue()).decode()}, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(noms), "états sur l'île,", len(N), "formes,", len(rate), "modèles illisibles", list(rate.items())[:6])


if __name__ == "__main__":
    main()
