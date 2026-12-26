"""Hangar d'entretien : petit bimoteur en réparation, posé sur trois vérins. Un moteur capots ouverts, l'autre déposé sur son chariot, une aile sur
des tréteaux. Aucune marque, aucune immatriculation : des chiffres effacés.

Repère : celui des meubles ; le nez regarde vers celui qui le voit de face. « d » : distance depuis l'avant (z = 16 - d) ; axe de l'avion : x = 88."""
import math

import numpy as np

from atelier import sens
from avions import GLACE, HELICE
from campagne import MOTEUR
from dessin import POUSSIERE, Dessin, soleil
from planches import BOIS_PEINT, GALVA, NOIR, P, TISSU, TOLE, TOLE_USEE, Planche, Troue, salir
from vehicules import _flanc, roue

LISTE, GRANDS = [], []
hangar = Planche("hangar", 512, 160)
Z = lambda d: 16.0 - d
AXE = 88.0
BLANC, BLEU, APPRET = (0.700, 0.700, 0.665), (0.085, 0.160, 0.270), (0.380, 0.420, 0.175)


def panneau(nom, L, H, dens, f, S=2, troue=False):
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return hangar(nom, int(round(L * dens)), int(round(H * dens)), Troue(p) if troue else p, dens, fit=True, S=S)


def vers(m, q, dehors, img, teinte=None, uv=None, **k):
    o = sens(q, dehors)
    m.q([q[i] for i in o], img, teinte, uv=None if uv is None else [uv[i] for i in o], **k)


# ==================================================================== images
def _appret(D, d, g):
    """Panneau poncé, remis à l'apprêt vert, bord au ruban."""
    h, w = D.h, D.w
    c = np.asarray(APPRET, np.float32) * (0.82 + 0.36 * P.bruit(h, w, D.k * 4, g, 4))[..., None]
    D.a = P.meler(D.a, c, D.couv(d + (P.bruit(h, w, D.k * 2, g + 1, 4) - 0.5) * 0.9))


def _flanc_bimoteur(h, w, L, H, g):
    """Flanc : u = d - 8 ; v = y - 20. Cinq vitres, porte, bande bleue et filet doré, panneaux remis à l'apprêt."""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.25))
    y = 13.0 + 0.030 * D.x
    D.peindre(np.abs(D.y - y) - 1.9, BLEU)
    D.peindre(np.abs(D.y - y + 2.9) - 0.35, (0.46, 0.36, 0.15))
    for x in (13, 30, 44, 56, 96, 108, 120, 134, 148):
        D.joint(D.x - x, 0.24, 0.32)
        for i in range(9):
            D.rivet(x + 0.8, (i + 0.5) * H / 9, 0.2)
    D.joint(D.rect(80.5, 4.5, 92.5, 29.0, 1.6), 0.28, 0.5)            # porte
    D.joint(D.rect(16.5, 8.5, 27.0, 17.5, 0.8), 0.24, 0.4)            # soute de nez
    V = [D.rect(48.0 + i * 10.6, 19.6, 55.4 + i * 10.6, 27.4, 2.4) for i in range(5)]
    for v in V:
        D.bosse(v - 0.7, 0.4, 0.3)
    D.eclairer(0.5, 0.7)
    _appret(D, D.rect(97.0, 2.0, 107.0, 12.0), g + 3)
    _appret(D, D.rect(31.0, 5.0, 43.0, 10.0), g + 5)
    D.user(g, 0.06, 0.25, 0.3, 1.4)                                   # de l'aluminium : presque pas de rouille
    for i, v in enumerate(V):
        if i == 3:                                                    # masquée au papier
            D.a = P.meler(D.a, np.asarray((0.56, 0.46, 0.30)) * (0.85 + 0.3 * P.bruit(h, w, D.k * 3, g + 9, 4))[..., None], D.couv(v - 0.5))
            D.trait(v - 0.5, 0.5, (0.62, 0.58, 0.44), 0.9)
        else:
            D.verre(v, g + i, (0.10, 0.13, 0.15), 1.1)
    c = P.texte(np.zeros((h, w), np.float32), "217", w * 0.755, h * (1 - 11.0 / H), D.k * 5.2)
    D.a = P.meler(D.a, BLEU, c * 0.75 * P.lisse(0.30, 0.52, P.bruit(h, w, D.k * 3, g + 20, 4)))
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.9, P.lisse(0.50, 0.95, P.bruit(h, w, D.k * 9, g + 7, 4)) * 0.35)
    D.rayer(g, 18, 0.10, 9)
    return D.rendu()


