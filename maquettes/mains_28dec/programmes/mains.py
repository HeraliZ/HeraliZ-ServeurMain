"""Quatre façons de faire les mains du joueur et des PNJ (maquette du 28/12), à côté de celles de la maquette d'aujourd'hui.

Les moteurs, les corps et les PNJ viennent de maquettes/perso_28dec/programmes, lus par import et jamais modifiés. Ici : seulement les mains.
Repère d'une main (main droite, bras le long du corps) : y descend du poignet vers le bout des doigts, -x est le dos de la main (vers l'extérieur),
+x la paume (vers la cuisse), -z le côté du pouce et de l'index (devant), +z le côté du petit doigt. La main gauche est le miroir de la droite.

Variables d'environnement : TRAVAIL (dossier de travail, hors du dépôt) et CHROME (le navigateur qui dessine les peintures).
Ce sont des rendus de programme, pas des captures du jeu.
"""
import os
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True                                    # rien d'écrit dans les dossiers des autres maquettes
ICI = Path(__file__).resolve().parent
os.environ.setdefault("TRAVAIL", "/tmp/mains_28dec")
if "CHROME" not in os.environ:
    os.environ["CHROME"] = next((c for c in ("google-chrome", "chromium", "chromium-browser", "chrome") if shutil.which(c)), "google-chrome")
sys.path.insert(0, str(ICI.parents[1] / "perso_28dec" / "programmes"))

from pnj2 import *                                                # noqa: E402  (moteur2, corps2, visage2, les trois PNJ et leurs accessoires)

Y0 = 7.0                                                          # hauteur du poignet dans le repère du bras
NPT = 24                                                          # points de peinture par unité, comme la main d'aujourd'hui
MAIN_AUJ = ("main", "paume", "pouce")                            # les volumes de la main dans corps2.bras
POSES = ("ouverte", "repos", "prise", "index")


def tons_main(peau):
    t = dict(tons(PEAU.get(peau, peau)))
    t["p"] = mel(t["c"], t["r"], .34)                             # la paume, un peu plus rose
    t["po"] = mel(t["p"], t["o2"], .45)
    return t


# ------------------------------------------------------------------------------------------------ volumes dans le repère de la main
class Piece:
    """Un volume à huit coins dans le repère de la main, avec une peinture par face."""

    def __init__(self, c, t, faces, nom):
        self.c, self.t, self.faces, self.nom = {k: np.array(v, float) for k, v in c.items()}, t, faces, nom

    def plie(self, x, y, deg):
        """Tourne autour d'une charnière parallèle aux jointures (axe z), vers la paume."""
        a = np.radians(deg)
        c, s = np.cos(a), np.sin(a)
        for k, p in self.c.items():
            dx, dy = p[0] - x, p[1] - y
            self.c[k] = np.array([x + c * dx + s * dy, y - s * dx + c * dy, p[2]])
        return self

    def ecarte(self, y, z, deg):
        """Écarte le doigt des autres (tourne autour de l'axe dos-paume)."""
        a = np.radians(deg)
        c, s = np.cos(a), np.sin(a)
        for k, p in self.c.items():
            dy, dz = p[1] - y, p[2] - z
            self.c[k] = np.array([p[0], y + c * dy - s * dz, z + s * dy + c * dz])
        return self

    def nb(self):
        return sum(1 for f in (1, 2, 4, 8, 16, 32) if self.faces & f and f in self.t)


def boite(haut, bas, y0, y1):
    """haut, bas : (x0, x1, z0, z1)."""
    a, b = haut, bas
    return dict(hdg=(a[0], y0, a[2]), hgg=(a[1], y0, a[2]), hda=(a[0], y0, a[3]), hga=(a[1], y0, a[3]), bdg=(b[0], y1, b[2]), bgg=(b[1], y1, b[2]), bda=(b[0], y1, b[3]), bga=(b[1], y1, b[3]))


