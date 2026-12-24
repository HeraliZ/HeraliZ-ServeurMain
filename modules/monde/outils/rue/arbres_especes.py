"""Espèces et formes des arbres de l'île : un générateur par famille (conifère à étages, arbre à masses de feuilles, arbre mort, buisson), des fiches par forme.

Ajouter une forme : une ligne de plus dans ESPECES, À LA FIN de la liste de son espèce (les numéros des formes sont figés : ils sont sur la carte).
Longueurs en blocs, rayons de bois en pixels."""
import math

import numpy as np

import arbres_textures as T
from arbres import PPB, Morceau, _branche, _plans, couper, croix, Couronne, cadre, coeur, eclairer, portrait, tenir, touffe
from arbres_bois import anneaux_tronc, branche_libre, cases_tronc, courbe, decouper, ligne, rompu, souche, tube
from geo import Planche, repartir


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
    ys = [-4, 4, 16] + [y for y in range(48, int(H), 32 if niveau == 0 else 48) if y < haut_t - 8] + [haut_t]
    rs = [rt * 1.5 if y < 0 else rt * 1.16 if y == 4 else max(0.6, rt * (1 - (max(y, 0) / H) ** 1.15)) for y in ys]
    opt = dict(lobes=forme.get("lobes", 4), bosses=forme.get("bosses", 0.03))
    m.tronc, m.dur = cases_tronc([(axe, ys, rs)], haut_t)
    m.rayon, m.pied = rt, dict(axe=axe, ys=ys, rs=rs, eco=eco, **opt)
    vu = next(i for i, y in enumerate(ys) if y >= min(haut_t, bas + (0.42 if niveau == 0 else 0.10) * (H - bas))) + 1    # plus haut, le tronc est caché par les branches
    tube(m, P, eco, [axe(y) for y in ys[:vu]], rs[:vu], 7 if niveau == 0 else 4, tour=1.0 if rt < 8 else 2.0, alea=np.random.default_rng(g + 5), **(opt if niveau == 0 else {}))
    y, k, fl, dep = bas, 0, 17.0, r.uniform(0, 6)
    while y < H - fl * 0.72:                                            # étages, du bas vers le haut
        t = (y - bas) / (H - bas)
        R = max(5.5, R0 * (1 - t) ** forme.get("cone", 0.86) * (0.94 + 0.06 * math.sin(k * 2.4 + g)) * r.uniform(1 - alea, 1 + alea) * (0.90 if k == 0 else 1))
        R = min(R, 54.0)
        nb = int(np.clip(round(3.7 + R / 12.0), 5, 8)) if niveau == 0 else 5 if R > 20 else 4
        dep += math.pi / nb + r.uniform(-0.18, 0.18)
        pente = pen0 + 0.10 * (1 - t) + (0.24 if niveau else 0.0)       # les branches du bas tombent plus ; de loin, plus raides : on n'en voit que le dessus
        plie = niveau == 0 and (R > 40 or R * (0.36 + pente) > 25)      # branche en deux morceaux : courbée, et chacun tient à portée d'une case
        o, monte = axe(y), 0.22 * R + 2.0
        az = [dep + 2 * math.pi * (j + r.uniform(-0.11, 0.11)) / nb for j in range(nb)]
        lon = [min(54.0, 33.0 / (0.38 + pente) if niveau == 0 else 99, R * r.uniform(1 - 1.1 * alea, 1 + 0.7 * alea)) for _ in range(nb)]
        cr = []
        for j in range(nb):                                            # creux entre la branche j et la suivante
            w = (az[j] + (az[j + 1] if j + 1 < nb else az[0] + 2 * math.pi)) / 2
            q = R * r.uniform(0.58, 0.70)
            cr.append(o + np.array([math.sin(w) * q, monte - R * (0.40 + pente) - 1.0, math.cos(w) * q]))
        tei = np.ones(3) * r.uniform(0.94, 1.04)
        for j in range(nb):
            if forme.get("vides") and r.random() < forme["vides"] * (1 - 0.7 * t):
                continue
            Rj, bout = lon[j], monte - lon[j] * (0.36 + pente) + r.uniform(-0.6, 0.6)
            _branche(m, P, images[(j + k) % 2 if Rj > 27 else 2], o, az[j], Rj, monte, bout - (0.07 * Rj if plie else 0), (cr[j - 1], cr[j]), tei, 8.0 if Rj > 39 and not plie else 0.5,
                     coude=(0.52, monte - 0.05 * Rj + r.uniform(-1, 1)) if plie else None, deux=niveau == 0)
        y += forme.get("serre", 1.0) * (6.6 + 0.205 * R) * (1.0 if niveau == 0 else 1.22)
        k += 1
    x, yy, L, h = P.lieux[pointe]                                       # flèche : deux plans croisés
    o, l = axe(H - fl), fl * L / h / 2
    for a in (0.4, 0.4 + math.pi / 2):
        d, up = np.array([math.cos(a), 0, math.sin(a)]) * l, np.array([0, fl + 1.5, 0])
        m.feuille([o - d + up, o - d, o + d, o + d + up], [(x, yy), (x, yy + h), (x + L, yy + h), (x + L, yy)], envers=1.0, opaque=0.4)
    if niveau == 0:
        for i in range(forme.get("bois", 0)):                            # rameaux secs du tronc nu
            a, y1 = dep + i * 2.4, nu * r.uniform(0.62, 1.15)
            branche_libre(m, P, eco, axe(y1), (math.sin(a), r.uniform(-0.25, 0.15), math.cos(a)), r.uniform(9, 17) + rt, max(0.8, rt * 0.16), r, n=1, cotes=3, tordu=0.1, r1=0.3)
    return m


