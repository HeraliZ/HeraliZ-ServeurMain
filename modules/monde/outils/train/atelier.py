"""Atelier des modèles 3D du train et de la cinématique : faces, îlots de texture, lumière cuite, écriture au format HZT1
(lu par fr.heralisz.utils.train.ModeleTrain).

Deux façons d'habiller une face :
- un « îlot » : une zone à elle dans la grande image, peinte point par point par une matière (matieres.py) qui connaît la place
  exacte du point sur le train ; l'ombre douce (occlusion) et la lumière des lampes y sont cuites, tracées par lancer de rayons ;
- une « nuance » : une petite zone partagée d'une matière (acier, laiton, bois...), pour les petites pièces ; l'ombre est alors
  dans la couleur des sommets.
Repère : x le long du train (avant = +), y vers le haut (0 = dessus du rail), z en travers (droite = +) ; un bloc = 1.
"""
import struct
import zlib
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy import ndimage

from matieres import DENS as M_DENS, PER as M_PER

DT = np.dtype([('p', '<f4', 3), ('uv', '<f4', 2), ('c', 'u1', 4), ('n', 'i1', 3), ('x', 'i1')])
OPAQUE, VERRE, INTERIEUR, LUMIERE, FAISCEAU = 0, 1, 2, 3, 4


# ------------------------------------------------------------------------------------------------ rayons
@njit(cache=True)
def _arbre(lo, hi, ce, ordre, noeuds_lo, noeuds_hi, gauche, nb):
    """Arbre de boîtes (coupe au milieu du plus grand axe) ; gauche < 0 : feuille, début = -gauche - 1, nb triangles."""
    n = 1
    pile = np.zeros((128, 3), np.int64)
    pile[0] = (0, 0, len(ordre)); s = 1
    while s:
        s -= 1
        k, a, b = pile[s]
        l = np.full(3, 1e30); h = np.full(3, -1e30); cl = np.full(3, 1e30); chh = np.full(3, -1e30)
        for i in range(a, b):
            t = ordre[i]
            for d in range(3):
                l[d] = min(l[d], lo[t, d]); h[d] = max(h[d], hi[t, d])
                cl[d] = min(cl[d], ce[t, d]); chh[d] = max(chh[d], ce[t, d])
        noeuds_lo[k] = l; noeuds_hi[k] = h
        ax = 0
        if chh[1] - cl[1] > chh[0] - cl[0]: ax = 1
        if chh[2] - cl[2] > chh[ax] - cl[ax]: ax = 2
        if b - a <= 4 or chh[ax] - cl[ax] < 1e-6:
            gauche[k] = -a - 1; nb[k] = b - a
            continue
        m = (cl[ax] + chh[ax]) / 2
        i, j = a, b - 1
        while i <= j:
            if ce[ordre[i], ax] < m:
                i += 1
            else:
                ordre[i], ordre[j] = ordre[j], ordre[i]; j -= 1
        if i == a or i == b:
            i = (a + b) // 2
        gauche[k] = n; nb[k] = 0
        pile[s] = (n, a, i); pile[s + 1] = (n + 1, i, b); s += 2; n += 2
    return n


@njit(cache=True, fastmath=True)
def _touche(o, d, tmax, V0, E1, E2, nlo, nhi, gauche, nb, ordre):
    """Distance du premier triangle touché avant tmax, ou -1 ; (n'importe lequel : c'est une ombre)."""
    inv = 1.0 / np.where(np.abs(d) < 1e-9, 1e-9, d)
    pile = np.zeros(96, np.int64); s = 1
    while s:
        s -= 1
        k = pile[s]
        t0, t1 = 0.0, tmax
        for i in range(3):
            a = (nlo[k, i] - o[i]) * inv[i]; b = (nhi[k, i] - o[i]) * inv[i]
            if a > b: a, b = b, a
            if a > t0: t0 = a
            if b < t1: t1 = b
        if t0 > t1:
            continue
        g = gauche[k]
        if g >= 0:
            pile[s] = g; pile[s + 1] = g + 1; s += 2
            continue
        for q in range(-g - 1, -g - 1 + nb[k]):
            t = ordre[q]
            px = d[1] * E2[t, 2] - d[2] * E2[t, 1]; py = d[2] * E2[t, 0] - d[0] * E2[t, 2]; pz = d[0] * E2[t, 1] - d[1] * E2[t, 0]
            de = E1[t, 0] * px + E1[t, 1] * py + E1[t, 2] * pz
            if abs(de) < 1e-10: continue
            f = 1 / de
            sx, sy, sz = o[0] - V0[t, 0], o[1] - V0[t, 1], o[2] - V0[t, 2]
            u = f * (sx * px + sy * py + sz * pz)
            if u < 0 or u > 1: continue
            qx = sy * E1[t, 2] - sz * E1[t, 1]; qy = sz * E1[t, 0] - sx * E1[t, 2]; qz = sx * E1[t, 1] - sy * E1[t, 0]
            v = f * (d[0] * qx + d[1] * qy + d[2] * qz)
            if v < 0 or u + v > 1: continue
            r = f * (E2[t, 0] * qx + E2[t, 1] * qy + E2[t, 2] * qz)
            if 1e-4 < r < tmax:
                return r
    return -1.0


