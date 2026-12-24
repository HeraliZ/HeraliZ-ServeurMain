#!/usr/bin/env python3
"""Refait les meubles de la nouvelle île : images (textures/block/meubles), maillages et modèles (models/block/meubles), états de bloc, objets,
noms (fr, en, ru) et la table BlocsMeubles.java (cases, matière, lumière, boîtes de collision). Jamais à la main : changer les programmes de ce dossier.

    python modules/monde/outils/meubles/fabriquer_meubles.py [--familles cuisine,salon] [--copie DOSSIER]
    (--familles : ne repeint que ces familles ; --copie : copie des fichiers de ressources, pour l'aperçu de la carte)"""
import argparse
import importlib
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atelier_meubles as A  # noqa: E402

FAMILLES = [("bureau", ("bureau", "archives"), 512), ("serveurs", ("serveurs", "plafond"), 512), ("cuisine", ("cuisine", "bain"), 512), ("salon", ("salon",), 512),
            ("etageres_1", ("etageres",), 512, ("etagere_militaire", "etagere_medicale", "etagere_garage", "etagere_conserves")), ("etageres_2", ("etageres",), 512)]
# image, programmes (les meubles d'une famille partagent leurs pièces), taille, début des noms (si le programme se partage entre plusieurs images)
JAVA = A.ICI.parents[1] / "src/commun/java/fr/heraliz/decors/BlocsMeubles.java"
PARTICULE = {"bois": "minecraft:block/oak_planks", "metal": "minecraft:block/iron_block", "carton": "minecraft:block/barrel_side", "tissu": "minecraft:block/gray_wool", "faience": "minecraft:block/quartz_block_side", "platre": "minecraft:block/white_concrete"}
ANGLE = {"south": 0, "west": 90, "north": 180, "east": 270}
MTL = "newmtl corps\nmap_Kd {t}\nKa 0 0 0\nnewmtl lumiere\nmap_Kd {t}\nKa 1 1 1\n"


def ecrire(p, t):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(t.encode("utf-8"))


def boites_par_case(m):
    """Boîtes de collision de chaque case (points de la case), dans l'ordre hauteur, profondeur, largeur."""
    L, H, P = m.cases; out = []
    for j in range(H):
        for k in range(P):
            for i in range(L):
                o = np.array([16 * i, 16 * j, 16 * (P - 1 - k)] * 2, float); c = []
                for b in m.boites:
                    q = np.clip(np.array(b) - o, 0, 16)
                    if (q[3:] - q[:3] > 0.05).all(): c.append(tuple(round(float(v), 2) for v in q))
                out.append(c)
    return out