# ------------------------------------------------------------------------------------------------ arbres à masses de feuilles
def nombre_touffes(forme, R, part):
    """Nombre de touffes pour habiller « part » de la surface de la couronne (chaque point de l'écran peint en trop coûte des images par seconde)."""
    a, b, c = (k ** 1.6 for k in forme["axes"])
    return max(5, int(round(part * forme.get("dense", 1.0) * 4 * math.pi * ((a * b + a * c + b * c) / 3) ** (1 / 1.6) / ((2 * 0.9 * R) ** 2 * forme.get("aplati", 0.90)))))


def feuillu(P, forme, g, niveau=0):
    """fourche : hauteur où le tronc s'ouvre ; rt : rayon au pied ; fin : rayon à la fourche / rt ; axe : points (y, dx, dz) ; tiges : axes de tiges en plus (double tronc), rt2 ;
    bosses, lobes : tronc noueux, contreforts ; trou : tronc creux ; centre, axes : couronne ; dense, R, aplati : touffes ; lobes_feuilles, creux, relief, coeur : bosses de la couronne, leur ombre, grandeur du cœur opaque ;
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
        rs = [ri * (1.45 if y < 0 else 1.14 if y == 4 else 1.0 - (1 - forme.get("fin", 0.74)) * (y / Fi)) for y in ys]
        tiges.append((axe, ys, rs))
        opt = dict(tour=2.0 if ri > 6 else 1.0, lobes=forme.get("lobes", 4) if i == 0 else 0, bosses=forme.get("bosses", 0.04))
        q, n = np.random.default_rng(g + 5 + i), 8 if ri > 3.4 else 6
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
    m.rayon = rt
    haut = [(t[0](t[1][-1]), t[2][-1], t) for t in tiges]                # bout de chaque tige : (point, rayon, tige)
    Rb, apl, tordu, axes = forme.get("R", 1.34), forme.get("aplati", 0.90), forme.get("tordu", 0.0), np.array(forme["axes"], float)
    R = Rb * 16
    r1 = np.random.default_rng(g + 1)
    C = Couronne(forme["centre"], axes, forme.get("lobes_feuilles", 9), r1, forme.get("creux", 0.30))
    kc = forme.get("coeur", 0.75)
    ms = C.cases(nombre_touffes(forme, Rb, 0.66), r1, m.tronc, kc - 0.08, kc + 0.36 * R / axes.mean() / 16)
    cen, dehors = [np.array(q, float) * 16 + 8 for q, _ in ms], [d for _, d in ms]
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
                fin = C.c + (cen[i] - C.c) * (0.30 if k == 0 else 0.62)      # la branche s'arrête dans le cœur, où on ne la voit plus
                dep = tige[0](tige[1][-1] - 7) if k == 0 else tige[0](tige[1][-1] * r.uniform(0.74, 0.98))
                r0 = rf * (1.03 if k == 0 else 0.64)
                pts = courbe(dep, fin, (fin - dep) * np.array([0.22, 0.60, 0.22]) + np.array([0, 4, 0]) if k else (fin - dep) * 0.5, max(2, int(np.linalg.norm(fin - dep) / 30)))
                for q in pts[1:-1]:
                    q += r.normal(0, 1.0 + tordu * 5.5, 3)
                tube(m, P, eco2, *decouper(pts, np.linspace(r0, max(0.7, r0 * 0.28), len(pts))), 6 if k == 0 and r0 > 3.2 else 4 if r0 > 3.2 else 3, tour=1.0, v0=r.uniform(0, 60), clair=0.96)
        for _ in range(forme.get("libres", 0)):                          # branches de travers, sans feuilles, qui dépassent un peu
            fo, rf, tige = haut[int(r.integers(len(haut)))]
            a = r.uniform(0, 2 * math.pi)
            branche_libre(m, P, eco2, tige[0](tige[1][-1] * r.uniform(0.45, 0.95)), (math.sin(a), r.uniform(-0.1, 0.5), math.cos(a)), r.uniform(1.6, 2.6) * 16, rf * r.uniform(0.28, 0.42), r, tordu=0.45)
    n0 = len(m.f)
    coeur(m, P, forme["plein"], C, np.random.default_rng(g + 2), kc, 35.0 if niveau == 0 else 80.0, 0.74)
    if niveau == 0:
        for i, q in enumerate(cen):
            touffe(m, P, forme["images"], q, R * r.uniform(0.90, 1.05), r, dehors[i], i % 5 < 4, r.uniform(0.95, 1.06), apl)
    else:                                                               # de loin : trois fois moins de touffes, plus grandes, portées par les mêmes cases
        for i, q in enumerate(cen[:nombre_touffes(forme, Rb * 1.6, 0.66)]):
            touffe(m, P, forme["images"], q * 0.95 + C.c * 0.05, R * 1.6, r, dehors[i], False, r.uniform(0.95, 1.04), apl, reste=50.0)
        for fo, rf, tige in haut:                                       # le tronc va jusqu'au cœur
            tube(m, P, eco2, [fo, C.c * (1, 0, 1) + (0, max(fo[1] + 8, C.c[1] - 0.45 * C.a[1]), 0)], [rf, rf * 0.7], 4, tour=1.0)
    for f, k in zip(m.f[n0:], m.genre[n0:]):
        if k > 0:
            f.vc = f.vc * C.ombre(f.p, forme.get("relief", 1.0))[:, None]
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
        k = 0.98 if i < n1 else 0.60                                      # deux rangs
        d, e = np.array([math.sin(w), 0, math.cos(w)]), np.array([math.cos(w), 0, -math.sin(w)])
        haut = c[1] * 16 + (4 if i < n1 else 16) + r.uniform(-7, 7)
        bas = max(6.0, haut - H / PPB * 16) + r.uniform(0, 9)
        l, w2 = L / PPB * 8 * r.uniform(1.0, 1.15), r.uniform(-0.45, 0.45)
        e = e * math.cos(w2) + d * math.sin(w2)
        o = np.array([8 + c[0] * 16, 0, 8 + c[2] * 16]) + d * a[0] * 16 * k
        p = [o - d * 9 + (0, haut, 0), o + d * 1 + (0, (haut + bas) / 2, 0), o + d * 2.5 + (0, bas, 0)]
        u = (x, x + L) if r.random() < 0.5 else (x + L, x)
        for j in range(2):
            v0, v1 = j * 0.5, j * 0.5 + 0.5
            m.feuille([p[j] - e * l, p[j + 1] - e * l, p[j + 1] + e * l, p[j] + e * l], [(u[0], y + H * v0), (u[0], y + H * v1), (u[1], y + H * v1), (u[1], y + H * v0)], envers=0.92, opaque=0.45)


# ------------------------------------------------------------------------------------------------ arbres morts, buissons
def _ramure(m, P, eco, axe, ys, rs, F, H, forme, r, niveau, nb, dep, cime=True):
    """Branches nues d'une tige : elles partent en spirale, se divisent, certaines sont cassées court. cime : la dernière prolonge la tige."""
    for i in range(nb):
        k, fin = i / max(nb - 1, 1), i == nb - 1 and cime
        y = F if fin else F * (forme.get("bas", 0.42) + (0.97 - forme.get("bas", 0.42)) * k)
        a = dep + i * 2.4 + r.uniform(-0.3, 0.3)
        court = not fin and r.random() < forme.get("casses", 0.25)
        L = (H - F) * r.uniform(0.85, 1.15) * (1.15 - 0.35 * k) * (0.30 if court else 1.0)
        r0 = float(np.interp(y, ys, rs)) * (0.92 if fin else 0.55)
        v = (math.sin(a), r.uniform(0.30, 0.85) * forme.get("leve", 1.0) + (1.5 if fin else 0), math.cos(a))
        pts = branche_libre(m, P, eco, axe(y) - np.array([0, 1.0, 0]) * fin, v, L, r0, r, n=2, cotes=3 if niveau else 5 if r0 > 2.6 else 4, tordu=forme.get("tordu", 0.32), r1=0.55 if court else 0.22,
                            monte=0.14)
        if court or niveau:
            continue
        for _ in range(forme.get("rameaux", 2)):
            b = a + r.choice([-1, 1]) * r.uniform(0.5, 1.2)
            branche_libre(m, P, eco, pts[int(r.integers(1, len(pts)))], (math.sin(b), r.uniform(0.2, 1.0), math.cos(b)), min(56, L * r.uniform(0.32, 0.55)), max(0.7, r0 * 0.40), r, n=2, cotes=3,
                          tordu=0.35, r1=0.3)


