"""Vrais plis de vêtement : on laisse tomber un tube de tissu sur le corps, on relève sa hauteur, on la range dans plis_<nom>.npy (tour x hauteur)."""
import ctypes, sys, time
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent; L = ctypes.CDLL(str(ICI / "drap_c.so")); F = np.float32; P = lambda a: a.ctypes.data_as(ctypes.c_void_p); C = ctypes.c_float
def contour(hx, hz, r, n, cx=0.0, cz=0.0):
    """n points régulièrement espacés autour d'un rectangle arrondi, départ devant au milieu (z négatif), vers x positif ; renvoie aussi le périmètre."""
    t = np.linspace(0, 2 * np.pi, 4001)[:-1]; a = [((hx - r), 0)]; pts = []; seg = [((0, -hz), (hx - r, -hz))]
    S = []; q = lambda ox, oz, a0: [(ox + r * np.cos(b), oz + r * np.sin(b)) for b in np.linspace(a0, a0 + np.pi / 2, 24)]
    S += [(0, -hz)] + q(hx - r, -hz + r, -np.pi / 2) + q(hx - r, hz - r, 0) + q(-hx + r, hz - r, np.pi / 2) + q(-hx + r, -hz + r, np.pi) + [(0, -hz)]
    S = np.array(S); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; u = np.arange(n) / n * d[-1]; return np.column_stack([np.interp(u, d, S[:, 0]) + cx, np.interp(u, d, S[:, 1]) + cz]), d[-1]
