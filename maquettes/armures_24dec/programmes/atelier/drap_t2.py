from drap_t import *
L_ = []
for kw in (dict(nu=64, nv=72, saut=4, raide=.3, plis=.88), dict(nu=80, nv=90, saut=5, raide=.35, plis=.92), dict(nu=64, nv=72, saut=5, raide=.5, plis=.96), dict(nu=80, nv=90, saut=6, raide=.6, plis=.97)):
    Z = simuler("t", -2.2, 9.2, arr(2.1, 2.1, 1.2), lambda t: 1.17, lambda t: 1.03 + .10 * bosse(t, .50, .14) + .14 * bosse(t, .90, .09), bords=(1, .35), pas=160, iter=16, W=384, H=384, g=1.0, frein=.7, **kw); L_.append(vue(Z, 22))
Image.fromarray(np.hstack(L_)).save("drap_t.png")
