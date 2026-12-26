"""Décors de la cinématique d'arrivée : la gare de nuit, une section de tunnel (48 blocs, qui se répète), la grotte du terminus.

    python decor.py [tuiles] [gare] [tunnel] [terminus] [--vers DOSSIER]

Repère du plateau (PlateauRendu) : x le long de la voie, y au-dessus du rail, z en travers (quai à droite, z > 2,6). Grandes nappes : matières qui se
répètent (tuiles.py), lumière et ombres dans les sommets ; objets : une planche à eux (textures/cine/decor/<scene>.png), lumière cuite. Le shader
« cine » ajoute les lampes mobiles, le contre-jour et la brume."""
import os
import sys
import time
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse import linalg as splinalg

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '../train')]
from atelier import *
import matieres as M, eclairage as E, caisse as C, interieur as I, affaires as A, tuiles
from matieres import col, melange, pas, fbm, texte, ligne

SOL, QUAI, FILE = -0.72, 1.06, 1.0
TU = {n: Tuile('cine/decor/' + n, m) for n, (_, m) in tuiles.TUILES.items()}
CHAUD = np.array([1.0, 0.66, 0.31]); LUNE = np.array([0.42, 0.56, 0.86]); SENS_LUNE = np.array([0.62, 0.42, -0.66]) / np.linalg.norm([0.62, 0.42, -0.66])      # devant lui, au-dessus du mur : le train et le quai à contre-jour


def lumiere(scene, lampes, amb, lune=0.0, portee=3.0, rayons=28, expo=1.0, ombres=5, sol=-9.0):
    """Lumière cuite d'une scène : ambiance (haut, bas) x occlusion + lampes + lune ; rendue en couleur 0..1 (racine : elle multiplie l'image)."""
    L = np.asarray(lampes, float).reshape(-1, 8); haut, bas = np.asarray(amb[0], float), np.asarray(amb[1], float)
    def f(P, N):
        v = scene.voir(P, N, rayons, portee, sol); h = N[:, 1:2] * 0.5 + 0.5; e = (bas * (1 - h) + haut * h) * v[:, 2:3] ** 1.2
        e = e + scene.lampes(P, N, L, ombres)
        if lune > 0:
            o = P + N * 0.02; d = np.tile(SENS_LUNE, (len(P), 1)); c = np.clip(N @ SENS_LUNE, 0, 1); far = np.concatenate([P + SENS_LUNE * 60], 1); w = scene.lampes(P, N, np.zeros((0, 8)))
            vis = np.array([1.0]) if len(P) == 0 else _soleil(scene, o, SENS_LUNE); e = e + (LUNE * lune) * (c * vis)[:, None]
        e = e * expo; e = e / (1 + 0.35 * e) * 1.10; return np.clip(e, 0, 1) ** (1 / 2.2)
    return f


def _soleil(scene, P, d):
    """Part de la lune vue (rayons presque parallèles) : une lampe très loin."""
    n = np.tile(d, (len(P), 1)); r = 0
    for k in ((0, 0, 0), (0.02, 0.01, 0), (-0.01, 0.02, 0.01)):
        q = P + (d + np.array(k)) * 200.0; L = np.zeros((1, 8)); r = r + _visible(scene, P, q)
    return r / 3


def _visible(scene, P, Q):
    from atelier import _touche
    return _vis(P, Q, *scene.a)


@njit(cache=True, parallel=True)
def _vis(P, Q, V0, E1, E2, nlo, nhi, gauche, nb, ordre):
    out = np.zeros(len(P))
    for i in prange(len(P)):
        w = Q[i] - P[i]; r = np.sqrt((w * w).sum()); out[i] = 1.0 if _touche_(P[i].copy(), w / r, r, V0, E1, E2, nlo, nhi, gauche, nb, ordre) < 0 else 0.0
    return out


from atelier import _touche as _touche_


# ------------------------------------------------------------------------------------------------ outils de nappe
class Decor(Modele):
    def nappe(s, tuile, P, nu, nv, ech=(None, None), groupe=None, **k):
        """Surface réglée P(u, v) (0..1) coupée en nu x nv ; ech : longueurs réelles en u et v pour l'image."""
        s.groupe(groupe or tuile, at=TU[tuile], genre='nappe'); U, W = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1); G = [[np.asarray(P(u, v), float) for v in W] for u in U]
        for i in range(nu):
            for j in range(nv): s.quad([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], st=[(U[i] * ech[0], W[j] * ech[1]), (U[i + 1] * ech[0], W[j] * ech[1]), (U[i + 1] * ech[0], W[j + 1] * ech[1]), (U[i] * ech[0], W[j + 1] * ech[1])], **k)

    def plan(s, tuile, o, a, b, pas_=0.6, st0=(0, 0), groupe=None, **k):
        """Rectangle o, côtés a et b (normale a x b), coupé en carreaux d'environ pas_."""
        o, a, b = (np.asarray(q, float) for q in (o, a, b)); la, lb = np.linalg.norm(a), np.linalg.norm(b); nu, nv = max(1, int(round(la / pas_))), max(1, int(round(lb / pas_))); s.groupe(groupe or tuile, at=TU[tuile], genre='nappe')
        for i in range(nu):
            for j in range(nv):
                q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]; s.quad([o + a * u + b * w for u, w in q], st=[(st0[0] + u * la, st0[1] - w * lb) for u, w in q], **k)

    def objets(s): s.groupe('objets', at=s.at, genre='objets'); return s
    def lumieres(s): s.groupe('lumieres', LUMIERE, at=s.at); return s


def voie(m, x0, x1, z=0.0, pas_=2.0, ballast=True):
    """Voie : prisme de ballast bosselé, traverses de bois ou de béton, selles, rails à champignon poli."""
    if ballast:
        r = np.random.default_rng(int(abs(x0) * 7 + abs(z) * 3)); n = int(round((x1 - x0) / pas_)); prof = [(-2.75, SOL), (-1.55, -0.33), (1.55, -0.33), (2.75, SOL)]; H = r.normal(0, 0.022, (n + 1, len(prof))); H[-1] = H[0]; m.groupe('ballast', at=TU['ballast'], genre='nappe'); t = 0
        for j in range(len(prof) - 1):
            a, b = prof[j], prof[j + 1]; l = np.hypot(b[0] - a[0], b[1] - a[1])
            for i in range(n):
                xa, xb = x0 + i * pas_, x0 + (i + 1) * pas_; m.quad([(xa, a[1] + H[i, j], z + a[0]), (xa, b[1] + H[i, j + 1], z + b[0]), (xb, b[1] + H[i + 1, j + 1], z + b[0]), (xb, a[1] + H[i + 1, j], z + a[0])], st=[(xa, t), (xa, t + l), (xb, t + l), (xb, t)])
            t += l
    m.objets(); r = np.random.default_rng(3)
    for x in np.arange(x0 + 0.325, x1, 0.65):
        d = r.normal(0, 0.012); m.boite(x - 0.13 + d, -0.36, z - 1.42, x + 0.13 + d, -0.185, z + 1.42, 'traverse', sans='yzZ')
    for s in (-FILE, FILE):
        for x in np.arange(x0, x1 - 1e-6, 12.0):
            b = min(x + 12.0, x1); zz = z + s
            for pr, sw in (([(-0.075, -0.165), (-0.014, -0.130), (-0.036, -0.030), (-0.036, -0.008)], 'rouille_b'), ([(-0.036, -0.004), (0.036, -0.004)], 'rail'), ([(0.036, -0.008), (0.036, -0.030), (0.014, -0.130), (0.075, -0.165)], 'rouille_b')):
                m.profil([(x, y, zz + q) for q, y in pr], (1, 0, 0), b - x, sw=sw)


def nuances(at):
    C.nuances(at); I.nuances(at); n = at.nuance; D = 96
    n('traverse', M.bois('Planks037A', 1.0, (0.95, 0.84, 0.74)), 224, 64, D); n('rouille', M.metal(col(122, 74, 46), rouil=0.45), 128, 128, D); n('rouille_b', M.metal(col(112, 72, 50), rouil=0.50), 224, 24, D, bande='bords'); n('rail', M.lisse_metal(col(176, 172, 164), 0.18), 224, 16, D, bande='travers')
    n('fonte_verte', lambda X: M.email(X['s'], X['t'], col(24, 74, 58), 700), 192, 128, 128); n('fonte_verte_b', lambda X: M.email(X['s'], X['t'], col(26, 78, 60), 701), 224, 24, 128, bande='bords'); n('bois_banc', M.bois('Planks005', 0.9, (1.10, 0.86, 0.62)), 256, 32, 128, bande='bords')
    n('pierre_c', M.uni(col(186, 172, 146), 0.25, 'Concrete035', 1.2, 0.8), 192, 96, D); n('noirci', M.uni(col(26, 24, 26), 0.3), 64, 64); n('zinc', M.metal(col(108, 116, 118), 'Metal024', rouil=0.70), 192, 192, D); n('ampoule', M.uni(col(255, 224, 166), 0.02), 16, 16); n('vitre_chaude', vitre_chaude, 96, 128, 64); n('vert_feu', M.uni(col(90, 255, 140), 0.02), 12, 12); n('rouge_feu2', M.uni(col(255, 44, 30), 0.02), 12, 12)
    n('planche', M.bois('Planks005', 0.9, (1.12, 0.96, 0.80)), 256, 32, 128, bande='bords'); n('poche', M.uni(col(206, 200, 182), 0.15), 48, 48); n('tole_bleue', lambda X: melange(M.email(X['s'], X['t'], col(70, 84, 88), 702), M.rouille(X['s'], X['t']), 0.75 * pas(0.45, 0.62, fbm(X['s'], X['t'], 0.25, 703, 5))), 128, 128, 96)


