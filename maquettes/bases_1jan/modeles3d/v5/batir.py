"""Pièces communes des bâtiments : façades percées, fenêtres, portes, toits, poteaux.

Une façade se dessine vue de dehors : x vers la droite, y vers le haut, z vers soi ; z = 0 est la face du mur, z = -e sa face intérieure."""
import math

from forme import DECOUPE, LAMPE, VERRE  # noqa: F401

BLANC = "#f6f5f4"
BOIS, BOIS_FONCE, MIEL = "#b98050", "#7d5335", "#d39a5f"
NOIR, ACIER = "#33363a", "#aab0b4"


def facade(m, L, y0, H, trous=(), e=.3, tex="clins", t="#f2dfa9", dedans=(), sol=.5, plafond=4.5, socle=True):
    """Mur de L de long, de y0 à H dehors ; dedans : [(x0, x1, image, teinte[, lambris])] sur la face intérieure, du sol au plafond."""
    m.mur((0, y0, 0), (1, 0, 0), L, H - y0, tex, [(a, b - y0, c, d - y0) for a, b, c, d in trous], v=0, t=t)
    if socle:
        m.boite((-.05, -.05, -.1), (L + .05, y0, .06), "soubassement", "#c9ced2", .02, "sh")
    with m.avec(groupe="dedans"):
        for x0, x1, tx, c, *bas in dedans:
            T = [(x1 - max(a[2], x0), a[1] - sol, x1 - min(a[0], x1), a[3] - sol) for a in trous if a[0] < x1 and a[2] > x0 and a[3] > sol]
            h = 1.15 if bas else 0
            if bas:
                m.mur((x1, sol, -e), (-1, 0, 0), x1 - x0, h, "lambris", T, t=bas[0])
                k = sorted((a, c) for a, b, c, d in T if b < h + .1)
                plinthes(m, x1, sol + h, -e, x1 - x0, k, .07, .05)
            m.mur((x1, sol + h, -e), (-1, 0, 0), x1 - x0, plafond - sol - h, tx, [(a, b - h, c_, d - h) for a, b, c_, d in T if d > h], t=c)
            plinthes(m, x1, sol, -e, x1 - x0, sorted((a, c_) for a, b, c_, d in T if b < .1), .17, .045)
            plinthes(m, x1, plafond - .14, -e, x1 - x0, [], .14, .07)


def plinthes(m, x1, y, z, L, vides, h, ep, t=BLANC):
    """Baguette au pied (ou en haut) d'un mur vu de dedans ; vides : passages des portes."""
    a = 0
    for p, q in [*vides, (L, L)]:
        if p - a > .05:
            m.boite((x1 - p, y, z - ep), (x1 - a, y + h, z), "peint", t, .018, "nh" if y < 3 else "nb")
        a = q


def tableau(m, x0, y0, x1, y1, e, t=BLANC, bas=True, z=-.135):
    """Épaisseur du mur autour d'un trou, en deux moitiés : dehors jusqu'à la vitre, dedans ensuite."""
    _tableau(m, x0, y0, x1, y1, 0, -z, t, bas)
    with m.avec(groupe="dedans"):
        _tableau(m, x0, y0, x1, y1, z, e, t, bas)


def _tableau(m, x0, y0, x1, y1, z, e, t, bas):
    m.nappe((x0, y1, z), (x0, y0, z), (x0, y0, -e), (x0, y1, -e), "peint", t=t)
    m.nappe((x1, y1, -e), (x1, y0, -e), (x1, y0, z), (x1, y1, z), "peint", t=t)
    m.nappe((x0, y1, z), (x0, y1, -e), (x1, y1, -e), (x1, y1, z), "peint", t=t)
    if bas:
        m.nappe((x0, y0, -e), (x0, y0, z), (x1, y0, z), (x1, y0, -e), "peint", t=t)


def encadrement(m, x0, y0, x1, y1, l=.2, ep=.09, t=BLANC, appui=True, chapeau=True, z=0.0):
    """Cadre blanc épais, chapeau débordant, appui."""
    b = .022 if ep > .06 else 0                                          # dedans : sans biseau
    h = y1 + l * 1.15
    m.boite((x0 - l, y0, z), (x0, y1, z + ep), "peint", t, b, "seo")
    m.boite((x1, y0, z), (x1 + l, y1, z + ep), "peint", t, b, "seo")
    m.boite((x0 - l - .03, y1, z), (x1 + l + .03, h, z + ep + .02), "peint", t, b, "seobh")
    if chapeau:
        m.boite((x0 - l - .10, h, z), (x1 + l + .10, h + .07, z + ep + .09), "peint", t, b, "seobh")
    if appui:
        m.boite((x0 - l - .07, y0 - .13, z - .02), (x1 + l + .07, y0, z + ep + .10), "peint", t, b, "seobh")