def _aile_bimoteur(h, w, L, H, g):
    """Aile vue de dessus (u : envergure, v : du bord d'attaque au bord de fuite) : rivets, volet, un panneau à l'apprêt, saumon bleu."""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.25))
    D.peindre(L - 6.0 - D.x, BLEU)
    for x in np.arange(9, L, 11.0):
        D.joint(D.x - x, 0.24, 0.32)
        for i in range(10):
            D.rivet(x + 0.8, (i + 0.5) * H / 10, 0.2)
    D.joint(D.y - H * 0.24, 0.28, 0.5)
    D.joint(np.maximum(np.abs(D.x - L * 0.55), D.y - H * 0.24), 0.28, 0.5)
    D.joint(D.y - H * 0.70, 0.22, 0.3)
    D.eclairer(0.5, 0.65)
    _appret(D, D.rect(20.6, H * 0.30, 30.4, H * 0.66), g + 3)
    D.user(g, 0.06, 0.0, 0.0, 1.4)
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.9, P.lisse(0.42, 0.90, P.bruit(h, w, D.k * 8, g + 7, 4)) * 0.45)
    D.rayer(g, 12, 0.10, 9)
    return D.rendu()


def _nacelle(h, w, L, H, g):
    """Flanc de nacelle : bande bleue, ouïes, attaches de capot, suie d'échappement vers l'arrière."""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.25))
    D.peindre(np.abs(D.y - H * 0.62) - 1.2, BLEU)
    for x in (L * 0.44, L * 0.52):
        D.joint(D.x - x, 0.24, 0.4)
    for i in range(5):
        D.bosse(D.rect(5.0 + i * 2.4, 2.4, 6.2 + i * 2.4, 6.4, 0.4), -0.6, 0.25)
    for x in (4, 11, 18):
        D.bosse(D.rect(x, H * 0.80, x + 1.6, H * 0.86, 0.2), 0.6, 0.2)
    D.eclairer(0.55, 0.7)
    D.user(g, 0.05, 0.4, 0.2, 1.0)
    D.a = P.meler(D.a, (0.070, 0.064, 0.058), P.lisse(2.2, 0.2, np.abs(D.y - H * 0.30) - 0.06 * (D.x - 20)) * P.lisse(17, 24, D.x) * (0.5 + 0.5 * P.bruit(h, w, D.k * 4, g + 4, 4, 3, 0.6)) * 0.85)
    return D.rendu()


FLANC = panneau("flanc_bimoteur", 164, 34, 2.2, _flanc_bimoteur)
AILE = panneau("aile_bimoteur", 88, 32, 1.9, _aile_bimoteur)
NACELLE = panneau("nacelle", 48, 14, 2.6, _nacelle)
FLANC_AVION = panneau("roue_avion", 10, 10, 4, _flanc((0.560, 0.560, 0.540), 5), S=3)

SECTIONS = [(8, 1.6, 29.6, 34.0), (20, 6.8, 25.0, 38.6), (38, 10.0, 21.6, 42.4), (52, 11.6, 20.4, 44.6), (64, 12.0, 20.0, 52.4), (104, 12.0, 20.4, 52.0), (128, 8.8, 24.6, 49.0), (172, 2.0, 34.6, 43.4)]
PIECES = [("_cabine", (4, 0, 0), (3, 4, 8), None), ("_queue", (3, 1, 8), (5, 4, 4), None), ("_aile_gauche", (0, 0, 2), (4, 3, 5), None), ("_moteur_droit", (7, 0, 2), (2, 3, 5), None),
          ("_aile_deposee", (9, 0, 0), (4, 2, 7), None)]
FER, ROUGE = (0.40, 0.40, 0.39), (0.470, 0.105, 0.075)


