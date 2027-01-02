"""Contrôle 8 : les terrains de clan (donnees/terrains.json, écrits par villes/zx_terrains.py), dans les blocs de la carte fabriquée.

Pour chaque terrain : le carré de 37 × 37 (31 et son bord de 3) est plat, d'un seul niveau et d'une seule matière ; rien au-dessus sur 24 blocs ; hors des
zones interdites à la construction ; à 60 blocs au moins d'un lieu militaire, d'un bunker, d'une gare, d'une extraction, de la zone irradiée, d'une plage du
cargo et d'une arrivée de joueurs ; à 90 blocs au moins du terrain voisin ; on y arrive à pied depuis une route ou depuis loin (100 blocs), sans nager ni
grimper plus d'un bloc ; et `serveur/config/crac/terrains.json` dit la même chose que la liste. Sortie : sorties/c8_terrains.json ; code 1 s'il reste un problème.

  python3 -I c8_terrains.py        (après lecteur.py cache et passe.py ; masque et points du jeu : ceux du dernier `jeu.py`, sorties/jeu)
"""
import json
import os
import re
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import commun as C  # noqa: E402
import lecteur as L  # noqa: E402

ILE = Path(__file__).resolve().parent.parent
LISTE = ILE / "donnees/terrains.json"
SERVEUR = L.DEPOT / "serveur/config/crac/terrains.json"
JEU = Path(os.environ.get("HZ_JEU", ILE / "sorties/jeu"))
R, DEMI, BORD, HAUT, LOIN, VOISIN, PIED = 18, 15, 3, 24, 60, 90, 100     # carré plat de 37 (terrain de 31 et son bord de 3) ; les distances partent du terrain de 31
GARDES = ("prison", "base_sentinelle", "silo", "radio", "aerodrome", "bunkers", "gares", "routes_postes")
VEC = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
AIR = ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")
SOLS = ("minecraft:grass_block", "minecraft:dirt", "minecraft:snow_block", "heraliz_decors:sable_tasse", "minecraft:coarse_dirt")


def ecart(x, z, px, pz):
    """Distance d'un point au bord du terrain de 31 × 31 (0 dedans)."""
    return float(np.hypot(max(abs(px - x) - DEMI, 0), max(abs(pz - z) - DEMI, 0)))


def ecart_rect(x, z, x0, z0, x1, z1):
    return float(np.hypot(max(x0 - (x + DEMI), (x - DEMI) - x1, 0), max(z0 - (z + DEMI), (z - DEMI) - z1, 0)))


def points_a_eviter(Ct):
    """[(nom, x, z)] des points du jeu et [(nom, x0, z0, x1, z1)] des emprises à tenir à LOIN blocs ; polygones irradiés ; ce qui n'a pas pu être lu."""
    pts, rects, polys, manque = [], [], [], []
    for p in Ct.bat:
        if p["genre"] in ("militaire", "bunker", "gare", "souterrain") or p["ville"] in GARDES:
            rects.append((p["nom"], p["x"], p["z"], p["x"] + p["taille"][0] - 1, p["z"] + p["taille"][2] - 1))
    f = JEU / "points.json"
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        pts += [("extraction " + e[0], e[2], e[4]) for e in d["extractions"]] + [("zone d'arrivée " + e[0], e[1], e[3], e[4]) for e in d["arrivees"]]
        pts += [(e[0], e[1], e[3]) for e in d["bunkers"]] + [("coffre " + e[0], e[2], e[4]) for e in d["t7"]] + [(e[1], e[2], e[3]) for e in d["lieux"] if e[0] == "gare"]
    else:
        manque.append("points du jeu introuvables (%s) : extractions, arrivées et gares non contrôlées" % f)
    f = JEU / "depot/serveur/config/crac/zones_construction.json"
    masque = None
    if f.exists():
        from PIL import Image
        zc = json.loads(f.read_text(encoding="utf-8"))
        polys = [(p["nom"], p["points"]) for p in zc["polygones"] if p["genre"] == "radiation"]
        masque = (np.asarray(Image.open(f.parent / zc["masque"])) != 0, zc["x0"], zc["z0"], zc["pas"])
    else:
        manque.append("masque des bases introuvable (%s) : zones interdites et zone irradiée non contrôlées" % f)
    f = L.DEPOT / "serveur/config/heraliz_evenements/cargo_mouillages.json"
    if f.exists():
        def plages(o, dans=False):
            if isinstance(o, dict):
                if dans and "x" in o and "z" in o:
                    yield o["x"], o["z"]
                for k, v in o.items():
                    yield from plages(v, dans or k == "plage")
            elif isinstance(o, list):
                if dans and len(o) in (2, 3) and all(isinstance(q, (int, float)) for q in o):
                    yield o[0], o[-1]
                else:
                    for v in o:
                        yield from plages(v, dans)
        pts += [("plage du cargo", x, z) for x, z in plages(json.loads(f.read_text(encoding="utf-8")))]
    f = L.DEPOT / "serveur/config/heraliz_evenements/plateforme.json"
    if f.exists():
        def postes(o):
            if isinstance(o, dict):
                if isinstance(o.get("x"), (int, float)) and isinstance(o.get("z"), (int, float)):
                    yield o["x"], o["z"]
                for v in o.values():
                    yield from postes(v)
            elif isinstance(o, list):
                for v in o:
                    yield from postes(v)
        pts += [("plate-forme en mer", x, z) for x, z in postes(json.loads(f.read_text(encoding="utf-8")))]
    return pts, rects, polys, masque, manque


