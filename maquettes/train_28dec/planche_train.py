"""Peintures du train (28/12, retour du propriétaire : « texture du train fait trop vieille ») : aujourd'hui et deux propositions. Mêmes formes, mêmes faces : seules les
images changent (coulures, rouille et jaunissement retirés, couleurs neuves). Rendu calculé par le moteur du train, pas une capture du jeu. Rien n'est installé.

    python maquettes/train_28dec/planche_train.py"""
import colorsys  # noqa: F401
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "modules/monde/outils/train"))
from epave import lire  # noqa: E402
from rendu import Rendu  # noqa: E402

A = R / "modules/monde/src/client/resources/assets/heralisz_utils"
hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255  # noqa: E731
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))  # noqa: E731


def repeindre(im, creme, rouge, filet, bois=None):
    """Chaque peinture d'origine reprend une couleur unie ; il reste les creux, les rivets et l'ombre, plus les coulures."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32) / 255; c, al = a[..., :3], a[..., 3:]; mx, mn = c.max(-1), c.min(-1); s = (mx - mn) / np.maximum(mx, 1e-3); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, ((g - b) / np.maximum(mx - mn, 1e-3)) % 6, np.where(mx == g, 2 + (b - r) / np.maximum(mx - mn, 1e-3), 4 + (r - g) / np.maximum(mx - mn, 1e-3))) * 60
    L = c @ np.array([.2126, .7152, .0722], np.float32); o = c.copy()
    def poser(m, coul, ref, garde):
        m = nd.gaussian_filter(m.astype(np.float32), 0.8)[..., None]; p = m[..., 0] + 1e-3; doux = nd.gaussian_filter(L * p, 9) / nd.gaussian_filter(p, 9); fin = np.clip(L / np.maximum(doux, 1e-3), .75, 1.18); creux = np.clip(doux / ref, 0, 1.0) ** .75
        return o * (1 - m) + (coul * (creux * (1 + garde * (fin - 1)))[..., None]) * m
    o = poser((h > 28) & (h < 62) & (s > .10) & (s < .55) & (L > .20), hexa(creme), .62, .45); o = poser(((h > 338) | (h < 9)) & (s > .60) & (L > .03), hexa(rouge), .105, .45); o = poser((h > 32) & (h < 55) & (s >= .55) & (mx > .55), hexa(filet), .50, .5)
    if im.size == (2048, 1536):                                      # voiture : tapis gardé ; bas de caisse (boue) en gris foncé, uni
        o[155:280, 735:1157] = c[155:280, 735:1157]
        for y0, y1, x0, x1 in ((396, 440, 0, 735), (736, 780, 1157, 1592)):
            k = S(0, 10, np.arange(y1 - y0))[:, None, None]; o[y0:y1, x0:x1] = o[y0:y1, x0:x1] * (1 - k) + hexa("#2a2c2f") * (.85 + .3 * L[y0:y1, x0:x1, None]) * k
    return Image.fromarray((np.clip(np.concatenate([o, al], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


def rendre(change, oeil, vise, W, H, champ, dedans=False):
    r = Rendu(W, H, oeil, vise, champ, fond=(.60, .70, .80), sur=2); ims = {}
    sol = np.zeros(4, lire(A / "train/fond.bin")[0][5].dtype); sol["p"] = [(-60, -.05, 60), (60, -.05, 60), (60, -.05, -60), (-60, -.05, -60)]; sol["uv"] = 0; sol["c"] = 255; sol["n"] = (0, 127, 0); r.dessiner(sol, Image.new("RGBA", (4, 4), (112, 112, 106, 255)), lumiere=(0, 15), cull=False)
    for f, dx in (("voiture_a", 0.0), ("bogie_voiture", -7.4), ("bogie_voiture", 7.4)):
        M = np.eye(4); M[0, 3] = dx
        G = lire(A / ("train/%s.bin" % f))
        for mode in (0, 1):
            for nom, tex, nat, gl, porte, v in G:
                verre = nat in (1, 4) or "vitre" in nom
                if verre != bool(mode): continue
                k = tex.rsplit("/", 1)[1]
                if k not in ims: i = Image.open(A / "textures/train" / k); ims[k] = change(i) if change and k != "fond.png" else i.convert("RGBA")
                r.dessiner(v.reshape(-1), ims[k], M, lumiere=(12, 4) if dedans else (0, 15), mode=mode)
    im = r.image(); return im if isinstance(im, Image.Image) else Image.fromarray(im)


F = R / "modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf"; f = lambda s: ImageFont.truetype(str(F), s)  # noqa: E731
P = [("Aujourd'hui", None), ("A : remis à neuf (mêmes couleurs)", lambda i: repeindre(i, "#ece9df", "#b3202a", "#e2b13c")), ("B : moderne (blanc, gris foncé, filet orange)", lambda i: repeindre(i, "#e6e9ea", "#343b43", "#e8662a"))]
W, H = 780, 450; o = Image.new("RGB", (3 * (W + 14) + 26, 100 + 2 * (H + 12) + 40), (17, 19, 23)); D = ImageDraw.Draw(o)
D.text((20, 14), "Peinture du train : aujourd'hui et deux propositions", font=f(34), fill=(240, 240, 240)); D.text((20, 58), "Rendu calculé avec le vrai modèle (pas une capture). Mêmes formes et même nombre de faces : aucun effet sur les images par seconde.", font=f(19), fill=(170, 175, 185))
for i, (n, c) in enumerate(P):
    x = 20 + i * (W + 14); o.paste(rendre(c, (-13, 3.4, 11), (-2.0, 2.0, 0), W, H, 50), (x, 95)); o.paste(rendre(c, (-6.5, 2.95, .1), (6, 2.35, 0), W, H, 68, True), (x, 107 + H)); D.text((x + 4, 112 + 2 * H), n, font=f(24), fill=(245, 200, 90)); print(n, flush=True)
o.save(R / "maquettes/train_28dec/train.jpg", quality=90)
