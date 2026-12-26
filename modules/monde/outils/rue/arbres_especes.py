"""Espèces et formes des arbres de l'île : un générateur par famille (conifère à étages, arbre à masses de feuilles, arbre mort, buisson), des fiches par forme.

Ajouter une forme : une ligne de plus dans ESPECES, À LA FIN de la liste de son espèce (les numéros des formes sont figés : ils sont sur la carte).
Longueurs en blocs, rayons de bois en pixels."""
import json
import math
from pathlib import Path

import numpy as np

import arbres_textures as T
import sousbois as SB
import style_sapins as Y
from arbres import _tient, clarte, frange, surface, LARGE, PPB, Morceau, _branche, _plans, couper, croix, Couronne, boule, cadre, coeur, eclairer, portrait, tenir, touffe
from arbres_bois import SOL, anneaux_tronc, branche_libre, cases_tronc, courbe, decouper, ligne, rompu, souche, tube
from arbres_bois import rond as _rond
from elagage import detachees, garder, pointes
from arbres_geants import FORMES as GEANTS, geant
from arbres_nature import NEIGE, ROCHERS, ROSEAUX, TRONCS, arbuste_neige, rocher, roseau, tronc_couche
from geo import Planche, repartir, tourner


_QP = {}


def _planche_palmier():
    """La planche des palmiers (celle des palmes de décor) : les arbres palmiers s'en servent aussi, sans nouvelle image."""
    import palmiers as PA
    if "palmier" not in _QP:
        _QP["palmier"] = PA.planche()
        x, y, L, H = _QP["palmier"].lieux["ecorce_haute"]
        _QP["palmier"].motif = {"ecorce_haute": (L, H)}
    return _QP["palmier"]


NATURE = ("rocher", "rocher_sable", "rocher_neige", "tronc_couche", "roseau", "arbuste_neige", *SB.FOURRES)      # jamais coupés, pas de souche
PLANCHES = {"palmier": _planche_palmier}


# ------------------------------------------------------------------------------------------------ conifères à étages
def conifere(P, forme, g, niveau=0):
    """forme : h, r (hauteur, rayon du bas) ; nu : hauteur libre sous les branches les plus basses ; serre : écart des étages (plus petit : plus dense) ; cone : silhouette
    (petit : colonne, grand : pointe fine) ; pente : branches plus ou moins tombantes ; alea : irrégularité ; axe : points (y, dx, dz) ; rt : rayon du pied ;
    vides : part des branches tombées ; bois : rameaux secs sur le tronc nu ; images, pointe, ecorce ; lobes, bosses : tronc."""
    H, R0, nu, alea = forme["h"] * 16.0, forme["r"] * 16.0, forme["nu"] * 16.0, forme.get("alea", 0.12)
    images, pointe, eco = forme.get("images", ("epicea0", "epicea1", "epicea2")), forme.get("pointe", "fleche_epicea"), forme.get("ecorce", "ecorce_epicea")
    r = np.random.default_rng(g)
    m = Morceau()
    rt = forme.get("rt", 2.5 + 0.021 * H)
    pen = r.uniform(-1, 1, 2) * 0.18
    axe = ligne(forme.get("axe") or [(0, 0, 0), (forme["h"] * 0.5, pen[0] * 0.3, pen[1] * 0.3), (forme["h"], pen[0], pen[1])])
    pen0 = forme.get("pente", 0.16)
    bas = nu + 0.24 * R0 + pen0 * R0 - 2.0                              # hauteur du premier étage pour que ses pointes soient à « nu »
    haut_t = 16.0 * round(H * 0.86 / 16)
    ys = [SOL, 4, 16] + [y for y in range(48, int(H), 32 if niveau == 0 else 48) if y < haut_t - 8] + [haut_t]
    rs = [rt * 1.80 if y < 0 else rt * 1.16 if y == 4 else max(0.6, rt * (1 - (max(y, 0) / H) ** 1.15)) for y in ys]
    opt = dict(lobes=forme.get("lobes", 4), bosses=forme.get("bosses", 0.03))
    m.tronc, m.dur = cases_tronc([(axe, ys, rs)], haut_t)
    m.rayon, m.pied = rt, dict(axe=axe, ys=ys, rs=rs, eco=eco, **opt)
    vu = next(i for i, y in enumerate(ys) if y >= min(haut_t, bas + (0.42 if niveau == 0 else 0.10) * (H - bas))) + 1    # plus haut, le tronc est caché par les branches
    fin_ = [1.0 if y < max(8, bas - 8) or not Y.STYLE["sapin"] else 0.72 - 0.10 * min(1.0, max(0.0, (16.0 - forme["h"]) / 8.0)) for y in ys]      # tronc un peu plus fin dans les branches (dessin seulement : la collision ne change pas)
    tube(m, P, eco, [axe(y) for y in ys[:vu]], [a * b for a, b in zip(rs[:vu], fin_)], 7 if niveau == 0 else 4, tour=1.0 if rt < 8 else 2.0, alea=np.random.default_rng(g + 5), **(opt if niveau == 0 else {}))
    fin = H - 9.0                                                       # au-dessus : une simple tige, vue entre les étages quand on est à leur hauteur
    zs = np.linspace(ys[vu - 1], fin, max(1, int(math.ceil((fin - ys[vu - 1]) / (31.0 if niveau == 0 else 70.0)))) + 1)
    tube(m, P, eco, [axe(z) for z in zs], [max(0.7, rt * (1 - (z / H) ** 1.15) * fin_[vu - 1]) for z in zs], 3, tour=1.0, clair=0.8)
    y, k, fl, dep = bas, 0, 17.0, r.uniform(0, 6)
    sommet = H - fl
    if Y.STYLE["sapin"]:
        Y.feuillage(m, P, forme, g, niveau, H, R0, bas, axe, rt)
        y = H
    while y < H - fl * 0.72:                                            # étages, du bas vers le haut
        t = (y - bas) / (H - bas)
        R = max(5.5, R0 * (1 - t) ** forme.get("cone", 0.86) * (0.94 + 0.06 * math.sin(k * 2.4 + g)) * r.uniform(1 - alea, 1 + alea) * (0.90 if k == 0 else 1))
        R = min(R, 54.0) * (1.06 if niveau else 1.0)                    # de loin, moins de branches par étage : un peu plus longues, la silhouette reste la même
        nb = int(np.clip(round(3.7 + R / 12.0), 5, 8)) if niveau == 0 else 5 if R > 20 else 4
        dep += math.pi / nb + r.uniform(-0.18, 0.18)
        pente = pen0 + 0.10 * (1 - t) + (0.24 if niveau else 0.0)       # les branches du bas tombent plus ; de loin, plus raides : on n'en voit que le dessus
        plie = niveau == 0 and (R > 40 or R * (0.36 + pente) > 25)      # branche en deux morceaux : courbée, et chacun tient à portée d'une case
        o, monte = axe(y), 0.22 * R + 2.0
        ecart = forme.get("serre", 1.0) * (6.6 + 0.205 * R) * (1.0 if niveau == 0 else 1.22)
        mini = ecart + 2.5                                              # un étage descend au moins jusqu'au sommet de celui du dessous : pas de ciel entre deux chapeaux
        az = [dep + 2 * math.pi * (j + r.uniform(-0.11, 0.11)) / nb for j in range(nb)]
        lon = [min(54.0, 33.0 / (0.38 + pente) if niveau == 0 else 99, R * r.uniform(1 - 1.1 * alea, 1 + 0.7 * alea)) for _ in range(nb)]
        cr = []
        for j in range(nb):                                            # creux entre la branche j et la suivante
            w = (az[j] + (az[j + 1] if j + 1 < nb else az[0] + 2 * math.pi)) / 2
            q = R * r.uniform(0.58, 0.70)
            cr.append(o + np.array([math.sin(w) * q, monte - max(R * (0.40 + pente), 0.92 * mini) - 1.0, math.cos(w) * q]))
        tei = np.ones(3) * r.uniform(0.94, 1.04)
        for j in range(nb):
            if forme.get("vides") and r.random() < forme["vides"] * (1 - 0.7 * t):
                continue
            Rj, bout = lon[j], monte - max(lon[j] * (0.36 + pente), mini) + r.uniform(-0.6, 0.6)
            _branche(m, P, images[(j + k) % 2 if Rj > 27 else 2], o, az[j], Rj, monte, bout - (0.07 * Rj if plie else 0), (cr[j - 1], cr[j]), tei, 8.0 if Rj > 39 and not plie else 0.5,
                     coude=(0.52, monte - 0.05 * Rj + r.uniform(-1, 1)) if plie else None, deux=niveau == 0)
        sommet = y + monte
        y += ecart
        k += 1
    x, yy, L, h = P.lieux[pointe]                                       # flèche : deux plans croisés
    pied = min(H - fl, sommet - 8.0, forme.get("fleche", H))            # elle part du dernier étage (ou de plus bas : « fleche », en px)
    o, l = axe(pied), fl * L / h / 2
    for a in (0.4, 0.4 + math.pi / 2):
        d, up = np.array([math.cos(a), 0, math.sin(a)]) * l, np.array([0, H + 1.5 - pied, 0])
        m.feuille([o - d + up, o - d, o + d, o + d + up], [(x, yy), (x, yy + h), (x + L, yy + h), (x + L, yy)], envers=1.0, opaque=0.4)
    if niveau == 0:
        for i in range(forme.get("bois", 0)):                            # rameaux secs du tronc nu
            a, y1 = dep + i * 2.4, nu * r.uniform(0.62, 1.15)
            branche_libre(m, P, eco, axe(y1), (math.sin(a), r.uniform(-0.25, 0.15), math.cos(a)), r.uniform(9, 17) + rt, max(0.8, rt * 0.16), r, n=1, cotes=3, tordu=0.1, r1=0.3)
    return m


# ------------------------------------------------------------------------------------------------ arbres à masses de feuilles
PART = 0.62                                                              # part de la surface de la couronne habillée par ses touffes


EPAIS = 1.06                                                             # à l'horizon : deux images croisées, un peu élargies, car vues de biais elles sont plus étroites que l'arbre
# formes dont l'image, prise du côté le plus large, montrait plus de 15 % d'arbre de trop par rapport à la version de 32 à 72 blocs (mesuré le 24/12, tous côtés, d'en haut et d'en bas)
EPAIS_FORMES = dict(chene_3=0.92, chene_4=0.90, chene_6=0.90, chene_7=0.93, bouleau_5=0.84, bouleau_6=0.93, hetre_3=0.89, hetre_4=0.97, pin_2=0.94, pin_3=0.84, pin_5=0.92, saule_1=0.93)
LOIN = dict(R=1.45, part=0.66, fond=0.30, carte=0.92, ecart=0.14)                    # version de loin : grandeur des touffes, part de la surface habillée, pied, carte à plat


def nombre_touffes(forme, R, part):
    """Nombre de touffes pour habiller « part » de la surface de la couronne (chaque point de l'écran peint en trop coûte des images par seconde)."""
    a, b, c = (k ** 1.6 for k in forme["axes"])
    return max(5, int(round(part * forme.get("dense", 1.0) * 4 * math.pi * ((a * b + a * c + b * c) / 3) ** (1 / 1.6) / ((2 * 0.9 * R) ** 2 * forme.get("aplati", 0.90)))))


