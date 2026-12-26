"""Planche des casques façon DayZ : chaque casque porté (face, profil, trois quarts, dos), la pièce de DayZ en petit à côté."""
import sys
from planche3 import *
from vue_dz import buste, S5
REF = Path("TRAVAIL/refs/dayz/objets")
CLARTE = 1.0
def jour(sc, W, H, tour, cy, h, haut=5, ss=3):
    """Lumière du jour douce, fond gris uni, ombres de contact ; aucun liseré."""
    V = np.array(sc.v); U = np.array(sc.uv); N = np.array(sc.n); N = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-9); M = rot(0, tour, 0); V, N = V @ M.T, N @ M.T; ht = math.radians(haut); av = np.array([0, -math.sin(ht), math.cos(ht)]); dist = 230; o = np.array((0, cy, 0.)) - av * dist; dr = np.array([-1.0, 0, 0]); up = np.cross(av, dr); up = up if up[1] > 0 else -up
    q = V - o; vu = np.stack([q @ dr, q @ up, q @ av], -1); W2, H2 = W * ss, H * ss; foc = H2 / 2 / (h / 2 / dist); g = lambda x, y, z: norm(dr * x + up * y - av * z); cle, app = g(-.55, .75, .70), g(.85, .30, .50); lum = CLARTE * (.52 + .50 * np.clip(N @ cle, 0, None) + .20 * np.clip(N @ app, 0, None))
    prof = vu[..., 2].mean(1); DR = sc.dr; ordre = np.array(sorted(range(len(DR)), key=lambda i: (DR[i] == 2, -prof[i] if DR[i] == 2 else 0))); P = lambda a: a.ctypes.data_as(ctypes.c_void_p); dat = np.concatenate([vu, U, lum[..., None]], -1)[ordre].astype(np.float32); T0 = np.array(sc.t, np.int32)[ordre]; D = np.array(DR, np.int32)[ordre]; ims = [np.ascontiguousarray(i) for i in sc.im]; ptr = (ctypes.c_void_p * len(ims))(*[i.ctypes.data for i in ims]); tw = np.array([i.shape[1] for i in ims], np.int32); th = np.array([i.shape[0] for i in ims], np.int32)
    y, x = np.mgrid[0:H2, 0:W2].astype(np.float32); y /= H2; x /= W2; k = np.exp(-(((x - .5) / .62) ** 2 + ((y - .42) / .6) ** 2))[..., None]; fo = np.array([.185, .192, .205]) * (1 - k) + np.array([.285, .295, .31]) * k; rgb = np.ascontiguousarray(fo.astype(np.float32)); zb = np.zeros((H2, W2), np.float32); co = np.ones((len(ordre), 4), np.float32)
    R_.dessiner(len(ordre), P(dat), P(co), P(T0), ptr, P(tw), P(th), P(D), ctypes.c_float(.1), W2, H2, ctypes.c_float(foc), 0, ctypes.c_float(1.0), P(rgb), P(zb), None); al = (zb > 0).astype(np.float32); zz = np.where(zb > 0, 1 / np.maximum(zb, 1e-6), 0); oc_ = np.zeros_like(al)
    for s, k_ in ((2.0 * ss, .5), (6 * ss, .5), (16 * ss, .4)): m = gf(al, s) + 1e-4; oc_ += k_ * np.clip((zz - gf(zz * al, s) / m) / 1.6, 0, 1)
    rgb = rgb * (1 - np.clip(oc_, 0, .55) * al)[..., None]; return Image.fromarray((np.clip(rgb.reshape(H, ss, W, ss, 3).mean((1, 3)), 0, 1) * 255 + .5).astype(np.uint8))
L_ = [("sentinelle", "Casque de fantassin, housse camouflée", "chèche vert, jugulaire à deux brins", "BallisticHelmet_Woodland"), ("belier", "Casque d'assaut mat, à rails", "cagoule noire, mousses et mentonnière", "Mich2001Helmet"), ("ours", "Casque d'acier olive, visière relevée", "cagoule verte, bord caoutchouc", "GorkaHelmet")]
def main(sortie):
    W, H, R0, TT = 500, 520, 300, 84; im = Image.new("RGB", (R0 + 4 * W, TT + 3 * (H + 56)), (24, 26, 30)); d = ImageDraw.Draw(im); d.text((28, 20), "Casques portés, façon DayZ", font=police(38), fill=(240, 240, 238)); w = d.textlength("Casques portés, façon DayZ", font=police(38)); d.text((28 + w + 22, 34), "à gauche, en petit : la vraie pièce de DayZ, pour comparer", font=police(22, False), fill=(160, 166, 176))
    for i, (n, nom, sous, ref) in enumerate(L_):
        y = TT + i * (H + 56); sc = buste(n); d.text((28, y + 10), nom, font=police(26), fill=(240, 240, 238)); x = 28 + d.textlength(nom, font=police(26)) + 18; d.text((x, y + 16), sous, font=police(19, False), fill=(168, 174, 184)); y += 50; im.paste((60, 63, 69), (0, y, R0, y + H)); r = Image.open(REF / f"{ref}.png").convert("RGBA"); r.thumbnail((R0 - 40, 280), Image.LANCZOS); im.paste(r, ((R0 - r.width) // 2, y + (H - r.height) // 2 - 10), r); d.text((R0 // 2, y + H - 34), "DayZ", font=police(19), fill=(178, 184, 192), anchor="mm")
        for k, (a, t) in enumerate(((0, "face"), (90, "profil"), (35, "trois quarts"), (208, "dos"))): im.paste(jour(sc, W - 4, H, a, 27.2, 18.5), (R0 + k * W + 4, y)); d.text((R0 + k * W + 20, y + H - 34), t, font=police(18, False), fill=(178, 184, 192), anchor="lm")
    im.save(sortie, quality=91, optimize=True); print(sortie, im.size, os.path.getsize(sortie) // 1024, "Ko")
if __name__ == "__main__": main(sys.argv[1])
