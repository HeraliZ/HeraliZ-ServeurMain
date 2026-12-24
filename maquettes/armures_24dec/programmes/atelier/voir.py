"""Vues des tenues portées, dessinées comme le jeu (mêmes facettes, mêmes textures, mêmes lumières d'entité), avant (dépôt) ou après (maquette)."""
import ctypes, json, math, os, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from coupe import PARTIES, PIVOT, rot
S = Path("TRAVAIL"); DEPOT = Path("DEPOT")
AVANT = Path("TRAVAIL/armures/avant_repo/modules/equipement/src/client/resources/assets/heraliz_armory"); APRES = DEPOT / "maquettes/armures_24dec/assets/heraliz_armory"
R_ = ctypes.CDLL(str(S / "modeles/moteur/rast.so")); ICI = Path(__file__).resolve().parent
L0 = np.array([.2, 1, -.7]) / np.linalg.norm([.2, 1, -.7]); L1 = np.array([-.2, 1, .7]) / np.linalg.norm([-.2, 1, .7])
PIECES = ("legs", "knees", "feet", "chest", "hands", "vest", "face", "head", "suit")
def police(t, gras=True): return ImageFont.truetype(str(DEPOT / f"modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_{'bold' if gras else 'medium'}.ttf"), t)

_ims = {}
def image(p):
    if p not in _ims: _ims[p] = np.asarray(Image.open(p).convert("RGBA"), np.uint8).copy()
    return _ims[p]
def euler(r): return rot(*r)                                       # x puis y puis z, comme ModelPart (rotationZYX)

def pave_mc(a, s, u, v, tw, th, faces=None):
    """Facettes d'un pavé de Minecraft (mêmes coins et mêmes images que ModelPart.Cube)."""
    x0, y0, z0 = a; x1, y1, z1 = np.array(a, float) + s; x, y, z = s
    c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    j, k, l, m, n, o = u, u + z, u + z + x, u + z + x + x, u + z + x + z, u + z + x + z + x; p, q, r = v, v + z, v + z + y
    D = {"DOWN": ((5, 4, 0, 1), k, p, l, q), "UP": ((2, 3, 7, 6), l, q, m, p), "WEST": ((0, 4, 7, 3), j, q, k, r), "NORTH": ((1, 0, 3, 2), k, q, l, r), "EAST": ((5, 1, 2, 6), l, q, n, r), "SOUTH": ((4, 5, 6, 7), n, q, o, r)}
    N = {"DOWN": (0, -1, 0), "UP": (0, 1, 0), "WEST": (-1, 0, 0), "NORTH": (0, 0, -1), "EAST": (1, 0, 0), "SOUTH": (0, 0, 1)}
    for f, (i, a0, b0, a1, b1) in D.items():
        if faces is None or f in faces: yield np.array([c[t] for t in i], float), np.array([(a1, b0), (a0, b0), (a0, b1), (a1, b1)], float) / (tw, th), np.repeat(np.array([N[f]], float), 4, 0)

class Scene:
    def __init__(s): s.v, s.uv, s.n, s.t, s.im, s.dr = [], [], [], [], [], []
    def tex(s, im):
        for i, a in enumerate(s.im):
            if a is im: return i
        s.im.append(im); return len(s.im) - 1
    def add(s, v, uv, n, im, dr=1): s.v.append(v); s.uv.append(uv); s.n.append(n); s.t.append(s.tex(im)); s.dr.append(dr)

