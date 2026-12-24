"""Jardins, cours, allées, parkings, mobilier de rue : dessinés en plan sur les parcelles calculées par _urbain."""
import math
import random

import numpy as np

import _urbain as U
from _urbain import CLO, SOL, Lot, graine_de

VOITURES = ["vehicules_voiture_civile_1_verte", "vehicules_voiture_civile_1_rouge", "vehicules_voiture_civile_1_jaune", "vehicules_voiture_civile_5_bleue", "vehicules_voiture_civile_5_rouge",
            "vehicules_voiture_civile_5_jaune", "vehicules_voiture_civile_1_orange", "vehicules_pick_up", "vehicules_camionnette_verte", "vehicules_camionnette_rouge"]
EPAVES = ["u:epave_bleue", "u:epave_rouge", "u:epave_brulee"]
FLEURS = ["rose_bush", "lilac", "peony", "azure_bluet", "oxeye_daisy", "poppy", "cornflower", "allium", "white_tulip", "red_tulip"]


def seme(v, b, cle=""):
    return random.Random(graine_de(v.id, b["nom"], b["x"], b["z"], cle))


# ------------------------------------------------------------------------------------------------ annexes posées comme de vrais petits bâtiments
def annexes(v, styles=("pavillon", "maison", "village", "chalet"), part_garage=.45, part_abri=.55, part_serre=.13, part_bucher=.12):
    """Ajoute garages, abris, serres derrière ou à côté des maisons, s'il y a la place."""
    for b in list(v.b):
        if b["style"] not in styles or b.get("parent") is not None:
            continue
        al = seme(v, b, "annexe")
        v.lot = np.full((v.H, v.W), b["n"] + 1, np.int16)
        lo = Lot.__new__(Lot)
        lo.v, lo.b, lo.q = v, b, b["q"]
        lo.w = b["l"] if lo.q % 2 == 0 else b["p"]
        lo.p = b["p"] if lo.q % 2 == 0 else b["l"]
        a_garage = b["nom"] in ("pavillon_sous_sol", "maison_plain_pied")

        def poser(nom, i, j, dq=0, ecart=2, dmax=2.6):
            """(i, j) : coin local mini (gauche, le plus loin de la rue)."""
            f = U.fiche(nom, 0, (b["q"] + dq) % 4)
            l, p = (f.l, f.p) if b["q"] % 2 == 0 else (f.p, f.l)
            c = [lo.m(i, j), lo.m(i + l - 1, j + p - 1)]
            x, z = min(c[0][0], c[1][0]), min(c[0][1], c[1][1])
            e = v.pris.copy() if False else None  # noqa: F841
            i0, j0 = x - v.x0, z - v.z0
            if i0 < 2 or j0 < 2 or i0 + f.l > v.W - 2 or j0 + f.p > v.H - 2:
                return None
            c2 = (slice(j0, j0 + f.p), slice(i0, i0 + f.l))
            if v.defense[c2].any() or v.reserve[c2].any() or v.D[c2].min() < 2 or v.noneau[c2].min() < 4:
                return None
            g = v.pris[j0 - ecart:j0 + f.p + ecart, i0 - ecart:i0 + f.l + ecart]
            g2 = g[(g > 0) & (g != b["n"] + 1)]
            if g2.size or (v.pris[c2] > 0).any():
                return None
            a = v.sol[c2]
            if np.percentile(a, 95) - np.percentile(a, 5) > dmax:
                return None
            # pas dans le jardin du voisin : plus près de sa maison que des autres
            cx, cz = x + f.l / 2, z + f.p / 2
            moi = max(abs(cx - b["x"] - b["l"] / 2) - b["l"] / 2, abs(cz - b["z"] - b["p"] / 2) - b["p"] / 2)
            for w in v.b:
                if w["n"] != b["n"] and w.get("parent") is None:
                    if max(abs(cx - w["x"] - w["l"] / 2) - w["l"] / 2, abs(cz - w["z"] - w["p"] / 2) - w["p"] / 2) < moi + 1.5:
                        return None
            r = v.poser(nom, x, z, (b["q"] + dq) % 4, graine=al.randrange(6), style="annexe", verifier=False)
            r["parent"] = b["n"]
            return r
        if not a_garage and al.random() < part_garage:
            nom = al.choice(("urbain_garage", "jardin_garage", "urbain_garage"))
            g = 9 if nom == "urbain_garage" else 12
            for i, j in ((lo.w + 1, -lo.p + 2), (-g, -lo.p + 2), (lo.w + 1, -lo.p - 4), (-g, -lo.p - 4), (lo.w + 2, -lo.p + 6)):
                r = poser(nom, i, j)
                if r:
                    r["garage"] = True
                    break
        t = al.random()
        petit = al.choice(("urbain_serre", "jardin_serre")) if t < part_serre else al.choice(("urbain_bucher", "jardin_bois")) if t < part_serre + part_bucher else \
            al.choice(("urbain_abri", "jardin_cabanon")) if t < part_serre + part_bucher + part_abri else None
        if petit:
            l = [(i, -lo.p - dj) for dj in (13, 12, 14, 11, 10, 9) for i in (0, lo.w - 6, 3, lo.w - 9, -3, lo.w - 2)]
            al.shuffle(l)
            for i, j in l:
                if poser(petit, i, j, dq=al.choice((0, 0, 1, 3)) if petit not in ("urbain_bucher", "jardin_bois") else 0):
                    break
        autre = al.choice((None, None, "jardin_tonnelle", "jardin_barbecue", "jardin_jeux", "jardin_niche", "jardin_potager", None))
        if autre:
            f = U.fiche(autre, 0, b["q"])
            l, q = (f.l, f.p) if b["q"] % 2 == 0 else (f.p, f.l)
            c = [(i, -lo.p - q - dj) for dj in (1, 2, 3, 5) for i in range(-3, lo.w + 4 - l, 2)]
            al.shuffle(c)
            for i, j in c[:14]:
                if poser(autre, i, j, ecart=1):
                    break
    v.lot = None