def mort(P, forme, g, niveau=0):
    """Sans feuilles. h, rt ; fourche : part de la hauteur où la tige finit ; axe, tiges (tronc fourchu), rt2 ; branches, rameaux, casses (part des branches cassées court), tordu, bas,
    leve ; ecorce, coupe ; rompu : hauteur des éclats du tronc cassé net ; chute : (longueur, distance au sol du bout) du haut du tronc, cassé et retombé vers « facing »."""
    r = np.random.default_rng(g)
    m = Morceau()
    H, rt, eco = forme["h"] * 16.0, forme["rt"], forme["ecorce"]
    F = H * forme.get("fourche", 0.62)
    axes_ = [forme.get("axe") or [(0, 0, 0), (F / 32, *r.uniform(-0.2, 0.2, 2)), (F / 16, *r.uniform(-0.45, 0.45, 2))]] + forme.get("tiges", [])
    dep, tiges = r.uniform(0, 6), []
    for i, l in enumerate(axes_):
        axe, Fi, ri = ligne(l), l[-1][0] * 16.0, rt * (1.0 if i == 0 else forme.get("rt2", 0.8))
        ys = [y for y in anneaux_tronc(Fi) if y >= l[0][0] * 16 or i == 0]
        ys = ys if ys[0] <= l[0][0] * 16 or i == 0 else [l[0][0] * 16] + ys
        rs = [ri * (1.5 if y < 0 else 1.16 if y == 4 else 1 - forme.get("fin", 0.42) * y / Fi) for y in ys]
        z = list(range(len(ys))) if niveau == 0 else sorted({0, 1, len(ys) - 1} | set(range(1, len(ys), 2)))
        opt = dict(lobes=forme.get("lobes", 4) if i == 0 else 0, bosses=forme.get("bosses", 0.07))
        an = tube(m, P, eco, [axe(ys[k]) for k in z], [rs[k] for k in z], (8 if ri > 6 else 7) if niveau == 0 else 4, tour=2.0 if ri > 6 else 1.0, alea=np.random.default_rng(g + 5 + i), **(opt if niveau == 0 else {}))
        tiges.append((axe, ys, rs))
        if i == 0:
            m.rayon, m.pied = rt, dict(axe=axe, ys=ys, rs=rs, eco=eco, **opt)
        vers, casse = axe(Fi) - axe(Fi - 8), forme.get("rompu") and (i == 0 or forme.get("chute") is None)
        if casse:
            rompu(m, P, eco, forme["coupe"], an[-1], vers, r, haut=forme["rompu"], cote=(0, 0, 1.0) if forme.get("chute") else None)
        _ramure(m, P, eco, axe, ys, rs, Fi, H, forme, r, niveau, int(round(forme["branches"] / len(axes_))), dep + 1.3 * i, cime=not casse)
    m.tronc, m.dur = cases_tronc(tiges, max(t[1][-1] for t in tiges))
    if forme.get("chute"):                                              # le haut du tronc, retombé devant : encore accroché par quelques fibres
        L, bout = forme["chute"][0] * 16, forme["chute"][1] * 16
        axe, ys, rs = tiges[0]
        p0, r0 = axe(ys[-1]) + np.array([0, 1.0, -rs[-1] * 0.9]), rs[-1] * 0.92
        p1 = p0 + np.array([r.uniform(-0.10, 0.10) * L, bout - p0[1], -math.sqrt(max(L * L - (p0[1] - bout) ** 2, 1))])
        n = max(3, int(math.ceil(L / 26)))
        pts = [p0 + (p1 - p0) * k + np.array([0, 5.0 * math.sin(math.pi * k), 0]) for k in np.linspace(0, 1, n + 1)]
        ra = np.linspace(r0, max(0.8, r0 * 0.30), n + 1)
        an = tube(m, P, eco, pts, ra, 7 if niveau == 0 else 4, tour=2.0 if rt > 6 else 1.0, bosses=0.06 if niveau == 0 else 0, alea=np.random.default_rng(g + 9), v0=20)
        if niveau == 0:
            rompu(m, P, eco, forme["coupe"], an[0][::-1], pts[0] - pts[1], r, haut=forme["rompu"] * 0.8)
        for i in range(forme.get("branches_chute", 5)):
            k = 0.35 + 0.62 * i / max(forme.get("branches_chute", 5) - 1, 1)
            q, a = pts[0] + (p1 - p0) * k + np.array([0, 5.0 * math.sin(math.pi * k), 0]), i * 2.6 + dep
            v = np.array([math.sin(a), 0.55 + 0.5 * math.cos(a), -0.55])
            branche_libre(m, P, eco, q, v, r.uniform(14, 34), r0 * (0.5 - 0.25 * k), r, n=2, cotes=3 if niveau else 4, tordu=0.4, r1=0.25, monte=0.0)
    return m


