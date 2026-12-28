"""Les animaux sauvages zombies : toujours des boîtes de Minecraft (corps, pattes, cou, tête), décharnés comme les zombies : côtes à l'air, crâne à moitié nu, une patte à l'os.

Chaque animal est une fiche de mesures (en unités : 16 = un bloc) et quelques peintures. bete() rend (boîtes, pose).
Repris de maquettes/zombies_28dec/programmes/animaux.py (planche gardée par le propriétaire), avec en plus ce qu'il faut au jeu : pour chacun des
cinq morceaux qui s'abîment (tête, quatre pattes), les boîtes de chaque état (b.cond), écrites dans le mod par fabriquer_animaux.py.
"""
from outils3 import *

# ------------------------------------------------------------------------------------------------ morceaux et états (jumeaux de MorceauxAnimal.java)
TETE, PATTES, CORPS = 0, ("AVD", "AVG", "ARD", "ARG"), 5            # morceau d'une patte : 1 + sa place dans PATTES
INTACT, OS_NU, PARTI = 0, 2, 3
M_INTACT, M_OS, M_LA, M_PARTI = 0b0011, 0b0100, 0b0111, 0b1000       # un bit par état où la boîte se dessine
ANIMES = ["acorps", "acou", "atete", "amach", "aqueue"] + [f"a{k}{p}" for p in PATTES for k in ("h", "b")]
DEPART = {}                                                        # état de départ du dernier animal fabriqué


def etat_de(e, m):
    return e >> (2 * m) & 3


def visible(b, e):
    c = getattr(b, "cond", None)
    return c is None or bool(c[1] >> etat_de(e, c[0]) & 1)


def marquer(L, m, masque):
    for b in L:
        b.cond = (m, masque)
    return L

for _n in ("acorps", "acou", "atete", "amach", "aqueue") + tuple(f"a{k}{c}" for k in ("hAV", "bAV", "hAR", "bAR") for c in "DG"):
    OS[_n] = (None, (0, 0, 0))


def squelette(corps, pattes, cou, garrot=0.):
    """Pose les os d'un quadrupède. corps (l, h, L), pattes (haut, bas, épaisseur), cou (l, long, p) ; l'avant est vers -z."""
    w, h, l = corps
    ph, pb, ep = pattes[:3]
    OS["acorps"] = (None, (0, SOL - ph - pb - h + 1.2, 0))
    OS["acou"] = ("acorps", (0, h * .34 - garrot, -l / 2 + cou[2] * .45))
    OS["atete"] = ("acou", (0, -cou[1] + .6, 0))
    OS["amach"] = ("atete", (0, 0, 0))
    OS["aqueue"] = ("acorps", (0, .6, l / 2 - .2))
    for c, s in (("D", -1), ("G", 1)):
        for k, zz in (("AV", -l / 2 + ep / 2 + .5), ("AR", l / 2 - ep / 2 - .5)):
            OS[f"ah{k}{c}"] = ("acorps", (s * (w / 2 - ep / 2 - .05), h - 1.2, zz))
            OS[f"ab{k}{c}"] = (f"ah{k}{c}", (0, ph, 0))


# ------------------------------------------------------------------------------------------------ peintures
def pelage(t, col, g, long=.5, sale=.5, pelade=.5, laine=False):
    """Poil : mèches, crasse, plaques de peau nue. laine : toison en boules."""
    col = np.asarray(col, np.float32)
    for z in t.zones:
        n1, n2, n3 = frac(z, g, .4, .4, 3), frac(z, g + 1, 5.5, 1.1, 2), frac(z, g + 2, 1.5, 1.5, 3)
        z.c[:] = col
        if laine:
            b = frac(z, g + 5, 1.7, 1.7, 2, .4)
            z.c *= (1 + .3 * n1 + .5 * b)[..., None]; z.r += .5 * b
            z.fonce(doux(-.04, -.16, b), .8)
        else:
            z.c *= (1 + .45 * n1 + .9 * long * n2 + .2 * n3)[..., None]; z.r += .2 * long * n2
        z.pose(doux(.07, .24, frac(z, g + 3, .6, .6, 4)), c255(52, 40, 30), sale * .8)
        if pelade:
            p = doux(.15, .21, frac(z, g + 4, .7, .7, 3))
            z.pose(p, c255(122, 106, 100), .7 * pelade)
    return t


def corne_p(col, g, anneaux=.6):
    def f(t):
        os2(t, g, .5, .35, .2)
        for z in t.zones:
            z.c = z.c * .25 + c255(*col) * .8 * (1 + .6 * frac(z, g, 2, 2, 2))[..., None]
            z.fonce((np.abs((z.y / anneaux) % 1 - .5) < .14) * 1., .68)
    return f


def _cotes_flanc(g, h, l, cote):
    """Côtes à jour vues de côté : arcs un peu penchés, vides entre eux."""
    t = nu(.5, h, l)
    os2(t, g, .65, 0, .3)
    z = t.tour
    u = np.where(cote > 0, z.s - (t.d + t.w), t.d - z.s)                      # 0 devant, l derrière
    uu = u + .22 * (z.y - h / 2) + .12 * frac(z, g + 1, .5, .5, 2)
    v = ((uu / 1.25) % 1 - .5) / .23
    m = (np.abs(v) < 1) & (z.y > .2)
    z.c *= (.62 + .5 * np.sqrt(np.clip(1 - np.clip(np.abs(v + .25), 0, 1) ** 2, 0, 1)))[..., None]
    z.r += .22 * np.sqrt(np.clip(1 - np.clip(np.abs(v), 0, 1) ** 2, 0, 1)) * m
    m |= (z.y < .55)                                                           # la colonne, en haut
    z.pose(doux(.05, .2, frac(z, g + 9, .9, .9, 4)), SANG, .55)
    z.a = np.where(m, 1, 0)
    return t


