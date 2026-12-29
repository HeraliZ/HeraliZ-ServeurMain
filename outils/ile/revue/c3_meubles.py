"""Contrôle 3 : les meubles et leur mur. Étagères, armoires, casiers, rayonnages, bibliothèques, réfrigérateurs, classeurs, lits, meubles de cuisine, objets accrochés :
dos contre un mur, dos à un autre meuble, tournés vers le mur, en plein milieu, en l'air, coupés par un mur ou par un autre objet.

  python3 -I c3_meubles.py      -> sorties/c3_meubles.json
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import commun as C  # noqa: E402
import lecteur as L  # noqa: E402
import modeles as MO  # noqa: E402

DESORDRE = re.compile(r"penche|tombe|renvers|casse|couche|brule|au_sol|eventre|vide_tombe|suspendu")   # « suspendu » : pendu au plafond (salle des pendus de la mine)
GROUPES = [
    ("accroche", re.compile(r"^(cuisine_meuble_haut|cuisine_hotte|armoire_pharmacie|ecran_mural|tableau_.*|cadre_mural|horloge_murale|miroir_mural|radiateur_mural|extincteur_mural|telephone_mural|"
                            r"carte_murale_tactique|porte_serviettes|douche_murale|ratelier_mural|ratelier_vide|panneau_synoptique|panneau_cadrans|lanterne_orientale_murale|tag_mur)$")),
    ("rayon", re.compile(r"^(rayon_magasin.*|rayonnage.*)$")),
    ("lit", re.compile(r"^(lit_.*|.*_bed)$")),
    ("bureau", re.compile(r"^(bureau_.*|pupitre_.*)$")),
    ("dos_au_mur", re.compile(r"^(etagere_.*|bibliotheque.*|armoire_.*|armoire|casier.*|classeur.*|refrigerateur.*|vaisselier|baie_serveurs.*|machine_a_laver|cuisine_meuble_bas|cuisine_evier|"
                              r"cuisine_plaques|meuble_tele|etabli_outils|commode|coffre_fort.*|lavabo.*|toilettes.*|photocopieur|distributeur.*|vitrine_refrigeree|frigo.*|congelateur.*)$")),
]
PREFIXE = re.compile(r"^(t\d+|[a-z]+\d)_")


def main():
    Ct = C.Carte(garde=6)
    M = Ct.M
    S = C.Sol(("haut",))
    X, Y, Z, I = C.objets()
    pos = {(int(x), int(y), int(z)): int(i) for x, y, z, i in zip(X, Y, Z, I)}

    def idx(x, y, z):
        q = pos.get((x, y, z))
        if q is not None:
            return q
        R = M.region(x >> 9, z >> 9)
        return int(R[y + 64, z & 511, x & 511]) if R is not None and -64 <= y < 320 else 0

    def prop(base):
        ns, n = base.split(":")
        if ns == "heraliz_loot":
            c = MO.CONT.get(n, {})
            return c.get("prop") or PREFIXE.sub("", n)
        return n

    def groupe(p):
        if DESORDRE.search(p) or p == "casier_peche":            # un casier de pêche est une nasse, pas un meuble
            return None
        for g, r in GROUPES:
            if r.search(p):
                return g
        return None
    # --- objets : origine et cases
    objs = {}
    ordre = np.lexsort((X, Z >> 9, X >> 9))
    for q in ordre.tolist():
        i = int(I[q])
        base = K.BASES[i]
        ns = base.split(":")[0]
        if ns not in ("heraliz_decors", "heraliz_loot", "minecraft") or K.PARTIE[i]:
            continue
        p = prop(base)
        g = groupe(p)
        if g is None:
            continue
        x, y, z = int(X[q]), int(Y[q]), int(Z[q])
        f = int(K.FACE[i])
        if ns == "minecraft":                                          # lits : deux moitiés, on garde la tête
            if "part=head" not in L.NOMS[i]:
                continue
            dx, dz = K.DIR[f]
            objs[(x, y, z, base, f)] = dict(cases=[(x, y, z), (x - dx, y, z - dz)], attendu=2, p=p, g=g, base=base, f=f)
            continue
        if f < 0:
            f = 2
        if ns == "heraliz_loot":
            cel = MO.CONT.get(base.split(":")[1], {}).get("cellules") or [[0, 0, 0]]
            cases = [tuple(a + b for a, b in zip((x, y, z), K.cellule(c, f))) for c in cel]
            present = [c for c in cases if c == (x, y, z) or K.PARTIE[idx(*c)]]
            objs[(x, y, z, base, f)] = dict(cases=present, attendu=len(cases), p=p, g=g, base=base, f=f, manque=[c for c in cases if c not in present])
            continue
        if "partie=" in L.NOMS[i]:                                     # lit en deux blocs (tête et pied) : un seul objet, jugé en entier (29/12 au soir ; avant, chaque
            dx, dz = K.DIR[f]                                          # moitié était jugée seule, et le pied d'un lit dont la tête touche le mur sortait « au milieu »)
            autre = [c for c in ((x + dx, y, z + dz), (x - dx, y, z - dz)) if K.BASES[idx(*c)] == base and K.FACE[idx(*c)] == f and L.NOMS[idx(*c)] != L.NOMS[i]]
            if len(autre) == 1:
                o = (min((x, y, z), autre[0]), base, f)
                objs[o] = dict(cases=sorted([(x, y, z), autre[0]]), attendu=2, p=p, g=g, base=base, f=f)
            continue
        cd = MO.cases_decor(base)
        k = int(K.CASE[i])
        if k >= len(cd):
            continue
        a, b, c = K.cellule(cd[k], f)
        o = (x - a, y - b, z - c, base, f)
        if o not in objs:
            objs[o] = dict(cases=[], attendu=len(cd), p=p, g=g, base=base, f=f)
        objs[o]["cases"].append((x, y, z))
    print(len(objs), "meubles à juger")

    def nature(c):
        i = idx(*c)
        k = K.CAT[i]
        if k in (K.PLEIN, K.CLOTURE) or (k == K.BAS and K.TOP[i] >= 0.75):
            return "mur"
        if k == K.OBJET:
            return "meuble"
        if k == K.PORTE:
            return "porte"
        return "vide"
    moities = []                             # lits posés par moitiés : une moitié sans l'autre
    for (x, y, z), i in pos.items():
        b = K.BASES[i]
        if b in ("heraliz_decors:lit_superpose", "heraliz_decors:lit_prison"):
            if not any(K.BASES[pos.get((x + a_, y, z + b_), 0)] == b for a_, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                pz = Ct.pose(x, z, 1, y)
                moities.append(dict(controle=3, type="lit coupé en deux", gravite="grave", lieu=Ct.lieu(x, z), x=x, y=y, z=z, face="", bloc=b, batiment=pz["nom"] if pz else "", sorte=Ct.sorte(pz),
                                    detail="%s : une moitié seule (un bloc de long), l'autre moitié manque" % b.split(":")[1]))
    compte = defaultdict(Counter)            # (groupe, prop) -> verdict -> n
    par_sorte = defaultdict(Counter)         # (sorte, groupe) -> verdict
    par_bat = defaultdict(Counter)
    conv = defaultdict(Counter)
    defauts = list(moities)
    for o, d in objs.items():
        cases = set(d["cases"])
        f = d["f"]
        x, y, z = d["cases"][0]
        y0 = min(c[1] for c in cases)
        y1 = max(c[1] for c in cases)
        dedans = S.h(x, z) > y1
        pz = Ct.pose(x, z, 1, y)
        sorte = Ct.sorte(pz)
        g, p = d["g"], d["p"]
        verdicts = []
        # coupé
        if len(cases) < d["attendu"]:
            if d.get("manque"):
                par = Counter(L.NOMS[idx(*c)].split("[")[0].split(":")[1] for c in d["manque"]).most_common(1)[0][0]
            else:
                par = "?"
            if par in ("air", "cave_air", "light"):                # rien à la place : le modèle se voit en entier, seule la case invisible du haut manque (on passe à travers)
                verdicts.append(("case invisible manquante", "leger", "%d case(s) réservée(s) sur %d : le reste du modèle n'arrête ni le joueur ni un autre objet" % (len(cases), d["attendu"])))
            else:
                verdicts.append(("coupé", "grave" if len(cases) * 2 <= d["attendu"] else "moyen", "%d case(s) sur %d ; à la place : %s" % (len(cases), d["attendu"], par)))
        # appui
        bx, bz = K.dos(f)
        m = MO  # noqa: F841
        mod = K.MOD.get(d["base"], {})
        suspendu = g == "accroche" or (mod.get("min", [0, 0, 0])[1] > 0.2) or "suspendu" in p
        if not suspendu:
            dess = [idx(c[0], c[1] - 1, c[2]) for c in cases if c[1] == y0]
            vides = sum(1 for i in dess if K.PASSE[i] and not K.PLAT[i])
            if dess and vides == len(dess):
                verdicts.append(("en l'air", "grave", "rien sous ses %d case(s) (%s)" % (len(dess), L.NOMS[dess[0]].split("[")[0].split(":")[1])))
            elif dess and vides * 2 >= len(dess) and len(dess) > 1:
                verdicts.append(("à moitié dans le vide", "moyen", "%d case(s) sur %d sans appui" % (vides, len(dess))))
        if not dedans and g != "accroche":
            compte[(g, p)]["dehors"] += 1
            par_sorte[(sorte, g)]["dehors"] += 1
            for v in verdicts:
                compte[(g, p)][v[0]] += 1
                defauts.append(dict(controle=3, type=v[0], gravite=v[1], lieu=Ct.lieu(x, z), x=x, y=y, z=z, face=K.NOMS_CAT and ["north", "east", "south", "west"][f], bloc=d["base"],
                                    batiment=pz["nom"] if pz else "", sorte=sorte, detail="%s : %s" % (p, v[2])))
            continue
        # côtés
        def cote(dx, dz):
            l = [nature((c[0] + dx, c[1], c[2] + dz)) for c in cases if (c[0] + dx, c[1], c[2] + dz) not in cases]
            return Counter(l), len(l)
        cd, nd_ = cote(bx, bz)
        cf, nf = cote(-bx, -bz)
        cg, ng = cote(bz, bx)
        cr, nr = cote(-bz, -bx)
        dos_mur = cd["mur"] / max(1, nd_)
        dos_meuble = (cd["mur"] + cd["meuble"]) / max(1, nd_)
        face_mur = cf["mur"] / max(1, nf)
        cotes_mur = max(cg["mur"] / max(1, ng), cr["mur"] / max(1, nr))
        conv[d["base"]]["dos" if dos_mur >= 0.5 else "face" if face_mur >= 0.5 else "cote" if cotes_mur >= 0.5 else "rien"] += 1
        if g == "lit":
            touche = dos_mur >= 0.5 or face_mur >= 0.5 or cotes_mur >= 0.5 or (cg["mur"] + cr["mur"] + cd["mur"] + cf["mur"]) >= 2
            v = "contre un mur" if touche else "au milieu de la pièce"
            if not touche:
                verdicts.append(("lit au milieu de la pièce", "leger", "aucun côté contre un mur"))
        elif g == "bureau":
            v = "contre un mur" if max(dos_mur, face_mur, cotes_mur) >= 0.5 else "au milieu de la pièce"
        else:
            if dos_mur >= 0.5:
                v = "dos au mur"
                if face_mur >= 0.99 and nf:
                    v = "dos au mur, face murée"
                    verdicts.append(("meuble emmuré", "moyen", "un mur devant et un mur derrière : on ne l'ouvre pas"))
            elif dos_meuble >= 0.5:
                v = "dos à un autre meuble"
            elif face_mur >= 0.5:
                v = "tourné vers le mur"
                verdicts.append(("meuble tourné vers le mur", "grave" if d["base"].startswith("heraliz_loot:") else "moyen", "sa face est contre un mur, son dos à l'air"))
            elif g == "accroche":
                v = "accroché à rien"
                sous = L.NOMS[idx(x, y0 - 1, z)]
                if p == "cuisine_hotte" and "cuisine_" in sous:
                    verdicts.append(("hotte sans mur au-dessus d'un îlot de cuisine", "leger", "pendue au-dessus des plaques, aucun mur derrière"))
                else:
                    verdicts.append(("objet mural sans mur", "grave", "rien derrière lui (%s)" % (cd.most_common(1)[0][0] if cd else "?")))
            elif cotes_mur >= 0.5:
                v = "de profil contre un mur"
                verdicts.append(("meuble de profil contre un mur", "leger" if g == "rayon" else "moyen", "un flanc au mur, le dos à l'air"))
            else:
                v = "au milieu de la pièce"
                rang = cg["meuble"] + cr["meuble"]                 # un voisin de flanc : une rangée (rayonnage de bibliothèque, îlot de cuisine, travée de serveurs)
                if g != "rayon" and rang:
                    v = "en rangée au milieu de la pièce"
                    verdicts.append(("rangée de meubles au milieu de la pièce", "leger", "dos à l'air, mais aligné avec un autre meuble (rayonnage, îlot)"))
                elif g != "rayon":
                    verdicts.append(("meuble au milieu de la pièce", "moyen", "seul, aucun mur ni meuble derrière lui ni sur ses flancs"))
        compte[(g, p)][v] += 1
        par_sorte[(sorte, g)][v] += 1
        for vv in verdicts:
            compte[(g, p)]["!" + vv[0]] += vv[0] in ("coupé", "en l'air", "à moitié dans le vide", "meuble emmuré")
            par_bat[(pz["nom"] if pz else "(hors bâtiment)", sorte)][vv[0]] += 1
            defauts.append(dict(controle=3, type=vv[0], gravite=vv[1], lieu=Ct.lieu(x, z), x=x, y=y, z=z, face=["north", "east", "south", "west"][f], bloc=d["base"],
                                batiment=pz["nom"] if pz else "", sorte=sorte, detail="%s : %s" % (p, vv[2])))
    out = dict(compte={"%s|%s" % k: dict(v) for k, v in compte.items()}, par_sorte={"%s|%s" % k: dict(v) for k, v in par_sorte.items()},
               par_batiment={"%s|%s" % k: dict(v) for k, v in sorted(par_bat.items(), key=lambda e: -sum(e[1].values()))[:80]}, convention={k: dict(v) for k, v in conv.items()}, defauts=defauts)
    json.dump(out, open(C.SORTIE / "c3_meubles.json", "w"), ensure_ascii=False, indent=0)
    print(len(defauts), "défauts :", Counter((d["type"], d["gravite"]) for d in defauts).most_common())
    for k, v in sorted(par_sorte.items()):
        print("  ", k, dict(v.most_common()))
    print("par type (les plus nombreux)")
    for k, v in sorted(compte.items(), key=lambda e: -sum(e[1].values()))[:70]:
        print("   %-12s %-28s %s" % (k[0], k[1], dict(v.most_common())))
    print("bâtiments les plus fautifs :", [(k, dict(v)) for k, v in sorted(par_bat.items(), key=lambda e: -sum(e[1].values()))[:25]])
    tot = Counter()
    for b, c in conv.items():
        tot.update(c)
    print("convention d'orientation, tous meubles :", dict(tot))
    print("types où la face est plus souvent au mur que le dos :", [(b, dict(c)) for b, c in conv.items() if c["face"] > c["dos"] and c["face"] >= 5])


if __name__ == "__main__":
    main()