def fenetre(m, x0, y0, x1, y1, e=.3, volets=None, montants=1, traverse=None, rideau=None, store=0.0, dedans=True, l=.2, t=BLANC, ti=BLANC):
    tableau(m, x0, y0, x1, y1, e)
    encadrement(m, x0, y0, x1, y1, l, t=t)
    w, za, zb = .085, -.17, -.10
    for a, b in (((x0, y0), (x0 + w, y1)), ((x1 - w, y0), (x1, y1)), ((x0 + w, y1 - w), (x1 - w, y1)), ((x0 + w, y0), (x1 - w, y0 + w))):
        with m.avec(groupe="dedans"):
            m.boite((*a, za), (*b, zb), "peint", ti, 0, "n")
        m.boite((*a, za), (*b, zb), "peint", t, 0, "s" + ("e" if a[0] == x0 and b[0] < x0 + .2 else "") + ("o" if b[0] == x1 and a[0] > x1 - .2 else "") + ("h" if b[1] < y0 + .2 else "") + ("b" if a[1] > y1 - .2 else ""))
    for i in range(montants):
        x = x0 + (x1 - x0) * (i + 1) / (montants + 1)
        m.boite((x - .045, y0 + w, za), (x + .045, y1 - w, zb + .01), "peint", t, 0, "seo")
        with m.avec(groupe="dedans"):
            m.boite((x - .045, y0 + w, za), (x + .045, y1 - w, zb + .01), "peint", ti, 0, "n")
    if traverse:
        m.boite((x0 + w, traverse - .03, za + .01), (x1 - w, traverse + .03, zb), "peint", t, 0, "nshb")
    with m.avec(genre=VERRE, dens=1):
        m.nappe((x0 + w, y1 - w, -.135), (x0 + w, y0 + w, -.135), (x1 - w, y0 + w, -.135), (x1 - w, y1 - w, -.135), "vitre", lu=1.5, lv=1.5 * (y1 - y0) / (x1 - x0), dos=True)
    if store:
        ys = y1 - w - store * (y1 - y0 - 2 * w)
        m.nappe((x0 + w, y1 - w, -.2), (x0 + w, ys, -.2), (x1 - w, ys, -.2), (x1 - w, y1 - w, -.2), "store", dos=True)
    if volets:
        lv = volets[1] if len(volets) > 1 else .55
        for xa in (x0 - l - .05 - lv, x1 + l + .05):
            volet(m, xa, y0 - .02, lv, y1 - y0 + .10, volets[0])
    if dedans:
        with m.avec(groupe="dedans"), m.en((x0 + x1, 0, -e), y=180):
            encadrement(m, x0, y0, x1, y1, .15, .05, ti, chapeau=False)
            if rideau:
                rideaux(m, x0, y0, x1, y1, rideau, haut=.22 if e > .25 else .14)


def volet(m, x, y, l, h, t):
    w, ep = .075, .065
    m.boite((x, y, .005), (x + w, y + h, ep), "peint", t, .012, "seohb")
    m.boite((x + l - w, y, .005), (x + l, y + h, ep), "peint", t, .012, "seohb")
    for a in (y, y + h / 2 - .05, y + h - .10):
        m.boite((x + w, a, .005), (x + l - w, a + .10, ep - .008), "peint", t, 0, "shb")
    for a, b in ((y + .10, y + h / 2 - .05), (y + h / 2 + .05, y + h - .10)):
        m.nappe((x + w, b, .03), (x + w, a, .03), (x + l - w, a, .03), (x + l - w, b, .03), "persienne", u=.05, v=0, t=t)