def buisson(P, forme, g, niveau=0):
    """Une ou plusieurs boules de feuilles posées au sol. masses : [(x, y, z, rayon, hauteur)] en blocs ; images, plein ; touffes par boule ; tiges (petites, au pied), ecorce."""
    r = np.random.default_rng(g)
    m = Morceau()
    for i, (x, y, z, R, h) in enumerate(forme["masses"]):
        C = Couronne((x, y, z), (R, h, R), 5, np.random.default_rng(g + i), 0.22)
        coeur(m, P, forme["plein"], C, np.random.default_rng(g + i), 0.70, 35.0 if niveau == 0 else 90.0, 0.78)
        n = forme.get("touffes", 6) if niveau == 0 else 3
        for j in range(n):                                              # couronne de touffes, une au sommet
            w, e = 2.399963 * j + g, 1.15 if j == 0 else 0.30 + 0.5 * (j % 2)
            d = np.array([math.cos(e) * math.sin(w), math.sin(e), math.cos(e) * math.cos(w)])
            touffe(m, P, forme["images"], C.c + C.a * d * 0.62, min(R, h) * 16 * (0.80 if niveau == 0 else 0.95), r, d / C.a * 16, niveau == 0, r.uniform(0.95, 1.06), 0.92, reste=17.4 if niveau == 0 else 40.0)
    if niveau == 0:
        for i in range(forme.get("tiges", 0)):
            a = r.uniform(0, 6)
            branche_libre(m, P, forme.get("ecorce", "ecorce_chene"), (8 + 2 * math.sin(a), -2, 8 + 2 * math.cos(a)), (math.sin(a) * 0.6, 1.0, math.cos(a) * 0.6), 18, 1.0, r, n=1, cotes=3, tordu=0.2)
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
    "buisson": dict(clair=(0.56, 0.68, 0.30), moyen=(0.35, 0.49, 0.20), sombre=(0.16, 0.275, 0.11)),
}