def tube(pts, tailles, normale):
    """Volumes qui suivent des points (le pouce) ; tailles : (demi-largeur, demi-épaisseur) ; normale : le côté de l'ongle (face AVANT)."""
    pts = [np.array(p, float) for p in pts]
    n0 = np.array(normale, float)
    sec = []
    for i, p in enumerate(pts):
        dr = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        dr /= np.linalg.norm(dr)
        n = n0 - dr * (n0 @ dr)
        n /= np.linalg.norm(n)
        s = np.cross(dr, n)
        w, e = tailles[i]
        if 0 < i < len(pts) - 1:                                   # au coude, la coupe en biais garde la grosseur du pouce
            d1, d2 = pts[i] - pts[i - 1], pts[i + 1] - pts[i]
            d1, d2 = d1 / np.linalg.norm(d1), d2 / np.linalg.norm(d2)
            k = 1 / max(.5, np.sqrt((1 + d1 @ d2) / 2))
            b = d2 - d1
            if np.linalg.norm(b) > 1e-6:
                if abs(s @ b) > abs(n @ b):
                    w *= k
                else:
                    e *= k
        sec.append((p + s * w + n * e, p - s * w + n * e, p + s * w - n * e, p - s * w - n * e))
    return [dict(hdg=a[0], hgg=a[1], hda=a[2], hga=a[3], bdg=b[0], bgg=b[1], bda=b[2], bga=b[3]) for a, b in zip(sec, sec[1:])]


def poser(pieces, os_, k=1.0, y0=Y0):
    """Les pièces d'une main droite -> des volumes du moteur, sur le bras droit ou (en miroir) sur le bras gauche."""
    droite = os_ == "right_arm"
    V = []
    for pc in pieces:
        v = Vol(os_, ((0, 1, 0, 1), 0), ((0, 1, 0, 1), 1), None, faces=pc.faces, nom=pc.nom)
        v.t = {}
        if droite:
            v.c = {n: (-1 + k * p[0], y0 + k * p[1], k * p[2]) for n, p in pc.c.items()}
            for f, r in pc.t.items():
                v.t[f] = r if isinstance(r, tuple) else (r, 0, 1)
        else:
            v.c = {n[0] + ("g" if n[1] == "d" else "d") + n[2]: (1 - k * p[0], y0 + k * p[1], k * p[2]) for n, p in pc.c.items()}
            for f, r in pc.t.items():
                r = r if isinstance(r, tuple) else (r, 0, 1)
                v.t[{DROITE: GAUCHE, GAUCHE: DROITE}.get(f, f)] = (r[0], r[2], r[1])
        V.append(v)
    return V


# ------------------------------------------------------------------------------------------------ peinture
def reg(w, h, svg, n=NPT):
    return Region(w, h, n, svg)


def en_z(w, svg, dos):
    """Dessin fait en coordonnées z (l'index à -w/2) posé sur la face du dos (DROITE) ou de la paume (GAUCHE)."""
    return f'<g transform="translate({w / 2} 0)' + (' scale(-1 1)">' if dos else '">') + svg + "</g>"


def tranche(svg, y):
    return f'<g transform="translate(0 {-y})">{svg}</g>'


def ongle(m, y, l, h, t):
    """Ongle centré en m, du haut y, large l, haut h."""
    a, b = m - l / 2, m + l / 2
    d = f"M{a},{y + h * .22} C{a},{y} {b},{y} {b},{y + h * .22} V{y + h * .8} C{b},{y + h * 1.02} {a},{y + h * 1.02} {a},{y + h * .8} Z"
    return P(d, t["l"]) + L(d, t["o1"], .045, .9) + L(f"M{a + l * .2},{y + h * .3} V{y + h * .7}", "#ffffff", .05, .55)


