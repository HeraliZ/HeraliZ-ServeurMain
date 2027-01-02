"""Fabrique l'échantillon : planche d'images, maillages éclairés et découpés (bases3d.bin), contrat du jeu (caravane.json).

    MATIERES=... python fabriquer3d.py [dossier]"""
import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caravane as C  # noqa: E402
import cases3d as K  # noqa: E402
import formes3d as F  # noqa: E402
import textures3d as X  # noqa: E402

ICI = Path(__file__).resolve().parents[1]
ORIGINE = (11, 1, 11)                                                    # coin de la caravane dans le terrain de 31 x 31
TAILLES = {n: (l, h) for n, (l, h, d, _) in X.PEINTRES.items()}
MARGES = (1.25, 3, 8)                                                       # de combien une face peut sortir de sa case : de près, de loin, à l'horizon
PIECES_F = ("store_ferme", "store_ouvert", "battant_ferme", "battant_ouvert")


def caravane(rayons=96):
    t = TAILLES
    corps, loin, hor = C.corps(t), C.loin(t), C.horizon(t)
    F.eclairer(corps, corps, C.LAMPES, rayons=rayons)
    F.eclairer(loin, loin, rayons=rayons), F.eclairer(hor, hor, rayons=rayons)
    p = {"corps": [corps, loin, hor]}
    for nom, ouv in (("porte_fermee", 0), ("porte_ouverte", 1)):
        f = C.porte(t, ouv)
        F.eclairer(f, corps + f, C.LAMPES, rayons=rayons)
        p[nom] = [f, [], []]
    for n, pos, face, l in C.FENETRES:
        for q in PIECES_F:
            f = C.fenetre(t, face, pos, l, q)
            F.eclairer(f, corps + f, C.LAMPES, rayons=rayons)
            p["%s_%s" % (n, q)] = [f, [], []]
    g = K.caravane()
    interdit, pieces = C.reservees(), C.pieces()
    for v in p.values():
        for l, marge in zip(v, MARGES):
            F.decouper(l, interdit, pieces, marge)
    return p, g


def contrat(g):
    formes = sorted(set(g.formes.values()) | {f for l in g.ouvrants.values() for _, f in l})
    dep = lambda c: [c[i] + ORIGINE[i] for i in range(3)]  # noqa: E731
    cases = {}
    for c in sorted(set(g.formes) | set(g.murs) | set(g.lampes), key=lambda c: (c[1], c[2], c[0])):
        cases["%d,%d,%d" % c] = [formes.index(g.formes[c]) if c in g.formes else -1, g.murs.get(c, 0), g.lampes.get(c, 0)] + ([1] if c in g.ombre else [])
    return {"nom": "maison_1", "modele": "crac:bases3d.bin", "repere": "positions dans le repère du modèle ; ajouter origine pour le terrain", "origine": list(ORIGINE),
            "places": [dict(id=i, type=t, pos=list(p), face=f, taille=list(q)) for i, t, p, f, q in C.PLACES],
            "portes": [{"pos": list(C.PORTE), "face": "south", "taille": [1, 2], "pieces": ["porte_fermee", "porte_ouverte"]}],
            "fenetres": [{"id": n, "pos": list(p), "face": f, "taille": [l, 1]} for n, p, f, l in C.FENETRES],
            "boitier": {"pos": list(C.BOITIER[0]), "face": C.BOITIER[1]}, "alarmes": [{"pos": list(p), "face": f} for p, f in C.ALARMES],
            "plan": {"pos": list(C.PLAN[0]), "face": C.PLAN[1]}, "plan_interieur": {"pos": list(C.PLAN_INT[0]), "face": C.PLAN_INT[1]}, "reapparition": list(C.REAPPARITION),
            "collisions": {"formes": {f: K.boites(f) for f in formes}, "ordre": formes,
                           "cases": cases, "case": "forme (rang dans ordre, -1 : rien), côtés qui arrêtent la lumière (bas 1, haut 2, nord 4, sud 8, ouest 16, est 32), lampe, [1 si la case assombrit (5 niveaux)]",
                           "ouvrants": {k: [[list(c), formes.index(f)] for c, f in l] for k, l in g.ouvrants.items()}}}, dep


def planche():
    a, lieux, _, haut = X.planche()
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    return a, {n: (x, y, l / X.PEINTRES[n][0], h / X.PEINTRES[n][1], X.PEINTRES[n][2]) for n, (x, y, l, h) in lieux.items()}, haut


def main(dos):
    t0 = time.time()
    a, lieux, haut = planche()
    Image.fromarray(a, "RGBA").save(dos / "bases.png", optimize=True)
    p, g = caravane()
    import cloture
    p.update(cloture.pieces(TAILLES, F.eclairer, F.decouper))
    b = F.ecrire(p, 1024, lieux)
    (dos / "bases3d.bin").write_bytes(b)
    c, _ = contrat(g)
    (dos / "caravane.json").write_text(json.dumps(c, ensure_ascii=False, separators=(",", ":")).replace('"places"', '\n"places"').replace('"collisions"', '\n"collisions"').replace('"cases"', '\n"cases"') + "\n")
    f2 = sorted({f for n in p if n.startswith(("grillage", "portail")) for f in cloture.cases(n).values()} | {"grille_z", "barbele_z"})
    cl = {"modele": "crac:bases3d.bin", "repere": "coin nord-ouest du terrain de 31 x 31 ; une pièce tourne autour du milieu de sa première case, dehors au nord quand quarts = 0",
          "poses": [list(q) for q in cloture.tour()], "portail": {"pos": [17, 0, 29], "quarts": 2, "pieces": ["portail_ferme", "portail_ouvert"]},
          "collisions": {"formes": {f: K.boites(f) for f in f2}, "pieces": {n: {"%d,%d,%d" % c: f for c, f in cloture.cases(n).items()} for n in p if n.startswith(("grillage", "portail"))}}}
    (dos / "cloture.json").write_text(json.dumps(cl, ensure_ascii=False, separators=(",", ":")).replace('"collisions"', '\n"collisions"') + "\n")
    for n, v in p.items():
        print("%-22s %s" % (n, " ".join("%5d" % len(l) for l in v)))
    print("planche : %d points de haut sur 1024 ; fichier : %.0f Ko (%.0f Ko compressé) ; formes : %d ; %.0f s" % (haut, len(b) / 1024, len(gzip.compress(b)) / 1024, len(c["collisions"]["ordre"]), time.time() - t0))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ICI)
