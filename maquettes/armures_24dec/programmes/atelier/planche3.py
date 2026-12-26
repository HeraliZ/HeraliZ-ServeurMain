"""Planche « la montée en niveau » : quatre tenues complètes, de face, de dos et en silhouette. Lumière de présentation (clé, contre-jour, creux)."""
import sys
from vue3 import *
from coupe import norm
def gf(a, s):
    """Flou doux : trois moyennes glissantes."""
    a = np.asarray(a, np.float32); r = max(1, int(round(s * .94)))
    for _ in range(3):
        for ax in (0, 1):
            a = np.moveaxis(a, ax, 0); q = np.concatenate([np.repeat(a[:1], r + 1, 0), a, np.repeat(a[-1:], r, 0)]).astype(np.float64); c = np.cumsum(q, 0); a = ((c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)).astype(np.float32); a = np.moveaxis(a, 0, ax)
    return a
_ma = {}
def masque(i):
    """Texture du contre-jour : blanche, éteinte sur les verres qui brillent."""
    if id(i) not in _ma: f = i[..., :3].astype(np.float32) / 255; o = np.clip((f[..., 0] - .45) / .2, 0, 1) * np.clip((f[..., 0] - f[..., 2] - .35) / .2, 0, 1); b = ((1 - o) * 255).astype(np.uint8); _ma[id(i)] = np.ascontiguousarray(np.dstack([b, b, b, i[..., 3]]))
    return _ma[id(i)]
def rendre(scs, places, W, H, tour, haut, dist, fov, cible, ss=3):
    """Rend (couleur, opacité, contre-jour, profondeur) sur fond vide."""
    V, U, N, T, IM, DR = [], [], [], [], [], []
    for sc, (x, y, z, a) in zip(scs, places):
        M = rot(0, a, 0); V.append(np.array(sc.v) @ M.T + (x, y, z)); U.append(np.array(sc.uv)); N.append(np.array(sc.n) @ M.T); T += [len(IM) + i for i in sc.t]; IM += sc.im; DR += sc.dr
    V, U, N = np.concatenate(V), np.concatenate(U), np.concatenate(N); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    a, h = math.radians(tour), math.radians(haut); av = np.array([math.sin(a) * math.cos(h), -math.sin(h), math.cos(a) * math.cos(h)]); o = np.array(cible, float) - av * dist; dr = np.array([-math.cos(a), 0, math.sin(a)]); up = np.cross(av, dr); up = up if up[1] > 0 else -up
    q = V - o; vu = np.stack([q @ dr, q @ up, q @ av], -1); W2, H2 = W * ss, H * ss; foc = H2 / 2 / math.tan(math.radians(fov) / 2); g = lambda x, y, z: norm(dr * x + up * y - av * z)
    cle, app, l1, l2 = g(-.62, .85, .75), g(.9, .15, .55), g(1.0, .35, -.62), g(-1.0, .45, -.75); lum = .32 + .82 * np.clip(N @ cle, 0, None) + .20 * np.clip(N @ app, 0, None) + .12 * np.clip(N[..., 1], 0, None); rim = np.clip(N @ l1, 0, None) ** 1.6 * .95 + np.clip(N @ l2, 0, None) ** 1.8 * .7; rim = rim * np.clip(1 - N @ (-av), 0, 1) ** 1.7 * 1.5
    prof = vu[..., 2].mean(1); ordre = np.array(sorted(range(len(DR)), key=lambda i: (DR[i] == 2, -prof[i] if DR[i] == 2 else 0))); P = lambda a: a.ctypes.data_as(ctypes.c_void_p); n = len(ordre); T0 = np.array(T, np.int32)[ordre]; D = np.array(DR, np.int32)[ordre]; out = []
    for l, ims in ((lum, IM), (rim, [masque(i) for i in IM])):
        dat = np.concatenate([vu, U, l[..., None]], -1)[ordre].astype(np.float32); ims = [np.ascontiguousarray(i) for i in ims]; ptr = (ctypes.c_void_p * len(ims))(*[i.ctypes.data for i in ims]); tw = np.array([i.shape[1] for i in ims], np.int32); th = np.array([i.shape[0] for i in ims], np.int32); rgb = np.full((H2, W2, 3), -1, np.float32); zb = np.zeros((H2, W2), np.float32); co = np.ones((n, 4), np.float32)
        R_.dessiner(n, P(dat), P(co), P(T0), ptr, P(tw), P(th), P(D), ctypes.c_float(.1), W2, H2, ctypes.c_float(foc), 0, ctypes.c_float(1.0), P(rgb), P(zb), None); out.append((rgb, zb))
    (c, z), (r, _) = out; al = (z > 0).astype(np.float32); c, r = np.clip(c, 0, 2) * al[..., None], np.clip(r[..., 0], 0, 1) * al; zz = np.where(z > 0, 1 / np.maximum(z, 1e-6), 0)
    oc_ = np.zeros_like(al)                                         # creux entre les volumes : un point plus loin que ses voisins s'assombrit
    for s, k in ((2.2 * ss, .55), (7 * ss, .55), (18 * ss, .35)): m = gf(al, s) + 1e-4; mo_ = gf(zz * al, s) / m; oc_ += k * np.clip((zz - mo_) / 2.2, 0, 1)
    c = c * (1 - np.clip(oc_, 0, .62))[..., None]; f = lambda x: x.reshape(H, ss, W, ss, -1).mean((1, 3)); return f(c), f(al)[..., 0], f(r)[..., 0]