def vitre_chaude(X):
    """Fenêtre éclairée de l'intérieur : petits carreaux, rideau de crasse, silhouette de guichet."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = melange(np.zeros(s.shape + (3,)) + col(226, 158, 74), np.zeros(s.shape + (3,)) + col(120, 58, 22), pas(0.1, 0.8, np.hypot(s / L - 0.5, t / H - 0.35)))
    c = c * (0.55 + 0.65 * fbm(s, t, 0.22, 710, 5))[..., None]; c = c * (1 - 0.65 * pas(0.02, -0.02, M.rect(s, t, L * 0.66, H * 0.80, L * 0.13, H * 0.26, 0.03)))[..., None] * (1 - 0.6 * pas(0.01, -0.01, np.hypot(s - L * 0.66, (t - H * 0.46)) - 0.075))[..., None]; k = np.minimum(np.abs((s / L * 3) % 1 - 0.5), np.abs((t / H * 4) % 1 - 0.5)); a = np.maximum(np.abs((s / L * 3) % 1 - 0.5), np.abs((t / H * 4) % 1 - 0.5)); return np.where((a > 0.455)[..., None], col(24, 40, 34), c)


# ------------------------------------------------------------------------------------------------ peintures propres à la gare
def cadran(X):
    s, t, R = X['s'] - X['larg'] / 2, X['larg'] / 2 - X['t'], X['larg'] / 2; r = np.hypot(s, t) / R; a = (np.degrees(np.arctan2(s, t)) + 360) % 360; c = np.zeros(s.shape + (3,)) + col(255, 240, 204) * (1.02 - 0.22 * r)[..., None]
    for n, l0, e in ((12, 0.74, 2.6), (60, 0.86, 0.9)): d = np.abs((a + 180 / n) % (360 / n) - 180 / n); c = melange(c, col(26, 24, 26), (d < e * 0.8 / np.maximum(r, 0.3)) * (r > l0) * (r < 0.93) * 1.0)
    for ang, l, e in ((307.0, 0.50, 0.050), (84.0, 0.78, 0.034)): u, v = s * np.sin(np.radians(ang)) + t * np.cos(np.radians(ang)), np.abs(s * np.cos(np.radians(ang)) - t * np.sin(np.radians(ang))); c = melange(c, col(26, 24, 26), ((u > -0.14 * R) & (u < l * R) & (v < e * R * (1.15 - 0.6 * u / (l * R)))) * 1.0)
    c = melange(c, col(26, 24, 26), pas(0.060, 0.050, r)); c = c * (1 - 0.35 * pas(0.55, 0.75, fbm(s, t, 0.25, 720)))[..., None]; return melange(c, col(30, 30, 32), pas(0.945, 0.955, r))


def panneau_gare(nom):
    def m(X):
        s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = M.email(s, t, col(20, 44, 96), 730); b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); c = melange(c, col(236, 228, 206), ligne(b, 0.045, 0.012, 0.003)); c = melange(c, col(240, 232, 212), texte(X, nom, L / 2, -H / 2, H * 0.46, s, -t, 'etroit', 0.12)); k, r = M.ecailles(s, t, pas(0.10, 0.0, b), 0.60, 731, 0.08); c = melange(c, col(30, 26, 26), k); return melange(c, M.rouille(s, t), r)
    return m


def tableau(X):
    """Tableau des départs : lignes à palettes, « SUPPRIMÉ » en rouge, une seule heure qui reste."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = np.zeros(s.shape + (3,)) + col(22, 22, 24); c = np.where((t < H * 0.17)[..., None], M.email(s, t, col(128, 20, 26), 740), c); c = melange(c, col(246, 236, 208), texte(X, 'DÉPARTS', L / 2, -H * 0.085, H * 0.085, s, -t, 'etroit', 0.25))
    lignes = [('20 : 14', 'BELLERIVE', 'SUPPRIMÉ', 0), ('20 : 52', 'VALMONT', 'SUPPRIMÉ', 0), ('21 : 30', 'MARBOIS', 'SUPPRIMÉ', 0), ('22 : 05', 'PORT-MARGOT', 'SUPPRIMÉ', 0), ('23 : 47', 'TERMINUS', 'VOIE 1', 1)]
    for i, (h, v, e, ok) in enumerate(lignes):
        y = H * (0.265 + 0.155 * i); fo = (np.abs(t - y) < H * 0.062) & (np.minimum(s, L - s) > 0.04); c = np.where(fo[..., None], col(36, 36, 40) * (1 - 0.35 * (np.abs(t - y) < 0.004))[..., None], c); j = col(255, 206, 92) if ok else col(226, 214, 184)
        c = melange(c, j, texte(X, h, L * 0.13, -y, H * 0.070, s, -t, 'etroit', 0.05)); c = melange(c, j, texte(X, v, L * 0.46, -y, H * 0.070, s, -t, 'etroit', 0.06)); c = melange(c, col(120, 240, 130) if ok else col(236, 66, 44), texte(X, e, L * 0.83, -y, H * 0.056, s, -t, 'etroit', 0.05))
    return c


def journaux(X):
    """Devanture du kiosque : unes épinglées, étagères, rideau de fer à demi baissé."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = M.bois_verni(s, t, col(96, 58, 34)); 
    for i in range(3):
        for j in range(6):
            x, y = L * (0.10 + 0.16 * j), H * (0.18 + 0.27 * i); r = M.rect(s, t, x, y, 0.105, 0.135); v = M._h(np.float64(i), np.float64(j), 5); f = [col(238, 228, 200), col(226, 210, 176), col(206, 60, 44), col(44, 96, 130), col(228, 180, 70)][int(v * 5)]; k = r < 0; p = melange(np.zeros(s.shape + (3,)) + f, col(40, 34, 32), ((t - y < -0.085) & (M.bruit(s, t * 0 + i, (0.014, 1), 750 + j) > 0.35) & (t - y > -0.118)) * 0.9); p = melange(p, col(70, 62, 60), ((np.abs(s - x) < 0.075) & (t - y > 0.02) & (((t / 0.014) % 1) < 0.5)) * 0.7); p = melange(p, col(110, 100, 96), ((np.abs(s - x) < 0.080) & (np.abs(t - y + 0.035) < 0.042)) * 0.8); c = np.where(k[..., None], p, c); c = c * (1 - 0.4 * pas(0.012, 0.0, np.abs(r)) * (r > 0))[..., None]
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); return c * (0.55 + 0.45 * pas(0.0, 0.10, b))[..., None]


def feuille(X):
    """Journal : « L'ARMÉE FERME LES ROUTES »."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = np.zeros(s.shape + (3,)) + col(226, 214, 184); c = c * (1 + (fbm(s, t, 0.10, 760) - 0.5) * 0.25)[..., None]
    for mot, y, h in (('LE COURRIER', 0.09, 0.066), ("L'ARMÉE FERME LES ROUTES", 0.20, 0.050)): c = melange(c, col(34, 30, 30), texte(X, mot, L / 2, -y * H, h * H, s, -t, 'etroit', 0.03))
    r = M.rect(s, t, L * 0.30, H * 0.44, L * 0.22, H * 0.15); c = np.where((r < 0)[..., None], col(120, 112, 104) * (0.6 + 0.8 * fbm(s, t, 0.06, 761))[..., None], c); co = (s % (L / 4)) / (L / 4); k = (((t / 0.013) % 1) < 0.5) * (np.abs(co - 0.5) < 0.40) * (t > H * 0.28) * (r > 0.01) * (M.bruit(s, np.floor(t / 0.013), (0.02, 1), 762) > 0.25); return melange(c, col(70, 62, 58), k * 0.75)


# ------------------------------------------------------------------------------------------------ la gare
LAMPES_AUVENT = [(-68 + 6 * k, k not in (2, 6, 7, 11, 13)) for k in range(16)]     # x, allumée
LAMPADAIRES = [(-104, 0), (-94, 1), (-84, 1), (-76, 0), (31, 1), (39, 0)]


def gare(vers):
    at = Atelier('cine/decor/gare', 2048, 1024, 96); nuances(at); m = Decor(at, 'gare'); X0, X1 = -165.0, 45.0
    # sol : terre et ballast côté voies, terre derrière le quai
    talus(m, at, X0, X1)
    for z0, z1, p in ((-14, -7.4, 3.3),): m.plan('terre', (X0, SOL, z1), (X1 - X0, 0, 0), (0, 0, z0 - z1), p)
    m.plan('terre', (X0, SOL - 0.01, -1.9), (X1 - X0, 0, 0), (0, 0, -5.5), 2.8); m.plan('ballast', (X0, SOL, 2.6), (X1 - X0, 0, 0), (0, 0, -0.6), 3.0)
    voie(m, X0, X1); voie(m, X0, X1, -4.9, 3.0)
    # quai : bordure de pierre, bande d'éveil, dalles ; rampe au bout
    Q0, Q1 = -110.0, 41.0; m.plan('quai', (Q0, QUAI, 9.6), (Q1 - Q0, 0, 0), (0, 0, -6.45), 1.05); m.plan('pierre', (Q1, SOL, 2.62), (Q0 - Q1, 0, 0), (0, QUAI - SOL - 0.14, 0), 1.7)
    m.objets()
    for x in np.arange(Q0, Q1 - 1e-6, 1.51): m.boite(x + 0.006, QUAI - 0.14, 2.56, x + 1.504, QUAI + 0.004, 3.15, 'pierre_c', sans='yxXZ')
    il = at.ilot(1.5, 0.30, bande_jaune, 'objets', cle='bande', dens=96)
    for x in np.arange(Q0, Q1 - 1e-6, 1.5): m.quad([(x, QUAI + 0.007, 3.55), (x + 1.5, QUAI + 0.007, 3.55), (x + 1.5, QUAI + 0.007, 3.25), (x, QUAI + 0.007, 3.25)], il=il, st=[(0, .3), (1.5, .3), (1.5, 0), (0, 0)], ombre=False, ton=None); il.fini = True
    m.plan('quai', (Q0 - 7, SOL, 9.6), (7, QUAI - SOL, 0), (0, 0, -7.0), 0.7); m.plan('pierre', (Q0, SOL, 9.6), (Q1 - Q0, 0, 0), (0, QUAI - SOL, 0), 1.5) if False else None
    # auvent : colonnes de fonte, consoles, tôle, lambrequin
    A0, A1 = -71.0, 25.0; m.objets()
    for x in np.arange(A0 + 3, A1, 6.0):
        m.tour((x, QUAI, 6.75), (0, 1, 0), [(0.20, 0), (0.20, 0.10), (0.15, 0.16), (0.15, 0.55), (0.11, 0.62), (0.085, 0.70), (0.075, 3.05), (0.11, 3.10), (0.13, 3.20), (0.10, 3.26), (0.10, 3.95)], 'fonte_verte', 10)
        for s, l in ((-1, 3.0), (1, 2.6)):
            z1 = 6.75 + s * l; p = [(x, 3.95, 6.75 + 0.06 * s), (x, 4.35, 6.75 + 0.35 * s), (x, 4.68, 6.75 + 0.95 * s), (x, 4.86, z1 - 0.2 * s)]; m.tube(p, 0.040, 'fonte_verte', 6); m.boite(x - 0.05, 4.86, min(6.75, z1), x + 0.05, 5.02, max(6.75, z1), 'fonte_verte_b', sans='zZ')
    for z in (3.70, 5.2, 6.75, 8.2, 9.4): m.boite(A0, 5.02, z - 0.05, A1, 5.14, z + 0.05, 'fonte_verte_b', sans='xX')
    m.plan('beton', (A0, 5.15, 3.45), (A1 - A0, 0, 0), (0, 0, 6.15), 1.6, groupe='beton'); m.objets(); it = at.ilot(6.0, 1.6, tole_auvent, 'objets', cle='tole', dens=40)
    for x in np.arange(A0, A1 - 1e-6, 6.0):
        for za, zb in ((3.4, 6.75), (6.75, 9.9)): ya, yb = 5.22 + 0.10 * abs(za - 6.75) / 3.35 * -1 + 0.16, 5.22 - 0.10 * abs(zb - 6.75) / 3.35 + 0.16; m.quad([(x, ya, za), (x, yb, zb), (x + 6, yb, zb), (x + 6, ya, za)], il=it, st=[(0, 0), (0, 1.6), (6, 1.6), (6, 0)])
    it.fini = True; la = at.ilot(2.0, 0.52, lambrequin, 'objets', cle='lambrequin', dens=112)
    for x in np.arange(A0, A1 - 1e-6, 2.0): m.quad([(x + 2, 4.78, 3.42), (x, 4.78, 3.42), (x, 5.30, 3.42), (x + 2, 5.30, 3.42)], il=la, st=[(0, .52), (2, .52), (2, 0), (0, 0)], dos=True)
    la.fini = True
    # lampes de l'auvent et lampadaires
    LP = []
    for x, on in LAMPES_AUVENT:
        m.objets(); m.tube([(x, 5.0, 5.2), (x, 4.52, 5.2)], 0.014, 'noir_b', 4); m.tour((x, 4.30, 5.2), (0, 1, 0), [(0.225, 0.0), (0.20, 0.06), (0.08, 0.14), (0.05, 0.22), (0.0, 0.23)], 'fonte_verte', 6); (m.lumieres() if on else m.objets()).tour((x, 4.30, 5.2), (0, 1, 0), [(0.0, -0.10), (0.085, -0.08), (0.12, 0.0), (0.15, 0.03)], 'ampoule' if on else 'opale_morte', 6)
        if on: LP.append((x, 4.12, 5.2, 0.12, 9.0, *(CHAUD * 6.8)))
    for x, on in LAMPADAIRES:
        m.objets(); m.tour((x, QUAI, 8.6), (0, 1, 0), [(0.16, 0), (0.16, 0.25), (0.08, 0.35), (0.055, 0.5), (0.045, 3.2), (0.07, 3.24), (0.05, 3.30), (0.0, 3.32)], 'fonte_verte', 8); m.tube([(x, QUAI + 3.1, 8.6), (x, QUAI + 3.55, 8.35), (x, QUAI + 3.60, 7.9), (x, QUAI + 3.42, 7.6)], 0.028, 'fonte_verte', 6); m.tour((x, QUAI + 3.18, 7.6), (0, 1, 0), [(0.24, 0.0), (0.20, 0.07), (0.07, 0.15), (0.0, 0.26)], 'fonte_verte', 6)
        (m.lumieres() if on else m.objets()).tour((x, QUAI + 3.18, 7.6), (0, 1, 0), [(0.0, -0.11), (0.09, -0.08), (0.13, 0.0), (0.16, 0.03)], 'ampoule' if on else 'opale_morte', 6)
        if on: LP.append((x, QUAI + 3.0, 7.6, 0.12, 10.0, *(CHAUD * 7.5)))
    batiment(m, at, LP); mobilier(m, at, LP)
    # face aux voies : mur de soutènement, garde-corps, poteaux télégraphiques, signal, château d'eau
    m.plan('pierre', (X0, SOL, -8.6), (X1 - X0, 0, 0), (0, 5.2, 0), 2.6); m.plan('terre', (X0, SOL + 5.2, -8.6), (X1 - X0, 0, 0), (0, 0.6, -14), 7.0); m.objets(); m.boite(X0, 4.42, -8.72, X1, 4.62, -8.42, 'pierre_c', sans='xXy')
    for x in np.arange(-126, 44, 17.0):
        m.tube([(x, SOL + 5.2, -10.2), (x + 0.05, 11.2, -10.2)], 0.11, 'traverse', 6)
        for y in (10.2, 10.8): m.boite(x - 0.05, y, -11.0, x + 0.05, y + 0.10, -9.4, 'traverse')
        for y, z in ((10.35, -10.85), (10.95, -9.55), (10.95, -10.85)):
            if True:
                a, b = np.array([x, y, z]), np.array([x + 17, y, z]); pts = [a + (b - a) * q + np.array([0, -0.75 * 4 * q * (1 - q), 0]) for q in np.linspace(0, 1, 4)]; m.tube(pts, 0.012, 'noirci', 3)
    m.objets(); m.tube([(-81, SOL, -2.55), (-81, 5.4, -2.55)], 0.07, 'zinc', 8); m.boite(-81.14, 4.3, -2.80, -80.86, 5.5, -2.30, 'noirci'); m.tour((-81.14, 5.18, -2.55), (-1, 0, 0), [(0.13, 0.0), (0.14, 0.16), (0.11, 0.16)], 'noirci', 10); m.tour((-81.14, 4.72, -2.55), (-1, 0, 0), [(0.13, 0.0), (0.14, 0.16), (0.11, 0.16)], 'noirci', 10); m.lumieres(); m.tour((-81.16, 5.18, -2.55), (-1, 0, 0), [(0.10, 0.0), (0.0, 0.03)], 'rouge_feu2', 10); m.objets()
    for a in range(4): q = a * 1.5708 + 0.785; m.tube([(-22 + 2.1 * np.cos(q), 4.4, -17 + 2.1 * np.sin(q)), (-22 + 1.6 * np.cos(q), 11.2, -17 + 1.6 * np.sin(q))], 0.13, 'rouille', 6)
    m.tour((-22, 11.2, -17), (0, 1, 0), [(0.3, -0.7), (2.6, 0.2), (2.7, 0.3), (2.7, 3.6), (2.9, 3.62), (0.0, 4.9)], 'zinc', 14)
    portail(m, at, 45.0)
    sc = Scene(m.ombres()); f = lumiere(sc, LP, ((0.060, 0.080, 0.130), (0.030, 0.032, 0.045)), 0.42, 3.0, 24); g = lumiere(sc, LP, ((0.075, 0.095, 0.145), (0.045, 0.045, 0.055)), 0.42, 1.2, 32); m.ecl.update(nappe=f, objets=g); m.ecl_vide.update(m.ecl)
    finir(at, m, vers)