def pose(nom="debout"):
    """part -> (pivot, rotation x y z en degrés), comme HumanoidModel."""
    p = {k: (np.array(v, float), (0, 0, 0)) for k, v in PIVOT.items()}
    if nom == "debout": p["right_arm"] = (p["right_arm"][0], (-3, 0, 5.5)); p["left_arm"] = (p["left_arm"][0], (3, 0, -5.5)); p["right_leg"] = (p["right_leg"][0], (3, 0, 0)); p["left_leg"] = (p["left_leg"][0], (-3, 0, 0))
    if nom == "marche": p["right_arm"] = (p["right_arm"][0], (32, 0, 3)); p["left_arm"] = (p["left_arm"][0], (-32, 0, -3)); p["right_leg"] = (p["right_leg"][0], (-34, 0, 0)); p["left_leg"] = (p["left_leg"][0], (34, 0, 0))
    if nom == "accroupi":
        p["body"] = (np.array((0, 3.2, 0.)), (28.6, 0, 0)); p["head"] = (np.array((0, 4.2, 0.)), (0, 0, 0))
        for k, x in (("right_arm", -5), ("left_arm", 5)): p[k] = (np.array((x, 5.2, 0.)), (23, 0, 0))
        for k, x in (("right_leg", -1.9), ("left_leg", 1.9)): p[k] = (np.array((x, 12.2, 4.)), (0, 0, 0))
    if nom == "course": p["right_arm"] = (p["right_arm"][0], (57, 0, 3)); p["left_arm"] = (p["left_arm"][0], (-57, 0, -3)); p["right_leg"] = (p["right_leg"][0], (-57, 0, 0)); p["left_leg"] = (p["left_leg"][0], (57, 0, 0))
    if nom == "rampe": p["right_arm"] = (p["right_arm"][0], (-165, 0, 12)); p["left_arm"] = (p["left_arm"][0], (-140, 0, -14)); p["right_leg"] = (p["right_leg"][0], (17, 0, 0)); p["left_leg"] = (p["left_leg"][0], (-17, 0, 0)); p["head"] = (p["head"][0], (-60, 0, 0))
    if nom == "tire": p["right_arm"] = (p["right_arm"][0], (-90, -6, 0)); p["left_arm"] = (p["left_arm"][0], (-90, 34, 0))
    if nom == "assis":
        for k, y, z in (("right_leg", 18, 4.5), ("left_leg", -18, -4.5)): p[k] = (p[k][0], (-81, y, z))
        for k in ("right_arm", "left_arm"): p[k] = (p[k][0], (-36, 0, 0))
    return p

PEAU = ICI / "peau.png"
def corps(sc, ps, im=None, seul=None):
    im = image(PEAU) if im is None else im
    for part, a, s, u, v in (("head", (-4, -8, -4), (8, 8, 8), 0, 0), ("body", (-4, 0, -2), (8, 12, 4), 16, 16), ("right_arm", (-3, -2, -2), (4, 12, 4), 40, 16), ("left_arm", (-1, -2, -2), (4, 12, 4), 32, 48), ("right_leg", (-2, 0, -2), (4, 12, 4), 0, 16), ("left_leg", (-2, 0, -2), (4, 12, 4), 16, 48)):
        if seul and part != seul: continue
        for q, uv, n in pave_mc(a, s, u, v, 64, 64): poser(sc, ps, part, q, uv, n, im)
def poser(sc, ps, part, q, uv, n, im, dr=1):
    pv, r = ps[part]; M = euler(r); q = q @ M.T + pv; n = n @ M.T; sc.add(q * (-1, -1, 1) + (0, 24, 0), uv, n * (-1, -1, 1), im, dr)

