"""Contenu logique des meubles (24/12) : un frigo donne surtout de la nourriture, une armoire à fusils des armes, une étagère de garage des composants et de l'essence…

    python outils/loot_themes.py                      écrit serveur/config/heraliz_loot/themes.json et dit ce que ça change
    python outils/loot_themes.py --controle           ne réécrit rien : erreur si le fichier n'est pas à jour
    python outils/loot_themes.py --poses <poses.json>  recompte d'abord les conteneurs de l'île (outils/donnees/conteneurs_ile.json)
    python outils/loot_themes.py --bilan              avant / après : valeur et chances par palier et par sorte de meuble (réglage de la bêta compris)

Lu par le serveur (fr.heraliz.loot.ThemesLoot, /recharger loot). Les tables t1 à t6 (outils/loot_armes.py) ne bougent pas : on multiplie seulement la part de chaque sorte d'objet (« _cat »)
selon le nom du meuble. Le niveau reste le même (un frigo T2 donne de la nourriture de T2), le nombre d'objets aussi.
Économie : « reste » (les meubles sans thème) est calculé pour que l'île entière donne autant de chaque sorte d'objet qu'avant, niveau par niveau ; ce qui n'a pas pu l'être est dit.
Les conteneurs qui ont déjà leur famille (nourriture3_…, soins4_…, munitions5_…) ne sont pas concernés."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "outils"))
COMPTE = RACINE / "outils/donnees/conteneurs_ile.json"
SORTIE = RACINE / "serveur/config/heraliz_loot/themes.json"
# sortes d'objets des tables regroupées pour l'affichage
SORTES = {"nourriture": "nourriture", "soins": "soins", "munitions_coffres": "munitions", "armes": "armes", "accessoires": "accessoires", "armures": "tenues", "sacs": "sacs",
          "composants": "composants", "capsules": "jetons", "outils": "outils et essence", "outils_militaires": "outils et essence", "kits": "outils et essence", "extras": "outils et essence"}
MELEE, EXPLO = ("melee_basique", "melee_campagne", "melee_police", "melee_militaire"), ("explosifs", "explosifs_police", "explosifs_t5", "explosifs_t6")


def parts(autres, melee=None, explosifs=None, **p):
    d = dict(p)
    for l, v in ((MELEE, melee), (EXPLO, explosifs)):
        if v is not None:
            d.update({k: v for k in l})
    if "outils" in d:
        d.setdefault("outils_militaires", d["outils"])
        d.setdefault("kits", d["outils"] / 2)
        d.setdefault("extras", d["outils"] / 3)
    d["*"] = autres
    return d


# (thème, meubles, parts) ; le premier qui convient l'emporte. Noms sans leur niveau.
THEMES = [
    ("soins", r"trousse_secours|trousse_soins|sac_secours|sac_infirmier|glaciere_vaccins|kit_decontamination|brancard|caisse_medicale.*|chariot_urgence|loot_medical_.*|armoire_pharmacie"
              r"|chariot_soins.*|cartons_medicaux.*",
     parts(.3, soins=14, armures=.4, armes=.15, accessoires=.15, munitions_coffres=.2, explosifs=.1, melee=.3)),
    ("nourriture", r"frigo|frigo_boissons|mini_frigo|frigo_bar|congelateur.*|refrigerateur.*|glaciere(_gibier)?|cuisin.*|element_cuisine|micro_ondes|vaisselier|buffet|caisse_bouteilles|casier_vin|caisses_biere"
                   r"|distributeur_snacks|caisses_pommes|cagettes_marche|panier|rayon_magasin.*|chariot_courses|sacs_courses|grand_cabas|etagere_conserves.*|caisse_conserves|rations|norvegiens_cuisine"
                   r"|boites_pizza|bidons_lait|caisse_lait|sacs_grain|ruche|clapier|etal_.*|caisse_peche|casier_peche|caisse_filet|sac_eau|bidons_eau_onu|aide_humanitaire|vitrine_refrigeree",
     parts(.5, nourriture=4.6, composants=.75, soins=.6, capsules=.9, armures=.3, armes=.15, accessoires=.15, munitions_coffres=.3, explosifs=.15, melee=.8)),
    ("armes", r"armoire_fusils.*|armoire_armes|armoire_forte|ratelier_(?!pompier).*|housse_fusil|valise_arme|caisse_fusils|sac_carabine|table_armurier|caisse_armes_onu|vitrine_arme|coffre_chasse|sac_chasse"
              r"|mitrailleuse_trepied|caisse_optiques|caisse_lance_roquettes|caisse_prototype",
     parts(.35, armes=4.5, accessoires=3.5, munitions_coffres=2.5, melee=1.2, explosifs=.8, nourriture=.25, soins=.3, armures=.6, composants=.3)),
    ("munitions", r"caisses?_munitions.*|caisse_cartouches|cage_munitions|coffre_munitions.*|caisse_obus|rack_obus|caisse_grenades|caisse_explosifs|caisse_mines|caisse_mortier|caisse_claymore|caisse_missiles"
                  r"|caisse_fusees|caisse_fumigenes|coffres?_munitions.*",
     parts(.3, munitions_coffres=5, explosifs=3, armes=1, accessoires=1, nourriture=.15, soins=.2, armures=.3, composants=.3)),
    ("tenues", r"armoire|armoire_chambre|armoire_renversee|commode|tas_vetements|etagere_vetements.*|portant_.*|vestiaire|range_chaussures|boites_chaussures|valise|valise_ouverte|valises_anciennes|panier_linge"
               r"|chariot_linge|gilets?_.*|tenue_feu|boucliers|lave_linge|machine_a_laver|paquetage|casier_militaire.*|sac_parachute|caisse_casques_bleus|casier_police|machine_coudre",
     parts(.7, armures=3.2, sacs=3, nourriture=.35, soins=.5, armes=.7, munitions_coffres=.7)),
    ("atelier", r"etabli.*|servante|caisse_outils|etagere_garage.*|etagere_atelier.*|outils_jardin|coffre_jardin|pots_peinture|tondeuse|brouette|seau|pneus|bobine_cable|wagonnet_renverse|etagere_mine|casier_mineur.*"
                r"|armoire_electrique.*|benne|palette_cartons|motopompe|caisse_genie|caisse_pieces_blinde|bloc_batteries|baie_serveurs.*|sacs_engrais|sacs_sable",
     parts(.35, composants=1.75, outils=3, melee=2, nourriture=.15, soins=.25, armes=.3, armures=.35, munitions_coffres=.4)),
    ("essence", r"jerricans.*|futs?|fut_.*|groupe_electrogene|reservoir_souple|station_satellite|coffre_vehicule|coffre_pickup|topcase_moto|extincteur.*",
     parts(.35, outils=9, composants=1.6, melee=1, nourriture=.25, soins=.3, armes=.3, armures=.3, munitions_coffres=.4)),
]


def tables():
    """Tables des bases façon Rust : les fusibles et les décodeurs des terrains (« extras » aussi) suivent les mêmes parts."""
    import loot_beta
    return {n: loot_beta.table("t%d" % n) for n in range(1, 7)}


def theme(nom):
    return next((t for t, r, _ in THEMES if re.fullmatch(r, nom)), "")


def deriver(objets, p):
    """Même calcul que ThemesLoot.deriver."""
    w, a, b = [], 0.0, 0.0
    for e in objets:
        if e.get("_cat") in (None, "vide"):
            w.append(None)
            continue
        w.append(e["poids"] * p.get(e["_cat"], p.get("*", 1.0)))
        a += e["poids"]
        b += w[-1]
    return [dict(e, poids=e["poids"] if x is None else round(x * a / b)) for e, x in zip(objets, w)] if b else objets


def repartir(compte, T, themes):
    """{niveau: multiplicateurs du reste}, {niveau: {sorte: (avant, après)}} en objets."""
    reste, bilan = {}, {}
    P = {t: p for t, _, p in themes}
    for n, t in T.items():
        base = Counter()
        for e in t["objets"]:
            if e.get("_cat") not in (None, "vide"):
                base[e["_cat"]] += e["poids"]
        s = sum(base.values())
        base = {c: v / s for c, v in base.items()}
        combien = Counter()
        for nom, k in compte.items():
            m = re.match(r"t([1-6])_(.+)", nom)
            if m and int(m[1]) == n:
                combien[theme(m[2])] += k
        total, r = sum(combien.values()), combien[""]
        pris = Counter()
        for th, k in combien.items():
            if th:
                q = {c: b * P[th].get(c, P[th]["*"]) for c, b in base.items()}
                z = sum(q.values())
                for c, v in q.items():
                    pris[c] += k * v / z
        m = {}
        for c, b in base.items():
            m[c] = max(.2, (total * b - pris[c]) / max(1, r) / b) if r else 1.0
        z = sum(base[c] * m[c] for c in m)
        m = {c: round(v / z, 3) for c, v in m.items()}
        z = sum(base[c] * m[c] for c in m)
        reste["t%d" % n] = m
        bilan[n] = (combien, {c: (total * b, pris[c] + r * b * m[c] / z) for c, b in base.items()})
    return reste, bilan


def mesurer(table, r):
    """Un conteneur de cette table, réglage de la bêta compris : (hérals en revente à Mila, chances d'y trouver une arme, un soin, à manger, de l'essence)."""
    import loot_beta as LB
    import loot_zombies as LZ
    o = table["objets"]
    w = LB.poids_beta(table, r)
    s = sum(w)
    argent = 0.0
    part = Counter()
    for e, x in zip(o, w):
        c = e.get("_cat")
        lo, hi = e.get("nombre", [1, 1])
        if c in ("composants", "armes", "armures", "sacs", "accessoires") or c in EXPLO:              # ce que Mila rachète
            q = e.get("suite")
            n = (lo + hi) / 2 if q is None else lo + sum(q ** k for k in range(1, hi - lo + 1))
            v = LZ.valeur(e["item"], e.get("nbt") or "", 1)
            argent += x / s * v * (n if c == "composants" else 1)
        part["essence" if e["item"].endswith("fuel_tank") else c] += x / s
    nb = LB.objets_moyens(table, r)
    cp = {int(k): v for k, v in table["cases_poids"].items()}
    t = sum(cp.values())
    chance = {k: 100 * sum(v / t * (1 - (1 - part[k]) ** LB.nombre_moyen(n, r["quantite"], r["objets_max"])) for n, v in cp.items()) for k in ("armes", "soins", "nourriture", "essence")}
    return argent * nb, chance


def montrer(compte, T, reste):
    """Avant / après par palier (île entière), puis par sorte de meuble."""
    import loot_beta as LB
    r = LB.reglages()
    P = {t: p for t, _, p in THEMES}
    print("\nPalier : hérals par conteneur plein (revente à Mila) et chances d'y trouver au moins un objet, moyenne de l'île, avant -> après")
    detail = []
    for n, t in T.items():
        combien = Counter()
        for nom, k in compte.items():
            q = re.match(r"t([1-6])_(.+)", nom)
            if q and int(q[1]) == n:
                combien[theme(q[2])] += k
        a, ca = mesurer(t, r)
        tot, b, cb = sum(combien.values()), 0.0, Counter()
        for th, k in combien.items():
            v, c = mesurer(dict(t, objets=deriver(t["objets"], P[th] if th else reste["t%d" % n])), r)
            detail.append((n, th or "sans thème", k, v, c))
            b += v * k / tot
            for x, y in c.items():
                cb[x] += y * k / tot
        print("  T%d  %5.1f -> %5.1f (%+.1f %%) ; %s" % (n, a, b, 100 * (b / a - 1), " ; ".join("%s %.0f %% -> %.0f %%" % (x, ca[x], cb[x]) for x in ca)))
    print("\nPar sorte de meuble (chances d'au moins un objet par conteneur plein)")
    for n, th, k, v, c in detail:
        print("  T%d %-11s %5d meubles, %5.1f hérals ; %s" % (n, th, k, v, " ; ".join("%s %.0f %%" % q for q in c.items())))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--controle", action="store_true")
    a.add_argument("--poses")
    a.add_argument("--bilan", action="store_true")
    o = a.parse_args()
    if o.poses:
        c = Counter(q[3] for p in json.load(open(o.poses, encoding="utf-8")) for q in p["loot"])
        COMPTE.write_text(json.dumps(dict(sorted(c.items())), indent=0) + "\n", encoding="utf-8")
    compte = json.loads(COMPTE.read_text(encoding="utf-8"))
    T = tables()
    reste, bilan = repartir(compte, T, THEMES)
    d = {"_aide": "Contenu logique des meubles : écrit par outils/loot_themes.py (changer l'outil, pas ce fichier). « noms » : meubles, sans leur niveau ; « parts » : sorte d'objet -> multiplicateur "
                  "(« * » : les autres) ; « reste » : meubles sans thème, par niveau, pour que l'île donne autant de chaque sorte qu'avant. Relu par /recharger loot. Supprimer ce fichier rend le loot d'avant.",
         "themes": [{"id": t, "noms": r, "parts": p} for t, r, p in THEMES], "reste": reste}
    texte = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    if o.controle:
        if not SORTIE.exists() or SORTIE.read_text(encoding="utf-8") != texte:
            sys.exit("themes.json n'est pas à jour : python outils/loot_themes.py")
    else:
        SORTIE.write_text(texte, encoding="utf-8")
    for n, (combien, b) in bilan.items():
        print("T%d : %d meubles (%s)" % (n, sum(combien.values()), ", ".join("%s %d" % (k or "sans thème", v) for k, v in combien.most_common())))
        g = defaultdict(lambda: [0, 0])
        for c, (x, y) in b.items():
            k = "mêlée" if c in MELEE else "explosifs" if c in EXPLO else SORTES.get(c, c)
            g[k][0] += x
            g[k][1] += y
        print("     île entière, après / avant : " + ", ".join("%s %+.0f %%" % (k, 100 * (y / x - 1)) for k, (x, y) in sorted(g.items(), key=lambda t: -t[1][0]) if x))
    print("\npart de chaque sorte d'objet dans un meuble T2, avant puis par thème (%)")
    L = {"avant": T[2]["objets"], **{t: deriver(T[2]["objets"], p) for t, _, p in THEMES}, "sans thème": deriver(T[2]["objets"], reste["t2"])}
    for k, l in L.items():
        g, s = Counter(), sum(e["poids"] for e in l)
        for e in l:
            c = e.get("_cat") or "?"
            g["mêlée" if c in MELEE else "explosifs" if c in EXPLO else SORTES.get(c, c)] += e["poids"] / s
        print("  %-12s %s" % (k, ", ".join("%s %.0f" % (c, 100 * v) for c, v in g.most_common() if v > .004)))
    if o.bilan:
        montrer(compte, T, reste)


if __name__ == "__main__":
    main()
