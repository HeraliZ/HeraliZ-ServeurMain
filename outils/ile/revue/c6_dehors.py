"""Contrôle 6 : la logique dehors. Objets à ciel ouvert : en l'air, sur l'eau, au milieu d'une chaussée, enterrés, coupés par un mur ou par le sol, meubles d'intérieur dehors,
véhicules coupés ou perchés, lampadaires incomplets, arbres sur une route ou sous un toit.

  python3 -I c6_dehors.py      -> sorties/c6_dehors.json      (après passe.py et passe2.py)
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
ASPHALTE = re.compile(r":(couche_asphalte|couche_asphalte_use|marquage_blanc|marquage_jaune)$")   # le bitume fissuré sert de cour (école, usine) : pas une chaussée
VEHICULE = re.compile(r"^(vehicule_civil|voiture|camionnette|camion_|bus_|autocar|ambulance|char_t|pick_up|tracteur|moto$|motoneige|caravane|epave_|semi_remorque|chenillette|helicoptere|avion_|bimoteur)")
FLOTTE = re.compile(r"barque|voilier|canot|bouee|filet|casier_peche|radeau|ponton|nenuphar|roseau|bitte|echelle|passerelle|pilotis|epave|cadavre|noye|flott|caisse_flott|plateforme|kayak|corps")
MOBILIER_RUE = re.compile(r"^(?!panneau_danger)(lampadaire_pied|banc_parc.*|poubelle_ville|boite_lettres_pied|abribus|cabine_telephone|kiosque_journaux|parcmetre|borne_incendie|panneau_.*|feu_tricolore|"
                          r"jardiniere|table_pique_nique|transat|parasol|totem_station|pompe_essence|distributeur_billets|balancoire|toboggan|but_football.*|poteau_basket|niche_chien|barbecue)$")
SUSPENDU = re.compile(r"passerelle|rail_montagnes|climatiseur|transformateur_poteau|projecteur|antenne|vanne|lightning_rod|lanterne|lampadaire_(tete|mat)|suspendu|enseigne|camera|"
                      r"sirene|haut_parleur|cable|drapeau|store|auvent|gouttiere|parabole|nid|echafaud|grue|portique|pale_|helice|voile|filet|guirlande|feu_|panneau_|girouette|eolienne")
INTERIEUR = re.compile(r"^(?!casier_peche)(lit_.*|refrigerateur.*|canape_use|baignoire|toilettes.*|cuisine_.*|armoire_chambre|armoire_renversee|machine_a_laver|meuble_tele|bureau_.*|etagere_.*|bibliotheque.*|lavabo.*|"
                       r"douche|classeur.*|casier.*|table_chevet|fauteuil_use|tapis_.*|table_cuisine|table_basse|vaisselier|rayon_magasin.*|baie_serveurs.*|photocopieur|paillasse_labo.*|lit|.*_bed|"
                       r"commode|cuisiniere.*|frigo.*|congelateur.*|micro_ondes|mini_frigo|penderie|lave_.*)$")
LIEU_EN_VRAC = re.compile(r"decharge|camp|casse|ruine|squat|bidon|brocante|marche|souk|epave|avion|accident|barrage_routier|barricade|evacuation|refug|abri|chantier|demenag|incendi|brule|tente|"
                          r"caravan|quarantaine|poste|checkpoint|cour|terrasse|jardin|plage|quai|depot|entrepot|parking|station|garage|amenagement|scene|decouverte|bord_route|replat|largage|convoi")


def main():
    Ct = C.Carte(garde=6)
    M = Ct.M
    S = C.Sol(("haut", "bloc"))
    X, Y, Z, I = C.objets()
    pos = {(int(x), int(y), int(z)): int(i) for x, y, z, i in zip(X, Y, Z, I)}

    def idx(x, y, z):
        q = pos.get((x, y, z))
        if q is not None:
            return q
        R = M.region(x >> 9, z >> 9)
        return int(R[y + 64, z & 511, x & 511]) if R is not None and -64 <= y < 320 else 0
    asph = np.array([bool(ASPHALTE.search(b)) for b in K.BASES])
    objs = {}
    ordre = np.lexsort((X, Z >> 9, X >> 9))
    for q in ordre.tolist():
        i = int(I[q])
        base = K.BASES[i]
        ns, nom = base.split(":")
        if K.PARTIE[i] or K.CAT[i] in (K.PORTE, K.ECHELLE, K.CLOTURE) or not K.DECOR[i]:
            if nom != "lampadaire_pied":
                continue
        if (K.PLAT[i] or K.MURAL[i] or K.PLAFOND[i]) and not nom.startswith(("lampadaire_pied", "panneau_")):
            continue
        if ns not in ("heraliz_decors", "heraliz_loot", "heralisz_utils", "minecraft", "cfm", "heralizcasino"):
            continue
        x, y, z = int(X[q]), int(Y[q]), int(Z[q])
        f = int(K.FACE[i])
        if f < 0:
            f = 2
        if ns == "heraliz_loot":
            cel = MO.CONT.get(nom, {}).get("cellules") or [[0, 0, 0]]
            cases = [tuple(a + b for a, b in zip((x, y, z), K.cellule(c, f))) for c in cel]
            present = [c for c in cases if c == (x, y, z) or K.PARTIE[idx(*c)]]
            objs[(x, y, z, base, f)] = dict(cases=present, attendu=len(cases), base=base, f=f, manque=[c for c in cases if c not in present], p=MO.CONT.get(nom, {}).get("prop") or PREFIXE.sub("", nom))
            continue
        if ns == "minecraft" and nom.endswith("_bed") and "part=head" not in L.NOMS[i]:
            continue
        cd = MO.cases_decor(base) if ns == "heraliz_decors" else [(0, 0, 0)]
        k = int(K.CASE[i])
        if k >= len(cd):
            continue
        a, b, c = K.cellule(cd[k], f)
        o = (x - a, y - b, z - c, base, f)
        if o not in objs:
            objs[o] = dict(cases=[], attendu=len(cd), base=base, f=f, p=nom, attend=[tuple(u + v for u, v in zip((x - a, y - b, z - c), K.cellule(q2, f))) for q2 in cd])
        objs[o]["cases"].append((x, y, z))
    print(len(objs), "objets")
    defauts = []
    compte = Counter()
    route_info = Counter()
    dehors_n = 0
    for o, d in objs.items():
        cases = set(d["cases"])
        p = d["p"]
        x, y, z = min(cases, key=lambda c: (c[1], abs(c[0] - o[0]) + abs(c[2] - o[2])))
        y0 = min(c[1] for c in cases)
        y1 = max(c[1] for c in cases)
        veh = bool(VEHICULE.search(p))
        pz = Ct.pose(x, z, 1, y)
        ciel = S.h(x, z) <= y1
        lieu = None

        def note(t, g, det):
            nonlocal lieu
            if lieu is None:
                lieu = Ct.lieu(x, z)
            compte[t] += 1
            defauts.append(dict(controle=6, type=t, gravite=g, lieu=lieu, x=x, y=y, z=z, bloc=d["base"], batiment=pz["nom"] if pz else "", sorte=Ct.sorte(pz), detail="%s : %s" % (p, det)))
        # coupé (dedans comme dehors, sauf les meubles déjà jugés par le contrôle 3)
        if len(cases) < d["attendu"]:
            manque = d.get("manque") or [c for c in d.get("attend", []) if c not in cases]
            noms = Counter(L.NOMS[idx(*c)].split("[")[0] for c in manque)
            par, _ = noms.most_common(1)[0] if noms else ("?", 0)
            i2 = idx(*manque[0]) if manque else 0
            quoi = "le sol" if K.NAT[i2] or "couche_" in par else "de l'eau" if K.CAT[i2] == K.EAU else "un autre objet" if K.DECOR[i2] else "rien (air)" if K.CAT[i2] == K.VIDE else "un mur ou un bloc de bâtiment"
            if quoi != "rien (air)":                             # « rien » : seule une case invisible manque (compté au contrôle 3)
                if len(cases) >= 0.9 * d["attendu"] or "cadavre" in p:      # une case sur dix : deux objets se touchent, ou un corps à demi dans l'herbe
                    note("objets qui se chevauchent d'une case", "leger", "%d case(s) sur %d ; à la place : %s (%s)" % (len(cases), d["attendu"], par.split(":")[-1], quoi))
                else:
                    note("véhicule coupé" if veh else "objet coupé", "grave" if veh or len(cases) * 2 <= d["attendu"] else "moyen",
                         "%d case(s) sur %d ; à la place : %s (%s)" % (len(cases), d["attendu"], par.split(":")[-1], quoi))
        if not ciel:
            if veh:
                # véhicule sous un toit : normal dans un garage ; rien à dire
                pass
            continue
        dehors_n += 1
        bas = [c for c in cases if c[1] == y0]
        dess = [idx(c[0], c[1] - 1, c[2]) for c in bas]
        mod = K.MOD.get(d["base"], {})
        pose_au_sol = mod.get("min", [0, 0, 0])[1] < 0.2
        eau = sum(1 for i in dess if K.CAT[i] == K.EAU)
        vide = sum(1 for i in dess if K.CAT[i] == K.VIDE and not K.DECOR[i] and not K.FEUILLE[i])          # rien du tout dessous : ni bloc, ni objet, ni eau
        if vide and not SUSPENDU.search(p):                      # tenu par un mur sur un côté ? (objet accroché)
            for c in cases:
                for ddx, ddz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (c[0] + ddx, c[1], c[2] + ddz) not in cases and K.CAT[idx(c[0] + ddx, c[1], c[2] + ddz)] in (K.PLEIN, K.CLOTURE, K.BAS):
                        vide = 0
                        break
                if not vide:
                    break
        if pose_au_sol and dess:
            if eau and eau * 2 >= len(dess) and not FLOTTE.search(p):
                note("objet posé sur l'eau", "grave", "%d appui(s) sur %d dans l'eau" % (eau, len(dess)))
            elif vide == len(dess) and not SUSPENDU.search(p):
                note("véhicule en l'air" if veh else "objet en l'air", "grave", "rien sous ses %d case(s)" % len(dess))
            elif vide * 2 > len(dess) and len(dess) >= 2 and not SUSPENDU.search(p):
                note("véhicule à moitié dans le vide" if veh else "objet à moitié dans le vide", "moyen", "%d case(s) sur %d sans appui" % (vide, len(dess)))
        # chaussée
        sur = sum(1 for i in dess if asph[i])
        if not sur:
            sur = sum(1 for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if asph[idx(x + dx, y0, z + dz)]) >= 3
        if sur and pz is None:                               # dans l'emprise d'un lieu posé (scène d'accident, cour) : voulu
            # à combien de cases du bord de l'asphalte ?
            ya = y0 - 1 if asph[idx(x, y0 - 1, z)] else y0
            bord = 9
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k = 0
                while k < 6 and (asph[idx(x + dx * (k + 1), ya, z + dz * (k + 1))] or asph[idx(x + dx * (k + 1), ya + 1, z + dz * (k + 1))] or asph[idx(x + dx * (k + 1), ya - 1, z + dz * (k + 1))]):
                    k += 1
                bord = min(bord, k)
            route_info[p] += 1
            if MOBILIER_RUE.search(p) and bord >= 1:
                note("mobilier de rue sur la chaussée", "grave" if bord >= 2 else "moyen", "posé sur l'asphalte, à %d case(s) du bord" % bord)
            elif INTERIEUR.search(p) and bord >= 1:
                note("meuble d'intérieur sur la chaussée", "moyen", "posé sur l'asphalte, à %d case(s) du bord" % bord)
        # enterré : le sol naturel plus haut sur trois côtés au moins
        if not veh or True:
            xs0, xs1 = min(c[0] for c in cases), max(c[0] for c in cases)
            zs0, zs1 = min(c[2] for c in cases), max(c[2] for c in cases)
            autour = [(xs0 - 1, (zs0 + zs1) // 2), (xs1 + 1, (zs0 + zs1) // 2), ((xs0 + xs1) // 2, zs0 - 1), ((xs0 + xs1) // 2, zs1 + 1)]
            hauts = 0
            for ax, az in autour:
                if S.x0 <= ax < S.x1 and S.z0 <= az < S.z1 and K.NAT[int(S.bloc[az - S.z0, ax - S.x0])] and S.h(ax, az) >= y0 + 1:
                    hauts += 1
            if hauts >= 3 and not (pz and re.search(r"ensabl|enlis|ecras|crash|crater|epave|accident", pz["nom"])) and "ecrase" not in p:
                note("objet dans un trou" if not veh else "véhicule dans un trou", "moyen", "le sol est plus haut que sa base sur %d côtés" % hauts)
        # meuble d'intérieur dehors
        if INTERIEUR.search(p) and not sur:
            nomp = (pz["nom"] + " " + pz.get("genre", "")) if pz else ""
            if not pz:
                note("meuble d'intérieur dehors", "moyen", "à ciel ouvert, hors de tout bâtiment")
            elif not LIEU_EN_VRAC.search(nomp) and pz.get("genre") not in ("ruine", "abri", "petit"):
                compte["meuble d'intérieur à ciel ouvert dans un bâtiment (toit manquant ?)"] += 1
                defauts.append(dict(controle=6, type="meuble à ciel ouvert dans un bâtiment", gravite="leger", lieu=Ct.lieu(x, z), x=x, y=y, z=z, bloc=d["base"], batiment=pz["nom"], sorte=Ct.sorte(pz),
                                    detail="%s : rien au-dessus de lui (terrasse, cour, ou toit troué)" % p))
        # véhicule perché
        if veh:
            vs = []
            for ax in range(x - 8, x + 9, 4):
                for az in range(z - 8, z + 9, 4):
                    if S.x0 <= ax < S.x1 and S.z0 <= az < S.z1 and K.NAT[int(S.bloc[az - S.z0, ax - S.x0])] | K.RTE[int(S.bloc[az - S.z0, ax - S.x0])]:
                        vs.append(S.h(ax, az))
            if vs and y0 - 1 - np.median(vs) >= 3 and "pale" not in p and Ct.lieu(x, z) != "casse" and not any(asph[i] or K.RTE[i] for i in dess):   # sur un pont : normal
                note("véhicule perché", "moyen", "sa base est %d blocs au-dessus du sol voisin" % (y0 - 1 - np.median(vs)))
    # lampadaires : colonnes complètes ?
    lam = defaultdict(list)
    for (x, y, z), i in pos.items():
        b = K.BASES[i]
        if b.startswith("heralisz_utils:lampadaire_"):
            lam[(x, z)].append((y, b.split("_")[-1] if "allumee" not in b else "tete"))
    n_lam = 0
    for (x, z), l in lam.items():
        l.sort()
        # séparer en colonnes continues
        cols, cur = [], [l[0]]
        for a in l[1:]:
            if a[0] == cur[-1][0] + 1:
                cur.append(a)
            else:
                cols.append(cur); cur = [a]
        cols.append(cur)
        for c in cols:
            n_lam += 1
            sortes = [s for _, s in c]
            if set(sortes) == {"mat"} and len(sortes) >= 6:      # un mât d'éclairage (aérodrome) : pas un lampadaire de rue
                continue
            if sortes[0] != "pied" or sortes[-1] != "tete":
                compte["lampadaire incomplet"] += 1
                defauts.append(dict(controle=6, type="lampadaire incomplet", gravite="moyen" if sortes[-1] != "tete" or len(sortes) == 1 else "leger", lieu=Ct.lieu(x, z), x=x, y=c[0][0], z=z, bloc="heralisz_utils:lampadaire", batiment="", sorte="dehors",
                                    detail="colonne %s (il manque %s)" % ("+".join(sortes), "le pied" if sortes[0] != "pied" else "la tête")))
            elif idx(x, c[0][0] - 1, z) == 0:
                compte["lampadaire en l'air"] += 1
                defauts.append(dict(controle=6, type="lampadaire en l'air", gravite="grave", lieu=Ct.lieu(x, z), x=x, y=c[0][0], z=z, bloc="heralisz_utils:lampadaire", batiment="", sorte="dehors", detail="rien sous le pied"))
    # arbres
    f = L.CACHE / "arbres_louches.npz"
    arbres = {}
    if f.exists():
        a = np.load(f)
        ax, ay, az, ai, as_ = a["x"], a["y"].astype(int), a["z"], a["i"], a["s"]
        tronc = (K.CASE[ai] == 0)
        fourre = np.array([bool(re.search(r"arbre_(fourre|ronce|buisson|fougere|noisetier|houx|haie|arbuste|roseau|jeune)", b)) for b in K.BASES])[ai]
        m1 = as_ == 1
        arbres["cases d'arbre juste au-dessus d'une chaussée ou d'une voie"] = int(m1.sum())
        arbres["dont pieds d'arbre (case 0)"] = int((m1 & tronc & ~fourre).sum())
        arbres["dont pieds de fourré ou de buisson"] = int((m1 & tronc & fourre).sum())
        for q in np.flatnonzero(m1 & tronc)[:4000].tolist():
            x, y, z = int(ax[q]), int(ay[q]), int(az[q])
            sous = L.NOMS[idx(x, y - 1, z)].split("[")[0].split(":")[1]
            t = "arbre sur une voie ferrée" if sous in ("voie_pleine", "rail") else "arbre sur la piste" if sous == "beton_piste" else "arbre sur la chaussée"
            if sous == "beton_piste" and Ct.lieu(x, z) != "aerodrome":   # ce béton sert aussi de dalle (Vertigny, la ville envahie par les arbres) : voulu
                compte["(arbre sur une dalle de béton hors aérodrome : voulu)"] += 1
                continue
            compte[t + (" (fourré)" if fourre[q] else "")] += 1
            defauts.append(dict(controle=6, type=t, gravite="grave" if not fourre[q] else "moyen", lieu=Ct.lieu(x, z), x=x, y=y, z=z, bloc=K.BASES[int(ai[q])], batiment="", sorte="dehors",
                                detail="%s planté sur %s" % (K.BASES[int(ai[q])].split(":")[1], sous)))
        m2 = as_ == 2
        arbres["cases d'arbre sous un toit ou un plancher"] = int(m2.sum())
        parb = Counter()
        exb = {}
        for q in np.flatnonzero(m2).tolist():
            x, y, z = int(ax[q]), int(ay[q]), int(az[q])
            pz = Ct.pose(x, z, 0, y)
            if pz is None:
                continue
            k = (pz["nom"], pz["x"], pz["z"])
            parb[k] += 1
            if tronc[q] or k not in exb:
                exb[k] = (x, y, z, K.BASES[int(ai[q])].split(":")[1], bool(tronc[q]))
        arbres["bâtiments avec des cases d'arbre sous leur toit"] = len(parb)
        for k, n in parb.most_common():
            if n < 6:
                continue
            x, y, z, b, tr = exb[k]
            pz = Ct.pose(x, z, 0, y)
            if pz["ville"] == "vertigny":                       # la ville envahie par les arbres : voulu
                compte["(arbre dans un bâtiment de Vertigny : voulu)"] += 1
                continue
            compte["arbre dans un bâtiment"] += 1
            defauts.append(dict(controle=6, type="arbre dans un bâtiment", gravite="grave" if n >= 20 else "moyen", lieu=pz["ville"], x=x, y=y, z=z, bloc="heraliz_decors:" + b, batiment=k[0], sorte=Ct.sorte(pz),
                                detail="%d cases de %s sous le toit ou un plancher de %s" % (n, b, k[0])))
    out = dict(objets=len(objs), dehors=dehors_n, lampadaires=n_lam, compte=dict(compte), arbres=arbres, sur_asphalte=dict(route_info.most_common(60)), defauts=defauts)
    json.dump(out, open(C.SORTIE / "c6_dehors.json", "w"), ensure_ascii=False, indent=0)
    print(len(objs), "objets dont", dehors_n, "à ciel ouvert ;", n_lam, "lampadaires")
    print(compte.most_common())
    print(arbres)
    par = defaultdict(Counter)
    for d in defauts:
        par[d["lieu"]][d["type"]] += 1
    for l, c in sorted(par.items(), key=lambda e: -sum(e[1].values())):
        print("  %-16s %s" % (l, dict(c.most_common())))
    print("posés sur l'asphalte :", route_info.most_common(40))
    for t in compte:
        l = [d for d in defauts if d["type"] == t]
        print("==", t, Counter(d["detail"].split(" : ")[0] for d in l).most_common(12))


if __name__ == "__main__":
    main()