@njit(cache=True, parallel=True, fastmath=True)
def _voir(P, N, dirs, portee, sol, V0, E1, E2, nlo, nhi, gauche, nb, ordre):
    """Pour chaque point : part du ciel vue (rayons montants qui sortent), part du sol vue, part libre (occlusion)."""
    n = len(P); m = len(dirs)
    out = np.zeros((n, 3))
    for i in prange(n):
        a = N[i]
        if abs(a[1]) < 0.9: t = np.array([a[2], 0.0, -a[0]])
        else: t = np.array([1.0, 0.0, 0.0])
        t = t - a * (t[0] * a[0] + t[1] * a[1] + t[2] * a[2]); t = t / np.sqrt((t * t).sum())
        b = np.array([a[1] * t[2] - a[2] * t[1], a[2] * t[0] - a[0] * t[2], a[0] * t[1] - a[1] * t[0]])
        o = P[i] + a * 0.004
        rot = (i * 0.61803398875) % 1.0 * 6.2831853
        cr, sr = np.cos(rot), np.sin(rot)
        for j in range(m):
            x = dirs[j, 0] * cr - dirs[j, 1] * sr; y = dirs[j, 0] * sr + dirs[j, 1] * cr
            d = t * x + b * y + a * dirs[j, 2]
            r = _touche(o, d, portee, V0, E1, E2, nlo, nhi, gauche, nb, ordre)
            if r < 0:
                out[i, 2] += 1
                if d[1] < -0.02 and (o[1] - sol) / -d[1] < 60: out[i, 1] += 1
                else: out[i, 0] += 1
            else:
                out[i, 2] += min(1.0, r / portee) * 0.6
        out[i] /= m
    return out


@njit(cache=True, parallel=True, fastmath=True)
def _lampes(P, N, L, V0, E1, E2, nlo, nhi, gauche, nb, ordre, ombres):
    """Lumière directe : L = x, y, z, taille (rayon de la source), portée, r, v, b ; ombres : rayons par lampe."""
    n = len(P)
    out = np.zeros((n, 3))
    for i in prange(n):
        o = np.empty(3); w = np.empty(3)
        for q in range(3): o[q] = P[i, q] + N[i, q] * 0.006
        for k in range(len(L)):
            v0, v1, v2 = L[k, 0] - o[0], L[k, 1] - o[1], L[k, 2] - o[2]
            d2 = v0 * v0 + v1 * v1 + v2 * v2
            if d2 > L[k, 4] * L[k, 4]: continue
            dl = np.sqrt(d2); c = (v0 * N[i, 0] + v1 * N[i, 1] + v2 * N[i, 2]) / dl
            if c <= -0.15: continue
            c = max(0.0, (c + 0.15) / 1.15)
            vis = 0.0
            for q in range(ombres):
                w[0] = v0 + (((i * 7 + q * 13 + k * 3) * 0.61803398875) % 1.0 * 2 - 1) * L[k, 3]
                w[1] = v1 + (((i * 5 + q * 29 + k * 7) * 0.75487766625) % 1.0 * 2 - 1) * L[k, 3]
                w[2] = v2 + (((i * 3 + q * 17 + k * 11) * 0.56984029099) % 1.0 * 2 - 1) * L[k, 3]
                r = np.sqrt(w[0] * w[0] + w[1] * w[1] + w[2] * w[2])
                w[0] /= r; w[1] /= r; w[2] /= r
                if _touche(o, w, r - 0.05 - L[k, 3], V0, E1, E2, nlo, nhi, gauche, nb, ordre) < 0: vis += 1.0
            if vis == 0: continue
            f = max(0.0, 1 - d2 / (L[k, 4] * L[k, 4]))
            e = c * f * f / (0.35 + d2) * vis / ombres
            for q in range(3): out[i, q] += e * L[k, 5 + q]
    return out


def _directions(m):
    """Directions réparties selon le cosinus (spirale)."""
    i = np.arange(m) + 0.5
    r = np.sqrt(i / m); a = i * 2.399963229728653
    return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(np.maximum(0, 1 - r * r))], 1)