def peint_doigts(t, za, zb, nd, L1, L2, cote, longs=None):
    """Un doigt, ou plusieurs doigts joints, sur toute la longueur ; cote : 'dos', 'paume', 'flanc' ou 'bout'. Coordonnées z (ou x pour le flanc)."""
    Lf, q = L1 + L2, (zb - za) / nd
    longs = longs or [1.0] * nd
    if cote == "bout":                                             # u : dos -> paume, v : index -> petit doigt
        s = R(-.1, -.1, 1.2, 1.2, t["o1"])
        for i in range(nd):
            s += R(.03, i / nd + .035, .94, 1 / nd - .07, t["c"], 1, .10) + R(.03, i / nd + .035, .16, 1 / nd - .07, t["l"], .85, .08) + R(.62, i / nd + .035, .35, 1 / nd - .07, t["p"], .9, .10)
        return s
    if cote == "flanc":                                            # largeur 1 (étirée) : dos à gauche
        s = R(-.1, -.1, 1.2, Lf + .2, t["c"]) + R(.5, -.1, .7, Lf + .2, t["o1"], .55) + R(.84, -.1, .3, Lf + .2, t["p"], .7)
        return s + L(f"M.12,{L1} H.9", t["o2"], .06, .8) + L(f"M.16,{L1 + L2 * .52} H.8", t["o2"], .05, .6)
    dos = cote == "dos"
    s = R(za - .1, -.1, zb - za + .2, Lf + .2, t["c"] if dos else t["p"])
    for i in range(nd):
        a, b = za + i * q, za + (i + 1) * q
        m, lo = (a + b) / 2, Lf * longs[i]
        if dos:
            s += R(m + q * .16, -.1, q * .34, Lf + .2, t["o1"], .40)                                    # le volume du doigt : un côté dans l'ombre
            s += L(f"M{a + q * .2},{L1 - .05} C{m - q * .1},{L1 + .06} {m + q * .1},{L1 + .06} {b - q * .2},{L1 - .05}", t["o2"], .06, .85) + L(f"M{a + q * .26},{L1 + .1} H{b - q * .26}", t["o2"], .045, .5)
            s += L(f"M{a + q * .24},{L1 + L2 * .50} H{b - q * .24}", t["o2"], .05, .7)
            s += ongle(m, lo - min(.50, L2 * .5), q * .62, min(.42, L2 * .42), t)
        else:
            s += EL(m, L1 * .5, q * .30, L1 * .34, t["l"], .28) + EL(m, L1 + L2 * .55, q * .30, L2 * .30, t["l"], .32)
            s += L(f"M{a + q * .14},{L1} C{m - q * .1},{L1 + .08} {m + q * .1},{L1 + .08} {b - q * .14},{L1}", t["po"], .07) + L(f"M{a + q * .2},{L1 + L2 * .5} H{b - q * .2}", t["po"], .055, .8)
        if lo < Lf - .01:
            s += R(a, lo, q, Lf - lo + .1, t["o2"])
        if i:
            s += L(f"M{a},-.1 V{Lf + .1}", t["o3"], .085 if dos else .075, 1 if dos else .8)
    return s


def peint_dos_paume(t, W, h, jointures, pouce=True):
    """Le dos de la main (coordonnées z) : jointures en bas, tendons légers. jointures : centres z."""
    s = R(-W / 2 - .1, -.1, W + .2, h + .2, t["c"]) + P(f"M{-W / 2 - .1},-.1 H{-W / 2 + W * .22} C{-W / 2 + W * .16},{h * .4} {-W / 2 + W * .2},{h * .8} {-W / 2 + W * .12},{h + .1} H{-W / 2 - .1} Z", t["l"], .30)
    s += P(f"M{W / 2 + .1},-.1 H{W / 2 - W * .16} C{W / 2 - W * .10},{h * .5} {W / 2 - W * .14},{h * .8} {W / 2 - W * .08},{h + .1} H{W / 2 + .1} Z", t["o1"], .5)
    for m in jointures:
        s += L(f"M{m * .62},{h * .22} L{m * .96},{h - .42}", t["o1"], .07, .45)
        s += L(f"M{m - .27},{h - .10} C{m - .22},{h - .36} {m + .22},{h - .36} {m + .27},{h - .10}", t["o1"], .07, .95) + EL(m, h - .13, .17, .08, t["l"], .45)
    return s


def peint_paume(t, W, h):
    """La paume (coordonnées z) : coussin du pouce, deux plis."""
    s = R(-W / 2 - .1, -.1, W + .2, h + .2, t["p"])
    s += EL(-W * .20, h * .46, W * .25, h * .42, t["l"], .30, -12) + EL(W * .26, h * .58, W * .17, h * .36, t["l"], .22, 8)
    s += L(f"M{-W * .44},{h * .78} C{-W * .2},{h * .46} {W * .1},{h * .52} {W * .44},{h * .50}", t["po"], .075) + L(f"M{-W * .08},{h * .08} C{-W * .16},{h * .4} {-W * .06},{h * .74} {W * .16},{h * .96}", t["po"], .07, .9)
    s += R(-W / 2 - .1, h - .16, W + .2, .3, t["po"], .5)
    return s


def peint_flanc(t, e, h, clair=False):
    """Tranche de la main (coordonnées x : le dos à -e/2)."""
    s = R(-e / 2 - .1, -.1, e + .2, h + .2, t["c"]) + R(0, -.1, e / 2 + .1, h + .2, t["o1"], .22 if clair else .5) + R(e * .30, -.1, e * .3, h + .2, t["p"], .6)
    return s


def en_x(e, svg, avant):
    return f'<g transform="translate({e / 2} 0)' + ('">' if avant else ' scale(-1 1)">') + svg + "</g>"