# ------------------------------------------------------------------------------------------------ morceaux de jardin
def allee(lo, i, j, mat, large=2, sens=1, loin=46):
    """Du pas de la porte (i, j) jusqu'à la rue, tout droit. Vrai si la rue est atteinte."""
    v, arrive = lo.v, False
    cols = [i + k * sens for k in range(large)]
    for c in cols:
        for jj in range(j, j + loin):
            x, z = lo.m(c, jj)
            a, d = x - v.x0, z - v.z0
            if not (0 <= a < v.W and 0 <= d < v.H):
                break
            if v.zv[d, a]:
                arrive = True
                break
            if v.lot[d, a] != lo.n:
                break
            v.des.sol[d, a] = SOL[mat]
            v.des.libre[d, a] = False
    return arrive


def entrees_locales(lo):
    """[(i, j, face locale, principale)] des portes du bâtiment."""
    out = []
    for x, z, f, p in lo.f.entrees:
        i, j = lo.inv(lo.b["x"] + x, lo.b["z"] + z)
        out.append((i, j, U.FACES[(U.FACES.index(f) - lo.q) % 4], p))
    return out


def colonnes_libres(lo, cote, j0=-8, j1=0, maxi=9):
    """Largeur libre à côté de la maison (cote « g » ou « d »)."""
    n = 0
    for k in range(1, maxi + 1):
        i = -k if cote == "g" else lo.w - 1 + k
        if not all(lo.ok(i, j) for j in range(j0, j1 + 1)):
            break
        n = k
    return n


def semer_massif(lo, cases, al, dens=.8, terre=True):
    """Massif de fleurs et d'arbustes sur une bande de terre."""
    g = al.choice((("rose_bush", "oxeye_daisy", "azure_bluet"), ("lilac", "peony", "white_tulip"), ("poppy", "cornflower", "oxeye_daisy"), ("sweet_berry_bush[age=1]", "fern", "azure_bluet")))
    for i, j in cases:
        if not lo.ok(i, j):
            continue
        if terre:
            lo.sol(i, j, i, j, "terre")
        r = al.random()
        if r < dens:
            f = g[0] if r < dens * .35 else g[1] if r < dens * .7 else g[2]
            if f in ("rose_bush", "lilac", "peony"):
                lo.objet("b", i, j, f + "[half=lower]|" + f + "[half=upper]")
            else:
                lo.objet("b", i, j, f)
        else:
            lo.prendre(i, j, i, j)


def potager(lo, i, j, l, p, al):
    """Planches de légumes séparées par des passe-pieds, un peu envahies."""
    cult = [("carrots[age=%d]", 7), ("potatoes[age=%d]", 7), ("beetroots[age=%d]", 3), ("wheat[age=%d]", 7), ("pumpkin", 0), None]
    k = 0
    for a in range(i, i + l):
        if (a - i) % 3 == 2:
            for b in range(j, j + p):
                lo.sol(a, b, a, b, "terre", prendre=True)
            continue
        if (a - i) % 3 == 0:
            c = al.choice(cult)
            k += 1
        for b in range(j, j + p):
            lo.sol(a, b, a, b, "labour")
            if c and al.random() < .78:
                if c[0] == "pumpkin":
                    if al.random() < .22:
                        lo.objet("b", a, b, "carved_pumpkin[facing=south]" if False else "pumpkin")
                    else:
                        lo.prendre(a, b, a, b)
                else:
                    lo.objet("b", a, b, c[0] % al.randint(2 if c[1] > 3 else 1, c[1]))
            else:
                lo.prendre(a, b, a, b)


def verger(lo, i0, i1, j0, j1, al, n=2, ecart=6):
    """Quelques arbres fruitiers ou d'ornement."""
    poses = []
    c = [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]
    al.shuffle(c)
    for i, j in c:
        if len(poses) >= n:
            break
        if all((i - a) ** 2 + (j - b) ** 2 >= ecart ** 2 for a, b in poses) and lo.rect(i, j, i, j, 1):
            x, z = lo.m(i, j)
            u, w = z - lo.v.z0, x - lo.v.x0
            if lo.v.D[u, w] < 3 or lo.v.pris[max(0, u - 3):u + 4, max(0, w - 3):w + 4].any():
                continue
            fam, k, r = al.choice((("chene", 0, 4), ("chene", 1, 4), ("bouleau", 0, 3), ("bouleau", 1, 3), ("hetre", 0, 4), ("chene", 2, 5)))
            lo.arbre(i, j, fam, k, r)
            poses.append((i, j))
    return poses