def finir(at, m, vers):
    at.cuire(); os.makedirs(vers + '/textures/cine/decor', exist_ok=True); os.makedirs(vers + '/cine', exist_ok=True); at.image.save(vers + '/textures/' + at.tex + '.png', optimize=True); print('  %s : %d faces %s, %d Ko' % (m.nom, m.faces(), {g['nom']: len(g['q']) for g in m.groupes.values()}, m.ecrire(vers + '/cine/%s.bin' % m.nom) // 1024), flush=True)


def bande_jaune(X):
    s, t = X['s'], X['t']; c = M.email(s, t, col(226, 172, 40), 770); d = np.hypot((s / 0.075) % 1 - 0.5, (t / 0.075) % 1 - 0.5) * 0.075; c = M.cuire(dict(X), c, 0.006 * np.sqrt(np.clip(1 - (d / 0.020) ** 2, 0, 1)), 1.0, 1.0); return melange(c, col(92, 80, 66), 0.65 * pas(0.42, 0.72, fbm(s, t, 0.18, 771, 5)))


def tole_auvent(X):
    s, t = X['s'], X['t']; c = M.ton(M.matiere('CorrugatedSteel007A', s, t, 1.5, 1.3), col(112, 118, 120)); return melange(c, M.rouille(s, t), 0.7 * pas(0.55, 0.72, fbm(s, t, 0.7, 772, 5)))


def lambrequin(X):
    """Bandeau de bois découpé en festons, vert et crème, écaillé (fond percé)."""
    s, t, H = X['s'], X['t'], X['haut']; u = (s % 0.20) - 0.10; bas = 0.36 + 0.10 * np.sqrt(np.clip(1 - (u / 0.10) ** 2, 0, 1)); trou = np.hypot(u, t - 0.355) < 0.024; c = M.email(s, t, col(226, 208, 164), 780); c = np.where((t < 0.13)[..., None], M.email(s, t, col(24, 74, 58), 781), c); h = 0.02 * (t < 0.13) + 0.006 * pas(0.004, 0.010, np.abs(np.abs(u) - 0.10)); c = M.cuire(X, c, h, 1.2, 1.0); k, r = M.ecailles(s, t, 0.55 + 0.4 * pas(0.06, 0.0, bas - t), 0.62, 782, 0.09); c = melange(c, col(122, 92, 64), k); return np.concatenate([c, ((t < bas) & ~trou).astype(float)[..., None]], 2)


def talus(m, at, X0, X1):
    """Derrière le quai : le terrain remonte en talus broussailleux, clôture, fourrés et sapins ; plus aucun vide jusqu'à l'horizon."""
    Z = [9.6, 13.5, 16.5, 20, 25, 36, 130]; H = [SOL, SOL + 0.1, SOL + 1.2, SOL + 2.6, SOL + 3.4, SOL + 4.2, SOL + 9]; xs = np.arange(X0 - 40, X1 + 30.1, 6.0); bos = lambda x, i: 0 if i < 1 else (M.fbm(np.array(x), np.array(Z[i]), 5.0, 850, 3) - 0.5) * min(1.6, 0.4 * i); G = [[(x, H[i] + bos(x, i), Z[i]) for i in range(len(Z))] for x in xs]; m.groupe('terre', at=TU['terre'], genre='nappe')
    for a in range(len(xs) - 1):
        for i in range(len(Z) - 1): m.quad([G[a][i + 1], G[a + 1][i + 1], G[a + 1][i], G[a][i]], st=[(xs[a], Z[i + 1]), (xs[a + 1], Z[i + 1]), (xs[a + 1], Z[i]), (xs[a], Z[i])])
    sol = lambda x, z: float(np.interp(z, Z, H)) + (float(M.fbm(np.array(x), np.array(z), 5.0, 850, 3)) - 0.5) * 0.8 * (z > 13); r = np.random.default_rng(12); m.objets(); bu = [at.ilot(2.4, 1.7, buisson(860 + k), 'objets', cle='buisson%d' % k, dens=72) for k in range(2)]; sa = at.ilot(3.2, 7.0, sapin, 'objets', cle='sapin', dens=40)
    def pose(x, z, il, L, HH, k):
        a0 = r.uniform(0, 3.14); y = sol(x, z) - 0.10
        for a in (a0, a0 + 1.5708): dx, dz = np.cos(a) * L * k / 2, np.sin(a) * L * k / 2; m.quad([(x - dx, y, z - dz), (x + dx, y, z + dz), (x + dx, y + HH * k, z + dz), (x - dx, y + HH * k, z - dz)], il=il, st=[(0, HH), (L, HH), (L, 0), (0, 0)], dos=True)
    for i in range(84):
        x, z = r.uniform(X0 - 5, X1 + 8), 13.5 + 13 * r.random() ** 1.5
        if -42 < x < 14 and z < 17: continue
        pose(x, z, bu[i % 2], 2.4, 1.7, r.uniform(0.7, 1.5))
    for i in range(36): pose(r.uniform(X0 - 30, X1 + 20), r.uniform(21, 52), sa, 3.2, 7.0, r.uniform(0.8, 1.5))
    for il in bu + [sa]: il.fini = True
    for x in np.arange(-132, X1, 6.0):                                          # clôture de lattes grises, trouée
        y = sol(x, 12.6)
        if -42 < x < 14: continue
        m.boite(x - 0.05, y - 0.1, 12.55, x + 0.05, y + 1.25, 12.65, 'traverse', sans='y')
        if r.random() < 0.8:
            for h in (0.45, 0.95): m.boite(x, y + h, 12.54, x + 6.0, y + h + 0.10, 12.57, 'planche', sans='xXyY')


def buisson(g):
    def f(X):
        """Fourré : rameaux sombres et feuilles éparses (fond percé)."""
        s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = np.zeros(s.shape + (3,)) + col(70, 54, 40); y = H - t; forme = 1.0 - np.hypot((s - L / 2) / (L / 2), (y - H * 0.45) / (H * 0.55)); u = np.abs(((s - L / 2) / (0.25 + 0.75 * y / H) + 0.06 * M.fbm(s, t, 0.3, g)) % 0.16 - 0.08); branche = (u < 0.010 + 0.010 * (1 - y / H)) & (forme > 0.12 * M.bruit(s, t, 0.07, g + 1))
        n = M.bruit(s, t, (0.045, 0.060), g + 2) * 0.55 + M.bruit(s, t, (0.022, 0.030), g + 3) * 0.45; fe = n > 0.78 - 0.46 * np.clip(forme * 1.6, 0, 1); a = (fe & (forme > 0.02)) | branche; k = M.bruit(s, t, 0.035, g + 4)[..., None]; v = melange(np.zeros(s.shape + (3,)) + col(58, 72, 38), np.zeros(s.shape + (3,)) + col(112, 116, 62), k[..., 0]) * (0.55 + 0.6 * y / H)[..., None]
        return np.concatenate([np.where(fe[..., None], v, c), a.astype(float)[..., None]], 2)
    return f


def sapin(X):
    """Sapin : étages de branches tombantes (fond percé)."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; y = (H - t) / H; d = np.abs(s - L / 2) / (L / 2); et = (y * 9 + d * 1.6) % 1; larg = np.clip(1.02 - y, 0, 1) * (0.62 + 0.38 * et); n = M.bruit(s, t, (0.05, 0.10), 870); a = (d < larg * (0.80 + 0.35 * n)) & (y > 0.07) & (n + 0.6 * et > 0.32) | ((d < 0.035) & (y < 0.9)); k = M.bruit(s, t, (0.03, 0.08), 871); c = melange(np.zeros(s.shape + (3,)) + col(30, 46, 36), np.zeros(s.shape + (3,)) + col(72, 90, 62), k * (0.4 + 0.6 * et)); return np.concatenate([np.where(((d < 0.035) & (y < 0.12))[..., None], col(64, 48, 36), c), a.astype(float)[..., None]], 2)


def batiment(m, at, LP):
    """Façade du bâtiment voyageurs : brique, chaînages de pierre, portes et fenêtres cintrées éclairées, corniche, étage sombre."""
    x0, x1, z, H = -38.0, 10.0, 9.62, 8.2; m.objets(); por = at.ilot(1.70, 3.0, porte_gare, 'objets', cle='porte_gare', dens=96); fen = at.ilot(1.50, 2.2, fenetre_gare, 'objets', cle='fenetre_gare', dens=80); fh = at.ilot(1.20, 1.70, fenetre_haute, 'objets', cle='fenetre_haute', dens=72)
    n = int((x1 - x0) / 4)
    for i in range(n):
        a = x0 + 4 * i; mi = a + 2; pt = i % 3 == 1; w, h, y = (0.85, 3.0, QUAI) if pt else (0.75, 2.2, QUAI + 0.95); allume = i in (1, 2, 5, 7, 10)
        for u0, u1, v0, v1 in ((a, mi - w, QUAI, 5.15), (mi + w, a + 4, QUAI, 5.15), (mi - w, mi + w, y + h, 5.15), *(() if pt else ((mi - w, mi + w, QUAI, y),))):
            if v1 - v0 > 0.02: m.plan('brique', (u1, v0, z), (u0 - u1, 0, 0), (0, v1 - v0, 0), 1.3, st0=(-u1, -v0))
        m.plan('brique', (a + 4, 5.15, z), (-4, 0, 0), (0, H - 5.15, 0), 2.0, st0=(-a - 4, -5.15)); m.objets()
        il, L, HH = (por, 1.70, 3.0) if pt else (fen, 1.50, 2.2); (m.objets()); q = [(mi + w, y, z + 0.22), (mi - w, y, z + 0.22), (mi - w, y + h, z + 0.22), (mi + w, y + h, z + 0.22)]; m.quad(q, il=il, st=[(0, HH), (L, HH), (L, 0), (0, 0)])
        for s in (-1, 1): m.boite(mi + s * w - (0.16 if s < 0 else 0), y, z - 0.05, mi + s * w + (0.16 if s > 0 else 0), y + h + 0.02, z + 0.24, 'pierre_c', sans='yZ')
        m.boite(mi - w - 0.16, y + h, z - 0.07, mi + w + 0.16, y + h + 0.24, z + 0.24, 'pierre_c', sans='Z')
        if not pt: m.boite(mi - w - 0.2, y - 0.12, z - 0.14, mi + w + 0.2, y, z + 0.24, 'pierre_c', sans='Z')
        if allume: m.lumieres(); u = w - 0.13; m.quad([(mi + u, y + (1.0 if pt else 0.15), z + 0.205), (mi - u, y + (1.0 if pt else 0.15), z + 0.205), (mi - u, y + h - 0.15, z + 0.205), (mi + u, y + h - 0.15, z + 0.205)], sw='vitre_chaude', uv=[[0, 1], [1, 1], [1, 0], [0, 0]]); LP.append((mi, y + h * 0.60, z - 0.15, 0.4, 5.5, *(np.array([1.0, 0.58, 0.24]) * 1.7))); m.objets()
        m.quad([(mi + 0.6, 6.0, z - 0.012), (mi - 0.6, 6.0, z - 0.012), (mi - 0.6, 7.7, z - 0.012), (mi + 0.6, 7.7, z - 0.012)], il=fh, st=[(0, 1.7), (1.2, 1.7), (1.2, 0), (0, 0)])
        m.boite(a - 0.17, QUAI, z - 0.05, a + 0.17, H, z + 0.1, 'pierre_c', sans='yYZ')
    por.fini = fen.fini = fh.fini = True; m.boite(x0 - 0.3, QUAI, z - 0.10, x1 + 0.3, QUAI + 0.45, z + 0.05, 'pierre_c', sans='yZ') if False else None; m.boite(x0 - 0.3, H, z - 0.35, x1 + 0.3, H + 0.35, z + 0.3, 'pierre_c', sans='Z')
    m.plan('terre', (x1 + 0.4, H + 0.35, z - 0.3), (x0 - x1 - 0.8, 0, 0), (0, 2.6, 4.0), 2.0) if False else None; m.objects = None; m.objets(); it = at.ilot(4.0, 3.0, ardoises, 'objets', cle='ardoises', dens=48)
    for a in np.arange(x0 - 0.4, x1, 4.0): b = min(a + 4.0, x1 + 0.4); m.quad([(b, H + 0.35, z - 0.40), (a, H + 0.35, z - 0.40), (a, H + 2.8, z + 3.4), (b, H + 2.8, z + 3.4)], il=it, st=[(0, 3), (b - a, 3), (b - a, 0), (0, 0)])
    it.fini = True
    for x in (-30.0, -4.0): m.boite(x - 0.45, H + 1.2, z + 1.2, x + 0.45, H + 4.0, z + 2.0, 'pierre_c', sans='y')
    for x in (x0, x1): s = -1 if x == x0 else 1; m.plan('brique', (x, QUAI, z if s < 0 else z + 4), (0, 0, 4 if s < 0 else -4), (0, H - QUAI, 0), 1.2)


def ardoises(X): s, t = X['s'], X['t']; c = M.ton(M.matiere('RoofingTiles003', s, t, 2.0, 1.4), col(78, 84, 98)); return melange(c, col(74, 92, 48), 0.5 * pas(0.60, 0.75, fbm(s, t, 0.5, 790)))


def porte_gare(X):
    """Double porte vitrée de la salle d'attente, vert et laiton, un carreau cassé, une chaîne."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = M.email(s, t, col(24, 74, 58), 791); u = np.abs(s - L / 2); h = np.zeros(s.shape); r = M.rect(u, t, L / 4, H * 0.36, L / 4 - 0.12, H * 0.28, 0.02); g = r < 0; v = np.zeros(s.shape + (3,)) + col(26, 32, 38); v = v * (1 + 1.4 * pas(0.3, 0.5, (s + t) % 0.9) * (1 - pas(0.6, 0.7, (s + t) % 0.9)))[..., None]; c = np.where(g[..., None], v, c); h -= 0.03 * g; q = M.rect(u, t, L / 4, H * 0.82, L / 4 - 0.12, H * 0.11, 0.0); h += M.moulure(q) * 1.4; h -= 0.02 * pas(0.010, 0.004, u); b = M.rect(u, t, 0.10, H * 0.60, 0.018, 0.13, 0.01); c = np.where((b < 0)[..., None], M.laiton(s, t), c); h += 0.02 * (b < 0)
    k, w = M.ecailles(s, t, 0.9 * pas(H * 0.80, H, t), 0.60, 792); c = melange(c, col(150, 116, 78), k); return M.cuire(X, c, h, 1.1, 1.0)


def fenetre_gare(X):
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = M.email(s, t, col(226, 208, 164), 793); a = np.abs(((s - 0.10) / ((L - 0.20) / 3)) % 1 - 0.5); b = np.abs(((t - 0.10) / ((H - 0.20) / 4)) % 1 - 0.5); g = (a < 0.44) & (b < 0.45) & (np.minimum(s, L - s) > 0.10) & (np.minimum(t, H - t) > 0.10); v = np.zeros(s.shape + (3,)) + col(22, 28, 36); v = v * (1 + 1.6 * pas(0.3, 0.5, (s * 0.8 + t) % 1.0) * (1 - pas(0.6, 0.7, (s * 0.8 + t) % 1.0)))[..., None]; c = np.where(g[..., None], v, c); return M.cuire(X, c, 0.02 * ~g, 1.1, 1.0)


def fenetre_haute(X): return fenetre_gare(dict(X)) * 0.9


def mobilier(m, at, LP):
    P = QUAI; m.objets()
    for x, tombe in ((-90, 0), (-61, 0), (-44, 1), (-27, 0), (-9, 0)):                            # bancs : pieds de fonte, lattes
        A.pose(m, x, P + (0.42 if tombe else 0), 8.75 if not tombe else 7.9, 0 if not tombe else 24, 0, 90 if tombe else 0)
        for u in (-0.85, 0.85): m.tube([(u, 0.0, -0.28), (u, 0.40, -0.24), (u, 0.42, 0.20), (u, 0.92, 0.32)], 0.026, 'fonte_verte', 5); m.tube([(u, 0.0, 0.26), (u, 0.42, 0.18)], 0.026, 'fonte_verte', 5)
        for y, z in ((0.45, -0.24), (0.45, -0.12), (0.45, 0.0), (0.45, 0.12)): m.boite(-1.05, y - 0.018, z - 0.048, 1.05, y + 0.018, z + 0.048, 'bois_banc', sans='yxX')
        for y, z in ((0.60, 0.235), (0.72, 0.262), (0.84, 0.290)): m.boite(-1.05, y - 0.045, z - 0.016, 1.05, y + 0.045, z + 0.016, 'bois_banc', sans='yxX')
        m.oter()
    # chariot à bagages chargé, valises abandonnées le long du quai
    A.pose(m, -56.0, P, 7.9, 12); m.boite(-0.95, 0.38, -0.50, 0.95, 0.44, 0.50, 'bois_banc')
    for u in (-0.65, 0.65):
        for z in (-0.46, 0.46): m.tour((u, 0.19, z), (0, 0, 1 if z > 0 else -1), [(0.19, -0.03), (0.19, 0.03), (0.05, 0.035), (0.0, 0.05)], 'noir', 12)
    m.tube([(-0.95, 0.42, -0.35), (-1.12, 1.15, -0.35), (-1.12, 1.15, 0.35), (-0.95, 0.42, 0.35)], 0.022, 'fonte_verte', 6)
    A.valise(m, at, -0.55, 0.445, 0.0, 'brun', 88, (0.80, 0.26, 0.50)); A.valise(m, at, 0.10, 0.445, 0.12, 'vert', 84, (0.70, 0.24, 0.46)); A.valise(m, at, 0.62, 0.445, -0.05, 'sable', 96); A.valise(m, at, -0.20, 0.71, 0.02, 'bordeaux', 80); m.oter()
    for x, z, k, a, d in ((-79.5, 6.0, 'brun', 20, 0), (-73.0, 4.9, 'bordeaux', 70, 1), (-66.2, 6.6, 'vert', -30, 0), (-52.3, 5.1, 'sable', 10, 1), (-47.6, 6.1, 'noir', 55, 0), (-38.6, 4.7, 'bordeaux', 40, 0), (-20, 5.6, 'vert', 15, 1)): A.valise(m, at, x, P + 0.012, z, k, a, debout=bool(d))
    for x, z, a in ((-70.4, 5.7, 40), (-34.6, 5.4, 110)): A.valise_ouverte(m, at, x, P + 0.01, z, 'sable', a)
    jo = at.ilot(0.42, 0.58, feuille, 'objets', cle='journal', dens=150); r = np.random.default_rng(4)
    for _ in range(26): A.pose(m, r.uniform(-92, 5), P + 0.010 + 0.003 * r.random(), r.uniform(3.8, 8.4), r.uniform(0, 360), r.uniform(-2, 2), r.uniform(-2, 2)); m.quad([(-.21, 0, .29), (.21, 0, .29), (.21, 0, -.29), (-.21, 0, -.29)], il=jo, st=[(0, .58), (.42, .58), (.42, 0), (0, 0)], ombre=False); m.oter()
    jo.fini = True
    # kiosque à journaux
    k0, k1, z0, z1 = -51.2, -48.4, 7.35, 9.35; m.boite(k0, P, z0, k1, P + 0.95, z1, 'fonte_verte', sans='y'); m.boite(k0 - 0.08, P + 0.95, z0 - 0.22, k1 + 0.08, P + 1.01, z1, 'bois_banc', sans='')
    for x in (k0 + 0.05, k1 - 0.05): m.boite(x - 0.05, P + 1.0, z0, x + 0.05, P + 2.55, z0 + 0.1, 'fonte_verte_b', sans='yY')
    dv = at.ilot(2.7, 1.50, journaux, 'objets', cle='journaux', dens=128); m.quad([(k1, P + 1.02, z0 + 0.55), (k0, P + 1.02, z0 + 0.55), (k0, P + 2.52, z0 + 0.55), (k1, P + 2.52, z0 + 0.55)], il=dv, st=[(0, 1.5), (2.7, 1.5), (2.7, 0), (0, 0)])
    for x, s in ((k0, -1), (k1, 1)): m.boite(x - 0.03, P + 0.95, z0 + 0.1, x + 0.03, P + 2.55, z1, 'fonte_verte', sans='yY')
    m.boite(k0 - 0.30, P + 2.55, z0 - 0.45, k1 + 0.30, P + 2.66, z1 + 0.1, 'fonte_verte_b'); m.profil([(k0 - 0.2, P + 2.66, z0 - 0.35), (k0 - 0.2, P + 3.0, (z0 + z1) / 2), (k0 - 0.2, P + 2.66, z1)][::-1], (1, 0, 0), k1 - k0 + 0.4, sw='zinc'); en = at.ilot(2.2, 0.34, M.plaque(col(128, 20, 26), col(246, 234, 204), [('JOURNAUX', 0.5, 0.5, 0.56)], col(222, 176, 84), 0.2), 'objets', cle='enseigne_j', dens=128); m.quad([(k1 - 0.3, P + 2.68, z0 - 0.46), (k0 + 0.3, P + 2.68, z0 - 0.46), (k0 + 0.3, P + 3.02, z0 - 0.46), (k1 - 0.3, P + 3.02, z0 - 0.46)], il=en, st=[(0, .34), (2.2, .34), (2.2, 0), (0, 0)], dos=False)
    m.lumieres(); m.tour((-49.8, P + 2.42, z0 + 0.25), (0, 1, 0), [(0, -0.05), (0.05, 0), (0, 0.05)], 'ampoule', 7); LP.append((-49.8, P + 2.25, z0 + 0.20, 0.06, 5.0, *(CHAUD * 2.4))); m.objets()
    # horloge à deux faces, panneaux de gare, tableau des départs
    m.tour((-40.0, 4.05, 5.2), (0, 0, 1), [(0.49, -0.08), (0.49, 0.08)], 'fonte_verte', 12); m.tube([(-40.0, 4.55, 5.2), (-40.0, 5.05, 5.2)], 0.03, 'fonte_verte', 6)
    for s in (1, -1): pass
    m.lumieres(); ca = at.ilot(0.92, 0.92, cadran, 'sans', cle='cadran_h', dens=224); a = np.arange(12) * np.pi / 6
    for s in (1, -1): p = [(-40.0 + 0.455 * np.cos(q) * s, 4.05 + 0.455 * np.sin(q), 5.2 + 0.092 * s) for q in a]; m.disque_pts(p, None, il=ca, st=[(0.46 + 0.455 * np.cos(q), 0.46 - 0.455 * np.sin(q)) for q in a])
    ca.fini = True; LP.append((-40.0, 4.05, 4.6, 0.3, 4.0, 0.9, 0.75, 0.5)); LP.append((-40.0, 4.05, 5.8, 0.3, 4.0, 0.9, 0.75, 0.5)); m.objets()
    # l'horloge et les panneaux se lisent en courant le long du quai : face vers -x
    pg = at.ilot(2.3, 0.46, panneau_gare('BELCOURT'), 'objets', cle='panneau_g', dens=128)
    for x in (-64.0, -30.0, 2.0):
        for s in (-1, 1): m.quad([(x + 0.03 * s, 3.72, 5.2 + 1.15 * s), (x + 0.03 * s, 3.72, 5.2 - 1.15 * s), (x + 0.03 * s, 4.18, 5.2 - 1.15 * s), (x + 0.03 * s, 4.18, 5.2 + 1.15 * s)], il=pg, st=[(0, .46), (2.3, .46), (2.3, 0), (0, 0)])
        for z in (4.3, 6.1): m.tube([(x, 4.18, z), (x, 5.02, z)], 0.014, 'noir_b', 4)
    pg.fini = True; tb = at.ilot(2.4, 1.35, tableau, 'sans', cle='tableau', dens=144); m.boite(-55.10, 3.25, 5.0, -54.94, 4.66, 7.46, 'noirci'); m.lumieres(); m.quad([(-55.11, 3.28, 5.03), (-55.11, 3.28, 7.43), (-55.11, 4.63, 7.43), (-55.11, 4.63, 5.03)], il=tb, st=[(0, 1.35), (2.4, 1.35), (2.4, 0), (0, 0)]); m.objets()
    for z in (5.3, 7.1): m.tube([(-55.02, 4.66, z), (-55.02, 5.02, z)], 0.02, 'noir_b', 4)
    # affiches sur la façade, poubelle, barrières renversées, fût qui brûle
    for i, (x, v, sl, ge) in enumerate(((-38 + 5.0, 'VALMONT', 'SON LAC, SES SOURCES', 'lac'), (-38 + 17, 'PORT-MARGOT', 'LA MER AU BOUT DE LA LIGNE', 'mer'), (-38 + 29.0, 'VALMONT', 'SON LAC, SES SOURCES', 'lac'))): ia = at.ilot(0.95, 1.38, M.affiche(v, sl, ge), 'objets', cle='affiche_g_' + ge, dens=128); m.quad([(x + 0.475, P + 1.05, 9.595), (x - 0.475, P + 1.05, 9.595), (x - 0.475, P + 2.43, 9.595), (x + 0.475, P + 2.43, 9.595)], il=ia, st=[(0, 1.38), (.95, 1.38), (.95, 0), (0, 0)], ombre=False); ia.fini = True
    for x in (-58.5, -18.0): m.tour((x, P, 8.9), (0, 1, 0), [(0.22, 0), (0.25, 0.70), (0.27, 0.74), (0.22, 0.74), (0.20, 0.2), (0, 0.2)], 'fonte_verte', 12)
    for x, z, a, c in ((-86, 5.0, 30, 82), (-83.6, 6.3, -14, 0), (-81.5, 4.6, 64, 84)):
        A.pose(m, x, P + 0.03, z, a, c)
        for y in (0.12, 0.95): m.tube([(-1.05, y, 0), (1.05, y, 0)], 0.022, 'zinc', 5)
        for u in np.arange(-1.05, 1.06, 0.21): m.tube([(u, 0.12, 0), (u, 0.95, 0)], 0.013 if abs(u) < 1.04 else 0.022, 'zinc', 4)
        for u in (-0.8, 0.8): m.tube([(u, 0.02, -0.28), (u, 0.02, 0.28)], 0.02, 'zinc', 4)
        m.oter()
    m.tour((-77.5, P, 7.7), (0, 1, 0), [(0.29, 0), (0.29, 0.28), (0.305, 0.30), (0.29, 0.32), (0.29, 0.58), (0.305, 0.60), (0.29, 0.62), (0.29, 0.88), (0.26, 0.88), (0.25, 0.60), (0.0, 0.58)], 'rouille', 14); LP.append((-77.5, P + 1.15, 7.7, 0.20, 7.0, 6.0, 2.6, 0.75))


def portail(m, at, x, h=9.6):
    """Entrée du tunnel : arc de pierre de taille, mur de soutènement, corniche, plaque."""
    TL, TH, TV = 4.3, 4.9, 7.2; prof = [(-TL, SOL), (-TL, SOL + TH)] + [(TL * np.cos(a), SOL + TH + (TV - TH) * np.sin(a)) for a in np.linspace(np.pi, 0, 13)][1:-1] + [(TL, SOL + TH), (TL, SOL)]
    m.objets(); ex = [(z * 1.17, (y - SOL) * 1.10 + SOL) for z, y in prof]
    for i in range(len(prof) - 1): a, b, c, d = prof[i], prof[i + 1], ex[i + 1], ex[i]; m.quad([(x - 0.22, a[1], a[0]), (x - 0.22, d[1], d[0]), (x - 0.22, c[1], c[0]), (x - 0.22, b[1], b[0])][::-1], sw='pierre_c'); m.quad([(x - 0.22, a[1], a[0]), (x - 0.22, b[1], b[0]), (x + 0.6, b[1], b[0]), (x + 0.6, a[1], a[0])][::-1], sw='pierre_c'); m.quad([(x - 0.22, d[1], d[0]), (x, d[1], d[0]), (x, c[1], c[0]), (x - 0.22, c[1], c[0])], sw='pierre_c')
    haut = lambda z: np.interp(z, [p[0] for p in ex[1:-1]], [p[1] for p in ex[1:-1]]); zs = np.concatenate([np.arange(-20, -5.0, 1.5), np.linspace(-5.03, 5.03, 13), np.arange(6.5, 21, 1.5)])
    for a, b in zip(zs[:-1], zs[1:]):
        ya, yb = (SOL if abs(a) > 5.02 else haut(a)), (SOL if abs(b) > 5.02 else haut(b))
        if abs(a) > 5.02 or abs(b) > 5.02: ya = yb = SOL if not (abs(a) < 5.05 and abs(b) < 5.05) else ya
        m.groupe('pierre', at=TU['pierre'], genre='nappe'); m.quad([(x, ya, a), (x, yb, b), (x, h, b), (x, h, a)], st=[(a, -ya), (b, -yb), (b, -h), (a, -h)])
    m.objets(); m.boite(x - 0.35, h, -20, x + 0.4, h + 0.45, 20, 'pierre_c', sans='zZX')


# ------------------------------------------------------------------------------------------------ section de tunnel
LAMPES_X = (6.0, 18.0, 30.0, 42.0)


def profil_tunnel():
    TL, TH, TV = 4.3, 4.9, 7.2; p = [(-TL, SOL), (-TL, SOL + 2.4), (-TL, SOL + TH)] + [(TL * np.cos(a), SOL + TH + (TV - TH) * np.sin(a)) for a in np.linspace(np.pi, 0, 9)][1:-1] + [(TL, SOL + TH), (TL, SOL + 2.4), (TL, SOL)]; return p


def tunnel(vers):
    at = Atelier('cine/decor/tunnel', 1024, 1024, 80); nuances(at); m = Decor(at, 'tunnel'); S = 48.0; pr = profil_tunnel(); L = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pr[:-1], pr[1:])])]); m.groupe('voute', at=TU['voute'], genre='nappe')
    niches = [(3.0, -1), (12.0, 1), (24.0, -1), (36.0, 1)]
    for i in range(48):
        for j in range(len(pr) - 1):
            a, b = pr[j], pr[j + 1]; c = -1 if a[0] < 0 else 1
            if any(abs(i + 0.5 - (x + 0.5)) < 1.0 and s == c for x, s in niches) and max(a[1], b[1]) <= SOL + 2.45 and abs(a[0]) > 4.2 and abs(b[0]) > 4.2: continue
            m.quad([(i, a[1], a[0]), (i, b[1], b[0]), (i + 1, b[1], b[0]), (i + 1, a[1], a[0])][::-1], st=[(i * 48.1 / 48, L[j]), (i * 48.1 / 48, L[j + 1]), ((i + 1) * 48.1 / 48, L[j + 1]), ((i + 1) * 48.1 / 48, L[j])][::-1])
    for x, s in niches:                                                          # refuges voûtés
        z0, z1 = 4.3 * s, 5.4 * s; xa, xb = x - 0.0, x + 1.0
        for (p, q) in (((xa, z0), (xa, z1)), ((xa, z1), (xb, z1)), ((xb, z1), (xb, z0))):
            k = [(p[0], SOL, p[1]), (q[0], SOL, q[1]), (q[0], SOL + 2.4, q[1]), (p[0], SOL + 2.4, p[1])]; l = np.hypot(q[0] - p[0], q[1] - p[1]); st = [(0, 2.4), (l, 2.4), (l, 0), (0, 0)]; m.quad(k[::-1] if s > 0 else k, st=st[::-1] if s > 0 else st)
        k = [(xa, SOL + 2.4, z0), (xb, SOL + 2.4, z0), (xb, SOL + 2.4, z1), (xa, SOL + 2.4, z1)]; m.quad(k if s > 0 else k[::-1], st=[(0, 0), (1, 0), (1, 1), (0, 1)]); m.objets()
        for w in (xa - 0.12, xb): m.boite(w, SOL, min(4.12 * s, 4.42 * s), w + 0.12, SOL + 2.52, max(4.12 * s, 4.42 * s), 'pierre_c', sans='y')
        m.boite(xa - 0.12, SOL + 2.4, min(4.12 * s, 4.42 * s), xb + 0.12, SOL + 2.62, max(4.12 * s, 4.42 * s), 'pierre_c'); m.groupe('voute', at=TU['voute'], genre='nappe')
    m.plan('ballast', (0, SOL, 4.3), (S, 0, 0), (0, 0, -1.6), 2.4); m.plan('ballast', (0, SOL, -2.7), (S, 0, 0), (0, 0, -1.6), 2.4)
    voie(m, 0, S); LP = []; m.objets()
    for x in np.arange(0, S, 6.0):                                               # arcs de pierre tous les six blocs
        for a, b in zip(pr[:-1], pr[1:]):
            f = lambda p: (p[0] * 0.955, SOL + (p[1] - SOL) * 0.965); c, d = f(a), f(b); m.quad([(x - 0.25, c[1], c[0]), (x + 0.25, c[1], c[0]), (x + 0.25, d[1], d[0]), (x - 0.25, d[1], d[0])], sw='pierre_c')
            for w, inv in ((x - 0.25, False), (x + 0.25, True)): k = [(w, a[1], a[0]), (w, c[1], c[0]), (w, d[1], d[0]), (w, b[1], b[0])]; m.quad(k if not inv else k[::-1], sw='pierre_c')
    for s in (1, -1):                                                            # câbles sur consoles, caniveau, conduite
        for i, (y, r) in enumerate(((2.76, 0.032), (2.92, 0.023), (3.08, 0.022))):
            pts = [(x, y - (0.05 if k % 2 else 0), 4.17 * s) for k, x in enumerate(np.arange(0, S + 0.1, 3.0))]; m.tube(pts, r, 'noirci' if i % 2 == 0 else 'caoutchouc', 5)
        for x in np.arange(3.0, S, 6.0): m.boite(x - 0.03, 2.66, min(4.05 * s, 4.3 * s), x + 0.03, 3.20, max(4.05 * s, 4.3 * s), 'rouille', sans='Z' if s > 0 else 'z')
        m.tube([(0, 0.25, 4.10 * s), (S / 2, 0.25, 4.10 * s), (S, 0.25, 4.10 * s)], 0.09, 'rouille', 7); m.boite(0, SOL, min(3.05 * s, 3.35 * s), S, SOL + 0.10, max(3.05 * s, 3.35 * s), 'pierre_c', sans='xXy')
    for i, x in enumerate(LAMPES_X):
        s = -1 if i % 2 == 0 else 1; z = 4.02 * s; m.objets(); m.boite(x - 0.34, 3.46, min(z, 4.3 * s), x + 0.34, 3.56, max(z, 4.3 * s), 'zinc'); m.tube([(x, 3.5, z), (x, 3.98, 4.22 * s)], 0.02, 'noirci', 4)
        m.lumieres(); m.tour((x - 0.27, 3.385, z), (1, 0, 0), [(0.0, 0.0), (0.06, 0.03), (0.06, 0.51), (0.0, 0.54)], 'ampoule', 8); LP += [(x + 48 * k, 3.34, z - 0.25 * s, 0.16, 9.5, 5.4, 3.5, 1.65) for k in (-1, 0, 1)]
    pk = at.ilot(0.50, 0.34, M.plaque(col(236, 226, 196), col(30, 28, 30), [('PK 47', 0.5, 0.5, 0.50)], col(30, 28, 30), 0.35), 'objets', cle='pk', dens=128); m.objets(); m.quad([(20.0, 1.55, 4.27), (19.5, 1.55, 4.27), (19.5, 1.89, 4.27), (20.0, 1.89, 4.27)], il=pk, st=[(0, .34), (.5, .34), (.5, 0), (0, 0)], ombre=False)
    Q = m.ombres(); sc = Scene(np.concatenate([Q + [48.0 * k, 0, 0] for k in (-1, 0, 1)])); f = lumiere(sc, LP, ((0.050, 0.055, 0.075), (0.040, 0.040, 0.050)), 0, 2.0, 24); m.ecl.update(nappe=f, objets=f); m.ecl_vide.update(m.ecl); finir(at, m, vers)