def bimoteur_verins(m):
    """Petit bimoteur en réparation, posé sur trois vérins : moteur gauche capots ouverts, moteur droit déposé, bout d'aile droite sur des tréteaux."""
    m.finition = dict(portee=14.0, dur=0.55, souder=True, regard=30.0)
    _fuselage(m)
    _empennage(m)
    _aile(m, [(76.5, 22.6, 60, 32, 1.0), (40, 25.6, 63, 26, 0.8), (5, 28.8, 67, 19, 0.55)], -1, True)
    _aile(m, [(99.5, 22.6, 60, 32, 1.0), (135, 25.4, 63, 26.6, 0.82)], 1, False)
    _nacelle_forme(m, 52.0, True)
    _nacelle_forme(m, 124.0, False)
    _helice_forme(m, 52.0, 27.0, Z(39.6))
    for x, y, d in ((52.0, 21.4, 76), (124.0, 21.4, 76), (AXE, 22.6, 33)):
        _train(m, x, y, d)
    for x, y, d, a in ((68.0, 20.8, 80, 10), (108.0, 20.8, 80, 70), (AXE, 24.0, 122, 40)):
        _verin(m, x, y, d, a)
    _moteur_depose(m)
    _aile_deposee(m)
    if m.niveau:                                                      # de loin : chaque morceau dans son bloc, sans les rognures
        m.couper(0, 64.0, 112.0, 144.0)
        m.couper(2, Z(32), Z(112), Z(128))
        m.faces = [f for f in m.faces if f.aire() > 14]
        d, w, y0, y1 = SECTIONS[0]                                    # le bout du nez, trop petit pour ce tri : sans lui, on voit le ciel à travers
        m.q([(AXE - w, y0, Z(d)), (AXE + w, y0, Z(d)), (AXE + w, y1, Z(d)), (AXE - w, y1, Z(d))], TOLE, BLEU, garde=True)


def _prof(w, yb, yt):
    h = yt - yb
    return [(0, yb), (0.72 * w, yb), (w, yb + 0.20 * h), (w, yb + 0.76 * h), (0.62 * w, yt), (0, yt)]


def _fuselage(m):
    P6 = [(a, _prof(*b)) for a, *b in SECTIONS]
    pans = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5)) if not m.niveau else ((1, 2), (2, 3), (3, 4), (4, 5)) if m.niveau == 1 else ((1, 3), (3, 5))
    for i in range(len(P6) - 1):
        (da, A), (db, B) = P6[i], P6[i + 1]
        for k, h in pans:
            if i == 3 and k in (3, 4):
                continue                                              # pare-brise
            for s in (1, -1):
                q = [(AXE + s * A[k][0], A[k][1], Z(da)), (AXE + s * B[k][0], B[k][1], Z(db)), (AXE + s * B[h][0], B[h][1], Z(db)), (AXE + s * A[h][0], A[h][1], Z(da))]
                n = (s, 0, 0) if k in (1, 2) else (s * 0.3, 1 if k > 2 else -1, 0)
                if k in (0, 4):                                       # ventre et dos : tôle blanche
                    vers(m, q, n, AILE, (0.95, 0.95, 0.95), uv=[AILE.abs(0.06 + (p[2] - Z(172)) / 164 * 0.80, 0.34 + abs(p[0] - AXE) / 12 * 0.30) for p in q])
                else:
                    vers(m, q, n, FLANC, uv=[FLANC.abs((16 - p[2] - 8) / 164, 1 - (p[1] - 20) / 34) for p in q])
    bout = [(AXE + px, py, Z(SECTIONS[0][0])) for px, py in P6[0][1] + [(-px, py) for px, py in P6[0][1][-2:0:-1]]]
    if not m.niveau:
        m.disque(bout, TOLE, BLEU)                                    # pointe du nez
    for (da, A), (db, B) in zip(P6, P6[1:]) if m.niveau else ():      # de loin, le ventre d'une seule pièce
        vers(m, [(AXE - A[1][0], A[1][1], Z(da)), (AXE + A[1][0], A[1][1], Z(da)), (AXE + B[1][0], B[1][1], Z(db)), (AXE - B[1][0], B[1][1], Z(db))], (0, -1, 0), AILE, (0.80, 0.80, 0.80),
             uv=[AILE.abs(0.06 + (d - 8) / 164 * 0.80, v) for d, v in ((da, 0.34), (da, 0.64), (db, 0.64), (db, 0.34))])
    (d0, A), (d1, B) = P6[3], P6[4]
    pt = lambda s, p, d: (AXE + s * p[0], p[1], Z(d))
    # pare-brise en deux glaces et deux coins, montants
    vers(m, [pt(-1, A[4], d0), pt(1, A[4], d0), pt(1, B[4], d1), pt(-1, B[4], d1)], (0, 0.5, 1), GLACE, uv=[GLACE.abs(a, b) for a, b in ((0.05, 1), (0.95, 1), (0.95, 0), (0.05, 0))])
    for s in (1, -1):
        vers(m, [pt(s, A[4], d0), pt(s, A[3], d0), pt(s, B[3], d1), pt(s, B[4], d1)], (s, 0.4, 0.6), GLACE, uv=[GLACE.abs(a, b) for a, b in ((0.1, 1), (0.6, 1), (0.9, 0.3), (0.1, 0))])
        if not m.niveau:
            m.tube([pt(s, A[4], d0), pt(s, B[4], d1)], 0.5, TOLE, 3, teinte=BLANC)
    if not m.niveau:
        m.tube([(AXE, A[5][1] + 0.1, Z(d0)), (AXE, B[5][1], Z(d1))], 0.45, TOLE, 3, teinte=BLANC)
        m.b(AXE - 0.3, 52.0, Z(92), AXE + 0.3, 56.4, Z(88), TOLE, sauf="b", teinte=BLANC)                              # antenne
    m.solide(AXE - 12, 20, Z(118), AXE + 12, 52, Z(50))
    m.solide(AXE - 9, 22, Z(50), AXE + 9, 42, Z(20))
    m.solide(AXE - 4, 27, Z(20), AXE + 4, 36, Z(9))
    m.solide(AXE - 7, 27, Z(150), AXE + 7, 48, Z(118))
    m.solide(AXE - 3, 32, Z(172), AXE + 3, 45, Z(150))


