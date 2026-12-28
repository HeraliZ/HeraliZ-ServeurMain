"""Sang et verre étoilé posés sur les vitres pendant la cinématique (images percées, fines) : python traces.py DOSSIER_ASSETS."""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../train'))
import matieres as M


def grille(w, h): y, x = np.mgrid[0:h, 0:w] + 0.5; return x, y


def goutte(e, x, y, cx, cy, r, f=1.0): d = np.hypot((x - cx), (y - cy) / f); return np.maximum(e, np.clip((r - d) / (r * 0.45 + 1.0), 0, 1) * min(1, 0.45 + r / 14))


def coulures(e, x, y, r, base, n, long, larg):
    """Filets qui descendent, ondulent un peu et finissent par une goutte plus épaisse."""
    for _ in range(n):
        cx, cy = base(r); l, w = long * r.uniform(0.25, 1) ** 1.4, larg * r.uniform(0.5, 1.2); xx = cx + 2.6 * np.sin(y / 21.0 + r.uniform(0, 6)) * np.clip((y - cy) / 60, 0, 1); u = np.clip((y - cy) / l, 0, 1); d = np.abs(x - xx); e = np.maximum(e, np.clip((w * (1 - 0.45 * u) - d) / 1.8, 0, 1) * (y > cy) * (y < cy + l) * 0.62); e = goutte(e, x, y, cx + 2.6 * np.sin((cy + l) / 21.0), cy + l, w * 1.25, 1.5)
    return e