def voiture(lo, i, j, al, face="south", epave=.25):
    """Voiture au milieu d'une place de 4 × 7 dont (i, j) est le coin mini."""
    if al.random() < epave:
        lo.objet("voiture", i + 1, j + 3, al.choice(EPAVES), face)
    else:
        lo.objet("voiture", i + 1 if face == "south" else i + 2, j + 3, al.choice(VOITURES), face)
    lo.prendre(i, j, i + 3, j + 6)


# ------------------------------------------------------------------------------------------------ jardins par style
CLOT_RUE = ["muret", "haie", "mur_grille", "haie_claire", "muret_mousse", "cloture_bois", "haie_basse", "muret_beton", "palissade", "haie_folle"]
CLOT_COTE = ["haie", "grillage", "palissade", "haie_folle", "cloture_bois", "haie_sombre", "grillage"]


def jardin(v, b):
    """Jardin complet d'une maison."""
    lo, al = Lot(v, b), seme(v, b, "jardin")
    w, p = lo.w, lo.p
    ent = entrees_locales(lo)
    mat = al.choice(("dalles", "gravier", "paves", "beton", "dalles", "gravier"))
    lo.sol(-30, -p - 30, w + 30, 40, "pelouse")
    # allée de la porte à la rue
    devant = [e for e in ent if e[2] == "south"]
    for k, (i, j, f, pr) in enumerate(devant):
        if pr or b["nom"] == "maison_plain_pied":
            large = 2 if pr else 4
            g = -1 if i > w / 2 else 1
            if pr:
                allee(lo, i, j, mat, large, g)
            else:
                allee(lo, i - 1, j, "gravier", 4, 1)
    # accès voiture : vers le garage du pavillon, le garage à part, ou une place sur le côté
    ann = [a for a in v.b if a.get("parent") == b["n"]]
    fait = b["nom"] == "maison_plain_pied"
    matv = al.choice(("gravier", "asphalte", "beton", "gravier", "rails"))

    def acces(i0, j0, large=4):
        ok = False
        for c in range(i0, i0 + large):
            if matv == "rails" and c - i0 in (1, 2):
                r = allee(lo, c, j0, "pelouse", 1)
            else:
                r = allee(lo, c, j0, "dalles" if matv == "rails" else matv, 1)
            ok |= r
        return ok
    if b["nom"] == "pavillon_sous_sol":
        i = 9
        acces(i, 0)
        fait = True
    for a in ann:
        if a.get("garage"):
            la = Lot(v, a)
            x, z = la.m(2, 1)
            i, j = lo.inv(x, z)
            i2, _ = lo.inv(*la.m(5, 1))
            acces(min(i, i2), j)
            if al.random() < .5 and j < -8:
                voiture(lo, min(i, i2), -7, al, al.choice(("south", "north")))
            fait = True
    if not fait:
        g, d = colonnes_libres(lo, "g"), colonnes_libres(lo, "d")
        if max(g, d) >= 5 and al.random() < .7:
            i0 = -5 if g > d else w + 1
            acces(i0, -9)
            if al.random() < .6:
                voiture(lo, i0, al.choice((-8, -7)), al, al.choice(("south", "north")))
    # boîte aux lettres et poubelle à l'entrée
    pr = [e for e in devant if e[3]]
    if pr:
        i, j = pr[0][0], pr[0][1]
        for jj in range(j + 1, j + 40):
            x, z = lo.m(i, jj + 1)
            if v.zv[min(v.H - 1, max(0, z - v.z0)), min(v.W - 1, max(0, x - v.x0))]:
                g = 1 if i > w / 2 else -1
                for c in (i + g, i + 2 * g, i - 2 * g, i - 3 * g):
                    if lo.ok(c, jj):
                        lo.loot(c, jj, "t2_boite_aux_lettres", "south") if al.random() < .35 else lo.prop(c, jj, "boite_lettres_pied", "south")
                        break
                break
    # massif au pied de la façade
    if al.random() < .6:
        semer_massif(lo, [(i, 1) for i in range(1, w - 1)], al, .7)
    # derrière : terrasse, potager, jeux, arbres, linge
    ar = [e for e in ent if e[2] == "north"]
    ie = ar[0][0] if ar else w // 2
    fond = -p
    t = lo.chercher(6, 4, max(-2, ie - 5), ie, fond - 5, fond - 4, 0, note=lambda i, j: abs(i + 2 - ie) + 3 * abs(j - fond + 4))
    if t:
        i, j = t
        lo.sol(i, j, i + 5, fond, al.choice(("dalles", "planches", "dalle_sable", "paves")))
        s = al.random()
        lo.prop(i + 1, j + 1, "table_bistrot")
        lo.prop(i + 2, j + 1, "chaise_bistrot", "west")
        lo.prop(i, j + 1, "chaise_bistrot", "east") if s < .7 else None
        if s < .5:
            lo.prop(i + 4, j + 1, "barbecue", "south")
        elif s < .8:
            lo.prop(i + 4, j + 1, "transat", "south", 1, 2)
        lo.prendre(i, j, i + 5, j + 3)
    if al.random() < .55:
        l, q = al.choice(((8, 5), (5, 7), (8, 6), (5, 5)))
        c = lo.chercher(l, q, -6, w + 6 - l, fond - 15, fond - 2 - q, 1, note=lambda i, j: j + abs(i - w / 2) * .1 + al.random() * 3)
        if c:
            potager(lo, c[0], c[1], l, q, al)
            if al.random() < .5:
                k = lo.chercher(2, 1, c[0] - 2, c[0] + l, c[1] - 2, c[1] + q, 0)
                if k:
                    lo.loot(k[0], k[1], "t2_brouette", "south")
    if al.random() < .35:
        c = lo.chercher(5, 4, -6, w + 1, fond - 15, fond - 5, 1, al=al)
        if c:
            lo.sol(c[0], c[1], c[0] + 4, c[1] + 3, "sable")
            lo.prop(c[0] + 1, c[1] + 2, "balancoire", "south", 3, 1) if al.random() < .6 else lo.prop(c[0] + 1, c[1] + 2, "toboggan", "south", 1, 2)
            lo.prendre(c[0], c[1], c[0] + 4, c[1] + 3)
    if al.random() < .4:
        c = lo.chercher(4, 2, -6, w + 2, fond - 14, fond - 3, 1, al=al)
        if c:
            lo.prop(c[0] + 1, c[1] + 1, "corde_linge", "south", 2, 1)
    if al.random() < .25:
        c = lo.chercher(2, 2, -6, w + 4, fond - 12, fond - 2, 0, al=al)
        if c:
            lo.prop(c[0], c[1] + 1, "niche_chien", "south")
    if al.random() < .28:
        c = lo.chercher(2, 1, -7, w + 5, fond - 14, fond - 2, 0, al=al)
        if c:
            lo.loot(c[0], c[1], al.choice(("t2_clapier", "t2_coffre_jardin", "t2_sacs_engrais", "t2_brouette")), al.choice(("south", "north")))
    verger(lo, -8, w + 7, fond - 16, fond - 3, al, al.choice((1, 2, 2, 3)))
    verger(lo, -8, w + 7, 3, 14, al, al.choice((0, 0, 1, 1)), 7)
    # deux ou trois arbustes devant
    for _ in range(al.choice((0, 1, 2, 3))):
        c = lo.chercher(1, 1, -6, w + 5, 2, 9, 1, al=al)
        if c:
            lo.arbre(c[0], c[1], al.choice(("buisson_vert", "buisson_clair", "buisson_fleuri")), al.randrange(8), 1)
    b["clot"] = dict(rue=al.choice(CLOT_RUE), cote=al.choice(CLOT_COTE), fond=al.choice(CLOT_COTE))