def _lame(m, A, B, ep, s_haut, bout):
    """Surface plate (dérive, empennage) entre deux cordes A et B = (point avant, point arrière), épaisseur ep selon l'axe s_haut."""
    n = np.asarray(s_haut, float)
    for f in (1, -1):
        q = [np.add(A[0], n * ep * f), np.add(A[1], n * ep * 0.3 * f), np.add(B[1], n * ep * 0.2 * f), np.add(B[0], n * ep * 0.6 * f)]
        vers(m, q, n * f, AILE, None if f > 0 or abs(n[1]) < 0.5 else (0.86, 0.86, 0.86), uv=[AILE.abs(a, b) for a, b in ((0.42, 0.08), (0.42, 0.95), (bout, 0.95), (bout, 0.08))])
    q = [np.subtract(A[0], n * ep), np.add(A[0], n * ep), np.add(B[0], n * ep * 0.6), np.subtract(B[0], n * ep * 0.6)]
    vers(m, q, (0, 0.2, 1), TOLE, BLANC)


def _empennage(m):
    _lame(m, ((AXE, 47.0, Z(134)), (AXE, 43.0, Z(171))), ((AXE, 77.0, Z(163)), (AXE, 77.0, Z(178))), 1.2, (1, 0, 0), 1.0)
    vers(m, [(AXE - 0.7, 77.0, Z(163)), (AXE + 0.7, 77.0, Z(163)), (AXE + 0.3, 77.0, Z(178)), (AXE - 0.3, 77.0, Z(178))], (0, 1, 0), TOLE, BLEU)
    for s in (1, -1):
        _lame(m, ((AXE + s * 1.5, 41.4, Z(151)), (AXE + s * 1.5, 41.0, Z(174))), ((AXE + s * 31, 42.6, Z(160)), (AXE + s * 31, 42.6, Z(175))), 1.0, (0, 1, 0), 1.0)
    m.solide(AXE - 1.4, 45, Z(177), AXE + 1.4, 76, Z(146))
    m.solide(AXE - 31, 40.4, Z(175), AXE + 31, 43.4, Z(156))


PR = [(0.0, -0.3), (0.10, 1.7), (0.38, 2.4), (1.0, 0.2), (0.38, -1.5)]      # profil d'aile : place dans la corde, hauteur


