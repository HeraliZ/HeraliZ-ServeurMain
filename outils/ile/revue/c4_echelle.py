"""Contrôle 4 : l'échelle des objets. Mesure, dans les fichiers de modèles, de tous les véhicules et des objets à taille humaine (en blocs : longueur, largeur, hauteur),
et compte de ceux qui sont posés dans le monde (où, combien).

  python3 -I c4_echelle.py      -> sorties/c4_echelle.json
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

PREFIXE = re.compile(r"^(t\d+|[a-z]+\d|vehicules)_")
# véhicules : (motif, sorte, longueur mini, largeur mini, hauteur mini) d'un véhicule entier à l'échelle d'un joueur de 1,8 bloc
VEHICULES = [
    (r"^(vehicule_civil_\d|voiture_civile.*|voiture_de_police|voiture_accidentee|voiture_couchee|pick_up|epave_(rouge|bleue|brulee|retournee))$", "voiture", 3.8, 1.6, 1.2),
    (r"^(camionnette.*|ambulance|caravane_abandonnee.*)$", "fourgon, caravane", 4.5, 1.8, 1.9),
    (r"^(camion_militaire_abime.*|camion_citerne.*|camion_porte_conteneur)$", "camion", 6.0, 2.2, 2.5),
    (r"^(semi_remorque_couche_.*)$", "semi-remorque (en morceaux)", 0, 0, 0),
    (r"^(bus_.*)$", "bus", 8.0, 2.2, 2.6),
    (r"^(autocar_accidente_.*)$", "autocar (en morceaux)", 0, 0, 0),
    (r"^(tracteur_\d.*|tracteur_rouille)$", "tracteur", 3.0, 1.6, 2.0),
    (r"^(char_t_34_detruit)$", "char", 5.5, 2.8, 2.0),
    (r"^(chenillette|motoneige|chariot_elevateur|traineau|tracteur_portuaire)$", "petit engin", 1.6, 0.75, 0.75),
    (r"^(auto_tamponneuse)$", "auto tamponneuse", 1.0, 0.8, 0.8),
    (r"^(moto)$", "deux-roues", 1.5, 0.3, 0.9),
    (r"^(velo_abandonne)$", "vélo couché", 1.5, 0.3, 0.2),
    (r"^(helicoptere_.*|avion_chasse_.*|avion_leger_.*|bimoteur_.*)$", "aéronef (en morceaux)", 0, 0, 0),
    (r"^(barque_.*|canot_sauvetage|voilier_echoue_.*)$", "bateau", 2.5, 0.9, 0.3),
    (r"^(berline_.*|wagonnet.*|petit_train_.*)$", "wagonnet", 1.0, 0.7, 0.6),
]
# objets à taille humaine : (motif, sorte, hauteur mini, hauteur maxi, longueur mini, longueur maxi)
HUMAINS = [
    (r"^(chaise_(?!.*renvers).*|siege_gare|fauteuil_(use|spectacle|roulant)$)", "chaise, siège", 0.7, 1.35, 0.35, 1.1),
    (r"^(tabouret_.*)$", "tabouret", 0.4, 1.0, 0.25, 0.8),
    (r"^(table_(cuisine|bistrot|metal|rustique|pique_nique|plateau|tactique|navigation|autopsie|cartes_marines|scellee))$", "table", 0.6, 1.2, 0.7, 3.2),
    (r"^(table_basse|table_chevet)$", "table basse", 0.25, 0.75, 0.4, 2.0),
    (r"^(bureau_(travail|metal|chambre|militaire))$", "bureau", 0.6, 1.5, 0.9, 2.2),
    (r"^(banc_(parc|eglise|cantine_fixe|musculation))$", "banc", 0.4, 1.3, 0.9, 3.1),
    (r"^(lit_(simple|defait|enfant|hopital|camp_militaire|prison))$", "lit d'une place", 0.3, 1.4, 1.6, 2.4),
    (r"^(lit_double)$", "lit double", 0.3, 1.4, 1.8, 2.4),
    (r"^(lit_superpose.*)$", "lit superposé", 1.4, 2.4, 1.7, 2.4),
    (r"^(poubelle_ville)$", "poubelle de rue", 0.7, 1.5, 0.4, 1.2),
    (r"^(poubelle_bureau)$", "corbeille", 0.25, 0.7, 0.2, 0.6),
    (r"^(boite_lettres_pied)$", "boîte aux lettres", 0.9, 1.7, 0.3, 0.9),
    (r"^(refrigerateur|refrigerateur_ouvert|vitrine_refrigeree)$", "réfrigérateur", 1.4, 2.2, 0.6, 2.2),
    (r"^(armoire_(chambre|electrique|electrique_ouverte|combinaisons|fusils_ouverte|forte))$", "armoire", 1.5, 2.4, 0.6, 2.2),
    (r"^(etagere_(archives|archives_vide|atelier|militaire|conserves|vetements|garage|medicale|labo|scelles|polaire|mine|poteries)|bibliotheque|rayon_magasin|rayon_magasin_vide|rayonnage_boutique)$",
     "étagère, rayon", 1.4, 2.5, 0.8, 3.2),
    (r"^(casier_militaire|casier_militaire_ouvert|casiers_ecole|casiers_ecole_ouverts)$", "casier", 1.5, 2.3, 0.4, 2.2),
    (r"^(classeur_metal|classeur_ouvert)$", "classeur", 1.0, 2.1, 0.4, 1.2),
    (r"^(toilettes|toilettes_sales)$", "toilettes", 0.6, 1.3, 0.4, 1.0),
    (r"^(lavabo_colonne|lavabo_sale|cuisine_evier|cuisine_meuble_bas|cuisine_plaques|machine_a_laver)$", "meuble bas (0,9)", 0.7, 1.4, 0.5, 1.1),
    (r"^(baignoire)$", "baignoire", 0.4, 1.0, 1.4, 2.2),
    (r"^(canape_use)$", "canapé", 0.6, 1.2, 1.5, 2.6),
    (r"^(porte_(?!au_sol|serviettes|cartes).*|cellule_door)$", "porte", 1.9, 2.15, 0.9, 1.1),
    (r"^(cabine_telephone)$", "cabine", 2.0, 2.8, 0.8, 1.3),
    (r"^(abribus)$", "abribus", 2.1, 3.2, 2.0, 4.5),
    (r"^(pompe_essence|distributeur_billets|parcmetre|borne_incendie|totem_station|kiosque_journaux|panneau_(stop|virage|limite|danger|direction|ville)|feu_tricolore|mannequin|barbecue|"
     r"transat|parasol|balancoire|toboggan|but_football|caddie.*|chariot_courses|brancard.*|fauteuil_roulant|pied_perfusion|extincteur.*|radiateur_mural|meuble_tele|photocopieur|comptoir_.*)$", "divers", 0, 99, 0, 99),
]


def main():
    Ct = C.Carte(garde=1)
    mod = json.loads((L.CACHE / "modeles.json").read_text())
    X, Y, Z, I = C.objets()
    # objets du monde : une origine par objet (case 0 pour les décors de plusieurs cases, bloc principal pour les conteneurs)
    principal = np.array([not K.PARTIE[i] and K.CASE[i] == 0 for i in range(len(L.NOMS))])
    sel = principal[I]
    X, Y, Z, I = X[sel], Y[sel], Z[sel], I[sel]
    bases = np.array(K.BASES, object)[I]
    monde = Counter(bases.tolist())
    ou = defaultdict(Counter)
    ex = defaultdict(list)
    rows = []

    def nom_court(b):
        return PREFIXE.sub("", b.split(":")[1])
    veh_bases = {}
    for b, d in mod.items():
        if "min" not in d:
            continue
        n = nom_court(b)
        t = d["taille"]
        if b.startswith("heraliz_loot:") and [round(v, 2) for v in t] == [0.88, 0.81, 0.88]:
            # conteneur « au modèle du décor » : son propre modèle est une boîte vide, ce qui se voit est le décor du même nom
            jumeau = mod.get("heraliz_decors:" + (MO.CONT.get(b.split(":")[1], {}).get("prop") or n))
            if jumeau and "taille" in jumeau:
                t = jumeau["taille"]
        lon, lar, hau = max(t[0], t[2]), min(t[0], t[2]), t[1]
        if n in ("lit_superpose", "lit_prison"):                 # posés par moitiés (tête + pied, gauche + droite) : deux blocs bout à bout
            lon = 2 * (t[2] if n == "lit_superpose" else t[0])
        for motif, sorte, a, c, e in VEHICULES:
            if re.search(motif, n):
                petit = []
                if lon < a:
                    petit.append("longueur %.1f < %.1f" % (lon, a))
                if lar < c:
                    petit.append("largeur %.1f < %.1f" % (lar, c))
                if hau < e:
                    petit.append("hauteur %.1f < %.1f" % (hau, e))
                rows.append(dict(famille="véhicule", sorte=sorte, bloc=b, longueur=round(lon, 2), largeur=round(lar, 2), hauteur=round(hau, 2), cases=d["cases"], monde=monde.get(b, 0),
                                 verdict="trop petit : " + ", ".join(petit) if petit else "à l'échelle" if a else "morceau"))
                veh_bases[b] = rows[-1]
                break
        else:
            for motif, sorte, h0, h1, l0, l1 in HUMAINS:
                if re.search(motif, n):
                    v = []
                    if not (h0 <= hau <= h1):
                        v.append("hauteur %.2f hors de %.1f–%.1f" % (hau, h0, h1))
                    if not (l0 <= lon <= l1):
                        v.append("longueur %.2f hors de %.1f–%.1f" % (lon, l0, l1))
                    rows.append(dict(famille="objet", sorte=sorte, bloc=b, longueur=round(lon, 2), largeur=round(lar, 2), hauteur=round(hau, 2), cases=d["cases"], monde=monde.get(b, 0),
                                     verdict="à regarder : " + ", ".join(v) if v else "à l'échelle"))
                    break
    # où sont les véhicules posés
    for x, y, z, b in zip(X.tolist(), Y.tolist(), Z.tolist(), bases.tolist()):
        if b in veh_bases:
            l = Ct.lieu(x, z)
            ou[b][l] += 1
            if len(ex[b]) < 400:
                ex[b].append((x, y, z, l))
    # lampadaires : hauteur des colonnes pied + mât + tête
    Xa, Ya, Za, Ia = C.objets()
    lam = np.array(["lampadaire_" in b and "salon" not in b and "casse" not in b and "tombe" not in b for b in K.BASES])
    s2 = lam[Ia]
    col = defaultdict(list)
    for x, y, z, i in zip(Xa[s2].tolist(), Ya[s2].tolist(), Za[s2].tolist(), Ia[s2].tolist()):
        col[(x, z)].append((y, K.BASES[i].split(":")[1]))
    hl = Counter()
    exl = {}
    for (x, z), l in col.items():
        l.sort()
        h = l[-1][0] - l[0][0] + 1
        hl[h] += 1
        exl.setdefault(h, (x, l[0][0], z))
    defauts = []
    for r in rows:
        if r["famille"] == "véhicule" and r["verdict"].startswith("trop petit") and r["monde"]:
            pts = ex[r["bloc"]]
            vus = set()
            for x, y, z, l in pts:
                if l in vus:
                    continue
                vus.add(l)
                defauts.append(dict(controle=4, type="véhicule trop petit", gravite="grave" if r["sorte"] == "voiture" else "moyen" if r["sorte"] == "bus" else "leger", lieu=l, x=x, y=y, z=z, n=ou[r["bloc"]][l],
                                    detail="%s : %.1f de long, %.1f de large, %.1f de haut (%s) ; %d dans ce lieu, %d sur la carte" % (r["bloc"], r["longueur"], r["largeur"], r["hauteur"], r["verdict"], ou[r["bloc"]][l], r["monde"])))
        if r["famille"] == "objet" and r["verdict"].startswith("à regarder") and r["monde"]:
            i = np.flatnonzero(bases == r["bloc"])[:1]
            for q in i.tolist():
                defauts.append(dict(controle=4, type="objet hors d'échelle", gravite="leger", lieu=Ct.lieu(int(X[q]), int(Z[q])), x=int(X[q]), y=int(Y[q]), z=int(Z[q]),
                                    detail="%s (%s) : %.2f de long, %.2f de large, %.2f de haut ; %s ; %d sur la carte" % (r["bloc"], r["sorte"], r["longueur"], r["largeur"], r["hauteur"], r["verdict"], r["monde"])))
    out = dict(lignes=rows, ou={b: dict(c) for b, c in ou.items()}, lampadaires={str(k): v for k, v in sorted(hl.items())}, lampadaires_ex={str(k): v for k, v in exl.items()}, defauts=defauts)
    json.dump(out, open(C.SORTIE / "c4_echelle.json", "w"), ensure_ascii=False, indent=0)
    print("VÉHICULES (longueur x largeur x hauteur en blocs ; nombre posé sur la carte)")
    for r in sorted((r for r in rows if r["famille"] == "véhicule"), key=lambda r: (r["sorte"], r["bloc"])):
        print("  %-28s %-46s %5.1f x %4.1f x %4.1f  cases %3d  monde %4d  %s" % (r["sorte"], r["bloc"], r["longueur"], r["largeur"], r["hauteur"], r["cases"], r["monde"], r["verdict"]))
    print("OBJETS À TAILLE HUMAINE hors gabarit (posés sur la carte)")
    for r in sorted((r for r in rows if r["famille"] == "objet"), key=lambda r: (r["sorte"], r["bloc"])):
        if r["monde"] and (r["verdict"] != "à l'échelle" or r["sorte"] == "divers"):
            print("  %-18s %-46s %5.2f x %4.2f x %4.2f  monde %4d  %s" % (r["sorte"], r["bloc"], r["longueur"], r["largeur"], r["hauteur"], r["monde"], r["verdict"]))
    print("objets à l'échelle :", sum(1 for r in rows if r["famille"] == "objet" and r["verdict"] == "à l'échelle" and r["monde"]), "types posés")
    print("lampadaires de rue, hauteur des colonnes :", dict(sorted(hl.items())), exl)
    for b, c in ou.items():
        if veh_bases[b]["verdict"].startswith("trop petit"):
            print("  ", b, dict(c.most_common()))


if __name__ == "__main__":
    main()