def bete(g, corps, pattes, cou, tete_, museau, robe, *, marques=None, tete_p=None, laine=False, queue=(1.5, 4., 1.5, .5), oreilles=(1.5, 2.5, .75, .5, "cote"), flanc=(.52, .46, .31, .36),
         cote=1, crane=1., os_patte="bARG", garrot=0., machoire_=.12, P=None, sale=.5, museau_c=None, sabot=(40, 34, 30), dents=True, yeux=(255, 214, 120), cou_p=None, pelade=.5):
    """Un quadrupède zombie. cote : +1 ou -1, le côté où l'on voit les côtes, le crâne et la patte à l'os (celui montré sur la planche)."""
    w, h, l = corps
    ph, pb, ep = pattes[:3]
    epb = pattes[3] if len(pattes) > 3 else ep * .8
    squelette(corps, pattes, cou, garrot)
    B = []
    fx = lambda z, k: dx(z, cote * (w / 2 + l * k))                             # distance le long du flanc montré

    # corps : poil, trou dans le flanc
    t = nu(w, h, l)
    robe(t)
    if marques:
        marques(t)
    z = t.tour
    for q in t.zones:
        q.pose(doux(h * .55, h * 1.15, q.y + 1.5 * frac(q, g + 20, .6, .6, 3)) if q.boucle else 0 * q.a, c255(50, 38, 30), .55)
    if flanc:
        k, ky, rx, ry = flanc
        tr = lambda e: (np.hypot(fx(z, k) / (l * rx * e), (z.y - h * ky) / (h * ry * e)) + 1.1 * frac(z, g + 21, .7, .7, 3)) < .92
        m = tr(1.)
        d = champ(m, True)
        n = frac(z, g + 22, 2, 2, 3)
        z.pose(doux(-.75, -.2, d + n * .4) * ~m, c255(92, 34, 30), .95)
        z.pose(doux(-.24, -.02, d + n * .15) * ~m, c255(34, 11, 12), .9)
        sang2(z, coulures(z, cote * (w / 2 + l * k) - l * rx * .8, cote * (w / 2 + l * k) + l * rx * .8, h * (ky + ry * .7), h * .35, 7, g + 23, .17) * ~m, .85, True)
        z.a = np.where(m, 0, z.a)
    B.append(Bt("acorps", -t.w / 2, 0, -t.d / 2, t.w, t.h, t.d, fin(t), TOUT, nom="corps"))
    if flanc:
        fc = GAUCHE if cote > 0 else DROITE
        hh, ll = h * ry * 2 + 1.2, l * rx * 2 + 1.5
        zc = l * k - l / 2                                                      # milieu du trou, le long du corps
        c = _cotes_flanc(g + 30, hh, ll, cote)
        B.append(Bt("acorps", cote * (w / 2 - .45) - .25, h * ky - hh / 2, zc - ll / 2, c.w, c.h, c.d, fin(c), fc, nom="cotes", loin=False))
        dd = coeur_t(.5, hh + .6, ll + .6, g + 31)
        B.append(Bt("acorps", cote * (w / 2 - 1.5) - .25, h * ky - hh / 2 - .3, zc - ll / 2 - .3, dd.w, dd.h, dd.d, fin(dd), fc, nom="dedans", loin=False))

    # cou
    cw, cl, cd = cou
    t = nu(cw, cl + 1.5, cd)
    (cou_p or robe)(t)
    griffures(t, cote * (cw / 2 + cd / 2), cl * .3, cl * .5, g + 40, .3, 3, .5)
    B.append(Bt("acou", -t.w / 2, -cl, -t.d / 2, t.w, t.h, t.d, fin(t), COTES, nom="cou"))
    # tête partie : le cou est tranché, une vertèbre dépasse
    t = nu(cw - .15, 1., cd - .15); muscle2(t, g + 41)
    t.dessus.pose(ellipse(t.dessus, 0, -t.d / 2, cw * .26, cd * .26, 0, .3), c255(30, 9, 10), .9)
    v = nu(min(1.4, cw * .4), 1.5, min(1.4, cd * .4)); os2(v, g + 42, .6, .3, .6)
    B += marquer([Bt("acou", -t.w / 2, -cl - .35, -t.d / 2, t.w, t.h, t.d, fin(t), COTES | DESSUS, nom="moignon cou"),
                  Bt("acou", -v.w / 2, -cl - 1.3, -v.d / 2 + cd * .12, v.w, v.h, v.d, fin(v), COTES | DESSUS, nom="vertebre")], TETE, M_PARTI)

    # tête : os dessous, poil dessus ; le poil manque du côté montré
    tw, th, tl = tete_
    b, p = nu(tw, th, tl), nu(tw, th, tl)
    os2(b, g + 50, .7, 0, .3)
    (tete_p or robe)(p)
    def reste(q):
        if q.boucle:
            return ~((np.hypot(fx2(q, .42) / (tl * .62 * crane), (q.y - th * .36) / (th * .62 * crane)) + 1.2 * frac(q, g + 51, .8, .8, 3)) < .9)
        return (q.x * cote < .3 + 1.6 * frac(q, g + 52, .7, .7, 3)) if q is p.dessus or q is b.dessus else np.ones(q.a.shape, bool)
    fx2 = lambda q, k: dx(q, cote * (tw / 2 + tl * k))
    if crane:
        mu = nu(tw, th, tl); muscle2(mu, g + 53)
        for zz, mm in zip(b.zones, mu.zones):
            r = champ(reste(zz), zz.boucle)
            a = doux(-.5, -.15, r + .5 * frac(zz, g + 54, 1.4, 1.4, 3))
            zz.c = zz.c * (1 - a[..., None]) + mm.c * a[..., None]
        couvrir(b, p, reste, .17, .6)
    else:
        b = p
    z = b.tour
    for s in (-1, 1):                                                           # orbites, sur les côtés de la tête
        nu_ = crane and s == cote
        e = ellipse(z, s * (tw / 2 + tl * .40), th * .36, 1.05 if nu_ else .8, .9 if nu_ else .62, 0, .15)
        z.pose(e, c255(14, 6, 7)); z.r -= .3 * e
        z.fonce(ellipse(z, s * (tw / 2 + tl * .40), th * .36, 1.7, 1.4, 0, .8) * (1 - e), .6)
    B += marquer([Bt("atete", -b.w / 2, -th * .62, -tl + tl * .22, b.w, b.h, b.d, fin(b), TOUT & ~ARRIERE, nom="tete")], TETE, M_INTACT)
    # la même tête, le poil parti partout (état « os ») : crâne nu, lambeaux de chair, les deux orbites creuses
    n = nu(tw, th, tl); os2(n, g + 55, .7, 0, .3)
    mu = nu(tw, th, tl); muscle2(mu, g + 56)
    for zz, mm in zip(n.zones, mu.zones):
        a = doux(.10, .22, frac(zz, g + 57, 1.1, 1.1, 3))
        zz.c = zz.c * (1 - a[..., None]) + mm.c * a[..., None]
        zz.pose(doux(.12, .3, frac(zz, g + 58, .5, .5, 3)), SANG, .5)
    z = n.tour
    for s in (-1, 1):
        e = ellipse(z, s * (tw / 2 + tl * .40), th * .36, 1.05, .9, 0, .15)
        z.pose(e, c255(14, 6, 7)); z.r -= .3 * e
        z.fonce(ellipse(z, s * (tw / 2 + tl * .40), th * .36, 1.7, 1.4, 0, .8) * (1 - e), .6)
    B += marquer([Bt("atete", -n.w / 2, -th * .62, -tl + tl * .22, n.w, n.h, n.d, fin(n), TOUT & ~ARRIERE, nom="tete nue")], TETE, M_OS)
    for s in (-1, 1):
        if yeux:
            B.append(plan_lueur("atete", s * (tw / 2 + .02) - (.01 if s < 0 else 0), -th * .62 + th * .36 - .5, -tl + tl * .22 + tl * .40 - .5, 1., 1., [(.5, .5, 1)], yeux, GAUCHE if s > 0 else DROITE))
            B[-1].loin = False

    # museau et mâchoire
    mw, mh, ml = museau
    z0 = -tl + tl * .22
    t = nu(mw, mh, ml)
    (tete_p or robe)(t)
    z = t.tour
    if museau_c is not None:
        for q in t.zones:
            q.pose(np.ones_like(q.a), c255(*museau_c), .9); q.c *= (1 + .5 * frac(q, g + 60, 1.5, 1.5, 3))[..., None]
    z.pose(rect(z, -mw * .32, .15, mw * .32, mh * .42, .05, .2), c255(26, 20, 20)); t.dessus.pose((t.dessus.y > -ml * .3) * 1., c255(30, 24, 24), .8)       # truffe
    sang2(z, (z.y > mh * .55 + .5 * frac(z, g + 61, 1, 1, 3)) * 1., .8)
    if dents:                                                                   # babines parties du côté montré : les dents
        xs = fx_m = dx(z, cote * (mw / 2 + ml * .5))
        d = (np.abs(xs) < ml * .46) & (z.y > mh - .95)
        z.c = np.where(d[..., None], np.where((np.abs((xs / .5) % 1 - .5) < .36)[..., None] & (z.y > mh - .8)[..., None], OS_C * .92, c255(66, 24, 24)), z.c)
    B.append(Bt("atete", -t.w / 2, -th * .62 + th - mh - .25, z0 - ml, t.w, t.h, t.d, fin(t), TOUT & ~ARRIERE, nom="museau"))
    t = nu(mw - .5, 1.25, ml + tl * .3)
    (tete_p or robe)(t)
    z = t.tour
    if museau_c is not None:
        for q in t.zones:
            q.pose(np.ones_like(q.a), c255(*museau_c), .85)
    z.pose((z.y < .5) * 1., c255(70, 26, 26), .9)
    dn = (np.abs((z.s / .5) % 1 - .5) < .34) & (z.y < .5) & (np.abs(dx(z, 0)) < mw / 2 + ml * .55)
    z.c = np.where(dn[..., None], OS_C * .9, z.c)
    z.a = np.where((z.y < .5) & ~dn, 0, z.a)
    t.dessus.c[:] = c255(60, 22, 22)
    B.append(Bt("amach", -t.w / 2, 0, -t.d, t.w, t.h, t.d, fin(t), AVANT | DROITE | GAUCHE | DESSOUS | DESSUS, nom="machoire", loin=False))
    OS["amach"] = ("atete", (0, -th * .62 + th - .15, z0 + tl * .3))

    # oreilles
    if oreilles:
        ow, oh, od, an, genre = oreilles
        for s in (-1, 1):
            t = nu(ow, oh, od)
            (tete_p or robe)(t)
            t.tour.pose(ellipse(t.tour, 0, oh * .55, ow * .3, oh * .36), c255(96, 60, 58), .8)
            if s == cote:
                t.tour.a = np.where((t.tour.y < oh * .45 + .8 * frac(t.tour, g + 70, 1.5, .2, 2)) & (np.abs(t.tour.x) < 4), 0, t.tour.a)       # oreille déchirée
            if genre == "cote":
                B.append(Bt("atete", s * tw / 2 - ow / 2, -th * .62 - oh + 1.2, tl * .22 - od - .6, t.w, t.h, t.d, fin(t), AVANT | ARRIERE | DESSUS, r=(-.2, 0, s * (an + 1.0)), piv=(s * tw / 2, -th * .62 + 1.2, tl * .22 - od / 2 - .6), nom="oreille", loin=False))
            else:
                B.append(Bt("atete", s * (tw / 2 - ow / 2 - .1) - ow / 2, -th * .62 - oh + .5, tl * .22 - od - .3, t.w, t.h, t.d, fin(t), AVANT | ARRIERE | (DROITE if s < 0 else GAUCHE), r=(-.1, 0, s * an), piv=(s * (tw / 2 - ow / 2), -th * .62 + .5, tl * .22 - od / 2), nom="oreille", loin=False))

    # pattes : le haut ne change pas ; le bas existe en poil, à l'os (la patte est cassée) et en moignon (elle est partie)
    depart = 0
    for c, s in (("D", -1), ("G", 1)):
        for k in ("AV", "AR"):
            nom = f"b{k}{c}"
            m = 1 + PATTES.index(k + c)
            t = nu(ep, ph + .8, ep)
            robe(t)
            for q in t.zones:
                q.pose(doux(ph * .2, ph * 1.3, q.y + frac(q, g + 80, .8, .8, 3)) if q.boucle else 0 * q.a, c255(50, 38, 30), .5)
            B.append(Bt(f"ah{k}{c}", -t.w / 2, -.4, -t.d / 2, t.w, t.h, t.d, fin(t), COTES, nom="patte"))
            go = g + 90 if nom == os_patte else g + 180 + 9 * m                 # la patte à l'os de la planche garde son dessin
            L = os_nus("a" + nom, go, pb, epb + .4, deux=False)
            t = nu(epb + .5, 1.3, epb + .7)
            dur(t, c255(*sabot), go + 1, .6, .3, .4)
            L.append(Bt("a" + nom, -t.w / 2, pb - 1.4, -t.d / 2 - .1, t.w, t.h, t.d, fin(t), COTES | DESSUS, nom="sabot"))
            B += marquer(L, m, M_OS)
            t = nu(epb, pb, epb)
            robe(t)
            for q in t.zones:
                if q.boucle:
                    q.pose(doux(0, pb * .9, q.y + frac(q, g + 81, .8, .8, 3)), c255(50, 38, 30), .6)
                    sb = q.y > pb - 1.3
                    q.c = np.where(sb[..., None], c255(*sabot) * (1 + .5 * frac(q, g + 82, 2, 2, 2))[..., None], q.c)
                    q.fonce(np.exp(-((q.y - pb + 1.3) / .08) ** 2), .5)
            B += marquer([Bt("a" + nom, -t.w / 2, -.2, -t.d / 2, t.w, t.h, t.d, fin(t), COTES | DESSOUS, nom="bas de patte")], m, M_INTACT)
            B += marquer(moignon(f"ah{k}{c}", g + 140 + 9 * m, ph + .15, ph + 1.3, max(.6, ep * .36), ep + .35), m, M_PARTI)
            if nom == os_patte:
                depart |= OS_NU << (2 * m)
    DEPART["etat0"] = depart
    # queue
    if queue:
        qw, ql, qd, an = queue
        t = nu(qw, ql, qd)
        robe(t)
        B.append(Bt("aqueue", -t.w / 2, 0, -t.d / 2, t.w, t.h, t.d, fin(t), COTES | DESSOUS, r=(an, 0, 0), piv=(0, 0, 0), nom="queue"))
    pose_ = {"acou": (.75, 0, 0), "atete": (-.45, 0, 0), "amach": (machoire_, 0, 0), "ahAVD": (-.18, 0, 0), "abAVD": (.12, 0, 0), "ahAVG": (.14, 0, 0), "abAVG": (.05, 0, 0),
             "ahARD": (.16, 0, 0), "abARD": (-.05, 0, 0), "ahARG": (-.22, 0, 0), "abARG": (.30, 0, 0)}
    pose_.update(P or {})
    return B, pose_