def _aile(m, C, s, entiere):
    """Aile basse : C = [(x, y, d du bord d'attaque, corde, échelle du profil)], de l'emplanture au bout."""
    x0, x1 = C[0][0], C[-1][0]
    pt = lambda c, t, h: (c[0], c[1] + h * c[4] * 1.25, Z(c[2] + c[3] * t))
    for a, b in zip(C, C[1:]):
        for i in range(5):
            (ta, ha), (tb, hb) = PR[i], PR[(i + 1) % 5]
            q = [pt(a, ta, ha), pt(a, tb, hb), pt(b, tb, hb), pt(b, ta, ha)]
            u = lambda c: 0.02 + abs(c[0] - x0) / 72.0 * 0.96
            vers(m, q, (0, 1, 0) if i in (1, 2) else (0, 0.4, 1) if i == 0 else (0, -1, 0), AILE, None if i in (0, 1, 2) else (0.86, 0.86, 0.85),
                 uv=[AILE.abs(u(a), ta), AILE.abs(u(a), tb), AILE.abs(u(b), tb), AILE.abs(u(b), ta)])
    c = C[-1]
    p = [pt(c, t, h) for t, h in PR]
    for i in ((0, 1, 2, 4), (4, 2, 3, 3)):
        q = [p[k] for k in i]
        if i[2] == i[3]:
            v = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[0] * s
            q = q if v > 0 else [q[1], q[0], q[2], q[2]]
        else:
            q = [q[k] for k in sens(q, (s, 0, 0))]
        m.q(q, TOLE if entiere else NOIR, BLEU if entiere else (0.9, 0.95, 0.6))
    if not entiere and not m.niveau:                                  # longerons et nervure à nu, câbles
        for t, l in ((0.24, 5.0), (0.62, 3.6)):
            m.tube([pt(c, t, 0.4), tuple(np.add(pt(c, t, 0.4), (s * l, -0.2, 0)))], 0.6, GALVA, 4, teinte=APPRET, bouts=True)
        m.tube([pt(c, 0.4, 0.2), tuple(np.add(pt(c, 0.4, 0.2), (s * 3.0, -3.0, 1.0))), tuple(np.add(pt(c, 0.4, 0.2), (s * 2.2, -8.0, 0.4)))], 0.3, NOIR, 3)
    m.solide(min(x0, x1), c[1] - 4.4, Z(90), max(x0, x1), c[1] + 1.6, Z(64))


def _nacelle_forme(m, x, moteur):
    """Nacelle ; moteur : complet, capots du dessus relevés ; sinon coupée à la cloison pare-feu, bâti à nu."""
    S = [(41, 4.6, 22.6, 31.4), (47, 6.4, 20.6, 33.4), (64, 6.4, 20.8, 33.0), (90, 2.6, 23.6, 29.0)] if moteur else [(62, 6.4, 20.8, 33.0), (90, 2.6, 23.6, 29.0)]
    for (da, *a), (db, *b) in zip(S, S[1:]):
        A, B = _prof(*a), _prof(*b)
        for k, h in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5)) if not m.niveau else ((1, 3), (3, 5)):
            if moteur and not m.niveau and da == 47 and k in (3, 4):
                continue                                              # capots ouverts
            for s in (1, -1):
                q = [(x + s * A[k][0], A[k][1], Z(da)), (x + s * B[k][0], B[k][1], Z(db)), (x + s * B[h][0], B[h][1], Z(db)), (x + s * A[h][0], A[h][1], Z(da))]
                cote = k in (1, 2, 3)
                vers(m, q, (s, 0.2 if k > 2 else 0, 0) if cote else (0, 1 if k > 2 else -1, 0), NACELLE, uv=[NACELLE.abs((16 - p[2] - 41) / 49, 1 - (p[1] - 20) / 14 if cote else 0.12 + abs(p[0] - x) / 20) for p in q])
    A = _prof(*S[0][1:])
    face = [(x + px, py, Z(S[0][0])) for px, py in A + [(-px, py) for px, py in A[-2:0:-1]]]
    m.disque(face, NACELLE if moteur else NOIR, (0.62, 0.62, 0.60) if moteur else (1.6, 1.7, 1.1))
    if m.niveau:
        return
    if not moteur:                                                    # bâti-moteur vide, durites
        for s in (1, -1):
            for y in (23.4, 30.4):
                m.tube([(x + s * 4.6, y, Z(62)), (x + s * 3.0, 27.0 + (y - 27) * 0.5, Z(51.5))], 0.55, TOLE_USEE, 3, teinte=APPRET)
        m.tube([(x + 2.0, 25, Z(61.6)), (x + 2.6, 21, Z(58)), (x + 1.4, 14.6, Z(57.6))], 0.45, NOIR, 3)
        m.tube([(x - 2.6, 26, Z(61.6)), (x - 3.4, 22, Z(57)), (x - 2.0, 17.0, Z(58.4))], 0.4, TOLE_USEE, 3, teinte=(0.46, 0.20, 0.10))
        return
    y0 = 20.6 + 0.76 * 12.6
    for s in (1, -1):                                                 # bloc moteur, puis les deux capots tenus par une béquille
        vers(m, [(x + s * 4.0, 23.0, Z(47.4)), (x + s * 4.0, 23.0, Z(63.6)), (x + s * 4.0, 32.6, Z(63.6)), (x + s * 4.0, 32.6, Z(47.4))], (s, 0, 0), MOTEUR, (1.25, 1.25, 1.25),
             uv=[MOTEUR.abs(a, b) for a, b in ((0, 1), (0.72, 1), (0.72, 0), (0, 0))])
        with m.t(x + s * 6.4, y0, Z(55.5), rz=-s * 38):
            q = [(0, 0, 8.4), (0, 0, -8.4), (0, 8.6, -8.4), (0, 8.6, 8.4)]
            vers(m, q, (s, 0, 0), NACELLE, (0.70, 0.72, 0.60), uv=[NACELLE.abs(a, b) for a, b in ((0.12, 0.45), (0.46, 0.45), (0.46, 0.02), (0.12, 0.02))], libre=True)
            vers(m, q, (-s, 0, 0), NACELLE, uv=[NACELLE.abs(a, b) for a, b in ((0.12, 0.45), (0.46, 0.45), (0.46, 0.02), (0.12, 0.02))], libre=True)
        m.tube([(x + s * 4.6, 32.0, Z(50)), (x + s * 9.6, 34.4, Z(50))], 0.25, GALVA, 3)
    m.q([(x - 4.0, 32.6, Z(47.4)), (x + 4.0, 32.6, Z(47.4)), (x + 4.0, 32.6, Z(63.6)), (x - 4.0, 32.6, Z(63.6))], MOTEUR, (1.1, 1.1, 1.1), uv=[MOTEUR.abs(a, b) for a, b in ((0, 1), (0, 0), (0.75, 0), (0.75, 1))])
    m.q([(x - 6.0, 24.0, Z(47)), (x + 6.0, 24.0, Z(47)), (x + 6.0, 24.0, Z(64)), (x - 6.0, 24.0, Z(64))], NOIR, (1.3, 1.4, 1.0))
    m.solide(x - 6.4, 20.6, Z(90), x + 6.4, 33, Z(41))


