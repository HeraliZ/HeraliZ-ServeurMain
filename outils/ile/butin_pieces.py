"""Aucune pièce meublée sans rien à fouiller (24/12, propriétaire : « avoir bien placé le loot partout dans les maisons, dans les zones militaires »).

assembler.volume(...) appelle completer(v) sur chaque bâtiment construit, avant de le tourner : dans une pièce fermée où l'on ne peut rien ouvrir, un meuble de décor qui a son double à
fouiller (donnees/meubles_fouillables.json : même modèle, mêmes cases, même côté) devient ce double. Rien ne bouge à l'œil. Un meuble par pièce, un de plus tous les 60 cases, 3 au plus ; le
niveau est celui du bâtiment, jamais au-dessus. Les salles à carte ne sont pas touchées. ACTIF = False : rien."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import blocs as B
from volume import PROPS, avec, cellule

ACTIF = True
PIECE, PAR, MAXI = 6, 60, 3                                         # cases de sol d'une pièce au moins ; un conteneur de plus tous les PAR cases ; au plus
ICI = Path(__file__).resolve().parent
NOM = re.compile(r"(t|munitions|soins|nourriture)([1-7])_")
# ce que l'on ouvre d'abord, du plus parlant au moins parlant (un canapé ou une poubelle seulement s'il n'y a rien d'autre)
RANG = {n: i for i, l in enumerate((
    ("refrigerateur", "refrigerateur_ouvert", "armoire_pharmacie", "armoire_fusils_ouverte", "casier_militaire", "casier_militaire_ouvert", "coffre_fort_ouvert", "etagere_militaire", "etagere_medicale", "etabli_outils"),
    ("armoire_chambre", "table_chevet", "bureau_chambre", "bureau_travail", "bureau_metal", "bureau_militaire", "classeur_metal", "classeur_ouvert", "bibliotheque", "lavabo_colonne", "cuisine_meuble_bas", "cuisine_meuble_haut"),
    ("canape_use", "poubelle_bureau", "poubelle_ville", "cuisine_evier", "machine_a_laver", "boite_lettres_pied", "niche_chien"))) for n in l}
RANG = {n: (0, 1, 9)[i] for n, i in RANG.items()}
_T, _VUS, COMPTE = {}, {}, Counter()
# grande pièce où rien ne peut s'ouvrir, même pas un meuble : un objet laissé dans un coin (deux murs), jamais dans le passage ni devant une porte ; au niveau du bâtiment
VIDE = 24
COINS = {1: ("t1_cartable", "t1_sac_a_main", "t1_pots_peinture", "t1_sacs_poubelle", "t1_valise_ouverte", "t1_caisses_biere"),
         2: ("t2_malle", "t2_caisse_outils", "t2_valise", "t2_trousse_secours", "t2_sac_sport", "t2_sacoche"),
         3: ("t3_sac_tactique", "t3_malle_pompier", "t3_sac_secours", "t3_sac_carabine", "t3_caisse_cartouches"),
         4: ("t4_sac_a_dos", "t4_caisse_munitions_bois", "t4_rations", "t4_caisse_radio", "t4_sac_marin"),
         5: ("t5_caisse_transmissions", "t5_caisse_optiques", "t5_kit_decontamination")}


def doubles():
    if not _T:
        d = defaultdict(dict)
        for k, (m, n) in json.loads((ICI / "donnees/meubles_fouillables.json").read_text(encoding="utf-8")).items():
            q = NOM.match(k)
            if q and not m.endswith("_fouille") and "heraliz_decors:" + m in B.DEFS:
                d[m].setdefault(q[1], {})[int(q[2])] = k
        _T.update(d)
    return _T


def _tables():
    n = len(B.NOMS)
    porte, plein, loot = (np.zeros(n, bool) for _ in range(3))
    for i, k in enumerate(B.NOMS):
        if i < 2 or not k:
            continue
        b = B.base(k)
        porte[i] = ("door" in b and "trapdoor" not in b) or ":porte_" in b
        loot[i] = b.startswith("heraliz_loot:")
        plein[i] = bool(B.DEFS.get(b, {}).get("plein")) and not loot[i] and not porte[i]
    return porte, plein, loot


def tirage_(*q):
    h = 2166136261
    for c in q:
        h = ((h ^ (int(c) & 0xFFFF)) * 16777619) & 0xFFFFFFFF
    return (h >> 7) % 9973


def chercher(v):
    """[(x, y, z, décor, double, côté)] : les meubles à rendre fouillables."""
    T, a = doubles(), v.a
    ids = np.unique(a)
    cand = {}
    if min(a.shape[1:]) < 4:
        return []
    for i in ids.tolist():
        if i > 1:
            n, _, e = B.NOMS[i].rstrip("]").partition("[")
            m = n.split(":")[-1]
            if n.startswith("heraliz_decors:") and m in T:
                p = dict(q.split("=") for q in e.split(",") if q)
                if p.get("case", "0") == "0":
                    cand[i] = (m, p.get("facing", "south"))
    porte, plein, loot = _tables()
    pl = plein[a]
    libre = ~pl & ~porte[a]
    dessus = np.zeros(a.shape, bool)
    dessus[:-1] = np.maximum.accumulate(pl[::-1], 0)[::-1][1:]                                 # un toit ou un étage au-dessus
    sol = np.zeros(a.shape, bool)
    sol[1:-1] = pl[:-2] & libre[1:-1] & libre[2:]
    sol &= dessus
    ici = defaultdict(list)
    for y, z, x in np.argwhere(np.isin(a, list(cand))).tolist() if cand else ():
        ici[y].append((z, x))
    vide = a <= 1
    seuil = nd.binary_dilation(porte[a], np.ones((1, 5, 5), bool)) if porte[a].any() else porte[a]
    butin = loot[a]
    niveaux = sorted(int(NOM.match(n)[2]) for *_, n in v.loot if NOM.match(n))
    niv = niveaux[(len(niveaux) - 1) // 2] if niveaux else 1
    l = (v.notes or {}).get("salle") or []
    salles = [s["boite"] for s in (l if isinstance(l, list) else [l]) if isinstance(s, dict) and "boite" in s]
    out, pris = [], np.zeros(a.shape, bool)
    for y in range(1, a.shape[0] - 2):
        if sol[y].sum() < PIECE or not (ici.get(y) or ici.get(y + 1)) and sol[y].sum() < VIDE:
            continue
        lab, k = nd.label(sol[y])
        t = np.bincount(lab.ravel())
        for i in range(1, k + 1):
            if t[i] < PIECE:
                continue
            r = lab == i
            z, x = np.nonzero(r)
            if x.min() == 0 or z.min() == 0 or x.max() == a.shape[2] - 1 or z.max() == a.shape[1] - 1:
                continue                                                                      # ouvert sur le bord du volume : le dehors
            w = nd.binary_dilation(r, iterations=1)
            b = np.s_[max(0, y - 1):min(a.shape[0], y + 3)]
            if ((butin[b] | pris[b]) & nd.binary_dilation(w, iterations=1)).any():
                continue
            l = []
            for h in (y, y + 1):
                for c, e in ici.get(h, ()):
                    if w[c, e]:
                        m, face = cand[int(a[h, c, e])]
                        q = (e, h - v.cave, c)
                        if any(s[0] <= q[0] <= s[3] and s[1] <= q[1] <= s[4] and s[2] <= q[2] <= s[5] for s in salles):
                            continue
                        l.append((RANG.get(m, 5), (e * 7919 ^ c * 104729 ^ h * 31) % 1009, q, m, face))
            for _, _, (x_, y_, z_), m, face in sorted(l)[:min(MAXI, 1 + int(t[i]) // PAR)]:
                taille = (B.PREVUS.get("heraliz_decors:" + m) or PROPS.get("heraliz_decors:" + m) or {}).get("taille") or [1, 1, 1]
                cases = [cellule((i_, j, -k_), face) for j in range(taille[1]) for k_ in range(taille[2]) for i_ in range(taille[0])]
                entier = all(v.dedans(x_ + d[0], y_ + d[1], z_ + d[2]) and (v.nom_de(x_ + d[0], y_ + d[1], z_ + d[2]) or "").startswith("heraliz_decors:" + m) for d in cases)
                f = T[m]
                if not entier:
                    continue
                famille = next((g for g in ("soins", "nourriture", "munitions") if g in f and ("t" not in f or (x_ + z_) % 3)), "t" if "t" in f else next(iter(f)))
                g = f[famille]
                bas = [n for n in g if n <= niv]
                out.append((x_, y_, z_, m, g[max(bas) if bas else min(g)], face))
                for d in cases:
                    pris[y_ + d[1] + v.cave, z_ + d[2], x_ + d[0]] = True
            if t[i] >= VIDE and niveaux and not pris[b][:, w].any():
                g = r & vide[y] & vide[y + 1] & ~seuil[y] & ~seuil[max(0, y - 1)]
                p = pl[y] & pl[y + 1]                                                         # un vrai mur, deux blocs de haut
                n_, s_, e_, o_ = (np.roll(p, *k) for k in ((1, 0), (-1, 0), (-1, 1), (1, 1)))
                coin = g & (n_ | s_) & (e_ | o_)
                l = [(int(tirage_(x_, y, z_)), x_, z_) for z_, x_ in np.argwhere(coin).tolist()]
                if l:
                    _, x_, z_ = min(l)
                    if not any(s[0] <= x_ <= s[3] and s[1] <= y - v.cave <= s[4] and s[2] <= z_ <= s[5] for s in salles):
                        k_ = COINS[min(5, max(1, niv))]
                        out.append((x_, y - v.cave, z_, "", k_[tirage_(z_, x_, y) % len(k_)], "south" if n_[z_, x_] else "north"))
                        pris[y, z_, x_] = True
    return out


def completer(v, cle=None):
    if not ACTIF:
        return v
    l = _VUS.get(cle) if cle is not None else None
    if l is None:
        l = chercher(v)
        if cle is not None:
            _VUS[cle] = l
    for x, y, z, m, neuf, face in l:
        if not m:                                                     # objet posé dans un coin
            if v.conteneur(x, y, z, neuf, face):
                COMPTE["coin"] += 1
            continue
        taille = (B.PREVUS.get("heraliz_decors:" + m) or PROPS.get("heraliz_decors:" + m) or {}).get("taille") or [1, 1, 1]
        for j in range(taille[1]):
            for k in range(taille[2]):
                for i in range(taille[0]):
                    d = cellule((i, j, -k), face)
                    v.pose(x + d[0], y + d[1], z + d[2], "l:%s[facing=%s]" % (neuf, face) if d == (0, 0, 0) else "l:partie[dx=%d,dy=%d,dz=%d]" % (d[0] + 3, d[1], d[2] + 3))
        v.loot.append((x, y, z, neuf))
        COMPTE[m] += 1
    return v
