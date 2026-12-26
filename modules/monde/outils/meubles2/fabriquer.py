"""Fabrique les meubles de la deuxième série : images, modèles OBJ, états de bloc, objets, textes et formes Java.

    MATIERES=<dossier des matières CC0> python modules/monde/outils/meubles2/fabriquer.py [--lots maison,bureau] [--vers DOSSIER]

Sans --vers, écrit dans les ressources du mod (assets/heraliz_decors), les textes (lang) et le tableau de BlocsMeubles2.java.
Avec --vers, écrit seulement les ressources dans DOSSIER/heraliz_decors (aperçus hors du jeu). Affiche les faces de chaque
meuble et refuse les défauts : faces superposées, dépassement de l'encombrement annoncé (identifiants et tailles figés).
"""
import argparse
import hashlib
import importlib
import json
import math
import os
import pickle
import re
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import planches  # noqa: E402
from atelier import Meuble, _rot  # noqa: E402
from noms import AUTRES, NOMS  # noqa: E402

MODULE = ICI.parents[1]
ASSETS = MODULE / "src/client/resources/assets/heraliz_decors"
JAVA = MODULE / "src/commun/java/fr/heraliz/decors/BlocsMeubles2.java"
_PREMIERS = ("maison", "bureau", "soins", "magasin", "vehicules", "avions", "divers", "dehors", "enseignes", "campagne", "hangar")
_OUTILS = ("atelier", "planches", "dessin", "noms", "fabriquer", "entrees")
LOTS = _PREMIERS + tuple(sorted(p.stem for p in ICI.glob("*.py") if p.stem not in _PREMIERS + _OUTILS))      # un programme = un lot et sa planche
MOD, SOUS = "heraliz_decors", "meubles2"
# éclats quand on casse le meuble : une image de Minecraft (la planche entière donnerait n'importe quoi)
ECLATS = {"bois": "oak_planks", "metal": "iron_block", "laine": "white_wool", "terre": "terracotta", "plastique": "white_concrete", "verre": "glass"}
Y = {"south": 0, "west": 90, "north": 180, "east": 270}


def empreinte(lot):
    """Résumé des programmes dont dépend un lot (les siens, et les lots où il prend des images)."""
    noms, reste = ["atelier", "planches", "dessin", "fabriquer"], [lot]
    while reste:
        n = reste.pop()
        if n not in noms and (ICI / (n + ".py")).exists():
            noms.append(n)
            reste += re.findall(r"^from (\w+) import", (ICI / (n + ".py")).read_text(encoding="utf-8"), re.M)
    return hashlib.sha1(b"".join((ICI / (n + ".py")).read_bytes() for n in noms)).hexdigest()[:16]


def construire(lots):
    """[(meuble fini, lot)] et la liste des défauts. CACHE_MEUBLES=<dossier> : un lot dont les programmes n'ont pas changé n'est pas recalculé."""
    out, defauts, cache = [], [], os.environ.get("CACHE_MEUBLES")
    for lot in lots:
        garde = Path(cache) / ("%s_%s.pickle" % (lot, empreinte(lot))) if cache else None
        if garde and garde.exists():
            a, b = pickle.loads(garde.read_bytes())
        else:
            a, b = _construire(lot)
            if garde:
                garde.parent.mkdir(parents=True, exist_ok=True)
                garde.write_bytes(pickle.dumps((a, b)))
        out += a
        defauts += b
    return out, defauts