# ------------------------------------------------------------------------------------------------ terminus : la grotte
LAMPES_T = ((5, 4.6, -7.2), (15, 5.4, 9.6), (25, 5.2, -9.4), (34, 5.8, 10.2), (44, 4.6, -8.6), (53, 4.4, 7.4))
HEURTOIR, LONG = 52.0, 74.0


def derouler(G, bout, tours=60):
    """Place de l'image (mètres) en chaque point d'une grille de roche, la moins étirée possible : chaque triangle garde sa forme à une rotation près, les places
    s'accordent entre voisins (déroulé « aussi rigide que possible »). bout : lé vu de face (mur, fond), sinon le long de la grotte."""
    n, k = G.shape[:2]; N = n * k; P = G.reshape(-1, 3); I = np.arange(N).reshape(n, k); a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    if bout: U = np.stack([P[:, 2], -P[:, 1]], 1)
    else: l = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); l = l - l[:, k // 2:k // 2 + 1]; U = np.stack([P[:, 0], ndimage.gaussian_filter(l, (3, 0), mode='nearest').ravel()], 1)
    e1 = P[T[:, 1]] - P[T[:, 0]]; e2 = P[T[:, 2]] - P[T[:, 0]]; L = np.linalg.norm(e1, axis=1) + 1e-9; x = e1 / L[:, None]; z = np.cross(e1, e2); z = z / (np.linalg.norm(z, axis=1, keepdims=True) + 1e-9); y = np.cross(z, x); Q = np.stack([np.zeros((len(T), 2)), np.stack([L, np.zeros(len(T))], 1), np.stack([(e2 * x).sum(1), (e2 * y).sum(1)], 1)], 1)
    p, q = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; s = np.sign(np.median(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0])); Q[..., 1] *= s
    i, j = T[:, [0, 1, 2]].ravel(), T[:, [1, 2, 0]].ravel(); A = sparse.coo_matrix((np.ones(len(i)), (i, j)), (N, N)); A = (A + A.T).tocsr(); M_ = sparse.diags(np.asarray(A.sum(1)).ravel()) - A + sparse.coo_matrix(([1e-3], ([N // 2], [N // 2])), (N, N)); resoudre = splinalg.factorized(M_.tocsc()); dq = Q - Q[:, [1, 2, 0]]
    for _ in range(tours):
        du = U[T] - U[T[:, [1, 2, 0]]]; S = np.einsum('tka,tkb->tab', dq, du); t = np.arctan2(S[:, 0, 1] - S[:, 1, 0], S[:, 0, 0] + S[:, 1, 1]); co, si = np.cos(t), np.sin(t); w = np.stack([dq[..., 0] * co[:, None] - dq[..., 1] * si[:, None], dq[..., 0] * si[:, None] + dq[..., 1] * co[:, None]], -1)
        B = np.zeros((N, 2)); np.add.at(B, i, w.reshape(-1, 2)); np.add.at(B, j, -w.reshape(-1, 2)); B[N // 2] += 1e-3 * U[N // 2]; U = np.stack([resoudre(B[:, 0]), resoudre(B[:, 1])], 1)
    J = np.einsum('tka,tkb->tab', U[T] - U[T[:, [1, 2, 0]]], dq) @ np.linalg.inv(np.einsum('tka,tkb->tab', dq, dq)); g = np.linalg.svd(J)[1]; print('  déroulé : étirement %.2f à %.2f (9 faces sur 10)' % (1 / np.percentile(g[:, 0], 90), 1 / np.percentile(g[:, 1], 10))); return U.reshape(n, k, 2)


def terminus(vers):
    """Du portail (x = 0) au fond de la grotte : roche sculptée, étais, passerelle, wagonnets, chantier abandonné, heurtoir."""
    at = Atelier('cine/decor/terminus', 1024, 1024, 96); nuances(at); m = Decor(at, 'terminus'); LP = []
    def bruit3(P, t, g, n=4): return (M.fbm(P[..., 0] + 0.31 * P[..., 1], P[..., 2] - 0.27 * P[..., 1], t, g, n) + M.fbm(P[..., 1] + 0.2 * P[..., 0], P[..., 2] + 0.4 * P[..., 0], t, g + 50, n)) / 2
    nA, nX = 40, 74; T = np.linspace(np.pi, 0, nA + 1); X = np.linspace(0, LONG, nX + 1); G = np.zeros((nX + 1, nA + 1, 3))
    for i, x in enumerate(X):                                                    # gros volumes, puis bancs de roche en gradins, puis cassures
        o = pas(0, 9, x); fin = 1 - pas(LONG - 15, LONG, x) * 0.96; rz, ry = (6.2 + 10.6 * o) * max(0.05, fin), (9.0 + 7.0 * o) * max(0.10, fin); P = np.stack([np.full(nA + 1, x), SOL + ry * np.sin(T) ** 0.72, rz * np.cos(T)], 1); d = np.stack([np.zeros(nA + 1), np.sin(T), np.cos(T)], 1)
        gros = (bruit3(P, 9.0, 3) - 0.5) * 9.0 * o + (bruit3(P, 3.6, 5) - 0.5) * 3.8 * (0.4 + 0.6 * o); h = (P[:, 1] + 0.22 * x + 2.4 * bruit3(P, 7.0, 9)) / 1.55; b = np.floor(h) + pas(0.70, 0.98, h % 1); rec = np.array([M._h(np.float64(int(np.floor(v))), np.float64(3), 17) for v in b]); rec2 = np.array([M._h(np.float64(int(np.floor(v)) + 1), np.float64(3), 17) for v in b]); banc = (rec * (1 - b % 1) + rec2 * (b % 1) - 0.5) * 1.9
        P = P + d * (gros + banc * (0.35 + 0.65 * o) + (bruit3(P, 1.1, 7, 3) - 0.5) * 1.1)[:, None]; P[:, 0] += (bruit3(P, 1.6, 8) - 0.5) * 0.9 * (0 < i < nX); P[:, 1] = np.maximum(P[:, 1], SOL - 0.3); P[0, 1] = P[-1, 1] = SOL - 0.3; G[i] = P
    # l'image est posée sur la roche comme un papier peint qu'on lisse à la main : même grain partout ; trois lés : le mur du portail, la voûte, le fond
    m.groupe('roche', at=TU['roche'], genre='nappe'); iA, iF = int(np.searchsorted(X, 9.0)), int(np.searchsorted(X, LONG - 10))
    for a, b, bout in ((0, iA, True), (iA, iF, False), (iF, nX, True)):
        U = derouler(G[a:b + 1], bout)
        for i in range(a, b):
            for j in range(nA): k = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); m.quad([G[q] for q in k], st=[tuple(U[q[0] - a, q[1]]) for q in k])
    r = np.random.default_rng(21)                                                # concrétions pendues à la voûte
    for _ in range(28):
        i, j = r.integers(9, nX - 10), r.integers(int(nA * 0.28), int(nA * 0.72)); o = G[i, j] + [0, 0.5, 0]; l, w = r.uniform(0.7, 3.0), r.uniform(0.14, 0.42); n = 5; A_ = np.arange(n) * 2 * np.pi / n + r.uniform(0, 1); an = [(1.0, 0.0), (0.55, -0.45), (0.05, -1.0)]
        R_ = [[o + [w * c * np.cos(a) * (0.8 + 0.4 * r.random()), l * h, w * c * np.sin(a) * (0.8 + 0.4 * r.random())] for a in A_] for c, h in an]
        for a in range(2):
            for b in range(n): k = (b + 1) % n; p = [R_[a + 1][k], R_[a + 1][b], R_[a][b], R_[a][k]]; m.quad(p, st=[(b * 0.3 + (q in (0, 3)) * 0.3, l * -an[a + (q < 2)][1]) for q in range(4)])
    LP.append((47.0, 12.5, 1.0, 1.2, 30.0, 11.0, 17.0, 30.0))                     # une faille dans la voûte : la lune tombe sur le bout de la voie
    # sol de terre et d'éboulis, bosselé
    n, k = 44, 18; Z = np.linspace(-17, 17, k + 1); XX = np.linspace(0, LONG, n + 1); H = np.array([[SOL + (0.0 if abs(z) < 2.9 and x < HEURTOIR + 2 else 1.5 * max(0, abs(z) - 9) ** 1.2 * 0.18 + 0.55 * M.fbm(np.array(x), np.array(z), 3.0, 11) * pas(2.9, 5.0, abs(z)) * pas(0.0, 3.0, x) + 0.9 * pas(HEURTOIR + 3, LONG - 4, x)) for z in Z] for x in XX]); m.groupe('terre', at=TU['terre'], genre='nappe')
    for i in range(n):
        for j in range(k): m.quad([(XX[i], H[i, j + 1], Z[j + 1]), (XX[i + 1], H[i + 1, j + 1], Z[j + 1]), (XX[i + 1], H[i + 1, j], Z[j]), (XX[i], H[i, j], Z[j])], st=[(XX[i], Z[j + 1]), (XX[i + 1], Z[j + 1]), (XX[i + 1], Z[j]), (XX[i], Z[j])])
    voie(m, 0, HEURTOIR - 0.4); r = np.random.default_rng(8)
    for _ in range(34):                                                          # blocs tombés de la voûte
        x, s = r.uniform(3, LONG - 8), r.choice((-1, 1)); z = s * r.uniform(4.2, 13); t = r.uniform(0.18, 0.95) if r.random() < 0.8 else r.uniform(1.0, 1.8); o = np.array([x, SOL + 0.25 * t + 0.1 * max(0, abs(z) - 9), z]); q = r.normal(size=(9, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); m.groupe('roche', at=TU['roche'], genre='nappe'); roc(m, o, t, r)
    # portail côté grotte, étais, chantier
    m.objets(); TL, TH, TV = 4.3, 4.9, 7.2; pr = profil_tunnel()
    for a, b in zip(pr[:-1], pr[1:]):
        c, d = (a[0] * 1.16, SOL + (a[1] - SOL) * 1.10), (b[0] * 1.16, SOL + (b[1] - SOL) * 1.10); m.quad([(0.25, a[1], a[0]), (0.25, b[1], b[0]), (0.25, d[1], d[0]), (0.25, c[1], c[0])], sw='pierre_c'); m.quad([(0.25, c[1], c[0]), (0.25, d[1], d[0]), (-0.6, d[1], d[0]), (-0.6, c[1], c[0])], sw='pierre_c'); m.quad([(0.25, b[1], b[0]), (0.25, a[1], a[0]), (-0.5, a[1], a[0]), (-0.5, b[1], b[0])], sw='pierre_c')
        m.groupe('roche', at=TU['roche'], genre='nappe'); e, f = (a[0] * 3.4, SOL + (a[1] - SOL) * 2.4), (b[0] * 3.4, SOL + (b[1] - SOL) * 2.4); m.quad([(0.0, e[1], e[0]), (0.0, f[1], f[0]), (0.0, d[1], d[0]), (0.0, c[1], c[0])], st=[(e[0], -e[1]), (f[0], -f[1]), (d[0], -d[1]), (c[0], -c[1])]); m.objets()
    for x in (9.0, 20.0, 31.0, 42.0):                                            # cadres de mine en bois
        for s in (1, -1): m.tube([(x, SOL - 0.1, 5.6 * s), (x, 6.3, 5.1 * s)], 0.20, 'traverse', 7); m.tube([(x, 4.4, 5.25 * s), (x, 6.3, 3.4 * s)], 0.12, 'traverse', 6)
        m.boite(x - 0.20, 6.25, -5.9, x + 0.20, 6.62, 5.9, 'traverse')
    for i, (x, y, z) in enumerate(LAMPES_T):                                     # projecteurs de chantier sur trépied ou pendus
        s = 1 if z > 0 else -1; m.objets(); m.tour((x, y, z), (0.0, -0.35, -s), [(0.0, -0.22), (0.13, -0.20), (0.15, -0.05), (0.27, 0.06), (0.25, 0.07)], 'tole_bleue', 12)
        for w in (-0.7, 0.7, 0.0): m.tube([(x, y - 0.05, z), (x + w, SOL + 0.05, z + (0.5 * s if w == 0 else -0.35 * s))], 0.024, 'zinc', 5)
        m.lumieres(); m.tour((x, y - 0.02, z - 0.055 * s), (0.0, -0.35, -s), [(0.23, 0.0), (0.12, 0.03), (0.0, 0.04)], 'ampoule', 12); LP.append((x, y - 0.12, z - 0.35 * s, 0.22, 22.0, *(np.array([1.0, 0.66, 0.33]) * 34.0)))
        m.objets(); pts = [(x, y, z), (x + 1.4, SOL + 0.06, z + 0.4 * s), (x + 4.0, SOL + 0.05, z + 0.9 * s), (x + 8.5, SOL + 0.05, z + 0.4 * s)]; m.tube(pts, 0.018, 'noirci', 4)
    chantier(m, at, LP); heurtoir(m, at, LP)
    sc = Scene(m.ombres()); f = lumiere(sc, LP, ((0.040, 0.054, 0.082), (0.034, 0.032, 0.034)), 0, 3.5, 28, ombres=4); m.ecl.update(nappe=f, objets=lumiere(sc, LP, ((0.050, 0.064, 0.092), (0.040, 0.038, 0.038)), 0, 1.2, 28)); m.ecl_vide.update(m.ecl); finir(at, m, vers)


def roc(m, o, t, r):
    """Bloc de roche : octaèdre coupé, bosselé."""
    n = 6; A = np.arange(n) * 2 * np.pi / n; an = [(0.80, -0.70), (1.0, 0.05), (0.50, 0.70)]; q = r.uniform(0.72, 1.22, (3, n)); R = [[o + t * np.array([c * np.cos(a) * q[i, j], h * 0.8 + 0.06 * q[i, j], c * np.sin(a) * q[i, j]]) for j, a in enumerate(A)] for i, (c, h) in enumerate(an)]
    for i in range(2):
        for j in range(n): k = (j + 1) % n; p = [R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]]; m.quad(p, st=[(v[0] + v[2], v[1]) for v in p])
    for j in range(1, n - 1, 2): p = [R[2][0], R[2][min(j + 2, n - 1)], R[2][j + 1], R[2][j]]; m.quad(p, st=[(v[0], v[2]) for v in p])


def chantier(m, at, LP):
    """Matériel du chantier : baraque, bobines, caisses, wagonnet, échafaudage, fûts, groupe électrogène."""
    P = SOL; m.objets()
    A.pose(m, 13.5, P, -8.2, 6); L = {k: at.ilot(1, 1, M.caisse_bois, 'objets', cle='c_' + k, dens=88, mot=mo) for k, mo in (('a', 'DANGER'), ('b', 'FRAGILE'))}; nu = at.ilot(1, 1, M.caisse_bois, 'objets', cle='c_n', dens=88, clair=True)
    for x, y, z, l, h, w, k, q in ((0, 0, 0, 1.3, 0.9, 1.0, 'a', 5), (1.6, 0, 0.2, 1.1, 0.8, 1.0, 'b', -8), (0.2, 0.9, 0.05, 1.0, 0.7, 0.8, 'b', 12), (3.0, 0, -0.3, 1.2, 1.0, 1.1, 'a', 20)): A.pose(m, x, y, z, q); A.paves(m, l, h, w, dict(f=L[k], c=nu, d=nu)); m.oter()
    m.oter()
    for x, z, a, c in ((22.5, 8.6, 0, 0), (24.4, 9.3, 40, 90)):                   # bobines de câble
        A.pose(m, x, P + (0.05 if not c else 0.75), z, a, c)
        for y in (0.0, 0.92): m.tour((0, y, 0), (0, 1, 0), [(0.0, 0.0), (0.78, 0.0), (0.78, 0.07), (0.0, 0.07)], 'planche', 14)
        m.tour((0, 0.07, 0), (0, 1, 0), [(0.46, 0.0), (0.46, 0.85)], 'caoutchouc', 14); m.oter()
    A.pose(m, 36.0, P + 0.05, -7.4, -12)                                          # wagonnet basculé
    for u in (-0.55, 0.55):
        for z in (-0.42, 0.42): m.tour((u, 0.20, z), (0, 0, 1 if z > 0 else -1), [(0.21, -0.05), (0.21, 0.04), (0.06, 0.05), (0, 0.06)], 'rouille', 12)
    m.boite(-0.95, 0.36, -0.40, 0.95, 0.46, 0.40, 'rouille'); pr = [(-0.55, 0.50), (-0.85, 1.35), (0.85, 1.35), (0.55, 0.50)]
    for (za, ya), (zb, yb) in (((-0.45, 0.48), (-0.72, 1.32)), ((0.72, 1.32), (0.45, 0.48))): k = [(-1.0, ya, za), (1.0, ya, za), (1.0, yb, zb), (-1.0, yb, zb)]; m.quad(k[::-1], sw='tole_bleue', dos=True)
    for u in (-1.0, 1.0): k = [(u, 0.48, -0.45), (u, 0.48, 0.45), (u, 1.32, 0.72), (u, 1.32, -0.72)]; m.quad(k if u < 0 else k[::-1], sw='tole_bleue', dos=True)
    m.oter()
    for x in (45.5, 47.5, 49.5):                                                  # échafaudage contre la paroi droite
        for z in (8.2, 9.6): m.tube([(x, P, z), (x, 6.6, z)], 0.030, 'zinc', 5)
        for y in (1.6, 3.6, 5.6): m.tube([(x, y, 8.0), (x, y, 9.8)], 0.024, 'zinc', 5)
    for y in (1.6, 3.6, 5.6):
        for z in (8.2, 9.6): m.tube([(45.2, y, z), (49.8, y, z)], 0.024, 'zinc', 5)
        for z in (8.35, 8.75, 9.15): m.boite(45.3, y + 0.03, z, 49.7, y + 0.07, z + 0.34, 'planche')
    for i, (x, z, c) in enumerate(((40.2, 6.6, 0), (40.9, 6.9, 0), (40.4, 7.4, 0), (41.9, 6.3, 90))):
        A.pose(m, x, P + (0.05 if not c else 0.33), z, 30 * i, c); m.tour((0, 0, 0), (0, 1, 0), [(0, 0), (0.29, 0), (0.29, 0.29), (0.305, 0.31), (0.29, 0.33), (0.29, 0.58), (0.305, 0.60), (0.29, 0.62), (0.29, 0.88), (0.0, 0.88)], ['tole_bleue', 'rouille', 'tole_bleue', 'rouille'][i], 14); m.oter()
    pa = at.ilot(1.5, 0.95, M.plaque(col(236, 184, 40), col(26, 24, 24), [('FIN DE VOIE', 0.5, 0.36, 0.24), ('ZONE INTERDITE', 0.5, 0.70, 0.17)], col(26, 24, 24), 0.4), 'objets', cle='fin_voie', dens=144)
    m.tube([(38.0, P, 3.6), (38.0, 2.3, 3.6)], 0.04, 'zinc', 6); m.quad([(37.95, 1.35, 2.85), (37.95, 1.35, 4.35), (37.95, 2.30, 4.35), (37.95, 2.30, 2.85)], il=pa, st=[(0, .95), (1.5, .95), (1.5, 0), (0, 0)], dos=True)


def heurtoir(m, at, LP):
    H = HEURTOIR; m.objets(); m.plan('beton', (H, SOL, 1.7), (0, 0, -3.4), (0, 2.0, 0), 0.5)
    m.plan('beton', (H, SOL + 2.0, 1.7), (0, 0, -3.4), (2.2, 0, 0), 0.6) ; m.plan('beton', (H + 2.2, SOL, 1.7), (-2.2, 0, 0), (0, 2.0, 0), 0.6); m.plan('beton', (H, SOL, -1.7), (2.2, 0, 0), (0, 2.0, 0), 0.6); m.objets()
    ra = at.ilot(3.2, 0.55, rayures, 'objets', cle='rayures', dens=120); m.boite(H - 0.12, 0.35, -1.6, H, 0.90, 1.6, 'traverse', sans='x'); m.quad([(H - 0.121, 0.35, -1.6), (H - 0.121, 0.35, 1.6), (H - 0.121, 0.90, 1.6), (H - 0.121, 0.90, -1.6)], il=ra, st=[(0, .55), (3.2, .55), (3.2, 0), (0, 0)])
    for z in (-1.14, 1.14): m.tour((H - 0.12, 0.62, z), (-1, 0, 0), [(0.15, 0), (0.15, 0.20), (0.09, 0.21), (0.09, 0.34), (0.25, 0.35), (0.25, 0.39), (0.0, 0.41)], 'acier', 12)
    for z in (-0.9, 0.9): m.boite(H + 0.6, SOL + 2.0, z - 0.09, H + 0.8, SOL + 2.55, z + 0.09, 'noirci'); m.lumieres(); m.tour((H + 0.6, SOL + 2.38, z), (-1, 0, 0), [(0.085, 0.0), (0.0, 0.05)], 'rouge_feu2', 10); m.objets()
    LP.append((H + 0.2, 2.0, 0.0, 0.3, 10.0, 3.6, 0.42, 0.26))


def rayures(X): s, t = X['s'], X['t']; k = ((s + t) / 0.34) % 1; c = np.where((k < 0.5)[..., None], M.email(s, t, col(236, 180, 36), 795), M.email(s, t, col(34, 30, 30), 796)); e, r = M.ecailles(s, t, np.full(s.shape, 0.72), 0.60, 797, 0.12); return melange(melange(c, col(150, 116, 82), e), M.rouille(s, t), r)


# ------------------------------------------------------------------------------------------------ ciel
def ciel(vers):
    """Voûte de la nuit : dégradé, étoiles, lune et halo, nuages éclairés par la lune, collines et sapins à l'horizon (image 2048 x 512, posée sur un cylindre)."""
    W, H = 2048, 512; y, x = (np.mgrid[0:H, 0:W] + 0.5); u, e = x / W, 1 - y / H; c = melange(np.zeros((H, W, 3)) + col(46, 62, 98), np.zeros((H, W, 3)) + col(8, 12, 30), pas(0.05, 0.75, e)); r = np.random.default_rng(2); lu = col(236, 238, 228) * (0.62 + 0.62 * pas(0.30, 0.70, fbm(x, y, 11.0, 802, 4)))[..., None]; M.PER[0] = 1.0
    for _ in range(900): a, b, i = r.integers(0, W), r.integers(0, int(H * 0.80)), r.random() ** 3; c[b, a] += i * np.array([0.8, 0.85, 1.0]) * (1 if r.random() < 0.9 else 1.6)
    lx, ly = 0.5 + np.arctan2(SENS_LUNE[2], SENS_LUNE[0]) / (2 * np.pi), 0.70; d = np.hypot((u - lx) * W, (e - ly) * H * 1.0); n = fbm(u, e, 0.02, 801); disque = pas(27, 25.5, d); c = c + np.array([0.50, 0.60, 0.80]) * (0.55 * np.exp(-d / 46) + 0.22 * np.exp(-d / 170))[..., None]; c = melange(c, lu, disque)
    nu = pas(0.50, 0.78, M.fbm(u, e * 0.55, (0.125, 0.045), 803, 6)) * pas(0.03, 0.25, e) * pas(1.0, 0.7, e); ec = 0.10 + 0.62 * np.exp(-d / 210); c = melange(c, np.array([0.62, 0.70, 0.86]) * ec[..., None] + col(18, 24, 42), 0.80 * nu)
    for i, (h0, a, t, co) in enumerate(((0.145, 0.10, 0.25, (30, 42, 70)), (0.095, 0.085, 0.125, (18, 26, 46)))): h = h0 + a * (M.fbm(u, u * 0, (t, 1), 810 + i, 5) - 0.5) * 2; c = melange(c, np.zeros((H, W, 3)) + col(*co), pas(h + 0.004, h - 0.004, e))
    k = np.zeros((H, W))
    for i in range(330): a, h, w = r.random(), r.uniform(0.050, 0.130), r.uniform(0.0045, 0.0085); d = np.abs((u - a + 0.5) % 1 - 0.5); ee = e / h; k = np.maximum(k, (d < w * np.clip(1 - ee, 0, 1) * (0.62 + 0.38 * ((ee * 7) % 1 < 0.6))) * 1.0)
    M.PER[0] = None; c = melange(c, np.zeros((H, W, 3)) + col(9, 13, 24), k); Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).save(vers + '/textures/cine/decor/ciel.png', optimize=True)
    at = Tuile('cine/decor/ciel', 1.0); m = Modele(at, 'ciel'); m.groupe('ciel', LUMIERE, at=at); n, R = 32, 150.0
    for i in range(n):
        a, b = 2 * np.pi * i / n - np.pi, 2 * np.pi * (i + 1) / n - np.pi
        for (y0, r0, v0), (y1, r1, v1) in (((-60, 1.0, 1.0), (-4, 1.0, 1.0)), ((-4, 1.0, 1.0), (45, 0.96, 0.62)), ((45, 0.96, 0.62), (100, 0.74, 0.25)), ((100, 0.74, 0.25), (135, 0.0, 0.0))): m.quad([(R * r0 * np.cos(b), y0, R * r0 * np.sin(b)), (R * r0 * np.cos(a), y0, R * r0 * np.sin(a)), (R * r1 * np.cos(a), y1, R * r1 * np.sin(a)), (R * r1 * np.cos(b), y1, R * r1 * np.sin(b))][::-1], st=[((i + 1) / n, v0), (i / n, v0), (i / n, v1), ((i + 1) / n, v1)][::-1])
    print('  ciel : %d faces, %d Ko' % (m.faces(), m.ecrire(vers + '/cine/ciel.bin') // 1024), flush=True)


def raccourcir(fichier, long=8.0):
    """Faces de plus de huit blocs coupées en travers : la brume et les lampes sont calculées aux sommets (cine.vsh), et une tranche hors du champ n'est pas envoyée."""
    import epave
    G = epave.lire(fichier); ajout = 0
    for g in G:
        v = g[5]; P = v['p']; a = np.linalg.norm(P[:, 1] - P[:, 0], axis=1); b = np.linalg.norm(P[:, 3] - P[:, 0], axis=1); n = np.ceil(np.maximum(a, b) / long).astype(int); out = [v[n <= 1]]
        for i in np.nonzero(n > 1)[0]:
            q = v[i]; f = {k: q[k].astype(float) for k in ('p', 'uv', 'c')}; m = n[i]
            for j in range(m):
                w = np.repeat(q[None], 1, 0).copy(); s, t = j / m, (j + 1) / m
                for k, x in f.items(): e = (lambda u, A, B: x[A] * (1 - u) + x[B] * u); y = [e(s, 0, 1), e(t, 0, 1), e(t, 3, 2), e(s, 3, 2)] if a[i] >= b[i] else [e(s, 0, 3), e(s, 1, 2), e(t, 1, 2), e(t, 0, 3)]; w[k][0] = np.round(y) if k == 'c' else y
                out.append(w)
            ajout += m - 1
        g[5] = np.concatenate(out)
    epave.ecrire(fichier, G); print('  %d faces de plus' % ajout)


if __name__ == '__main__':
    a = sys.argv[1:]; vers = os.path.join(ICI, '../../src/client/resources/assets/heralisz_utils')
    if '--vers' in a: i = a.index('--vers'); vers = a[i + 1]; del a[i:i + 2]
    t = time.time(); quoi = a or ['tuiles', 'ciel', 'gare', 'tunnel', 'terminus']; os.makedirs(vers + '/cine', exist_ok=True)
    if 'tuiles' in quoi: tuiles.construire(vers)
    for n, f in (('ciel', ciel), ('gare', gare), ('tunnel', tunnel), ('terminus', terminus)):
        if n in quoi: f(vers); n == 'ciel' or raccourcir(vers + '/cine/%s.bin' % n)
    print('fini en %.0f s' % (time.time() - t))