def feuillu(P, forme, g, niveau=0):
    """fourche : hauteur où le tronc s'ouvre ; rt : rayon au pied ; fin : rayon à la fourche / rt ; axe : points (y, dx, dz) ; tiges : axes de tiges en plus (double tronc), rt2 ;
    bosses, lobes : tronc noueux, contreforts ; trou : tronc creux ; centre, axes : couronne ; dense, R, aplati : touffes ; lobes_feuilles, creux, relief, coeur : bosses de la couronne, leur ombre, grandeur du cœur opaque ; boules : petite couronne en tant de boules, sans cœur ;
    branches : charpentières ; tordu : branches en vrille ; libres : branches nues qui dépassent ; images ; ecorce, ecorce_haut (au-dessus de la mi-hauteur) ; rideaux : saule."""
    r = np.random.default_rng(g)
    m = Morceau()
    rt, eco, eco2 = forme["rt"], forme["ecorce"], forme.get("ecorce_haut", forme["ecorce"])
    pen = r.uniform(-0.15, 0.15, 2)
    axes_ = [forme.get("axe") or [(0, 0, 0), (forme["fourche"] * 0.5, pen[0] * 0.4, pen[1] * 0.4), (forme["fourche"], pen[0], pen[1])]] + forme.get("tiges", [])
    tiges = []
    for i, l in enumerate(axes_):
        axe, Fi, ri = ligne(l), l[-1][0] * 16.0, rt * (1.0 if i == 0 else forme.get("rt2", 0.8))
        ys = anneaux_tronc(Fi)
        rs = [ri * (1.75 if y < 0 else 1.14 if y == 4 else 1.0 - (1 - forme.get("fin", 0.74)) * (y / Fi)) for y in ys]
        tiges.append((axe, ys, rs))
        opt = dict(tour=2.0 if ri > 6 else 1.0, lobes=forme.get("lobes", 4) if i == 0 else 0, bosses=forme.get("bosses", 0.04))
        q, n = np.random.default_rng(g + 5 + i), 8 if ri > 3.4 else 6
        if len(axes_) > 1:                                              # plusieurs troncs : chacun s'affine en haut et continue dans sa branche maîtresse, sans marche (collisions inchangées)
            rs = rs[:-1] + [rs[-1] * 0.84]
        if niveau:                                                      # de loin : cinq pans, moins d'anneaux, écorce du haut pour le pin
            z = [0, 2] + list(range(4, len(ys) - 1, 2)) + [len(ys) - 1] if len(ys) > 4 else [0, 2, len(ys) - 1]
            tube(m, P, eco2, [axe(ys[k]) for k in z], [rs[k] for k in z], 5 if ri > 5 else 4, tour=opt["tour"], ech=1.0)
        else:
            k = min(max(2, int(len(ys) * 0.36)), len(ys) - 2) if eco2 != eco else len(ys) - 1
            tube(m, P, eco, [axe(y) for y in ys[:k + 1]], rs[:k + 1], n, alea=q, **opt)
            if eco2 != eco:                                             # pin : écorce grise en bas, orangée en haut, raccord par plaques
                tube(m, P, eco + "_mi", [axe(y) for y in ys[k:k + 2]], rs[k:k + 2], n, tour=opt["tour"], ech=64.0 / (ys[k + 1] - ys[k]))
                if k + 2 < len(ys):
                    tube(m, P, eco2, [axe(y) for y in ys[k + 1:]], rs[k + 1:], n, tour=opt["tour"])
        if i == 0:
            m.pied = dict(axe=axe, ys=ys, rs=rs, eco=eco, lobes=opt["lobes"], bosses=opt["bosses"])
    m.tronc, m.dur = cases_tronc(tiges, max(t[1][-1] for t in tiges))
    if forme.get("dur1"):                                               # une seule case à collision : le pied
        m.tronc, m.dur = m.tronc[:1], {c: b for c, b in m.dur.items() if c == (0, 0, 0)}
    m.rayon = rt
    haut = [(t[0](t[1][-1]), t[2][-1], t) for t in tiges]                # bout de chaque tige : (point, rayon, tige)
    Rb, apl, tordu, axes = forme.get("R", 1.34), forme.get("aplati", 0.90), forme.get("tordu", 0.0), np.array(forme["axes"], float)
    R = Rb * 16
    r1 = np.random.default_rng(g + 1)
    C = Couronne(forme["centre"], axes, forme.get("lobes_feuilles", 9), r1, forme.get("creux", 0.30))
    kc = forme.get("coeur", 0.75)
    ms = C.cases(nombre_touffes(forme, Rb, PART), r1, m.tronc, kc - 0.08, kc + 0.36 * R / axes.mean() / 16)
    cen, dehors = [np.array(q, float) * 16 + 8 for q, _ in ms], [d for _, d in ms]
    boules = forme.get("boules") or (5 if niveau and axes.mean() < 2.1 else 0)      # petite couronne vue de loin : sans cœur, dont on ne verrait qu'un dé sombre
    if boules:                                                          # une boule au sommet, les autres autour
        w, nb = r1.uniform(0, 6), boules - 1
        cen = [C.c + C.a * (0, 0.42, 0)] + [C.c + C.a * (0.58 * math.cos(w + 2 * math.pi * i / nb), -0.22 + 0.22 * (i % 2), 0.58 * math.sin(w + 2 * math.pi * i / nb)) for i in range(nb)]
    nouveau = Y.STYLE["feuillu"] and not forme.get("boules")
    if nouveau and Y.FEUILLUS[Y.STYLE["feuillu"]]["masses"]:
        masses = Y.centres(C, np.random.default_rng(g + 2000), max(4, int(round(Y.FEUILLUS[Y.STYLE["feuillu"]]["masses"] * min(1.0, axes.mean() / 3.6)))))
        cen, dehors = masses, [q - C.c for q in masses]
    if niveau == 0:
        for z, (fo, rf, tige) in enumerate(haut):                       # charpentières : de chaque tige vers des masses bien réparties autour d'elle
            miens = [i for i in range(len(cen)) if min(range(len(haut)), key=lambda k: np.linalg.norm((cen[i] - haut[k][0]) * (1, 0.4, 1))) == z] or list(range(len(cen)))
            nb = max(1, int(round(forme["branches"] / len(haut))))
            lot, angles = [max(miens, key=lambda i: cen[i][1] - 0.3 * np.hypot(*(cen[i] - fo)[[0, 2]]))], []
            for i in sorted(miens, key=lambda i: -np.linalg.norm((cen[i] - fo) * (1, 0.5, 1))):
                d = cen[i] - fo
                w = math.atan2(d[0], d[2])
                if len(lot) <= nb and i not in lot and all(abs((w - o + math.pi) % (2 * math.pi) - math.pi) > 2 * math.pi / (nb * 1.7) for o in angles):
                    lot.append(i)
                    angles.append(w)
            for k, i in enumerate(lot):
                fin = C.c + (cen[i] - C.c) * ((0.30 if k == 0 else 0.62) if not nouveau else 0.80)      # la branche s'arrête dans le cœur, où on ne la voit plus
                dep = tige[0](tige[1][-1] - 7) if k == 0 else tige[0](tige[1][-1] * r.uniform(0.74, 0.98))
                r0 = rf * (1.03 if k == 0 else 0.64)
                tire = (fin - dep) * np.array([0.22, 0.60, 0.22]) + np.array([0, 4, 0]) if k else (fin - dep) * 0.5
                if k == 0 and len(haut) > 1:                             # droit dans l'axe de son tronc : les troncs s'ouvrent jusque dans les feuilles
                    dep, r0 = tige[0](tige[1][-1] - 14), float(np.interp(tige[1][-1] - 14, tige[1], tige[2])) * 0.97
                    t = (fo - dep) / np.linalg.norm(fo - dep)
                    for ouvert in (1.35, 1.0, 0.7, 0.4, 0.1, -0.2):          # le plus ouvert qui reste dans la couronne et à portée des cases
                        fin = fo + t * (ouvert, 0, ouvert) * (C.c[1] - fo[1]) + (0, C.c[1] - fo[1], 0)
                        dans = np.linalg.norm((fin - C.c) / C.a * (1, 0, 1)) < 0.52
                        tire = t * np.linalg.norm(fin - dep) * 0.55
                        if dans and (not m.cibles or all(_tient([q - r0, q + r0, s - r0, s + r0], m.cibles, 17.6) for q, s in zip(*(lambda l: (l, l[1:]))(courbe(dep, fin, tire, max(2, int(np.linalg.norm(fin - dep) / 30))))))):
                            break
                pts = courbe(dep, fin, tire, max(2, int(np.linalg.norm(fin - dep) / 30)))
                for q in pts[1:-1]:
                    q += r.normal(0, 1.0 + tordu * 5.5, 3)
                tube(m, P, eco2, *decouper(pts, np.linspace(r0, max(0.7, r0 * 0.28), len(pts))), 6 if k == 0 and r0 > 3.2 else 4 if r0 > 3.2 else 3, tour=1.0, v0=r.uniform(0, 60), clair=0.96)
        for _ in range(forme.get("libres", 0)):                          # branches de travers, sans feuilles, qui dépassent un peu
            fo, rf, tige = haut[int(r.integers(len(haut)))]
            a = r.uniform(0, 2 * math.pi)
            branche_libre(m, P, eco2, tige[0](tige[1][-1] * r.uniform(0.45, 0.95)), (math.sin(a), r.uniform(-0.1, 0.5), math.cos(a)), r.uniform(1.6, 2.6) * 16, rf * r.uniform(0.28, 0.42), r, tordu=0.45)
    n0 = len(m.f)
    if nouveau:
        Y.couronne(m, P, forme, g, niveau, C, cen)
    elif boules:
        for q in cen if Y.STYLE["feuillu"] else ():                     # petits arbres : quatre bouquets par boule
            k = R / 16 * r.uniform(0.92, 1.05) * (1.0 if forme.get("boules") else forme.get("boule_loin", 1.0))
            SB.ecailles(m, P, r, 4 if niveau == 0 else 2, SB.bouquets(forme["images"]), k * (0.86 if niveau == 0 else 1.10), (q - 8) / 16 + (0, 0.5, 0), (k * 0.62, k * 0.62 * apl, k * 0.62), 1.75, r.uniform(0.94, 1.05), sol=False)
        for q in () if Y.STYLE["feuillu"] else cen:
            boule(m, P, forme["images"], q, R * r.uniform(0.92, 1.05) * (1.0 if forme.get("boules") else forme.get("boule_loin", 1.0)), r, 3 if niveau == 0 else 2, niveau == 0, r.uniform(0.94, 1.05), apl, 17.6 if niveau == 0 else 46.0)
    else:
        coeur(m, P, forme["plein"], C, np.random.default_rng(g + 2), kc + (0.01 if niveau else 0.0), 35.0 if niveau == 0 else 80.0, forme.get("teinte_coeur", 0.74) if niveau == 0 else max(0.86, forme.get("teinte_coeur", 0)),
              C.c[1] + C.a[1] * forme["plancher"] if "plancher" in forme else None)
        if forme.get("frange") and niveau == 0:
            frange(m, P, forme["images"], C, np.random.default_rng(g + 3), forme["frange"], kc * 0.86)
            if forme.get("frange2"):                                    # couronne haute : une seconde, à mi-hauteur, qui se relève
                frange(m, P, forme["images"], C, np.random.default_rng(g + 4), forme["frange2"], kc * 0.86, chute=-7.0, y=0.42)
        for i, q in enumerate(cen if niveau == 0 else cen[:nombre_touffes(forme, Rb * LOIN["R"], LOIN["part"])]):
            e, u = C.ecart(q * 0.92 + C.c * 0.08 if niveau else q, kc / 1.08)
            if niveau == 0:
                d = np.asarray(dehors[i], float)                         # deux pixels vers le cœur, qui s'arrête un peu plus tôt que ses pans : pas de jour entre les deux
                touffe(m, P, forme["images"], q - 2.0 * d / np.linalg.norm(d), R * r.uniform(0.90, 1.05), r, d, i % 5 < 4, r.uniform(0.95, 1.06), apl, fond=min(max(0.22, (e - 2.0) / R + 0.12), 0.60), vers=u)
            else:                                                       # de loin : trois fois moins de touffes, plus grandes, portées par les mêmes cases
                touffe(m, P, forme["images"], q * 0.92 + C.c * 0.08 - u * max(0.0, e - LOIN["ecart"] * R * LOIN["R"]), R * LOIN["R"], r, dehors[i], True, r.uniform(0.95, 1.04), apl, reste=50.0, haut=0.62, fond=LOIN["fond"], carte=LOIN["carte"], vers=u)      # la carte à plat cache la croix des deux autres, vues de face
    if niveau:
        for fo, rf, tige in haut:                                       # le tronc va jusqu'au cœur ; plusieurs troncs : chacun dans son axe, ils ne se rejoignent pas
            h, t = max(fo[1] + 8, C.c[1] - 0.45 * kc * C.a[1]), fo - tige[0](tige[1][-1] - 14)
            bout = C.c * (1, 0, 1) + (0, h, 0) if len(haut) == 1 else fo + t / t[1] * (h - fo[1])
            tube(m, P, eco2, [fo - (0, 3, 0), bout], [rf if len(haut) == 1 else rf * 0.86, rf * 0.7], 4, tour=1.0)      # parti d'un peu plus bas : pas de jour au raccord
    for f, k in zip(m.f[n0:], m.genre[n0:]):
        if k > 0:
            f.vc = f.vc * C.ombre(f.p, forme.get("relief", 0.45 if boules else 1.0))[:, None]
    if forme.get("rideaux"):
        _rideaux(m, P, forme, r, niveau)
    if forme.get("trou") and niveau == 0:                                # creux sombre dans le tronc
        x, y, L, H = P.lieux["trou"]
        axe, ys, rs = tiges[0]
        a, y0, y1 = forme["trou"], 8.0, 27.0
        k = float(np.interp(16, ys, rs)) * 1.05
        d, e = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
        c0, c1, l = axe(y0) + d * k * 1.05, axe(y1) + d * k, k * 0.55
        m.bois([c1 - e * l, c0 - e * l, c0 + e * l, c1 + e * l], [(x, y), (x, y + H), (x + L, y + H), (x + L, y)], [[0.8] * 3] * 4)
    return m


