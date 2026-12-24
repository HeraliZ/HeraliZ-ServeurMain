"""Fabrique les meubles de la deuxième série : images, modèles OBJ, états de bloc, objets, textes et formes Java.

    MATIERES=<dossier des matières CC0> python modules/monde/outils/meubles2/fabriquer.py [--lots maison,bureau] [--vers DOSSIER]

Sans --vers, écrit dans les ressources du mod (assets/heraliz_decors), les textes (lang) et le tableau de BlocsMeubles2.java.
Avec --vers, écrit seulement les ressources dans DOSSIER/heraliz_decors (aperçus hors du jeu). Affiche les faces de chaque
meuble et refuse les défauts : faces superposées, dépassement de l'encombrement annoncé (identifiants et tailles figés).
"""
import argparse
import importlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import planches  # noqa: E402
from atelier import Meuble, _rot  # noqa: E402
from noms import NOMS  # noqa: E402

MODULE = ICI.parents[1]
ASSETS = MODULE / "src/client/resources/assets/heraliz_decors"
JAVA = MODULE / "src/commun/java/fr/heraliz/decors/BlocsMeubles2.java"
LOTS = ("maison", "bureau", "soins", "magasin")
MOD, SOUS = "heraliz_decors", "meubles2"
# éclats quand on casse le meuble : une image de Minecraft (la planche entière donnerait n'importe quoi)
ECLATS = {"bois": "oak_planks", "metal": "iron_block", "laine": "white_wool", "terre": "terracotta", "plastique": "white_concrete", "verre": "glass"}
Y = {"south": 0, "west": 90, "north": 180, "east": 270}


def construire(lots):
    """[(meuble fini, lot)] et la liste des défauts."""
    out, defauts = [], []
    for lot in lots:
        mod = importlib.import_module(lot)
        for f, a, k in mod.LISTE:
            m = Meuble(*a, **k)
            f(m)
            brut = len(m.faces)
            defauts += m.finir() + m.hors_boite()
            m.brut, m.titre = brut, (f.__doc__ or "").strip().split("\n")[0]
            out.append((m, lot))
    return out, defauts


def affichage(m):
    """Vue dans l'inventaire et en main : meuble entier, centré."""
    p = np.concatenate([f.p for f in m.faces]) / 16
    c, t = (p.min(0) + p.max(0)) / 2 - 0.5, float(np.linalg.norm(p.max(0) - p.min(0)))
    def tr(rx, ry, ech):
        r = (_rot("x", rx) @ _rot("y", ry))[:3, :3]
        d = -(r @ (c * ech)) * 16
        return {"rotation": [rx, ry, 0], "translation": [round(float(min(80, max(-80, v))), 2) for v in d], "scale": [round(ech, 3)] * 3}
    return {"gui": tr(30, 45, 0.98 / t), "ground": tr(0, 0, 0.42 / t), "fixed": tr(0, 0, 0.85 / t), "thirdperson_righthand": tr(75, 45, 0.55 / t),
            "firstperson_righthand": tr(0, 45, 0.62 / t)}


def ecrire(meubles, dossier, lots):
    b, bl, it, tx = dossier / "models/block" / SOUS, dossier / "blockstates", dossier / "models/item", dossier / "textures/block" / SOUS
    for d in (b, bl, it, tx):
        d.mkdir(parents=True, exist_ok=True)
    pl = [planches.commun] + [getattr(importlib.import_module(l), l) for l in lots]
    for p in pl:
        p.peindre(tx / (p.nom + ".png"))
    noms = ["commun"] + list(LOTS)
    ligne = lambda n, k: "newmtl %s\nmap_Kd %s:block/%s/%s\nKa %s\n" % (n + ("_lum" if k else ""), MOD, SOUS, n, "1 1 1" if k else "0 0 0")
    (b / (SOUS + ".mtl")).write_text("".join(ligne(n, k) for n in noms for k in (0, 1)), encoding="utf-8")
    js = lambda f, d: f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for s, e in ECLATS.items():
        js(b / ("vide_%s.json" % s), {"textures": {"particle": "minecraft:block/" + e}})
    for m, _ in meubles:
        (b / (m.nom + ".obj")).write_text(m.obj(SOUS + ".mtl"), encoding="utf-8")
        js(b / (m.nom + ".json"), {"credit": "HeraliZ, meubles de la nouvelle carte", "loader": "forge:obj", "model": "%s:models/block/%s/%s.obj" % (MOD, SOUS, m.nom),
                                   "flip_v": False, "automatic_culling": False, "shade_quads": True, "emissive_ambient": True, "ambientocclusion": False,
                                   "render_type": "minecraft:" + m.rendu, "textures": {"particle": "minecraft:block/" + ECLATS[m.son]}, "display": affichage(m)})
        n, v = m.l * m.h * m.p, {}
        for f, y in Y.items():
            for c in range(n):
                k = "facing=" + f + (",case=%d" % c if n > 1 else "")
                v[k] = {"model": "%s:block/%s/%s" % (MOD, SOUS, m.nom if c == 0 else "vide_" + m.son)}
                if y and c == 0:
                    v[k]["y"] = y
        js(bl / (m.nom + ".json"), {"variants": v})
        js(it / (m.nom + ".json"), {"parent": "%s:block/%s/%s" % (MOD, SOUS, m.nom)})