def poteaux(v):
    """Piliers de chaque côté des ouvertures des murets, et passages d'un jardin à l'autre."""
    clo, H, W = v.des.cloture, v.H, v.W
    pil = {CLO["muret"]: "pilier", CLO["mur_grille"]: "pilier", CLO["muret_mousse"]: "pilier", CLO["mur_haut"]: "pilier", CLO["mur_brique"]: "pilier_brique", CLO["muret_beton"]: "pilier", CLO["mur_enduit"]: "pilier"}
    ouv = (v.D < 1.5) & (v.zv == 0) & ~v.des.libre & (clo == 0) & (v.lot > 0) & (v.pris == 0)
    src = clo.copy()
    for j, i in np.argwhere((clo > 0) & (v.D < 1.5)):
        if src[j, i] in pil and any(0 <= j + a < H and 0 <= i + c < W and ouv[j + a, i + c] for a, c in ((0, 1), (0, -1), (1, 0), (-1, 0))):
            clo[j, i] = CLO[pil[src[j, i]]]


def breches(v, part=.6):
    """Un trou de deux cases dans les clôtures entre jardins : on passe de l'un à l'autre."""
    clo, lot = v.des.cloture, v.lot
    paires = {}
    for j, i in np.argwhere((clo > 0) & (v.D > 3)):
        a = lot[j, i]
        for dj, di in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            q = lot[j + dj, i + di] if 0 <= j + dj < v.H and 0 <= i + di < v.W else 0
            if q != a:
                paires.setdefault((min(a, q), max(a, q)), []).append((j, i))
    al = random.Random(graine_de(v.id, "breches"))
    for k, l in sorted(paires.items()):
        if len(l) < 8 or al.random() > part:
            continue
        l = sorted(set(l))
        j, i = al.choice(l[2:-2])
        for a, c in l:
            if abs(a - j) + abs(c - i) <= 1:
                clo[a, c] = 0
                v.des.libre[a, c] = False