def planche():
    P = Planche("arbres", 1024, 1024)
    P.motif = {}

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
    ec("ecorce_saule", 64, 96, 12, (0.46, 0.41, 0.33), (0.19, 0.16, 0.125), (0.64, 0.585, 0.49), cretes=7, long=30, mousse=0.30)
    ec("ecorce_morte", 48, 96, 13, (0.60, 0.57, 0.52), (0.30, 0.275, 0.245), (0.78, 0.755, 0.70), cretes=7, long=44)
    ec("ecorce_blanchie", 48, 96, 15, (0.80, 0.755, 0.67), (0.50, 0.445, 0.37), (0.93, 0.90, 0.83), cretes=6, long=52)
    ec("ecorce_brulee", 48, 96, 14, (0.20, 0.18, 0.165), (0.06, 0.052, 0.048), (0.46, 0.43, 0.41), cretes=6, long=18, ecailles=0.45)
    ec("ecorce_bouleau", 48, 96, image=T.ecorce_bouleau(48, 96, 11))
    P.poser("epicea0", T.branche(164, 84, 1, **VERT["epicea"]))
    P.poser("epicea1", T.branche(164, 84, 2, **VERT["epicea"]))
    P.poser("neige0", T.branche(164, 84, 4, neige=0.80, **VERT["epicea"]))
    P.poser("neige1", T.branche(164, 84, 5, neige=0.95, **VERT["epicea"]))
    for k, n in (("chene", 3), ("bouleau", 21), ("hetre", 31)):
        f = dict(chene=dict(feuille=(6.2, 8.2)), bouleau=dict(feuille=(4.4, 5.8), large=0.72, nb=330), hetre=dict(feuille=(5.6, 7.4), large=0.66, nb=300))[k]
        for i in range(2):
            P.poser("%s%d" % (k, i), T.bouquet(112, n + i, **dict(dict(nb=300), **f), **VERT[k]))
    for k, n, f in (("chene", 81, {}), ("bouleau", 82, dict(feuille=(4.4, 5.8), large=0.72, nb=620)), ("hetre", 83, dict(feuille=(5.6, 7.4), large=0.66, nb=460)), ("saule", 84, dict(feuille=(8.0, 11.0), large=0.30, nb=430)),
                    ("buisson", 86, dict(feuille=(4.6, 6.2), large=0.68, nb=560)), ("pin", 85, dict(feuille=(8.0, 11.0), aiguille=True, nb=260))):
        P.poser(k + "_plein", T.feuillage_plein(88, n, **f, **VERT[k]))
    P.poser("saule0", T.bouquet(112, 41, feuille=(8.0, 11.0), large=0.30, nb=330, **VERT["saule"]))
    P.poser("buisson0", T.bouquet(112, 51, feuille=(4.6, 6.2), large=0.68, nb=330, **VERT["buisson"]))
    P.poser("pin0", T.aiguilles(112, 61, **VERT["pin"]))
    P.poser("pin1", T.aiguilles(112, 62, **VERT["pin"]))
    P.poser("saule_rideau", T.rideau(62, 138, 42, **VERT["saule"]))
    P.poser("epicea2", T.branche(84, 58, 3, **VERT["epicea"]))
    P.poser("neige2", T.branche(84, 58, 6, neige=0.85, **VERT["epicea"]))
    P.poser("fleche_epicea", T.fleche(30, 62, 5, **VERT["epicea"]))
    P.poser("fleche_neige", T.fleche(30, 62, 5, neige=0.8, **VERT["epicea"]))
    P.poser("trou", T.trou(26, 44, 7))
    for i, (c, f) in enumerate((((0.80, 0.63, 0.42), (0.60, 0.43, 0.26)), ((0.72, 0.52, 0.32), (0.50, 0.33, 0.19)), ((0.88, 0.77, 0.58), (0.70, 0.55, 0.37)), ((0.30, 0.27, 0.25), (0.13, 0.12, 0.11)))):
        P.poser("coupe%d" % i, T.coupe(48, 70 + i, c, f))
    return P