def rideaux(m, x0, y0, x1, y1, c, ouvert=.30, bas=None, tringle=NOIR, haut=.22):
    """Deux pans de rideau en larges plis, ouverts, sur une tringle ; repère : mur vu de dedans."""
    h, b = y1 + haut, (y0 - .35 if bas is None else bas)
    m.boite((x0 - .42, h, .20), (x1 + .42, h + .045, .245), "peint", tringle, 0, "nsehob")
    for x in (x0 - .46, x1 + .40):
        m.boite((x, h - .02, .185), (x + .07, h + .065, .26), "peint", tringle, .02)
    L = ouvert * (x1 - x0) / 1 + .16
    for s, a in ((1, x0 - .36), (-1, x1 + .36)):
        n = max(4, round(L / .12))
        P = [(a + s * L * i / n, .175 + (.09 if i % 2 else 0)) for i in range(n + 1)]
        P = P if s > 0 else P[::-1]
        for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
            m.nappe((p[0], h, p[1]), (p[0], b, p[1]), (q[0], b, q[1]), (q[0], h, q[1]), "tissu", u=i * .12 % 1, v=0, t=c, dos=True)


def porte(m, x0, y0, x1, y1, e=.3, tex="porte_bois", t="#ffffff", z=-.12, ouverte=0, poignee=NOIR, cadre=True, l=.2, gauche=True):
    """Porte pleine dans son encadrement, poignée, seuil ; ouverte : degrés vers le dedans."""
    tableau(m, x0, y0, x1, y1, e, bas=False, z=max(z - .035, -e))
    if cadre:
        encadrement(m, x0, y0, x1, y1, l, appui=False)
        with m.avec(groupe="dedans"), m.en((x0 + x1, 0, -e), y=180):
            encadrement(m, x0, y0, x1, y1, .16, .05, appui=False, chapeau=False)
    L, g0 = x1 - x0, m.groupe
    with m.en((x0 if gauche else x1, y0, z), y=ouverte if gauche else -ouverte):
        a, b = (0, L) if gauche else (-L, 0)
        m.boite((a, .01, -.07), (b, y1 - y0, 0), "peint", t if tex != "porte_bois" else "#a9713c", 0, "seoh", sur={"s": (tex, t, 1.25, 2.375)})
        with m.avec(groupe="dedans"):
            m.nappe((b, y1 - y0, -.07), (b, .01, -.07), (a, .01, -.07), (a, y1 - y0, -.07), tex, 0, 0, 1.25, 2.375, t)
        xp = b - .13 if gauche else a + .13
        for s, zz in ((1, 0), (-1, -.07)):
            m.groupe = "dehors" if s > 0 else "dedans"
            m.boite((xp - .035, 1.0, zz), (xp + .035, 1.32, zz + .025 * s), "peint", poignee, .01)
            m.boite((xp - .15 if gauche else xp - .02, 1.13, zz + .05 * s), (xp + .02 if gauche else xp + .15, 1.17, zz + .09 * s), "peint", poignee, .012)
            m.boite((xp - .02, 1.13, zz), (xp + .02, 1.17, zz + .07 * s), "peint", poignee)
        m.groupe = g0