def _rideaux(m, P, forme, r, niveau):
    """Saule : rameaux qui pendent tout autour, du bord de la couronne presque jusqu'au sol."""
    x, y, L, H = P.lieux["saule_rideau"]
    c, a, n = forme["centre"], forme["axes"], forme["rideaux"] if niveau == 0 else forme["rideaux"] // 3
    dep, n1 = r.uniform(0, 6), int(math.ceil(n * 0.62))
    for i in range(n):
        w = dep + (2 * math.pi * i / n1 if i < n1 else 2 * math.pi * (i - n1 + 0.5) / (n - n1))
        k = 0.90 if i < n1 else 0.60                                      # deux rangs
        d, e = np.array([math.sin(w), 0, math.cos(w)]), np.array([math.cos(w), 0, -math.sin(w)])
        haut = c[1] * 16 + (4 if i < n1 else 16) + r.uniform(-7, 7)
        bas = max(6.0, haut - H / PPB * 16) + r.uniform(0, 9)
        l, w2 = L / PPB * 8 * r.uniform(1.0, 1.15), r.uniform(-0.45, 0.45)
        e = e * math.cos(w2) + d * math.sin(w2)
        o = np.array([8 + c[0] * 16, 0, 8 + c[2] * 16]) + d * a[0] * 16 * k
        p = [o - d * 9 + (0, haut, 0), o + d * 1 + (0, (haut + bas) / 2, 0), o + d * 2.5 + (0, bas, 0)]
        u, debut = (x, x + L) if r.random() < 0.5 else (x + L, x), len(m.f)
        for j in range(2):
            v0, v1 = j * 0.5, j * 0.5 + 0.5
            m.feuille([p[j] - e * l, p[j + 1] - e * l, p[j + 1] + e * l, p[j] + e * l], [(u[0], y + H * v0), (u[0], y + H * v1), (u[1], y + H * v1), (u[1], y + H * v0)], envers=0.92, opaque=0.45)
        for f in m.f[debut:]:
            f.touffe, f.vers = m.touffes, d
        m.touffes += 1


def _neuf():
    """Nouveau feuillage des feuillus (26/12) ; faux : celui du 24/12, pour comparer."""
    return Y.STYLE["feuillu"]


def colonne(P, forme, g, niveau=0):
    """Cyprès : une flamme de feuillage serré, opaque, dont les arêtes portent des bandes découpées. h, r ; nu : tronc visible au pied ; rt."""
    r = np.random.default_rng(g)
    m = Morceau()
    H, R, y0, rt = forme["h"] * 16.0, forme["r"] * 16.0, forme["nu"] * 16.0, forme["rt"]
    axe = ligne(forme.get("axe") or [(0, 0, 0), (forme["h"], *r.uniform(-0.12, 0.12, 2))])
    ys = anneaux_tronc(H * 0.7)
    rs = [rt * (1.7 if y < 0 else 1.12 if y == 4 else 1 - 0.7 * y / H) for y in ys]
    m.tronc, m.dur = cases_tronc([(axe, ys, rs)], H * 0.7)
    m.rayon, m.pied = rt, dict(axe=axe, ys=ys, rs=rs, eco=forme["ecorce"], lobes=4, bosses=0.04)
    tube(m, P, forme["ecorce"], [axe(y) for y in (SOL, 4, y0 + 14)], [rt * 1.7, rt * 1.12, rt], 6 if niveau == 0 else 4, lobes=4 if niveau == 0 else 0, alea=np.random.default_rng(g + 5))
    n, nz = (6, max(4, int(math.ceil((H - y0) / 33)))) if niveau == 0 else (5, max(3, int(math.ceil((H - y0) / 70))))
    profil = lambda u: R * min(1.0, (u / 0.13 + 0.10) ** 0.62) * (1 - max(0.0, (u - 0.32) / 0.68) ** 1.75) ** 0.85  # noqa: E731
    dep, k = r.uniform(0, 6), r.uniform(0.90, 1.08, (nz + 1, n))
    an = []
    for i in range(nz + 1):
        u = i / nz
        y = y0 + (H - y0) * u
        an.append([axe(y) + np.array([math.sin(w), 0, math.cos(w)]) * max(0.4, profil(u) * k[i, j]) * 0.90 for j, w in enumerate(dep + 2 * math.pi * np.arange(n) / n)])
    x, y, L, Hi = P.lieux["cypres_plein"]
    X, Y, A, B = P.lieux["cypres0"]
    n0 = len(m.f)
    for i in range(nz):
        for j in range(n):
            q = [an[i + 1][j], an[i][j], an[i][(j + 1) % n], an[i + 1][(j + 1) % n]]
            m.feuille(q, [(x, y), (x, y + Hi), (x + L, y + Hi), (x + L, y)], r.uniform(0.80, 0.90) * (1.06 if _neuf() else 1.0), opaque=0.97, deux=False)
    for i in range(nz) if _neuf() else ():                    # plumets dressés, en quinconce, qui s'écartent un peu du cœur
        for j in range(n if niveau == 0 else 3):
            u, w = min(0.97, (i + 0.25 + 0.5 * ((j * 0.618) % 1.0)) / nz), dep + 2 * math.pi * (j + 0.5 * (i % 2)) / (n if niveau == 0 else 3) + r.uniform(-0.25, 0.25)
            d, c = np.array([math.sin(w), 0, math.cos(w)]), np.array([math.cos(w), 0, -math.sin(w)])
            Xp, Yp, Ap, Bp = P.lieux["cypres_b"]
            h, l = min(46.0 if niveau == 0 else 90.0, (H - y0) / nz * 1.75), (0.50 + 0.55 * profil(u) / R) * R * (0.80 if niveau == 0 else 1.10)
            o = axe(y0 + (H - y0) * u - h * 0.42) + d * profil(max(0.03, u - 0.06)) * r.uniform(0.72, 0.90)
            o[1] = max(o[1], y0 * 0.6)
            s = axe(o[1] + h) + d * (profil(min(1.0, u + 0.05)) * r.uniform(0.96, 1.14) + 1.5)
            e = 1 if r.random() < 0.5 else -1
            m.feuille([s - c * l * 0.86, o - c * l, o + c * l, s + c * l * 0.86], [(Xp + Ap * (e < 0), Yp), (Xp + Ap * (e < 0), Yp + Bp), (Xp + Ap * (e > 0), Yp + Bp), (Xp + Ap * (e > 0), Yp)], np.array([[1.08], [0.78], [0.78], [1.08]]) * r.uniform(0.92, 1.06) * np.ones((4, 3)), envers=0.95, opaque=0.4)
    for i in () if _neuf() else range(nz):                   # bandes découpées le long des arêtes
        for j in range(n):
            if niveau and (i + j) % 2:
                continue
            w = dep + 2 * math.pi * j / n + r.uniform(-0.25, 0.25)
            d, l = np.array([math.sin(w), 0, math.cos(w)]), r.uniform(8.0, 10.5) * (0.55 + 0.45 * profil(min(1, (i + 0.5) / nz)) / R)
            a, b = an[i][j] - d * 3 - (0, 2, 0), an[i + 1][j] - d * 3 + (0, 3.0, 0)
            if b[1] - a[1] > 34 and niveau == 0:
                b[1] = a[1] + 34
            m.feuille([b, a, a + d * (l + 3), b + d * (l * 0.8 + 3) + (0, 1.0, 0)], [(X, Y), (X, Y + B), (X + A, Y + B), (X + A, Y)], r.uniform(0.95, 1.08), envers=0.95, opaque=0.35)
    fl = 13.0                                                           # pointe
    o = axe(H - fl)
    for a in (dep, dep + math.pi / 2):
        d, up = np.array([math.cos(a), 0, math.sin(a)]) * 4.0, np.array([0, fl + 5, 0])
        m.feuille([o - d * 0.3 + up, o - d, o + d, o + d * 0.3 + up], [(X + A * 0.2, Y), (X, Y + B * 0.45), (X + A, Y + B * 0.45), (X + A * 0.8, Y)], 1.0, envers=1.0, opaque=0.4)
    return m


def _stipe(m, Q, axe, H, niveau, r1=1.0):
    """Tronc de palmier : cônes d'écailles emboîtés, un par bloc ; bourrelet de racines au pied, moignons de palmes sous la couronne."""
    def anneau(cle, y0, y1, a, b, v0, v1, ombre, cotes=8, decal=0):
        x, y, L, h = Q.lieux[cle]
        c0, c1, pan = axe(y0), axe(y1), L / cotes
        for i in range(cotes):
            w = [2 * math.pi * k / cotes for k in (i, i + 1)]
            d = [np.array([math.sin(k), 0, math.cos(k)]) for k in w]
            k = (i + decal) % cotes
            p = [c1 + d[0] * b, c0 + d[0] * a, c0 + d[1] * a, c1 + d[1] * b]
            uv = [(x + k * pan, y + v1), (x + k * pan, y + v0), (x + (k + 1) * pan, y + v0), (x + (k + 1) * pan, y + v1)]
            m.bois(p, uv, [[1.22 * _rond(w[0]) * ombre[1]] * 3, [1.22 * _rond(w[0]) * ombre[0]] * 3, [1.22 * _rond(w[1]) * ombre[0]] * 3, [1.22 * _rond(w[1]) * ombre[1]] * 3])
    if niveau:                                                          # de loin : un simple tube
        z = np.linspace(-2, H, max(2, int(math.ceil(H / 90))) + 1)
        for y0, y1 in zip(z, z[1:]):
            anneau("ecorce_haute", y0, y1, 3.9 * r1, 3.7 * r1, 70, 9, (0.95, 1.0), cotes=4)      # sans la rangée de pointes, ajourée
        anneau("moignons", H - 6.0, H + 7.0, 3.7 * r1, 4.7 * r1, 44, 4, (0.58, 0.80), cotes=4)      # le départ des palmes : sans lui, la couronne flotte au-dessus du tronc
        return
    anneau("racines", -2.0, 4.6, 6.3 * r1, 4.35 * r1, 24, 1, (0.74, 0.95))
    n = max(1, int(round((H - 13) / 16)))
    ys = np.linspace(3.4, H - 9.5, n + 1)
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        k = r1 * (1.0 - 0.10 * i / max(n - 1, 1))
        anneau("ecorce_haute", y0 - 1.0, y1 + 1.5, 3.1 * k, 4.15 * k, 70, 0, (0.82, 1.0), decal=3 * i)
    anneau("moignons", H - 11.5, H - 2.0, 3.2 * r1, 5.0 * r1, 44, 4, (0.70, 0.92), decal=1)
    anneau("moignons", H - 5.5, H + 4.5, 3.6 * r1, 5.9 * r1, 44, 0, (0.60, 0.88), decal=4)


def palmier(P, forme, g, niveau=0):
    """h : hauteur du tronc ; axe ; couronne : modèle de couronne (0 grande avec dattes, 1 ronde, 2 clairsemée) ; palmes, taille : nombre et longueur ; tiges : deuxième tronc.
    Images : la planche des palmiers."""
    import palmiers as PA
    Q, m = PLANCHES["palmier"](), Morceau()
    r = np.random.default_rng(g)
    tiges = []
    for i, l in enumerate([forme.get("axe") or [(0, 0, 0), (forme["h"], *r.uniform(-0.15, 0.15, 2))]] + forme.get("tiges", [])):
        axe, H, k = ligne(l), l[-1][0] * 16.0, 1.0 if i == 0 else 0.92
        _stipe(m, Q, axe, H, niveau, k * forme.get("gros", 1.0))
        tiges.append((axe, [0, H], [3.8 * k, 3.6 * k]))
        ech = forme.get("taille", 1.0) * (1.0 if i == 0 else 0.88)
        mod = (forme["couronne"] + i) % 3
        # de loin, presque toute la couronne, dessous compris (on les voit d'en bas) : il n'y a que 171 palmiers sur l'île, et la moitié des palmes disparaissait à 32 blocs
        f, b = PA.couronne(Q, mod, forme.get("palmes", 16) if niveau == 0 else 14 if not forme.get("tiges") else 10, 3 if niveau == 0 else 2, ech)
        d, w = axe(H) - np.array([8.0, 0.0, 8.0]), r.uniform(0, 360)
        for q in tourner(f, angle=w) + tourner(b, angle=w):
            q.p = q.p + d
            m.f.append(q)
            m.genre.append(2.0)                                         # lumière déjà cuite par palmiers.eclairer
            m.op.append(0.45)
    m.tronc, m.dur = cases_tronc(tiges, max(t[1][-1] for t in tiges))
    axe, H = tiges[0][0], tiges[0][1][-1]
    m.rayon, m.pied, m.planche = 3.8, dict(axe=axe, ys=[-4, 4, 8, H], rs=[6.0, 4.4, 4.0, 3.6], eco="ecorce_haute", lobes=0, bosses=0.03, v0=10.0), Q
    return m