def fondre(W, H, bas=.86, coul=(.105, .120, .145), clair=(.20, .225, .265), centres=()):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); y /= H; x /= W; k = np.exp(-((y - .42) / .42) ** 2)[..., None]; c = np.array(coul) * (1 - k) + np.array(clair) * k; s = np.clip((y - bas) / .02, 0, 1)[..., None]; c = c * (1 - .28 * s * (1 - np.clip((y - bas) / (1 - bas), 0, 1)[..., None] * .4))
    for cx, co in centres: c = c + np.exp(-(((x - cx) / .085) ** 2 + ((y - .45) / .36) ** 2))[..., None] * np.array(co) * .085
    return c
def composer(fond_, c, al, r, liser=(.80, .90, 1.0), k=.75):
    lu = (np.clip((c[..., 0] - .62) / .3, 0, 1) * np.clip((.40 - c[..., 2]) / .3, 0, 1) * np.clip((c[..., 1] - .28) / .2, 0, 1) * np.clip(.9 - c[..., 1], 0, 1)); im = fond_ * (1 - al[..., None]) + c + r[..., None] * np.array(liser) * k * (.35 + .65 * np.clip(c.mean(2) * 3, 0, 1))[..., None]
    for s, g in ((3, .30), (14, .35)): im = im + gf(lu, s)[..., None] * np.array([1.0, .55, .12]) * g
    return im
def ombre_sol(W, H, places, e, y0, k=.6, sx=8.5, sy=2.1):
    d = ImageDraw.Draw(o := Image.new("L", (W, H), 0))
    for x in places: d.ellipse((x - sx * e, y0 - sy * e, x + sx * e, y0 + sy * e), fill=int(255 * k))
    return np.asarray(o.filter(ImageFilter.GaussianBlur(e * 1.3)), np.float32) / 255
