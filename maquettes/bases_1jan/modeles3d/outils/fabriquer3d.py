"""Fabrique tout : planche d'images, maillages éclairés et découpés (bases3d.bin), une fiche par bâtiment et par clôture (caravane.json, maison_2.json, garage.json, cloture*.json).

    MATIERES=... python fabriquer3d.py [dossier]"""
import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batiment as B  # noqa: E402
import caravane as C  # noqa: E402
import cases3d as K  # noqa: E402
import cloture as CL  # noqa: E402
import formes3d as F  # noqa: E402
import garage as G  # noqa: E402
import maison as M  # noqa: E402
import textures3d as X  # noqa: E402

ICI = Path(__file__).resolve().parents[1]
TAILLES = {n: (l, h) for n, (l, h, d, _) in X.PEINTRES.items()}
MARGES = (1.25, 3.5, 8)                                                       # de combien une face peut sortir de sa case : de près, de loin, à l'horizon
PIECES_F = ("store_ferme", "store_ouvert", "battant_ferme", "battant_ouvert")
BATIMENTS = (C, M, G)


def batiment(C, rayons=96):
    """Les pièces d'un bâtiment, éclairées et découpées : {nom: [près, loin, horizon]}, puis ses cases."""
    t, p = TAILLES, {}
    nu = C.corps(t)
    for nom, l in ((C.PREFIXE + "corps", [nu, C.loin(t), C.horizon(t)]),):
        for i, f in enumerate(l):
            F.eclairer(f, f, () if i else C.LAMPES, rayons=rayons)
        p[nom] = l
    for n, *_ in C.PORTES:
        for etat, ouv in (("fermee", 0), ("ouverte", 1)):
            f = C.porte(t, ouv) if n == "porte" else C.grande_porte(t, ouv)
            F.eclairer(f, nu + f, C.LAMPES, rayons=rayons)
            p["%s%s_%s" % (C.PREFIXE, n, etat)] = [f, [], []]
    for n, pos, face, l in C.FENETRES:
        for q in PIECES_F:
            f = B.fenetre(t, face, pos, l, q, (C.L, C.P), getattr(C, "CADRE", "alu"))
            F.eclairer(f, nu + f, C.LAMPES, rayons=rayons)
            p["%s%s_%s" % (C.PREFIXE, n, q)] = [f, [], []]
    g = K.batiment(C)
    interdit, pieces = B.reservees(C), B.pieces(C)
    for v in p.values():
        for l, marge in zip(v, MARGES):
            F.decouper(l, interdit, pieces, marge)
    return p, g


def contrat(C, g):
    formes = sorted(set(g.formes.values()) | {f for l in g.ouvrants.values() for _, f in l})
    cases, pre = {}, C.PREFIXE
    for c in sorted(set(g.formes) | set(g.murs) | set(g.lampes), key=lambda c: (c[1], c[2], c[0])):
        cases["%d,%d,%d" % c] = [formes.index(g.formes[c]) if c in g.formes else -1, g.murs.get(c, 0), g.lampes.get(c, 0)] + ([1] if c in g.ombre else [])
    lieu = lambda q: {"pos": list(q[0]), "face": q[1]} if q else None  # noqa: E731
    o = {"nom": C.NOM, "modele": "crac:bases3d.bin", "repere": "positions dans le repère du modèle ; ajouter origine pour le terrain"}
    o.update({"origine": list(C.ORIGINE)} if not isinstance(C.ORIGINE, dict) else {"emplacements": {k: {"origine": list(v), "quarts": q} for k, (v, q) in C.ORIGINE.items()}})
    o.update({"corps": pre + "corps", "interieur": [0, C.SOL, 0, C.L - 1, C.SOL + C.HAUT - 1, C.P - 1],
              "places": [dict(id=i, type=t, pos=list(p), face=f, taille=list(q)) for i, t, p, f, q in C.PLACES],
              "portes": [{"id": n, "pos": list(p), "face": f, "taille": [l, h], "pieces": [pre + n + "_fermee", pre + n + "_ouverte"]} for n, p, f, l, h in C.PORTES],
              "fenetres": [{"id": n, "pos": list(p), "face": f, "taille": [l, 1], "pieces": {q: pre + n + "_" + q for q in PIECES_F}} for n, p, f, l in C.FENETRES],
              "boitier": lieu(C.BOITIER), "alarmes": [lieu(a) for a in C.ALARMES], "plan": lieu(C.PLAN), "plan_interieur": lieu(C.PLAN_INT), "reapparition": list(C.REAPPARITION) if C.REAPPARITION else None,
              "collisions": {"formes": {f: K.boites(f) for f in formes}, "ordre": formes,
                             "cases": cases, "case": "forme (rang dans ordre, -1 : rien), côtés qui arrêtent la lumière (bas 1, haut 2, nord 4, sud 8, ouest 16, est 32), lampe, [1 si la case assombrit (5 niveaux)]",
                             "ouvrants": {k: [[list(c), formes.index(f)] for c, f in l] for k, l in g.ouvrants.items()}}})
    return o


def planche():
    a, lieux, _, haut = X.planche()
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    return a, {n: (x, y, l / X.PEINTRES[n][0], h / X.PEINTRES[n][1], X.PEINTRES[n][2]) for n, (x, y, l, h) in lieux.items()}, haut


def ecrit(f, o):
    t = json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    for k in ("places", "portes", "fenetres", "collisions", "cases"):
        t = t.replace('"%s":' % k, '\n"%s":' % k)
    f.write_text(t + "\n", encoding="utf8")


def main(dos):
    t0 = time.time()
    a, lieux, haut = planche()
    Image.fromarray(a, "RGBA").save(dos / "bases.png", optimize=True)
    p, formes = {}, set()
    for C in BATIMENTS:
        q, g = batiment(C)
        p.update(q)
        c = contrat(C, g)
        formes |= set(c["collisions"]["formes"])
        ecrit(dos / C.FICHE, c)
    p.update(CL.pieces(TAILLES, F.eclairer, F.decouper))
    for s, c in CL.fiches(p).items():
        formes |= set(c["collisions"]["formes"])
        ecrit(dos / CL.SORTES[s]["fiche"], c)
    b = F.ecrire(p, 1024, lieux)
    (dos / "bases3d.bin").write_bytes(b)
    for n, v in p.items():
        if "_battant" not in n and "_store" not in n:
            print("%-28s %s" % (n, " ".join("%5d" % len(l) for l in v)))
    print("planche : %d points de haut sur 1024 ; fichier : %.0f Ko (%.0f Ko compressé) ; formes : %d ; %.0f s" % (haut, len(b) / 1024, len(gzip.compress(b)) / 1024, len(formes), time.time() - t0))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ICI)