def _construire(lot):
    out, defauts = [], []
    for mod in (importlib.import_module(lot),):
        for f, a, k in mod.LISTE:
            m = Meuble(*a, **k)
            f(m)
            brut = len(m.faces)
            defauts += m.finir(**m.finition) + m.hors_boite()
            m.morceaux, d = m.repartir()
            defauts += d
            m.loin = []
            for n in (1, 2) if m.porteuses else ():                      # versions de loin et d'horizon, portées par les mêmes cases
                g = Meuble(*a, **k)
                g.niveau = n
                f(g)
                g.finir(**g.finition)
                g.morceaux, d = g.repartir()
                defauts += d
                m.loin.append(g)
            m.brut, m.titre = brut, (f.__doc__ or "").strip().split("\n")[0]
            out.append((m, lot))
        for f, nom, taille, objets, k in getattr(mod, "GRANDS", ()):     # grands objets en plusieurs blocs
            g = Meuble(nom, *taille, **k)
            f(g)
            g.ajuster(objets)
            brut = len(g.faces)
            defauts += g.finir(**g.finition)
            g.enfoncer()
            defauts += g.hors_boite()
            blocs = g.morceler(objets)
            for m in blocs:
                m.morceaux, d = m.repartir()
                defauts += d
                m.brut, m.titre, m.loin = len(m.faces), (f.__doc__ or "").strip().split("\n")[0], []
                out.append((m, lot))
            cp = {m.nom: m for m in blocs}
            for n in (1, 2):                                             # versions de loin et d'horizon, portées par les mêmes cases
                v = Meuble(nom, *taille, **k)
                v.niveau = n
                f(v)
                v.ajuster(objets)
                v.finir(**v.finition)
                v.enfoncer()
                for b in v.morceler(objets, cp):
                    b.morceaux, d = b.repartir()
                    defauts += d
                    cp[b.nom].loin.append(b)
            print("%s : %d faces de près (%d cachées retirées), %d de loin, %d à l'horizon, en %d blocs" % (
                nom, sum(len(m.faces) for m in blocs), brut - len(g.faces), *(sum(len(m.loin[i].faces) for m in blocs) for i in (0, 1)), len(blocs)))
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
    cache = os.environ.get("CACHE_MEUBLES")
    for p in pl:
        garde = Path(cache) / ("%s_%s.png" % (p.nom, empreinte(p.nom))) if cache else None
        if garde and garde.exists():
            (tx / (p.nom + ".png")).write_bytes(garde.read_bytes())
            continue
        p.peindre(tx / (p.nom + ".png"))
        if garde:
            garde.write_bytes((tx / (p.nom + ".png")).read_bytes())
    noms = ["commun"] + list(LOTS)
    ligne = lambda n, k: "newmtl %s\nmap_Kd %s:block/%s/%s\nKa %s\n" % (n + ("_lum" if k else ""), MOD, SOUS, n, "1 1 1" if k else "0 0 0")
    (b / (SOUS + ".mtl")).write_text("".join(ligne(n, k) for n in noms for k in (0, 1)), encoding="utf-8")
    js = lambda f, d: f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for s, e in ECLATS.items():
        js(b / ("vide_%s.json" % s), {"textures": {"particle": "minecraft:block/" + e}})
    for m, _ in meubles:
        def modele(nom, obj, vue=None):
            if "\nf " not in obj:                                    # rien à montrer à cette distance
                js(b / (nom + ".json"), {"textures": {"particle": "minecraft:block/" + ECLATS[m.son]}})
                (b / (nom + ".obj")).unlink(missing_ok=True)
                return
            (b / (nom + ".obj")).write_text(obj, encoding="utf-8")
            js(b / (nom + ".json"), {"credit": "HeraliZ, meubles de la nouvelle carte", "loader": "forge:obj", "model": "%s:models/block/%s/%s.obj" % (MOD, SOUS, nom),
                                     "flip_v": False, "automatic_culling": False, "shade_quads": True, "emissive_ambient": True, "ambientocclusion": False,
                                     "render_type": "minecraft:" + m.rendu, "textures": {"particle": "minecraft:block/" + ECLATS[m.son]}, **({"display": vue} if vue else {})})
        # l'objet entier : le bloc lui-même, ou seulement l'objet dans l'inventaire quand plusieurs cases portent les morceaux
        modele(m.nom, m.obj(SOUS + ".mtl"), affichage(m))
        n, v, noms_cases = m.l * m.h * m.p, {}, {0: m.nom}
        if m.porteuses:
            noms_cases = {c: "%s_%d" % (m.nom, c) for c in m.morceaux}
            for g, fin in zip([m] + m.loin, ("", "_loin", "_horizon")):      # « _loin » et « _horizon » : lus par le noyau (client.leger)
                for c, faces in g.morceaux.items():
                    modele(noms_cases[c] + fin, m.obj(SOUS + ".mtl", faces, (c % m.l, c // (m.l * m.p), c // m.l % m.p)))
        for f, y in Y.items():
            for c in range(n):
                k = "facing=" + f + (",case=%d" % c if n > 1 else "")
                v[k] = {"model": "%s:block/%s/%s" % (MOD, SOUS, noms_cases.get(c, "vide_" + m.son))}
                if y and c in noms_cases:
                    v[k]["y"] = y
        js(bl / (m.nom + ".json"), {"variants": v})
        if m.centre:                                                 # version à fouiller (mod loot) : dessin entier autour de la case du milieu
            f = m.nom + "_fouille"
            for g, fin in zip([m] + m.loin, ("", "_loin", "_horizon")):
                modele(f + fin, m.obj(SOUS + ".mtl", g.faces, m.centre), None if fin else affichage(m))
            js(bl / (f + ".json"), {"variants": {"facing=" + k: {"model": "%s:block/%s/%s" % (MOD, SOUS, f), **({"y": y} if y else {})} for k, y in Y.items()}})
            js(it / (f + ".json"), {"parent": "%s:block/%s/%s" % (MOD, SOUS, f)})
        js(it / (m.nom + ".json"), {"parent": "%s:block/%s/%s" % (MOD, SOUS, m.nom)})


def textes(meubles):
    """Ajoute les noms dans les trois langues, sans toucher au reste ni aux fins de ligne."""
    for i, langue in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = ASSETS / "lang" / (langue + ".json")
        s = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in s else "\n"
        deja = json.loads(s)
        noms = {**{m.nom: NOMS[m.nom] for m, _ in meubles}, **AUTRES}
        noms.update({m.nom + "_fouille": tuple(n + s for n, s in zip(NOMS[m.nom], (" (dessin du conteneur)", " (container model)", " (модель контейнера)"))) for m, _ in meubles if m.centre})
        neuf = [(k, v[i]) for n, v in noms.items() for k in ("block.%s.%s" % (MOD, n),) if deja.get(k) != v[i]]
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


def lignes(meubles):
    """Lignes du tableau des meubles : taille, matière, collisions case par case, cases porteuses."""
    nb = lambda v: "%g" % round(v, 2)
    L = []
    for m, _ in meubles:
        cases = []
        for c in range(m.l * m.h * m.p):
            i, k, j = c % m.l, c // m.l % m.p, c // (m.l * m.p)          # largeur, profondeur, hauteur : même ordre que la classe Meuble
            o = np.array([16 * i, 16 * j, -16 * k])
            l = []
            for b in m.boites_cases[c] if m.boites is None else m.boites:
                lo, hi = (np.array(b[:3]), np.array(b[3:])) if m.boites is None else (np.maximum(np.array(b[:3]) - o, 0), np.minimum(np.array(b[3:]) - o, 16))
                if (hi - lo > 0.05).all():
                    l.append(" ".join(nb(v) for v in (*lo, *hi)))
            cases.append(",".join(l))
        if m.porteuses:
            L.append('        p("%s", %s);' % (m.nom, ", ".join("%d" % c for c in sorted(m.morceaux))))
        # une ligne = un meuble, lue aussi par modules/loot/outils/meubles_fouillables.py : garder cette forme
        L.append('        m("%s", %d, %d, %d, %s, %d, %s, "%s");' % (m.nom, m.l, m.h, m.p, m.son.upper(), m.lumiere, str(m.traverse).lower(), ";".join(cases)))
        if m.centre:
            L.append('        m("%s_fouille", 1, 1, 1, %s, 0, true, "4 0 4 12 8 12");' % (m.nom, m.son.upper()))
    return L


def java(meubles):
    """Écrit le tableau des meubles entre les deux repères de BlocsMeubles2.java."""
    s, L = JAVA.read_bytes().decode("utf-8"), lignes(meubles)
    a, z = "        // <meubles>", "        // </meubles>"
    i, j = s.index(a), s.index(z)
    JAVA.write_bytes((s[:s.index("\n", i) + 1] + "\n".join(L) + "\n" + s[j:]).encode("utf-8"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lots", default="")
    p.add_argument("--vers")
    p.add_argument("--seul", default="")
    a = p.parse_args()
    lots = a.lots.split(",") if a.lots else LOTS
    meubles, defauts = construire(lots)
    if a.seul:
        meubles = [x for x in meubles if x[0].nom in a.seul.split(",")]
    for m, lot in meubles:
        print("%-28s %dx%dx%d  %3d faces (%d cachées retirées)%s  %s" % (m.nom, m.l, m.h, m.p, len(m.faces), m.brut - len(m.faces),
                                                                         "".join(", %d" % len(g.faces) for g in m.loin), lot))
    for d in defauts:
        print("DÉFAUT", d)
    print("%d meubles, %d faces en tout, %d défaut(s)" % (len(meubles), sum(len(m.faces) for m, _ in meubles), len(defauts)))
    if a.vers:
        ecrire(meubles, Path(a.vers) / MOD, lots)
        (Path(a.vers) / "lignes_java.txt").write_text("\n".join(lignes(meubles)) + "\n", encoding="utf-8")
        return
    ecrire(meubles, ASSETS, lots)
    textes(meubles)
    if JAVA.exists():
        java(meubles)


if __name__ == "__main__":
    main()
