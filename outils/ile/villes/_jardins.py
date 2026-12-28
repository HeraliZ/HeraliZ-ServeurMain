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
    if U.A.actif():                                                    # bâtiments de l'ancienne carte : aucun cabanon ni garage fabriqué à côté
        return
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
            fam, k, r = al.choice((("pommier", 1, 4), ("pommier", 2, 4), ("pommier", 0, 4), ("bouleau", 0, 3), ("bouleau", 1, 3), ("chene", 0, 4), ("chene", 1, 4), ("hetre", 0, 4), ("tilleul", 1, 4)))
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
CLOT_RUE = ["muret", "muret", "mur_grille", "mur_grille", "grille", "haie", "haie_claire", "muret_mousse", "cloture_bois", "muret_beton", "palissade", "mur_haut", "haie_folle", "haie_basse"]
CLOT_COTE = ["haie", "grillage", "palissade", "haie_folle", "cloture_bois", "haie_sombre", "grillage"]


def jardin(v, b):
    """Jardin complet d'une maison."""
    lo, al = Lot(v, b), seme(v, b, "jardin")
    seuil_arriere(v, b, lo)
    w, p = lo.w, lo.p
    ent = entrees_locales(lo)
    mat = al.choice(("dalles", "gravier", "paves", "beton", "dalles", "gravier"))
    folle = b["opts"].get("degats", 0) >= 2 or al.random() < .22          # maison abandonnée depuis longtemps : le jardin a repris ses droits
    lo.sol(-30, -p - 30, w + 30, 40, "herbe_haute" if folle else "pelouse")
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
    if folle:                                                         # ronces et rejets
        for _ in range(al.randint(3, 6)):
            c = lo.chercher(1, 1, -7, w + 6, fond - 13, 10, 1, al=al)
            if c:
                lo.arbre(c[0], c[1], al.choice(("buisson_vert", "buisson_clair", "buisson_vert")), al.randrange(8), 1)
    b["clot"] = dict(rue="haie_folle" if folle and al.random() < .5 else al.choice(CLOT_RUE), cote=al.choice(CLOT_COTE), fond=al.choice(CLOT_COTE))


def poteaux(v):
    """Piliers de chaque côté des ouvertures des murets, et passages d'un jardin à l'autre."""
    clo, H, W = v.des.cloture, v.H, v.W
    pil = {CLO["muret"]: "pilier", CLO["mur_grille"]: "pilier_haut", CLO["muret_mousse"]: "pilier", CLO["mur_haut"]: "pilier_haut", CLO["mur_brique"]: "pilier_brique", CLO["muret_beton"]: "pilier", CLO["mur_enduit"]: "pilier_haut"}
    ouv = (v.D < 1.5) & (v.zv == 0) & ~v.des.libre & (clo == 0) & (v.lot > 0) & (v.pris == 0)
    src = clo.copy()
    for j, i in np.argwhere((clo > 0) & (v.D < 1.5)):
        if src[j, i] in pil and any(0 <= j + a < H and 0 <= i + c < W and ouv[j + a, i + c] for a, c in ((0, 1), (0, -1), (1, 0), (-1, 0))):
            clo[j, i] = CLO[pil[src[j, i]]]


def nettoyer(v, mini=6):
    """Ôte les bouts de clôture isolés (deux ou trois blocs perdus au bord d'une rue)."""
    from scipy import ndimage as nd
    clo = v.des.cloture
    lab, k = nd.label(clo > 0, np.ones((3, 3)))
    n = np.bincount(lab.ravel(), minlength=k + 1)
    clo[(n[lab] < mini) & (clo > 0)] = 0


def breches(v, part=.6):
    """Un trou de deux cases dans les clôtures entre jardins : on passe de l'un à l'autre."""
    nettoyer(v)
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
    deja = [(e[1], e[2]) for e in v.des.obj if e[0] == "b" and "lampadaire_pied" in e[3]]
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
            if 0 <= i < v.W and 0 <= j < v.H and v.zv[j, i] in (2, 3) and v.D[j, i] == 0 and v.des.libre[j, i] and not v.vo.pont[j, i] and all((x - a) ** 2 + (z - b) ** 2 > 110 for a, b in deja):
                deja.append((x, z))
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


def alignement(v, rue, cote, d0, d1, ecart, pas=12, fam="platane", ks=(1, 2, 3), al=None, rue_ok=False):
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
    t_ = etaler(v, m, sol, True)
    dedans = cases(v, x0=x0 + 2, z0=z0 + 2, x1=x1 - 2, z1=z1 - 2)
    v.des.plats.append([x0 + 2, z0 + 2, x1 - 2, z1 - 2, None, "entier"])
    v.des.fixe |= dedans
    v.des.nappe |= t_ & ~dedans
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