def dans_polygone(x, z, P):
    n, d = len(P), False
    for i in range(n):
        (x1, z1), (x2, z2) = P[i], P[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
            d = not d
    return d


def main():
    pb = []

    def dire(t, quoi):
        pb.append(dict(controle=8, type=quoi.split(" : ")[0], gravite="grave", lieu="terrains", x=t["x"] if t else 0, y=t["y"] if t else 0, z=t["z"] if t else 0,
                       detail=("%s : " % t["id"] if t else "") + quoi))

    if not LISTE.exists():
        print("aucune liste de terrains (%s) : rien à contrôler" % LISTE)
        (C.SORTIE / "c8_terrains.json").write_text(json.dumps(dict(terrains=0, defauts=[]), ensure_ascii=False), encoding="utf-8")
        return 0
    T = json.loads(LISTE.read_text(encoding="utf-8"))["terrains"]
    Ct = C.Carte(garde=4)
    S = C.Sol(("haut", "eau", "bloc"))
    route = np.array([bool(K.ROUTE.search(b)) for b in L.BASE])
    pts, rects, polys, masque, manque = points_a_eviter(Ct)
    for m in manque:
        dire(None, "contrôle incomplet : " + m)
    # le fichier du serveur dit la même chose que la liste
    if SERVEUR.exists():
        srv = {t["id"]: (t["x"], t["y"], t["z"], t["sens"]) for t in json.loads(SERVEUR.read_text(encoding="utf-8"))["terrains"]}
        ici = {t["id"]: (t["x"], t["y"], t["z"], t["sens"]) for t in T}
        for i in sorted(set(srv) ^ set(ici)):
            dire(None, "fichier du serveur différent de la liste : %s n'est que dans %s" % (i, "la liste" if i in ici else "terrains.json du serveur"))
        for i in sorted(set(srv) & set(ici)):
            if srv[i] != ici[i]:
                dire(None, "fichier du serveur différent de la liste : %s vaut %s dans la liste et %s sur le serveur" % (i, ici[i], srv[i]))
    else:
        dire(None, "fichier du serveur différent de la liste : %s n'existe pas" % SERVEUR)
    if len({t["id"] for t in T}) != len(T):
        dire(None, "identifiant en double : deux terrains portent le même nom")
    for t in T:
        if not re.fullmatch(r"[a-z0-9_]{1,32}", t["id"]) or t["sens"] not in VEC:          # ce que le mod accepte (ListeTerrains.idValide)
            dire(t, "ligne que le mod refuserait : identifiant ou sens")
    bilan = []
    for t in T:
        x, y, z = t["x"], t["y"], t["z"]
        B = Ct.M.boite(x - R, z - R, x + R + 1, z + R + 1)
        sol = B[y + 64]
        noms = sorted({L.BASE[i] for i in np.unique(sol[BORD:-BORD, BORD:-BORD])})          # le terrain de 31 × 31 : un seul bloc plein
        if len(noms) != 1 or noms[0] not in SOLS:
            dire(t, "sol pas d'une seule matière : %s" % ", ".join(n.split(":")[1] for n in noms))
        # le bord de 3 blocs : le même bloc, ou la couche pleine (niveau 8, même hauteur) que l'assembleur pose au bord d'une marche pour cacher le flanc de terre
        autres = sorted({L.NOMS[i] for i in np.unique(sol) if L.BASE[i] not in noms and not (L.BASE[i].startswith("heraliz_decors:couche_") and "niveau=8" in L.NOMS[i])})
        if autres:
            dire(t, "bord du terrain pas au même niveau ou pas de la même matière : %s" % ", ".join(n.split(":")[1] for n in autres[:4]))
        dessus = B[y + 65:y + 65 + HAUT]
        plein = ~np.isin(dessus, [i for i, b in enumerate(L.BASE) if b in AIR])
        if plein.any():
            yy, zz, xx = np.argwhere(plein)[0]
            quoi = sorted({L.BASE[i].split(":")[1] for i in np.unique(dessus[plein])})
            dire(t, "pas libre : %d bloc(s) au-dessus du carré (%s), le premier en (%d, %d, %d)" % (int(plein.sum()), ", ".join(quoi[:5]), x - R + xx, y + 1 + yy, z - R + zz))
        h = S.haut[z - R - S.z0:z + R + 1 - S.z0, x - R - S.x0:x + R + 1 - S.x0]
        if (h != y).any():
            dire(t, "pas plat : sol de y %d à y %d dans le carré, attendu y %d partout" % (int(h.min()), int(h.max()), y))
        if masque is not None:
            m, x0, z0, pas = masque
            a, b = (np.arange(z - DEMI, z + DEMI + 1) - z0) // pas, (np.arange(x - DEMI, x + DEMI + 1) - x0) // pas
            if m[np.ix_(a, b)].any():
                dire(t, "en zone interdite : une partie du terrain est dans une zone interdite à la construction")
        pres = [(ecart(x, z, q[1], q[2]) - (q[3] if len(q) > 3 else 0), q[0]) for q in pts]          # zone d'arrivée : depuis le bord de son disque + [(ecart_rect(x, z, *r[1:]), r[0]) for r in rects]
        for nom, P in polys:
            dd = 0.0 if dans_polygone(x, z, P) else min(ecart(x, z, P[i][0] + (P[(i + 1) % len(P)][0] - P[i][0]) * k / 8, P[i][1] + (P[(i + 1) % len(P)][1] - P[i][1]) * k / 8)
                                                         for i in range(len(P)) for k in range(8))
            pres.append((dd, nom))
        d0, nom = min(pres) if pres else (999, "")
        if d0 < LOIN:
            dire(t, "trop près d'un lieu à éviter : %s à %.0f blocs (%d au moins)" % (nom, d0, LOIN))
        for u in T:
            if u["id"] < t["id"]:
                g = float(np.hypot(max(abs(u["x"] - x) - 2 * DEMI - 1, 0), max(abs(u["z"] - z) - 2 * DEMI - 1, 0)))
                if g < VOISIN:
                    dire(t, "trop près d'un autre terrain : %s à %.0f blocs, bord à bord (%d au moins)" % (u["id"], g, VOISIN))
        # accès à pied depuis l'entrée : une route, ou 100 blocs plus loin, sans nager ni monter de plus d'un bloc
        dx, dz = VEC[t["sens"]]
        w = R + PIED + 12
        H = S.haut[z - w - S.z0:z + w + 1 - S.z0, x - w - S.x0:x + w + 1 - S.x0].astype(np.int32)
        E = S.eau[z - w - S.z0:z + w + 1 - S.z0, x - w - S.x0:x + w + 1 - S.x0].astype(np.int32)
        Rt = route[S.bloc[z - w - S.z0:z + w + 1 - S.z0, x - w - S.x0:x + w + 1 - S.x0]]
        sec = (E - H <= 1) & (H > -900)
        e = (w + dz * (R + 1), w + dx * (R + 1))
        vu = np.zeros(H.shape, bool)
        f = deque([e])
        vu[e] = True
        but = None
        while f and but is None:
            a, b = f.popleft()
            if Rt[a, b]:
                but = "route"
            elif max(abs(a - w), abs(b - w)) >= R + PIED:
                but = "loin"
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < H.shape[0] and 0 <= d < H.shape[1] and not vu[c, d] and sec[c, d] and abs(H[c, d] - H[a, b]) <= 1 and max(abs(c - w), abs(d - w)) > R:
                    vu[c, d] = True
                    f.append((c, d))
        if not sec[e] or H[e] - y not in (-1, 0, 1):
            dire(t, "accès à pied : l'entrée (%s) est dans l'eau ou fait une marche de %d blocs" % (t["sens"], int(H[e] - y)))
        elif but is None:
            dire(t, "accès à pied : depuis l'entrée (%s), on ne rejoint ni une route ni un point à %d blocs (%d cases atteintes)" % (t["sens"], PIED, int(vu.sum())))
        bilan.append(dict(id=t["id"], genre=t.get("genre"), climat=t.get("climat"), sol=noms[0].split(":")[1] if noms else "", acces=but, plus_pres=[round(d0), nom]))
    out = dict(terrains=len(T), par_genre={g: sum(1 for t in T if t.get("genre") == g) for g in sorted({t.get("genre") for t in T})},
               par_climat={g: sum(1 for t in T if t.get("climat") == g) for g in sorted({str(t.get("climat")) for t in T})}, bilan=bilan, defauts=pb)
    (C.SORTIE / "c8_terrains.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("terrains de clan : %d contrôlés (%s), %d problème(s)" % (len(T), ", ".join("%s %d" % q for q in out["par_genre"].items()), len(pb)))
    for p in pb[:60]:
        print("   -", p["detail"])
    return 1 if pb else 0


if __name__ == "__main__":
    sys.exit(main())