RAR = dict(commun=("Commun", "#9a9a9a"), rare=("Rare", "#3f8cff"), epique=("Épique", "#a64dff"), unique=("Unique", "#ff3333"))
QUATRE = [("citadin3", "Citadin", "commun"), ("vipere3", "Vipère", "rare"), ("belier3", "Bélier", "epique"), ("titan3", "Titan", "unique")]
def main(sortie, W=2400):
    from matieres import hx
    H1, H2, H3, TT, LG = 980, 740, 520, 96, 104; scs = [perso(n) for n, *_ in QUATRE]; E = 24.2; X = [37.6, 15.1, -8.6, -34.9]
    im = Image.new("RGB", (W, TT + H1 + LG + H2 + H3 + 50), (17, 19, 24)); d = ImageDraw.Draw(im); d.text((44, 24), "La montée en niveau", font=police(46), fill=(242, 242, 240)); ti = d.textlength("La montée en niveau", font=police(46)); d.text((44 + ti + 28, 41), "chaque niveau ajoute des pièces et du volume", font=police(26, False), fill=(160, 168, 180))
    dist, fov = 230, 0; larg = 4 * E + 0.0; foc = lambda W_: W_ / larg                                             # échelle : pixels par unité
    def rang(H, tour_, cy, rot_, ss=3, larg_=None):
        e = W / (larg_ or larg); pl = lambda r_: [(x * (larg_ or larg) / larg, 0, 0, r_) for x in X]; fv = math.degrees(2 * math.atan(H / e / 2 / dist)); c, al, r = rendre(scs, pl(rot_), W, H, tour_, 5, dist, fv, (0, cy, 0), ss); return c, al, r, e
    c, al, r, e = rang(H1, 0, 17.0, 0 + 28); cen = [((W / 2 - (-x) * -e * -1) / W, hx(RAR[k][1])) for x, (_, _, k) in zip(X, QUATRE)]; cen = [((W / 2 - x * e) / W, hx(RAR[k][1])) for x, (_, _, k) in zip(X, QUATRE)]
    f = fondre(W, H1, .90, centres=cen); y0 = H1 / 2 + 17.0 * e; so = ombre_sol(W, H1, [W / 2 - x * e for x in X], e, y0 + 4); f = f * (1 - so * .75)[..., None]; z = composer(f, c, al, r); im.paste(Image.fromarray((np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)), (0, TT))
    for x, (n, nom, k) in zip(X, QUATRE):
        cx = W / 2 - x * e; y = TT + H1 + 12; d.text((cx, y), nom, font=police(40), fill=(245, 245, 243), anchor="ma"); lib, co = RAR[k]; w = d.textlength(lib, font=police(25)); d.rounded_rectangle((cx - w / 2 - 16, y + 50, cx + w / 2 + 16, y + 84), 8, fill=tuple(int(v * .32) for v in Image.new("RGB", (1, 1), co).getpixel((0, 0))), outline=co, width=2); d.text((cx, y + 67), lib, font=police(25), fill=co if k != "commun" else "#d6d6d6", anchor="mm")
    y = TT + H1 + LG; c, al, r, e2 = rang(H2, 0, 17.0, 180 + 28, larg_=larg * 1.28); X2 = [W / 2 - x * e for x in X]; f = fondre(W, H2, .90); so = ombre_sol(W, H2, X2, e2, H2 / 2 + 17.0 * e2 + 2); z = composer(f * (1 - so * .75)[..., None], c, al, r); im.paste(Image.fromarray((np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)), (0, y)); d.text((44, y + 22), "De dos", font=police(26), fill=(178, 185, 196))
    y += H2; c, al, r, e3 = rang(H3, 0, 17.0, 0, larg_=larg * 1.85); g = np.full((H3, W, 3), .80, np.float32) * np.array([.96, .98, 1.0]); z = g * (1 - al[..., None]) + np.array([.03, .035, .045]) * al[..., None]; im.paste(Image.fromarray((np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)), (0, y)); d.text((44, y + 14), "Silhouettes", font=police(26), fill=(52, 58, 68))
    d.text((44, y + H3 + 11), "Rendu de présentation, à partir des volumes et des textures du jeu. Pas encore vu dans le vrai jeu.", font=police(20, False), fill=(120, 128, 140)); im.save(sortie, quality=90, optimize=True); print(sortie, im.size, os.path.getsize(sortie) // 1024, "Ko")
if __name__ == "__main__": main(sys.argv[1], *(int(x) for x in sys.argv[2:3]))