# ------------------------------------------------------------------------------------------------ mobilier de rue
def lampadaires(v, rues=None, pas=26, allumes=.35, bloc_mat=3):
    """Lampadaires au bord extérieur du trottoir, en quinconce."""
    al = random.Random(graine_de(v.id, "lampes"))
    for r in v.rues.values():
        if (rues and r.nom not in rues) or r.tr < 1 or r.classe in ("chemin", "sentier"):
            continue
        d, k = 9.0, al.randrange(2)
        p_ = pas if r.classe != "ruelle" else pas * .8
        while d < r.L - 5:
            P, T, N = r.a(d)
            s = 1 if k % 2 else -1
            e = r.demi - .7
            x, z = math.floor(P[0] + N[0] * s * e), math.floor(P[1] + N[1] * s * e)
            i, j = x - v.x0, z - v.z0
            if 0 <= i < v.W and 0 <= j < v.H and v.zv[j, i] in (2, 3) and v.D[j, i] == 0 and v.des.libre[j, i] and not v.vo.pont[j, i]:
                n = -N * s
                f = max(("south", "west", "north", "east"), key=lambda q: dict(south=n[1], north=-n[1], east=n[0], west=-n[0])[q])
                t = al.random()
                tete = "u:lampadaire_tete_allumee[facing=%s]" if t < allumes else "u:lampadaire_tete[facing=%s]"
                v.des.objet("b", x, z, "|".join(["u:lampadaire_pied[facing=%s]"] + ["u:lampadaire_mat[facing=%s]"] * bloc_mat + [tete]), f, {"rue": 1})
                v.des.libre[j, i] = False
            d += p_ / 2 + al.uniform(-2, 2)
            k += 1


def garees(v, rues=None, part=.3, pas=11, epave=.3):
    """Voitures le long des trottoirs, et quelques-unes abandonnées en travers."""
    al = random.Random(graine_de(v.id, "voitures"))
    for r in v.rues.values():
        if (rues and r.nom not in rues) or r.classe not in ("avenue", "rue"):
            continue
        d = 14.0
        while d < r.L - 14:
            P, T, N = r.a(d)
            axe = max(abs(T[0]), abs(T[1]))
            pres = min((math.hypot(*(P - q.P[::8]).T) if False else float(np.hypot(q.P[:, 0] - P[0], q.P[:, 1] - P[1]).min()) for q in v.rues.values() if q.nom != r.nom), default=99)
            if al.random() < part and axe > .93 and pres > 16 and not v.vo.pont[int(P[1]) - v.z0, int(P[0]) - v.x0]:
                s = al.choice((-1, 1))
                e = r.ch - 1.6
                x, z = P + N * s * e
                f = ("east" if T[0] > 0 else "west") if abs(T[0]) > abs(T[1]) else ("south" if T[1] > 0 else "north")
                if s < 0:
                    f = U.FACES[(U.FACES.index(f) + 2) % 4]
                nom = al.choice(EPAVES) if al.random() < epave else al.choice(VOITURES)
                v.des.objet("voiture", math.floor(x), math.floor(z), nom, f, {"rue": 1})
            d += pas + al.uniform(-2, 6)


# ================================================================================================ espaces publics, en coordonnées du monde
def cases(v, poly=None, x0=None, z0=None, x1=None, z1=None):
    """Masque [z, x] d'un polygone ou d'un rectangle (bornes comprises)."""
    if poly is not None:
        return v.masque(poly)
    m = np.zeros((v.H, v.W), bool)
    m[z0 - v.z0:z1 - v.z0 + 1, x0 - v.x0:x1 - v.x0 + 1] = True
    return m


def reserver(v, m):
    """Aucun bâtiment automatique là-dessus."""
    v.reserve[m] = 1


def etaler(v, m, code, prendre=False):
    """Change le sol des cases du masque (jamais une voie ni un bâtiment)."""
    t = m & (v.zv == 0) & ~v.eau
    v.des.sol[t] = SOL[code]
    if prendre:
        v.des.libre[t] = False
    return t


def ligne_cloture(v, pts, nom, trous=()):
    """Clôture le long d'une ligne brisée ; trous : [(x, z, rayon)]."""
    for a, b in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) or 1
        av = None
        for k in range(n + 1):
            x, z = round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n)
            l = [(x, z)]
            if av and av[0] != x and av[1] != z:
                l.append((x, av[1]))
            av = (x, z)
            for x_, z_ in l:
                i, j = x_ - v.x0, z_ - v.z0
                if not (0 <= i < v.W and 0 <= j < v.H) or v.zv[j, i] or v.pris[j, i] or v.eau[j, i] or not v.des.libre[j, i]:
                    continue
                if any((x_ - p) ** 2 + (z_ - q) ** 2 < r * r for p, q, r in trous):
                    continue
                v.des.cloture[j, i] = CLO[nom]


def objet(v, t, x, z, *reste, rue=False):
    i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
    if not (0 <= i < v.W and 0 <= j < v.H):
        return False
    v.des.objet(t, math.floor(x), math.floor(z), *reste, *([{"rue": 1}] if rue else []))
    v.des.libre[j, i] = False
    return True