def peint_pouce(t, Lp, L1, cote):
    """Le pouce sur sa longueur (largeur 1) : 'ongle', 'pulpe' ou 'flanc'."""
    if cote == "ongle":
        return R(-.1, -.1, 1.2, Lp + .2, t["c"]) + R(.66, -.1, .44, Lp + .2, t["o1"], .5) + L(f"M.16,{L1} C.4,{L1 + .08} .6,{L1 + .08} .84,{L1}", t["o2"], .055, .9) + \
            ongle(.5, Lp - .62, .60, .50, t)
    if cote == "pulpe":
        return R(-.1, -.1, 1.2, Lp + .2, t["p"]) + EL(.5, Lp - .45, .28, .32, t["l"], .35) + L(f"M.14,{L1} H.86", t["po"], .06)
    return R(-.1, -.1, 1.2, Lp + .2, t["c"]) + R(.45, -.1, .7, Lp + .2, t["o1"], .5) + L(f"M.2,{L1} H.8", t["o2"], .05, .7)


# ------------------------------------------------------------------------------------------------ briques communes
def doigts(t, za, zb, nd, xd, y, L1, L2, ep, plis, pente=0., longs=None, cotes=(True, True), nom="doigt", rond=1.0, ecart=0.):
    """Un doigt (ou plusieurs joints) en deux phalanges qui se plient vers la paume. ep : épaisseurs à la base, au milieu, au bout.
    plis : angles aux deux charnières (degrés). pente : le bout remonte du côté du petit doigt. cotes : flancs dessinés (côté index, côté petit doigt)."""
    Lf = L1 + L2
    w = zb - za
    r = .06 * min(1.0, w) * rond                                                                         # le bout se resserre un peu
    f = {c: peint_doigts(t, za, zb, nd, L1, L2, c, longs) for c in ("dos", "paume")}
    fl, bout = peint_doigts(t, 0, 1, 1, L1, L2, "flanc"), reg(ep[2], w, f'<g transform="scale({ep[2]} {w})">{peint_doigts(t, 0, 1, nd, L1, L2, "bout")}</g>')
    P_ = []
    for j, (ya, yb, ea, eb, ra, rb) in enumerate(((0, L1, ep[0], ep[1], 0, r * .35), (L1, Lf, ep[1], ep[2], r * .35, r * 1.6))):
        h = yb - ya
        tx = {DROITE: reg(w, h, f'<g transform="translate({zb} {-ya}) scale(-1 1)">{f["dos"]}</g>'),
              GAUCHE: reg(w, h, f'<g transform="translate({-za} {-ya})">{f["paume"]}</g>'),
              AVANT: reg(1, h, tranche(fl, ya), 16), ARRIERE: (reg(1, h, tranche(fl, ya), 16), 1, 0)}
        tx[DESSUS] = reg(1, 1, R(0, 0, 1, 1, t["c"]) + R(.55, 0, .45, 1, t["o1"], .5) + "".join(L(f"M0,{i / nd} H1", t["o3"], .05 / nd) for i in range(nd + 1)) + "".join(EL(.2, (i + .5) / nd, .12, .3 / nd, t["l"], .5) for i in range(nd)), 12 * nd)   # se voit quand le doigt est plié
        fa = DROITE | GAUCHE | DESSUS | (AVANT if cotes[0] else 0) | (ARRIERE if cotes[1] else 0)
        if j:
            tx[DESSOUS] = bout
            fa |= DESSOUS
        c = boite((xd, xd + ea, za + ra, zb - ra), (xd, xd + eb, za + rb, zb - rb), y + ya - (0 if j else .07), y + yb)       # la racine entre un peu dans la paume
        if j and pente:
            for kk in ("bda", "bga"):
                c[kk] = (c[kk][0], c[kk][1] - pente, c[kk][2])
        pc = Piece(c, tx, fa, nom)
        if j:                                    # la charnière glisse du dos vers le cœur de l'articulation à mesure qu'on plie : lisse à plat, coin plein une fois fermé
            q = ep[1] / 2 * np.sin(np.radians(plis[1]))
            pc.plie(xd + q, y + L1 + q, plis[1])
        q = ep[0] / 2 * np.sin(np.radians(plis[0]))
        P_.append(pc.plie(xd + q, y + q, plis[0]).ecarte(y, (za + zb) / 2, ecart))
    return P_


def pouce(t, pts, tailles, normale):
    Ls = [np.linalg.norm(np.subtract(b, a)) for a, b in zip(pts, pts[1:])]
    Lp = sum(Ls)
    f = {c: peint_pouce(t, Lp, Ls[0], c) for c in ("ongle", "pulpe", "flanc")}
    P_, y = [], 0
    for j, c in enumerate(tube(pts, tailles, normale)):
        h = Ls[j]
        tx = {AVANT: reg(1, h, tranche(f["ongle"], y), 20), ARRIERE: reg(1, h, tranche(f["pulpe"], y), 16), DROITE: reg(1, h, tranche(f["flanc"], y), 12), GAUCHE: (reg(1, h, tranche(f["flanc"], y), 12), 1, 0)}
        fa = COTES
        if j == len(Ls) - 1:
            tx[DESSOUS] = reg(1, 1, R(0, 0, 1, 1, t["c"]) + R(0, .5, 1, .5, t["p"], .7), 8)
            fa |= DESSOUS
        P_.append(Piece(c, tx, fa, "pouce"))
        y += h
    return P_