def terrain_foot(v, x0, z0, L=70, P=44, sens="x", al=None, mats=True):
    """Terrain de football : pelouse, lignes continues (l'herbe n'en a repris que deux ou trois bouts), deux buts, quatre mâts d'éclairage éteints. Rend le rectangle."""
    al = al or random.Random(graine_de(v.id, x0, z0, "foot"))
    l, p = (L, P) if sens == "x" else (P, L)
    m = cases(v, x0=x0, z0=z0, x1=x0 + l - 1, z1=z0 + p - 1)
    etaler(v, m, "terrain_sport", True)
    v.des.plats.append([x0, z0, x0 + l - 1, z0 + p - 1, None, "entier"])
    v.des.fixe |= m
    v.des.nappe |= nd_dilate(m, 5) & ~m & (v.zv == 0) & (v.pris == 0) & ~v.eau
    c, faits = P // 2, set()
    uses = [(al.uniform(8, L - 8), al.choice((2, P - 3)), al.uniform(1.6, 2.6)), (L // 2 + al.uniform(-5, 5), c + al.choice((-7, 7)), 1.8)]      # l'herbe a repris le dessus

    def vers(a, b):
        return (x0 + a, z0 + b) if sens == "x" else (x0 + b, z0 + a)

    def trait(a, b):
        if (a, b) in faits or any(math.hypot(a - q, b - w) < e for q, w, e in uses):
            return
        faits.add((a, b))
        v.des.objet("sol", *vers(a, b), "d:marquage_blanc")
    for a in range(2, L - 2):
        trait(a, 2)
        trait(a, P - 3)
    for b in range(3, P - 3):
        trait(2, b)
        trait(L - 3, b)
        trait(L // 2, b)
    for t in range(0, 360, 4):                                         # rond central
        a, b = round(L // 2 + 7 * math.cos(math.radians(t))), round(c + 7 * math.sin(math.radians(t)))
        trait(a, b)
    for s in (1, -1):                                                 # surfaces de réparation
        o = 2 if s == 1 else L - 3
        for a in range(1, 12):
            trait(o + s * a, c - 11)
            trait(o + s * a, c + 11)
        for b in range(c - 11, c + 12):
            trait(o + s * 11, b)
        # but : juste derrière la ligne, tourné vers le terrain
        if sens == "x":
            x, z, f = (x0 + 1, z0 + c + 3, "east") if s == 1 else (x0 + L - 2, z0 + c - 3, "west")
        else:
            x, z, f = (x0 + c - 3, z0 + 1, "south") if s == 1 else (x0 + c + 3, z0 + L - 2, "north")
        v.des.objet("m", x, z, "but_football", f)
    if mats:
        for a in (L // 5, L - 1 - L // 5):
            for b, s in ((-2, 1), (P + 1, -1)):
                x, z = vers(a, b)
                f = ("south" if s == 1 else "north") if sens == "x" else ("east" if s == 1 else "west")
                i, j = x - v.x0, z - v.z0
                if 2 <= i < v.W - 2 and 2 <= j < v.H - 2 and not v.pris[j - 1:j + 2, i - 1:i + 2].any() and (v.zv[j - 1:j + 2, i - 1:i + 2] == 0).all():
                    q = {"south": (-1, 0), "north": (1, 0), "east": (0, 1), "west": (0, -1)}[f]
                    v.des.objet("m", x + q[0], z + q[1], "mat_stade", f)
                    v.des.libre[j - 1:j + 2, i - 1:i + 2] = False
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


def nd_dilate(m, n):
    from scipy import ndimage as nd
    return nd.binary_dilation(m, iterations=n)


def nd_erode(m, n):
    from scipy import ndimage as nd
    return nd.binary_erosion(m, iterations=n)


def quai(v, rue, cote, d0, d1, loin=22, parapet="parapet", sol="paves", escaliers=2):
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
    y = np.round(nd.gaussian_filter(v.top[jj, ii], 1.2) * 8).astype(int)          # en huitièmes de bloc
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
def seuil_arriere(v, b, lo, rangs=3, ecart=.9):
    """Terrain en pente derrière une maison : trois rangs de plain-pied avec la porte de derrière, le jardin rattrape ensuite la pente tout seul (nappe tendue)."""
    y = b["opts"].get("y")
    if y is None:
        return False
    l = [lo.m(i, j) for j in range(-lo.p - rangs + 1, -lo.p + 1) for i in range(lo.w) if lo.dedans(i, j)]
    l = [(x, z) for x, z in l if v.pris[z - v.z0, x - v.x0] == 0 and v.zv[z - v.z0, x - v.x0] == 0 and not v.eau[z - v.z0, x - v.x0]]
    if len(l) < lo.w // 2 or abs(float(np.median([v.sol[z - v.z0, x - v.x0] for x, z in l])) - (y + 1)) <= ecart:
        return False
    for x, z in l:
        v.des.plats.append([x, z, x, z, y + 1])
        v.des.fixe[z - v.z0, x - v.x0] = True
        v.des.sol[z - v.z0, x - v.x0] = SOL["dalles"]
    return True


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
    v.des.nappe |= (v.lot == lo.n) & (v.zv == 0)
    seuil_arriere(v, b, lo)
    # devant et sur les côtés, jusqu'au trottoir : du dur, jamais une bande d'herbe entre la façade et la rue
    x0, z0 = lo.m(0, -p // 2)
    jj, ii = np.nonzero((v.lot == lo.n) & (v.zv == 0) & (v.D < 7.5))
    dv = np.array(U.DEHORS[lo.q])
    k = (((ii + v.x0 - x0) * dv[0] + (jj + v.z0 - z0) * dv[1]) >= 0) | (v.D[jj, ii] < 5.0)      # à l'angle de deux rues, le côté aussi
    r = min(v.rues.values(), key=lambda q: float(np.hypot(q.P[:, 0] - x0, q.P[:, 1] - z0).min()))
    v.des.sol[jj[k], ii[k]] = SOL["dalles"]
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


def perron(v, b, lo, al, sol="dalles"):
    """Bâtiment public nettement plus haut que sa rue : palier devant la porte, volée de marches entre deux murets, talus de pelouse et de massifs. Rend False si la rue est presque de plain-pied."""
    y = b["opts"].get("y")
    e = [q for q in entrees_locales(lo) if q[2] == "south" and q[3]] or [q for q in entrees_locales(lo) if q[2] == "south"]
    if y is None or not e:
        return False
    i0, haut = int(e[0][0]), int(y) + 1

    def voie(i, j):
        x, z = lo.m(i, j)
        return 0 <= x - v.x0 < v.W and 0 <= z - v.z0 < v.H and v.zv[z - v.z0, x - v.x0] in (1, 2, 3)
    J = next((j for j in range(1, 34) if voie(i0, j)), None)
    if J is None:
        return False
    x, z = lo.m(i0, J)
    monte = haut - float(v.top[z - v.z0, x - v.x0])
    n = int(round(monte))
    if monte < 1.3 or J < n + 2:
        return False
    w, p, jp = lo.w, lo.p, J - n - 1
    lo.sol(-20, -p - 20, w + 20, 30, "pelouse")
    lo.sol(i0 - 5, 1, i0 + 5, jp, sol, prendre=True)
    lo.sol(i0 - 3, jp + 1, i0 + 3, J - 1, sol, prendre=True)
    (xa, za), (xb, zb) = lo.m(i0 - 5, 1), lo.m(i0 + 5, jp)
    xa, xb, za, zb = min(xa, xb), max(xa, xb), min(za, zb), max(za, zb)
    v.des.plats.append([xa, za, xb, zb, haut])
    v.des.fixe[za - v.z0:zb - v.z0 + 1, xa - v.x0:xb - v.x0 + 1] = True
    (xs, zs), (xt, zt) = lo.m(i0, jp), lo.m(i0, jp + 1)
    v.des.objet("descente", xs, zs, float(xt - xs), float(zt - zs), 7, n + 4, 1, haut - 1)
    for i in (i0 - 5, i0 + 5):                                        # deux jardinières encadrent le haut des marches
        x, z = lo.m(i, jp)
        v.des.objet("m", x, z, "jardiniere", lo.face("south"))
    for s in (-1, 1):                                                 # talus : massifs en deux bandes, pelouse entre
        for k, j in enumerate(range(max(1, jp - 1), J - 1, 3)):
            semer_massif(lo, [(i0 + s * q, j + t) for q in range(6, 6 + al.randint(6, 10)) for t in (0, 1)], al, .8)
    for i in (-4, w + 3):
        c = lo.chercher(1, 1, i - 3, i + 3, 1, J - 3, 1, al=al)
        if c:
            lo.arbre(c[0], c[1], al.choice(("tilleul", "marronnier")), al.choice((0, 1)), 4)
    verger(lo, -9, w + 8, -p - 9, -2, al, 3, 7)
    b["clot"] = dict(rue="muret", cote="haie", fond=al.choice(("haie", "grillage")))
    return True


def parvis(v, b, sol="dalles", arbres=2):
    """Devant et autour d'un grand bâtiment public : dallage devant, pelouse et arbustes sur les côtés, bancs et arbres."""
    lo, al = Lot(v, b), seme(v, b, "parvis")
    w, p = lo.w, lo.p
    if perron(v, b, lo, al, sol):
        return
    lo.sol(-20, -p - 20, w + 20, 30, "pelouse")
    lo.sol(-1, -4, w, 30, sol)
    v.des.nappe |= (v.lot == lo.n) & (v.des.sol == SOL[sol]) & (v.zv == 0)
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
                lo.arbre(c[0], c[1], al.choice(("tilleul", "marronnier")), al.choice((0, 1)), 4)
    verger(lo, -9, w + 8, -p - 9, -2, al, 3, 7)
    b["clot"] = dict(rue=None, cote="haie", fond=al.choice(("haie", "grillage")))


def cour_hopital(v, b):
    """Cour d'un hôpital le jour où tout s'est arrêté : deux ambulances, le tri des blessés abandonné dehors (brancards, sacs de secours, fauteuils), quelques arbres en fosse et des bancs."""
    lo, al = Lot(v, b), seme(v, b, "tri")
    m = np.zeros((v.H, v.W), bool)
    for i in range(-2, lo.w + 2):
        for j in range(1, 16):
            x, z = lo.m(i, j)
            a, c = z - v.z0, x - v.x0
            if 0 <= a < v.H and 0 <= c < v.W and v.lot[a, c] == lo.n and v.zv[a, c] == 0 and v.pris[a, c] == 0 and v.des.sol[a, c] in (SOL["dalles"], SOL["paves"]):
                m[a, c] = True
    for i0, i1, f in ((2, 14, "south"), (lo.w // 2 + 4, lo.w - 12, "east")):      # une devant les urgences, l'autre arrêtée en travers
        l, p_ = (5, 8) if f == "south" else (8, 5)
        c = lo.chercher(l, p_, i0, i1, 2, 9, 0, al=al)
        if c:
            lo.objet("voiture", c[0] + l // 2, c[1] + p_ // 2, "vehicules_ambulance", f)
            lo.prendre(c[0], c[1], c[0] + l - 1, c[1] + p_ - 1)
    c = lo.chercher(8, 4, 2, lo.w - 10, 2, 10, 0, al=al, note=lambda i, j: abs(i - lo.w * .4) + j)      # le tri : brancards alignés, une table de soins, des sacs
    if c:
        i, j = c
        for t_, a, k, n, f in (("c", 0, 1, "t3_brancard", "south"), ("c", 3, 1, "t3_brancard", "south"), ("c", 6, 1, "t3_brancard", "south"), ("m", 7, 3, "fauteuil_roulant_renverse", "west"), ("c", 2, 3, "t3_sac_secours", "south"),
                              ("c", 4, 3, "t4_caisse_medicale", "south"), ("c", 0, 3, "t1_sacs_poubelle", "east"), ("m", 5, 3, "chariot_linge", "south")):
            lo.objet(t_, i + a, j + k, n, f)
        lo.prendre(i, j, i + 7, j + 3)
    else:
        v.avis.append("cour de l'hôpital : pas de place pour le tri")
    if m.any():
        place_vivante(v, "hopital", masque=m, arbres=5, fam="platane", ks=(0, 1), bancs=6, etals=0, jardinieres=6, lampes=3, voitures=1, marge=3)


def abords(v, b):
    """Abords d'un commerce : bitume, bennes derrière."""
    lo, al = Lot(v, b), seme(v, b, "abords")
    w, p = lo.w, lo.p
    lo.sol(-20, -p - 20, w + 20, 30, "asphalte")
    v.des.nappe |= (v.lot == lo.n) & (v.zv == 0)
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


def place_vivante(v, nom, al=None, masque=None, rue=False, bagages=0, bus=0, arbres=8, fam="tilleul", ks=(1, 2, 3), bancs=6, etals=0, jardinieres=6, lampes=4, voitures=0, marge=4):
    """Garnit une place : arbres au bord, bancs tournés vers le milieu, jardinières, lampadaires, étals ou voitures."""
    al = al or random.Random(graine_de(v.id, nom, "place"))
    m = masque if masque is not None else next(p["m"] for p in v.places if p["nom"] == nom)
    Q = [{"rue": 1}] if rue else []                                   # sur une place peinte par l'équipe des routes
    from scipy import ndimage as nd
    bord = nd.distance_transform_edt(m & (v.pris == 0))
    jj, ii = np.nonzero(m)
    cx, cz = ii.mean(), jj.mean()
    pris = []

    def loin(j, i, d):
        return all((j - a) ** 2 + (i - b) ** 2 >= max(d, e) ** 2 for a, b, e in pris)

    def tirer(d0, d1, ecart, n, fait):
        c = [(int(j), int(i)) for j, i in zip(jj, ii) if d0 <= bord[j, i] < d1 and v.des.libre[j, i]]
        al.shuffle(c)
        k = 0
        for j, i in c:
            if k >= n:
                break
            if loin(j, i, ecart) and fait(j, i) is not False:
                pris.append((j, i, 2))
                k += 1

    def f_arbre(j, i):
        if v.pris[max(0, j - 4):j + 5, max(0, i - 4):i + 5].any():
            return False
        x, z = i + v.x0, j + v.z0
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if m[j + a, i + b]:
                    v.des.sol[j + a, i + b] = SOL["terre"]
        v.des.objet("arbre", x, z, fam, al.choice(ks), 5, *Q)
        v.des.libre[j - 1:j + 2, i - 1:i + 2] = False
        pris.append((j, i, 9))

    def vers_centre(j, i):
        a, b = cx - i, cz - j
        return ("east" if a > 0 else "west") if abs(a) > abs(b) else ("south" if b > 0 else "north")

    def f_banc(j, i):
        v.des.objet("m", i + v.x0, j + v.z0, "banc_parc" if al.random() < .75 else "banc_parc_casse", vers_centre(j, i), *Q)
        v.des.libre[j, i] = False

    def f_jard(j, i):
        v.des.objet("m", i + v.x0, j + v.z0, "jardiniere", vers_centre(j, i), *Q)
        v.des.libre[j, i] = False

    def f_lampe(j, i):
        v.des.objet("b", i + v.x0, j + v.z0, "|".join(["u:lampadaire_pied[facing=%s]"] + ["u:lampadaire_mat[facing=%s]"] * 3 + ["u:lampadaire_tete_allumee[facing=%s]"]), vers_centre(j, i), *Q)
        v.des.libre[j, i] = False

    def f_etal(j, i):
        f = al.choice(("south", "north", "east", "west"))
        v.des.objet("c", i + v.x0, j + v.z0, al.choice(("t1_etal_marche", "t1_etal_marche", "t1_cagettes_marche", "t2_caisses_pommes", "t1_caddie_renverse")), f, *Q)
        v.des.libre[j - 1:j + 2, i - 1:i + 2] = False

    def f_voiture(j, i):
        f = al.choice(("south", "north", "east", "west"))
        v.des.objet("voiture", i + v.x0, j + v.z0, al.choice(VOITURES + EPAVES * 2), f, *Q)
        v.des.libre[j - 3:j + 4, i - 3:i + 4] = False
    def f_bagage(j, i):
        v.des.objet("c", i + v.x0, j + v.z0, al.choice(("t2_valise", "t1_valise_ouverte", "t2_valises_anciennes", "t1_sac_a_main", "t2_sac_randonnee", "t1_poussette", "t2_sac_sport")), al.choice(("south", "north", "east", "west")), *Q)
        v.des.libre[j, i] = False

    def f_bus(j, i):
        f = al.choice(("east", "west"))
        if not m[j - 3:j + 4, i - 4:i + 5].all() or not v.des.libre[j - 3:j + 4, i - 4:i + 5].all():
            return False
        v.des.objet("voiture", i + v.x0, j + v.z0, al.choice(("vehicules_bus_bleu", "vehicules_bus_vert", "vehicules_bus_jaune", "vehicules_voiture_civile_1_jaune", "vehicules_voiture_civile_5_jaune")), f, *Q)
        v.des.libre[j - 3:j + 4, i - 4:i + 5] = False
    tirer(5, 40, 12, bus, f_bus)
    tirer(marge, marge + 3, 9, arbres, f_arbre)
    tirer(3, 9, 5, bancs, f_banc)
    tirer(2, 4, 5, jardinieres, f_jard)
    tirer(3, 12, 8, lampes, f_lampe)
    tirer(6, 30, 5, etals, f_etal)
    tirer(5, 30, 10, voitures, f_voiture)
    tirer(3, 30, 3, bagages, f_bagage)


def abribus(v, rue, d, cote):
    """Arrêt de bus sur le trottoir : abri, poteau, corbeille."""
    r = v.rues[rue]
    P, T, N = r.a(d)
    s = 1 if cote == "d" else -1
    n = -N * s
    f = max(("south", "west", "north", "east"), key=lambda q: dict(south=n[1], north=-n[1], east=n[0], west=-n[0])[q])
    x, z = P + N * s * (r.demi - .9)
    v.des.objet("m", math.floor(x), math.floor(z), "abribus", f, {"rue": 1})
    x, z = P + N * s * (r.demi - .9) + T * 5
    v.des.objet("c", math.floor(x), math.floor(z), "t1_corbeille_rue", f, {"rue": 1})


def trottoirs(v, rues=None, pas=17):
    """Petites choses sur les trottoirs : poubelles, sacs, vélo, borne à incendie, cabine, bancs, parcmètres."""
    al = random.Random(graine_de(v.id, "trottoirs"))
    l = [("c", "t1_sacs_poubelle", 1), ("c", "t1_bac_roulant", 1), ("m", "borne_incendie", 0), ("m", "poubelle_ville", 0), ("m", "poubelle_ville", 0), ("m", "banc_parc", 0), ("m", "parcmetre", 0),
         ("c", "t1_corbeille_rue", 1), ("c", "t1_presentoir_journaux", 1), ("m", "velo_abandonne", 0), ("m", "cabine_telephone", 0), ("c", "t1_poubelle_metal", 1), ("c", "t2_valise", 1), ("c", "t1_poussette", 1)]
    for r in v.rues.values():
        if (rues and r.nom not in rues) or r.tr < 2:
            continue
        for s in (1, -1):
            d = al.uniform(6, 20)
            while d < r.L - 5:
                P, T, N = r.a(d)
                x, z = P + N * s * (r.demi - .7)
                i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
                if 0 <= i < v.W and 0 <= j < v.H and v.zv[j, i] == 3 and v.des.libre[j, i] and not v.vo.pont[j, i]:
                    n = -N * s
                    f = max(("south", "west", "north", "east"), key=lambda q: dict(south=n[1], north=-n[1], east=n[0], west=-n[0])[q])
                    t, nom, _ = al.choice(l)
                    if nom == "parcmetre" and r.classe != "avenue":
                        nom = "poubelle_ville"
                    v.des.objet(t, i + v.x0, j + v.z0, nom, f, {"rue": 1})
                    v.des.libre[j, i] = False
                d += al.uniform(pas * .6, pas * 1.6)


def courbe_pts(pts, pas=.5):
    from courbes import courbe
    return courbe(pts, 5, pas)


def sentier(v, pts, code="gravier", large=2.0, lisse=True):
    """Allée courbe peinte dans un parc ou un terrain libre (ni voie, ni bâtiment)."""
    P = courbe_pts(pts) if lisse and len(pts) > 2 else np.asarray(pts, float)
    if not lisse or len(pts) <= 2:
        L = []
        for a, b in zip(P, P[1:]):
            n = max(2, int(np.hypot(*(b - a)) * 2))
            L += [a + (b - a) * k / n for k in range(n + 1)]
        P = np.array(L)
    r = large / 2
    for x, z in P:
        for j in range(int(math.floor(z - r)), int(math.ceil(z + r)) + 1):
            for i in range(int(math.floor(x - r)), int(math.ceil(x + r)) + 1):
                if (i + .5 - x) ** 2 + (j + .5 - z) ** 2 <= (r + .25) ** 2:
                    a, b = i - v.x0, j - v.z0
                    if 0 <= a < v.W and 0 <= b < v.H and v.zv[b, a] in (0, 7) and not v.eau[b, a] and not v.des.cloture[b, a]:
                        v.des.sol[b, a] = SOL[code]
                        v.des.libre[b, a] = False


def parc(v, poly, al=None, arbres=.011, fams=(("hetre", (1, 2, 3, 4)), ("chene", (2, 3, 4)), ("bouleau", (2, 3, 4)), ("marronnier", (1, 2, 3)), ("tilleul", (1, 2, 3))), bancs=6, allees=(), massifs=5, cloture=None, herbe="pelouse", lampes=4):
    """Parc ou square : pelouse, allées courbes, arbres espacés, bancs au bord des allées, massifs. Prend seulement les cases libres."""
    al = al or random.Random(graine_de(v.id, str(poly[0]), "parc"))
    m = (v.masque(poly) if isinstance(poly, list) else poly) & (v.zv == 0) & ~v.eau & (v.pris == 0)
    if getattr(v, "lot", None) is not None:
        m &= v.lot == 0
        v.lot[m] = 0
    v.des.sol[m] = SOL[herbe]
    for a in allees:
        sentier(v, a, "gravier", 2.6)
    from scipy import ndimage as nd
    d = nd.distance_transform_edt(m)
    jj, ii = np.nonzero(m & (d > 3))
    c = list(zip(jj.tolist(), ii.tolist()))
    al.shuffle(c)
    pl, n = [], int(m.sum() * arbres)
    for j, i in c:
        if len(pl) >= n:
            break
        if not v.des.libre[max(0, j - 1):j + 2, max(0, i - 1):i + 2].all() or any((j - a) ** 2 + (i - b) ** 2 < 81 for a, b in pl):
            continue
        f, ks = al.choice(fams)
        if arbre(v, i + v.x0, j + v.z0, f, al.choice(ks), 5):
            pl.append((j, i))
    # bancs et lampadaires au bord des allées
    g = SOL["gravier"]
    bord = m & v.des.libre & (nd.binary_dilation(v.des.sol == g)) & (v.des.sol != g)
    b = np.argwhere(bord).tolist()
    al.shuffle(b)
    pose = []
    for j, i in b:
        if len(pose) >= bancs + lampes:
            break
        if any((j - a) ** 2 + (i - e) ** 2 < 90 for a, e in pose):
            continue
        for f, (dx, dz) in dict(south=(0, 1), north=(0, -1), east=(1, 0), west=(-1, 0)).items():
            if v.des.sol[j + dz, i + dx] == g:
                if len(pose) % 5 < 3:
                    v.des.objet("m", i + v.x0, j + v.z0, "banc_parc" if al.random() < .8 else "banc_parc_casse", f)
                else:
                    v.des.objet("b", i + v.x0, j + v.z0, "|".join(["u:lampadaire_pied[facing=%s]"] + ["u:lampadaire_mat[facing=%s]"] * 2 + ["u:lampadaire_tete[facing=%s]"]), f)
                v.des.libre[j, i] = False
                pose.append((j, i))
                break
    # massifs de fleurs ronds
    for _ in range(massifs):
        for j, i in c[al.randrange(max(1, len(c))):][:60]:
            if v.des.libre[j - 2:j + 3, i - 2:i + 3].all() and d[j, i] > 4:
                k = al.choice((("rose_bush", "oxeye_daisy"), ("lilac", "azure_bluet"), ("peony", "white_tulip")))
                for a in range(-2, 3):
                    for e in range(-2, 3):
                        q = a * a + e * e
                        if q <= 5:
                            v.des.sol[j + a, i + e] = SOL["terre"]
                            if al.random() < .8:
                                n_ = k[0] if q < 2 else k[1]
                                v.des.objet("b", i + e + v.x0, j + a + v.z0, n_ + "[half=lower]|" + n_ + "[half=upper]" if q < 2 else n_)
                            v.des.libre[j + a, i + e] = False
                break
    if cloture:
        t = m & ~nd.binary_erosion(m) & v.des.libre
        v.des.cloture[t] = CLO[cloture]
    return m


def promenade(v, rue, cote, d0, d1, larg=6, parapet="parapet", sol="dalles", arbres=("pin", (0, 1, 2)), pas=15, bancs=17, descentes=()):
    """Promenade plantée le long d'une rue, au bord de la mer : dallage à la hauteur du trottoir, petit mur au bord, bancs tournés vers le large, escaliers vers la plage."""
    from scipy import ndimage as nd
    r = v.rues[rue]
    al = random.Random(graine_de(v.id, rue, "promenade"))
    d1 = r.L + d1 if d1 <= 0 else d1
    s = 1 if cote == "d" else -1
    m = np.zeros((v.H, v.W), bool)
    bord = np.zeros((v.H, v.W), bool)
    for d in np.arange(d0, d1, .5):
        P, T, N = r.a(d)
        for e in np.arange(r.demi - 1, r.demi + larg + 1.2, .5):
            x, z = P + N * s * e
            i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
            if 0 <= i < v.W and 0 <= j < v.H and v.zv[j, i] == 0 and v.pris[j, i] == 0 and not v.eau[j, i]:
                m[j, i] = True
                if e > r.demi + larg:
                    bord[j, i] = True
    m = nd.binary_closing(m) & (v.zv == 0) & ~v.eau & (v.pris == 0)
    dehors = ~m & (v.zv == 0)
    bord = m & nd.binary_dilation(dehors, np.ones((3, 3), bool)) & (v.D > larg - 1.5)
    dd, (jj, ii) = nd.distance_transform_edt(v.zv == 0, return_indices=True)
    y = np.round(nd.gaussian_filter(v.top[jj, ii], 1.2) * 8).astype(int)
    if not hasattr(v.des, "quai"):
        v.des.quai = np.zeros((v.H, v.W), np.uint8)
        v.des.quai_y = np.zeros((v.H, v.W), np.int16)
    v.des.quai[m] = 1
    v.des.quai[bord] = 2
    v.des.quai_y[m] = y[m]
    v.des.sol[m] = SOL[sol]
    v.des.cloture[bord] = CLO[parapet]
    for d in descentes:                                               # escalier : ouverture du parapet, volée vers la plage
        P, T, N = r.a(d)
        v.des.objet("descente", *(P + N * s * (r.demi + larg + .5)), float(N[0] * s), float(N[1] * s), 3, 14)
        x, z = P + N * s * (r.demi + larg)
        i, j = int(x) - v.x0, int(z) - v.z0
        v.des.cloture[max(0, j - 2):j + 3, max(0, i - 2):i + 3] = 0
    d = d0 + 6
    while d < d1 - 5:
        P, T, N = r.a(d)
        x, z = P + N * s * (r.demi + 2.2)
        i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
        if m[j, i] and not bord[j, i]:
            for a in (-1, 0, 1):                                      # fosse de trois blocs, l'arbre au milieu
                for b in (-1, 0, 1):
                    if 0 <= j + a < v.H and 0 <= i + b < v.W and m[j + a, i + b] and not bord[j + a, i + b]:
                        v.des.sol[j + a, i + b] = SOL["terre"]
            arbre(v, i + v.x0, j + v.z0, arbres[0], al.choice(arbres[1]), 4)
        d += pas + al.uniform(-2, 2)
    d = d0 + 11
    while d < d1 - 5:
        P, T, N = r.a(d)
        n = N * s
        x, z = P + n * (r.demi + larg - 1.6)
        f = max(("south", "west", "north", "east"), key=lambda q: dict(south=n[1], north=-n[1], east=n[0], west=-n[0])[q])
        i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
        if m[j, i] and v.des.libre[j, i] and not bord[j, i]:
            v.des.objet("m", i + v.x0, j + v.z0, "banc_parc", f)
            v.des.libre[j, i] = False
        d += bancs + al.uniform(-3, 3)
    return m


def plage(v, poly, al=None, n=26, surprises=(("t3_sac_secours", 1), ("t4_sac_marin", 1), ("t3_caisse_securite_civile", 1)), rangs=0):
    """Vie de la plage : parasols, transats, barques, valises échouées, bois flotté, deux ou trois belles trouvailles. rangs : carrés de transats alignés, à moitié défaits."""
    al = al or random.Random(graine_de(v.id, str(poly[0]), "plage"))
    m = v.masque(poly) & (v.zv == 0) & ~v.eau & (v.pris == 0) & np.isin(v.mat0, (5, 10, 1, 12))
    if hasattr(v.des, "quai"):
        m &= v.des.quai == 0
    from scipy import ndimage as nd
    d = nd.distance_transform_edt(m)
    c = np.argwhere((d > 2) & (v.mat0 == 5)).tolist()
    al.shuffle(c)
    pose = []
    l = ["transats", "barque", "valise", "epave", "parasol", "glaciere", "filet", "bouee", "transats", "chateau"]

    def loin(j, i, r):
        return all((j - a) ** 2 + (i - b) ** 2 >= r * r for a, b in pose)
    k = 0
    for _ in range(rangs):                                              # carrés de transats loués à la journée, laissés en plan
        for j, i in c:
            if d[j, i] < 9 or not loin(j, i, 34):
                continue
            for a in range(-1, 2):
                for b in range(-3, 4):
                    jj, ii = j + a * 5, i + b * 5
                    if not (0 <= jj < v.H and 0 <= ii + 1 < v.W) or not m[jj, ii] or not m[jj, ii + 1] or al.random() < .22:
                        continue
                    x, z = ii + v.x0, jj + v.z0
                    f = "south" if al.random() < .8 else al.choice(("east", "west", "north"))
                    v.des.objet("m", x, z, "transat", f)
                    if al.random() < .55:
                        v.des.objet("m", x + 1, z, "parasol", "south")
                    if al.random() < .16:
                        v.des.objet("c", x + 2, z, al.choice(("t2_glaciere", "t1_sac_a_main", "t2_sac_sport", "t1_valise_ouverte", "t1_caisses_biere")), al.choice(("south", "north", "east", "west")))
                    pose.append((jj, ii))
            break
    for nom, nb in surprises:
        for _ in range(nb):
            for j, i in c:
                if loin(j, i, 60):
                    v.des.objet("c", i + v.x0, j + v.z0, nom, al.choice(("south", "north", "east", "west")))
                    pose.append((j, i))
                    break
    for j, i in c:
        if k >= n:
            break
        if not loin(j, i, 9):
            continue
        x, z = i + v.x0, j + v.z0
        t = l[k % len(l)]
        f = al.choice(("south", "north", "east", "west"))
        if t in ("parasol", "transats"):
            v.des.objet("m", x, z, "parasol", f)
            v.des.objet("m", x + 2, z, "transat", "south")
            if t == "transats":
                v.des.objet("m", x - 2, z, "transat", "south")
        elif t == "barque":
            v.des.objet("m", x, z, "d:barque_buche", f)
        elif t == "valise":
            v.des.objet("c", x, z, al.choice(("t1_valise_ouverte", "t2_valise", "t1_sac_a_main")), f)
        elif t == "glaciere":
            v.des.objet("c", x, z, "t2_glaciere", f)
        elif t == "epave":
            v.des.objet("c", x, z, "t2_caisse_peche", f)
        elif t == "filet":
            v.des.objet("m", x, z, "filet_peche", f)
        elif t == "bouee":
            v.des.objet("c", x, z, "t3_bouee_sauvetage", f)
        else:
            v.des.objet("c", x, z, "t2_sac_sport", f)
        pose.append((j, i))
        k += 1


def pied_de_barre(v, b):
    """Pied d'immeuble : dalle devant les halls, pelouses pelées, parking, jeux, bennes, bancs."""
    lo, al = Lot(v, b), seme(v, b, "barre")
    w, p = lo.w, lo.p
    lo.sol(-30, -p - 30, w + 30, 40, "pelouse")
    lo.sol(-2, 1, w + 1, 4, "dalles")
    for i, j, f, pr in entrees_locales(lo):
        if f == "south":
            allee(lo, i, j + 1, "dalles", 3, 1, 40)
        elif f == "north":
            for k in range(1, 14):
                lo.sol(i, j - k, i + 1, j - k, "dalles", prendre=True)
    # parking derrière
    if lo.rect(2, -p - 9, w - 3, -p - 3, 0):
        for i in range(2, w - 2):
            for j in range(-p - 9, -p - 2):
                lo.sol(i, j, i, j, "asphalte", prendre=True)
        for i in range(2, w - 6, 5):
            for j in range(-p - 9, -p - 3):
                x, z = lo.m(i, j)
                v.des.objet("sol", x, z, "d:marquage_blanc")
            if al.random() < .45:
                x, z = lo.m(i + 2, -p - 6)
                nom = al.choice(EPAVES) if al.random() < .45 else al.choice(VOITURES)
                v.des.objet("voiture", x, z, nom, lo.face(al.choice(("south", "north"))))
    for nom in ("t1_benne", "t1_bac_roulant", "t1_bac_recyclage", "t1_sacs_poubelle"):
        c = lo.chercher(2, 1, -8, w + 5, -6, 3, 0, al=al)
        if c:
            lo.loot(c[0], c[1], nom, "south")
    for k in range(4):
        c = lo.chercher(1, 1, 0, w - 1, 5, 9, 0, al=al)
        if c:
            lo.prop(c[0], c[1], "banc_parc" if al.random() < .5 else "banc_parc_casse", al.choice(("south", "north")))
    verger(lo, -11, w + 10, -p - 13, 13, al, 5, 9)
    b["clot"] = None


_ancien_tout = tout_amenager


def tout_amenager(v):
    """Aménage chaque parcelle selon son style."""
    _ancien_tout(v)
    for b in v.b:
        if b.get("parent") is None and b["style"] == "barre":
            pied_de_barre(v, b)
        elif b.get("parent") is None and b["style"] == "industrie":
            abords(v, b)


def pignons(v, genres=("immeuble",), noms=("mitoyenne", "bourg_", "maison_colombages", "pecheur_haute", "ville_angle"), part_echelle=.16):
    """Repère les grands murs mitoyens restés nus et choisit de quoi les habiller : volets fermés, lierre, tags, échelle, échafaudage, bazar au pied."""
    v.des.pignons = []
    al = random.Random(graine_de(v.id, "pignons"))
    for b in v.b:
        if not (b["genre"] in genres or b["nom"].startswith(noms)) or b["nom"] in ("ville_barre", "ville_tour", "ville_bureaux"):
            continue
        lo = Lot(v, b)
        cotes = [("west", [(-1, j) for j in range(-lo.p + 3, -1)], (-1, 0)), ("east", [(lo.w, j) for j in range(-lo.p + 3, -1)], (1, 0))]
        if b["nom"].startswith("ville_angle"):                         # immeuble d'angle : façades au sud et à l'est, murs nus à l'ouest et au nord
            cotes = [cotes[0], ("north", [(i, -lo.p) for i in range(2, lo.w - 2)], (0, -1))]
        for f, l, (di, dj) in cotes:

            def libre(i, j):
                x, z = lo.m(i, j)
                a, c = z - v.z0, x - v.x0
                return 0 <= a < v.H and 0 <= c < v.W and v.pris[a, c] == 0
            vu = sum(libre(i, j) for i, j in l)
            if not l or vu / len(l) <= .6:
                continue
            t = al.random()
            quoi = "echelle_volets" if t < part_echelle else "lierre" if t < .30 else "volets_lierre" if t < .66 else "volets_lierre_tag" if t < .82 else "volets_tag"
            if b["genre"] == "immeuble":
                quoi += "_clim"

            def large(i, j):
                x, z = lo.m(i, j)
                a, c = z - v.z0, x - v.x0
                return 0 <= a < v.H and 0 <= c < v.W and v.pris[a, c] == 0 and v.zv[a, c] not in (1, 4, 5) and not v.eau[a, c]
            if len(l) >= 9 and al.random() < .15 and all(large(i + di * g, j + dj * g) for i, j in l for g in (0, 1, 2)):
                quoi = "echafaud_volets"
            v.des.pignons.append([b["nom"], b["x"], b["z"], lo.face(f), quoi, al.randrange(1 << 30)])
            for _ in range(2):
                i, j = al.choice(l)
                if lo.ok(i, j) and al.random() < .6:
                    lo.loot(i, j, al.choice(("t1_sacs_poubelle", "t1_bac_roulant", "t1_cartons_ecrases", "t1_poubelle_metal")), f)


def terrasse(v, b, al=None, n=4):
    """Terrasse de café devant la façade : tables rondes, chaises, un parasol, une table renversée."""
    lo, al = Lot(v, b), al or seme(v, b, "terrasse")
    for k in range(n):
        i = 2 + k * 5
        if i + 2 >= lo.w:
            break
        for j in (2, 3):
            x, z = lo.m(i + 1, j)
            a, c = z - v.z0, x - v.x0
            if not (0 <= a < v.H and 0 <= c < v.W) or v.zv[a, c] not in (0, 3, 7) or v.D[a, c] > 0 and v.zv[a, c] == 1:
                continue
            rue = bool(v.zv[a, c] == 3)
            if al.random() < .18:
                v.des.objet("m", x, z, "table_renversee", lo.face("south"), *([{"rue": 1}] if rue else []))
            else:
                v.des.objet("m", x, z, "table_bistrot", lo.face("south"), *([{"rue": 1}] if rue else []))
            for di, f in ((-1, "east"), (1, "west")):
                if al.random() < .85:
                    x2, z2 = lo.m(i + 1 + di, j)
                    if v.zv[z2 - v.z0, x2 - v.x0] in (0, 3, 7):
                        v.des.objet("m", x2, z2, al.choice(("chaise_bistrot", "chaise_bistrot", "chaise_metal")), lo.face(f), *([{"rue": 1}] if v.zv[z2 - v.z0, x2 - v.x0] == 3 else []))
            break


def scenes_de_rue(v, n=8, rues=None, genres=("barricade", "accident", "controle", "pillage", "valises", "poubelles", "bus")):
    """Petites scènes sur la chaussée : barricade, accident, contrôle de police, pillage, bagages abandonnés, poubelles renversées."""
    al = random.Random(graine_de(v.id, "scenes"))
    l = [r for r in v.rues.values() if r.classe in ("avenue", "rue") and r.L > 80 and (rues is None or r.nom in rues)]
    fait = []
    k = 0
    for _ in range(n * 30):
        if k >= n or not l:
            break
        r = al.choice(l)
        d = al.uniform(20, r.L - 20)
        P, T, N = r.a(d)
        i, j = int(P[0]) - v.x0, int(P[1]) - v.z0
        if any((P[0] - a) ** 2 + (P[1] - b) ** 2 < 95 ** 2 for a, b in fait) or v.vo.pont[j, i] or max(abs(T[0]), abs(T[1])) < .9:
            continue
        g = genres[k % len(genres)]
        ns = abs(T[1]) > abs(T[0])                                      # la rue va nord-sud
        fa = ("south" if T[1] > 0 else "north") if ns else ("east" if T[0] > 0 else "west")
        R = {"rue": 1}

        def o(t, a, b, *reste):                                         # a : le long de la rue, b : en travers
            x, z = P + T * a + N * b
            x, z = math.floor(x), math.floor(z)
            if 0 <= z - v.z0 < v.H and 0 <= x - v.x0 < v.W:
                v.des.objet(t, x, z, *reste, R)
        if g == "barricade":
            for b in range(int(-r.ch), int(r.ch) + 1):
                if b == int(r.ch) - 1:
                    continue
                o("m", (b % 2) * .4, b, "sacs_sable" if abs(b) < 3 else "d:barricade", fa)
            o("voiture", 5, -1.5, "u:epave_brulee", U.FACES[(U.FACES.index(fa) + 1) % 4])
            o("c", -2, 1.5, al.choice(("t3_caisse_securite_civile", "t4_sac_a_dos", "t3_sac_police")), fa)
            o("m", -2.5, -2, "sacs_sable", fa)
        elif g == "accident":
            o("voiture", 0, -1, al.choice(VOITURES[:6]), fa)
            o("voiture", 7, .5, al.choice(EPAVES), U.FACES[(U.FACES.index(fa) + 1) % 4])
            o("c", 3, 2.2, "t1_valise_ouverte", fa)
            o("m", 4, -2.5, "d:jonchee[taille=grand]" if False else "d:gravats", fa)
        elif g == "controle":
            for b in (-r.ch + .5, -r.ch + 2, r.ch - 2, r.ch - .5):
                o("m", 0, b, "d:barrage_routier", fa)
            o("voiture", 6, -1.2, "vehicules_voiture_de_police", fa)
            o("c", 3, 2, al.choice(("t3_herse_cloutee", "t3_caisse_police", "t3_sac_tactique")), fa)
            o("m", -5, -2, "d:barrage_routier", fa)
        elif g == "pillage":
            o("voiture", 0, 1, al.choice(("vehicules_camionnette_verte", "vehicules_camionnette_rouge")), fa)
            for q in range(4):
                o("c", -5 - al.random() * 3, al.uniform(-2.5, 2.5), al.choice(("t1_cartons_ecrases", "t1_palette_cartons", "t1_caddie_renverse", "t2_cartons")), fa)
        elif g == "valises":
            for q in range(5):
                o("c", al.uniform(-5, 5), al.uniform(-2.8, 2.8), al.choice(("t2_valise", "t1_valise_ouverte", "t1_sac_a_main", "t2_valises_anciennes", "t1_poussette")), fa)
        elif g == "poubelles":
            for q in range(5):
                o("c", al.uniform(-4, 4), al.uniform(1, r.ch), al.choice(("t1_sacs_poubelle", "t1_bac_roulant", "t1_cartons_ecrases", "t1_poubelle_metal", "t1_bac_recyclage")), fa)
        elif g == "bus":
            o("voiture", 0, 0, al.choice(("vehicules_bus_bleu", "vehicules_bus_vert", "vehicules_bus_jaune")), U.FACES[(U.FACES.index(fa) + 1) % 4])
            o("c", 4, -2, "t1_sac_a_main", fa)
            o("c", -4, 2, "t2_sac_randonnee", fa)
        fait.append((P[0], P[1]))
        k += 1
    return k


def signalisation(v, feux=True, bus=3):
    """Carrefours et chaussées : feux tricolores entre avenues, stops sur les petites rues, plaques d'égout tous les trente blocs, grilles contre le trottoir, panneaux d'entrée de ville, abribus."""
    al = random.Random(graine_de(v.id, "signalisation"))
    par = {r.nom: r for r in v.rues.values()}
    ro = v.vo.routes

    def face(n):
        return max(("south", "west", "north", "east"), key=lambda q: dict(south=n[1], north=-n[1], east=n[0], west=-n[0])[q])

    def sur_trottoir(P, T, N, s, e, t, nom, f):
        x, z = P + N * s * e
        i, j = int(math.floor(x)) - v.x0, int(math.floor(z)) - v.z0
        if 0 <= i < v.W and 0 <= j < v.H and v.zv[j, i] == 3 and v.des.libre[j, i] and not v.vo.pont[j, i]:
            v.des.objet(t, i + v.x0, j + v.z0, nom, f, {"rue": 1})
            v.des.libre[j, i] = False
            return True
        return False
    for i, k, j, q, c in v.vo.carrefours:
        a, b = par.get(ro[i].nom), par.get(ro[j].nom)
        if a is None or b is None:
            continue
        for r, autre, ab in ((b, a, q * .5), (a, b, k * .5)):
            if r.tr < 2:
                continue
            gros = a.classe == "avenue" and b.classe == "avenue"
            petit = r is b and not gros
            if not (gros and feux) and not petit:
                continue
            for sens in (1, -1):
                d = ab + sens * (autre.demi + 3.5)
                if not 3 < d < r.L - 3:
                    continue
                P, T, N = r.a(d)
                # on roule à droite vers le carrefour : direction -sens*T, bord droit
                dv = -sens * T
                droite = np.array((-dv[1], dv[0]))
                s = 1 if droite @ N > 0 else -1
                if gros:
                    sur_trottoir(P, T, N, s, r.ch + .9, "m", "feu_tricolore", face(-dv))
                else:
                    sur_trottoir(P, T, N, s, r.ch + .9, "m", "panneau_stop", face(-dv))
    for r in v.rues.values():
        if r.classe not in ("avenue", "rue"):
            continue
        d = al.uniform(12, 24)
        while d < r.L - 8:
            P, T, N = r.a(d)
            x, z = P + N * al.choice((-1.4, 1.4))
            v.des.objet("plaque", math.floor(x), math.floor(z), "plaque_egout", face(T), {"rue": 1})
            for s in (1, -1):
                if al.random() < .6:
                    P2, T2, N2 = r.a(min(r.L - 2, d + 6))
                    x, z = P2 + N2 * s * (r.ch - .6)
                    v.des.objet("plaque", math.floor(x), math.floor(z), "grille_egout", face(-N2 * s), {"rue": 1})
            d += 30 + al.uniform(-4, 6)
    # entrées de ville
    for p in v.reseau.get("portes", []):
        if p["zone"] != v.id or p["classe"] in ("chemin", "sentier"):
            continue
        r = min(v.rues.values(), key=lambda q: min(np.hypot(*(q.P[0] - (p["x"], p["z"]))), np.hypot(*(q.P[-1] - (p["x"], p["z"])))))
        if min(np.hypot(*(r.P[0] - (p["x"], p["z"]))), np.hypot(*(r.P[-1] - (p["x"], p["z"])))) > 12:
            continue
        debut = np.hypot(*(r.P[0] - (p["x"], p["z"]))) < 12
        P, T, N = r.a(9 if debut else r.L - 9)
        dv = T if debut else -T                                          # sens d'entrée en ville
        droite = np.array((-dv[1], dv[0]))
        s = 1 if droite @ N > 0 else -1
        x, z = P + N * s * (r.demi + 1.6)
        objet(v, "m", x, z, "panneau_ville", face(-dv))
    # arrêts de bus sur les grandes rues
    l = [r for r in v.rues.values() if r.classe == "avenue" and r.L > 120]
    al.shuffle(l)
    for r in l[:bus]:
        d = al.uniform(.3, .7) * r.L
        P, T, N = r.a(d)
        if max(abs(T[0]), abs(T[1])) > .93:
            abribus(v, r.nom, d, al.choice(("g", "d")))


def sur_route(v, nom, rue, d, **o):
    """Pose une scène de route (petit_barrage, petit_accident, petit_bus_travers…) dans l'axe d'une rue, à l'abscisse d."""
    if nom not in U.registre().TOUS:
        return None
    r = v.rues[rue]
    d = r.pres(*d) if isinstance(d, tuple) else d if d >= 0 else r.L + d
    P, T, N = r.a(d)
    q = 0 if abs(T[0]) >= abs(T[1]) else 1
    f0 = U.fiche(nom, 0, 0)
    axe = f0.notes.get("axe_route", f0.p // 2)
    f = U.fiche(nom, 0, q)
    if q == 0:
        x, z = P[0] - f0.l / 2, P[1] - axe
    else:
        x, z = P[0] - (f0.p - 1 - axe), P[1] - f0.l / 2
    i, j = int(round(x)) - v.x0, int(round(z)) - v.z0
    if (v.pris[j:j + f.p, i:i + f.l] > 0).any():
        v.avis.append("%s sur %s : place prise" % (nom, rue))
        return None
    return v.poser(nom, int(round(x)), int(round(z)), q, style="rien", verifier=False, route=1, **o)


def au_ras(v, styles=("mitoyen", "centre", "commerce", "public"), loin=10.5):
    """Après W.hauteurs : les façades sur rue s'ouvrent exactement au niveau du trottoir devant leur porte. Les autres maisons, si la rue est à moins de treize blocs de leur porte, restent à une marche d'elle, un peu plus si elle est loin
    (jamais deux blocs au-dessus ou au-dessous) ; le jardin de derrière rattrape la pente (seuil_arriere)."""
    voie = np.isin(v.zv, (1, 2, 3))
    for b in v.b:
        if b.get("parent") is not None or "_marche" not in b:
            continue
        f = U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        i, j = b["x"] - v.x0, b["z"] - v.z0
        l = []
        for x, z, face, _ in [q for q in f.entrees if q[3]] or f.entrees:
            dx, dz = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}[face]
            for k in range(1, 13):
                a, c = j + int(z) + dz * k, i + int(x) + dx * k
                if 0 <= a < v.H and 0 <= c < v.W and voie[a, c]:
                    l.append((k, float(v.top[a, c])))
                    break
        if not l:
            continue
        k, r = min(l)
        if b["style"] in styles:
            if k <= loin:
                m = float(np.floor(r + .3))
            else:
                continue
        elif k <= 12.5:
            loin_ = max(0.0, k - 4.5)
            bas, haut = r - .6 - .07 * loin_, r + 1.15 + .11 * loin_
            m = float(b["_marche"])
            if bas <= m <= haut:
                continue
            m = float(np.ceil(bas)) if m < bas else float(np.floor(haut))
        else:
            continue
        b["opts"]["y"], b["_marche"] = int(m) - 1, m


def angles(v, noms=("ville_angle_cafe", "ville_angle_quincaillerie"), maxi=6, lieux=None, style="mitoyen", rues=None, **o):
    """Immeubles d'angle aux grands carrefours : le coin arrondi regarde le croisement. lieux : [(x, z), …] pour choisir les carrefours, sinon les plus importants."""
    R = U.registre()
    noms = [n for n in noms if n in R.TOUS]
    if not noms:
        return []
    ro, par = v.vo.routes, {r.nom: r for r in v.rues.values()}
    C = []
    for i, k, j, q, c in v.vo.carrefours:
        a, b = par.get(ro[i].nom), par.get(ro[j].nom)
        if a is None or b is None or a.tr < 2 or b.tr < 2 or (rues and (a.nom not in rues and b.nom not in rues)):
            continue
        C.append((-(a.classe == "avenue") - (b.classe == "avenue"), float(c[0]), float(c[1])))
    C.sort()
    if lieux:
        C = [min(C, key=lambda c: math.hypot(c[1] - x, c[2] - z)) for x, z in lieux if C]
    out, n = [], 0
    for _, cx, cz in C:
        if n >= maxi:
            break
        mieux = None
        for nom in noms:
            pen = v.penalite(nom, cx, cz, 110)
            for q in range(4):
                f = U.fiche(nom, 0, q)
                for t1 in range(5, 24):
                    for t2 in range(5, 24):
                        if mieux and t1 + t2 + pen >= mieux[0]:
                            break
                        x = cx - f.l - t1 if q in (0, 3) else cx + t1      # 0 coin sud-est, 1 sud-ouest, 2 nord-ouest, 3 nord-est
                        z = cz - f.p - t2 if q in (0, 1) else cz + t2
                        x, z = int(round(x)), int(round(z))
                        if v.rect_ok(x, z, f.l, f.p, 0, 1, 4.0) is None:
                            i, j = x - v.x0, z - v.z0                    # les DEUX façades doivent border une rue
                            bas = v.D[j + f.p - 1 if q in (0, 1) else j, i:i + f.l]
                            cote = v.D[j:j + f.p, i + f.l - 1 if q in (0, 3) else i]
                            if float(np.median(bas)) > 5.5 or float(np.median(cote)) > 5.5:
                                continue
                            mieux = (t1 + t2 + pen, nom, x, z, q)
                            break
        if mieux and mieux[0] < 40 + 30:
            _, nom, x, z, q = mieux
            out.append(v.poser(nom, x, z, q, style=style, verifier=False, **o))
            n += 1
    return out


# (nom, poids, largeur utile, [(type, le long, en travers, nom, face)]) ; face : 0 dans le sens de la rue, 1 vers la droite, 2 à contresens, 3 vers la gauche ; en travers : 0 = au pied du trottoir, + vers le milieu
PETITES_SCENES = [
    ("épave en travers", 5, 5, [("voiture", 0, 1.6, "EPAVE", 1), ("b", 2, .6, "d:gravats[taille=petit]", 0)]),
    ("épave rangée", 5, 4, [("voiture", 0, 1.2, "EPAVE", 0)]),
    ("voiture portes ouvertes, bagages dehors", 4, 5, [("voiture", 0, 1.4, "VOITURE", 0), ("c", -4, 1, "t1_valise_ouverte", 1), ("c", -3, 2.4, "t1_tas_vetements", 0)]),
    ("moto couchée", 2, 3, [("voiture", 0, 1.6, "vehicules_moto", 1), ("c", 2, 1, "t1_pneus", 0)]),
    ("façade écroulée sur la rue", 6, 4, [("b", 0, .3, "d:gravats[taille=grand]", 0), ("b", 1, .5, "d:gravats[taille=grand]", 0), ("b", -1, 1, "d:gravats[taille=moyen]", 0), ("b", 1, 1.6, "d:gravats[taille=moyen]", 0), ("b", 0, 2.5, "d:gravats[taille=petit]", 0), ("b", 3, .6, "d:jonchee[taille=grand]", 0)]),
    ("demi-barricade de sacs de sable", 4, 4, [("m", 0, .4, "sacs_sable", 0), ("m", 0, 1.4, "sacs_sable", 0), ("m", 0, 2.4, "sacs_sable", 0), ("m", -1, .4, "sacs_sable", 1), ("b", 1, 3, "d:jonchee[taille=petit]", 0)]),
    ("barricade de planches", 3, 4, [("m", 0, .3, "barricade", 0), ("m", 0, 1.3, "barricade", 0), ("m", .6, 2.3, "barricade", 0), ("c", 2, 1.4, "t1_pneus", 0)]),
    ("meubles jetés par la fenêtre", 4, 4, [("m", 0, .5, "fauteuil_renverse", 1), ("m", 1.6, 1.6, "table_renversee", 0), ("m", -2, 1, "papiers_au_sol", 0), ("c", -1, 2.2, "t1_tiroir_tombe", 2), ("m", 3, .4, "matelas_brule", 0)]),
    ("valises abandonnées", 5, 3, [("c", 0, 1, "t2_valise", 0), ("c", 1.4, 2, "t1_valise_ouverte", 1), ("c", -1.6, 1.6, "t1_poussette", 3), ("m", 2.6, .8, "papiers_au_sol", 1)]),
    ("caddies de pillards", 3, 3, [("c", 0, 1, "t1_caddie_renverse", 1), ("c", 2, 2.2, "t1_chariot_courses", 0), ("c", -1.6, .6, "t1_cartons_ecrases", 0)]),
    ("ordures éventrées", 4, 3, [("c", 0, .4, "t1_sacs_poubelle", 0), ("c", 1.2, .5, "t1_bac_roulant", 1), ("b", 1, 1.6, "d:jonchee[taille=grand]", 0), ("m", -1.2, 1, "papiers_au_sol", 0)]),
    ("barrage routier abandonné", 3, 4, [("m", 0, .5, "barrage_routier", 0), ("m", .4, 2, "barrage_routier", 0), ("m", -1.5, 3, "panneau_danger", 0)]),
    ("vélo tombé", 3, 2, [("m", 0, 1.2, "velo_abandonne", 1)]),
    ("brasero et pneus", 3, 3, [("c", 0, 1, "t1_fut_brule", 0), ("c", 1.4, 1.6, "t1_pneus", 0), ("m", -1.5, 1.4, "chaise_bois_renversee", 1), ("c", 1, .2, "t1_caisses_biere", 0)]),
    ("flaque de sang et trousse", 2, 2, [("b", 0, 1.4, "d:tache_sang[forme=grande_flaque,pose=sol]", 0), ("b", 1, 1.6, "d:tache_sang[forme=trainee,pose=sol]", 0), ("c", -1.4, 1, "t2_trousse_secours", 0)]),
    ("hérisson et barbelés", 2, 4, [("m", 0, .6, "u:herisson", 0), ("m", 0, 2.2, "u:herisson", 1), ("m", 1.2, 1.4, "u:barbeles", 0)]),
]
RUELLES = [
    ("tonneaux et cageots", 3, 2, [("c", 0, .1, "t2_tonneau", 0), ("c", 1, .2, "t1_cagettes_marche", 0)]),
    ("gravats au pied du mur", 4, 2, [("b", 0, .1, "d:gravats[taille=grand]", 0), ("b", 1, .2, "d:gravats[taille=moyen]", 0), ("b", .4, 1.1, "d:gravats[taille=petit]", 0)]),
    ("vélo contre le mur", 2, 2, [("m", 0, .1, "velo_abandonne", 0)]),
    ("bois empilé", 3, 2, [("b", 0, .1, "spruce_log[axis=z]|spruce_log[axis=z]", 0), ("b", 1, .1, "spruce_log[axis=z]", 0)]),
    ("chaise et panier", 2, 2, [("m", 0, .1, "chaise_paillee", 1), ("c", 1, .1, "t2_panier", 0)]),
    ("brouette renversée", 2, 2, [("c", 0, .3, "t2_brouette", 0)]),
    ("ordures", 3, 2, [("c", 0, .1, "t1_sacs_poubelle", 0), ("b", 1, .6, "d:jonchee[taille=moyen]", 0)]),
    ("valise et vêtements", 2, 2, [("c", 0, .5, "t2_valises_anciennes", 1), ("c", 1.4, .9, "t1_tas_vetements", 0)]),
]


def vie_de_rue(v, pas=(15, 25), rues=None, graine=0):
    """Un petit désordre tous les 15 à 25 blocs de chaussée, d'un côté puis de l'autre, jamais aligné ; il reste toujours au moins trois blocs pour passer. Rend le nombre de scènes."""
    import blocs as B
    from volume import CONT
    al = random.Random(graine_de(v.id, "vie", graine))
    deja = [(e[1], e[2]) for e in v.des.obj if isinstance(e[-1], dict) and e[-1].get("rue") and e[0] in ("voiture", "m") and (e[0] == "voiture" or e[3] in ("sacs_sable", "d:barricade", "d:barrage_routier"))]
    recents, n = [], 0
    for r in v.rues.values():
        if rues and r.nom not in rues:
            continue
        petite = r.classe == "ruelle"
        l = RUELLES if petite else PETITES_SCENES
        d, s = al.uniform(8, 18), al.choice((-1, 1))
        while d < r.L - 8:
            P, T, N = r.a(d)
            i, j = int(P[0]) - v.x0, int(P[1]) - v.z0
            if v.vo.pont[j, i] or any((P[0] - a) ** 2 + (P[1] - b) ** 2 < 100 for a, b in deja):
                d += al.uniform(4, 8)
                continue
            c = [q for q in l for _ in range(q[1]) if q[0] not in recents[-5:] and (petite or q[2] <= 2 * r.ch - 2.6)]
            if not c:
                d += 5
                continue
            q = al.choice(c)
            s = -s if al.random() < .75 else s

            def ecart_sol(dd):                                          # là où la chaussée tombe juste sur un bloc entier : pas de creux sous les objets
                P_, _, N_ = r.a(dd)
                x_, z_ = P_ + N_ * s * (r.ch - 1.6)
                a_, b_ = int(z_) - v.z0, int(x_) - v.x0
                if not (0 <= a_ < v.H and 0 <= b_ < v.W) or not (6 < dd < r.L - 6):
                    return 9
                h_ = float(v.top[a_, b_])
                return abs(h_ - round(h_))
            d2 = min((d + k for k in range(-5, 6)), key=lambda dd: ecart_sol(dd) + abs(dd - d) * .012)
            P, T, N = r.a(d2)
            if v.vo.pont[int(P[1]) - v.z0, int(P[0]) - v.x0]:
                d += 6
                continue
            F = max(("south", "west", "north", "east"), key=lambda k: dict(south=T[1], north=-T[1], east=T[0], west=-T[0])[k])
            mis = 0
            for t, a, b, nom, f in q[3]:
                e = r.ch - .6 - b + al.uniform(-.25, .25)
                x, z = P + T * (a + al.uniform(-.4, .4)) + N * s * e
                x, z = int(math.floor(x)), int(math.floor(z))
                if not (0 <= z - v.z0 < v.H and 0 <= x - v.x0 < v.W) or v.zv[z - v.z0, x - v.x0] != 1 or not v.des.libre[z - v.z0, x - v.x0]:
                    continue
                k = (U.FACES.index(F) + (f if s > 0 else -f)) % 4
                if nom == "EPAVE":
                    nom = al.choice(EPAVES)
                elif nom == "VOITURE":
                    nom = al.choice(VOITURES[:9])
                if t == "c" and nom not in CONT:
                    continue
                if t == "m" and (nom if ":" in nom else "heraliz_decors:" + nom).replace("u:", "heralisz_utils:") not in B.DEFS:
                    continue
                v.des.objet(t, x, z, nom, U.FACES[k], {"rue": 1})
                mis += 1
            if mis:
                n += 1
                recents.append(q[0])
                deja.append((P[0], P[1]))
            d += al.uniform(*pas) * (1.25 if petite else 1)
    return n


def retirer(v, refuse):
    """Ôte des bâtiments (refuse(b) -> bool) avant le dessin des parcelles, et renumérote le reste."""
    garde = [b for b in v.b if not refuse(b)]
    suppr = {b["n"] for b in v.b} - {b["n"] for b in garde}
    garde = [b for b in garde if b.get("parent") is None or b["parent"] not in suppr]
    n0 = len(v.b) - len(garde)
    if not n0:
        return 0
    neuf = {b["n"]: k for k, b in enumerate(garde)}
    pris = np.zeros_like(v.pris)
    for b in garde:
        pris[v.pris == b["n"] + 1] = neuf[b["n"]] + 1
    for b in garde:
        b["n"] = neuf[b["n"]]
        if b.get("parent") is not None:
            b["parent"] = neuf[b["parent"]]
    v.pris[:], v.b = pris, garde
    return n0


def annexes_au_sec(v, ecart=1.7):
    """Après W.hauteurs : une cabane ou un garage qui se retrouverait enterré, ou perché, disparaît."""
    def refuse(b):
        if b.get("parent") is None or b["opts"].get("y") is None:
            return False
        i, j = b["x"] - v.x0, b["z"] - v.z0
        s = v.sol[max(0, j - 1):j + b["p"] + 1, max(0, i - 1):i + b["l"] + 1]
        y = b["opts"]["y"] + 1
        return abs(float(np.median(s)) - y) > ecart or float(np.percentile(s, 92)) - y > ecart + .9 or y - float(np.percentile(s, 8)) > ecart + .9
    return retirer(v, refuse)


def arbres_modeles(v):
    """Aucun arbre en cubes de feuilles : chaque arbre devient une essence modelée (U.REMPLACE dit laquelle, au moment de l'assemblage) ; ce qui n'a pas de modèle est ôté. Rend le nombre d'arbres gardés."""
    F, out, n = U.formes(), [], 0
    for e in v.des.obj:
        if e[0] == "arbre":
            if U.modele(e[3]) is None and (e[3] not in F or e[3].startswith("buisson")):
                continue
            n += 1
        out.append(e)
    v.des.obj = out
    return n


# maisons en rangée : (numéros de palette clairs, numéros de pierre ou de brique sombre)
TEINTES = {"bourg_etroite": ((3, 4, 5, 6, 7), (0, 1, 2)), "bourg_galerie": ((3, 4, 5, 6, 7), (0, 1, 2)), "bourg_echoppe": ((3, 4, 5, 6, 7), (0, 1, 2)), "bourg_passage": ((3, 4, 5, 6, 7), (0, 1, 2)),
           "mitoyenne_oriel": ((2, 0), (1,)), "mitoyenne_boutique": ((1, 3, 2), (0,)), "mitoyenne_porche": ((3, 4, 5, 6, 7), (1, 2)), "mitoyenne_brique": ((1, 0), (2,)), "mitoyenne_redents": ((0, 2), (1,)),
           "pecheur_pierre": ((1, 3), (0, 2)), "maison_village_lucarnes": ((3, 0), (2, 1))}


BRUNE = {3, 4, 6}                                                      # palettes à toit de tuile brune, dans les familles à huit palettes


def teindre(v, pierre=.25):
    """Trois maisons sur quatre en enduit clair, une en pierre ou en brique ; jamais deux voisines de la même teinte ni, si possible, du même toit. À appeler après les hauteurs, avant les parcelles."""
    vus = []
    for b in sorted((b for b in v.b if b["nom"] in TEINTES), key=lambda b: (str(b.get("rue")), str(b.get("cote")), b.get("d") or 0, b["x"])):
        if "palette" in b["opts"]:
            continue
        clairs, sombres = TEINTES[b["nom"]]
        huit = len(clairs) == 5
        x, z = b["x"] + b["l"] / 2, b["z"] + b["p"] / 2
        pres = [(math.hypot(x - a, z - c), f, n, k) for a, c, f, n, k in vus if abs(x - a) < 60 and abs(z - c) < 60]
        l = sombres if U.hachage(b["x"], b["z"], 91) < pierre * 1.7 and not any(d < 30 and k for d, _, _, k in pres) else clairs

        def note(n):
            s = .35 * U.hachage(b["x"] + n, b["z"], 92)
            for d, f, m, _ in pres:
                p = (60 - d) / 60
                if f == huit and m == n:
                    s += 1.4 * p
                if huit and f and d < 24 and (n in BRUNE) == (m in BRUNE):
                    s += .55 * p
            return s
        n = min(l, key=note)
        b["opts"]["palette"] = n
        vus.append((x, z, huit, n, l is sombres))
    return len(vus)


# façades de couleur : teintes sourdes seulement (bleu gris, vert sauge, ocre rouge passé), rares, jamais deux voisines
TONS = {"bleu": "lapis_block", "sauge": "prismarine_bricks", "ocre": "light_gray_terracotta", "terre": "d:enduit_terre"}      # le rouge passé sort assez fort dans le jeu : une seule petite maison, au port
COLORABLES = ("pecheur_pierre", "pecheur_haute", "mitoyenne_boutique", "mitoyenne_oriel", "bourg_galerie", "bourg_echoppe", "bourg_etroite", "bourg_passage", "maison_village_lucarnes", "maison_plain_pied",
              "pavillon_garage", "maison_bois_galerie")


def colorer(v, part=8, rues=None, zone=None, tons=("bleu", "sauge", "ocre"), noms=COLORABLES):
    """Une maison sur `part` en couleur sourde, parmi celles des rues données (ou dans la zone (x0, z0, x1, z1)) ; jamais deux voisines, jamais deux fois le même ton à la suite. Après teindre."""
    def ici(b):
        x, z = b["x"] + b["l"] / 2, b["z"] + b["p"] / 2
        return (rues is None or b.get("rue") in rues) and (zone is None or zone[0] <= x <= zone[2] and zone[1] <= z <= zone[3])
    tous = [b for b in v.b if b.get("parent") is None and b["style"] in ("mitoyen", "centre", "village", "maison", "pavillon") and ici(b)]
    l = sorted((b for b in tous if b["nom"] in noms), key=lambda b: U.hachage(b["x"], b["z"], 171))
    but, mis = max(1, round(len(tous) / part)), []
    for d in (64, 52, 44, 38, 33, 29, 26):
        for b in l:
            if len(mis) >= but:
                break
            x, z = b["x"] + b["l"] / 2, b["z"] + b["p"] / 2
            if b not in mis and all(math.hypot(x - q["x"] - q["l"] / 2, z - q["z"] - q["p"] / 2) >= d for q in mis):
                mis.append(b)
    vus = []
    for b in sorted(mis, key=lambda b: (b["x"], b["z"])):
        x, z = b["x"], b["z"]
        pres = sorted((math.hypot(x - a, z - c), t) for a, c, t in vus)[:2]
        n = {t: sum(q == t for _, _, q in vus) for t in tons}
        choix = [q for q in tons if q != "ocre" or b["nom"] not in ("mitoyenne_boutique", "mitoyenne_oriel")] or tons      # le rouge passé reste aux petites maisons
        t = min(choix, key=lambda t: (any(q == t for _, q in pres[:1]), n[t], any(q == t for _, q in pres), U.hachage(x + len(t), z, 172)))
        b["opts"]["facade"] = TONS[t]
        vus.append((x, z, t))
    return len(mis), len(tous)


def cases_objet(t, nom, face):
    """Décalages (dx, dz) des cases au sol d'un objet posé."""
    from volume import CONT, PROPS, cellule
    import blocs as B
    if t in ("c", "voiture") and nom in CONT:
        return {(q[0], q[2]) for q in (cellule(k, face) for k in CONT[nom]["cellules"])}
    if t in ("voiture", "arbre"):
        return {(a, b) for a in range(-2, 3) for b in range(-2, 3)}
    if t == "m":
        n = B.decouper(nom if ":" in nom else "heraliz_decors:" + nom)[0]
        ta = (B.PREVUS.get(n) or PROPS.get(n) or {}).get("taille") or [1, 1, 1]
        return {(q[0], q[2]) for q in (cellule((i, 0, -k), face) for i in range(ta[0]) for k in range(ta[2]))}
    return {(0, 0)}


def prises(v, marge=1):
    """Cases déjà tenues par un objet posé, avec une marge."""
    m = np.zeros((v.H, v.W), bool)
    for e in v.des.obj:
        if e[0] in ("sol", "plaque"):
            continue
        i, j = int(e[1]) - v.x0, int(e[2]) - v.z0
        for a, b in cases_objet(e[0], e[3], e[4] if len(e) > 4 and isinstance(e[4], str) else "south"):
            if 0 <= j + b < v.H and 0 <= i + a < v.W:
                m[j + b, i + a] = True
    return nd_dilate(m, marge) if marge else m


def grand_objet(v, nom, x, z, face="south", rayon=9, zones=(0,), genre="m", lot=False, devant=2, marge=1, plat=True, masque=None):
    """Pose un objet de plusieurs cases au plus près de (x, z), là où toute son emprise est libre et à l'écart des rues, des murs et des autres objets ; `devant` cases restent dégagées devant lui. Rend (x, z) ou None."""
    l = sorted(cases_objet(genre, nom, face))
    dx, dz = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}[face]
    large = {(a + dx * k, b + dz * k) for a, b in l for k in range(devant + 1)} | {(a + c, b + d) for a, b in l for c in range(-marge, marge + 1) for d in range(-marge, marge + 1)}
    bon = np.isin(v.zv, zones) & (v.pris == 0) & ~v.eau & v.des.libre & ~prises(v, 0) & ~v.vo.pont
    if getattr(v, "lot", None) is not None and not lot:
        bon &= (v.lot == 0) | np.isin(v.zv, (7,))
    if masque is not None:
        bon &= masque
    clo = getattr(v.des, "cloture", None)
    if clo is not None:
        bon &= clo == 0
    i0, j0 = int(x) - v.x0, int(z) - v.z0
    for a, b in sorted(((a, b) for a in range(-rayon, rayon + 1) for b in range(-rayon, rayon + 1)), key=lambda q: q[0] ** 2 + q[1] ** 2):
        i, j = i0 + a, j0 + b
        if all(0 <= j + q < v.H and 0 <= i + p < v.W and bon[j + q, i + p] for p, q in large):
            if plat and float(np.ptp([v.sol[j + q, i + p] for p, q in l])) > 2.0:      # à cheval sur une terrasse : un pied resterait dans le vide
                continue
            v.des.objet(genre, i + v.x0, j + v.z0, nom, face)
            for p, q in l:
                v.des.libre[j + q, i + p] = False
            if plat:
                xs, zs = [i + p for p, _ in l], [j + q for _, q in l]
                v.des.plats.append([min(xs) + v.x0, min(zs) + v.z0, max(xs) + v.x0, max(zs) + v.z0, None, "entier"])
            return i + v.x0, j + v.z0
    v.avis.append("%s : pas de place vers (%d, %d)" % (nom, x, z))
    return None


AUTRES = ("gares", "port_quais", "petits_lieux", "bunkers")              # lieux des autres équipes qui touchent mes villes


def voisins(v):
    """Cases où un bâtiment d'une autre équipe (gare, quais du port, petits lieux, bunkers) pose ses propres blocs au niveau du sol. Il passe après nos objets : ce qui serait dessous disparaîtrait, ou sortirait coupé."""
    if getattr(v, "_voisins", None) is not None:
        return v._voisins
    import contextlib
    import importlib.util
    import io
    import registre as R
    m = np.zeros((v.H, v.W), bool)
    for n in AUTRES:
        f = U.ICI / (n + ".py")
        if not f.exists():
            continue
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                s = importlib.util.spec_from_file_location("voisin_" + n, f)
                g = importlib.util.module_from_spec(s)
                s.loader.exec_module(g)
            l = list(getattr(g, "POSES", []))
        except Exception as e:  # noqa: BLE001
            v.avis.append("voisins : %s ne se charge pas (%s)" % (n, e))
            continue
        for p in l:
            if p[0] not in R.TOUS:
                continue
            a, _, c = R.TOUS[p[0]]["taille"][:3]
            if p[4] % 2:
                a, c = c, a
            if p[2] >= v.x0 + v.W or p[2] + a <= v.x0 or p[3] >= v.z0 + v.H or p[3] + c <= v.z0:
                continue
            o = {k: w for k, w in (p[5] if len(p) > 5 and isinstance(p[5], dict) else {}).items() if k not in ("y", "route", "chevauche", "recycleur")}
            w = R.construire(p[0], p[1], **o)
            w = w.tourne(p[4]) if p[4] else w
            q = (w.a[w.cave + 1:w.cave + 4] != 0).any(0)
            i0, j0 = p[2] - v.x0, p[3] - v.z0
            a0, a1, c0, c1 = max(0, j0), min(v.H, j0 + w.p), max(0, i0), min(v.W, i0 + w.l)
            if a0 < a1 and c0 < c1:
                m[a0:a1, c0:c1] |= q[a0 - j0:a1 - j0, c0 - i0:c1 - i0]
    v._voisins = m
    return m


def eviter_voisins(v):
    """Après les parcelles : aucun objet tiré au hasard ne tombe sous un bâtiment d'une autre équipe."""
    m = voisins(v)
    if m.any():
        v.des.libre &= ~nd_dilate(m, 1)
    return int(m.sum())


def retirer_voisins(v):
    """À la fin : ce qui y est quand même (objets placés à la main) s'en va, au lieu d'être effacé ou coupé en deux dans le jeu."""
    m, garde, n = voisins(v), [], 0
    if not m.any():
        return 0
    for e in v.des.obj:
        ote = False
        if e[0] not in ("sol", "plaque"):
            i, j = int(e[1]) - v.x0, int(e[2]) - v.z0
            l = {(0, 0)} if e[0] in ("arbre", "b") else cases_objet(e[0], e[3], e[4] if len(e) > 4 and isinstance(e[4], str) else "south")
            ote = any(0 <= j + b < v.H and 0 <= i + a < v.W and m[j + b, i + a] for a, b in l)
        if ote:
            n += 1
        else:
            garde.append(e)
    v.des.obj[:] = garde
    return n


def degager_vues(v, vues, pres=4.0, loin=11.0, angle=30):
    """Aucun arbre ni grand objet juste devant les points de vue des photos : on retire ce qui bouche l'image. (nom, x, y, z, lacet, tangage)."""
    n = 0
    garde = []
    for e in v.des.obj:
        ote = False
        if e[0] in ("arbre", "voiture") or e[0] == "m" and str(e[3]).startswith(("panneau_publicitaire", "kiosque", "mat_stade", "feu_tricolore")) or e[0] == "b" and str(e[3]).startswith("u:lampadaire"):
            for q in vues:
                if isinstance(q[2], (int, float)) and q[2] > 90:
                    continue
                dx, dz = e[1] + .5 - q[1], e[2] + .5 - q[3]
                d = math.hypot(dx, dz)
                if d < (pres if e[0] == "arbre" else 3):
                    ote = True
                elif d < loin and e[0] == "arbre":
                    a = math.degrees(math.atan2(-dx, dz)) % 360                # lacet : 0 sud, 90 ouest
                    ote |= abs((a - q[4] + 180) % 360 - 180) < angle
        if ote:
            n += 1
            if e[0] == "arbre":                                        # la fosse se referme : le sol d'autour revient
                i, j = int(e[1]) - v.x0, int(e[2]) - v.z0
                a0, a1, c0, c1 = max(0, j - 3), min(v.H, j + 4), max(0, i - 3), min(v.W, i + 4)
                s = v.des.sol[a0:a1, c0:c1]
                autour = s[s != SOL["terre"]]
                if len(autour):
                    s[s == SOL["terre"]] = np.bincount(autour).argmax()
        else:
            garde.append(e)
    v.des.obj[:] = garde
    return n


def affiches(v, lieux):
    """Grands panneaux publicitaires en lambeaux au bord des routes d'entrée : (rue, abscisse ou point, côté). Le panneau regarde ceux qui arrivent en ville ; sans place d'un côté, on essaie l'autre, puis un peu plus loin."""
    n = 0
    for rue, d0, cote in lieux:
        r = v.rues.get(rue)
        if r is None:
            continue
        d0 = r.pres(*d0) if isinstance(d0, tuple) else d0 if d0 >= 0 else r.L + d0
        fait = False
        for dd in (0, 16, -16, 32):
            for s in ((1, -1) if cote == "d" else (-1, 1)):
                d = min(max(d0 + dd, 8), r.L - 8)
                P, T, N = r.a(d)
                vers = -T if d < r.L / 2 else T                       # l'entrée de ville la plus proche
                f = max(("south", "west", "north", "east"), key=lambda q: dict(south=vers[1], north=-vers[1], east=vers[0], west=-vers[0])[q])
                x, z = P + N * s * (r.demi + 5.5)
                k = len(v.avis)
                if grand_objet(v, "panneau_publicitaire", x, z, f, rayon=8, devant=1, lot=True) is not None:
                    fait = True
                    break
                del v.avis[k:]
            if fait:
                break
        n += fait
        if not fait:
            v.avis.append("panneau publicitaire : pas de place sur %s" % rue)
    return n


BORDURES = (("rose_bush", "oxeye_daisy", "azure_bluet"), ("lilac", "white_tulip", "azure_bluet"), ("peony", "pink_tulip", "oxeye_daisy"), ("rose_bush", "cornflower", "allium"), ("lilac", "allium", "cornflower"))


def fleurir_facades(v, part=.55, styles=("mitoyen", "centre")):
    """Plates-bandes d'une case au pied des façades en rangée, jamais devant une porte. Après J.tout_amenager."""
    n = 0
    for b in v.b:
        if b.get("parent") is not None or b["style"] not in styles or b["genre"] == "immeuble":
            continue
        lo, al = Lot(v, b), seme(v, b, "facade")
        portes = {i + k for i, _, f, _ in entrees_locales(lo) if f == "south" for k in (-1, 0, 1, 2)}

        def bati(i, j):
            x, z = lo.m(i, j)
            c, a = z - b["z"], x - b["x"]
            return 0 <= c < b["p"] and 0 <= a < b["l"] and bool(b["_bati"][c, a])
        g, i = al.choice(BORDURES), 1
        while i < lo.w - 1:
            long = al.randint(2, 4)
            if al.random() < part:
                for k in range(i, min(i + long, lo.w - 1)):
                    if k in portes:
                        continue
                    j = 1
                    while j > -lo.p + 2 and not bati(k, j - 1):
                        j -= 1
                    if j < -4 or not lo.ok(k, j):
                        continue
                    lo.sol(k, j, k, j, "terre")
                    f = g[0] if al.random() < .45 else g[1] if al.random() < .5 else g[2]
                    lo.objet("b", k, j, f + "[half=lower]|" + f + "[half=upper]" if f in ("rose_bush", "lilac", "peony") else f)
                    n += 1
            i += long + al.randint(0, 2)
    return n


# petits tas d'objets d'un port de pêche ou d'un dépôt : [(type, dx, dz, nom, face ou None : au hasard)]
TAS_PORT = [
    [("m", 0, 0, "casier_peche", "south"), ("m", 1, 0, "casier_peche", "south"), ("m", 2, 0, "casier_peche", "south"), ("m", 0, 1, "casier_peche", "east"), ("m", 2, 2, "filet_peche", None)],
    [("c", 0, 0, "t1_palette_cartons", "south"), ("c", 0, 2, "t1_palette_cartons", "south"), ("c", 3, 1, "t1_cartons_ecrases", None)],
    [("m", 0, 0, "touret_cable", "south"), ("m", 2, 1, "touret_cable", "east"), ("m", 1, 2, "cables_au_sol", None)],
    [("m", 0, 0, "fut_renverse", None), ("c", 1, 0, "t1_fut_brule", "south"), ("c", 2, 1, "t1_jerricans", None), ("b", 0, 1, "d:tas_fer[taille=moyen]", None)],
    [("c", 0, 0, "t2_caisse_peche", None), ("c", 2, 0, "t2_casier_peche", "south"), ("m", 1, 2, "filet_peche", None), ("c", 3, 2, "t2_seau", None)],
    [("m", 0, 0, "barque_buche", "south"), ("c", 3, 0, "t3_bouee_sauvetage", "south"), ("c", 3, 2, "t1_pneus", None)],
    [("b", 0, 0, "spruce_log[axis=x]|spruce_log[axis=x]", None), ("b", 1, 0, "spruce_log[axis=x]|spruce_log[axis=x]", None), ("b", 0, 1, "spruce_log[axis=x]", None), ("b", 1, 1, "spruce_log[axis=x]", None), ("c", 3, 0, "t2_caisse_outils", None)],
    [("c", 0, 0, "t3_caisse_douane", "south"), ("c", 1, 0, "t1_cartons_eventres", None), ("m", 0, 2, "papiers_au_sol", None)],
]


def quai_vivant(v, masque, n=26, pas=9, tas=None, al=None):
    """Cour de port ou de dépôt : petits tas de matériel, espacés, jamais alignés, passage toujours libre entre eux. Rend le nombre de tas."""
    import blocs as B
    from volume import CONT
    al = al or random.Random(graine_de(v.id, "quai_vivant"))
    from scipy import ndimage as nd
    d = nd.distance_transform_edt(masque & (v.pris == 0) & (v.zv == 0) & v.des.libre)
    c = np.argwhere(d > 2.4).tolist()
    al.shuffle(c)
    faits, k, l = [], 0, list(tas or TAS_PORT)
    al.shuffle(l)
    for j, i in c:
        if k >= n:
            break
        if any((j - a) ** 2 + (i - b) ** 2 < pas * pas for a, b in faits):
            continue
        g, sx, sz = l[k % len(l)], al.choice((-1, 1)), al.choice((-1, 1))
        mis = 0
        for t, a, b, nom, f in g:
            jj, ii = j + b * sz, i + a * sx
            if not (0 <= jj < v.H and 0 <= ii < v.W) or not masque[jj, ii] or v.pris[jj, ii] or not v.des.libre[jj, ii]:
                continue
            if t == "c" and nom not in CONT or t == "m" and "heraliz_decors:" + nom not in B.DEFS:
                continue
            v.des.objet(t, ii + v.x0, jj + v.z0, nom, f or al.choice(U.FACES))
            v.des.libre[jj, ii] = False
            mis += 1
        if mis:
            faits.append((j, i))
            k += 1
    return k


def rangee(v, rue, cote, d0, d1, noms, essais=6, **o):
    """Comme v.remplir, mais essaie plusieurs tirages et garde la rangée la plus complète (façade bâtie la plus longue, puis la plus variée)."""
    debut, pris, avis, mieux = len(v.b), v.pris.copy(), len(v.avis), None
    for g in range(essais):
        l = v.remplir(rue, cote, d0, d1, noms, graine=g, **o)
        note = sum((b["l"] if b["q"] % 2 == 0 else b["p"]) for b in l) + 1.5 * len({b["nom"] for b in l}) - .8 * sum(a["nom"] == b["nom"] for a, b in zip(l, l[1:]))
        if mieux is None or note > mieux[0]:
            mieux = (note, g)
        del v.b[debut:], v.avis[avis:]
        v.pris[:] = pris
    return v.remplir(rue, cote, d0, d1, noms, graine=mieux[1], **o)


def pentes_au_naturel(v):
    """Cours dallées sur forte pente rendues à l'herbe (W.cours_en_pente), sauf ce qui a été mis à niveau exprès : perrons, seuils, quais, places. À appeler juste après J.tout_amenager."""
    import _ouest as W
    avant = v.des.sol.copy()
    n = W.cours_en_pente(v)
    g = v.des.fixe.copy()
    if hasattr(v.des, "quai"):
        g |= v.des.quai > 0
    v.des.sol[g] = avant[g]
    return n


def abimer(v, part=.25, noms=("mitoyenne", "bourg_", "maison_", "pecheur_", "ferme_maison", "ferme_longere_seule", "villa_", "pavillon", "ville_immeuble", "ville_angle", "ville_petits_bureaux")):
    """Complète les dégâts (toit crevé, mur ouvert, végétation) jusqu'à `part` des bâtiments, en les espaçant ; jamais une salle à carte. À appeler avant les parcelles. Rend (abîmés, total)."""
    l = [b for b in v.b if b.get("parent") is None and b["style"] not in ("rien", "annexe") and not b["nom"].startswith(("petit_", "jetee", "voilier", "feu_", "urbain_"))]
    faits = [b for b in l if b["opts"].get("degats")]
    libres = sorted((b for b in l if not b["opts"].get("degats") and b["nom"].startswith(noms) and "salle" not in b["opts"]), key=lambda b: U.hachage(b["x"], b["z"], 57))
    for ecart in (42, 26, 12):
        for b in libres:
            if len(faits) >= part * len(l):
                return len(faits), len(l)
            if b["opts"].get("degats") or any(math.hypot(b["x"] - q["x"], b["z"] - q["z"]) < ecart for q in faits):
                continue
            b["opts"]["degats"] = (1, 1, 2, 2, 3)[int(U.hachage(b["x"], b["z"], 58) * 5)]
            faits.append(b)
    return len(faits), len(l)