def a_terre(B, P):
    """Le pied le plus bas touche le sol."""
    bas = max(max(o[1], o[1] + a[1], o[1] + b[1], o[1] + a[1] + b[1]) for o, a, b, *_ in surfaces(B, P))
    p = tuple(P.get("acorps", (0, 0, 0))) + (0, 0, 0)
    return {**P, "acorps": (*p[:3], p[3], p[4] + SOL - bas, p[5])}


def sur_tete(B, x, y, z, w, h, d, peint, faces=COTES | DESSUS, nom="corne", **k):
    t = nu(w, h, d)
    peint(t)
    B.append(Bt("atete", x, y, z, t.w, t.h, t.d, fin(t), faces, nom=nom, **k))


# ================================================================================================ les animaux
def chevre():
    g = 41000
    robe = lambda t: pelage(t, c255(206, 198, 178), g, .6, .6)
    def marques(t):
        z = t.tour
        z.pose(doux(.0, .2, frac(z, g + 5, .25, .3, 2)), c255(120, 92, 66), .8)
    B, P = bete(g, (5.5, 6., 11.), (4.75, 4.75, 1.75, 1.4), (3., 4.5, 3.), (4., 4.25, 5.), (2.75, 2.75, 2.75), robe, marques=marques, queue=(1.5, 2.5, 1., -2.3), oreilles=(1.25, 2.6, .5, .55, "cote"), os_patte="bAVG")
    th, tl = 4.25, 5.
    for s in (-1, 1):
        sur_tete(B, s * 1.1 - .45, -th * .62 - 3.2, tl * .22 - 2.2, .875, 3.5, .875, corne_p((84, 74, 62), g + 7), r=(-.75, 0, s * .25), piv=(s * 1.1, -th * .62 + .2, tl * .22 - 1.7))
    t = nu(1.25, 2.4, .5); pelage(t, c255(180, 170, 150), g + 8, 1.2, .7, 0)
    t.tour.a = np.where(bas_lambeaux(t.tour, 1.6, g + 9, .7, fils=4, larg=2), t.tour.a, 0)
    B.append(Bt("amach", -.6, .8, -2.6, t.w, t.h, t.d, fin(t), AVANT | ARRIERE, nom="barbiche", loin=False))
    return B, P