def toit(m, w, y0, a, b, pente=.62, gauche=((None, None, .7),), droite=((None, None, .7),), av=.7, ar=.7, ep=.2, t="#ffffff", faitage=True, gouttiere=(True, True), fond=True, rive=True, sous=BLANC):
    """Toit à deux pans, faîtage le long de z (de a au fond à b devant), murs à x = ±w et hauts de y0.

    gauche, droite : [(za, zb, débord)] morceaux de pan ; av, ar : débord devant et derrière ; les rives blanches suivent les bouts."""
    k = math.hypot(1, pente)
    top = y0 + w * pente + ep
    za, zb = a - ar, b + av
    for s, M in ((-1, gauche), (1, droite)):
        for p, q, o in M:
            p, q = za if p is None else p, zb if q is None else q
            X = w + o
            yb = top - X * pente
            A, B, C, D = (0, top, p), (s * X, yb, p), (s * X, yb, q), (0, top, q)
            if s > 0:
                m.nappe(D, C, B, A, "bardeaux", u=p * .37 % 4, v=0, t=t)
                m.nappe((0, top - ep * k, p), (X, yb - ep * k, p), (X, yb - ep * k, q), (0, top - ep * k, q), "peint", t=sous)
            else:
                m.nappe(A, B, C, D, "bardeaux", u=p * .37 % 4, v=0, t=t)
                m.nappe((0, top - ep * k, q), (-X, yb - ep * k, q), (-X, yb - ep * k, p), (0, top - ep * k, p), "peint", t=sous)
            if o > .05:                                                  # bandeau de bas de pente et gouttière
                m.boite((s * X - (0 if s > 0 else .05), yb - ep * k - .05, p), (s * X + (.05 if s > 0 else 0), yb + .01, q), "peint", BLANC, .01, "nshb" + ("e" if s > 0 else "o"))
                if gouttiere[0 if s < 0 else 1]:
                    g = [(s * (X + .05), yb - .02), (s * (X + .05), yb - .16), (s * (X + .11), yb - .20), (s * (X + .19), yb - .16), (s * (X + .20), yb - .01), (s * (X + .17), yb - .01), (s * (X + .15), yb - .10)]
                    for zz in (p, q):
                        m.boite((s * (X + .05), yb - .19, zz - .012), (s * (X + .20), yb - .01, zz + .012), "peint", BLANC, 0, "nsb")
                    g = g if s > 0 else g[::-1]
                    for u, v in zip(g[:-1], g[1:]):
                        m.face([(v[0], v[1], q), (u[0], u[1], q), (u[0], u[1], p), (v[0], v[1], p)][::-1], [(0, .1), (0, 0), (q - p, 0), (q - p, .1)][::-1], "peint", BLANC)
                        m.face([(v[0], v[1], p), (u[0], u[1], p), (u[0], u[1], q), (v[0], v[1], q)][::-1], [(0, .1), (0, 0), (q - p, 0), (q - p, .1)][::-1], "peint", BLANC)
    for z, s1, oui in ((zb, 1, rive), (za, -1, fond)):                   # rives épaisses
        if not oui:
            continue
        for s, MM in ((-1, gauche), (1, droite)):
            o = next((o for p, q, o in MM if (q if s1 > 0 else p) is None), .7)
            X = w + o + .05
            h = .34
            z0, z1 = (z - .02, z + .07) if s1 > 0 else (z - .07, z + .02)
            P = [(0, top + .03), (s * X, top - X * pente + .03), (s * X, top - X * pente + .03 - h * k * .9), (0, top + .03 - h * k)]
            F = P if s * s1 < 0 else P[::-1]
            zf = z1 if s1 > 0 else z0
            m.plaque([(x, y, zf) for x, y in F], "peint", BLANC)
            G = F[::-1]
            m.plaque([(x, y, z0 if s1 > 0 else z1) for x, y in G], "peint", BLANC)
            for (p0, p1) in ((P[0], P[1]), (P[2], P[3]), (P[1], P[2])):  # dessus, dessous, bout
                q = [(p0[0], p0[1], z0), (p0[0], p0[1], z1), (p1[0], p1[1], z1), (p1[0], p1[1], z0)]
                q = q if s > 0 else q[::-1]
                m.nappe(q[0], q[1], q[2], q[3], "peint", t=BLANC)
            # petite moulure sous les bardeaux
            dz = .05 * s1
            m.poutre((0, top - .06, zf + dz / 2), (s * X, top - .06 - X * pente, zf + dz / 2), .05, .10, "peint", BLANC, 0, "nseohb")
    if faitage:
        m.poutre((0, top - .04, za + .1), (0, top - .04, zb - .1), .30, .08, "peint", "#63564c", .03, "nseoh")
    return top


def fronton(m, w, y0, pente, z=0.0, tex="clins", t="#f2dfa9", grille=True, dos=False, v0=0.0):
    """Triangle de mur sous le toit, et sa grille blanche ; v0 : hauteur du mur au-dessus du bas de l'image."""
    h = w * pente
    n = max(1, math.ceil(h / 2))
    ys = [h * i / n for i in range(n + 1)]
    for a, b in zip(ys[:-1], ys[1:]):                                    # par bandes, pour garder l'image dans sa case
        xa, xb = w * (1 - a / h), w * (1 - b / h)
        q = [(-xb, y0 + b, z), (-xa, y0 + a, z), (xa, y0 + a, z), (xb, y0 + b, z)]
        v = (200 - (y0 + a - v0)) % 2
        u = [(w - xb, v - (b - a)), (w - xa, v), (w + xa, v), (w + xb, v - (b - a))]
        m.face(q, u, tex, t)
        if dos:
            m.face(q[::-1], u[::-1], tex, t)
    if grille:
        gw, gh, y = .42, .95, y0 + h * .28
        m.nappe((-gw / 2, y + gh, z + .03), (-gw / 2, y, z + .03), (gw / 2, y, z + .03), (gw / 2, y + gh, z + .03), "grille", 0, 0)
        encadrement(m, -gw / 2, y, gw / 2, y + gh, .10, .08, chapeau=False)