EXCLURE = None                                                     # éléments d'aujourd'hui à ne pas dessiner (ancien col sous un casque neuf)
def piece(sc, ps, racine, tenue, nom, loin=False, nvg=0.0, lueur=False):
    f = racine / "armor" / tenue / f"{nom}.json"
    if not f.exists(): return 0
    d = json.loads(f.read_text()); im = image(racine / d["texture"].split(":")[1]); tw, th = d["texture_size"]; k = 0; gr = d.get("groups", {})
    def groupe(q, n, g):
        if g not in gr: return q, n
        M = euler(np.array(gr[g]["up"], float) * (1 - nvg)); pv = np.array(gr[g]["pivot"], float); return (q - pv) @ M.T + pv, n @ M.T
    for part, cs in d.get("parts", {}).items():
        for c in cs:
            if loin and c.get("detail"): continue
            for q, uv, n in pave_mc(c["from"], c["size"], *[int(x) for x in c["uv"]], tw, th, c["faces"]):
                if "rotation" in c: M = euler(c["rotation"]); o = np.array(c["origin"], float); q = (q - o) @ M.T + o; n = n @ M.T
                q, n = groupe(q, n, c.get("group")); poser(sc, ps, part, q, uv, n, im, 2 if d.get("translucent") else 1); k += 1
    for part, fs in d.get("faces", {}).items():
        for c in fs:
            if loin and c.get("detail"): continue
            if c.get("glow") and not lueur or (EXCLURE and re.search(EXCLURE, c.get("name", ""))): continue
            q = np.array(c["v"], float).reshape(4, 3); u = np.array(c["uv"], float)
            uv = (u.reshape(4, 2) if len(u) == 8 else np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])])) / (tw, th)
            if "n" in c: n = np.array(c["n"], float).reshape(4, 3)
            else: m = -np.cross(q[1] - q[0], q[3] - q[0]) - np.cross(q[3] - q[2], q[1] - q[2]); n = np.repeat((m / (np.linalg.norm(m) + 1e-9))[None], 4, 0)
            q, n = groupe(q, n, c.get("group")); poser(sc, ps, part, q, uv, n, im, 2 if d.get("translucent") else 1); k += 1
    return k

def dessiner(scs, W, H, tour=35, haut=10, dist=62.0, fov=None, cible=(0, 16.4, 0), fond=None, ss=3, ortho=None, places=None, seuil=.1, lum=None, tri=True):
    """scs : une scène ou une liste (avec places [(x, y, z, tour)] en px). Rend une image PIL. tour : 0 de face, 180 de dos."""
    if isinstance(scs, Scene): scs = [scs]
    places = places or [(0, 0, 0, 0)] * len(scs); V, U, N, T, IM, DR = [], [], [], [], [], []
    for sc, (x, y, z, a) in zip(scs, places):
        M = rot(0, a, 0); v = np.array(sc.v) @ M.T + (x, y, z); V.append(v); U.append(np.array(sc.uv)); N.append(np.array(sc.n) @ M.T); t = [len(IM) + i for i in sc.t]; IM += sc.im; T += t; DR += sc.dr
    V, U, N = np.concatenate(V), np.concatenate(U), np.concatenate(N); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    l = np.minimum(1, .4 + .6 * (np.clip(N @ L0, 0, None) + np.clip(N @ L1, 0, None))) if lum is None else np.full(N.shape[:2], lum)
    a, h = math.radians(tour), math.radians(haut); av = np.array([math.sin(a) * math.cos(h), -math.sin(h), math.cos(a) * math.cos(h)]); C = np.array(cible, float); o = C - av * dist
    dr = np.cross((0, 1, 0), av) * -1; dr = np.array([-math.cos(a), 0, math.sin(a)]); up = np.cross(av, dr) ; up = up if up[1] > 0 else -up
    q = V - o; vu = np.stack([q @ dr, q @ up, q @ av], -1); W2, H2 = W * ss, H * ss
    if ortho: foc = H2 / ortho
    else: foc = H2 / 2 / math.tan(math.radians(fov or 40) / 2)
    ordre = np.argsort([1 if d == 2 else 0 for d in DR], kind="stable")
    if any(d == 2 for d in DR): prof = vu[..., 2].mean(1); ordre = np.array(sorted(range(len(DR)), key=lambda i: (DR[i] == 2, -prof[i] if DR[i] == 2 else 0)))
    dat = np.concatenate([vu, U, l[..., None]], -1)[ordre].astype(np.float32); n = len(dat); coul = np.ones((n, 4), np.float32); T = np.array(T, np.int32)[ordre]; D = np.array(DR, np.int32)[ordre]
    ptr = (ctypes.c_void_p * len(IM))(*[i.ctypes.data for i in IM]); tw = np.array([i.shape[1] for i in IM], np.int32); th = np.array([i.shape[0] for i in IM], np.int32)
    if fond is None: rgb = np.full((H2, W2, 3), -1, np.float32)
    else: rgb = (np.asarray(fond.resize((W2, H2), Image.BICUBIC).convert("RGB"), np.float32) / 255).copy()
    zb = np.full((H2, W2), -1e9 if ortho else 0, np.float32); P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    R_.dessiner(n, P(dat), P(coul), P(T), ptr, P(tw), P(th), P(D), ctypes.c_float(seuil), W2, H2, ctypes.c_float(foc), int(bool(ortho)), ctypes.c_float(1.0), P(rgb), P(zb), None)
    if fond is None:
        al = (rgb[..., 0] >= 0).astype(np.float32); rgb = np.clip(rgb, 0, 1); q = np.dstack([rgb * al[..., None], al]).reshape(H, ss, W, ss, 4).mean((1, 3)); q[..., :3] /= np.maximum(q[..., 3:], 1e-6)
        return Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    return Image.fromarray((np.clip(rgb.reshape(H, ss, W, ss, 3).mean((1, 3)), 0, 1) * 255 + .5).astype(np.uint8), "RGB")