def paume(t, haut, bas, y0, y1, jointures, dessous=True, nom="paume", flancs=True):
    """Le bloc de la paume. haut, bas : (x0, x1, z0, z1)."""
    W, e, h = bas[3] - bas[2], bas[1] - bas[0], y1 - y0
    tx = {DROITE: reg(W, h, en_z(W, peint_dos_paume(t, W, h, jointures), True)), GAUCHE: reg(W, h, en_z(W, peint_paume(t, W, h), False)),
          AVANT: reg(e, h, en_x(e, peint_flanc(t, e, h, True), True), 16), ARRIERE: reg(e, h, en_x(e, peint_flanc(t, e, h), False), 16), DESSOUS: reg(1, 1, R(0, 0, 1, 1, t["po"]), 4)}
    return Piece(boite(haut, bas, y0, y1), tx, COTES | (DESSOUS if dessous else 0), nom)


PLIS = {  # (jointure, milieu du doigt) : index, majeur, annulaire, petit doigt
    "ouverte": ((2, 3), (2, 3), (2, 3), (2, 3)),
    "repos": ((3, 9), (5, 12), (7, 15), (10, 19)),
    "prise": ((80, 86), (80, 86), (80, 86), (80, 86)),
    "index": ((3, 5), (84, 92), (84, 92), (84, 92))}


def pouce_de(t, pose, xp, yb, zf, ech=1.0, taille=((.58, .52), (.55, .49), (.45, .38))):
    """Le pouce selon la pose. xp : face de la paume, yb : bas de la paume, zf : tranche de devant."""
    # le pouce sort de la tranche de la paume, puis tourne : une base dans la paume, un coude, le bout
    pts, n = {"ouverte": (((.15, .86, zf + .55), (.06, 1.52, zf - .62), (-.02, 2.50, zf - .98)), (-.9, 0, -.45)),
              "repos": (((.25, .86, zf + .55), (.36, 1.58, zf - .52), (.50, 2.60, zf - .44)), (-.75, 0, -.65)),
              "prise": (((.50, 1.00, zf + .70), (xp + .34, 1.42, zf + .30), (xp + .22, yb + .30, zf - .86)), (.9, 0, -.2)),
              "index": (((.50, 1.00, zf + .80), (xp + .40, 1.40, zf + .74), (xp + .42, yb + .66, zf + 1.20)), (.8, -.2, -.6))}[pose]
    return pouce(t, pts, [(a * ech, b * ech) for a, b in taille], n)