def bouc():
    g = 42000
    robe = lambda t: pelage(t, c255(70, 56, 46), g, 1.2, .5)
    def marques(t):
        z = t.tour
        z.pose(doux(2.2, .2, z.y) * (np.abs(dx(z, 0)) > 3.3), c255(34, 28, 26), .8)
    B, P = bete(g, (6.75, 7.5, 13.), (5.25, 5.25, 2.25, 1.75), (4.25, 5., 4.75), (4.75, 5., 5.75), (3.25, 3., 3.), robe, marques=marques, queue=(1.75, 3., 1.25, -2.4), oreilles=(1.4, 2.8, .5, .6, "cote"),
                 flanc=(.55, .46, .29, .36), P={"acou": (.95, 0, 0), "atete": (-.25, 0, .12), "ahAVG": (-.3, 0, 0), "abAVG": (.5, 0, 0), "ahAVD": (.12, 0, 0)}, machoire_=.15)
    th, tl = 5., 5.75
    for s in (-1, 1):                                                           # grandes cornes en arrière, en trois morceaux
        pv = (s * 1.4, -th * .62 + .3, tl * .22 - 1.9)
        sur_tete(B, s * 1.4 - .625, -th * .62 - 4.2, tl * .22 - 2.5, 1.25, 4.6, 1.25, corne_p((60, 52, 44), g + 7), COTES, r=(-.45, 0, s * .22), piv=pv)
        sur_tete(B, s * 2.5 - .5, -th * .62 - 7.6, tl * .22 + .1, 1., 5., 1., corne_p((60, 52, 44), g + 8), COTES | DESSUS, r=(-1.45, 0, s * .34), piv=(s * 2.5, -th * .62 - 2.9, tl * .22 + .6))
    t = nu(2., 4.4, .75); pelage(t, c255(52, 42, 36), g + 8, 1.6, .6, 0)
    t.tour.a = np.where(bas_lambeaux(t.tour, 3.2, g + 9, 1.1, fils=6, larg=3), t.tour.a, 0)
    B.append(Bt("amach", -1., 1., -3., t.w, t.h, t.d, fin(t), AVANT | ARRIERE, nom="barbe"))
    t = nu(2., 4.6, 5.); pelage(t, c255(48, 40, 34), g + 10, 1.8, .5, 0)                # crinière du cou
    B.append(Bt("acou", -1., -5.4, 1.4, t.w, t.h, t.d, fin(t), DROITE | GAUCHE | ARRIERE | DESSUS, nom="criniere"))
    return B, P


