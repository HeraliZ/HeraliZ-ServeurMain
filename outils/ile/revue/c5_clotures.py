"""Contrôle 5 : grillages, barreaux, clôtures et murets. Hauteur de chaque colonne de clôture à ciel ouvert, par lieu et par famille ; trous dans les grillages.

  python3 -I c5_clotures.py      -> sorties/c5_clotures.json
"""
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import commun as C  # noqa: E402
import lecteur as L  # noqa: E402

FAM = [("grillage", re.compile(r"^heraliz_decors:(grillage|grillage_haut)$|^heralisz_utils:barbeles$")),
       ("barreaux", re.compile(r"^minecraft:iron_bars$|^heraliz_decors:(barreaux|porte_grille)$")),
       ("cloture_bois", re.compile(r"^minecraft:.*_fence$")),
       ("muret", re.compile(r"^minecraft:.*_wall$|^heraliz_decors:(.*_mur|mur_prison_bas)$")),
       ("garde_corps", re.compile(r"^heraliz_decors:(garde_corps.*|balustrade_.*)$")),
       ("barricade", re.compile(r"^heraliz_decors:(barricade|glissiere.*|barrage_routier)$|sacs_sable"))]
MILITAIRE = {"base_sentinelle", "aerodrome", "silo", "arctique", "prison", "radio", "gaz", "bunkers", "carriere", "industrie_lieux", "barrage", "casse", "port_quais", "avion_ecrase"}
HAUT_PLUS = {"heraliz_decors:grillage_haut": 0.475}
BRECHES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "breches.json"), encoding="utf-8"))["breches"]      # [lieu, x, z, rayon, où c'est écrit]