class Scene:
    """Les triangles qui font de l'ombre."""

    def __init__(s, Q):
        Q = np.asarray(Q, float).reshape(-1, 4, 3)
        T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
        g = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-9
        T = T[g]
        n = len(T)
        s.V0, s.E1, s.E2 = T[:, 0].copy(), T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        s.ordre = np.arange(n)
        s.nlo, s.nhi = np.zeros((2 * n + 2, 3)), np.zeros((2 * n + 2, 3))
        s.gauche, s.nb = np.zeros(2 * n + 2, np.int64), np.zeros(2 * n + 2, np.int64)
        _arbre(T.min(1), T.max(1), T.mean(1), s.ordre, s.nlo, s.nhi, s.gauche, s.nb)
        s.a = (s.V0, s.E1, s.E2, s.nlo, s.nhi, s.gauche, s.nb, s.ordre)

    def voir(s, P, N, rayons=40, portee=3.0, sol=-0.32):
        return _voir(np.ascontiguousarray(P, float), np.ascontiguousarray(N, float), _directions(rayons), portee, sol, *s.a)

    def lampes(s, P, N, L, ombres=4):
        if len(L) == 0: return np.zeros((len(P), 3))
        return _lampes(np.ascontiguousarray(P, float), np.ascontiguousarray(N, float), np.asarray(L, float), *s.a, ombres)


# ------------------------------------------------------------------------------------------------ îlots
class Ilot:
    def __init__(s, larg, haut, mat, dens, genre, par, instance):
        s.larg, s.haut, s.mat, s.dens, s.genre, s.par, s.instance = larg, haut, mat, dens, genre, par, instance
        s.w, s.h = max(2, int(np.ceil(larg * dens))), max(2, int(np.ceil(haut * dens)))
        s.x = s.y = 0
        s.quads = []
        s.mod, s.tout = None, False


class Nuance:
    """Petite zone partagée : pleine (n'importe quelle face) ou en travers (barres : toute la hauteur de la zone sur la largeur de la
    face ; « bords » : arêtes éclaircies)."""

    def __init__(s, nom, mat, w, h, dens, bande, par):
        s.nom, s.mat, s.w, s.h, s.dens, s.bande, s.par = nom, mat, w, h, dens, bande, par
        s.x = s.y = 0


@njit(cache=True)
def _remplir(uv, P, N, PP, NN, ID, k0):
    """Place et normale de chaque point de l'îlot, face par face (deux triangles, bords élargis d'un demi-point)."""
    H, W = ID.shape
    for q in range(len(uv)):
        for tri in range(2):
            i0, i1, i2 = 0, 1 + tri, 2 + tri
            x0, y0, x1, y1, x2, y2 = uv[q, i0, 0], uv[q, i0, 1], uv[q, i1, 0], uv[q, i1, 1], uv[q, i2, 0], uv[q, i2, 1]
            ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(ar) < 1e-9: continue
            for y in range(max(0, int(min(y0, y1, y2) - 1)), min(H, int(max(y0, y1, y2) + 2))):
                for x in range(max(0, int(min(x0, x1, x2) - 1)), min(W, int(max(x0, x1, x2) + 2))):
                    px, py = x + 0.5, y + 0.5
                    a = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / ar
                    b = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / ar
                    c = 1 - a - b
                    m = min(a, b, c)
                    lim = -0.75 / max(1.0, np.sqrt(abs(ar)))
                    if m < lim or (ID[y, x] >= 0 and m < 0): continue
                    ID[y, x] = k0 + q
                    for k in range(3):
                        PP[y, x, k] = a * P[q, i0, k] + b * P[q, i1, k] + c * P[q, i2, k]
                        NN[y, x, k] = a * N[q, i0, k] + b * N[q, i1, k] + c * N[q, i2, k]