def _helice_forme(m, x, y, z):
    """Hélice tripale : casserole bleue, une pale un peu tordue."""
    if m.niveau == 2:
        return
    N = 7
    c = lambda zz, r: [(x + r * math.cos(2 * math.pi * (i + 0.5) / N), y + r * math.sin(2 * math.pi * (i + 0.5) / N), zz) for i in range(N)]
    a, b = c(z - 1.4, 2.5), c(z + 3.0, 1.0)
    for i in range(N):
        j = (i + 1) % N
        m.q([a[i], a[j], b[j], b[i]], TOLE_USEE, BLEU)
    m.disque(b, TOLE_USEE, BLEU)
    with m.t(x, y, z):
        for t, f in ((97, 0.0), (217, 0.0), (337, 1.6)):
            with m.t(rz=t):
                for xa, xb, za, zb, u0, u1 in ((1.8, 9.0, 0.4, 0.4 + f * 0.3, 0.0, 0.5), (9.0, 16.4, 0.4 + f * 0.3, 0.4 + f, 0.5, 1.0)):
                    m.q([(xa, -1.6, za - 0.5), (xb, -1.4, zb - 0.45), (xb, 1.4, zb + 0.45), (xa, 1.6, za + 0.5)], HELICE, uv=[HELICE.abs(u0, 1), HELICE.abs(u1, 1), HELICE.abs(u1, 0), HELICE.abs(u0, 0)], double=True)


def _train(m, x, y, d):
    """Jambe de train sortie, roue qui ne touche plus le sol, trappe."""
    if m.niveau == 2:
        return
    r = 4.6 if d > 50 else 3.8
    cy = 5.2 + r
    s = 1 if x > AXE else -1
    m.tube([(x, y + 1.0, Z(d)), (x, cy + r * 0.2, Z(d))], 0.95, TOLE_USEE, 5, teinte=(0.62, 0.62, 0.60))
    m.b(x - 0.9 if s < 0 else x - 0.9, cy - 0.8, Z(d) - 0.8, x + 0.9, cy + 0.8, Z(d) + 0.8, TOLE_USEE, teinte=FER)
    roue(m, x + s * 2.4, cy, Z(d), r, 2.8, s, FLANC_AVION, n=9, dedans=FLANC_AVION)
    if not m.niveau:
        m.tube([(x, y, Z(d + 7)), (x, cy + r * 0.9, Z(d + 0.6))], 0.5, TOLE_USEE, 4, teinte=(0.62, 0.62, 0.60))
        q = [(x - s * 1.6, y - 8.6, Z(d + 4.4)), (x - s * 1.6, y - 8.6, Z(d - 4.4)), (x - s * 1.2, y + 0.4, Z(d - 5.2)), (x - s * 1.2, y + 0.4, Z(d + 5.2))]
        m.q(q, TOLE, BLANC, double=True)
    m.solide(x - 2, 5.4, Z(d + 4), x + 2 + (2 if s > 0 else 0), y, Z(d - 4))