def simuler(nom, y0, y1, corps, ampleur, longueur, nu=160, nv=140, tenus=(1, 1), bords=(1.0, 1.0), pas=220, iter=14, g=9.0, raide=.35, plis=.80, saut=6, ep=.06, graine=1, W=768, H=768, frein=.90, serre=None):
    """corps(y) -> (hx, hz, r, cx, cz) ; ampleur(t) et longueur(t) : tour et longueur du tissu par rapport au corps, t de 0 (haut) à 1 (bas) ; serre(t) : demi-tour imposé (poignet, ceinture)."""
    t0 = time.time(); r = np.random.default_rng(graine); T = np.linspace(0, 1, nv); Y = y0 + (y1 - y0) * T; X = np.zeros((nv, nu, 3), F); per = np.zeros(nv)
    for j, y in enumerate(Y):
        hx, hz, ra, cx, cz = corps(y); per[j] = contour(hx + ep, hz + ep, ra + ep, nu, cx, cz)[1]; t = T[j]; o = (ampleur(t) - 1) * per[j] / (2 * np.pi); o = o * (bords[0] if j == 0 and tenus[0] else bords[1] if j == nv - 1 and tenus[1] else 1); q, _ = contour(hx + ep + o, hz + ep + o, ra + ep + o, nu, cx, cz); X[j, :, 0], X[j, :, 1], X[j, :, 2] = q[:, 0], y, q[:, 1]
    n = np.zeros_like(X); c = np.array([(corps(y)[3], y, corps(y)[4]) for y in Y], F); d = X - c[:, None]; d /= np.linalg.norm(d, axis=2, keepdims=True) + 1e-6
    b = r.normal(0, 1, (nv // 6 + 2, nu // 6 + 1)); jj, uu = np.mgrid[0:nv, 0:nu]; a0, a1 = jj / 6, uu / 6; i0, i1 = a0.astype(int), a1.astype(int); fa, fb = a0 - i0, a1 - i1; m = b.shape[1]; n1 = (i1 + 1) % m; bb = (b[i0, i1 % m] * (1 - fa) + b[i0 + 1, i1 % m] * fa) * (1 - fb) + (b[i0, n1] * (1 - fa) + b[i0 + 1, n1] * fa) * fb
    X += (d * (.06 * bb)[..., None]).astype(F); w = np.ones((nv, nu), F); lu = (per / nu * np.array([ampleur(t) for t in T])).astype(F); lv = ((Y[1] - Y[0]) * np.array([longueur(t) for t in T])).astype(F)
    for k, j in ((0, 0), (1, nv - 1)):
        if tenus[k]: w[j] = 0; X[j] = X[j] - (d[j] * (.06 * bb[j])[..., None])
    ys = np.linspace(min(y0, y1) - 2, max(y0, y1) + 2, 64); K = np.array([[*corps(y)] for y in ys], F); p = np.ascontiguousarray(X.reshape(-1, 3), F)
    L.draper(nu, nv, P(p), P(np.ascontiguousarray(w.ravel())), P(lu), P(lv), P(np.ascontiguousarray(K)), 64, C(ys[0]), C(ys[-1]), C(ep), C(g), C(plis), C(raide), saut, pas, iter, C(frein)); p = p.reshape(nv, nu, 3)
    # hauteur au-dessus du corps, rangée par place sur le tour (0..1, départ devant au milieu) et par y
    s, h = np.zeros((nv, nu)), np.zeros((nv, nu))
    for j in range(nv):
        for q in (0,): pass
    hx, hz, ra, cx, cz = np.array([corps(y) for y in p[..., 1].ravel()]).T.reshape(5, nv, nu); x, z = p[..., 0] - cx, p[..., 2] - cz; ax, az = np.abs(x) - (hx - ra), np.abs(z) - (hz - ra); l = np.hypot(np.maximum(ax, 0), np.maximum(az, 0)); h = l + np.minimum(np.maximum(ax, az), 0) - ra
    sx, sz = np.clip(x, -(hx - ra), hx - ra), np.clip(z, -(hz - ra), hz - ra); an = np.arctan2(np.maximum(ax, 0), np.maximum(az, 0)) if False else None
    # place sur le tour : angle du point projeté sur le contour arrondi (même règle que tour_de)
    s = tour_de(x, z, hx, hz, ra); I = np.arange(nv * nu).reshape(nv, nu); a, b_, c_, d_ = I[:-1], np.roll(I, -1, 1)[:-1], np.roll(I, -1, 1)[1:], I[1:]; tri = np.concatenate([np.stack([a, b_, c_], -1).reshape(-1, 3), np.stack([a, c_, d_], -1).reshape(-1, 3)]).astype(np.int32)
    sp = s.ravel() * W; S3 = sp[tri]; S3 = np.where(S3 - S3[:, :1] > W / 2, S3 - W, np.where(S3 - S3[:, :1] < -W / 2, S3 + W, S3)); tr = np.arange(len(tri) * 3, dtype=np.int32).reshape(-1, 3); Z = np.full((H, W), -1, F); lo, hi = min(y0, y1), max(y0, y1)
    L.carte(len(tri), P(tr), P(S3.ravel().astype(F)), P(((p[..., 1].ravel()[tri] - lo) / (hi - lo) * H).ravel().astype(F)), P(h.ravel()[tri].ravel().astype(F)), W, H, P(Z)); vide = Z < -.5; Z[vide] = np.median(Z[~vide]); np.save(ICI / f"plis_{nom}.npy", dict(z=Z, y0=lo, y1=hi), allow_pickle=True); print(f"{nom} : {time.time() - t0:.1f} s, relief {np.percentile(Z, 2):.2f} à {np.percentile(Z, 98):.2f}, trous {vide.mean():.1%}", flush=True); return Z
def tour_de(x, z, hx, hz, r):
    """Place 0..1 sur le tour du rectangle arrondi, départ devant au milieu, vers x positif."""
    x, z, hx, hz, r = np.broadcast_arrays(*[np.asarray(k, float) for k in (x, z, hx, hz, r)]); a, b = hx - r, hz - r; q = np.pi / 2 * r; P_ = 4 * a + 4 * b + 4 * q; dx, dz = np.maximum(np.abs(x) - a, 0), np.maximum(np.abs(z) - b, 0); t = np.arctan2(dx, dz + 1e-9)         # 0 : face avant/arrière, pi/2 : côté
    coin = (dx > 0) & (dz > 0); dev = (np.abs(z) - hz) >= (np.abs(x) - hx); m = np.where(coin, a + t * r, np.where(dev, np.minimum(np.abs(x), a), a + q + (b - np.minimum(np.abs(z), b))))      # quart avant : du milieu devant vers le milieu du côté
    Q = P_ / 4; m = np.where(coin | dev | True, m, m); s = np.where(z < 0, m, 2 * Q - m); s = np.where(x >= 0, s, P_ - s); return np.mod(s / P_, 1.0)
if __name__ == "__main__":
    from PIL import Image
    arr = lambda hx, hz, r, cx=0.0, cz=0.0: (lambda y: (hx, hz, r, cx, cz))
    bosse = lambda t, c, l: np.exp(-((t - c) / l) ** 2)
    Z = simuler("essai", -2.2, 9.2, arr(2.1, 2.1, .8), lambda t: 1.13 - .04 * t, lambda t: 1.06 + .26 * bosse(t, .52, .15) + .30 * bosse(t, .90, .10), bords=(1, .3), nu=120, nv=130, pas=140, iter=16, raide=.5, plis=.86, W=512, H=512)
    gy, gx = np.gradient(Z); n = np.dstack([-gx * 22, -gy * 22, np.ones_like(Z)]); n /= np.linalg.norm(n, axis=2, keepdims=True); l = np.array([-.35, -.75, .56]); im = np.clip(.25 + .85 * (n @ l), 0, 1); Image.fromarray((im * 255).astype(np.uint8)).save(ICI / "drap_essai.png")