# ------------------------------------------------------------------------------------------------ J1 : la main en bloc
def j1(t, pose, larg=1.62):
    """Le bout du bras reste un bloc ; doigts, ongles et pouce sont peints. Main fermée : une autre peinture, pas un autre volume."""
    a, b = larg, larg - .08
    W, h = 2 * a, 3.0
    q = W / 4
    ferme = pose in ("prise", "index")
    Z = [-W / 2 + q * (i + .5) for i in range(4)]
    if not ferme:
        hd = h * .44                                                # dos de la main, puis les doigts
        dos = peint_dos_paume(t, W, hd, Z) + f'<g transform="translate(0 {hd})">{peint_doigts(t, -W / 2, W / 2, 4, (h - hd) * .5, (h - hd) * .5, "dos", (.95, 1.0, .97, .89))}</g>'
        pa = peint_paume(t, W, hd) + f'<g transform="translate(0 {hd})">{peint_doigts(t, -W / 2, W / 2, 4, (h - hd) * .5, (h - hd) * .5, "paume", (.95, 1.0, .97, .89))}</g>'
        # tranche du côté du pouce : l'index vu de côté, le reste dans l'ombre, le pouce posé dessus
        xi, wi = -W / 2 + .10, 1.12
        av = R(-W / 2 - .1, -.1, W + .2, h + .2, t["c"]) + R(xi + wi, h * .50, W, h, t["o1"], .75) + R(xi + wi + 1.0, -.1, W, h + .2, t["o1"], .45)
        di = f"M{xi},{h * .34} V{h - .30} C{xi},{h + .02} {xi + wi},{h + .02} {xi + wi},{h - .30} V{h * .34} Z"
        av += P(di, t["c"]) + R(xi + wi * .60, h * .40, wi * .40, h * .52, t["o1"], .45) + L(f"M{xi + wi},{h * .40} V{h - .30} C{xi + wi},{h + .02} {xi},{h + .02} {xi},{h - .30}", t["o3"], .075)
        av += L(f"M{xi + .16},{h * .62} H{xi + wi - .16} M{xi + .2},{h * .80} H{xi + wi - .2}", t["o2"], .055, .8)
        xp_, wp = -.10, 1.10
        dp = f"M{xp_ - .25},-.1 V{h * .50} C{xp_ - .2},{h * .72} {xp_ + wp},{h * .72} {xp_ + wp},{h * .50} L{xp_ + wp + .22},-.1 Z"
        av += P(dp, t["c"]) + P(f"M{xp_ + wp * .62},-.1 V{h * .58} C{xp_ + wp * .9},{h * .6} {xp_ + wp},{h * .56} {xp_ + wp},{h * .50} L{xp_ + wp + .22},-.1 Z", t["o1"], .5) + L(dp, t["o3"], .075)
        av += ongle(xp_ + wp * .42, h * .40, .62, h * .20, t) + L(f"M{xp_ - .05},{h * .30} C{xp_ + .3},{h * .34} {xp_ + .7},{h * .34} {xp_ + wp},{h * .30}", t["o2"], .055, .8)
        ar = peint_flanc(t, W, h) + L(f"M{-W * .2},{h * .44} V{h + .1}", t["o2"], .06, .6) + L(f"M{-W * .34},{h * .72} H{W * .1}", t["o2"], .055, .7)
        bout = R(-.1, -.1, 1.2, 1.2, t["o1"]) + "".join(R(.04, i / 4 + .03, .58, .19, t["c"], 1, .08) + R(.04, i / 4 + .03, .12, .19, t["l"], .8, .06) + R(.44, i / 4 + .03, .18, .19, t["p"], .9, .06) for i in range(4)) + R(.68, .03, .28, .30, t["c"], 1, .08) + R(.68, .36, .32, .70, t["po"], .8)
    else:
        dos = peint_dos_paume(t, W, h, Z)                           # poing : tout le dos, jointures au bord du bas
        pa = peint_paume(t, W, h) + R(-W / 2 - .1, h * .40, W + .2, h * .62, t["po"], .55)
        for i in range(4):                                          # le bout des doigts repliés dans la paume
            x0 = -W / 2 + q * i
            if pose == "index" and i == 0:
                continue
            pa += R(x0 + .05, h * .46, q - .10, h * .40, t["c"], 1, .22) + R(x0 + .05, h * .46, q - .10, h * .12, t["l"], .45, .1) + L(f"M{x0 + .05},{h * .47} V{h * .84}", t["o3"], .06, .8)
        pp = f"M{-W * .5 - .1},{h * .30} L{-W * .06},{h * .50} C{W * .08},{h * .58} {W * .08},{h * .76} {-W * .06},{h * .78} L{-W * .5 - .1},{h * .66} Z"   # le pouce posé en travers
        pa += P(pp, t["c"]) + L(pp, t["o3"], .075) + f'<g transform="translate({-W * .10} {h * .55}) rotate(-70)">{ongle(0, 0, W * .15, h * .15, t)}</g>'
        xi, wi = -W / 2 + .08, W * .62                               # l'index replié, le pouce couché dessus
        av = R(-W / 2 - .1, -.1, W + .2, h + .2, t["c"]) + R(.3, -.1, W, h + .2, t["o1"], .40)
        di = f"M{xi + .3},{h * .56} H{xi + wi - .3} C{xi + wi},{h * .56} {xi + wi},{h * .98} {xi + wi - .3},{h * .98} H{xi + .3} C{xi},{h * .98} {xi},{h * .56} {xi + .3},{h * .56} Z"
        av += R(xi + wi * .5, h * .5, W, h, t["po"], .55) + P(di, t["c"]) + L(di, t["o3"], .075) + L(f"M{xi + .35},{h * .76} H{xi + wi - .5}", t["o2"], .06, .8)
        dp = f"M{W * .02},-.1 C{W * .0},{h * .3} {-W * .1},{h * .46} {-W * .26},{h * .56} C{-W * .36},{h * .64} {-W * .30},{h * .78} {-W * .16},{h * .72} C{W * .12},{h * .62} {W * .30},{h * .4} {W * .36},-.1 Z"
        av += P(dp, t["c"]) + P(f"M{W * .22},-.1 C{W * .2},{h * .3} {W * .1},{h * .5} {-W * .16},{h * .72} C{W * .12},{h * .62} {W * .30},{h * .4} {W * .36},-.1 Z", t["o1"], .5) + L(dp, t["o3"], .075)
        av += f'<g transform="translate({-W * .21} {h * .58}) rotate(52)">{ongle(0, 0, W * .15, h * .13, t)}</g>'
        ar = peint_flanc(t, W, h) + L(f"M{-W * .30},{h * .52} C{-W * .06},{h * .50} {W * .04},{h * .62} {W * .0},{h * .78}", t["o2"], .07, .8)
        bout = "".join((R(-.1, i / 4, 1.2, .25, t["c"]) + R(.60, i / 4, .5, .25, t["o1"], .45) + L(f"M-.1,{i / 4} H1.1", t["o3"], .028) + L(f"M.50,{i / 4 + .05} V{i / 4 + .20}", t["o2"], .022, .8)
                        + R(.02, i / 4 + .02, .13, .21, t["l"], .5, .05)) for i in range(4))
        if pose == "index":
            bout += R(-.1, -.02, 1.2, .27, t["po"])
    tx = {DROITE: reg(W, h, en_z(W, dos, True)), GAUCHE: reg(W, h, en_z(W, pa, False)), AVANT: reg(W, h, en_x(W, av, True)), ARRIERE: reg(W, h, en_x(W, ar, False)), DESSOUS: reg(1, 1, bout, 64)}
    P_ = [Piece(boite((-a, a, -a, a), (-b, b, -b, b), .15, 3.15), tx, COTES | DESSOUS, "main")]
    if pose == "index":                                             # un seul petit bloc sort, le temps du geste
        za, zb, xd, Lf = -W / 2 + .05, -W / 2 + q + .02, -b + .08, 1.45
        w, fl = zb - za, peint_doigts(t, 0, 1, 1, .8, .65, "flanc")
        tx = {DROITE: reg(w, Lf, f'<g transform="translate({zb} 0) scale(-1 1)">{peint_doigts(t, za, zb, 1, .8, .65, "dos")}</g>'), GAUCHE: reg(w, Lf, f'<g transform="translate({-za} 0)">{peint_doigts(t, za, zb, 1, .8, .65, "paume")}</g>'),
              AVANT: reg(1, Lf, fl, 16), ARRIERE: (reg(1, Lf, fl, 16), 1, 0), DESSOUS: reg(1, 1, peint_doigts(t, 0, 1, 1, .8, .65, "bout"), 16)}
        P_.append(Piece(boite((xd, xd + .88, za, zb), (xd, xd + .66, za + .07, zb - .07), 3.12, 3.12 + Lf), tx, COTES | DESSOUS, "index"))
    return P_