def _verin(m, x, y, d, a):
    """Vérin tripode rouge : fût, vis, trois jambes à patins, levier."""
    z = Z(d)
    m.cyl(x, 3.4, z, 1.7, 14.6, 6, TOLE_USEE, teinte=ROUGE)
    m.cyl(x, 14.6, z, 0.95, y - 0.4, 4, GALVA, dessus=False)
    if m.niveau:
        return
    m.b(x - 1.7, y - 1.0, z - 1.7, x + 1.7, y, z + 1.7, TOLE_USEE, sauf="h", teinte=FER)
    for i in range(3):
        t = math.radians(a + i * 120)
        px, pz = x + 9.4 * math.cos(t), z - 9.4 * math.sin(t)
        m.tube([(x + 1.4 * math.cos(t), 13.2, z - 1.4 * math.sin(t)), (px, 0.9, pz)], 0.80, TOLE_USEE, 3, teinte=ROUGE)
        m.tube([(x + 1.4 * math.cos(t), 4.4, z - 1.4 * math.sin(t)), (x + 7.2 * math.cos(t), 3.9, z - 7.2 * math.sin(t))], 0.42, TOLE_USEE, 3, teinte=ROUGE)
        with m.t(px, 0, pz, ry=a + i * 120):
            m.b(-1.5, 0, -1.5, 1.5, 0.7, 1.5, TOLE_USEE, sauf="b", teinte=FER)
    m.solide(x - 2, 0, z - 2, x + 2, y, z + 2)


def _moteur_depose(m):
    """Moteur droit posé sur un petit chariot, bac à huile dessous."""
    x, d0, d1 = 124.0, 33.6, 52.0
    if m.niveau == 2:
        return
    for s in (1, -1):
        vers(m, [(x + s * 4.4, 11.0, Z(d0)), (x + s * 4.4, 11.0, Z(d1)), (x + s * 4.4, 21.6, Z(d1)), (x + s * 4.4, 21.6, Z(d0))], (s, 0, 0), MOTEUR, (1.25, 1.25, 1.25), uv=[MOTEUR.abs(a, b) for a, b in ((0, 1), (0.8, 1), (0.8, 0), (0, 0))])
    m.q([(x - 4.4, 21.6, Z(d0)), (x + 4.4, 21.6, Z(d0)), (x + 4.4, 21.6, Z(d1)), (x - 4.4, 21.6, Z(d1))], MOTEUR, uv=[MOTEUR.abs(a, b) for a, b in ((0, 1), (0, 0), (0.75, 0), (0.75, 1))])
    m.b(x - 4.4, 11.0, Z(d1), x + 4.4, 21.6, Z(d0), TOLE_USEE, sauf="dgh", teinte=(0.24, 0.23, 0.22))
    c = [(x + 2.6 * math.cos(2 * math.pi * (i + 0.5) / 8), 16.4 + 2.6 * math.sin(2 * math.pi * (i + 0.5) / 8), Z(d0) + 1.4) for i in range(8)]
    m.disque(c, GALVA, (0.70, 0.70, 0.68))                            # moyeu sans hélice
    for i in range(8):
        a, b = c[i], c[(i + 1) % 8]
        m.q([(a[0], a[1], Z(d0)), (b[0], b[1], Z(d0)), b, a], GALVA, (0.55, 0.55, 0.53))
    m.b(x - 6.4, 9.2, Z(d1 + 2), x + 6.4, 11.0, Z(d0 - 0.6), TOLE_USEE, teinte=(0.17, 0.29, 0.40))
    if m.niveau:
        return
    for sx in (1, -1):
        for d in (d0 + 1.4, d1 - 0.4):
            m.b(x + sx * 5.6 - 0.7, 2.6, Z(d) - 0.7, x + sx * 5.6 + 0.7, 9.2, Z(d) + 0.7, TOLE_USEE, sauf="hb", teinte=(0.17, 0.29, 0.40))
            m.b(x + sx * 5.6 - 0.6, 0, Z(d) - 1.3, x + sx * 5.6 + 0.6, 2.6, Z(d) + 1.3, NOIR, sauf="bh", teinte=(1.3, 1.3, 1.3))
    m.b(x - 4.0, 0, Z(d1 - 3), x + 4.0, 1.4, Z(d0 + 4), TOLE_USEE, sauf="b", teinte=FER, h=(NOIR, (0.6, 0.6, 0.6)))
    m.solide(x - 6.4, 0, Z(d1 + 2), x + 6.4, 21.6, Z(d0 - 0.6))