# ------------------------------------------------------------------------------------------------ arbres morts, buissons
def _ramure(m, P, eco, axe, ys, rs, F, H, forme, r, nb, dep, cime=True, trace=None):
    """Branches nues d'une tige : elles partent en spirale, se divisent, certaines sont cassées court. cime : la dernière prolonge la tige.
    trace : reçoit la ligne de chaque grosse branche (points, rayon du départ, part du rayon au bout), pour la version de loin."""
    for i in range(nb):
        k, fin = i / max(nb - 1, 1), i == nb - 1 and cime
        y = F if fin else F * (forme.get("bas", 0.42) + (0.97 - forme.get("bas", 0.42)) * k)
        a = dep + i * 2.4 + r.uniform(-0.3, 0.3)
        court = not fin and r.random() < forme.get("casses", 0.25)
        L = (H - F) * r.uniform(0.85, 1.15) * (1.15 - 0.35 * k) * (0.30 if court else 1.0)
        r0 = float(np.interp(y, ys, rs)) * (1.03 if fin else 0.55)
        v = (math.sin(a), r.uniform(0.30, 0.85) * forme.get("leve", 1.0) + (1.5 if fin else 0), math.cos(a))
        dep_ = axe(y - 0.9 * r0 * fin)                                   # la cime part dans le tronc : pas de jour à la jointure
        pts = branche_libre(m, P, eco, dep_, v, L, r0, r, n=2, cotes=5 if r0 > 2.6 else 4, tordu=forme.get("tordu", 0.32), r1=0.55 if court else 0.22, monte=0.14)
        if trace is not None:
            trace.append((pts, r0, 0.55 if court else 0.22))
        if court:
            continue
        for _ in range(forme.get("rameaux", 2)):
            b = a + r.choice([-1, 1]) * r.uniform(0.5, 1.2)
            branche_libre(m, P, eco, pts[int(r.integers(1, len(pts)))], (math.sin(b), r.uniform(0.2, 1.0), math.cos(b)), min(56, L * r.uniform(0.32, 0.55)), max(0.7, r0 * 0.40), r, n=2, cotes=3,
                          tordu=0.35, r1=0.3)


def _branche_loin(m, P, eco, pts, r0, r1):
    """Une grosse branche vue de loin : la même ligne que de près, à trois côtés."""
    tube(m, P, eco, *decouper(pts, np.linspace(r0, max(0.45, r0 * r1), len(pts))), 3, tour=1.0 if r0 > 2 else 0.5, clair=0.96)


def mort(P, forme, g, niveau=0, trace=None):
    """Sans feuilles. h, rt ; fourche : part de la hauteur où la tige finit ; axe, tiges (tronc fourchu), rt2 ; branches, rameaux, casses (part des branches cassées court), tordu, bas,
    leve ; ecorce, coupe ; rompu : hauteur des éclats du tronc cassé net ; chute : (longueur, distance au sol du bout) du haut du tronc, cassé et retombé vers « facing »."""
    r = np.random.default_rng(g)
    m = Morceau()
    if niveau:                                                          # de loin, les mêmes grosses branches que de près : l'arbre ne change pas de forme à 32 ni à 72 blocs
        trace = dict(tiges=[], chute=[])
        mort(P, forme, g, 0, trace)
    H, rt, eco = forme["h"] * 16.0, forme["rt"], forme["ecorce"]
    F = H * forme.get("fourche", 0.62)
    axes_ = [forme.get("axe") or [(0, 0, 0), (F / 32, *r.uniform(-0.2, 0.2, 2)), (F / 16, *r.uniform(-0.45, 0.45, 2))]] + forme.get("tiges", [])
    dep, tiges = r.uniform(0, 6), []
    for i, l in enumerate(axes_):
        axe, Fi, ri = ligne(l), l[-1][0] * 16.0, rt * (1.0 if i == 0 else forme.get("rt2", 0.8))
        ys = [y for y in anneaux_tronc(Fi) if y >= l[0][0] * 16 or i == 0]
        ys = ys if ys[0] <= l[0][0] * 16 or i == 0 else [l[0][0] * 16] + ys
        rs = [ri * (1.80 if y < 0 else 1.16 if y == 4 else 1 - forme.get("fin", 0.42) * y / Fi) for y in ys]
        z = list(range(len(ys))) if niveau == 0 else sorted({0, 1, len(ys) - 1} | set(range(1, len(ys), 2)))
        opt = dict(lobes=forme.get("lobes", 4) if i == 0 else 0, bosses=forme.get("bosses", 0.07))
        an = tube(m, P, eco, [axe(ys[k]) for k in z], [rs[k] for k in z], (8 if ri > 6 else 7) if niveau == 0 else 4, tour=2.0 if ri > 6 else 1.0, alea=np.random.default_rng(g + 5 + i), **(opt if niveau == 0 else {}))
        tiges.append((axe, ys, rs))
        if i == 0:
            m.rayon, m.pied = rt, dict(axe=axe, ys=ys, rs=rs, eco=eco, **opt)
        vers, casse = axe(Fi) - axe(Fi - 8), forme.get("rompu") and (i == 0 or forme.get("chute") is None)
        if casse:
            rompu(m, P, eco, forme["coupe"], an[-1], vers, r, haut=forme["rompu"], cote=(0, 0, 1.0) if forme.get("chute") else None)
        if niveau:                                                      # de loin, le tronc va tout droit d'un anneau gardé au suivant : ses branches partent de là, pas de la courbe d'à côté
            Y, X = [ys[k] for k in z], np.array([axe(ys[k]) for k in z])
            for pts, r0, r1 in trace["tiges"][i]:
                _branche_loin(m, P, eco, [pts[0] + np.array([np.interp(pts[0][1], Y, X[:, a]) for a in range(3)]) - axe(pts[0][1])] + pts[1:], r0, r1)
            continue
        l = []
        _ramure(m, P, eco, axe, ys, rs, Fi, H, forme, r, int(round(forme["branches"] / len(axes_))), dep + 1.3 * i, cime=not casse, trace=l)
        if trace is not None:
            trace["tiges"].append(l)
    m.tronc, m.dur = cases_tronc(tiges, max(t[1][-1] for t in tiges))
    if forme.get("chute"):                                              # le haut du tronc, retombé devant : encore accroché par quelques fibres
        L, bout = forme["chute"][0] * 16, forme["chute"][1] * 16
        axe, ys, rs = tiges[0]
        p0, r0 = axe(ys[-1]) + np.array([0, 1.0, -rs[-1] * (0.4 if niveau else 0.9)]), rs[-1] * 0.92      # de loin, sans les éclats qui les relient, les deux morceaux se touchent
        cote = trace["cote"] if niveau else r.uniform(-0.10, 0.10) * L
        p1 = p0 + np.array([cote, bout - p0[1], -math.sqrt(max(L * L - (p0[1] - bout) ** 2, 1))])
        if trace is not None:
            trace["cote"] = cote
        n = max(3, int(math.ceil(L / 26)))
        pts = [p0 + (p1 - p0) * k + np.array([0, 5.0 * math.sin(math.pi * k), 0]) for k in np.linspace(0, 1, n + 1)]
        ra = np.linspace(r0, max(0.8, r0 * 0.30), n + 1)
        an = tube(m, P, eco, pts, ra, 7 if niveau == 0 else 4, tour=2.0 if rt > 6 else 1.0, bosses=0.06 if niveau == 0 else 0, alea=np.random.default_rng(g + 9), v0=20)
        if niveau == 0:
            rompu(m, P, eco, forme["coupe"], an[0][::-1], pts[0] - pts[1], r, haut=forme["rompu"] * 0.8)
        for l in trace["chute"] if niveau else ():
            _branche_loin(m, P, eco, *l)
        for i in range(0 if niveau else forme.get("branches_chute", 5)):
            k = 0.35 + 0.62 * i / max(forme.get("branches_chute", 5) - 1, 1)
            q, a = pts[0] + (p1 - p0) * k + np.array([0, 5.0 * math.sin(math.pi * k), 0]), i * 2.6 + dep
            v = np.array([math.sin(a), 0.55 + 0.5 * math.cos(a), -0.55])
            b = branche_libre(m, P, eco, q, v, r.uniform(14, 34), r0 * (0.5 - 0.25 * k), r, n=2, cotes=4, tordu=0.4, r1=0.25, monte=0.0)
            if trace is not None:
                trace["chute"].append((b, r0 * (0.5 - 0.25 * k), 0.25))
    return m


def buisson(P, forme, g, niveau=0):
    """Boules de feuilles posées au sol. masses : [(x, y, z, rayon, hauteur)] en blocs ; images ; tiges (petites, au pied), haut_tiges, vers (leur sens), ecorce."""
    r = np.random.default_rng(g)
    m = Morceau()
    for x, y, z, R, h in forme["masses"]:                                # chaque masse : des bouquets penchés, comme les grands arbres
        SB.ecailles(m, P, r, (6 if R > 0.8 else 5) if niveau == 0 else 3, SB.bouquets(forme["images"]), R * (0.88 if niveau == 0 else 1.10), (x, y, z), (R * 0.72, h * 0.72, R * 0.72), 1.75, r.uniform(0.95, 1.05),
                    sol="vers" not in forme)
    if niveau == 0:
        for i in range(forme.get("tiges", 0)):
            a = 2.4 * i + r.uniform(0, 0.8)
            v = np.array([math.sin(a) * 0.6, 1.0, math.cos(a) * 0.6]) if "vers" not in forme else np.array(forme["vers"], float) + (math.sin(a) * 0.4, 0, math.cos(a) * 0.3)
            branche_libre(m, P, forme.get("ecorce", "ecorce_tilleul"), (8 + 2 * math.sin(a), -2, 8 + 2 * math.cos(a)), v, 18 * forme.get("haut_tiges", 1.0) + 2, 1.1, r, n=1, cotes=3, tordu=0.2)
    m.tronc, m.dur, m.rayon, m.pied = [(0, 0, 0)], {}, 0.0, None
    return m


# ------------------------------------------------------------------------------------------------ images
VERT = {
    "epicea": dict(clair=(0.45, 0.60, 0.34), moyen=(0.26, 0.42, 0.26), sombre=(0.115, 0.225, 0.16)),
    "pin": dict(clair=(0.58, 0.70, 0.40), moyen=(0.37, 0.52, 0.31), sombre=(0.18, 0.30, 0.19)),
    "chene": dict(clair=(0.63, 0.73, 0.31), moyen=(0.41, 0.545, 0.21), sombre=(0.195, 0.305, 0.11)),
    "bouleau": dict(clair=(0.76, 0.83, 0.38), moyen=(0.54, 0.66, 0.27), sombre=(0.28, 0.39, 0.15)),
    "hetre": dict(clair=(0.58, 0.72, 0.30), moyen=(0.35, 0.51, 0.19), sombre=(0.155, 0.285, 0.11)),
    "saule": dict(clair=(0.72, 0.77, 0.40), moyen=(0.51, 0.60, 0.29), sombre=(0.27, 0.36, 0.17)),
    "tilleul": dict(clair=(0.68, 0.78, 0.36), moyen=(0.45, 0.60, 0.25), sombre=(0.215, 0.335, 0.135)),
    "platane": dict(clair=(0.66, 0.73, 0.38), moyen=(0.45, 0.555, 0.27), sombre=(0.22, 0.315, 0.145)),
    "marronnier": dict(clair=(0.50, 0.66, 0.27), moyen=(0.29, 0.455, 0.17), sombre=(0.125, 0.245, 0.095)),
    "pommier": dict(clair=(0.62, 0.72, 0.37), moyen=(0.42, 0.545, 0.26), sombre=(0.205, 0.31, 0.145)),
    "cypres": dict(clair=(0.44, 0.57, 0.31), moyen=(0.25, 0.385, 0.21), sombre=(0.105, 0.20, 0.12)),
    "buisson": dict(clair=(0.56, 0.68, 0.30), moyen=(0.35, 0.49, 0.20), sombre=(0.16, 0.275, 0.11)),
}


DEMI = 68                                                                # hauteur des demi-images des cartes dressées (T.bouquet)