def mouton():
    g = 43000
    laine = lambda t: pelage(t, c255(196, 190, 172), g, .5, .7, .4, laine=True)
    noir = lambda t: pelage(t, c255(46, 40, 38), g + 1, .4, .4, 0)
    B, P = bete(g, (8.5, 8., 12.5), (3.6, 3.6, 2., 1.6), (4.75, 3.2, 4.5), (4.5, 4.75, 5.25), (3.25, 3., 2.5), noir, tete_p=noir, cou_p=laine, queue=(2., 2.6, 1.5, .25), oreilles=(1.5, 2.4, .6, 1.1, "cote"),
                 flanc=(.56, .48, .28, .36), os_patte="bAVG", P={"acou": (1.0, 0, 0), "atete": (-.5, 0, -.1)})
    return B, P, laine


def gazelle():
    g = 44000
    fauve = c255(196, 150, 92)
    robe = lambda t: pelage(t, fauve, g, .3, .4, .4)
    def marques(t):
        z = t.tour
        z.pose(doux(t.h * .56, t.h * .64, z.y), c255(226, 218, 200), .95)                 # ventre blanc
        z.pose((np.abs(z.y - t.h * .56) < .55) * (np.abs(dx(z, 0)) > 2.4) * 1., c255(52, 36, 28), .9)       # bande sombre du flanc
        z.pose((np.abs(dx(z, 15.5)) < 2.6) * (z.y < t.h * .7), c255(230, 224, 210), .9)   # croupe blanche
    B, P = bete(g, (4.5, 5.5, 11.), (6.5, 6.75, 1.5, 1.1), (2.5, 7., 2.75), (3.25, 3.75, 4.5), (2.25, 2.25, 2.5), robe, marques=marques, queue=(1., 2.6, .75, .3), oreilles=(1., 2.8, .5, .45, "cote"),
                 flanc=(.52, .44, .30, .38), P={"acou": (.30, 0, 0), "atete": (-.05, 0, 0), "ahAVD": (-.3, 0, 0), "abAVD": (.4, 0, 0)}, sabot=(30, 26, 24))
    th, tl = 3.75, 4.5
    for s in (-1, 1):                                                           # cornes en lyre, annelées
        sur_tete(B, s * .9 - .31, -th * .62 - 4.6, tl * .22 - 1.9, .625, 5., .625, corne_p((40, 34, 30), g + 7, .5), COTES, r=(-.35, 0, s * .22), piv=(s * .9, -th * .62 + .2, tl * .22 - 1.6))
        sur_tete(B, s * 1.95 - .25, -th * .62 - 8.1, tl * .22 - .3, .5, 3.8, .5, corne_p((40, 34, 30), g + 8, .5), r=(.15, 0, s * -.12), piv=(s * 1.95, -th * .62 - 4.4, tl * .22))
    return B, P