def impact(n=768):
    """Éclaboussure du choc : cœur plein aux bords déchirés, langues projetées, gouttelettes étirées vers l'extérieur, coulures."""
    x, y = grille(n, n); r = np.random.default_rng(5); cx, cy = n * 0.49, n * 0.43; dx, dy = x - cx, y - cy; a = np.arctan2(dy, dx); d = np.hypot(dx, dy); A = np.stack([np.cos(a), np.sin(a)]); f = M.fbm(A[0] * 60, A[1] * 60, 14.0, 21, 5); f2 = M.bruit(A[0] * 60, A[1] * 60, 2.4, 22); R = n * (0.105 + 0.12 * f + 0.17 * np.maximum(0, f2 - 0.62) * 2.0); e = np.clip((R - d) / (n * 0.055), 0, 1) * (0.55 + 0.6 * M.fbm(x, y, 40.0, 23, 4))
    for _ in range(620):
        an, q = r.uniform(0, 6.283), r.random() ** 0.7; q = n * (0.13 + 0.36 * q); s = max(0.8, r.exponential(2.4) * (1.35 - q / n)); et = r.uniform(1.0, 3.4); u, v = np.cos(an), np.sin(an); px, py = cx + u * q, cy + v * q; m = int(s * et + 6); X0, X1, Y0, Y1 = int(max(0, px - m)), int(min(n, px + m)), int(max(0, py - m)), int(min(n, py + m))
        if X1 <= X0 or Y1 <= Y0: continue
        X, Y = x[Y0:Y1, X0:X1] - px, y[Y0:Y1, X0:X1] - py; w = np.hypot((X * u + Y * v) / et, -X * v + Y * u); e[Y0:Y1, X0:X1] = np.maximum(e[Y0:Y1, X0:X1], np.clip((s - w) / 1.2, 0, 1) * min(0.8, 0.30 + s / 12))
    e = coulures(e, x, y, r, lambda r: (cx + r.normal(0, n * 0.085), cy + r.uniform(0.02, 0.14) * n), 9, n * 0.34, 4.2)
    e = np.clip(e * M.pas(0, 14, np.minimum(np.minimum(x, n - x), np.minimum(y, n - y))), 0, 1); q = e.reshape(n // 6, 6, n // 6, 6); return en_pixels(caillots(0.55 * q.mean((1, 3)) + 0.45 * q.max((1, 3)), np.random.default_rng(24)), 4)


# Sang en pixels : couche fine et translucide, sang, cœur, et le bord qui a séché (épais, presque noir). Sombre : la lampe de la voiture l'éclaircit.
FIN, NAPPE, COEUR, SEC = (110, 26, 22), (94, 18, 16), (74, 13, 12), (44, 8, 8)


def en_pixels(im, k):
    """Image en gros pixels, agrandie k fois (nette de tout près) ; les points vides gardent une teinte de sang : pas de liseré clair au loin."""
    im[im[..., 3] == 0, :3] = SEC; return np.repeat(np.repeat(im, k, 0), k, 1) / 255.0


def caillots(e, r):
    """Épaisseur de sang (0..1) en pixels de quatre teintes ; le bas et le bord des nappes épaisses sèchent plus sombres, par morceaux."""
    h, w = e.shape; im = np.zeros((h, w, 4), np.uint8); b = e + 0.05 * (r.random((h, w)) - 0.5) * (e > 0.05)
    for seuil, c, a in ((0.08, FIN, 120), (0.24, FIN, 178), (0.40, NAPPE, 226), (0.62, COEUR, 250)): im[b > seuil] = (*c, a)
    p = np.pad(e > 0.24, 1); bord = (e > 0.24) & ~(p[2:, 1:-1] & p[:-2, 1:-1] & p[1:-1, 2:] & p[1:-1, :-2]); bas = (e > 0.24) & ~p[2:, 1:-1]
    im[(bord & (r.random((h, w)) < 0.45)) | (bas & (r.random((h, w)) < 0.8))] = (*SEC, 245); return im


def tete(n=128):
    """La tête arrachée qui glisse sur la vitre, en pixels de 1/116 de bloc. Rangs 0 à 55 : la traînée, étalée dans le sens du glissement, plus chargée en haut, trouée, rongée, qui s'épuise ; rangs 60 à 123 :
    quatre coulures (2 à 5 points de large), leurs gouttes, et deux flaques du rebord (CineActeurs.Sang en lit les places)."""
    r = np.random.default_rng(31); H = 56; y, x = np.mgrid[0:H, 0:n] + 0.5; im = np.zeros((n, n, 4), np.uint8)
    haut, bas = 2 + 17 * M.fbm(x, y * 0, 21.0, 81, 4) + 4 * M.bruit(x, y * 0, 5.0, 82), 34 + 21 * M.fbm(x, y * 0, 16.0, 83, 4) - 5.0 * x / n + 5 * M.bruit(x, y * 0, 4.0, 84)      # les deux bords, chacun le sien
    v = (y - haut) / (bas - haut); dans = np.clip(np.minimum(v, 1 - v) * 5.0, 0, 1) * (v > 0) * (v < 1)
    charge = 0.98 - 0.42 * v - 0.30 * (x / n) ** 1.3; stries = M.bruit(x, y, (34.0, 1.35), 85); large = M.bruit(x, y, (22.0, 5.5), 86)                                      # plus épais en haut, s'épuise ; stries du frottement
    e = dans * charge * (0.42 + 0.62 * stries + 0.34 * large); trous = (stries < 0.24 + 0.22 * x / n) | (large < 0.16 + 0.10 * x / n) | (M.fbm(x, y, 11.0, 87, 3) > 0.78); e = np.where(trous, e * 0.12, e)
    e *= np.clip((x - 15 * M.bruit(x * 0, y, 5.0, 88) - 4 * M.bruit(x * 0, y, 1.6, 89)) / 3, 0, 1)                                                                                                        # le départ, déchiré
    for _ in range(70):                                                                                                                                               # éclats autour, étirés dans le sens de la marche
        px, py = int(r.integers(2, n - 5)), int(r.choice([r.integers(0, 9), r.integers(44, 55)])); e[py, px:px + int(r.integers(1, 4))] = r.uniform(0.3, 0.6)
    im[:H] = caillots(np.clip(e, 0, 1), r)
    for k, l in enumerate((2, 3, 4, 5)):                                                                                                                              # les coulures : filet clair au milieu, bord sombre ; plus fin en haut
        x0 = 4 + 10 * k
        for j in range(64):
            for i in range(l):
                c, a = (SEC, 235) if (i in (0, l - 1) and l > 2 and r.random() < 0.55) else (COEUR, 245) if r.random() < 0.6 else (NAPPE, 232)
                if j < 10 and (j // 2 + i) % 3 == 0: c, a = FIN, 178
                im[60 + j, x0 + i] = (*c, a)
        gl, gh = l + 2, l + 4; gx = 46 + 12 * k; Y, X = np.mgrid[0:gh, 0:gl] + 0.5; dd = np.hypot((X - gl / 2) / (gl / 2), (Y - gh * 0.58) / (gh * 0.58) * np.where(Y < gh * 0.58, 1.0, 1.25)); g = np.zeros((gh, gl, 4), np.uint8); g[dd < 1.05] = (*COEUR, 252); g[(dd < 1.05) & ((dd > 0.72) | (Y > gh * 0.8))] = (*SEC, 250); g[gh // 2 - 1, gl // 2 - (gl > 4)] = (150, 74, 66, 255); im[60:60 + gh, gx:gx + gl] = g      # la goutte et son reflet
    for k, (l, h) in enumerate(((26, 5), (18, 4))):                                                                                                                   # flaques sur le rebord : plates, bombées au milieu
        Y, X = np.mgrid[0:h, 0:l] + 0.5; m = Y > h * np.abs((X - l / 2) / (l / 2)) ** 1.7; g = np.zeros((h, l, 4), np.uint8); g[m] = (*COEUR, 250); g[m & ((Y > h - 1) | (r.random((h, l)) < 0.18))] = (*SEC, 250); im[80 + 10 * k:80 + 10 * k + h, 46:46 + l] = g
    return en_pixels(im, 4)


def chair(n=64):
    """Le cou tranché (MortModele.COU) : chair à vif en haut, os en bas."""
    r = np.random.default_rng(4); c = np.array([NAPPE, FIN, COEUR, (124, 40, 34), SEC])[r.integers(0, 5, (n, n))]; c[n // 2:] = np.array([[206, 190, 160], [184, 164, 132], [222, 208, 182]])[r.integers(0, 3, (n // 2, n))]
    return en_pixels(np.concatenate([c, np.full((n, n, 1), 255)], 2).astype(np.uint8), 2)


def lambeaux(w=1024, h=512):
    """Huit morceaux collés au verre : chair, peau, cheveux, dent."""
    o = np.zeros((h, w, 4)); s = w // 4
    for i in range(8):
        x, y = grille(s, s); u, v = (x - s / 2) / s, (y - s / 2) / s; a = np.arctan2(v, u); d = np.hypot(u, v * (1.0 + 0.4 * (i % 3))); f = M.fbm(np.cos(a) * 20, np.sin(a) * 20, 17.0, 40 + i, 3); R = 0.10 + 0.24 * f; k = np.clip((R - d) / 0.05, 0, 1); n = M.fbm(x, y, 16.0, 50 + i, 5); fi = M.crete(x, y, 13.0, 60 + i, 3) if hasattr(M, 'crete') else M.bruit(x, y, (4.0, 22.0), 60 + i)
        if i == 6: mask = (M.bruit(x + 30 * np.sin(y / 40.0), y, (2.6, 60.0), 70) > 0.62) & (d < 0.40 * (0.5 + f)); c = M.col(46, 30, 22) * (0.6 + 0.8 * n)[..., None]; A = mask * 1.0
        elif i in (2, 7): k = np.clip((0.12 - np.hypot(u, v * 0.62)) / 0.02, 0, 1); c = M.melange(M.col(222, 206, 160) * np.ones((s, s, 1)), M.col(84, 20, 16) * np.ones((s, s, 1)), M.pas(0.02, 0.16, v)) * (0.8 + 0.3 * n)[..., None]; A = k
        else: c = M.melange(M.col(98, 24, 20) * np.ones((s, s, 1)), M.col(40, 7, 7) * np.ones((s, s, 1)), M.pas(0.35, 0.7, n)); c = M.melange(c, M.col(196, 142, 116) * np.ones((s, s, 1)), 0.5 * M.pas(0.6, 0.8, fi) * (i % 2)); gy, gx = np.gradient(ndimage.gaussian_filter(k * 10 + n * 6, 1.5)); c = np.clip(c * (1 - (gx + gy) * 0.5)[..., None], 0, 1); A = M.pas(0.02, 0.25, k)
        o[(i // 4) * s:(i // 4 + 1) * s, (i % 4) * s:(i % 4 + 1) * s] = np.concatenate([c, (A * 0.97)[..., None]], 2)
    return o


def fissures(n=768):
    """Verre étoilé : pastille broyée, rayons brisés de plus en plus fins, arcs entre eux, liserés clairs."""
    x, y = grille(n, n); r = np.random.default_rng(3); c0 = np.array([n * 0.5, n * 0.5]); a = np.zeros((n, n))
    def trait(p, q, w, f):
        nonlocal a
        X0, X1, Y0, Y1 = [int(np.clip(v, 0, n)) for v in (min(p[0], q[0]) - 4, max(p[0], q[0]) + 4, min(p[1], q[1]) - 4, max(p[1], q[1]) + 4)]
        if X1 <= X0 or Y1 <= Y0: return
        X, Y = x[Y0:Y1, X0:X1], y[Y0:Y1, X0:X1]; d = q - p; l = max(1e-6, d @ d); t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / l, 0, 1); e = np.hypot(X - p[0] - d[0] * t, Y - p[1] - d[1] * t); a[Y0:Y1, X0:X1] = np.maximum(a[Y0:Y1, X0:X1], np.clip(w - e + 0.5, 0, 1) * f)
    R = []
    for k in range(19):
        an = (k + r.uniform(-0.35, 0.35)) / 19 * 6.283; L = n * r.uniform(0.24, 0.49); p = c0 + 0; P = [p]; m = 9
        for j in range(1, m + 1): an2 = an + r.normal(0, 0.011) * j ** 0.3 + 0.05 * (k % 3 - 1) * (j / m) ** 2; P.append(c0 + L * (j / m) * np.array([np.cos(an2), np.sin(an2)]))
        for j in range(m): trait(P[j], P[j + 1], 1.5 * (1 - 0.65 * j / m), 0.95 - 0.55 * j / m)
        if r.random() < 0.7: j = r.integers(3, 7); q = P[j] + n * 0.12 * np.array([np.cos(an + r.choice((-0.6, 0.6))), np.sin(an + r.choice((-0.6, 0.6)))]); trait(P[j], q, 0.8, 0.5)
        R.append(P)
    for j in (1, 2, 3, 5):
        for k in range(19):
            if r.random() < 0.80 - 0.09 * j: trait(R[k][j], R[(k + 1) % 19][j], 0.9, 0.62 - 0.07 * j)
    d = np.hypot(x - c0[0], y - c0[1]); po = M.pas(n * 0.055, n * 0.030, d + 14 * (M.bruit(x, y, 9.0, 80) - 0.5)); a = np.maximum(a, po * (0.45 + 0.5 * (M.bruit(x, y, 3.0, 81) > 0.5))); a = np.maximum(a, 0.16 * M.pas(n * 0.16, n * 0.04, d)); c = M.col(226, 236, 240) * (0.80 + 0.25 * M.bruit(x, y, 4.0, 82))[..., None]; return np.concatenate([c, a[..., None]], 2)


if __name__ == '__main__':
    v = sys.argv[1] + '/textures/cine/'; os.makedirs(v, exist_ok=True)
    for n, f in (('sang_impact', impact), ('sang_tete', tete), ('chair', chair), ('lambeaux', lambeaux), ('fissures', fissures)): o = np.clip(f(), 0, 1); o[o[..., 3] < 0.004, :3] = o[o[..., 3] > 0.5, :3].mean(0); Image.fromarray((o * 255 + 0.5).astype(np.uint8), 'RGBA').save(v + n + '.png', optimize=True)