def textes(meubles):
    """Ajoute les noms dans les trois langues, sans toucher au reste ni aux fins de ligne."""
    for i, langue in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = ASSETS / "lang" / (langue + ".json")
        s = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in s else "\n"
        deja = json.loads(s)
        neuf = [(k, NOMS[m.nom][i]) for m, _ in meubles for k in ("block.%s.%s" % (MOD, m.nom),) if deja.get(k) != NOMS[m.nom][i]]
        for k, v in list(neuf):
            if k in deja:
                s = re.sub(r'("%s"\s*:\s*)"[^"]*"' % re.escape(k), lambda t: t.group(1) + json.dumps(v, ensure_ascii=False), s)
                neuf.remove((k, v))
        if neuf:
            fin = s.rstrip().rfind("}")
            corps = s[:fin].rstrip()
            ind = re.search(r'\n(\s*)"', s).group(1)
            s = corps + "," + nl + ("," + nl).join('%s"%s": %s' % (ind, k, json.dumps(v, ensure_ascii=False)) for k, v in neuf) + nl + s[fin:]
        json.loads(s)
        f.write_bytes(s.encode("utf-8"))


def java(meubles):
    """Tableau des meubles (taille, matière, collisions case par case) entre les deux repères de BlocsMeubles2.java."""
    s = JAVA.read_bytes().decode("utf-8")
    nb = lambda v: "%g" % round(v, 2)
    L = []
    for m, _ in meubles:
        cases = []
        for c in range(m.l * m.h * m.p):
            i, k, j = c % m.l, c // m.l % m.p, c // (m.l * m.p)          # largeur, profondeur, hauteur : même ordre que la classe Meuble
            o = np.array([16 * i, 16 * j, -16 * k])
            l = []
            for b in m.boites:
                lo, hi = np.maximum(np.array(b[:3]) - o, 0), np.minimum(np.array(b[3:]) - o, 16)
                if (hi - lo > 0.05).all():
                    l.append(" ".join(nb(v) for v in (*lo, *hi)))
            cases.append(",".join(l))
        L.append('        m("%s", %d, %d, %d, %s, %d, %s, "%s");' % (m.nom, m.l, m.h, m.p, m.son.upper(), m.lumiere, str(m.traverse).lower(), ";".join(cases)))
    a, z = "        // <meubles>", "        // </meubles>"
    i, j = s.index(a), s.index(z)
    JAVA.write_bytes((s[:s.index("\n", i) + 1] + "\n".join(L) + "\n" + s[j:]).encode("utf-8"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lots", default="")
    p.add_argument("--vers")
    p.add_argument("--seul", default="")
    a = p.parse_args()
    lots = [l for l in (a.lots.split(",") if a.lots else LOTS) if (ICI / (l + ".py")).exists()]
    meubles, defauts = construire(lots)
    if a.seul:
        meubles = [x for x in meubles if x[0].nom in a.seul.split(",")]
    for m, lot in meubles:
        print("%-28s %dx%dx%d  %3d faces (%d cachées retirées)  %s" % (m.nom, m.l, m.h, m.p, len(m.faces), m.brut - len(m.faces), lot))
    for d in defauts:
        print("DÉFAUT", d)
    print("%d meubles, %d faces en tout, %d défaut(s)" % (len(meubles), sum(len(m.faces) for m, _ in meubles), len(defauts)))
    if a.vers:
        ecrire(meubles, Path(a.vers) / MOD, lots)
        return
    ecrire(meubles, ASSETS, lots)
    textes(meubles)
    if JAVA.exists():
        java(meubles)


if __name__ == "__main__":
    main()