def coin(m, x, z, y0, y1, l=.24, ep=.06, t=BLANC):
    """Cornière blanche d'un angle sortant, posée à cheval sur l'angle ; x, z : l'angle ; le signe de l dit de quel côté est le mur."""
    m.boite((x - l, y0, z - l), (x + ep, y1, z + ep), "peint", t, .022, "seno")


def poteau(m, x, z, y0, y1, l=.34, t=BLANC):
    """Gros poteau carré : socle, fût, chapiteau."""
    r = l / 2
    m.boite((x - r - .07, y0, z - r - .07), (x + r + .07, y0 + .42, z + r + .07), "peint", t, .025, "nseoh")
    m.boite((x - r - .03, y0 + .42, z - r - .03), (x + r + .03, y0 + .50, z + r + .03), "peint", t, .02, "nseoh")
    m.boite((x - r, y0 + .50, z - r), (x + r, y1 - .26, z + r), "peint", t, .03, "nseo")
    m.boite((x - r - .05, y1 - .26, z - r - .05), (x + r + .05, y1 - .16, z + r + .05), "peint", t, .02, "nseohb")
    m.boite((x - r - .02, y1 - .16, z - r - .02), (x + r + .02, y1, z + r + .02), "peint", t, .02, "nseo")


def descente(m, x, z, y0, y1, d=(.28, 0), t=BLANC):
    """Tuyau de descente blanc : départ coudé, colliers, pied."""
    m.boite((x - .06, y0 + .18, z - .06), (x + .06, y1 - .30, z + .06), "peint", t, .02, "nseo")
    m.poutre((x, y1 - .33, z), (x + d[0], y1, z + d[1]), .11, .11, "peint", t, .02, "nseohb")
    m.poutre((x, y0 + .22, z), (x, y0 + .05, z + .25), .11, .11, "peint", t, .02, "nseohb", haut=(0, 0, 1))
    for y in (y0 + .8, (y0 + y1) / 2, y1 - .7):
        m.boite((x - .08, y, z - .08), (x + .08, y + .05, z + .08), "peint", t, .01, "nseohb")


def applique(m, x, y, z=0.0):
    """Lanterne noire de façade, verre chaud."""
    m.boite((x - .07, y - .12, z), (x + .07, y + .18, z + .03), "peint", NOIR, .012, "seohb")
    m.poutre((x, y + .12, z + .02), (x, y + .22, z + .20), .035, .035, "peint", NOIR)
    with m.en((x, y - .16, z + .20)):
        m.tour([(.055, 0), (.09, .30), (.115, .32), (.02, .46), (0, .47)], 6, "peint", NOIR)
        with m.avec(genre=LAMPE):
            m.tour([(.05, .03), (.084, .28)], 6, "peint", "#ffe2a4")
        m.tour([(.0, -.04), (.055, 0)], 6, "peint", NOIR)
        for i in range(6):
            a = math.radians(60 * i)
            m.poutre((.060 * math.sin(a), 0, .060 * math.cos(a)), (.095 * math.sin(a), .31, .095 * math.cos(a)), .018, .018, "peint", NOIR, 0, "nseo", haut=(math.sin(a), 0, math.cos(a)))


def climatiseur(m, x, y, z=0.0):
    """Bloc de climatisation : caisson clair, grille ronde, pattes."""
    m.boite((x - .55, y, z + .12), (x + .55, y + .78, z + .52), "peint", "#eceae4", .035)
    with m.en((x - .14, y + .39, z + .523), x=90):
        m.disque(.31, .004, 16, "peint", "#4a4f54")
        for i in range(8):
            a = math.radians(45 * i)
            m.poutre((.04 * math.sin(a), .012, .04 * math.cos(a)), (.30 * math.sin(a), .012, .30 * math.cos(a)), .022, .01, "peint", "#d9d8d2", 0, "h")
        m.tour([(.29, .0), (.29, .03), (.34, .03), (.34, 0)], 16, "peint", "#f4f2ec")
        m.disque(.07, .03, 8, "peint", "#f4f2ec")
    for i in range(5):
        m.boite((x + .27, y + .16 + i * .10, z + .515), (x + .47, y + .20 + i * .10, z + .530), "peint", "#8c9195", 0, "s")
    for s in (-.4, .4):
        m.boite((x + s - .03, y - .05, z), (x + s + .03, y, z + .50), "peint", ACIER, 0, "nseohb")