def tenue(racine, nom, ps="debout", sauf=(), loin=False, seul=None, nvg=0.0, sans_corps=False, plus=(), lueur=False):
    """Joueur habillé ; plus : [(tenue, pièce)] prises ailleurs."""
    ps = pose(ps) if isinstance(ps, str) else ps; sc = Scene(); n = 0
    if not sans_corps: corps(sc, ps)
    for p in PIECES:
        if p in sauf or (seul and p not in seul): continue
        n += piece(sc, ps, racine, nom, p, loin, nvg, lueur)
    for r, t, p in plus: n += piece(sc, ps, r, t, p, loin, nvg, lueur)
    sc.faces = n; return sc

def fond(W, H, sol=.80):
    """Fond simple et clair : ciel, brume, herbe."""
    y = np.linspace(0, 1, H)[:, None]; h = np.array([.55, .70, .93]); b = np.array([.86, .91, .96]); c = np.where(y < sol, h + (b - h) * (y / sol) ** 1.4, np.array([.47, .58, .30]) + (np.array([.36, .47, .22]) - np.array([.47, .58, .30])) * ((y - sol) / (1 - sol)))
    im = np.repeat(c[:, None], W, 1); r = np.random.default_rng(3); g = r.normal(0, 1, (H // 3 + 1, W // 5 + 1)); g = np.asarray(Image.fromarray(((g * 20) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float) / 255 - .5
    im = im + (y >= sol)[..., None] * g[..., None] * .35; return Image.fromarray((im.clip(0, 1) * 255).astype(np.uint8), "RGB")

def carte(sc, W, H, tour, haut=8, dist=76, fov=33, cible=(0, 17.4, 0), f=None, ombre=True, ss=3):
    """Joueur sur un fond, vitres comprises (le fond se voit à travers)."""
    im = (f or fond(W, H)).copy().convert("RGB")
    if ombre:
        d = ImageDraw.Draw(o := Image.new("L", (W, H), 0)); foc = H / 2 / math.tan(math.radians(fov) / 2); e = foc / dist; cx, cy = W / 2, H / 2 + (cible[1]) * e * math.cos(math.radians(haut)); d.ellipse((cx - 9.5 * e, cy - 2.6 * e, cx + 9.5 * e, cy + 2.6 * e), fill=120); im = Image.composite(Image.new("RGB", (W, H), (26, 34, 22)), im, o.filter(ImageFilter.GaussianBlur(e * .9)))
    return dessiner(sc, W, H, tour, haut, dist, fov, cible, fond=im, ss=ss)
