"""Vue à travers les quatre lunettes : une image par modèle (R : lumière du tube, V : noir du bord, B : défauts du verre, A : 1 - reflet de la bague)
et ses réglages. Même calcul que le petit programme de la carte graphique (vue_nocturne.fsh), pour juger la vue sur de vraies photos du jeu.
    python nvg_vue.py <assets/heraliz_armory>"""
import json, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from coupe import bruit
F = np.float32; W, H, C = 1024, 432, 8; ASPECT = W / H; LW = np.array([.299, .587, .114], F)
def L(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
X, Y = np.meshgrid((np.arange(W) + .5 - W / 2) / (H / 2), (np.arange(H) + .5 - H / 2) / (H / 2)); X, Y = X.astype(F), Y.astype(F)      # hauteur : -1 à 1, largeur : -2,37 à 2,37 (écran 21:9)
P = np.column_stack([X.ravel() * 10, Y.ravel() * 10, np.zeros(W * H)]).astype(F)
def B(f, o=1, r=.5, g=0, s=0): return bruit(P, f, o, r, g, s).reshape(H, W)
def tubes(cs, k=.02):
    """Distance signée (négative dedans) à la réunion de cercles (x, y, r), soudés en douceur."""
    d = np.full((H, W), 9., F)
    for x, y, r in cs: e = np.hypot(X - x, Y - y) - r; h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k / 4
    return d
def rayures(n, g, l=(.2, .7), e=.0025):
    r = np.random.default_rng(g); o = np.zeros((H, W), F)
    for _ in range(n):
        x, y, a, m, f = r.uniform(-1.2, 1.2), r.uniform(-.8, .8), r.uniform(0, math.pi), r.uniform(*l), r.uniform(.2, 1); u = (X - x) * math.cos(a) + (Y - y) * math.sin(a); v = -(X - x) * math.sin(a) + (Y - y) * math.cos(a) + .06 * u * u * r.uniform(-1, 1)
        o = np.maximum(o, f * (np.abs(u) < m / 2) * np.exp(-(v / (e * r.uniform(.7, 1.8))) ** 2))
    return o
def poussieres(n, g, t=(.003, .010)):
    r = np.random.default_rng(g); o = np.zeros((H, W), F)
    for _ in range(n): x, y, s = r.uniform(-1.8, 1.8), r.uniform(-1, 1), r.uniform(*t) * (1 + 2 * (r.random() > .93)); d = np.hypot(X - x, (Y - y) * r.uniform(.7, 1.4)); o = np.maximum(o, r.uniform(.3, 1) * (1 - L(d, s * .6, s * 1.5)))
    return o
def alveoles(p, e=.10):
    """Fibres en nid d'abeille de l'intensificateur."""
    a, b = X / p, Y / (p * .866); q = np.floor(b); u = np.mod(a + .5 * np.mod(q, 2), 1) - .5; v = np.mod(b, 1) - .5; return L(np.maximum(np.abs(u), np.abs(v) * 1.05), .5 - e, .5)
# teinte du phosphore ; part de l'image gardée par couleur ; grain (force, taille en points à 1080 de haut)
MODELES = {
    "nocturne_cheveche": dict(teinte=(.42, 1.0, .20), garde=(.40, .64, .28), grain=.42, pas=2.3),
    "nocturne_hulotte": dict(teinte=(.22, 1.0, .33), garde=(.30, .74, .36), grain=.28, pas=1.9),
    "nocturne_effraie": dict(teinte=(.32, 1.0, .74), garde=(.36, .70, .62), grain=.13, pas=1.35),
    "nocturne_grand_duc": dict(teinte=(.60, .84, 1.0), garde=(.66, .62, .45), voile=(.25, .335, .40), grain=0.0, pas=1.0)}      # blanchi dans le vrai jeu le 24/12 (la nuit bleue du jeu le rendait violet)
SCENE = np.array([.200, .228, .184], F)                            # couleur moyenne d'une nuit éclairée par l'effet Vision nocturne (clarté .22)
def voile(m):
    if "voile" in m: return np.array(m["voile"], F)
    """Lumière ajoutée au centre : la clarté obtenue reste celle du filtre d'avant (0,537 x image + 0,3217)."""
    c = np.array(m["teinte"], F); c = c / (c @ LW); s = SCENE / (SCENE @ LW) * .22; return c * float(.537 * .22 + .3217 - (s * np.array(m["garde"], F)) @ LW)
def fabriquer(nom):
    if nom == "nocturne_cheveche":                                 # un seul tube de récupération ; l'autre oeil voit la nuit
        d = tubes([(.0, .02, .90)]) + .010 * B(.35, 2, .5, 0, 3); r = np.hypot(X, Y - .02) / .90
        lum = (1 - L(d, .0, .02)) * (1 - .42 * L(r, .30, 1.0)) * (1 + .07 * B(.22, 2, .5, 0, 5)) * (1 - .06 * alveoles(.050)); noir = L(d, -.075, .035) * .70; noir = np.maximum(noir, L(d, .006, .024) * (1 - L(d, .20, .26)))
        ver = .40 * rayures(5, 4, (.15, .6)) + .65 * poussieres(60, 5, (.003, .010)); bague = np.exp(-((d - .028) / .010) ** 2) * (.55 + .45 * np.cos(np.arctan2(Y, X) + 2.2)) * .6; ver = ver * (d < 0)
    elif nom == "nocturne_hulotte":                                # deux tubes classiques qui se recouvrent
        d = tubes([(-.50, 0, .93), (.50, 0, .93)], .05); r = np.minimum(np.hypot(X + .5, Y), np.hypot(X - .5, Y)) / .93
        lum = (1 - L(d, .0, .02)) * (1 - .30 * L(r, .45, 1.0)) * (1 + .05 * B(.25, 2, .5, 0, 7)) * (1 - .05 * alveoles(.045)); noir = L(d, -.040, .012); ver = .55 * rayures(6, 8) + .7 * poussieres(55, 9); bague = np.exp(-((d - .030) / .008) ** 2) * (.5 + .5 * np.cos(np.arctan2(Y, X) + 2.0)) * .5; ver = ver * (d < 0)
    elif nom == "nocturne_effraie":                                # deux tubes modernes : plus larges, bord net, verre propre
        d = tubes([(-.62, 0, 1.06), (.62, 0, 1.06)], .10); r = np.minimum(np.hypot(X + .62, Y), np.hypot(X - .62, Y)) / 1.06
        lum = (1 - L(d, .0, .02)) * (1 - .17 * L(r, .60, 1.0)) * (1 + .02 * B(.25, 2, .5, 0, 7)); noir = L(d, -.018, .006); ver = .5 * poussieres(16, 12, (.003, .006)); bague = np.exp(-((d - .018) / .007) ** 2) * (.5 + .5 * np.cos(np.arctan2(Y, X) + 2.0)) * .6; ver = ver * (d < 0)
    else:                                                          # quatre tubes panoramiques : deux au centre, deux sur les côtés
        d = tubes([(-.52, 0, 1.12), (.52, 0, 1.12), (-1.12, .02, 1.06), (1.12, .02, 1.06)], .16); c = np.minimum(np.hypot(X + .52, Y), np.hypot(X - .52, Y)); s = np.hypot(np.abs(X) - 1.12, Y - .02)
        joint = np.exp(-((c - 1.12) / .022) ** 2) * (s < 1.02); lum = (1 - L(d, .0, .02)) * (1 - .10 * L(np.minimum(c / 1.12, s / 1.06), .72, 1.0)) * (1 - .10 * joint); noir = L(d, -.014, .006); ver = .35 * poussieres(8, 14, (.003, .005)) * (d < 0); bague = np.exp(-((d - .016) / .007) ** 2) * (.5 + .5 * np.cos(np.arctan2(Y, X) + 2.0)) * .6
    return np.clip(np.dstack([lum * .8, noir, ver, 1 - bague * .8]), 0, 1).astype(F)      # lumière sur 0,8 : la marge sert aux zones plus claires
def cases(im):
    """Où dessiner, en bandes de cases de 8 points : l'intérieur des tubes, le bord (mélangé), le noir plein (posé tel quel, presque gratuit).
    Presque rien n'est dessiné deux fois."""
    def bandes(g):
        R = []
        for y in range(g.shape[0]):
            x = 0
            while x < g.shape[1]:
                if g[y, x]:
                    a = x
                    while x < g.shape[1] and g[y, x]: x += 1
                    for q in R:
                        if q[0] == a and q[1] == x and q[3] == y: q[3] = y + 1; break
                    else: R.append([a, x, y, y + 1])
                else: x += 1
        return R
    f = lambda z, t: getattr(z.reshape(H // C, C, W // C, C), t)((1, 3)); plein = f((im[..., 1] > .994) & (im[..., 3] > .99), "all"); return bandes(f(im[..., 0] > .004, "any") & ~plein), bandes(f((im[..., 1] > .004) | (im[..., 3] < .985), "any") & ~plein), bandes(plein)
def cout(im, l=16 / 9):
    """Surface mélangée et surface noire, en parts d'un écran 16:9 (le filtre d'aujourd'hui mélange tout l'écran : 1,0)."""
    x0, x1 = (W - H * l) / 2 / C, (W + H * l) / 2 / C; s = lambda R: sum(max(0, min(q[1], x1) - max(q[0], x0)) * (q[3] - q[2]) for q in R) / ((x1 - x0) * H / C); a, b, n = cases(im); return s(a) + s(b), s(n)
_cache = {}
def image(nom):
    if nom not in _cache: q = (fabriquer(nom) * 255 + .5).astype(np.uint8); _cache[nom] = q.astype(F) / 255
    return _cache[nom]
def lire(im, u, v):
    u, v = u * W - .5, v * H - .5; u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int); a, b = (u - u0)[..., None], (v - v0)[..., None]; g = lambda y, x: im[y.clip(0, H - 1), x.clip(0, W - 1)]
    return (g(v0, u0) * (1 - a) + g(v0, u0 + 1) * a) * (1 - b) + (g(v0 + 1, u0) * (1 - a) + g(v0 + 1, u0 + 1) * a) * b
def vue(photo, nom, t=1, allume=1.0, eclat=0.0, ou=(.5, .5), pose=1.0):
    """photo : (h, w, 3) 0..1. Calcul identique au jeu."""
    m = MODELES[nom]; h, w = photo.shape[:2]; im = image(nom); x, y = np.meshgrid(((np.arange(w) + .5 - w / 2) / h / ASPECT + .5), (np.arange(h) + .5) / h + (1 - pose)); T = lire(im, x, y)
    tube, noir, ver, bag = T[..., 0] * 1.25, T[..., 1], T[..., 2], (1 - T[..., 3]) * 1.25; r = np.random.default_rng(t); p = max(1, m["pas"] * h / 1080); g = r.random((int(h / p) + 2, int(w / p) + 2)).astype(F)[(np.arange(h) / p).astype(int)][:, (np.arange(w) / p).astype(int)] - .5
    c = voile(m); e = eclat * np.exp(-(((x - ou[0]) * ASPECT) ** 2 + (y - ou[1]) ** 2) * 9); v = c * (tube * allume * (1 + m["grain"] * g) * (1 - .55 * ver))[..., None] + (e * (tube > .02))[..., None] * (c * 1.1 + .12)
    un = np.zeros((H, W), bool)
    for a, b, k, l in cases(im)[0]: un[k * C:l * C, a * C:b * C] = True
    ux, uy = (x * W).astype(int), (y * H).astype(int); z = un[uy.clip(0, H - 1), ux.clip(0, W - 1)] & (ux >= 0) & (ux < W) & (uy >= 0) & (uy < H)
    o = np.where(z[..., None], photo * np.array(m["garde"], F) * min(1.0, max(.25, allume)) + v, photo); o = o * (1 - noir)[..., None] + (bag * allume)[..., None] * c * 1.6; return np.where((y < 1)[..., None], np.clip(o, 0, 1), photo)
def nuit(p):
    """Photo de jour -> nuit avec l'effet Vision nocturne : décor clair, ciel noir bleuté."""
    a = np.asarray(Image.open(p).convert("RGB"), F) / 255; ciel = L(a[..., 2] - a[..., 0], .10, .26) * L(a.mean(-1), .48, .62); ciel = np.asarray(Image.fromarray(((ciel > .25) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)), F) / 255
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]; s = np.array([.030, .040, .085], F) + yy * np.array([.03, .04, .06], F); return a * .92 * (1 - ciel[..., None]) + s * ciel[..., None]
def ancienne(photo):
    """Filtre d'aujourd'hui."""
    h, w = photo.shape[:2]; o = np.asarray(Image.open("DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory/textures/misc/nvg_overlay.png").convert("RGBA"), F) / 255; o = o[(np.arange(h) * o.shape[0] // h)][:, (np.arange(w) * o.shape[1] // w)]; return photo * (1 - o[..., 3:]) + o[..., :3] * o[..., 3:]
if __name__ == "__main__":
    d = Path(sys.argv[1]); (d / "textures/misc").mkdir(parents=True, exist_ok=True); (d / "vue_nocturne").mkdir(parents=True, exist_ok=True)
    for n, m in MODELES.items():
        q = d / f"textures/misc/nvg_{n[9:]}.png"; Image.fromarray((image(n) * 255 + .5).astype(np.uint8), "RGBA").save(q, optimize=True); (d / f"textures/misc/nvg_{n[9:]}.png.mcmeta").write_text('{"texture": {"blur": true, "clamp": true}}\n'); a, b, k = cases(image(n)); r = lambda v: [round(float(x), 4) for x in v]; me, no = cout(image(n))
        (d / f"vue_nocturne/{n}.json").write_text(json.dumps(dict(image=f"heraliz_armory:textures/misc/nvg_{n[9:]}.png", taille=[W, H], case=C, voile=r(voile(m)), garde=r(m["garde"]), grain=m["grain"], pas=m["pas"], tube=a, bord=b, noir=k), separators=(",", ":")) + "\n"); print(n, q.stat().st_size // 1024, "Ko", len(a) + len(b) + len(k), "bandes ; surface mélangée", round(me, 2), "noir plein", round(no, 2), "(aujourd'hui : 1,00)")