def planche():
    P = Planche("arbres", 1024, 1536)
    P.motif = {}
    if Y.STYLE["feuillu"]:                                               # images que le nouveau style n'emploie plus
        sans, poser = {k + s for k in ("chene", "bouleau", "saule", "pin", "tilleul", "platane", "marronnier") for s in ("_demi", "_plein")} | {"tilleul0", "platane0", "marronnier0", "pommier_plein", "pommier_demi", "buisson_plein", "bouleau0", "chene0", "saule0", "pin0", "pommier0", "buisson0", "neige_buisson", "neige0", "neige1", "neige2", "epicea0", "epicea1", "epicea2"}, P.poser
        P.poser = lambda cle, *a, **k: None if cle in sans else poser(cle, *a, **k)

    def ec(cle, L, H, *a, **k):
        t = T.ecorce(L, H, *a, **k) if a else k["image"]
        P.poser(cle, np.concatenate([np.concatenate([t, t[:, :L // 2]], 1)] + [np.concatenate([t, t[:, :L // 2]], 1)[:64]], 0))
        P.motif[cle] = (L, H)
    ec("ecorce_epicea", 48, 96, 7, (0.40, 0.335, 0.285), (0.175, 0.14, 0.115), (0.57, 0.50, 0.44), cretes=6, long=16, ecailles=0.55)
    ec("ecorce_chene", 64, 96, 6, (0.43, 0.35, 0.275), (0.155, 0.12, 0.092), (0.61, 0.53, 0.44), cretes=9, long=24, mousse=0.25)
    ec("ecorce_hetre", 64, 96, 8, (0.545, 0.53, 0.49), (0.36, 0.345, 0.32), (0.68, 0.67, 0.63), cretes=3, long=40, ecailles=0.75, mousse=0.18)
    pb, ph = ((64, 96, 9, (0.46, 0.365, 0.29), (0.175, 0.13, 0.10), (0.65, 0.54, 0.44)), dict(cretes=6, long=26, ecailles=0.35)), ((64, 96, 10, (0.70, 0.45, 0.28), (0.43, 0.245, 0.15), (0.86, 0.62, 0.42)), dict(cretes=5, long=14, ecailles=0.8))
    ec("ecorce_pin", *pb[0], **pb[1])
    ec("ecorce_pin_haut", *ph[0], **ph[1])
    ec("ecorce_pin_mi", 64, 64, image=T.fondu(T.ecorce(*pb[0], **pb[1]), T.ecorce(*ph[0], **ph[1]), 64))
    ec("ecorce_tilleul", 64, 96, 16, (0.455, 0.42, 0.365), (0.22, 0.195, 0.165), (0.62, 0.59, 0.53), cretes=8, long=34, mousse=0.10)
    ec("ecorce_platane", 64, 96, image=T.ecorce_platane(64, 96, 17))
    ec("ecorce_saule", 64, 96, 12, (0.46, 0.41, 0.33), (0.19, 0.16, 0.125), (0.64, 0.585, 0.49), cretes=7, long=30, mousse=0.30)
    ec("ecorce_morte", 48, 96, 13, (0.60, 0.57, 0.52), (0.30, 0.275, 0.245), (0.78, 0.755, 0.70), cretes=7, long=44)
    ec("ecorce_blanchie", 48, 96, 15, (0.80, 0.755, 0.67), (0.50, 0.445, 0.37), (0.93, 0.90, 0.83), cretes=6, long=52)
    ec("ecorce_brulee", 48, 96, 14, (0.20, 0.18, 0.165), (0.06, 0.052, 0.048), (0.46, 0.43, 0.41), cretes=6, long=18, ecailles=0.45)
    ec("ecorce_bouleau", 48, 96, image=T.ecorce_bouleau(48, 96, 11))
    if Y.STYLE["sapin"]:
        Y.poser(P, VERT)
    else:
        P.poser("epicea0", T.branche(164, 84, 1, **VERT["epicea"]))
        P.poser("epicea1", T.branche(164, 84, 2, **VERT["epicea"]))
        P.poser("neige0", T.branche(164, 84, 4, neige=0.80, **VERT["epicea"]))
        P.poser("neige1", T.branche(164, 84, 5, neige=0.95, **VERT["epicea"]))
    for k, n in (("chene", 3), ("bouleau", 21), ("hetre", 31)):
        f = dict(chene=dict(feuille=(6.2, 8.2)), bouleau=dict(feuille=(4.4, 5.8), large=0.72, nb=330), hetre=dict(feuille=(5.6, 7.4), large=0.66, nb=300))[k]
        P.poser(k + "0", T.bouquet(112, n, **dict(dict(nb=300), **f), **VERT[k]))
        P.poser(k + "_demi", T.bouquet(112, n + 1, demi=DEMI, **dict(dict(nb=300), **f), **VERT[k]))
    for k, n, f in (("chene", 81, {}), ("bouleau", 82, dict(feuille=(4.4, 5.8), large=0.72, nb=620)), ("hetre", 83, dict(feuille=(5.6, 7.4), large=0.66, nb=460)), ("saule", 84, dict(feuille=(8.0, 11.0), large=0.30, nb=430)),
                    ("buisson", 86, dict(feuille=(4.6, 6.2), large=0.68, nb=560)), ("pin", 85, dict(feuille=(8.0, 11.0), aiguille=True, nb=260))):
        P.poser(k + "_plein", T.feuillage_plein(88, n, **f, **VERT[k]))
    for k, n, f in (("tilleul", 101, dict(feuille=(6.0, 7.6), large=0.86, nb=270)), ("platane", 103, dict(feuille=(8.6, 11.0), large=0.84, nb=165)), ("marronnier", 105, dict(feuille=(8.8, 11.6), large=0.46, nb=210)),
                    ("pommier", 107, dict(feuille=(5.2, 6.8), large=0.64, nb=290))):
        P.poser(k + "0", T.bouquet(112, n, **f, **(dict(fruits=8) if k == "pommier" else {}), **VERT[k]))
        P.poser(k + "_demi", T.bouquet(112, n + 60, demi=DEMI, **f, **(dict(fruits=8) if k == "pommier" else {}), **VERT[k]))
        P.poser(k + "_plein", T.feuillage_plein(88, n + 1, **dict(f, nb=380), **VERT[k]))
    if Y.STYLE["feuillu"]:
        Y.poser_feuillus(P, VERT)
    P.poser("cypres_plein", T.cypres(88, 88, 109, plein=True, **VERT["cypres"]))
    P.poser("cypres0", T.cypres(36, 112, 110, **VERT["cypres"]))
    P.poser("saule0", T.bouquet(112, 41, feuille=(8.0, 11.0), large=0.30, nb=330, **VERT["saule"]))
    P.poser("buisson0", T.bouquet(112, 51, feuille=(4.6, 6.2), large=0.68, nb=330, **VERT["buisson"]))
    P.poser("saule_demi", T.bouquet(112, 48, demi=DEMI, feuille=(8.0, 11.0), large=0.30, nb=330, **VERT["saule"]))
    P.poser("pin0", T.aiguilles(112, 61, **VERT["pin"]))
    P.poser("pin_demi", T.aiguilles(112, 62, demi=DEMI, **VERT["pin"]))
    P.poser("saule_rideau", T.rideau(62, 138, 42, **VERT["saule"]))
    if not Y.STYLE["sapin"]:
        P.poser("epicea2", T.branche(84, 58, 3, **VERT["epicea"]))
        P.poser("neige2", T.branche(84, 58, 6, neige=0.85, **VERT["epicea"]))
        P.poser("fleche_epicea", T.fleche(30, 62, 5, **VERT["epicea"]))
        P.poser("fleche_neige", T.fleche(30, 62, 5, neige=0.8, **VERT["epicea"]))
    P.poser("trou", T.trou(26, 44, 7))
    P.poser("terre_racines", T.terre_racines(96, 91))
    ro = T.roche(96, 121)                                               # rochers : la même roche, nue, moussue, enneigée ; grès
    for cle, im in (("roche", ro), ("roche_mousse", T.couverte(ro, 122, (0.47, 0.57, 0.22), (0.31, 0.41, 0.14), (0.16, 0.23, 0.08), 0.72)),
                    ("roche_neige", T.couverte(ro, 123, (0.97, 0.98, 1.0), (0.90, 0.93, 0.98), (0.78, 0.83, 0.92), 0.98, 5.0))):
        P.poser(cle, im)
        P.motif[cle] = (96, 96)
    ec("gres", 96, 96, image=T.gres(96, 96, 124))
    P.poser("gres_dessus", T.couverte(T.gres(96, 96, 125), 126, (0.94, 0.85, 0.66), (0.88, 0.77, 0.57), (0.77, 0.64, 0.46), 0.9, 1.6))
    P.motif["gres_dessus"] = (96, 96)
    P.poser("mousse", T.mousse(40, 64, 127))
    P.poser("massette", T.roseaux(72, 112, 128, massettes=7))
    P.poser("roseau", T.roseaux(72, 112, 129, tiges=30))
    P.poser("neige_buisson", T.bouquet(112, 130, feuille=(4.6, 6.2), large=0.68, nb=300, neige=0.62, clair=(0.50, 0.55, 0.30), moyen=(0.33, 0.40, 0.21), sombre=(0.17, 0.22, 0.12)))
    for i, (c, f) in enumerate((((0.80, 0.63, 0.42), (0.60, 0.43, 0.26)), ((0.72, 0.52, 0.32), (0.50, 0.33, 0.19)), ((0.88, 0.77, 0.58), (0.70, 0.55, 0.37)), ((0.30, 0.27, 0.25), (0.13, 0.12, 0.11)))):
        P.poser("coupe%d" % i, T.coupe(48, 70 + i, c, f))
    SB.poser(P)
    P.ranger()
    P.__dict__.pop("poser", None)
    return P


# ------------------------------------------------------------------------------------------------ fiches (l'ordre des formes est figé)
def _f(base, **k):
    return dict(base, **k)


_CH = dict(elague=0.10, frange=9, branches=5,  images=("chene0",), plein="chene_plein", ecorce="ecorce_chene", R=1.36)
_BO = dict(elague=0.04, boule_loin=0.86, frange=7, frange2=7, teinte_coeur=0.92, coeur=0.60, branches=4,  images=("bouleau0",), plein="bouleau_plein", ecorce="ecorce_bouleau", R=1.26, lobes=3, bosses=0.02, fin=0.62, aplati=0.92)
_HE = dict(elague=0.10, frange=9, branches=6,  images=("hetre0",), plein="hetre_plein", ecorce="ecorce_hetre", R=1.38, bosses=0.03)
_PI = dict(elague=0.10, frange=8, branches=5,  images=("pin0",), plein="pin_plein", ecorce="ecorce_pin", ecorce_haut="ecorce_pin_haut", R=1.34, aplati=0.66, fin=0.60, lobes=3)
_SA = dict(elague=0.10, plancher=-0.42, frange=9, branches=5,  images=("saule0",), plein="saule_plein", ecorce="ecorce_saule", R=1.32, bosses=0.09)
_TI = dict(elague=0.10, frange=8, branches=5, images=("tilleul0",), plein="tilleul_plein", ecorce="ecorce_tilleul", R=1.30, lobes=5, lobes_feuilles=8, creux=0.22)
_PL = dict(elague=0.10, frange=8, branches=6, images=("platane0",), plein="platane_plein", ecorce="ecorce_platane", R=1.38, bosses=0.05, lobes_feuilles=9, creux=0.32)
_MA = dict(elague=0.10, frange=8, branches=5, images=("marronnier0",), plein="marronnier_plein", ecorce="ecorce_tilleul", R=1.38, lobes=5, lobes_feuilles=11, creux=0.18)
_PO = dict(branches=4, boules=8, images=("pommier0",), plein="pommier_plein", ecorce="ecorce_tilleul", R=1.30, tordu=0.7, bosses=0.10, lobes_feuilles=6, creux=0.26)
_CY = dict(ecorce="ecorce_saule")
_NE = dict(images=("neige0", "neige1", "neige2"), pointe="fleche_neige")
_MO, _BR = dict(ecorce="ecorce_morte", coupe="coupe1"), dict(ecorce="ecorce_brulee", coupe="coupe3", brule=True)
_BL = dict(ecorce="ecorce_blanchie", coupe="coupe2")

ESPECES = {
    "epicea": (conifere, [
        dict(h=16.0, r=3.2, nu=2.2, bois=4),
        dict(h=21.0, r=3.35, nu=2.6, serre=1.08, bois=5),
        dict(h=12.0, r=2.7, nu=2.1, serre=0.95, bois=3),
        dict(h=7.5, r=1.9, nu=0.15, serre=0.92),
        dict(h=25.5, r=3.4, nu=3.6, serre=1.16, rt=11.0, cone=0.78, lobes=5, bois=6, fleche=366.6),                                            # géant
        dict(h=23.0, r=3.3, nu=5.2, serre=1.18, rt=10.0, alea=0.22, vides=0.14, cone=0.70, bois=7, axe=[(0, 0, 0), (9, 0.35, 0.1), (17, -0.15, 0.3), (23, 0.1, 0.2)]),   # vieux géant clairsemé
        dict(h=13.5, r=2.9, nu=2.2, alea=0.26, vides=0.10, serre=0.95, rt=6.4, bosses=0.10, pente=0.24, bois=5, axe=[(0, 0, 0), (3, 0.55, 0.1), (7, 0.25, 0.4), (13.5, 0.85, 0.15)]),    # tordu
    ]),
    "chene": (feuillu, [
        _f(_CH, fourche=4.7, rt=8.6, centre=(0, 9.3, 0), axes=(4.5, 3.5, 4.5), branches=6),                                     # grand étalé
        _f(_CH, fourche=4.4, rt=7.0, centre=(0, 8.2, 0), axes=(3.7, 3.2, 3.7)),
        _f(_CH, fourche=2.7, rt=3.7, centre=(0, 5.3, 0), axes=(2.1, 2.0, 2.1), branches=3, R=1.26),        # jeune
        _f(_CH, fourche=4.1, rt=8.2, centre=(1.4, 7.9, 0.5), axes=(3.9, 2.9, 3.5), branches=6, bosses=0.09, axe=[(0, 0, 0), (2, 0.35, 0.1), (4.1, 1.05, 0.4)]),     # vieux penché
        _f(_CH, fourche=5.2, rt=13.0, fin=0.80, lobes=5, bosses=0.10, centre=(0, 11.0, 0), axes=(5.6, 4.2, 5.6), branches=7, dense=0.92),    # énorme
        _f(_CH, fourche=3.6, rt=9.0, bosses=0.16, tordu=1.0, libres=4, trou=0.6, centre=(0.1, 7.2, 0.5), axes=(4.0, 2.7, 3.6), branches=7, dense=0.95,       # vieux tordu
           axe=[(0, 0, 0), (1.2, 0.40, 0.0), (2.4, -0.05, 0.45), (3.6, 0.2, 0.7)]),
        _f(_CH, fourche=4.6, rt=6.6, rt2=0.86, centre=(0, 8.5, 0), axes=(4.0, 3.3, 3.7), branches=6,                               # double tronc
           axe=[(0, 0, 0), (1.4, 0.40, -0.1), (4.4, 1.15, -0.3)], tiges=[[(0, 0, 0), (1.4, -0.45, 0.15), (4.9, -1.25, 0.35)]]),
    ]),
    "bouleau": (feuillu, [
        _f(_BO, fourche=6.0, rt=4.0, centre=(0, 8.6, 0), axes=(2.3, 4.0, 2.3)),
        _f(_BO, fourche=7.5, rt=4.6, centre=(0, 10.4, 0), axes=(2.5, 4.7, 2.5), branches=5, axe=[(0, 0, 0), (4, 0.25, 0.1), (7.5, 0.05, 0.3)]),
        _f(_BO, fourche=5.2, rt=3.6, rt2=0.92, centre=(0, 7.8, 0), axes=(2.9, 3.4, 2.7), branches=5,                              # cépée à trois tiges
           axe=[(0, 0, 0), (1.5, 0.35, 0.15), (5.2, 0.95, 0.45)], tiges=[[(0, 0, 0), (1.5, -0.40, 0.25), (5.6, -1.15, 0.6)], [(0, 0, 0), (1.5, 0.05, -0.45), (4.6, 0.2, -1.2)]]),
        _f(_BO, fourche=3.6, rt=2.5, centre=(0.1, 5.2, 0), axes=(1.6, 2.5, 1.6), branches=2),                                     # jeune
        _f(_BO, fourche=6.0, rt=4.0, centre=(1.5, 8.4, 0.3), axes=(2.3, 3.6, 2.2), tordu=0.5, libres=2, axe=[(0, 0, 0), (3, 0.45, 0.1), (6, 1.35, 0.3)]),   # penché
        _f(_BO, fourche=8.2, rt=4.3, centre=(0, 11.6, 0), axes=(1.9, 4.3, 1.9), branches=5, libres=3, dense=0.75),                 # élancé, clairsemé
    ]),
    "hetre": (feuillu, [
        _f(_HE, fourche=5.0, rt=8.4, centre=(0, 9.8, 0), axes=(4.3, 4.3, 4.3), lobes=5),
        _f(_HE, fourche=6.6, rt=9.2, centre=(0, 12.0, 0), axes=(4.2, 5.2, 4.2), lobes=5),
        _f(_HE, fourche=3.4, rt=5.0, centre=(0, 6.6, 0), axes=(2.8, 2.9, 2.8), branches=4),
        _f(_HE, fourche=4.8, rt=7.4, centre=(-0.4, 9.0, 0.3), axes=(4.0, 3.5, 3.7), tordu=0.6, bosses=0.07, dense=0.85, axe=[(0, 0, 0), (2.4, 0.45, -0.1), (4.8, -0.25, 0.3)]),
    ]),
    "pin": (feuillu, [
        _f(_PI, fourche=10.8, rt=6.2, centre=(0.2, 13.3, 0), axes=(3.2, 2.2, 3.2)),
        _f(_PI, fourche=13.4, rt=7.2, centre=(0, 16.4, 0.2), axes=(3.4, 2.5, 3.4), branches=6, libres=3),
        _f(_PI, fourche=7.4, rt=6.0, centre=(1.3, 9.4, 0.6), axes=(3.3, 1.8, 3.0), tordu=1.0, libres=4, bosses=0.10, axe=[(0, 0, 0), (2.4, 0.7, 0.0), (4.8, 0.35, 0.5), (7.4, 1.15, 0.45)]),  # vent
        _f(_PI, fourche=4.6, rt=3.4, centre=(0, 6.1, 0), axes=(2.0, 2.1, 2.0), branches=3, aplati=0.75),               # jeune
        _f(_PI, fourche=9.0, rt=5.4, rt2=0.85, centre=(0, 12.0, 0), axes=(3.4, 2.3, 2.9), branches=6, libres=2,                    # fourchu
           axe=[(0, 0, 0), (4.0, 0.12, 0.05), (9.0, 1.0, -0.2)], tiges=[[(4.0, 0.12, 0.05), (6.4, -0.55, 0.2), (9.6, -1.2, 0.4)]]),
    ]),
    "saule": (feuillu, [
        _f(_SA, fourche=3.4, rt=8.4, centre=(0, 7.0, 0), axes=(4.1, 2.4, 4.1), branches=6, rideaux=21, trou=2.2, dense=0.70),
        _f(_SA, fourche=2.7, rt=6.4, centre=(0.5, 5.6, 0.2), axes=(3.3, 1.9, 3.2), rideaux=17, dense=0.70, axe=[(0, 0, 0), (1.4, 0.35, 0.1), (2.7, 0.55, 0.3)]),
    ]),
    "epicea_neige": (conifere, [
        _f(_NE, h=15.0, r=3.1, nu=2.2, bois=3),
        _f(_NE, h=20.0, r=3.3, nu=2.5, serre=1.08, bois=4),
        _f(_NE, h=11.0, r=2.6, nu=2.1, serre=0.95, bois=2),
        _f(_NE, h=7.0, r=1.85, nu=0.15, serre=0.94),
        _f(_NE, h=17.5, r=2.9, nu=2.8, alea=0.22, vides=0.10, rt=7.2, bois=5),
    ]),
    "arbre_mort": (mort, [
        _f(_MO, h=12.0, rt=6.6, rt2=0.86, fourche=0.62, branches=8, rameaux=2,                                                   # 1 : fourchu, gris
           axe=[(0, 0, 0), (2.4, 0.1, 0.0), (5.0, 0.75, 0.2), (7.4, 1.15, 0.35)], tiges=[[(2.4, 0.1, 0.0), (4.6, -0.75, 0.0), (6.8, -1.3, -0.35)]]),
        _f(_MO, h=9.6, rt=7.4, fourche=0.50, branches=3, casses=0.6, rompu=20, chute=(6.6, 0.5), bosses=0.10, rameaux=1),           # 2 : cassé en deux, la tête au sol
        _f(_MO, h=10.0, rt=6.0, branches=7, bosses=0.09, axe=[(0, 0, 0), (2.6, 0.15, -0.95), (6.2, 0.35, -2.7)]),                # 3 : penché vers « facing »
        _f(_BR, h=11.5, rt=6.2, branches=7, rameaux=1, casses=0.40),                                                             # 4 : brûlé
        _f(_MO, h=3.6, rt=9.0, fourche=0.86, branches=2, casses=1.0, rompu=26, bosses=0.12, lobes=5, rameaux=0, fin=0.22),          # 5 : haute souche déchiquetée
        _f(_BL, h=7.0, rt=6.6, fourche=0.52, branches=6, tordu=0.62, bosses=0.12, casses=0.35, leve=0.8,                             # 6 : blanchi du désert, tordu
           axe=[(0, 0, 0), (1.2, 0.35, 0.05), (2.4, -0.05, 0.35), (3.64, 0.45, 0.25)]),
        _f(_BR, h=6.4, rt=6.8, fourche=0.74, branches=4, casses=0.75, rompu=18, bosses=0.10, rameaux=1),                            # 7 : brûlé, tronc rompu
        _f(_MO, h=15.0, rt=7.0, branches=8, fourche=0.70, casses=0.35),                                                          # 8 : grand, tout droit
        _f(_BR, h=14.0, rt=6.4, rt2=0.80, branches=8, rameaux=1, casses=0.40, fourche=0.62,                                        # 9 : brûlé, fourchu
           axe=[(0, 0, 0), (3.4, -0.1, 0.1), (6.4, -0.6, 0.35), (8.8, -0.85, 0.5)], tiges=[[(3.4, -0.1, 0.1), (5.6, 0.7, -0.1), (7.8, 1.15, -0.3)]]),
        _f(_BL, h=3.2, rt=5.6, fourche=0.60, branches=4, casses=0.5, tordu=0.6, rompu=12, bosses=0.12, leve=0.6, rameaux=1),         # 10 : petit, blanchi
        _f(_BR, h=2.6, rt=8.4, fourche=0.84, branches=1, casses=1.0, rompu=22, bosses=0.12, lobes=5, rameaux=0, fin=0.2),           # 11 : souche haute, brûlée
        _f(_MO, h=11.0, rt=5.6, branches=7, tordu=0.62, bosses=0.12, axe=[(0, 0, 0), (2.6, 0.6, 0.1), (5.0, 0.1, 0.55), (6.8, 0.7, 0.6)]),    # 12 : tordu
    ]),
    "tilleul": (feuillu, [
        _f(_TI, fourche=3.6, rt=5.8, centre=(0, 7.4, 0), axes=(3.2, 4.1, 3.2)),                                                 # grand, ovale
        _f(_TI, fourche=2.9, rt=4.4, centre=(0, 5.8, 0), axes=(2.5, 3.0, 2.5), branches=4),                                      # moyen
        _f(_TI, fourche=2.8, rt=5.2, centre=(0, 5.2, 0), axes=(3.0, 1.9, 3.0), creux=0.10, lobes_feuilles=12),                    # taillé en plateau
    ]),
    "platane": (feuillu, [
        _f(_PL, fourche=4.6, rt=9.4, centre=(0, 9.4, 0), axes=(4.8, 4.0, 4.8), branches=7, dense=0.95),                           # vieux, très large
        _f(_PL, fourche=4.0, rt=7.2, centre=(0, 7.9, 0), axes=(3.8, 3.3, 3.8)),
        _f(_PL, fourche=3.3, rt=8.6, centre=(0, 5.6, 0), axes=(3.0, 1.9, 3.0), bosses=0.15, tordu=0.9, branches=8, libres=2),       # taillé chaque hiver : têtes noueuses
    ]),
    "marronnier": (feuillu, [
        _f(_MA, fourche=3.3, rt=8.0, centre=(0, 7.7, 0), axes=(4.2, 4.2, 4.2), dense=0.95),
        _f(_MA, fourche=2.7, rt=5.8, centre=(0, 6.0, 0), axes=(3.2, 3.2, 3.2), branches=4),
    ]),
    "pommier": (feuillu, [
        _f(_PO, fourche=1.5, rt=3.9, centre=(0, 3.5, 0), axes=(2.3, 1.6, 2.2)),
        _f(_PO, fourche=1.4, rt=3.6, centre=(0.5, 3.0, 0.1), axes=(1.9, 1.3, 1.9), axe=[(0, 0, 0), (0.7, 0.30, 0.0), (1.4, 0.55, 0.15)]),    # penché
        _f(_PO, fourche=1.8, rt=4.4, centre=(0, 4.2, 0), axes=(2.5, 2.0, 2.5), branches=5, libres=2),                              # vieux
    ]),
    "cypres": (colonne, [
        _f(_CY, h=11.0, r=1.15, nu=0.45, rt=3.4), _f(_CY, h=14.0, r=1.30, nu=0.6, rt=4.2), _f(_CY, h=7.2, r=0.95, nu=0.35, rt=2.6),
    ]),
    "palmier": (palmier, [
        dict(h=9, couronne=0), dict(h=11, couronne=1, axe=[(0, 0, 0), (3, 0, -0.75), (7, 0, -1.25), (11, 0, -1.4)]),                    # droit ; un peu penché vers « facing »
        dict(h=8, couronne=2, axe=[(0, 0, 0), (2.5, 0.1, -0.7), (8, 0.1, -1.1)]),
        dict(h=12, couronne=1, axe=[(0, 0, 0), (3, 0, -1.35), (7, 0, -2.5), (12, 0, -3.0)]),                                         # très penché
        dict(h=7, couronne=0), dict(h=14, couronne=1, palmes=17, axe=[(0, 0, 0), (5, 0.1, -0.5), (14, -0.2, -0.8)]),
        dict(h=10, couronne=0, axe=[(0, 0, 0), (2.5, 0, -1.2), (6, 0, -2.2), (10, 0, -2.5)]),
        dict(h=13, couronne=2, axe=[(0, 0, 0), (3.5, 0.5, -0.4), (8, 0.1, -1.0), (13, 0.4, -1.5)]),
        dict(h=4, couronne=1, taille=0.86, palmes=13),                                                                              # jeune
        dict(h=10, couronne=1, palmes=10, axe=[(0, 0, 0), (3, 0.55, -0.35), (10, 1.45, -0.7)], tiges=[[(0, 0, 0), (2.5, -0.65, 0.1), (7.5, -1.75, 0.5)]]),    # deux troncs du même pied
    ]),
    "jeune_bouleau": (feuillu, [                                         # pousse dans un immeuble : sort par la fenêtre, penché vers « facing », puis remonte
        _f(_BO, fourche=4.0, rt=2.3, centre=(0.05, 4.7, -3.0), axes=(1.5, 1.35, 1.5), R=1.05, branches=2, dur1=True, boules=5, axe=[(0, 0, 0), (1.0, 0, -1.10), (2.0, 0.05, -2.15), (3.1, 0.05, -2.8), (4.0, 0.05, -3.0)]),
        _f(_BO, fourche=3.7, rt=2.0, centre=(-0.3, 4.3, -2.8), axes=(1.4, 1.25, 1.4), R=1.0, branches=2, dur1=True, boules=4, axe=[(0, 0, 0), (0.8, -0.05, -1.05), (1.7, -0.15, -2.0), (2.8, -0.3, -2.6), (3.7, -0.3, -2.8)]),
        _f(_BO, fourche=4.3, rt=2.5, centre=(0.3, 5.0, -3.2), axes=(1.3, 1.6, 1.3), R=1.05, branches=2, libres=1, dur1=True, boules=5, axe=[(0, 0, 0), (1.1, 0.1, -1.25), (2.1, 0.2, -2.35), (3.2, 0.3, -3.0), (4.3, 0.3, -3.2)]),
    ]),
    "arbuste": (buisson, [                                               # toits, balcons, gravats
        dict(masses=[(0.25, 1.95, 0, 1.0, 0.85), (-0.45, 1.35, 0.35, 0.95, 0.8), (0.35, 1.25, -0.45, 0.9, 0.75)], images=("bouleau0", "buisson0"), tiges=4, haut_tiges=1.2),
        dict(masses=[(0.35, 1.10, 0.1, 1.0, 0.8), (-0.50, 1.85, 0.0, 0.95, 0.8)], images=("hetre0", "buisson0"), tiges=3, haut_tiges=1.2),
        dict(masses=[(0, 1.75, 0, 0.9, 0.8), (0.55, 1.10, 0.25, 0.8, 0.7), (-0.45, 1.05, -0.35, 0.85, 0.7)], images=("saule0", "bouleau0"), tiges=4, haut_tiges=1.0),
    ]),
    "arbuste_penche": (buisson, [                                        # au bord du vide : déborde vers « facing » et retombe sous son pied
        dict(masses=[(0, 0.75, -0.45, 0.95, 0.75), (0.15, 0.25, -1.45, 0.9, 0.8), (0.0, -0.55, -1.95, 0.75, 0.8)], images=("buisson0", "bouleau0"), tiges=2, vers=(0, 0.8, -1.0)),
        dict(masses=[(0, 0.60, -0.60, 0.9, 0.7), (-0.25, -0.10, -1.55, 0.85, 0.9), (-0.1, -0.95, -1.8, 0.65, 0.75)], images=("hetre0", "buisson0"), tiges=3, vers=(0, 0.7, -1.0)),
    ]),
    "jeune_tordu": (feuillu, [                                           # petits arbres tordus, pour toits, façades, jardinières
        _f(_CH, fourche=1.5, rt=2.3, centre=(0.35, 2.75, 0.1), axes=(1.15, 0.95, 1.15), R=0.95, boules=4, branches=2, tordu=0.6, bosses=0.12, lobes_feuilles=5, axe=[(0, 0, 0), (0.5, 0.22, -0.05), (1.0, 0.02, 0.10), (1.5, 0.35, 0.12)]),
        _f(_BO, fourche=1.8, rt=1.8, centre=(-0.25, 3.05, -0.15), axes=(0.95, 1.15, 0.95), R=0.92, boules=4, branches=2, tordu=0.5, axe=[(0, 0, 0), (0.7, -0.30, 0.0), (1.8, -0.20, -0.15)]),
        _f(_PI, fourche=1.3, rt=2.2, centre=(0.55, 2.15, 0.25), axes=(1.25, 0.65, 1.15), R=0.95, boules=4, branches=3, tordu=1.0, lobes_feuilles=5, axe=[(0, 0, 0), (0.45, 0.35, 0.0), (0.9, 0.15, 0.25), (1.3, 0.55, 0.25)]),
    ]),
    "geant": (geant, [_f(dict(ecorce="ecorce_hetre", images=("hetre0", "hetre0"), plein="hetre_plein"), **q) for q in GEANTS]),      # pièces du figuier de la ville envahie
    "rocher": (rocher, ROCHERS["rocher"]), "rocher_sable": (rocher, ROCHERS["rocher_sable"]), "rocher_neige": (rocher, ROCHERS["rocher_neige"]),
    "tronc_couche": (tronc_couche, TRONCS), "roseau": (roseau, ROSEAUX), "arbuste_neige": (arbuste_neige, NEIGE),
    "buisson": (buisson, [
        dict(masses=[(0, 0.55, 0, 1.15, 0.80), (1.0, 0.45, 0.35, 0.95, 0.65), (-0.75, 0.40, -0.45, 0.85, 0.60)], images=("buisson0",)),                         # bas et large
        dict(masses=[(0, 0.90, 0, 1.25, 1.10), (0.45, 0.50, 0.55, 0.85, 0.70), (-0.55, 0.50, -0.35, 0.85, 0.70)], images=("hetre0", "buisson0")),               # rond
        dict(masses=[(0, 2.15, 0, 0.95, 0.90), (0.35, 1.25, 0.25, 1.10, 1.0), (-0.40, 1.05, -0.25, 1.05, 0.95), (0.1, 0.55, -0.1, 1.0, 0.7)], images=("buisson0", "bouleau0"), tiges=3),    # haut
        dict(masses=[(0, 0.85, 0, 1.10, 1.0), (-1.0, 0.50, 0.3, 0.90, 0.75), (0.6, 0.50, 1.0, 0.90, 0.75), (0.75, 0.45, -0.70, 0.80, 0.65)], images=("chene0", "buisson0"), tiges=2),       # touffu
        dict(masses=[(0, 0.65, 0, 0.90, 0.80), (0.45, 0.40, 0.35, 0.65, 0.55)], images=("saule0",), tiges=2),                                                 # petit, clair
    ]),
}

ESPECES.update({k: (SB.fourre, l) for k, l in SB.FOURRES.items()})        # fourrés du sous-bois (sousbois.py), toujours après les formes déjà livrées

# tons du feuillage, un par arbre (couleurs multipliées par le jeu : jamais plus clair que l'image)
TONS = {
    "epicea": [(0.96, 0.98, 0.96), (0.84, 0.90, 0.92), (1.00, 0.97, 0.80)], "chene": [(0.96, 0.97, 0.94), (0.85, 0.92, 0.86), (1.00, 0.93, 0.74)],
    "bouleau": [(0.97, 0.97, 0.94), (0.88, 0.94, 0.86), (1.00, 0.92, 0.66)], "hetre": [(0.96, 0.98, 0.95), (0.86, 0.94, 0.88), (1.00, 0.93, 0.78)],
    "pin": [(0.96, 0.98, 0.97), (0.86, 0.92, 0.94), (1.00, 0.96, 0.82)], "saule": [(0.97, 0.98, 0.94), (0.89, 0.95, 0.86), (1.00, 0.95, 0.76)],
    "epicea_neige": [(1.0, 1.0, 1.0), (0.93, 0.95, 1.0), (0.98, 0.98, 0.96)], "arbre_mort": [(1.0, 1.0, 1.0)], "tilleul": [(0.96, 0.98, 0.94), (0.87, 0.94, 0.88), (1.00, 0.95, 0.76)], "platane": [(0.97, 0.98, 0.94), (0.89, 0.94, 0.88), (1.00, 0.94, 0.74)],
    "marronnier": [(0.97, 0.98, 0.96), (0.87, 0.93, 0.90), (1.00, 0.93, 0.76)], "pommier": [(0.98, 0.98, 0.95), (0.90, 0.95, 0.88), (1.00, 0.95, 0.80)], "cypres": [(0.97, 0.98, 0.97), (0.88, 0.93, 0.93), (1.00, 0.97, 0.86)], "geant": [(0.92, 0.97, 0.92)], "rocher": [(1.0, 1.0, 1.0)], "rocher_sable": [(1.0, 1.0, 1.0)], "rocher_neige": [(1.0, 1.0, 1.0)], "tronc_couche": [(1.0, 1.0, 1.0)],
    "roseau": [(1.0, 1.0, 1.0), (0.92, 0.97, 0.88), (1.0, 0.94, 0.80)], "arbuste_neige": [(1.0, 1.0, 1.0)], "palmier": [(1.0, 1.0, 1.0), (0.90, 0.95, 0.90), (1.00, 0.95, 0.80)],
    "jeune_bouleau": [(0.97, 0.97, 0.94), (0.88, 0.94, 0.86), (1.00, 0.92, 0.66)], "arbuste": [(0.96, 0.98, 0.94), (0.85, 0.92, 0.84), (1.00, 0.94, 0.76)], "arbuste_penche": [(0.96, 0.98, 0.94), (0.85, 0.92, 0.84), (1.00, 0.94, 0.76)],
    "jeune_tordu": [(0.97, 0.98, 0.95), (0.88, 0.94, 0.88), (1.00, 0.94, 0.78)], "buisson": [(0.96, 0.98, 0.94), (0.85, 0.92, 0.84), (1.00, 0.94, 0.76)],
}
TONS.update(SB.TONS)
TEXTES = {"epicea": ("Épicéa", "Spruce tree", "Ель"), "chene": ("Chêne", "Oak tree", "Дуб"), "bouleau": ("Bouleau", "Birch tree", "Берёза"), "hetre": ("Hêtre", "Beech tree", "Бук"),
          "pin": ("Pin", "Pine tree", "Сосна"), "saule": ("Saule pleureur", "Weeping willow", "Плакучая ива"), "epicea_neige": ("Épicéa enneigé", "Snowy spruce", "Заснеженная ель"),
          "arbre_mort": ("Arbre mort", "Dead tree", "Мёртвое дерево"), "buisson": ("Buisson", "Bush", "Куст"), "tilleul": ("Tilleul", "Linden tree", "Липа"), "platane": ("Platane", "Plane tree", "Платан"),
          "marronnier": ("Marronnier", "Chestnut tree", "Каштан"), "pommier": ("Pommier", "Apple tree", "Яблоня"), "cypres": ("Cyprès", "Cypress", "Кипарис"), "palmier": ("Palmier", "Palm tree", "Пальма"), "geant": ("Arbre géant", "Giant tree", "Гигантское дерево"), "rocher": ("Rocher moussu", "Mossy boulder", "Замшелый валун"),
          "rocher_sable": ("Rocher de grès", "Sandstone boulder", "Валун из песчаника"), "rocher_neige": ("Rocher enneigé", "Snowy boulder", "Заснеженный валун"),
          "tronc_couche": ("Tronc moussu", "Mossy fallen log", "Замшелое бревно"), "roseau": ("Roseaux", "Reeds", "Камыш"), "arbuste_neige": ("Arbuste sous la neige", "Snow-covered shrub", "Кустик под снегом"),
          "jeune_bouleau": ("Jeune bouleau penché", "Leaning young birch", "Наклонная молодая берёза"), "arbuste": ("Arbuste", "Shrub", "Кустарник"), "arbuste_penche": ("Arbuste retombant", "Drooping shrub", "Свисающий кустарник"),
          "jeune_tordu": ("Jeune arbre tordu", "Twisted young tree", "Искривлённое молодое дерево")}
TEXTES.update(SB.TEXTES)
NOMS_FORMES = {                                                         # pièces qui ont un nom à elles
    ("geant", 0): ("Figuier géant : pied", "Giant fig: base", "Гигантский фикус: основание"), ("geant", 1): ("Figuier géant : tronc", "Giant fig: trunk", "Гигантский фикус: ствол"),
    ("geant", 2): ("Figuier géant : tronc aux lianes", "Giant fig: trunk with vines", "Гигантский фикус: ствол с лианами"), ("geant", 3): ("Figuier géant : branches", "Giant fig: branches", "Гигантский фикус: ветви"),
    ("geant", 4): ("Figuier géant : couronne", "Giant fig: crown", "Гигантский фикус: крона"), ("geant", 5): ("Cime d'arbre tombée", "Fallen treetop", "Упавшая верхушка дерева"),
    ("geant", 6): ("Motte de racines arrachée", "Uprooted root ball", "Вывороченный корневой ком"),
}
COUPES = {"epicea": "coupe0", "epicea_neige": "coupe0", "chene": "coupe1", "bouleau": "coupe2", "hetre": "coupe2", "pin": "coupe0", "saule": "coupe1", "arbre_mort": "coupe1", "tilleul": "coupe2", "platane": "coupe0", "marronnier": "coupe2", "pommier": "coupe1", "cypres": "coupe0", "palmier": "coupe_palmier", "jeune_bouleau": "coupe2", "jeune_tordu": "coupe1"}


def nom(espece, forme):
    """Nom du bloc sans « arbre_ » : epicea_1, mort_1 (arbre_mort_1)…"""
    return "%s_%d" % ("mort" if espece == "arbre_mort" else espece, forme + 1)


def taille(espece, h):
    return "buisson" if espece in ("buisson", "arbuste", "arbuste_penche", *NATURE) else "petit" if h < 8.6 else "moyen" if h < 13 else "grand" if h < 21.5 else "geant"


PPB_LOIN = 8                                                           # points par bloc de l'image de l'arbre entier (à 96 blocs, un bloc fait moins de 8 points d'écran)


def graine(espece, forme):
    return sum(ord(c) * (i + 3) for i, c in enumerate(espece)) % 9973 + 7 * forme + ESPECES[espece][1][forme].get("graine", 0)


def cases_figees():
    """{nom: (cases, nombre de cases de tronc)} : la liste et l'ordre des cases de chaque forme livrée. Ils sont sur la carte : ils ne changent JAMAIS, même si le dessin change."""
    f = Path(__file__).with_name("arbres_cases.json")
    return {k: ([tuple(c) for c in v["cases"]], v["troncs"]) for k, v in json.loads(f.read_text(encoding="utf8")).items()} if f.exists() else {}


def taille_figee(n, h):
    """(taille, hauteur en blocs) d'une forme ; celles d'une forme livrée ne changent pas non plus : la récolte en tire sa chute et ses coups de hache."""
    f = Path(__file__).with_name("arbres_cases.json")
    v = json.loads(f.read_text(encoding="utf8")).get(n, {}) if f.exists() else {}
    return v.get("taille"), v.get("hauteur", int(round(h)))


def figer(neuves):
    """Ajoute à arbres_cases.json les formes nouvelles : [(nom, cases, troncs, taille, hauteur)]."""
    f = Path(__file__).with_name("arbres_cases.json")
    o = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}
    o.update({n: {"troncs": k, "taille": t, "hauteur": h, "cases": [list(c) for c in l]} for n, l, k, t, h in neuves if n not in o})
    f.write_text("{\n" + ",\n".join(' "%s": %s' % (k, json.dumps(v, separators=(",", ":"))) for k, v in o.items()) + "\n}\n", encoding="utf8")


def _pres(P, espece, forme):
    """La version de près d'une forme, sans sa lumière ; une forme déjà livrée doit tenir dans ses cases."""
    fige = cases_figees().get(nom(espece, forme))
    Morceau.cibles = fige and fige[0]
    try:
        return ESPECES[espece][0](P, ESPECES[espece][1][forme], graine(espece, forme))
    finally:
        Morceau.cibles = None


def reserver(P, toutes):
    """Place de l'image de chaque arbre entier dans la planche, les plus hautes d'abord : elles tiennent toutes sans trous. toutes : [(espece, forme)]."""
    l = []
    for e, f in toutes:
        if ESPECES[e][1][f].get("volume"):                              # rocher, tronc couché : en volume à toute distance, sans image
            continue
        fige, faces = cases_figees().get(nom(e, f)), _pres(P, e, f).f
        p = np.concatenate([k.p for k in (tenir(faces, fige[0], 17.6) if fige else faces)])
        L, H = cadre(p, PPB_LOIN)[:2]
        l.append((H, L, "portrait_" + nom(e, f)))
    toit, m = P.toit.copy(), 2 * P.marge
    o = {cle: P.loger(L + m, H + m, toit) for H, L, cle in sorted(l, reverse=True)}
    if toit.max() > P.H:
        raise SystemExit("planche %s pleine : il faut %d lignes" % (P.nom, toit.max()))
    return o


def elaguer(P, m, budget, cime=9.9):
    """Retire le feuillage presque toujours caché ; ni le bois, ni la frange sous la couronne, ni la cime (au-dessus de « cime » fois la hauteur) d'un sapin."""
    if budget:
        haut = cime * max(f.p[:, 1].max() for f in m.f)
        r = garder(m.f, getattr(m, "planche", P), budget, fixes=np.array([k <= 0 or i in getattr(m, "frange", ()) or f.p[:, 1].max() > haut for i, (f, k) in enumerate(zip(m.f, m.genre))]))[0]
        m.f, m.genre = [m.f[i] for i in r], [m.genre[i] for i in r]
    if any(getattr(f, "vers", None) is not None for f in m.f):
        _rattacher(m, getattr(m, "planche", P))


def _rattacher(m, planche, assez=26, pas=3.0, tours=5):
    """Aucune touffe seule dans le ciel, vue de côté, de dessus ou de dessous : celles qu'un trou sépare de l'arbre sont rapprochées du cœur ; ce qui flotte encore est retiré.
    assez : points (au dix-huitième de bloc) à partir desquels un morceau détaché se remarque ; en dessous, ce sont des feuilles du bord."""
    for tour in range(tours + 1):
        s = detachees(m.f, planche)
        g = {m.f[i].touffe for i in np.flatnonzero(s >= assez) if getattr(m.f[i], "vers", None) is not None}
        if not g:
            return
        if tour == tours:
            r = [i for i, f in enumerate(m.f) if s[i] < assez or getattr(f, "vers", None) is None]
            m.f, m.genre = [m.f[i] for i in r], [m.genre[i] for i in r]
            return
        for f in m.f:
            if getattr(f, "vers", None) is not None and f.touffe in g:
                f.p = f.p - f.vers * pas


def _rentrer(m, planche, assez=0.13, pas=3.0, tours=4):
    """Aucune lame : une carte de feuilles qui dépasse seule de la couronne quand on la voit par la tranche rentre dans la couronne, avec son verso ; sa voisine croisée reste.
    assez : blocs carrés hors de la couronne à partir desquels elle se remarque."""
    for _ in range(tours):
        l = [m.f[i] for i in np.flatnonzero(pointes(m.f, planche) >= assez)]
        if not l:
            return
        g = {(f.touffe, tuple(f.p.mean(0).round(2))) for f in l}
        for f in m.f:
            if getattr(f, "vers", None) is not None and (f.touffe, tuple(f.p.mean(0).round(2))) in g:
                f.p = f.p - f.vers * pas


def _double(f):
    g = f.copie()
    g.touffe, g.vers = f.touffe, f.vers
    return g


def _vides(cle):
    """Numéros des cases où l'arbre livré ne dessine rien (arbres_vides.json) : FormesArbres.java les marque d'un « ! », elles doivent le rester."""
    if not _VIDES:
        _VIDES.update(json.loads(Path(__file__).with_name("arbres_vides.json").read_text()))
    return set(_VIDES.get(cle, ()))


_VIDES = {}


def _pleines(cle, cases):
    v = _vides(cle)
    return [c for i, c in enumerate(cases) if i not in v]


def _remplir(cle, cases, pres, loin, horizon):
    """Chaque case qui dessinait quelque chose dessine encore au moins une face : la plus proche d'une case qui en a plusieurs lui est confiée."""
    for c in _pleines(cle, cases):
        if pres.get(c) or loin.get(c) or horizon.get(c):
            continue
        a, mieux = np.array(c, float) * 16, None
        for part, portee in ((pres, LARGE), (loin, 48.0), (horizon, 104.0)):
            for d, l in part.items():
                for f in l if len(l) > 1 else ():
                    e = max((a - f.p.min(0)).max(), (f.p.max(0) - a - 16).max())
                    if e <= portee and (mieux is None or e < mieux[0]):
                        mieux = (e, part, d, f)
            if mieux:
                break
        if mieux:
            _, part, d, f = mieux
            part[d] = [x for x in part[d] if x is not f]
            part[c] = list(part.get(c, ())) + [f]


def _egaler(P, pres, loin, colonne, assez=0.08, borne=1.22):
    """De loin, autant de feuillage que de près : sinon l'arbre se remplit ou se dégarnit d'un coup à 32 blocs. La couronne lointaine est un peu élargie ou resserrée autour
    de son milieu (d'un sapin ou d'un cyprès : autour du tronc, à hauteur égale)."""
    but, l, total = surface(P, pres), [f for f in loin if f.mat != "bois"], 1.0
    for _ in range(2):
        t = but / max(surface(P, l), 1e-3)
        if abs(t - 1) < assez:
            return
        t = np.clip(total * (t if colonne else math.sqrt(t)), 1 / borne, borne) / total
        total *= t
        p = np.concatenate([f.p for f in l])
        bas, haut = p.min(0), p.max(0)
        c = np.array([8.0, 0, 8.0]) if colonne else (bas + haut) / 2 * (1, 0 if bas[1] < 8 else 1, 1) + (0, bas[1] if bas[1] < 8 else 0, 0)
        for f in l:
            f.p = c + (f.p - c) * ((t, 1, t) if colonne else (t, t, t))


def fabriquer(P, espece, forme, places=None):
    """Les trois versions d'un arbre, ses cases (figées dès la première livraison : arbres_cases.json) et sa souche. L'image de l'arbre entier est rangée dans la planche (places : voir reserver)."""
    fab, formes = ESPECES[espece]
    q, g, horizon, objet = formes[forme], graine(espece, forme), None, None
    fige, m = cases_figees().get(nom(espece, forme)), eclairer(_pres(P, espece, forme))
    if fab is conifere and Y.STYLE["sapin"]:
        pass                                                            # rien n'est caché, rien n'est retiré
    elif fab is conifere:                                               # un sapin perd très peu de branches, jamais celles de la cime
        elaguer(P, m, 0.03, 0.72)
    else:
        elaguer(P, m, q.get("elague"))
    if fige:                                                            # forme déjà livrée : mêmes cases, dans le même ordre
        if m.tronc != fige[0][:fige[1]]:
            raise SystemExit("%s : le tronc ne passe plus par les mêmes cases, déjà posées sur la carte" % nom(espece, forme))
        m.f = tenir(m.f, _pleines(nom(espece, forme), fige[0]), 17.6)
        if not q.get("volume") and any(getattr(f, "vers", None) is not None for f in m.f):      # l'image de l'horizon reste celle d'avant ; de loin, une carte par la tranche s'ouvre en éventail, sans lame
            horizon = Morceau()
            horizon.f = [_double(f) for f in m.f]
            m.genre = [0.0 if f.mat == "bois" else 1.0 for f in m.f]     # tenir a pu couper des faces
            _rentrer(m, getattr(m, "planche", P))
            _rattacher(m, getattr(m, "planche", P))
            m.f = tenir(m.f, _pleines(nom(espece, forme), fige[0]), 17.6)
        pres = repartir(m.f, portee=17.6, dabord=m.tronc, seulement=_pleines(nom(espece, forme), fige[0]), essais=8 if len(m.f) < 600 else 1, large=LARGE)
        toutes = fige[0]
    else:
        pres = couper(m)
        toutes = m.tronc + sorted((c for c in pres if c not in m.tronc), key=lambda c: (c[1], c[2], c[0]))
    Q = getattr(m, "planche", P)                                         # images de près et de loin ; l'horizon est toujours dans P
    k = eclairer(fab(P, q, g, 1))
    elaguer(P, k, q.get("elague"))
    if any(f.mat != "bois" for f in m.f) and any(f.mat != "bois" for f in k.f) and not q.get("volume"):
        _egaler(Q, m.f, k.f, fab in (conifere, colonne))
    if any(f.mat != "bois" for f in m.f) and any(f.mat != "bois" for f in k.f):      # même clarté de près et de loin : rien ne s'éclaire quand la version change
        for _ in range(2):
            t = clarte(Q, m.f) / np.maximum(clarte(Q, k.f), 1e-3)
            for f in k.f:
                if f.mat != "bois":
                    f.vc = np.clip(f.vc * t, 0, 1)
    k.f = tenir(k.f, _pleines(nom(espece, forme), toutes), 48)
    if q.get("volume"):
        h = fab(P, q, g, 2)
    else:                                                               # à l'horizon : l'image de l'arbre entier sur deux plans croisés
        im, bo = portrait(Q, horizon or m, PPB_LOIN)
        cle, h = "portrait_" + nom(espece, forme), Morceau()
        P.poser(cle, im, *(places or {}).get(cle, ()), seuil=0.35)           # les branches fines ne disparaissent pas
        morceaux = max(1, int(math.ceil((bo[1] - bo[0]) / 206))), max(1, int(math.ceil((bo[3] - bo[2]) / 175)))
        croix(h, P, cle, bo, k=EPAIS, morceaux=morceaux)
        objet = [f for l in repartir(tenir([_double(f) for f in h.f], toutes, 104), portee=104, dabord=toutes, seulement=toutes, essais=0).values() for f in l]      # l'objet de l'inventaire : toujours cette image
        if fab is geant:                                                # trente blocs de large : à 72 blocs, on voit le jour entre deux images croisées. Peu nombreux : la version de loin sert jusqu'au bout
            h = Morceau()
            h.f = [_double(f) for f in k.f]
            if len(h.f) > 300:                                          # la couronne : sans ses faces presque toujours cachées
                h.f = [h.f[i] for i in garder(h.f, P, 0.12, fixes=np.array([f.mat == "bois" for f in h.f]))[0]]
        else:
            h = Morceau()
            croix(h, P, cle, bo, k=EPAIS_FORMES.get(nom(espece, forme), 1.0 if fab is conifere else EPAIS), morceaux=morceaux)
    s = None
    if m.pied and q.get("souche", True):
        s = Morceau()
        d = dict(m.pied)
        souche(s, Q, d.pop("eco"), "coupe3" if q.get("brule") else COUPES[espece], d.pop("axe"), d.pop("rs"), d.pop("ys"), g + 5, n=7 if fab in (conifere, mort, colonne) else 8 if q.get("rt", 4) > 3.4 else 6, **d)
    cle = nom(espece, forme)
    loin = repartir(k.f, portee=48, dabord=(), seulement=_pleines(cle, toutes), essais=8)
    pl = _pleines(cle, toutes)
    loin_ = repartir(tenir(h.f, pl, 104), portee=104, dabord=pl, seulement=pl, essais=0)
    _remplir(cle, toutes, pres, loin, loin_)
    return dict(m=m, pres=pres, loin=loin, horizon=loin_, objet=objet, souche=s, planche=Q, cases=toutes,
                faces=(len(m.f), len(k.f), len(h.f)))
