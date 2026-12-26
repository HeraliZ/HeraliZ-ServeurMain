"""Arbres modelés entiers (24/12) : un lieu qui plante un arbre près du bord de son volume, ou contre un mur, perdait sans rien dire les cases de couronne qui dépassent. Une fois tout posé :
- une case qui manque est posée là où la place est libre : jamais dans une pièce, sur une route, à la place d'un objet ; au-dessus d'une route, du feuillage seulement, à 4 blocs et plus ;
- s'il manque encore plus d'une case sur dix, l'arbre prend une forme plus petite de la même espèce qui tient, sinon il est tourné, sinon il est ôté en entier.
On ne touche pas aux arbres voulus ainsi (EXCEPTIONS, et ceux qui poussent sur un étage, un toit ou un tronc couché). Une case dans la terre d'une pente ne manque pas.
    r = Releve(T, extra, vegetation) ; r.voir(p, v) pour chaque bâtiment dans l'ordre de pose ; r.finir(poses, zone) -> points [n, 4] posés en tout dernier par assembler.zone (bloc 1 : air)
    essai sur le plan gardé, sans le refaire :  python terrain/couronnes.py"""
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

_I = Path(__file__).resolve().parents[1]
for _p in (_I / "villes", _I / "batiments", _I / "terrain", _I):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import blocs as B  # noqa: E402

ACTIF = True                                                          # False : les arbres restent comme avant
O = 2048; AIR = 1; PART = 0.10
EXCEPTIONS = ("geant", "rocher", "rocher_sable", "rocher_neige", "tronc_couche", "roseau", "arbuste_neige", "arbuste_penche", "jeune_bouleau")
VOULUS = ("escalier_gare",)                                             # le sapin du palier, entre ses balustrades
LIBRES = re.compile(r"minecraft:(air|cave_air|void_air|grass|fern|dandelion|azure_bluet|oxeye_daisy|cornflower|brown_mushroom|red_mushroom|dead_bush|poppy)$|heraliz_decors:(couche_)?touffe\w*$")
SOLS = re.compile(r"heraliz_decors:(couche_\w+|litiere|mousse_sol|sable_\w+|sentier\w*)$|minecraft:(grass_block|dirt|coarse_dirt|rooted_dirt|podzol|moss_block|sand|gravel|stone|andesite|sandstone|mud|snow_block|snow|water)$")