def arbre(v, x, z, fam, k, r=5, rue=False):
    i, j = int(x) - v.x0, int(z) - v.z0
    if not (2 <= i < v.W - 2 and 2 <= j < v.H - 2) or v.pris[j - 2:j + 3, i - 2:i + 3].any() or v.eau[j, i]:
        return False
    v.des.objet("arbre", int(x), int(z), fam, k, r, *([{"rue": 1}] if rue else []))
    v.des.libre[j, i] = False
    v.des.cloture[j, i] = 0
    return True


def alignement(v, rue, cote, d0, d1, ecart, pas=12, fam="hetre", ks=(1, 2, 3), al=None, rue_ok=False):
    """Arbres en ligne le long d'une rue, à `ecart` du bord extérieur du trottoir."""
    r = v.rues[rue]
    al = al or random.Random(graine_de(v.id, rue, cote, "arbres"))
    d = d0
    d1 = r.L + d1 if d1 <= 0 else d1
    n = 0
    while d <= d1:
        P, T, N = r.a(d)
        s = 1 if cote == "d" else -1
        x, z = P + N * s * (r.demi + ecart)
        i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
        if 0 <= i < v.W and 0 <= j < v.H and (v.zv[j, i] == 0 or rue_ok) and v.D[max(0, j - 1):j + 2, max(0, i - 1):i + 2].min() >= 0:
            if al.random() < .93 and arbre(v, math.floor(x), math.floor(z), fam, al.choice(ks), 4, rue=rue_ok):
                n += 1
        d += pas + al.uniform(-1.5, 1.5)
    return n


def parking(v, x0, z0, x1, z1, sens="x", al=None, plein=.28, sol="asphalte", lampes=True, entrees=(), rangs=None):
    """Parking : rangées de places de 4 × 7 séparées par des bandes, allées de 7 entre deux rangées. sens : direction des rangées."""
    al = al or random.Random(graine_de(v.id, x0, z0, "parking"))
    m = cases(v, x0=x0, z0=z0, x1=x1, z1=z1)
    etaler(v, m, sol, True)
    v.des.plats.append([x0, z0, x1, z1, None, "pente"])
    L, P = (x1 - x0 + 1, z1 - z0 + 1) if sens == "x" else (z1 - z0 + 1, x1 - x0 + 1)
    j, k = 0, 0
    rangees = []
    while j + 7 <= P:
        rangees.append((j, "bas" if k % 2 == 0 else "haut"))
        j += 14 if k % 2 == 0 else 7
        k += 1
    for nr, (j, _) in enumerate(rangees):
        if rangs is not None and nr not in rangs:
            continue
        for i in range(2, L - 4, 5):
            if nr == 0 and any(e - 3 <= i <= e + 7 for e in entrees):
                continue
            for q in range(7):
                a, b = (x0 + i, z0 + j + q) if sens == "x" else (x0 + j + q, z0 + i)
                if q < 6:
                    v.des.objet("sol", a, b, "d:marquage_blanc")
            if i + 5 < L - 1 and al.random() < plein:
                a, b = (x0 + i + 1, z0 + j) if sens == "x" else (x0 + j, z0 + i + 1)
                nom = al.choice(EPAVES) if al.random() < .3 else al.choice(VOITURES)
                f = al.choice(("south", "north")) if sens == "x" else al.choice(("east", "west"))
                if sens == "x":
                    v.des.objet("voiture", a + (1 if f == "south" or ":" in nom else 2), b + 3, nom, f)
                else:
                    v.des.objet("voiture", a + 3, b + (2 if f == "east" or ":" in nom else 1), nom, f)
    if lampes:
        for i in range(12, L - 6, 25):
            for j in range(10, P - 3, 21):
                a, b = (x0 + i, z0 + j) if sens == "x" else (x0 + j, z0 + i)
                f = al.choice(("north", "south"))
                v.des.objet("b", a, b, "|".join(["u:lampadaire_pied[facing=%s]"] + ["u:lampadaire_mat[facing=%s]"] * 4 + ["u:lampadaire_tete[facing=%s]"]), f)