def affichage(m):
    """Vues de l'objet : trois quarts dans l'inventaire, à la bonne taille quel que soit l'encombrement."""
    P = np.concatenate([m.coins(f)[0] for f in m.faces]) / 16; P[:, 2] += 1 - m.cases[2]; lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; net = lambda v: [round(float(x), 3) + 0.0 for x in v]
    def vue(rx, ry, cible, haut=0.0):
        a, b = math.radians(rx), math.radians(ry); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); R = X @ Y
        q = (P - c) @ R.T; s = min(4.0, cible / max(np.ptp(q[:, 0]), np.ptp(q[:, 1]), 0.05)); m0 = (q.max(0) + q.min(0)) / 2; t = -(R @ (c - 0.5)) * s - np.array([m0[0], m0[1], 0]) * s
        return {"rotation": [rx, ry, 0], "translation": net(np.clip(t * 16 + np.array([0, haut, 0]), -80, 80)), "scale": net([s] * 3)}
    g = vue(24, 32, 0.94); main = vue(10, 45, 0.55, 2); pers = vue(0, 45, 0.62, 2)
    return {"gui": g, "ground": vue(0, 0, 0.45, 1), "fixed": vue(0, 180, 0.9), "thirdperson_righthand": main, "thirdperson_lefthand": main, "firstperson_righthand": pers, "firstperson_lefthand": pers}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--copie", type=Path); ap.add_argument("--familles", default=""); a = ap.parse_args(); B, faits, tables = A.ASSETS, [], []
    for q in ("blockstates", "models/block/meubles", "models/item", "textures/block/meubles"): (B / q).mkdir(parents=True, exist_ok=True)
    for q in PARTICULE: faits.append(B / f"models/block/meubles/vide_{q}.json"); ecrire(faits[-1], json.dumps({"textures": {"particle": PARTICULE[q]}, "elements": []}) + "\n")
    pris = set()
    for image, programmes, taille, *debut in FAMILLES:
        for q in programmes: importlib.import_module(q)
        noms = [n for n in A.FACES if n not in pris and (not debut or n.startswith(debut[0]))]; pris |= set(noms); L = [A.FACES[n]() for n in noms]
        if a.familles and image not in a.familles.split(","): tables += L; continue
        P = A.Planche(image, L, taille).peindre(); t = "heraliz_decors:block/meubles/" + image
        f = B / f"textures/block/meubles/{image}.png"; Image.fromarray(P.img, "RGBA").save(f, optimize=True); faits.append(f); f = B / f"models/block/meubles/{image}.mtl"; ecrire(f, MTL.format(t=t)); faits.append(f)
        trous = (P.img[..., 3] < 128).any(); print(f"[meubles] {image} : {len(L)} meubles, image {taille} x {taille} remplie à {P.plein:.0%} (finesse x {P.k:.2f})")
        for m in L:
            d = B / "models/block/meubles"; ecrire(d / f"{m.nom}.obj", m.obj(image)); troue = any((P.img[f.source.y:f.source.y + f.source.ph, f.source.x:f.source.x + f.source.pw, 3] < 128).any() for f in m.faces)
            ecrire(d / f"{m.nom}.json", json.dumps({"loader": "forge:obj", "model": f"heraliz_decors:models/block/meubles/{m.nom}.obj", "flip_v": False, "automatic_culling": m.cases[0] == 1, "shade_quads": True, "emissive_ambient": True,
                                                   "ambientocclusion": False, "render_type": "minecraft:cutout_mipped" if troue else "minecraft:solid", "textures": {"particle": PARTICULE[m.matiere]}}, indent=1) + "\n")
            n = m.cases[0] * m.cases[1] * m.cases[2]; v = {}
            for c in range(n):
                for fa, y in ANGLE.items(): q = {"model": f"heraliz_decors:block/meubles/{m.nom}" if c == 0 else f"heraliz_decors:block/meubles/vide_{m.matiere}"}; q.update({"y": y} if y and c == 0 else {}); v[(f"case={c}," if n > 1 else "") + f"facing={fa}"] = q
            ecrire(B / f"blockstates/{m.nom}.json", json.dumps({"variants": v}, indent=1) + "\n"); ecrire(B / f"models/item/{m.nom}.json", json.dumps({"parent": f"heraliz_decors:block/meubles/{m.nom}", "display": affichage(m)}, indent=1) + "\n")
            faits += [d / f"{m.nom}.obj", d / f"{m.nom}.json", B / f"blockstates/{m.nom}.json", B / f"models/item/{m.nom}.json"]; tables.append(m)
    java(tables); langues(tables, B)
    if a.copie:
        for f in faits: c = a.copie / f.relative_to(B); c.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, c)
    print("[meubles]", len(tables), "meubles,", sum(m.compte() for m in tables), "faces"); return tables


def java(L):
    """Table des meubles dans BlocsMeubles.java, entre les deux repères."""
    if not JAVA.exists(): return
    t = JAVA.read_text(encoding="utf-8"); a, b = "        // <meubles>\n", "        // </meubles>\n"; nb = lambda v: ("%.2f" % v).rstrip("0").rstrip("."); M = []
    for m in L:
        q = ";".join(",".join(" ".join(nb(v) for v in c) for c in case) for case in boites_par_case(m)); M.append('        m("%s", %d, %d, %d, %s, %d, %s, "%s");\n' % (m.nom, *m.cases, m.matiere.upper(), m.lum, "true" if m.traversable else "false", q))
    i, j = t.index(a) + len(a), t.index(b); ecrire(JAVA, t[:i] + "".join(M) + t[j:])


def langues(L, B):
    for k, code in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = B / f"lang/{code}.json"; t = f.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"; d = json.loads(t); neuf = [(f"block.heraliz_decors.{m.nom}", m.noms[k]) for m in L if d.get(f"block.heraliz_decors.{m.nom}") != m.noms[k]]
        for c, v in list(neuf):
            if c in d: t = t.replace(json.dumps(c, ensure_ascii=False) + ": " + json.dumps(d[c], ensure_ascii=False), json.dumps(c, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)); neuf.remove((c, v))
        if neuf: i = t.rstrip().rindex("}"); corps = t[:i].rstrip(); t = corps + "," + nl + ("," + nl).join(" " + json.dumps(c, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False) for c, v in neuf) + nl + t[i:]
        json.loads(t); f.write_bytes(t.encode("utf-8"))


if __name__ == "__main__":
    main()