def _aile_deposee(m):
    """Bout de l'aile droite, posé à l'envers sur deux tréteaux ; carénages et chiffon au sol."""
    X, y0 = 174.0, 14.6
    C = [(14.0, 27.0, 1.05), (72.0, 19.0, 0.62)]                      # d, corde, échelle
    pt = lambda c, t, h: (X - c[1] / 2 + c[1] * t, y0 - h * c[2] * 1.25, Z(c[0]))
    a, b = C
    for i in range(5):
        (ta, ha), (tb, hb) = PR[i], PR[(i + 1) % 5]
        q = [pt(a, ta, ha), pt(a, tb, hb), pt(b, tb, hb), pt(b, ta, ha)]
        vers(m, q, (0, -1, 0) if i in (1, 2) else (-1, 0, 0) if i == 0 else (0, 1, 0), AILE, (0.90, 0.90, 0.90) if i in (0, 1, 2) else None,
             uv=[AILE.abs(0.36, ta), AILE.abs(0.36, tb), AILE.abs(1.0, tb), AILE.abs(1.0, ta)])
    for c, s, img, t in ((a, 1, NOIR, (0.9, 0.95, 0.6)), (b, -1, TOLE, BLEU)):
        p = [pt(c, u, h) for u, h in PR]
        for i in ((0, 1, 2, 4), (4, 2, 3, 3)):
            q = [p[k] for k in i]
            if i[2] == i[3]:
                v = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[2] * s
                q = q if v > 0 else [q[1], q[0], q[2], q[2]]
            else:
                q = [q[k] for k in sens(q, (0, 0, s))]
            m.q(q, img, t)
    if m.niveau < 2:
        for d in (26.0, 58.0):                                        # tréteaux
            m.b(X - 15.0, 10.4, Z(d) - 1.0, X + 15.0, 12.2, Z(d) + 1.0, BOIS_PEINT, teinte=(0.60, 0.48, 0.33))
            for sx in (1, -1):
                for sz in (1, -1):
                    m.tube([(X + sx * 11.6, 10.6, Z(d) + sz * 0.6), (X + sx * 13.4, 0, Z(d) + sz * 5.0)], 0.9, BOIS_PEINT, 3, teinte=(0.60, 0.48, 0.33))
    if not m.niveau:
        for t, l in ((0.24, 5.0), (0.62, 3.6)):
            p = pt(a, t, 0.4)
            m.tube([p, (p[0], p[1], p[2] + l)], 0.6, GALVA, 4, teinte=APPRET, bouts=True)
        with m.t(154.0, 0, Z(92), ry=24):                             # demi-carénage de nacelle posé au sol
            q = [[(-6.0, 0, z), (-5.0, 5.6, z), (0, 7.4, z), (5.0, 5.6, z), (6.0, 0, z)] for z in (9.0, -9.0)]
            for i in range(4):
                f = [q[0][i], q[0][i + 1], q[1][i + 1], q[1][i]]
                n = ((i - 1.5) * 0.8, 1, 0)
                uv = [NACELLE.abs(0.04, 0.95 - i * 0.22), NACELLE.abs(0.04, 0.73 - i * 0.22), NACELLE.abs(0.46, 0.73 - i * 0.22), NACELLE.abs(0.46, 0.95 - i * 0.22)]
                vers(m, f, n, NACELLE, uv=uv)
                vers(m, f, (-n[0], -1, 0), NACELLE, APPRET, uv=uv, libre=True)
        with m.t(190.0, 0.25, Z(16), ry=-18):
            m.q([(-7, 0, 5), (7, 0, 5), (7, 0, -5), (-7, 0, -5)], TISSU, (0.34, 0.31, 0.27), libre=True)
    m.solide(X - 13.5, 10.4, Z(72), X + 13.5, 17.4, Z(14))
    for d in (26.0, 58.0):
        m.solide(X - 15, 0, Z(d) - 1.2, X + 15, 12.2, Z(d) + 1.2)


GRANDS = [(bimoteur_verins, "bimoteur_verins", (13, 5, 12), PIECES, dict(rendu="cutout_mipped", son="metal"))]

hangar.ranger()