def main():
    Ct = C.Carte(garde=2)
    S = C.Sol(("haut", "bloc"))
    X, Y, Z, I = C.objets()
    fam = np.full(len(L.NOMS), -1, np.int8)
    for i, b in enumerate(K.BASES):
        for k, (_, r) in enumerate(FAM):
            if r.search(b):
                fam[i] = k
                break
    sel = fam[I] >= 0
    X, Y, Z, I = X[sel], Y[sel], Z[sel], I[sel]
    o = np.lexsort((Y, Z, X, fam[I]))
    X, Y, Z, I = X[o], Y[o], Z[o], I[o]
    F = fam[I]
    # colonnes : suites verticales continues d'une même famille
    coupe = np.ones(len(X), bool)
    coupe[1:] = (F[1:] != F[:-1]) | (X[1:] != X[:-1]) | (Z[1:] != Z[:-1]) | (Y[1:] != Y[:-1] + 1)
    deb = np.flatnonzero(coupe)
    fin = np.append(deb[1:], len(X))
    col = []                                                           # (fam, x, z, y bas, n blocs, hauteur, total au-dessus du sol voisin, lieu, dedans)
    route = K.RTE
    barr = set(zip(X.tolist(), Z.tolist()))                            # toutes les colonnes de clôture : jamais prises pour le sol voisin
    for a, b in zip(deb.tolist(), fin.tolist()):
        f, x, z, y0, n = int(F[a]), int(X[a]), int(Z[a]), int(Y[a]), b - a
        top = y0 + n - 1
        if S.h(x, z) > top:                                            # quelque chose de plein au-dessus : dedans (fenêtre à barreaux, cage, rambarde d'étage)
            continue
        h = n + HAUT_PLUS.get(K.BASES[I[b - 1]], 0.0)
        vs = [S.h(x + dx, z + dz) + float(K.TOP[int(S.bloc[z + dz - S.z0, x + dx - S.x0])]) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if (x + dx, z + dz) not in barr and S.h(x + dx, z + dz) > -900]
        # le sol au pied : la surface voisine la plus haute sous le sommet de la clôture (une couche d'herbe compte pour son épaisseur)
        pied = max([v for v in vs if v <= top] or [float(y0)])
        total = top + 1 + HAUT_PLUS.get(K.BASES[I[b - 1]], 0.0) - pied
        if K.BASES[I[a]].endswith(":barbeles"):
            # un rouleau de barbelés seul : la couronne d'un mur. Mesuré depuis le sol le plus bas à deux cases (le pied du mur), pas depuis le chemin de ronde.
            loin = [S.h(x + dx, z + dz) for dx in (-2, -1, 0, 1, 2) for dz in (-2, -1, 0, 1, 2) if (x + dx, z + dz) not in barr and S.h(x + dx, z + dz) > -900]
            if loin and y0 - 1 - min(loin) >= 2:
                total = top + 1 - (min(loin) + 1)
        col.append((f, x, z, y0, n, h, total, K.BASES[I[a]], K.BASES[I[b - 1]]))
    print(len(col), "colonnes de clôture à ciel ouvert")
    lieux = {}

    def lieu(x, z):
        k = (x >> 4, z >> 4)
        if k not in lieux:
            lieux[k] = Ct.lieu(x, z)
        return lieux[k]
    histo = defaultdict(lambda: defaultdict(Counter))                 # lieu -> famille -> hauteur totale arrondie -> colonnes
    blocs = defaultdict(Counter)
    defauts = []
    bas = defaultdict(list)
    for f, x, z, y0, n, h, total, b0, b1 in col:
        l = lieu(x, z)
        t = "%.1f" % (min(6.0, round(total * 2) / 2))             # par demi-bloc : un seul « grillage_haut » fait 1,5
        histo[l][FAM[f][0]][t] += 1
        blocs[(l, FAM[f][0])][b0.split(":")[1] + ("+" + b1.split(":")[1] if b1 != b0 else "") + " x%d" % n] += 1
        if FAM[f][0] in ("grillage", "barreaux") and total < 2.99 and not b0.endswith("porte_grille"):        # une porte à barreaux est une porte
            bas[l].append((x, y0, z, n, total, b1))
    # --- trous dans les grillages
    G = {(x, z): (y0, n) for f, x, z, y0, n, h, total, b0, b1 in col if FAM[f][0] == "grillage"}
    V8 = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
    trous, bouts, vus = [], [], set()
    for (x, z), (y0, n) in G.items():
        vo = [(dx, dz) for dx, dz in V8 if (x + dx, z + dz) in G]
        if len(vo) >= 2:
            continue
        dirs = [(-vo[0][0], -vo[0][1])] if vo else []
        for dx, dz in dirs:
            if dx and dz:                                              # diagonale : on suit la diagonale
                pas = [(dx, dz)]
            else:
                pas = [(dx, dz)]
            px, pz = x, z
            touche = None
            ferme = False
            for k in range(1, 13):
                px, pz = x + dx * k, z + dz * k
                hh = S.h(px, pz)
                if k == 1 and hh >= y0 + 1:                            # un mur, un bâtiment ou un talus ferme le bout
                    ferme = True
                    break
                cand = [(px, pz), (px + dz, pz + dx), (px - dz, pz - dx)] if not (dx and dz) else [(px, pz), (px + dx, pz), (px, pz + dz)]
                if any(c in G for c in cand):
                    touche = k
                    break
                if hh >= y0 + 2:
                    ferme = True
                    break
            if ferme:
                continue
            if touche:
                if touche - 1 < 1:
                    continue
                mx, mz = x + dx * touche // 2, z + dz * touche // 2
                cle = (mx >> 1, mz >> 1)
                if cle in vus:
                    continue
                vus.add(cle)
                sur = [L.NOMS[int(S.bloc[z + dz * q - S.z0, x + dx * q - S.x0])].split("[")[0] for q in range(1, touche)]
                voie = any(route[int(S.bloc[z + dz * q - S.z0, x + dx * q - S.x0])] or "voie_pleine" in s or "porte" in s or "barriere" in s for q, s in zip(range(1, touche), sur))
                trous.append((x + dx, y0, z + dz, touche - 1, voie, Counter(s.split(":")[1] for s in sur).most_common(1)[0][0]))
            else:
                bouts.append((x, y0, z))
    for x, y, z, n, voie, sur in trous:
        l = lieu(x, z)
        histo[l]["trous"]["portail ou voie" if voie else "trou d'1 bloc" if n == 1 else "trou de 2 à 11 blocs"] += 1
        if not voie:
            # dans une ville, un trou de un à trois blocs dans une clôture de jardin est le plus souvent l'entrée du jardin : léger
            g = ("grave" if n >= 3 else "moyen" if n > 1 else "leger") if l in MILITAIRE else ("moyen" if n > 3 else "leger")
            ecrit = next((b for b in BRECHES if math.hypot(x - b[1], z - b[2]) <= b[3] + 4), None)      # brèche écrite exprès dans le programme du lieu (breches.json)
            if ecrit:
                histo[l]["trous"]["brèche voulue"] += 1
                defauts.append(dict(controle=5, type="brèche voulue dans le grillage", gravite="leger", lieu=l, x=x, y=y, z=z, detail="trou de %d bloc(s), écrit exprès : %s" % (n, ecrit[4]), n=n))
                continue
            defauts.append(dict(controle=5, type="trou dans le grillage", gravite=g, lieu=l, x=x, y=y, z=z, detail="trou de %d bloc(s) hors portail (sol : %s)" % (n, sur), n=n))
    sous3_mil = Counter()
    for l, v in bas.items():
        # un constat par tronçon : on regroupe par dalles de 24 blocs
        par = defaultdict(list)
        for q in v:
            par[q[0] // 24, q[2] // 24].append(q)
        for qs in par.values():
            x, y, z, n, total, b1 = qs[len(qs) // 2]
            pz = Ct.pose(x, z, 30, None)                               # un poste militaire isolé (petits lieux, bord de route) compte comme une zone militaire
            mil = l in MILITAIRE or (pz is not None and pz.get("genre") in ("militaire", "industrie", "bunker"))
            sous3_mil[l] += len(qs) if mil else 0
            defauts.append(dict(controle=5, type="grillage de moins de 3 blocs", gravite="grave" if mil else "leger" if total < 1.3 and "grillage_haut" not in b1 else "moyen", lieu=l, x=x, y=y, z=z,
                                pres_de=pz["nom"] if pz else "",
                                detail="%d colonnes ici, hauteur %.1f bloc(s) (%s, %d bloc(s) empilé(s))" % (len(qs), total, b1.split(":")[1], n), n=len(qs)))
    out = dict(histo={l: {f: dict(c) for f, c in d.items()} for l, d in histo.items()}, blocs={"%s|%s" % k: dict(v.most_common(8)) for k, v in blocs.items()},
               sous3={l: len(v) for l, v in bas.items()}, sous3_zone_militaire=dict(sous3_mil), bouts_libres=len(bouts), defauts=defauts)
    json.dump(out, open(C.SORTIE / "c5_clotures.json", "w"), ensure_ascii=False, indent=0)
    print("Grillages et barreaux : colonnes par hauteur totale au-dessus du sol (au demi-bloc ; 6.0 = 6 et plus)")
    for l, d in sorted(histo.items(), key=lambda e: -sum(e[1].get("grillage", {}).values())):
        if "grillage" in d or "barreaux" in d:
            print("  %-16s grillage %s | barreaux %s | sous 3 : %d | trous %s" % (l, dict(sorted(d.get("grillage", {}).items())), dict(sorted(d.get("barreaux", {}).items())), len(bas.get(l, ())), dict(d.get("trous", {}))))
    print("Autres familles")
    for l, d in sorted(histo.items()):
        print("  %-16s %s" % (l, {f: dict(sorted(c.items())) for f, c in d.items() if f not in ("grillage", "barreaux", "trous")}))
    for k, v in sorted(blocs.items()):
        if k[1] in ("grillage", "barreaux"):
            print("   ", k, dict(v.most_common(6)))
    print(len(bouts), "bouts libres ;", len(trous), "trous dont", sum(1 for t in trous if t[4]), "portails ou voies")


if __name__ == "__main__":
    main()
