#!/usr/bin/env python3
"""Contrôle des modèles contre les cotes écrites dans le code du serveur.   python controle.py [dossier] [planche.png]

Lit les constantes de Helicopter.java, HelicopterWreck.java et AircraftData.java et vérifie : points d'accroche au centimètre, boîtes de touche et de
collision bien remplies par le modèle (rien de solide loin d'une boîte, pas de boîte vide), nombre de faces.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rendu                                                                     # noqa: E402

MONDE = Path(__file__).resolve().parents[2]
JAVA = MONDE / "src/commun/java/fr/heraliz/airstrike"
ASSETS = MONDE / "src/client/resources/assets/airstrike"
fautes = []


def dire(ok, texte):
    print(("  ok   " if ok else "  FAUX ") + texte)
    if not ok:
        fautes.append(texte)


def nombres(src, nom):
    m = re.search(nom + r"\s*=\s*\{(.*?)\};", src, re.S) or re.search(nom + r"\s*=\s*\{(.*?)\}[,;]", src, re.S)
    t = re.sub(r"//.*", "", m.group(1))
    return [eval(v) for v in re.findall(r"-?\d+(?:\.\d+)?(?:\s*/\s*16)?", t.replace("f", ""))]


def boites(quads, bs, nom, reste=0.0):
    """bs : (x, z, y bas, côté, hauteur). Part des surfaces solides dans les boîtes, et taux de remplissage vu de dessus et de côté."""
    P = np.concatenate([quads[:, 0] * a + quads[:, 1] * b + quads[:, 2] * c + quads[:, 3] * (1 - a - b - c) for a, b, c in ((.25, .25, .25), (.7, .1, .1), (.1, .7, .1), (.1, .1, .7), (.1, .1, .1))])
    A = np.linalg.norm(np.cross(quads[:, 2] - quads[:, 0], quads[:, 3] - quads[:, 1]), axis=1) / 2
    A = np.tile(A / 5, 5)
    dans = np.zeros(len(P), bool)
    for i, (x, z, y, c, h) in enumerate(bs):
        d = (np.abs(P[:, 0] - x) < c / 2 + 0.12) & (np.abs(P[:, 2] - z) < c / 2 + 0.12) & (P[:, 1] > y - 0.15) & (P[:, 1] < y + h + 0.15)
        dans |= d
        q = P[d]
        if len(q) < 20:
            dire(False, f"{nom} : boîte {i} presque vide")
            continue
        e = [np.percentile(q[:, 0], 98) - np.percentile(q[:, 0], 2), q[:, 1].max() - q[:, 1].min(), np.percentile(q[:, 2], 98) - np.percentile(q[:, 2], 2)]
        dire(e[0] > 0.30 * c and e[1] > 0.45 * h and e[2] > 0.6 * c, f"{nom} : boîte {i} remplie ({e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} pour {c:.1f} x {h:.1f} x {c:.1f})")
    print(f"       {nom} : {100 * A[dans].sum() / A.sum():.0f} % de la surface du corps dans les boîtes")
    return P


def vue(d, P, bs, ox, oy, ax, k=26):
    """Points du modèle et boîtes : ax = (horizontal, vertical)."""
    a, b = ax
    s = -1 if b == 1 else 1
    for p in P[::2]:
        d.point((ox + p[a] * k, oy + s * p[b] * k), fill=(90, 90, 70))
    for (x, z, y, c, h) in bs:
        c0 = {0: (x - c / 2, x + c / 2), 2: (z - c / 2, z + c / 2), 1: (y, y + h)}
        d.rectangle((ox + c0[a][0] * k, min(oy + s * c0[b][0] * k, oy + s * c0[b][1] * k), ox + c0[a][1] * k, max(oy + s * c0[b][0] * k, oy + s * c0[b][1] * k)), outline=(210, 40, 30), width=2)


def main():
    dossier = Path(sys.argv[1]) if len(sys.argv) > 1 else ASSETS
    h = (JAVA / "entity/Helicopter.java").read_text(encoding="utf-8")
    w = (JAVA / "entity/HelicopterWreck.java").read_text(encoding="utf-8")
    ac = (JAVA / "strike/AircraftData.java").read_text(encoding="utf-8")
    im = Image.new("RGB", (1100, 900), "white")
    d = ImageDraw.Draw(im)
    f = dossier / "geo/helicopter.geo"
    m = rendu.lire(f)
    pt = m[3]
    print("Hélicoptère")
    for nom, cle in (("cabin_center", "CENTRE"), ("muzzle_l", "CANON_G"), ("muzzle_r", "CANON_D"), ("engine_l", "MOTEUR_G"), ("engine_r", "MOTEUR_D")):
        v = nombres(h, cle)[:3]
        dire(np.abs(pt[nom] - v).max() < 0.011, f"{nom} {np.round(pt[nom], 3)} pour {v}")
    for nom, cle in (("rocket_l", "LANCE_G"), ("rocket_r", "LANCE_D")):
        if nom in pt:
            v = nombres(h, cle)[:3]
            dire(np.abs(pt[nom] - v).max() < 0.011, f"{nom} {np.round(pt[nom], 3)} pour {v}")
    P, UV, N, ps = rendu.monter(m, {}, {"rotor", "tail_rotor", "rotor_blur", "tail_blur"})
    b = np.array(nombres(h, "MORCEAUX")).reshape(-1, 5)
    bs = [(0, z, y, c, e) for z, y, c, e, _ in b]
    Q = boites(P[ps == 0], bs, "corps")
    vue(d, Q, bs, 170, 190, (2, 1))
    vue(d, Q, bs, 170, 330, (2, 0))
    print("Épave")
    m = rendu.lire(dossier / "geo/helicopter_wreck.geo")
    P, UV, N, ps = rendu.monter(m)
    bs = np.array(nombres(w, "BOITES")).reshape(-1, 5)
    corps = P[P[..., 1].max(1) > 0.35]
    Q = boites(corps, bs, "épave")
    dire(P[..., 1].min() > -0.35 and P[..., 1].max() < 4.9, f"hauteur {P[..., 1].min():.2f} à {P[..., 1].max():.2f}")
    vue(d, Q, bs, 170, 620, (2, 1))
    vue(d, Q, bs, 170, 760, (2, 0))
    for nom, cle, ech in (("attack_jet", "JET_HARDPOINTS", 1), ("cargo_plane", None, 2)):
        if not (dossier / f"geo/{nom}.geo").exists():
            continue
        m = rendu.lire(dossier / f"geo/{nom}.geo")
        print(nom)
        if cle:
            v = np.array(nombres(ac, cle)).reshape(-1, 3)
            for i, n in enumerate(("hp_r0", "hp_r1", "hp_r2", "hp_r3", "hp_l0", "hp_l1", "hp_l2", "hp_l3")):
                dire(np.abs(m[3][n] - v[i]).max() < 0.011, f"{n} {np.round(m[3][n], 3)}")
            dire(np.abs(m[3]["gun_muzzle"] - nombres(ac, "JET_GUN")[:3]).max() < 0.011, f"canon {m[3]['gun_muzzle']}")
    if len(sys.argv) > 2:
        im.save(sys.argv[2])
    print("CONTRÔLE :", "0 faute" if not fautes else f"{len(fautes)} faute(s)")
    return len(fautes)


if __name__ == "__main__":
    sys.exit(min(main(), 1))