class Releve:
    def __init__(self, T, extra, vege):
        import _arbres3d as A3
        self.T, self.A3, self.fiches = dict(T), A3, [d for l in A3.FICHES.values() for d in l]; self.rang = {d["nom"]: i for i, d in enumerate(self.fiches)}; self.tab = np.zeros((0, 6), np.int32); self.pertes = Counter()
        A = np.asarray(vege.planter(self.T, -O, -O, 2 * O, 2 * O, False), np.int64) if vege else np.zeros((0, 4), np.int64); e = np.asarray(extra, np.int64).reshape(-1, 4)
        l = []
        for q, src in ((A, 0), (e, 1)): _, i = np.unique(self.cle(q)[::-1], return_index=True); q = q[len(q) - 1 - i]; l.append(np.concatenate([q, np.full((len(q), 1), src)], 1))
        a = l[0][self.arbre(l[0][:, 3])]; a = a[~np.isin(self.cle(a), self.cle(l[1]))]; self.C = [np.concatenate([a, l[1][self.arbre(l[1][:, 3])]])]

    @staticmethod
    def cle(q): return (q[:, 0] + 8192) * (1 << 26) + (q[:, 2] + 8192) * (1 << 11) + q[:, 1] + 64

    def arbre(self, ids):
        """Vrai pour les identifiants de cases d'arbres ; tient à jour la table identifiant -> (forme, sens, numéro de case, décalage x, y, z)."""
        if len(self.tab) < len(B.NOMS):
            t = np.full((len(B.NOMS), 6), -1, np.int32); t[:len(self.tab)] = self.tab
            for i in range(len(self.tab), len(B.NOMS)):
                if B.NOMS[i] and B.NOMS[i].startswith("heraliz_decors:arbre_"):
                    n, p = B.decouper(B.NOMS[i]); f = self.rang.get(n.split("arbre_", 1)[1])
                    if f is None: continue                                    # fourré du sous-bois (terrain/sous_bois.py) : pas un arbre, on n'y touche pas
                    q = self.A3._ORDRE.index(p["facing"]); k = int(p["case"]) + 10 * int(p.get("dizaine", 0)); x, y, z = self.fiches[f]["cases"][k]; x, z = self.A3._tour(x, z, q); t[i] = f, q, k, x, y, z
            self.tab = t
        return self.tab[ids, 0] >= 0

    def voir(self, i, p, v):
        """Le bâtiment p, volume v : les cases d'arbres qu'il recouvre sont ôtées, les siennes ajoutées."""
        if len(self.C) > 40: self.C = [np.concatenate(self.C)]
        for j, C in enumerate(self.C):
            x, y, z = C[:, 0] - p["x"], C[:, 1] - p["y"] + v.cave, C[:, 2] - p["z"]; m = np.flatnonzero((x >= 0) & (x < v.a.shape[2]) & (z >= 0) & (z < v.a.shape[1]) & (y >= 0) & (y < v.a.shape[0]))
            if len(m):
                g = np.ones(len(C), bool); g[m] = v.a[y[m], z[m], x[m]] == 0
                if not g.all(): self.C[j] = C[g]
        y, z, x = np.nonzero(self.arbre(v.a))
        if len(x): self.C.append(np.stack([x + p["x"], y - v.cave + p["y"], z + p["z"], v.a[y, z, x], np.full(len(x), 2 + i)], 1).astype(np.int64))

    def cases(self, f, q):
        l = []
        for k, (x, y, z) in enumerate(self.fiches[f]["cases"]): x, z = self.A3._tour(x, z, q); l.append((x, y, z, k))
        return l

    def grouper(self, C):
        """{(x, z, forme, sens, y): {case: position}} ; le bas d'un tronc prolongé dans une pente va avec son arbre."""
        self.arbre(C[:, 3]); t = self.tab[C[:, 3]]; G = {}
        for x, y, z, f, q, k, X, Y, Z, src in np.stack([C[:, 0] - t[:, 3], C[:, 1] - t[:, 4], C[:, 2] - t[:, 5], t[:, 0], t[:, 1], t[:, 2], C[:, 0], C[:, 1], C[:, 2], C[:, 4]], 1).tolist(): G.setdefault((x, z, f, q), {}).setdefault(y, {})[k] = (X, Y, Z, src)
        L = []
        for (x, z, f, q), H in G.items():
            tr = set(range(self.fiches[f]["troncs"])) | {0}
            while H:
                y = max(H, key=lambda v: (len(H[v]), v)); s = H.pop(y); bas = []
                for v in [v for v in H if abs(v - y) <= 5 and set(H[v]) <= tr]: bas += list(H.pop(v).values())
                L.append(((x, y, z), f, q, s, bas))
        return L

    def finir(self, poses, zone, extra, dire=print):
        if not ACTIF: return np.zeros((0, 4), np.int64)
        C = np.concatenate(self.C); self.bilan, self.liste, ch = Counter(), [], {}
        for tour in range(3):                                         # un arbre complété ou ôté peut en gêner ou en libérer un autre : jusqu'à ce que plus rien ne bouge
            n = len(ch); self.un_tour(C, poses, zone, extra, ch, tour)
            q = np.array([(*p, v, self.srcs.get(p, 1)) for p, v in ch.items()], np.int64).reshape(-1, 5); C = C[~np.isin(self.cle(C), self.cle(q))]; C = np.concatenate([C, q[self.arbre(q[:, 3])]])
            if len(ch) == n: break
        dire("couronnes :", dict(self.bilan)); return np.array([(*p, v) for p, v in ch.items()], np.int64).reshape(-1, 4)

    def un_tour(self, C, poses, zone, extra, ch, tour):
        T, h, n8, oc = self.T, self.T["h"], self.T["n"], self.T["occupe"]; tous = self.grouper(C); cand = []; P = {"T": T, "poses": poses, "extra": extra, "montee": ()}
        if not tour: self.bilan["arbres"] = len(tous); self.srcs = {}
        buis = {t[:3]: a for a in tous if self.fiches[a[1]]["espece"] == "buisson" for t in a[3].values()}
        haut = lambda x, z: int(h[z + O, x + O]) + (n8[z + O, x + O] > 0) if -O <= x < O and -O <= z < O else 0  # noqa: E731
        for a in tous:
            (x, y, z), f, q, s, _ = a
            if self.fiches[f]["espece"] in EXCEPTIONS: continue
            vu = next(iter(s.values()))[3] > 0 or oc[max(0, z + O - 3):z + O + 4, max(0, x + O - 3):x + O + 4].any() or self.fiches[f]["espece"] == "buisson"      # arbre semé loin de tout : une case dans la pente ne compte pas, inutile d'aller voir
            if any(k not in s and (vu or k < self.fiches[f]["troncs"] or y + b > haut(x + c, z + d)) for c, b, d, k in self.cases(f, q)) and (tour or (x, y, z) not in ch): cand.append(a)
        T_ = {}; lieux = {}
        for a in sorted(cand, key=lambda a: (a[0][2] // 40, a[0][0] // 40, a[0])): lieux.setdefault((a[0][0] // 40, a[0][2] // 40), []).append(a)
        for l in lieux.values():
            x0, z0 = min(a[0][0] for a in l) - 13, min(a[0][2] for a in l) - 13; L, D = max(a[0][0] for a in l) + 14 - x0, max(a[0][2] for a in l) + 14 - z0; A, _ = zone(P, x0, z0, L, D)
            for v in np.unique(A).tolist():
                if v not in T_: n = B.base(v) if v else "minecraft:air"; d = B.DEFS.get(n, {}); T_[v] = (bool(v < 2 or LIBRES.match(n)), bool(SOLS.match(n)), bool(d.get("plein")) and "leaves" not in n, n)
            def lire(p): return ch[p] if p in ch else int(A[p[1] + 64, p[2] - z0, p[0] - x0]) if 0 <= p[0] - x0 < L and 0 <= p[2] - z0 < D and -64 < p[1] < 319 else 0
            def quoi(v):
                if v not in T_: n = B.base(v); T_[v] = (False, False, False, n)
                return T_[v]
            def ici(p, tronc, siennes):
                """"bon" (sa case, ou libre), "terre" (dans le sol), sinon ce qui empêche."""
                if p in siennes: return "bon"
                v = lire(p); lib, sol, _, n = quoi(v)
                if sol: return "terre"
                if tronc and "arbre_buisson" in n and p in buis and p not in ch: return "bon"      # un buisson au pied d'un tronc laisse la place
                if not lib: return "arbre" if "arbre_" in n else "bloc"
                if -O <= p[0] < O and -O <= p[2] < O and oc[p[2] + O, p[0] + O] in (1, 2, 4, 5) and (tronc or p[1] < haut(p[0], p[2]) + 5): return "route"
                c = A[p[1] + 65:p[1] + 65 + 40, p[2] - z0, p[0] - x0]
                if any(quoi(int(w))[2] for w in np.unique(c)): return "couvert"
                return "bon"
            for (x, y, z), f, q, s, bas in l:
                s, bas = {k: t for k, t in s.items() if "arbre_" in quoi(lire(t[:3]))[3]}, [t for t in bas if "arbre_" in quoi(lire(t[:3]))[3]]      # ce qui est vraiment là : un conteneur posé avant l'arbre garde sa place
                if not s: continue
                d = self.fiches[f]; mine = {t[:3] for t in s.values()} | {t[:3] for t in bas}; src = next(iter(s.values()))[3]; lieu = "semis" if src == 0 else "aménagement" if src == 1 else poses[src - 2]["nom"]
                if ch.get((x, y, z), 2) == AIR and all(ch.get(t) == AIR for t in mine): continue
                m, imp = [], Counter(); n = 0
                for c, b, e, k in self.cases(f, q):
                    p = (x + c, y + b, z + e)
                    if k in s: n += 1; continue
                    r = ici(p, k < d["troncs"], ())
                    if r == "terre": continue
                    n += 1; m.append((p, k)) if r == "bon" else imp.update([r])
                if not m and not imp: continue
                pied = quoi(lire((x, y, z))) if 0 not in s and not any(k == 0 for _, k in m) else None; vole = pied is not None and not pied[2] and not re.search("tronc|log|wood|palmier|arbre", pied[3]) and not pied[1]      # un objet a pris la place du pied : l'arbre volerait
                if tour and not m and sum(imp.values()) <= PART * n and not vole: continue
                self.bilan["incomplets"] += 1; self.bilan["cases qui manquaient, place libre"] += len(m); self.bilan["cases qui manquaient, place prise"] += sum(imp.values()); self.bilan["plus d'une case sur dix avant"] += len(m) + sum(imp.values()) > PART * n
                sous = lire((x, y - 1, z)); etage = src >= 2 and y - 1 > haut(x, z) + (0 if not quoi(sous)[1] else 2)      # sur un étage, un toit, un tronc couché : voulu ainsi
                if (etage or lieu in VOULUS) and sum(imp.values()) > PART * n: self.bilan["exceptions (étage, toit, tronc couché)"] += 1; self.liste.append(("exception", d["nom"], x, y, z, lieu, len(m), dict(imp))); continue
                def pose(f_, q_, l_):
                    for p, k in l_:
                        if p in buis and p not in ch and p not in mine:
                            for t in buis[p][3].values():
                                if "arbre_buisson" in quoi(lire(t[:3]))[3]: ch[t[:3]] = AIR
                            self.bilan["buissons ôtés au pied d'un tronc"] += 1
                    for p, k in l_:
                        ch[p] = B.ID(self.A3._etat(self.fiches[f_], q_, k)); self.srcs[p] = src
                        if k == 0:                                    # le pied descend jusqu'au sol (4 blocs au plus), comme dans le semis
                            t = [w for w in range(1, 5) if not quoi(lire((p[0], p[1] - w, p[2])))[0]]
                            for w in range(1, t[0] if t else 1): ch[p[0], p[1] - w, p[2]] = ch[p]; self.srcs[p[0], p[1] - w, p[2]] = src
                if sum(imp.values()) <= PART * n and not vole:
                    pose(f, q, m); self.bilan["cases ajoutées"] += len(m); self.bilan["complétés"] += 1; self.liste.append(("complété", d["nom"], x, y, z, lieu, len(m), dict(imp))); continue
                pet = [g for g, w in enumerate(self.fiches) if w["espece"] == d["espece"] and g != f and len(w["cases"]) < len(d["cases"]) and w["hauteur"] <= (max(2, d["hauteur"]) if d["taille"] == "buisson" else d["hauteur"]) and w.get("brule") == d.get("brule")]; pet.sort(key=lambda g: (-self.fiches[g]["hauteur"] if d["taille"] != "buisson" else 0, -len(self.fiches[g]["cases"])))
                fait = None
                for tol in () if vole else (0, PART):
                    for g, r in [(g, (q + r) % 4) for g in pet for r in range(4)] + [(f, (q + r) % 4) for r in (1, 2, 3)]:
                        w = self.fiches[g]; bon, rate, tot = [], 0, 0
                        for c, b, e, k in self.cases(g, r):
                            p = (x + c, y + b, z + e); t = ici(p, k < w["troncs"], mine)
                            if t == "terre":
                                if k == 0: rate = 999
                                continue
                            tot += 1
                            if t == "bon" and k < w["troncs"] and b == 0 and quoi(lire((p[0], p[1] - 1, p[2])))[0]: t = "vide dessous"
                            if t == "bon": bon.append((p, k))
                            else: rate += 999 if k < w["troncs"] else 1
                            if rate > tol * len(w["cases"]): break
                        if rate <= tol * tot: fait = (g, r, bon); break
                    if fait: break
                for p in mine: ch[p] = AIR
                if fait: pose(*fait); t = "plus petit" if fait[0] != f else "tourné"; self.liste.append((t, d["nom"] + " -> " + self.fiches[fait[0]]["nom"], x, y, z, lieu, len(m), dict(imp)))
                else: t = "ôté"; self.liste.append((t, d["nom"], x, y, z, lieu, len(m), dict(imp)))
                self.bilan[t] += 1


if __name__ == "__main__":
    import json, time
    I = _I
    import assembler as AS
    t = time.time(); P = AS.charger_plan(); P.pop("couronnes", None); AS._VEG = V = AS.module(I / "terrain/vegetation.py", "ile_vegetation"); r = Releve(P["T"], P["extra"], V); print("semis lu, %.0f s" % (time.time() - t), flush=True)
    f = I / "terrain/cache/releve.npz"                                   # les cases d'arbres des bâtiments, gardées d'un essai à l'autre
    if "vite" in sys.argv and f.exists():
        z = np.load(f); c = z["C"]; num = np.array([B.ID(str(n)) for n in z["noms"]], np.int64); u, k = np.unique(c[:, 3], return_inverse=True); c[:, 3] = num[k]; r.C = [c]
    else:
        for i, p in enumerate(P["poses"]): r.voir(i, p, AS.volume(p["nom"], p["graine"], p["quarts"], p["opts"]))
        c = np.concatenate(r.C); np.savez_compressed(f, C=c, noms=np.array([B.NOMS[i] for i in np.unique(c[:, 3])]))
    print("bâtiments lus, %.0f s" % (time.time() - t), flush=True); q = r.finir(P["poses"], AS.zone, P["extra"]); print(len(q), "cases changées, %.0f s" % (time.time() - t))
    np.savez_compressed(I / "terrain/cache/couronnes.npz", points=q, noms=np.array(B.NOMS)); json.dump(r.liste, open(I / "terrain/cache/couronnes.json", "w"))
