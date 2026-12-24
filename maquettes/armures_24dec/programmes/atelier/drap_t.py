from drap import *
from PIL import Image
arr = lambda hx, hz, r, cx=0.0, cz=0.0: (lambda y: (hx, hz, r, cx, cz)); bosse = lambda t, c, l: np.exp(-((t - c) / l) ** 2)
def vue(Z, k, nom=None):
    gy, gx = np.gradient(Z); n = np.dstack([-gx * k, -gy * k, np.ones_like(Z)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return (np.clip(.25 + .85 * (n @ np.array([-.35, -.75, .56])), 0, 1) * 255).astype(np.uint8)
if __name__ == "__main__":
    L_ = []
    for kw in (dict(saut=6, raide=.3, plis=.88), dict(saut=8, raide=.4, plis=.92), dict(saut=10, raide=.3, plis=.90), dict(saut=8, raide=.2, plis=.86)):
        Z = simuler("t", -2.2, 9.2, arr(2.1, 2.1, 1.2), lambda t: 1.15, lambda t: 1.015 + .10 * bosse(t, .50, .14) + .16 * bosse(t, .90, .09), bords=(1, .3), nu=120, nv=130, pas=120, iter=16, W=384, H=384, g=2.0, frein=.7, **kw); L_.append(vue(Z, 22))
    Image.fromarray(np.hstack(L_)).save("drap_t.png")