def terrain_foot(v, x0, z0, L=70, P=44, sens="x", al=None):
    """Terrain de football : pelouse, lignes, deux buts, main courante, quelques trous. Rend le rectangle."""
    al = al or random.Random(graine_de(v.id, x0, z0, "foot"))
    l, p = (L, P) if sens == "x" else (P, L)
    m = cases(v, x0=x0, z0=z0, x1=x0 + l - 1, z1=z0 + p - 1)
    etaler(v, m, "terrain_sport", True)
    v.des.plats.append([x0, z0, x0 + l - 1, z0 + p - 1, None])

    def trait(a, b):
        x, z = (x0 + a, z0 + b) if sens == "x" else (x0 + b, z0 + a)
        if al.random() < .90:
            v.des.objet("sol", x, z, "d:marquage_blanc")
    for a in range(2, L - 2):
        trait(a, 2)
        trait(a, P - 3)
    for b in range(3, P - 3):
        trait(2, b)
        trait(L - 3, b)
        trait(L // 2, b)
    c = P // 2
    for t in range(0, 360, 6):                                         # rond central
        a, b = round(L // 2 + 7 * math.cos(math.radians(t))), round(c + 7 * math.sin(math.radians(t)))
        if a != L // 2:
            trait(a, b)
    for s in (1, -1):                                                 # surfaces de réparation
        o = 2 if s == 1 else L - 3
        for a in range(1, 11):
            trait(o + s * a, c - 11)
            trait(o + s * a, c + 11)
        for b in range(c - 11, c + 12):
            trait(o + s * 11, b)
        for b in (c - 3, c + 3):                                      # but : deux poteaux, une barre
            x, z = (x0 + o, z0 + b) if sens == "x" else (x0 + b, z0 + o)
            v.des.objet("b", x, z, "birch_fence|birch_fence|birch_fence")
        for b in range(c - 2, c + 3):
            x, z = (x0 + o, z0 + b) if sens == "x" else (x0 + b, z0 + o)
            v.des.objet("b", x, z, "air|air|birch_fence")
    return x0, z0, x0 + l - 1, z0 + p - 1


def champ(v, poly, culture="wheat[age=7]", sens="x", al=None, vide=.12, cloture="barbele"):
    """Champ cultivé : sillons, une bande sur deux en herbe par endroits, clôture autour."""
    al = al or random.Random(graine_de(v.id, str(poly[0]), "champ"))
    m = v.masque(poly) & (v.zv == 0) & ~v.eau & (v.pris == 0) & (v.lot == 0 if getattr(v, "lot", None) is not None else True)
    t = nd_erode(m, 2)
    rg = np.random.default_rng(graine_de(v.id, str(poly[0])))
    from scipy import ndimage as nd
    b = nd.gaussian_filter(rg.normal(size=m.shape), 4)
    b /= b.std()
    for j, i in np.argwhere(t):
        k = i if sens == "z" else j
        if k % 9 == 8:
            continue
        x, z = i + v.x0, j + v.z0
        if b[j, i] < 1.25:
            v.des.sol[j, i] = SOL["labour"]
            if rg.random() > vide and b[j, i] < 1.0:
                v.des.objet("b", x, z, culture)
        v.des.libre[j, i] = False
    if cloture:
        bord = m & ~nd_erode(m, 1)
        v.des.cloture[bord & (v.des.libre)] = CLO[cloture]
    return t


def nd_erode(m, n):
    from scipy import ndimage as nd
    return nd.binary_erosion(m, iterations=n)


def quai(v, rue, cote, d0, d1, loin=22, parapet="parapet", sol="pierre", escaliers=2):
    """Berge en pierre entre une rue et l'eau : sol de quai à la hauteur du trottoir, mur jusqu'au lit, parapet, escaliers vers l'eau."""
    r = v.rues[rue]
    d1 = r.L + d1 if d1 <= 0 else d1
    s = 1 if cote == "d" else -1
    m = np.zeros((v.H, v.W), bool)
    for d in np.arange(d0, d1, .5):
        P, T, N = r.a(d)
        for e in np.arange(r.demi - 1, loin, .5):
            x, z = P + N * s * e
            i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
            if not (0 <= i < v.W and 0 <= j < v.H) or v.eau[j, i]:
                break
            if v.zv[j, i] == 0 and v.pris[j, i] == 0:
                m[j, i] = True
        else:
            continue
    from scipy import ndimage as nd
    m = nd.binary_closing(m, iterations=1) & (v.zv == 0) & ~v.eau & (v.pris == 0)
    d, (jj, ii) = nd.distance_transform_edt(v.zv == 0, return_indices=True)
    y = np.floor(v.top[jj, ii] + .3).astype(int)
    bord = m & (nd.binary_dilation(v.eau, np.ones((3, 3), bool)))
    if not hasattr(v.des, "quai"):
        v.des.quai = np.zeros((v.H, v.W), np.uint8)
        v.des.quai_y = np.zeros((v.H, v.W), np.int16)
    v.des.quai[m] = 1
    v.des.quai[bord] = 2
    v.des.quai_y[m] = y[m]
    v.des.sol[m] = SOL[sol]
    v.des.cloture[bord] = CLO[parapet]
    return m


# ------------------------------------------------------------------------------------------------ cours et abords des immeubles et des grands bâtiments
def cour(v, b):
    """Cour arrière d'un immeuble ou d'une maison mitoyenne : sol dur, murs, poubelles, vélos, un arbre, du linge."""
    lo, al = Lot(v, b), seme(v, b, "cour")
    w, p = lo.w, lo.p
    lo.sol(-6, 1, w + 6, 12, al.choice(("dalles", "paves", "paves")))
    lo.sol(-6, -p - 30, w + 6, -p, al.choice(("gravier", "paves", "beton", "pave_rond", "pelouse")))
    for i, j, f, pr in entrees_locales(lo):
        if f == "south":
            allee(lo, i, j + 1, "dalles", 2, 1, 8)
        elif f == "north":
            for k in range(1, 9):
                lo.sol(i, j - k, i + 1, j - k, "dalles", prendre=True)
    f0 = -p
    for nom, n, ch in (("t1_bac_roulant", 1, .7), ("t1_sacs_poubelle", 1, .5), ("t1_bac_recyclage", 1, .35), ("t1_cartons_ecrases", 1, .25)):
        if al.random() < ch:
            c = lo.chercher(1, 1, 1, w - 2, f0 - 3, f0 - 1, 0, al=al)
            if c:
                lo.loot(c[0], c[1], nom, "north")
    if al.random() < .4:
        c = lo.chercher(2, 1, 0, w - 2, f0 - 9, f0 - 2, 0, al=al)
        if c:
            lo.prop(c[0], c[1], "velo_abandonne", "north", 2, 1)
    if al.random() < .35:
        c = lo.chercher(4, 2, 0, w - 4, f0 - 12, f0 - 4, 0, al=al)
        if c:
            lo.prop(c[0] + 1, c[1] + 1, "corde_linge", "south", 2, 1)
    if al.random() < .5:
        verger(lo, 2, w - 3, f0 - 13, f0 - 6, al, 1)
    if al.random() < .3:
        c = lo.chercher(2, 1, 0, w - 2, f0 - 12, f0 - 3, 0, al=al)
        if c:
            lo.loot(c[0], c[1], al.choice(("t2_coffre_jardin", "t1_palette_cartons")), "south")
    b["clot"] = dict(rue=None, cote=al.choice(("mur_haut", "mur_brique", "mur_enduit", "mur_haut", "grillage_haut")), fond=al.choice(("mur_haut", "mur_brique", "grillage", None)))


def parvis(v, b, sol="dalles", arbres=2):
    """Devant et autour d'un grand bâtiment public : dallage devant, pelouse et arbustes sur les côtés, bancs et arbres."""
    lo, al = Lot(v, b), seme(v, b, "parvis")
    w, p = lo.w, lo.p
    lo.sol(-20, -p - 20, w + 20, 30, "pelouse")
    lo.sol(-1, -4, w, 30, sol)
    for i, j, f, pr in entrees_locales(lo):
        if f == "south":
            allee(lo, i, j + 1, sol, 4, 1, 30)
        elif f == "north":
            for k in range(1, 12):
                lo.sol(i, j - k, i + 1, j - k, sol, prendre=True)
    for i in (3, w - 4):
        if lo.rect(i, 3, i, 3, 1):
            lo.prop(i, 3, "banc_parc", "south")
    for k in range(arbres):
        for i in ((2, w - 3) if k == 0 else (-5, w + 4)):
            c = lo.chercher(1, 1, i - 2, i + 2, 4, 12, 1, al=al)
            if c and lo.v.D[lo.m(*c)[1] - v.z0, lo.m(*c)[0] - v.x0] > 2:
                lo.arbre(c[0], c[1], "hetre", al.choice((0, 1)), 4)
    verger(lo, -9, w + 8, -p - 9, -2, al, 3, 7)
    b["clot"] = dict(rue=None, cote="haie", fond=al.choice(("haie", "grillage")))


def abords(v, b):
    """Abords d'un commerce : bitume, bennes derrière."""
    lo, al = Lot(v, b), seme(v, b, "abords")
    w, p = lo.w, lo.p
    lo.sol(-20, -p - 20, w + 20, 30, "asphalte")
    for k in range(3):
        c = lo.chercher(2, 1, 0, w - 2, -p - 7, -p - 2, 0, al=al)
        if c:
            lo.loot(c[0], c[1], "t1_benne", "north")
    b["clot"] = dict(rue=None, cote="grillage_haut", fond="grillage_haut")


def corps_de_ferme(v, b):
    """Cour de ferme : terre et gravier, clôtures de champ, fumier, outils."""
    lo, al = Lot(v, b), seme(v, b, "ferme")
    w, p = lo.w, lo.p
    lo.sol(-20, -p - 20, w + 20, 30, "herbe_haute")
    lo.sol(-3, -p - 3, w + 2, 6, "terre")
    for i, j, f, pr in entrees_locales(lo):
        if f == "south":
            allee(lo, i - 1, j + 1, "gravier", 4, 1, 40)
    for k in range(3):
        c = lo.chercher(2, 2, -6, w + 5, -p - 8, 5, 0, al=al)
        if c:
            lo.loot(c[0], c[1], al.choice(("t2_bottes_paille", "t2_caisse_ferme", "t2_sacs_grain", "t2_bidons_lait")), "south")
    verger(lo, -12, w + 10, -p - 12, -2, al, 3, 8)
    b["clot"] = dict(rue="muret_mousse", cote="cloture_bois", fond="barbele")


def tout_amenager(v):
    """Aménage chaque parcelle selon son style."""
    for b in v.b:
        if b.get("parent") is not None:
            continue
        s = b["style"]
        if s in ("pavillon", "maison", "village", "chalet"):
            jardin(v, b)
        elif s in ("mitoyen", "centre"):
            cour(v, b)
        elif s == "public":
            parvis(v, b)
        elif s == "commerce":
            abords(v, b)
        elif s == "ferme":
            corps_de_ferme(v, b)
