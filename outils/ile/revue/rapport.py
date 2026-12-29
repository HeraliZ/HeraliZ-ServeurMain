"""Écrit rapport.md et constats.json à partir des sorties des sept contrôles (sorties/c*.json) et des textes de textes.py.

  python3 -I rapport.py
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lecteur as L  # noqa: E402
import textes as T  # noqa: E402

ICI = L.TRAVAIL
SORTIES = ICI / "sorties"
RANG = {"grave": 0, "moyen": 1, "leger": 2}
NOM_G = {"grave": "grave", "moyen": "moyen", "leger": "léger"}


def lire(nom):
    f = SORTIES / nom
    return json.loads(f.read_text()) if f.exists() else {"defauts": []}


def index_batiments():
    """nom de bâtiment -> « outils/ile/batiments/<fichier>.py, fonction <nom> » (lu dans le dépôt, sans rien y écrire)."""
    out = {}
    d = L.DEPOT / "outils" / "ile" / "batiments"
    for f in sorted(d.glob("*.py")):
        try:
            t = f.read_text(encoding="utf-8")
        except OSError:
            continue
        for m in re.finditer(r'@batiment\(\s*"([a-z0-9_]+)"', t):
            out.setdefault(m.group(1), "outils/ile/batiments/%s, fonction `%s`" % (f.name, m.group(1)))
    return out


BATS = index_batiments()


def corriger(bat):
    if not bat:
        return ""
    if bat.startswith("ancien_"):
        return "modèle de l'ancienne carte : `outils/ile/anciennes/catalogue.py` (le réparer ou l'écarter), posé par `outils/ile/villes/_anciens.py`"
    if bat in BATS:
        return BATS[bat]
    for pre in ("neige_", "desert_"):
        if bat.startswith(pre) and bat[len(pre):] in BATS:
            return BATS[bat[len(pre):]] + " (variante %s)" % pre.strip("_")
    return ""


def choisir(defauts, n, cle=lambda d: (d.get("lieu"), d.get("type"), d.get("batiment", ""))):
    """Les n défauts les plus graves, en variant les lieux, les sortes de défaut et les bâtiments (un par clé d'abord, puis un deuxième tour)."""
    l = sorted(defauts, key=lambda d: (RANG.get(d.get("gravite"), 3), -d.get("n", 0)))
    out, vus = [], Counter()
    for tour in range(1, 6):
        for d in l:
            if len(out) >= n:
                return out
            k = cle(d)
            if vus[k] < tour and not d.get("_pris"):
                kk = (d.get("type"), d.get("batiment", ""), d.get("lieu"))
                if tour == 1 and vus[("b",) + kk[:2]] >= 2:      # pas plus de deux fois le même modèle au premier tour
                    continue
                d["_pris"] = True
                vus[k] += 1
                vus[("b",) + kk[:2]] += 1
                out.append(d)
    return out


def table(entetes, lignes):
    s = "| " + " | ".join(entetes) + " |\n|" + "|".join("---" for _ in entetes) + "|\n"
    for l in lignes:
        s += "| " + " | ".join(str(v) for v in l) + " |\n"
    return s


def par_lieu(defauts, n_lieux=18, n_types=6):
    types = [t for t, _ in Counter(d["type"] for d in defauts).most_common(n_types)]
    c = defaultdict(Counter)
    for d in defauts:
        c[d["lieu"]][d["type"]] += 1
        c[d["lieu"]]["_" + d["gravite"]] += 1
    lignes = []
    for l, k in sorted(c.items(), key=lambda e: (-e[1]["_grave"], -sum(v for t, v in e[1].items() if not t.startswith("_"))))[:n_lieux]:
        lignes.append([l, k["_grave"], k["_moyen"], k["_leger"]] + [k[t] or "" for t in types])
    return table(["lieu", "graves", "moyens", "légers"] + types, lignes)


def exemples(defauts, n=16):
    lignes = []
    for d in choisir([dict(d) for d in defauts], n):
        lignes.append(["%d %d %d" % (d["x"], d["y"], d["z"]), d["lieu"], NOM_G[d["gravite"]], d["type"], d.get("batiment", "") or "—", d["detail"]])
    return table(["x y z", "lieu", "rang", "défaut", "bâtiment", "détail"], lignes)


def modeles(defauts, n=14, graves=True):
    c = defaultdict(Counter)
    for d in defauts:
        if d.get("batiment") and (not graves or d["gravite"] != "leger"):
            c[d["batiment"]][d["type"]] += 1
    lignes = []
    for b, k in sorted(c.items(), key=lambda e: -sum(e[1].values()))[:n]:
        lignes.append([b, sum(k.values()), ", ".join("%s × %d" % (t, v) for t, v in k.most_common(3)), corriger(b) or "—"])
    return table(["bâtiment (modèle)", "défauts", "lesquels", "où corriger"], lignes) if lignes else ""


def gravites(defauts):
    c = Counter(d["gravite"] for d in defauts)
    return "%d graves, %d moyens, %d légers" % (c["grave"], c["moyen"], c["leger"])


# constats.json : parts réservées par contrôle (condition, nombre), le reste aux plus graves
PARTS = {
    4: [(lambda d: d["gravite"] == "grave", 16), (lambda d: d["gravite"] == "moyen", 8), (lambda d: d["gravite"] == "leger", 6)],
    5: [(lambda d: d["type"].startswith("trou"), 8), (lambda d: d["gravite"] == "grave" and not d["type"].startswith("trou"), 16), (lambda d: d["gravite"] == "moyen", 6)],
    7: [(lambda d: d["type"].startswith("falaise"), 7), (lambda d: d["type"].startswith("gravier"), 6), (lambda d: d["type"].startswith("colonne"), 4),
        (lambda d: d["type"].startswith("trou"), 3), (lambda d: d["type"].startswith("crevasse"), 3), (lambda d: d["type"].startswith("eau"), 3),
        (lambda d: d["type"].startswith("sol pos"), 1), (lambda d: d["type"].startswith("mur de terre"), 2), (lambda d: d["type"].startswith("creux"), 1)],
}


def main():
    D = {k: lire("c%d_%s.json" % (k, n)) for k, n in ((1, "portes"), (2, "acces"), (3, "meubles"), (4, "echelle"), (5, "clotures"), (6, "dehors"), (7, "terrain"))}
    D["chutes"] = lire("c7_chutes.json")
    D[7]["defauts"] = list(D[7]["defauts"]) + list(D["chutes"]["defauts"])          # gravier et sable sur du vide (c7b_chutes.py)
    ctx = dict(D=D, table=table, par_lieu=par_lieu, exemples=exemples, modeles=modeles, gravites=gravites, corriger=corriger, Counter=Counter, defaultdict=defaultdict)
    md = T.rapport(ctx)
    (ICI / "rapport.md").write_text(md, encoding="utf-8")
    # constats.json : au plus 30 par contrôle, les plus graves, lieux variés
    constats = []
    for k in range(1, 8):
        l = [dict(d) for d in D[k]["defauts"] if T.a_photographier(k, d)]
        pris = []
        for cond, combien in PARTS.get(k, ()):                             # d'abord une part par sorte de défaut, pour que tout soit photographié
            pris += choisir([d for d in l if not d.get("_pris") and cond(d)], combien)
        pris += choisir([d for d in l if not d.get("_pris")], 30 - len(pris))
        for d in sorted(pris, key=lambda d: RANG.get(d["gravite"], 3)):
            if d.get("pres_de"):
                d["detail"] += " — près de " + d["pres_de"]
            constats.append(dict(controle=k, gravite=d["gravite"], lieu=d["lieu"], x=d["x"], y=d["y"], z=d["z"], face=d.get("face") or "", detail="%s — %s%s" % (
                d["type"], d["detail"], (" (" + d["batiment"] + ")") if d.get("batiment") else "")))
    (ICI / "constats.json").write_text(json.dumps(constats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(md.splitlines()), "lignes de rapport ;", len(constats), "constats :", dict(Counter(c["controle"] for c in constats)), dict(Counter(c["gravite"] for c in constats)))


if __name__ == "__main__":
    main()