# ------------------------------------------------------------------------------------------------ fiches (l'ordre des formes est figé)
def _f(base, **k):
    return dict(base, **k)


_CH = dict(branches=5,  images=("chene0", "chene1"), plein="chene_plein", ecorce="ecorce_chene", R=1.36)
_BO = dict(coeur=0.68, branches=4,  images=("bouleau0", "bouleau1"), plein="bouleau_plein", ecorce="ecorce_bouleau", R=1.26, lobes=3, bosses=0.02, fin=0.62, aplati=0.92)
_HE = dict(branches=6,  images=("hetre0", "hetre1"), plein="hetre_plein", ecorce="ecorce_hetre", R=1.38, bosses=0.03)
_PI = dict(branches=5,  images=("pin0", "pin1"), plein="pin_plein", ecorce="ecorce_pin", ecorce_haut="ecorce_pin_haut", R=1.34, aplati=0.66, fin=0.60, lobes=3)
_SA = dict(branches=5,  images=("saule0",), plein="saule_plein", ecorce="ecorce_saule", R=1.32, bosses=0.09)
_NE = dict(images=("neige0", "neige1", "neige2"), pointe="fleche_neige")
_MO, _BR = dict(ecorce="ecorce_morte", coupe="coupe1"), dict(ecorce="ecorce_brulee", coupe="coupe3", brule=True)
_BL = dict(ecorce="ecorce_blanchie", coupe="coupe2")