# ------------------------------------------------------------------------------------------------ J2 : la moufle
PAUME = ((-1.34, 1.34, -1.50, 1.50), (-.98, .98, -1.60, 1.60))                       # épaisse au poignet, plus fine aux jointures
YB = 1.72                                                                              # bas de la paume


def j2(t, pose):
    """Paume, pouce à part, les quatre doigts en un seul bloc à deux phalanges ; les séparations sont peintes."""
    P_ = [paume(t, *PAUME, 0, YB, [-1.2, -.4, .4, 1.2])]
    P_ += doigts(t, -1.60, 1.60, 4, -.98, YB, 1.12, .98, (1.16, 1.02, .70), (2, 3) if pose == "index" else PLIS[pose][1], pente=.30)
    return P_ + pouce_de(t, "ouverte" if pose == "index" else pose, .98, YB, -1.5)


# ------------------------------------------------------------------------------------------------ J3 : doigts courts, épais, joints
def j3(t, pose):
    """Quatre vrais doigts courts et épais, serrés les uns contre les autres à la base, qui se plient ; pouce en volume."""
    P_ = [paume(t, *PAUME, 0, YB, [-1.2, -.4, .4, 1.2])]
    ouvert = pose in ("ouverte", "repos")
    for i, (L1, L2) in enumerate(((1.08, .92), (1.16, 1.02), (1.08, .94), (.92, .76))):
        e = (-5, -1.5, 2, 6)[i] if ouvert else (-3 if pose == "index" and i == 0 else 0)
        P_ += doigts(t, -1.60 + .8 * i, -.80 + .8 * i, 1, -.98, YB, L1, L2, (1.14, 1.00, .70), PLIS[pose][i], rond=1.2, ecart=e)
    return P_ + pouce_de(t, pose, .98, YB, -1.5)