def cerf():
    g = 45000
    robe = lambda t: pelage(t, c255(128, 88, 56), g, .5, .5)
    def marques(t):
        z = t.tour
        z.pose(doux(t.h * .62, t.h * .8, z.y), c255(170, 140, 104), .7)
        z.pose((np.abs(dx(z, 23.)) < 3.2) * (z.y < t.h * .75), c255(214, 200, 170), .85)
    B, P = bete(g, (7., 8.5, 16.), (7.25, 7.5, 2.4, 1.7), (4., 8., 4.75), (4.5, 5., 6.), (3., 3., 4.), robe, marques=marques, queue=(1.75, 2.6, 1., .3), oreilles=(1.5, 3., .6, .7, "cote"),
                 flanc=(.50, .45, .27, .36), P={"acou": (.42, 0, 0), "atete": (-.12, 0, -.08)})
    th, tl = 5., 6.
    def bois(t):
        z = t.tour
        z.c[:] = c255(176, 150, 110); z.c *= (1 + .7 * frac(z, g + 7, 1.5, 3, 3))[..., None]
        P_ = [((-2.6, 9.), (-1.9, 6.2), .75), ((-1.9, 6.2), (-.4, 3.4), .65), ((-.4, 3.4), (.2, .4), .5), ((-2.4, 8.), (.9, 7.2), .5), ((-1.8, 6.), (1.6, 4.6), .5), ((-.5, 3.6), (2.4, 2.2), .45), ((-1.1, 4.8), (-2.6, 2.6), .45)]
        m = np.zeros(z.a.shape, bool)
        for (a, b, e) in P_:
            m |= trait(z, a[0] * 1.3, a[1] * 1.3, b[0] * 1.3, b[1] * 1.3, e * 1.7) > .5
        z.pose(doux(.1, .22, frac(z, g + 8, 1, 1, 3)), c255(84, 40, 30), .6)
        z.a = np.where(m & (np.abs(z.x) < 4.1), 1, 0)
    for s in (-1, 1):
        t = nu(8., 12., .5)
        bois(t)
        im = fin(t)
        if s < 0:                                                               # le pied du bois (bas de l'image, côté x petit) va du côté du crâne, jamais dehors
            im[AVANT] = im[AVANT][:, ::-1].copy()
        im[ARRIERE] = im[AVANT][:, ::-1].copy()
        # le pied est au pivot, enfoncé d'un demi-point dans le crâne : quelle que soit l'inclinaison, le bois tient à la tête
        B.append(Bt("atete", s * 4.4 - 4., -th * .62 - 11.1, tl * .22 - 1.7, t.w, t.h, t.d, im, AVANT | ARRIERE, r=(-.25, s * -.55, s * .16), piv=(s * 1.02, -th * .62 + .5, tl * .22 - 1.45), nom="bois"))
    return B, P