ESPECES = {
    "epicea": (conifere, [
        dict(h=16.0, r=3.2, nu=2.2, bois=4),
        dict(h=21.0, r=3.35, nu=2.6, serre=1.08, bois=5),
        dict(h=12.0, r=2.7, nu=2.1, serre=0.95, bois=3),
        dict(h=7.5, r=1.9, nu=0.15, serre=0.92),
        dict(h=25.5, r=3.4, nu=3.6, serre=1.16, rt=11.0, cone=0.78, lobes=5, bois=6),                                            # géant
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
        _f(_CH, fourche=4.6, rt=6.6, rt2=0.86, centre=(0, 8.4, 0), axes=(4.1, 3.0, 3.6), branches=6,                               # double tronc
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
    "buisson": (buisson, [
        dict(masses=[(0, 0.55, 0, 1.35, 0.95), (1.05, 0.40, 0.35, 0.95, 0.70)], images=("buisson0",), plein="buisson_plein", touffes=5),                # bas et large
        dict(masses=[(0, 0.75, 0, 1.25, 1.15)], images=("hetre0", "buisson0"), plein="hetre_plein", touffes=7),                                       # rond
        dict(masses=[(0, 1.35, 0, 1.15, 1.75)], images=("buisson0", "bouleau0"), plein="buisson_plein", touffes=8, tiges=3),                           # haut (3 blocs)
        dict(masses=[(0, 0.65, 0, 1.15, 1.0), (-1.0, 0.45, 0.3, 0.85, 0.75), (0.6, 0.45, 1.0, 0.85, 0.7)], images=("chene1", "buisson0"), plein="chene_plein", touffes=4, tiges=2),   # touffu
        dict(masses=[(0, 0.50, 0, 0.90, 0.80)], images=("saule0",), plein="saule_plein", touffes=5, tiges=2),                                         # petit, clair
    ]),
}

# tons du feuillage, un par arbre (couleurs multipliées par le jeu : jamais plus clair que l'image)
TONS = {
    "epicea": [(0.96, 0.98, 0.96), (0.84, 0.90, 0.92), (1.00, 0.97, 0.80)], "chene": [(0.96, 0.97, 0.94), (0.85, 0.92, 0.86), (1.00, 0.93, 0.74)],
    "bouleau": [(0.97, 0.97, 0.94), (0.88, 0.94, 0.86), (1.00, 0.92, 0.66)], "hetre": [(0.96, 0.98, 0.95), (0.86, 0.94, 0.88), (1.00, 0.93, 0.78)],
    "pin": [(0.96, 0.98, 0.97), (0.86, 0.92, 0.94), (1.00, 0.96, 0.82)], "saule": [(0.97, 0.98, 0.94), (0.89, 0.95, 0.86), (1.00, 0.95, 0.76)],
    "epicea_neige": [(1.0, 1.0, 1.0), (0.93, 0.95, 1.0), (0.98, 0.98, 0.96)], "arbre_mort": [(1.0, 1.0, 1.0)], "buisson": [(0.96, 0.98, 0.94), (0.85, 0.92, 0.84), (1.00, 0.94, 0.76)],
}
TEXTES = {"epicea": ("Épicéa", "Spruce tree", "Ель"), "chene": ("Chêne", "Oak tree", "Дуб"), "bouleau": ("Bouleau", "Birch tree", "Берёза"), "hetre": ("Hêtre", "Beech tree", "Бук"),
          "pin": ("Pin", "Pine tree", "Сосна"), "saule": ("Saule pleureur", "Weeping willow", "Плакучая ива"), "epicea_neige": ("Épicéa enneigé", "Snowy spruce", "Заснеженная ель"),
          "arbre_mort": ("Arbre mort", "Dead tree", "Мёртвое дерево"), "buisson": ("Buisson", "Bush", "Куст")}
COUPES = {"epicea": "coupe0", "epicea_neige": "coupe0", "chene": "coupe1", "bouleau": "coupe2", "hetre": "coupe2", "pin": "coupe0", "saule": "coupe1", "arbre_mort": "coupe1"}


def nom(espece, forme):
    """Nom du bloc sans « arbre_ » : epicea_1, mort_1 (arbre_mort_1)…"""
    return "%s_%d" % (espece.replace("arbre_", ""), forme + 1)


def taille(espece, h):
    return "buisson" if espece == "buisson" else "petit" if h < 8.6 else "moyen" if h < 13 else "grand" if h < 21.5 else "geant"


PPB_LOIN = 8                                                           # points par bloc de l'image de l'arbre entier (à 96 blocs, un bloc fait moins de 8 points d'écran)


def graine(espece, forme):
    return sum(ord(c) * (i + 3) for i, c in enumerate(espece)) % 9973 + 7 * forme + ESPECES[espece][1][forme].get("graine", 0)


def reserver(P, toutes):
    """Place de l'image de chaque arbre entier dans la planche, les plus hautes d'abord : elles tiennent toutes sans trous. toutes : [(espece, forme)]."""
    l = []
    for e, f in toutes:
        m = ESPECES[e][0](P, ESPECES[e][1][f], graine(e, f))
        p = np.concatenate([k.p for k in m.f])
        L, H = cadre(p, PPB_LOIN)[:2]
        l.append((H, L, "portrait_" + nom(e, f)))
    x, y, h, o = P.x, P.y, P.h, {}
    for H, L, cle in sorted(l, reverse=True):
        if x + L + 2 * P.marge > P.L:
            x, y, h = 0, y + h, 0
        o[cle] = (x, y)
        x += L + 2 * P.marge
        h = max(h, H + 2 * P.marge)
    return o


def fabriquer(P, espece, forme, places=None):
    """Les trois versions d'un arbre, ses cases et sa souche. L'image de l'arbre entier est rangée dans la planche (places : voir reserver)."""
    fab, formes = ESPECES[espece]
    q, g = formes[forme], graine(espece, forme)
    m = eclairer(fab(P, q, g))
    pres = couper(m)
    im, bo = portrait(P, m, PPB_LOIN)
    cle = "portrait_" + nom(espece, forme)
    P.poser(cle, im, *(places or {}).get(cle, ()))
    toutes = m.tronc + [c for c in pres if c not in m.tronc]
    k = eclairer(fab(P, q, g, 1))
    hb, lb = bo[3] - bo[2], bo[1] - bo[0]
    h = Morceau()
    croix(h, P, cle, bo, (1, max(1, int(math.ceil(hb / 175)))))
    s = None
    if m.pied and q.get("souche", True):
        s = Morceau()
        d = dict(m.pied)
        souche(s, P, d.pop("eco"), "coupe3" if q.get("brule") else COUPES[espece], d.pop("axe"), d.pop("rs"), d.pop("ys"), g + 5, n=7 if fab in (conifere, mort) else 8 if q["rt"] > 3.4 else 6, **d)
    return dict(m=m, pres=pres, loin=repartir(tenir(k.f, toutes, 48), portee=48, dabord=(), seulement=toutes, essais=8), horizon=repartir(tenir(h.f, toutes, 104), portee=104, dabord=toutes, seulement=toutes, essais=0), souche=s,
                faces=(len(m.f), len(k.f), len(h.f)))