# ------------------------------------------------------------------------------------------------ J4 : la grande main ronde, façon MMO
def j4(t, pose):
    """Main plus grande que le bras, poignet marqué, formes arrondies ; index à part, trois doigts groupés, gros pouce."""
    Z = [-1.42, -.47, .45, 1.37]
    yb = 1.80
    P_ = [paume(t, (-1.06, 1.06, -1.46, 1.46), (-1.10, 1.10, -1.90, 1.90), .0, yb, Z)]                      # la paume s'élargit du poignet aux jointures
    pl = PLIS[pose]
    P_ += doigts(t, -1.90, -.95, 1, -1.10, yb, 1.20, 1.04, (1.24, 1.08, .70), pl[0], rond=2.2)
    P_ += doigts(t, -.95, 1.90, 3, -1.10, yb, 1.18, .98, (1.24, 1.08, .70), pl[1], pente=.42, rond=1.6)
    return P_ + pouce_de(t, pose, 1.10, yb, -1.74, taille=((.62, .56), (.58, .52), (.42, .34)))


VARIANTES = {"J1": j1, "J2": j2, "J3": j3, "J4": j4}
POIGNET = {"J1": None, "J2": (1.50, 1.60), "J3": (1.50, 1.60), "J4": (1.32, 1.56)}
MANCHE = {"J1": None, "J2": 1.56, "J3": 1.56, "J4": 1.46}                               # demi-épaisseur du bas d'une manche longue, resserrée au poignet       # demi-épaisseur et demi-largeur de l'avant-bras au poignet


def equiper(B, variante, poses=None, peau="claire"):
    """Remplace les mains d'un personnage. poses : {'right_arm': 'repos', 'left_arm': 'prise'} ; rend (volumes, faces par main)."""
    poses = {"right_arm": "repos", "left_arm": "repos", **(poses or {})}
    if variante == "J0":
        return B, faces2([v for v in B if v.os == "right_arm" and v.nom in MAIN_AUJ])
    t = tons_main(peau)
    V, nb = [v for v in B if not (v.os in poses and v.nom in MAIN_AUJ)], 0
    for os_, pose in poses.items():
        m = next(v for v in B if v.os == os_ and v.nom == "main")
        k = (max(c[2] for c in m.c.values()) - min(c[2] for c in m.c.values())) / 3.12       # le bras des femmes est un peu plus fin
        xc = -1 if os_ == "right_arm" else 1
        av = next((v for v in V if v.os == os_ and v.nom == "bras"), None)
        H = poser(VARIANTES[variante](t, pose), os_, k)
        ma = next((v for v in V if v.os == os_ and v.nom == "manche" and v.c["bdg"][1] > Y0), None)
        if ma is not None and MANCHE[variante]:                                          # manche longue : un peu plus courte, resserrée sur le poignet
            for n in ("bdg", "bgg", "bda", "bga"):
                ma.c[n] = (xc + (-1 if n[1] == "d" else 1) * MANCHE[variante] * k, Y0 + .12, ma.c[n][2])
        if av is not None and POIGNET[variante]:
            ex, ez = POIGNET[variante]
            for n in ("bdg", "bgg", "bda", "bga"):
                av.c[n] = (xc + (-1 if n[1] == "d" else 1) * ex * k, Y0 + .05, (-1 if n[2] == "g" else 1) * ez * k)
            cap = Vol(os_, ((xc - ex * k, xc + ex * k, -ez * k, ez * k), Y0), ((xc - ex * k, xc + ex * k, -ez * k, ez * k), Y0 + .05), None, dessous=Region(1, 1, 4, R(0, 0, 1, 1, t["o2"])), faces=DESSOUS, nom="raccord")
            H.append(cap)
        if os_ == "right_arm":
            nb = faces2(H)
        V += H
    return V, nb


def radio_en_main(variante, k=1.0):
    """La radio de Varga, glissée dans le poing (les doigts passent autour) au lieu d'être posée sous la main."""
    R_ = talkie()
    if variante == "J0":
        return R_
    cx, cy = {"J1": (0, 2.30), "J2": (.10, YB + .56), "J3": (.10, YB + .56), "J4": (.12, 2.40)}[variante]
    v = R_[0]
    c0 = ((np.array(list(v.c.values()), float) - v.piv) @ rot(*v.r).T + v.piv).mean(0)             # où le moteur pose la radio
    d = np.array((-1 + cx * k, Y0 + cy * k, -2.25 * k)) - c0
    for v in R_:
        v.c = {n: tuple(np.array(p, float) + d) for n, p in v.c.items()}
        v.piv = v.piv + d
    return R_
