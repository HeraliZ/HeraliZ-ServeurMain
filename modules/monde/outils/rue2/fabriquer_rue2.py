#!/usr/bin/env python3
"""Refait les objets d'industrie, de port, de jardin et de camp de la nouvelle île : images (textures/block/rue2), maillages et modèles
(models/block/rue2), états de bloc, objets, noms (fr, en, ru) et la table BlocsRue2.java. Jamais à la main : changer les programmes de ce dossier.
Mêmes règles que les meubles d'intérieur (modules/monde/outils/meubles, à garder à côté).

    python modules/monde/outils/rue2/fabriquer_rue2.py [familles] [--copie DOSSIER]

familles : usine, quai, jardin... (toutes par défaut) ; --copie : copie des fichiers de ressources, pour l'aperçu de la carte."""
import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outils_rue2  # noqa: E402,F401
import atelier_meubles as A  # noqa: E402
import fabriquer_meubles as F  # noqa: E402

ICI = Path(__file__).resolve().parent
FAMILLES = [("usine", ("energie", "commande"), 512), ("quai", ("usine", "port", "camp"), 512), ("jardin", ("jardin",), 512),
            ("rue", ("signalisation", "rue", "poteaux"), 512), ("desert", ("desert",), 512)]        # image, programmes, taille
JAVA = ICI.parents[1] / "src/commun/java/fr/heraliz/decors/BlocsRue2.java"


def charger(nom):
    """Charge un programme de CE dossier (celui des meubles a des noms voisins)."""
    cle = "rue2_" + nom
    if cle not in sys.modules: d = importlib.util.spec_from_file_location(cle, ICI / f"{nom}.py"); sys.modules[cle] = m = importlib.util.module_from_spec(d); d.loader.exec_module(m)
    return sys.modules[cle]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("familles", nargs="*"); ap.add_argument("--copie", type=Path); a = ap.parse_args(); B, faits, tous = A.ASSETS, [], []
    for q in ("blockstates", "models/block/rue2", "models/item", "textures/block/rue2"): (B / q).mkdir(parents=True, exist_ok=True)
    M = B / "models/block/rue2"
    for image, programmes, taille in FAMILLES:
        avant = set(A.FACES)
        for q in programmes: charger(q)
        L = [A.FACES[n]() for n in A.FACES if n not in avant]; tous += L
        if a.familles and image not in a.familles: continue
        P = A.Planche(image, L, taille).peindre(); t = "heraliz_decors:block/rue2/" + image
        f = B / f"textures/block/rue2/{image}.png"; Image.fromarray(P.img, "RGBA").save(f, optimize=True); faits.append(f); f = M / f"{image}.mtl"; F.ecrire(f, F.MTL.format(t=t)); faits.append(f)
        print(f"[rue2] {image} : {len(L)} objets, image {taille} x {taille} remplie à {P.plein:.0%} (finesse x {P.k:.2f})")
        for m in L:
            F.ecrire(M / f"{m.nom}.obj", m.obj(image).replace("outils/meubles", "outils/rue2")); troue = any((P.img[f.source.y:f.source.y + f.source.ph, f.source.x:f.source.x + f.source.pw, 3] < 128).any() for f in m.faces)
            F.ecrire(M / f"{m.nom}.json", json.dumps({"loader": "forge:obj", "model": f"heraliz_decors:models/block/rue2/{m.nom}.obj", "flip_v": False, "automatic_culling": m.cases[0] == 1, "shade_quads": True, "emissive_ambient": True,
                                                      "ambientocclusion": False, "render_type": "minecraft:cutout_mipped" if troue else "minecraft:solid", "textures": {"particle": F.PARTICULE[m.matiere]}}, indent=1) + "\n")
            n = m.cases[0] * m.cases[1] * m.cases[2]; v = {}
            for c in range(n):
                for fa, y in F.ANGLE.items(): q = {"model": f"heraliz_decors:block/rue2/{m.nom}" if c == 0 else f"heraliz_decors:block/rue2/vide_{m.matiere}"}; q.update({"y": y} if y and c == 0 else {}); v[(f"case={c}," if n > 1 else "") + f"facing={fa}"] = q
            F.ecrire(B / f"blockstates/{m.nom}.json", json.dumps({"variants": v}, indent=1) + "\n"); F.ecrire(B / f"models/item/{m.nom}.json", json.dumps({"parent": f"heraliz_decors:block/rue2/{m.nom}", "display": F.affichage(m)}, indent=1) + "\n")
            faits += [M / f"{m.nom}.obj", M / f"{m.nom}.json", B / f"blockstates/{m.nom}.json", B / f"models/item/{m.nom}.json"]
    for q in sorted({m.matiere for m in tous if m.cases[0] * m.cases[1] * m.cases[2] > 1}): faits.append(M / f"vide_{q}.json"); F.ecrire(faits[-1], json.dumps({"textures": {"particle": F.PARTICULE[q]}, "elements": []}) + "\n")
    java(tous); langues(tous, B)
    if a.copie:
        for f in faits: c = a.copie / f.relative_to(B); c.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, c)
    print("[rue2]", len(tous), "objets,", sum(m.compte() for m in tous), "faces"); return tous


def langues(L, B):
    """Noms dans les trois langues, rangés après ceux du premier objet de décor (jamais à la fin du fichier : les autres ajouts s'y font)."""
    for k, code in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = B / f"lang/{code}.json"; t = f.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"; d = json.loads(t); ligne = lambda c, v: " " + json.dumps(c, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False) + ","
        l = t.split(nl); ici = 1 + next(i for i, q in enumerate(l) if '"block.heraliz_decors.' in q)
        for m in L:
            c = f"block.heraliz_decors.{m.nom}"
            if c in d: l = [q[:q.index(":")] + ": " + json.dumps(m.noms[k], ensure_ascii=False) + ("," if q.rstrip().endswith(",") else "") if q.strip().startswith(json.dumps(c) + ":") else q for q in l]
            else: l.insert(ici, ligne(c, m.noms[k]))
            ici = 1 + next(i for i, q in enumerate(l) if q.strip().startswith(json.dumps(c) + ":"))
        t = nl.join(l); json.loads(t); f.write_bytes(t.encode("utf-8"))


def java(L):
    """Table des objets dans BlocsRue2.java, entre les deux repères."""
    t = JAVA.read_text(encoding="utf-8"); a, b = "        // <objets>\n", "        // </objets>\n"; nb = lambda v: ("%.2f" % v).rstrip("0").rstrip("."); M = []
    for m in L:
        q = ";".join(",".join(" ".join(nb(v) for v in c) for c in case) for case in F.boites_par_case(m)); M.append('        o("%s", %d, %d, %d, %s, %d, %s, "%s");\n' % (m.nom, *m.cases, m.matiere.upper(), m.lum, "true" if m.traversable else "false", q))
    i, j = t.index(a) + len(a), t.index(b); F.ecrire(JAVA, t[:i] + "".join(M) + t[j:])


if __name__ == "__main__":
    main()