class Atelier:
    def __init__(s, tex, W, H, dens=64, sol=-0.32, finesse=1.0):
        s.tex, s.W, s.H, s.dens, s.sol = tex, W, H, dens, sol
        s.ilots, s.nuances, s.modeles, s.cles = [], {}, [], {}
        s.courant = None                                               # modèle en cours : ses lampes et ses ombres éclairent ses îlots
        s.rng = np.random.default_rng(7)
        s.marge = 3; s.tuile = False
        s.varie = False; s.finesse = finesse                           # finesse : règle toutes les densités d'un coup (mémoire)

    def ilot(s, larg, haut, mat, genre='dehors', dens=None, cle=None, instance=False, tout=False, **par):
        """cle : îlot partagé (rendu une fois). instance : pièce répétée ; l'image garde l'ombre de la pièce seule (genre « objet ») et
        la lumière de chaque endroit va dans la couleur des sommets. tout : l'ombre des affaires posées compte (sinon la voiture vide)."""
        if cle is not None and cle in s.cles: return s.cles[cle]
        i = Ilot(larg, haut, mat, (dens or s.dens) * s.finesse, 'objet' if instance else genre, par, instance)
        i.cle, i.tout, i.mod = cle, tout, s.courant
        s.ilots.append(i)
        if cle is not None: s.cles[cle] = i
        return i

    def nuance(s, nom, mat, w=128, h=128, dens=96, bande=False, **par):
        s.nuances[nom] = Nuance(nom, mat, w, h, dens, bande, par)
        return nom

    def ranger(s):
        """Rangement en étagères, du plus haut au plus bas."""
        zones = sorted([*s.ilots, *s.nuances.values()], key=lambda z: (-z.h, -z.w))
        m = s.marge
        ligne = []                                                     # segments (x, y, largeur) : ligne d'horizon
        ligne = [[0, 0, s.W]]
        for z in zones:
            w, h = z.w + 2 * m, z.h + 2 * m
            best = None
            for i in range(len(ligne)):
                x = ligne[i][0]
                if x + w > s.W: break
                y, r, j = 0, w, i
                while r > 0:
                    y = max(y, ligne[j][1]); r -= ligne[j][2]; j += 1
                if y + h <= s.H and (best is None or (y, x) < best[:2]): best = (y, x)
            if best is None: raise RuntimeError('texture %s trop petite : %dx%d ne rentre pas' % (s.tex, z.w, z.h))
            y, x = best
            z.x, z.y = x + m, y + m
            neuf = []
            for a, b, c in ligne:
                if a + c <= x or a >= x + w: neuf.append([a, b, c]); continue
                if a < x: neuf.append([a, b, x - a])
                if a + c > x + w: neuf.append([x + w, b, a + c - x - w])
            neuf.append([x, y + h, w]); neuf.sort()
            ligne = [neuf[0]]
            for a in neuf[1:]:
                if a[1] == ligne[-1][1]: ligne[-1][2] += a[2]
                else: ligne.append(a)
        s.occupe = max(b for _, b, _ in ligne)

    def cuire(s, verbeux=True):
        import time
        t0 = time.time()
        s.ranger()
        img = np.zeros((s.H, s.W, 4), np.float32); plein = np.zeros((s.H, s.W), bool)
        for i in s.ilots:
            if not i.quads: continue
            PP, NN = np.zeros((i.h, i.w, 3)), np.zeros((i.h, i.w, 3)); ID = np.full((i.h, i.w), -1, np.int64)
            uv = np.array([q[0] for q in i.quads], float) * [i.w / i.larg, i.h / i.haut]
            _remplir(uv, np.array([q[1] for q in i.quads], float), np.array([q[2] for q in i.quads], float), PP, NN, ID, 0)
            ok = ID >= 0
            if not ok.any(): continue
            if not ok.all():
                ix = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True)
                PP, NN, IDD = PP[tuple(ix)], NN[tuple(ix)], ID[tuple(ix)]
            else: IDD = ID
            NN /= np.linalg.norm(NN, axis=2, keepdims=True) + 1e-9
            L = s._lumiere_ilot(i, PP, NN, ok)
            yy, xx = np.mgrid[0:i.h, 0:i.w]
            X = dict(P=PP, N=NN, s=(xx + 0.5) / i.w * i.larg, t=(yy + 0.5) / i.h * i.haut, larg=i.larg, haut=i.haut, L=L, id=IDD, dens=i.dens, **{k: v for k, v in i.par.items() if k != 'periode'})
            M_DENS[0] = i.dens; M_PER[0] = i.par.get('periode'); c = i.mat(X); M_PER[0] = None
            if c.shape[2] == 3: c = np.concatenate([c, np.ones(c.shape[:2] + (1,))], 2)
            c[..., :3] *= L
            img[i.y:i.y + i.h, i.x:i.x + i.w] = c; plein[i.y:i.y + i.h, i.x:i.x + i.w] = True
        for z in s.nuances.values():
            yy, xx = np.mgrid[0:z.h, 0:z.w]
            S, T = (xx + 0.5) / z.dens, (yy + 0.5) / z.dens
            X = dict(P=np.stack([S, T, S * 0], 2), N=np.zeros((z.h, z.w, 3)) + [0, 0, 1], s=S, t=T, larg=z.w / z.dens, haut=z.h / z.dens,
                     L=np.ones((z.h, z.w, 3)), id=np.zeros((z.h, z.w), int), dens=z.dens, bande=z.bande, **z.par)
            M_DENS[0] = z.dens; c = z.mat(X)
            if c.shape[2] == 3: c = np.concatenate([c, np.ones(c.shape[:2] + (1,))], 2)
            if z.bande == 'bords':
                e = np.minimum(yy, z.h - 1 - yy)
                c[..., :3] *= np.where(e < 2, 1.22, np.where(e < 4, 1.06, 1.0))[..., None]
            img[z.y:z.y + z.h, z.x:z.x + z.w] = c; plein[z.y:z.y + z.h, z.x:z.x + z.w] = True
        m = s.marge                                                            # bords prolongés : pas de liseré au loin
        d, ix = ndimage.distance_transform_edt(~plein, return_indices=True)
        img = np.where((d <= m + 1)[..., None], img[tuple(ix)], np.array([0.35, 0.33, 0.3, 1]))
        s.image = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
        if verbeux: print('%s : %d îlots, image remplie à %d %%, %.1f s' % (s.tex, len(s.ilots), 100 * s.occupe // s.H, time.time() - t0), flush=True)

    def _lumiere_ilot(s, i, PP, NN, ok):
        f = (i.mod.ecl if i.tout else i.mod.ecl_vide).get(i.genre)
        if f is None: return np.ones((i.h, i.w, 3))
        k = max(1, int(round(i.dens / 20)))
        gy = np.unique(np.minimum(np.arange(k // 2, i.h + k, k), i.h - 1)); gx = np.unique(np.minimum(np.arange(k // 2, i.w + k, k), i.w - 1))
        P, N = PP[np.ix_(gy, gx)], NN[np.ix_(gy, gx)]
        g = f(P.reshape(-1, 3), N.reshape(-1, 3)).reshape(len(gy), len(gx), 3)
        g = ndimage.gaussian_filter(g, (0.6, 0.6, 0), mode='nearest')
        yy = np.interp(np.arange(i.h), gy, np.arange(len(gy))); xx = np.interp(np.arange(i.w), gx, np.arange(len(gx)))
        Y, X = np.meshgrid(yy, xx, indexing='ij')
        return np.stack([ndimage.map_coordinates(g[..., c], [Y, X], order=1, mode='nearest') for c in range(3)], 2)


# ------------------------------------------------------------------------------------------------ modèles
def _nrm(a):
    a = np.asarray(a, float)
    return a / (np.linalg.norm(a) + 1e-12)


class Tuile:
    """Une matière qui se répète (image carrée tendue sur `metres` blocs, à part) : st en mètres, lumière dans les sommets."""
    tuile, varie, W, H = True, False, 1, 1

    def __init__(s, tex, metres): s.tex, s.metres, s.nuances, s.modeles, s.courant = tex, metres, {}, [], None


def _allege(prof, tol):
    """Profil sans ses points inutiles (Douglas-Peucker) : l'arrondi se lit dans la lumière lissée, pas dans le nombre de faces."""
    p = np.asarray(prof, float)
    if len(p) < 3: return prof
    d = p[-1] - p[0]; l = np.hypot(*d); e = np.abs((p[1:-1, 0] - p[0, 0]) * d[1] - (p[1:-1, 1] - p[0, 1]) * d[0]) / l if l > 1e-9 else np.hypot(*(p[1:-1] - p[0]).T); i = int(np.argmax(e)) + 1
    return [prof[0], prof[-1]] if e[i - 1] < tol else _allege(prof[:i + 1], tol)[:-1] + _allege(prof[i:], tol)


class Modele:
    """Un véhicule : ses groupes (nom, nature, numéro de porte, glissement) et leurs faces."""

    def __init__(s, at, nom):
        s.at, s.nom, s.groupes, s.g = at, nom, {}, None
        at.modeles.append(s); at.courant = s
        s.ecl, s.ecl_vide = {}, {}                                      # éclairages par genre : tout compris, et sans les affaires posées
        s.affaires = False
        s.M = [np.eye(4)]
        s.genre = 'dehors'
        s.rng = np.random.default_rng(zlib.crc32(nom.encode()))

    def groupe(s, nom, nature=OPAQUE, porte=-1, gliss=(0, 0, 0), genre=None, at=None, ombre=True):
        if nom not in s.groupes:
            s.groupes[nom] = dict(nom=nom, nature=nature, porte=porte, gliss=gliss, q=[], at=at or s.at, ombre=ombre and nature not in (VERRE, FAISCEAU, LUMIERE))
        s.g = s.groupes[nom]
        s.genre = genre or ('dedans' if nature == INTERIEUR else 'sans' if nature in (VERRE, LUMIERE, FAISCEAU) else 'dehors')
        return s

    # repère local (pièces posées, tournées)
    def pousser(s, M): s.M.append(s.M[-1] @ M)
    def oter(s): s.M.pop()

    def quad(s, P, il=None, st=None, sw=None, n=None, ton=None, uv=None, alpha=1.0, lum=None, ombre=True, lisse=None, dos=False):
        """P : quatre coins, dans le sens direct vu de dehors. il + st : îlot et place (mètres) ; sw : nuance ; n : normale
        voulue ; ton : teinte ; lisse : quatre normales pour la lumière ; dos : aussi l'autre face."""
        M = s.M[-1]
        P = np.asarray(P, float) @ M[:3, :3].T + M[:3, 3]
        ng = np.cross(P[2] - P[0], P[3] - P[1]); ng = ng / (np.linalg.norm(ng) + 1e-12)
        Ns = np.tile(ng, (4, 1)) if lisse is None else np.asarray(lisse, float) @ M[:3, :3].T
        nv = _nrm(np.asarray(n, float) @ M[:3, :3].T) if n is not None else None
        if il is not None:
            if not getattr(il, 'fini', False): il.quads.append((np.asarray(st, float), P, Ns))
        s.g['q'].append([P, Ns, il, np.asarray(st, float) if st is not None else None, sw, ton, uv, alpha, lum, s.genre, nv, ombre, s.affaires])
        if dos:
            s.g['q'].append([P[::-1], -Ns[::-1], il, np.asarray(st, float)[::-1] if st is not None else None, sw, ton, uv, alpha, lum, s.genre, nv, False, s.affaires])

    # ------------------------------------------------------------------------ pièces
    def rect(s, o, u, v, sw=None, il=None, st=None, **k):
        """Rectangle d'origine o, côtés u et v (normale u × v)."""
        o, u, v = map(lambda a: np.asarray(a, float), (o, u, v))
        if il is not None and st is None:
            st = [[0, il.haut], [il.larg, il.haut], [il.larg, 0], [0, 0]]
        s.quad([o, o + u, o + u + v, o + v], il=il, st=st, sw=sw, **k)

    def boite(s, x0, y0, z0, x1, y1, z1, sw, sans='', **k):
        """Pavé ; sans : faces absentes parmi x X y Y z Z (minuscule : côté bas)."""
        if 'x' not in sans: s.quad([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], sw=sw, **k)
        if 'X' not in sans: s.quad([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], sw=sw, **k)
        if 'y' not in sans: s.quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], sw=sw, **k)
        if 'Y' not in sans: s.quad([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], sw=sw, **k)
        if 'z' not in sans: s.quad([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], sw=sw, **k)
        if 'Z' not in sans: s.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], sw=sw, **k)

    def tube(s, pts, r, sw, n=6, bouts=False, **k):
        """Tube le long d'une ligne brisée."""
        n = min(n, 3 if r < 0.024 else 4 if r < 0.05 else 5)
        pts = [np.asarray(p, float) for p in pts]
        cercles, axes = [], []
        for i, p in enumerate(pts):
            d = _nrm((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]))
            a = _nrm(np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))); b = np.cross(d, a)
            ang = np.arange(n) * 2 * np.pi / n + np.pi / n
            c = np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b
            cercles.append(p + c * r); axes.append(c)
        z = s.g['at'].nuances[sw]
        for i in range(len(pts) - 1):
            ul = min(1.0, np.linalg.norm(pts[i + 1] - pts[i]) * z.dens / z.w)
            for j in range(n):
                j1 = (j + 1) % n
                if z.bande: k['uv'] = [[0, (j + 1) / n], [0, j / n], [ul, j / n], [ul, (j + 1) / n]]
                s.quad([cercles[i][j1], cercles[i][j], cercles[i + 1][j], cercles[i + 1][j1]], sw=sw, lisse=[axes[i][j1], axes[i][j], axes[i + 1][j], axes[i + 1][j1]], **k)
        k.pop('uv', None)
        if bouts:
            for c, inv in ((cercles[0], False), (cercles[-1], True)):
                s.disque_pts(c if not inv else c[::-1], sw, **k)

    def disque_pts(s, c, sw, il=None, st=None, **k):
        """Polygone convexe rempli de quads ; dans une nuance, la matière est posée à plat (veines dans le sens du plus long)."""
        n = len(c)
        if sw is not None:
            z = s.g['at'].nuances[sw]; C = np.asarray(c, float); e = C - C.mean(0)
            ax = np.linalg.svd(e, full_matrices=False)[2][:2]; ab = e @ ax.T; ab -= ab.min(0)
            ech = min(1.0, (z.w - 2) / max(1e-6, ab[:, 0].max() * z.dens), (z.h - 2) / max(1e-6, ab[:, 1].max() * z.dens))
            plat = (ab * z.dens * ech + 1) / [z.w, z.h]
        for j in range(1, n - 1, 2):
            i = [0, j, j + 1, min(j + 2, n - 1)]
            if sw is not None: k['uv'] = plat[i]
            s.quad([c[q] for q in i], sw=sw, il=il, st=[st[q] for q in i] if st is not None else None, **k)

    def tour(s, o, axe, prof, sw, n=12, lisse=True, uvr=False, **k):
        """Pièce tournée autour d'un axe : prof = [(rayon, hauteur le long de l'axe)...]."""
        rm = max(p[0] for p in prof); n = min(n, 5 if rm < 0.04 else 6 if rm < 0.10 else 8 if rm < 0.32 else 12); prof = _allege(list(prof), max(0.006, 0.07 * rm))
        o, d = np.asarray(o, float), _nrm(axe)
        a = _nrm(np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))); b = np.cross(d, a)
        ang = np.arange(n + 1) * 2 * np.pi / n
        R = np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b
        z = s.g['at'].nuances[sw]; reflets = z.bande == 'travers'
        for i in range(len(prof) - 1):
            (r0, h0), (r1, h1) = prof[i], prof[i + 1]
            for j in range(n):
                p = [o + R[j] * r0 + d * h0, o + R[j + 1] * r0 + d * h0, o + R[j + 1] * r1 + d * h1, o + R[j] * r1 + d * h1]
                if reflets:                                                     # métal poli : le reflet tourne avec la pièce
                    v0, v1 = (2 * j / n) % 1, (2 * j / n) % 1 + 2 / n; k['uv'] = [[0, v0], [0, v1], [0.2, v1], [0.2, v0]]
                elif uvr:                                                       # image déroulée autour de la pièce (ressorts)
                    k['uv'] = [[(j * 2 / n) % 1, 1], [(j * 2 / n) % 1 + 2 / n, 1], [(j * 2 / n) % 1 + 2 / n, 0], [(j * 2 / n) % 1, 0]]
                nn = [R[j] * (h1 - h0) - d * (r1 - r0), R[j + 1] * (h1 - h0) - d * (r1 - r0)]
                s.quad(p, sw=sw, lisse=[nn[0], nn[1], nn[1], nn[0]] if lisse else None, **k)

    def profil(s, pts, axe, long, il=None, sw=None, st0=(0, 0), ech=1.0, lisse=False, coupes=1, inverse=False, **k):
        """Profil (liste de points 3D) tiré le long d'un vecteur ; l'îlot est déroulé : s le long de l'axe, t le long du profil."""
        pts = [np.asarray(p, float) for p in pts]; ax = np.asarray(axe, float) * long
        L = np.concatenate([[0], np.cumsum([np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)])]) * ech
        ns = []
        for i in range(len(pts) - 1):
            q = np.cross(pts[i + 1] - pts[i], ax); ns.append(_nrm(q) * (-1 if inverse else 1))
        nv = [_nrm(ns[max(0, i - 1)] + ns[min(len(ns) - 1, i)]) for i in range(len(pts))]
        for i in range(len(pts) - 1):
            for c in range(coupes):
                a0, a1 = ax * c / coupes, ax * (c + 1) / coupes
                s0, s1 = st0[0] + long * c / coupes, st0[0] + long * (c + 1) / coupes
                p = [pts[i] + a0, pts[i + 1] + a0, pts[i + 1] + a1, pts[i] + a1]
                st = [[s0, st0[1] + L[i]], [s0, st0[1] + L[i + 1]], [s1, st0[1] + L[i + 1]], [s1, st0[1] + L[i]]]
                li = [nv[i], nv[i + 1], nv[i + 1], nv[i]] if lisse else None
                if inverse: p, st = p[::-1], st[::-1]; li = li[::-1] if li else None
                s.quad(p, il=il, st=st if il is not None else None, sw=sw, lisse=li, **k)
        return L[-1]

    def polygone(s, pts, il=None, st=None, sw=None, **k):
        s.disque_pts([np.asarray(p, float) for p in pts], sw, il=il, st=st, **k)

    # ------------------------------------------------------------------------ écriture
    def faces(s): return sum(len(g['q']) for g in s.groupes.values())

    def ombres(s, affaires=True):
        return np.array([q[0] for g in s.groupes.values() if g['ombre'] for q in g['q'] if q[11] and (affaires or not q[12])])

    def sommets(s, g):
        at = g['at']; Q = g['q']; n = len(Q)
        v = np.zeros((n, 4), DT)
        if n == 0: return v.reshape(-1)
        P = np.array([q[0] for q in Q]); Ns = np.array([q[1] for q in Q])
        Ns = Ns / (np.linalg.norm(Ns, axis=2, keepdims=True) + 1e-9)
        C = np.ones((n, 4, 4))
        # lumière aux sommets : pour les nuances et les îlots partagés
        for genre in {q[9] for q in Q}:
            f = s.ecl.get(genre)
            if f is None: continue
            idx = [i for i, q in enumerate(Q) if q[9] == genre and q[8] is None and (q[2] is None or q[2].instance)]
            if not idx: continue
            Pc = P[idx]; mi = Pc.mean(1, keepdims=True)
            if at.tuile:                                                 # nappes : la lumière est prise au sommet même, sans couture entre voisins
                C[idx, :, :3] = f((Pc + (mi - Pc) * 0.02).reshape(-1, 3), Ns[idx].reshape(-1, 3)).reshape(len(idx), 4, 3); continue
            for k in (0.12, 0.40):                                       # deux points par coin : un coin caché par une barre ne noircit pas tout
                C[idx, :, :3] += f((Pc + (mi - Pc) * k).reshape(-1, 3), Ns[idx].reshape(-1, 3)).reshape(len(idx), 4, 3) / 2
            C[idx, :, :3] -= 1
        if at.varie:                                                     # images répétées sous une lumière qui change : rapport à la première place
            idx, jum = [], []
            for i, q in enumerate(Q):
                il = q[2]
                if il is None or il.instance or not getattr(il, 'fini', False) or q[9] != 'dedans' or not il.quads: continue
                ms = q[3].mean(0); k = min(range(len(il.quads)), key=lambda j: np.abs(il.quads[j][0].mean(0) - ms).sum()); w = il.quads[k]
                o = [int(np.abs(w[0] - t).sum(1).argmin()) for t in q[3]]; idx.append(i); jum.append((w[1][o], w[2][o]))
            if idx:
                f = s.ecl_vide['dedans']; lum = lambda A, N: sum(f((A + (A.mean(1, keepdims=True) - A) * k).reshape(-1, 3), N.reshape(-1, 3)).reshape(len(A), 4, 3) for k in (0.15, 0.45)) / 2
                a, b = lum(P[idx], Ns[idx]), lum(np.array([j[0] for j in jum]), np.array([j[1] for j in jum])); C[idx, :, :3] *= np.clip(a / np.maximum(b, 0.05), 0.50, 1.0)
        uv = np.zeros((n, 4, 2))
        for i, q in enumerate(Q):
            if at.tuile:
                uv[i] = q[3] / at.metres
            elif q[2] is not None:
                il = q[2]
                uv[i] = [il.x, il.y] + np.clip(q[3] * [il.w / il.larg, il.h / il.haut], 0.02, [il.w - 0.02, il.h - 0.02])
            elif q[4] is not None:
                z = at.nuances[q[4]]
                p = q[0]
                a, b = np.linalg.norm(p[1] - p[0]) + np.linalg.norm(p[2] - p[3]), np.linalg.norm(p[3] - p[0]) + np.linalg.norm(p[2] - p[1])
                a, b = a / 2 * z.dens, b / 2 * z.dens
                if q[6] is not None:
                    uv[i] = [z.x, z.y] + np.clip(np.asarray(q[6], float), 0, 1) * [z.w, z.h]
                    continue
                tourne = b > a if z.bande else False
                if tourne: a, b = b, a
                a = min(a, z.w - 2); b = z.h - 1 if z.bande else min(b, z.h - 2)
                ou, ov = s.rng.random() * (z.w - 1 - a) + 0.5, 0.5 if z.bande else s.rng.random() * (z.h - 1 - b) + 0.5
                c = np.array([[0, b], [a, b], [a, 0], [0, 0]], float)
                if tourne: c = np.array([[0, 0], [0, b], [a, b], [a, 0]], float)
                uv[i] = [z.x + ou, z.y + ov] + c
            if q[5] is not None: C[i, :, :3] *= np.asarray(q[5])
            if q[8] is not None: C[i, :, :3] *= np.asarray(q[8])
            C[i, :, 3] *= q[7]
        v['p'] = P; v['uv'] = uv / [at.W, at.H]; v['c'] = np.clip(C * 255 + 0.5, 0, 255).astype(np.uint8)
        if g['nature'] in (INTERIEUR, LUMIERE):                           # tout est cuit : la lumière du jeu ne doit pas dépendre du sens des faces
            v['n'] = (0, 127, 0)
        else:
            for i, q in enumerate(Q):
                if q[10] is not None: Ns[i] = q[10]
            v['n'] = np.round(Ns * 127).astype(np.int8)
        return v.reshape(-1)

    def ecrire(s, chemin):
        b = bytearray(b'HZT1' + struct.pack('<i', len(s.groupes)))
        def chaine(x):
            x = x.encode(); return struct.pack('<H', len(x)) + x
        s.binaires = {}
        for g in s.groupes.values():
            v = s.sommets(g); s.binaires[g['nom']] = v
            b += chaine(g['nom']) + chaine('heralisz_utils:textures/' + (g['at'].tex if '/' in g['at'].tex else 'train/' + g['at'].tex) + '.png')
            b += struct.pack('<b3fii', g['nature'], *g['gliss'], g['porte'], len(v)) + v.tobytes()
        open(chemin, 'wb').write(b)
        return len(b)