def chien():
    g = 46000
    feu, noir = c255(168, 116, 62), c255(40, 34, 32)
    robe = lambda t: pelage(t, feu, g, .7, .5)
    def marques(t):
        z = t.tour
        z.pose(doux(t.h * .52, t.h * .2, z.y + 1.4 * frac(z, g + 5, .4, .4, 2)), noir, .92)      # manteau noir
    def tp(t):
        robe(t)
        for q in t.zones:
            q.pose((q.y < 1.6) if q.boucle else np.ones(q.a.shape, bool), noir, .85)
    B, P = bete(g, (5., 5.5, 12.), (4., 4.25, 1.75, 1.4), (3.5, 3.4, 3.5), (5., 4.5, 5.), (2.75, 2.5, 3.75), robe, marques=marques, tete_p=tp, queue=(1.5, 6., 1.5, .55), oreilles=(1.6, 3., .6, .12, "haut"),
                 flanc=(.55, .48, .28, .36), P={"acou": (1.0, 0, 0), "atete": (-.55, 0, .1), "amach": (.13, 0, 0)}, museau_c=(44, 36, 34), sabot=(36, 30, 28))
    t = nu(4., 1.1, 4.); dur(t, c255(176, 34, 30), g + 9, .5, .3, .3)                       # collier rouge et médaille
    B.append(Bt("acou", -2., -1.9, -2., t.w, t.h, t.d, fin(t), COTES, nom="collier"))
    t = nu(.9, .9, .25); dur(t, c255(214, 180, 70), g + 10, .3, .3, .8)
    B.append(Bt("acou", -.45, -.9, -2.25, t.w, t.h, t.d, fin(t), AVANT, nom="medaille", loin=False))
    return B, P


def loup():
    g = 47000
    robe = lambda t: pelage(t, c255(122, 122, 120), g, 1.1, .5)
    def marques(t):
        z = t.tour
        z.pose(doux(t.h * .45, t.h * .1, z.y + 1.4 * frac(z, g + 5, .4, .4, 2)), c255(60, 60, 62), .8)
        z.pose(doux(t.h * .7, t.h * .9, z.y), c255(176, 172, 160), .7)
    B, P = bete(g, (6.25, 6.75, 14.), (4.75, 5., 2.1, 1.6), (4.75, 4., 5.), (5.5, 5., 5.75), (2.75, 2.5, 5.5), robe, marques=marques, queue=(2.5, 8., 2.5, .28), oreilles=(1.9, 3.2, .6, .15, "haut"),
                 flanc=(.56, .48, .27, .36), garrot=-.6, P={"acou": (1.2, 0, 0), "atete": (-.75, 0, 0), "amach": (.13, 0, 0), "ahAVG": (-.35, 0, 0), "abAVG": (.25, 0, 0), "ahARD": (.3, 0, 0)}, sabot=(30, 28, 28), museau_c=(96, 94, 92))
    t = nu(7., 6.5, 5.); pelage(t, c255(104, 104, 104), g + 8, 1.8, .5, .3)                 # poitrail en fourrure
    t.tour.a = np.where(bas_lambeaux(t.tour, 5.2, g + 9, 1.2, fils=6, larg=14), t.tour.a, 0)
    B.append(Bt("acorps", -3.5, -.6, -8., t.w, t.h, t.d, fin(t), COTES | DESSUS, nom="poitrail"))
    return B, P


def sanglier():
    g = 48000
    robe = lambda t: pelage(t, c255(62, 50, 42), g, 1.5, .6, .35)
    B, P = bete(g, (8., 9., 14.), (3.5, 3.4, 2.4, 1.8), (6.5, 2.6, 5.5), (6., 6.5, 6.), (3.75, 3.6, 5.), robe, queue=(.75, 3.5, .75, .2), oreilles=(1.8, 2.2, .6, .2, "haut"),
                 flanc=(.56, .48, .28, .36), garrot=-1.2, P={"acou": (1.45, 0, 0), "atete": (-.95, 0, 0), "amach": (.13, 0, 0)}, museau_c=(84, 64, 58), sabot=(26, 22, 20))
    th, tl, mh, ml = 6.5, 6., 3.6, 5.
    for s in (-1, 1):                                                           # défenses
        sur_tete(B, s * 1.9 - .3, -th * .62 + th - 3.4, -tl + tl * .22 - ml * .62, .625, 2.6, .625, lambda t: os2(t, g + 7, .5, .4, .3), COTES | DESSUS, r=(.35, 0, s * .45), piv=(s * 1.9, -th * .62 + th - .8, -tl + tl * .22 - ml * .5))
    t = nu(4.5, 3.8, 1.); dur(t, c255(110, 76, 70), g + 8, .5, .2, .3)                        # groin
    for s in (-1, 1):
        t.tour.pose(ellipse(t.tour, s * .7, 1.9, .4, .6), c255(26, 14, 14))
    B.append(Bt("atete", -2.25, -th * .62 + th - mh - .35, -tl + tl * .22 - ml - .6, t.w, t.h, t.d, fin(t), TOUT & ~ARRIERE, nom="groin"))
    t = nu(1.5, 2.6, 12.); pelage(t, c255(34, 28, 24), g + 9, 2., .4, 0)                    # crête de soies
    t.tour.a = np.where(t.tour.y > .9 + 1.6 * np.abs(frac(t.tour, g + 10, 2.5, .1, 2)), t.tour.a, 0)
    B.append(Bt("acorps", -.75, -2.2, -8.5, t.w, t.h, t.d, fin(t), DROITE | GAUCHE, nom="crete"))
    return B, P


def vache():
    g = 49000
    def robe(t):
        pelage(t, c255(224, 218, 204), g, .3, .5, .4)
        for z in t.zones:
            z.pose(doux(.02, .06, frac(z, g + 5, .16, .2, 2)), c255(34, 30, 30), .95)
    B, P = bete(g, (10., 10., 18.), (5.5, 5.25, 3., 2.4), (5.5, 4.5, 5.5), (6., 6.5, 7.), (5., 4.25, 3.5), robe, queue=(1., 9., 1., .15), oreilles=(2.2, 1.5, .75, 1.3, "cote"),
                 flanc=(.52, .46, .25, .34), P={"acou": (1.05, 0, 0), "atete": (-.6, 0, .08), "amach": (.14, 0, 0)}, museau_c=(196, 140, 136), sabot=(40, 34, 30))
    th, tl = 6.5, 7.
    for s in (-1, 1):
        sur_tete(B, s * 2.6 - .5, -th * .62 - 2.6, tl * .22 - 2.1, 1., 3.4, 1., corne_p((206, 196, 170), g + 7, 9.), r=(0, 0, s * 1.0), piv=(s * 2.6, -th * .62 + .6, tl * .22 - 1.6))
    t = nu(4.5, 2.5, 4.5); dur(t, c255(196, 140, 136), g + 8, .5, .1, .2)                     # pis
    B.append(Bt("acorps", -2.25, 9.6, 2.5, t.w, t.h, t.d, fin(t), COTES | DESSOUS, nom="pis"))
    return B, P


ANIMAUX = [("La Chèvre", chevre, "Petite, claire, petites cornes, barbiche", 62), ("Le Bouc", bouc, "Sombre, grandes cornes en arrière, barbe", 70), ("Le Mouton", mouton, "Rond, toison sale, tête noire", 55),
           ("La Gazelle", gazelle, "Fine, hautes pattes, cornes en lyre", 72), ("Le Cerf", cerf, "Grand, bois larges", 100), ("Le Chien", chien, "Berger noir et feu, collier rouge", 52),
           ("Le Loup", loup, "Gris, tête basse, grosse queue", 62), ("Le Sanglier", sanglier, "Trapu, noir, défenses, crête de soies", 60), ("La Vache", vache, "Très grosse, taches noires, pis", 84)]


def fabriquer(f):
    """Un animal prêt pour le jeu : (boîtes, pose au sol, état de départ). Ombres cuites trois fois : l'animal tel qu'il arrive, puis les pièces
    de l'autre état de chaque morceau (tête à nu, bas de patte en poil ou à l'os), puis les moignons (tête et pattes parties)."""
    r = f()
    B, P = r[0], r[1]
    e0 = DEPART["etat0"]
    if len(r) > 2:                                                              # le mouton : corps et haut des pattes en laine
        laine = r[2]
        for b in B:
            if b.nom in ("corps", "patte", "queue"):
                t = nu(*[b.b[3], b.b[4], b.b[5]]); laine(t)
                im = fin(t)
                for k in im:
                    if b.nom == "corps":
                        a = b.img[k][..., 3:4]
                        trou = (a < .5) | (b.img[k][..., 0:1] < .25) & (b.img[k][..., 1:2] < .12)
                        im[k] = np.where(trou, b.img[k], im[k])
                b.img = im
    for b in B:                                                                 # ce qui tient à la tête part avec elle ; crâne nu : plus d'oreilles
        if b.os in ("atete", "amach") and getattr(b, "cond", None) is None:
            b.cond = (TETE, M_INTACT if b.nom == "oreille" else M_LA)
    B0 = [b for b in B if visible(b, e0)]
    P = a_terre(B0, P)
    cuire(B0, pose=P)
    autre = OS_NU << (2 * TETE)
    for m in range(1, 5):
        autre |= (INTACT if etat_de(e0, m) == OS_NU else OS_NU) << (2 * m)
    B1 = [b for b in B if visible(b, autre)]
    communs = [b for b in B1 if any(b is x for x in B0)]
    cuire(B1, deja=communs, pose=P)
    partis = sum(PARTI << (2 * m) for m in range(5))
    B2 = [b for b in B if visible(b, partis)]
    cuire(B2, deja=[b for b in B2 if any(b is x for x in B0 + B1)], pose=P)
    return B, P, e0


def compte(B, e, loin=False):
    """Faces dessinées dans cet état."""
    return sum(b.nb() for b in B if visible(b, e) and (b.loin or not loin))


if __name__ == "__main__":
    import sys, time, traceback
    for nom, f, signe, _ in ANIMAUX:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]:
            continue
        t = time.time()
        try:
            B, P, e0 = fabriquer(f)
        except Exception:
            print(nom); traceback.print_exc(limit=-3); continue
        S = surfaces([b for b in B if visible(b, e0)], P)
        L = surfaces([b for b in B if visible(b, e0) and b.loin], P)
        ht = SOL - min(min(o[1], o[1] + a[1], o[1] + b[1], o[1] + a[1] + b[1]) for o, a, b, *_ in S)
        im = Image.new("RGBA", (1500, 560), (30, 33, 40, 255))
        c = (0, SOL - ht / 2 - 1, 0)
        for i, a in enumerate((40, 90, -150)):
            im.alpha_composite(vue(S, 440, 560, a, max(34, ht * 1.35), c), (i * 440, 0))
        im.alpha_composite(vue(L, 180, 230, 40, 44, c), (1320, 0))
        im.alpha_composite(vue(S, 180, 230, 0, 44, c), (1320, 240))
        im.convert("RGB").save(TRAVAIL / f"a_{f.__name__}.png")
        print(nom, compte(B, e0), "faces, de loin", compte(B, e0, True), "hauteur", round(ht / 16, 2), "bloc", round(time.time() - t, 1), "s")
