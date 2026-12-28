"""Moteur de la version 2 : volumes à six faces (droites ou effilées), peinture vectorielle (SVG, bords lissés) dessinée par Chromium, textures filtrées.

Chaque face est coupée en deux triangles, comme le fait la carte graphique : ce qui se voit ici est faisable dans le jeu. Mêmes os, même lumière et même
caméra que moteur.py. Ce sont des rendus de programme, pas des captures du jeu.
"""
import hashlib
import html
import os
import subprocess

from moteur import *
import moteur as m1

TRAVAIL = Path(os.environ.get("TRAVAIL", "/tmp/perso_28dec"))
CHROME = os.environ.get("CHROME", "google-chrome")


def chromium(page, png, w, h, transparent=True):
    """Une page HTML -> une image."""
    TRAVAIL.mkdir(parents=True, exist_ok=True)
    f = TRAVAIL / (Path(png).stem + ".html")
    f.write_text(page, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--allow-file-access-from-files",
                    *(["--default-background-color=00000000"] if transparent else []), f"--window-size={w},{h}", "--virtual-time-budget=4000", f"--screenshot={png}", f.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
    return png


# ------------------------------------------------------------------------------------------------ couleurs
def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)
    return np.array(c, float)


def hx(c):
    return "#%02x%02x%02x" % tuple(int(round(v)) for v in np.clip(rgb(c), 0, 255))


def mel(a, b, k):
    return hx(rgb(a) * (1 - k) + rgb(b) * k)


def som(c, k=.25):
    """Plus sombre, tiré vers le violet."""
    return hx(rgb(c) * (1 - k * np.array([.95, 1.05, .82])))


def cla(c, k=.2):
    """Plus clair, tiré vers le jaune."""
    q = rgb(c)
    return hx(q + (255 - q) * k * np.array([1.0, .95, .78]))


# ------------------------------------------------------------------------------------------------ petites briques SVG
_n = [0]


def uid(p="i"):
    _n[0] += 1
    return f"{p}{_n[0]}"


def grad(stops, x1=0, y1=0, x2=0, y2=1, unites=False, radial=None):
    """(définition, 'url(#...)') d'un dégradé ; stops : [(position, couleur[, opacité])]."""
    i = uid("g")
    s = "".join(f'<stop offset="{p[0]}" stop-color="{p[1]}"' + (f' stop-opacity="{p[2]}"' if len(p) > 2 else "") + "/>" for p in stops)
    u = ' gradientUnits="userSpaceOnUse"' if unites else ""
    if radial:
        cx, cy, r = radial
        return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"{u}>{s}</radialGradient>', f"url(#{i})"
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{s}</linearGradient>', f"url(#{i})"


def flou_(contenu, k):
    i = uid("f")
    return f'<filter id="{i}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{k}"/></filter><g filter="url(#{i})">{contenu}</g>'


def P(d, c, o=1, **k):
    return f'<path d="{d}" fill="{c}" fill-opacity="{o}"' + "".join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + "/>"


def L(d, c, e, o=1, **k):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{e}" stroke-opacity="{o}" stroke-linecap="round" stroke-linejoin="round"' + "".join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + "/>"


def R(x, y, w, h, c, o=1, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" fill-opacity="{o}"/>'


def EL(x, y, rx, ry, c, o=1, a=0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" fill-opacity="{o}" transform="rotate({a} {x} {y})"/>'


def coupe(d, contenu):
    i = uid("c")
    return f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">{contenu}</g>'


# ------------------------------------------------------------------------------------------------ régions et atlas
class Region:
    """Un rectangle peint : w x h unités, n points par unité, un dessin SVG (origine en haut à gauche)."""
    toutes = {}

    def __init__(self, w, h, n, svg):
        self.w, self.h, self.n, self.svg, self.img = w, h, n, svg, None
        self.pw, self.ph = max(1, int(round(w * n))), max(1, int(round(h * n)))


def peindre(regions):
    """Dessine toutes les régions d'un coup (une seule page) et leur donne leur image."""
    regions = [r for r in {id(r): r for r in regions}.values() if r.img is None]
    if not regions:
        return
    x = y = l = 0
    W, pos = 2048, []
    for r in sorted(regions, key=lambda r: -r.ph):
        if x + r.pw + 4 > W:
            x, y, l = 0, y + l, 0
        pos.append((r, x + 2, y + 2))
        x, l = x + r.pw + 4, max(l, r.ph + 4)
    H = y + l
    s = "".join(f'<svg x="{a}" y="{b}" width="{r.pw}" height="{r.ph}" viewBox="0 0 {r.w} {r.h}" preserveAspectRatio="none" overflow="hidden">{r.svg}</svg>' for r, a, b in pos)
    page = f'<!doctype html><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="display:block">{s}</svg>'
    import re
    norm = re.sub(r"\b([gfcu])\d+\b", r"\1", page)
    f = TRAVAIL / "peint" / (hashlib.sha1(norm.encode()).hexdigest()[:16] + ".png")
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        chromium(page, str(f), W, H)
    a = lire(f)
    for r, u, v in pos:
        r.img = a[v:v + r.ph, u:u + r.pw].copy()


def ranger(regions, W, H, essais=60):
    """Tient dans une texture W x H (2 points de marge autour de chaque morceau) ? Rend la texture, ou None."""
    regions = list({id(r): r for r in regions}.values())
    rg = np.random.default_rng(2)
    for e in range(essais):
        a, hz, ok = np.zeros((H, W, 4), np.float32), np.zeros(W, int), True
        for r in sorted(regions, key=lambda r: -(r.ph + .3 * r.pw) * (1 if e == 0 else rg.uniform(.7, 1.3))):
            w, h = r.pw + 4, r.ph + 4
            if w > W:
                return None
            ys = np.lib.stride_tricks.sliding_window_view(hz, w).max(1)
            x = int(np.argmin(ys))
            y = int(ys[x])
            if y + h > H:
                ok = False
                break
            hz[x:x + w] = y + h
            a[y + 2:y + 2 + r.ph, x + 2:x + 2 + r.pw] = r.img
        if ok:
            return a
    return None


# ------------------------------------------------------------------------------------------------ volumes
class Vol:
    """Volume à huit coins. haut / bas : ((x0, x1, z0, z1), y) ; tour : région qui fait le tour (droite, devant, gauche, dos) ; dessus, dessous, avant : régions à part."""

    def __init__(self, os_, haut, bas, tour=None, dims=None, dessus=None, dessous=None, avant=None, faces=TOUT, piv=(0, 0, 0), r=(0, 0, 0), nom="", lueur=False, coins=None):
        self.os, self.faces, self.piv, self.r, self.nom, self.lueur = os_, faces, np.array(piv, float), r, nom, lueur
        (ax0, ax1, az0, az1), ay = haut
        (bx0, bx1, bz0, bz1), by = bas
        self.c = {"hdg": (ax0, ay, az0), "hda": (ax0, ay, az1), "hgg": (ax1, ay, az0), "hga": (ax1, ay, az1),
                  "bdg": (bx0, by, bz0), "bda": (bx0, by, bz1), "bgg": (bx1, by, bz0), "bga": (bx1, by, bz1)}     # h/b haut ou bas, d/g droite ou gauche, g/a devant ou dos
        for k, v in (coins or {}).items():
            self.c[k] = tuple(np.array(self.c[k], float) + v)
        w, d = dims or (abs(ax1 - ax0), abs(az1 - az0))
        self.t = {}
        if tour is not None:
            q = 2 * (w + d)
            for f, u0, u1 in ((DROITE, 0, d), (AVANT, d, d + w), (GAUCHE, d + w, 2 * d + w), (ARRIERE, 2 * d + w, q)):
                self.t[f] = (tour, u0 / q, u1 / q)
        for f, g in ((AVANT, avant), (DESSUS, dessus), (DESSOUS, dessous)):
            if g is not None:
                self.t[f] = (g, 0, 1)

    def nb(self):
        return sum(1 for f in (1, 2, 4, 8, 16, 32) if self.faces & f and f in self.t)

    def regions(self):
        return [t[0] for f, t in self.t.items() if self.faces & f]

    def quads(self):
        c = self.c
        q = {DESSUS: ("hda", "hga", "hdg", "hgg"), DESSOUS: ("bdg", "bgg", "bda", "bga"), DROITE: ("hda", "hdg", "bda", "bdg"), AVANT: ("hdg", "hgg", "bdg", "bgg"),
             GAUCHE: ("hgg", "hga", "bgg", "bga"), ARRIERE: ("hga", "hda", "bga", "bda")}
        for f, k in q.items():
            if self.faces & f and f in self.t:
                yield [c[i] for i in k], self.t[f]


def faces2(vols):
    return sum(v.nb() for v in vols)


def peindre_tout(vols):
    peindre([r for v in vols for r in v.regions()])


JOUR2 = dict(amb=(.655, .60, .575), cle=(.45, .45, .43), sens=(.16, -.50, -.85), contre=(.17, .13, .115), sens2=(-.90, -.20, .40), haut=.08)


def rendre2(vols, W, H, yaw=0., pitch=6., cadre=36., centre=(0, 8, 0), pose=None, lum=JOUR2, ss=3, loin=95., buste=None, racine=None, net=False):
    """Comme moteur.rendre, pour des volumes : deux triangles par face, texture filtrée (net=True : au plus proche)."""
    peindre_tout(vols)
    pose = pose or {}
    w, h = W * ss, H * ss
    prof = np.full((h, w), 1e9, np.float32)
    col = np.zeros((h, w, 3), np.float32)
    alp = np.zeros((h, w), np.float32)
    cam = rot(np.radians(pitch), 0, 0) @ rot(0, np.radians(yaw), 0)
    f = h / cadre * loin
    c0 = np.asarray(centre, float)
    Rb = rot(*buste) if buste else np.eye(3)
    hanche = np.array([0, 12., 0])
    Lk, L2 = np.array(lum["sens"]), np.array(lum["sens2"])
    Lk, L2 = Lk / np.linalg.norm(Lk), L2 / np.linalg.norm(L2)
    lot = []
    for v in vols:
        p = tuple(pose.get(v.os, (0, 0, 0))) + (0, 0, 0)
        Ro, po, Rl = rot(*p[:3]), np.array(PIVOTS[v.os], float) + p[3:6], rot(*v.r)
        haut = v.os in ("head", "body", "right_arm", "left_arm")
        for q, (reg, u0, u1) in v.quads():
            a = (np.array(q, float) - v.piv) @ Rl.T + v.piv
            a = a @ Ro.T + po
            if haut:
                a = (a - hanche) @ Rb.T + hanche
            a = (a - c0) @ cam.T + (0, 0, loin)
            lot.append((a, reg, u0, u1, v.lueur))
    for a, reg, u0, u1, lueur in lot:
        n = np.cross(a[2] - a[0], a[1] - a[0]) + np.cross(a[2] - a[1], a[3] - a[1])
        ln = np.linalg.norm(n)
        if ln < 1e-9:
            continue
        n = n / ln
        dos = n @ a.mean(0) >= 0
        if dos:
            n = -n
        I0 = np.array(lum["amb"]) + max(0, n @ Lk) * np.array(lum["cle"]) + max(0, n @ L2) * np.array(lum["contre"]) + lum["haut"] * max(0, -n[1])
        I0 = I0 * .5 if dos else I0
        if lueur:
            I0 = np.ones(3)
        uv = np.array([(u0, 0), (u1, 0), (u0, 1), (u1, 1)])
        im = reg.img
        th, tw = im.shape[:2]
        for tri in ((0, 1, 2), (1, 3, 2)):
            M = a[list(tri)].T
            if abs(np.linalg.det(M)) < 1e-7:
                continue
            sx, sy = w / 2 + f * M[0] / M[2], h / 2 + f * M[1] / M[2]
            x0, x1 = max(0, int(sx.min())), min(w, int(np.ceil(sx.max())) + 1)
            y0, y1 = max(0, int(sy.min())), min(h, int(np.ceil(sy.max())) + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            I = np.linalg.inv(M)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            dx, dy = (xx + .5 - w / 2) / f, (yy + .5 - h / 2) / f
            b = [I[i, 0] * dx + I[i, 1] * dy + I[i, 2] for i in range(3)]
            s = b[0] + b[1] + b[2]
            with np.errstate(divide="ignore", invalid="ignore"):
                z = 1 / s
            e = -1e-4 * np.abs(s)
            ok = (b[0] >= e) & (b[1] >= e) & (b[2] >= e) & (s > 0) & (z < prof[y0:y1, x0:x1])
            if not ok.any():
                continue
            zz = z[ok]
            t = uv[list(tri)]
            u = sum(b[i][ok] * t[i, 0] for i in range(3)) * zz
            v = sum(b[i][ok] * t[i, 1] for i in range(3)) * zz
            lo, hi = sorted((u0 * tw, u1 * tw))
            if net:
                tx = im[np.clip((v * th).astype(int), 0, th - 1), np.clip((u * tw).astype(int), int(lo + .01), max(int(lo + .01), int(np.ceil(hi - .01)) - 1))]
            else:
                U, V = np.clip(u * tw, lo + .5, max(lo + .5, hi - .5)) - .5, np.clip(v * th, .5, th - .5) - .5
                iu, iv = np.floor(U).astype(int), np.floor(V).astype(int)
                fu, fv = (U - iu)[:, None], (V - iv)[:, None]
                ju, jv = np.minimum(iu + 1, tw - 1), np.minimum(iv + 1, th - 1)
                tx = (im[iv, iu] * (1 - fu) + im[iv, ju] * fu) * (1 - fv) + (im[jv, iu] * (1 - fu) + im[jv, ju] * fu) * fv
            vis = tx[:, 3] > .5
            ii = np.nonzero(ok)
            ii = (ii[0][vis] + y0, ii[1][vis] + x0)
            col[ii] = tx[vis, :3] * I0
            prof[ii] = zz[vis]
            alp[ii] = 1
    a = alp.reshape(H, ss, W, ss).sum((1, 3))
    m = (col * alp[..., None]).reshape(H, ss, W, ss, 3).sum((1, 3)) / np.maximum(a, 1)[..., None]
    return Image.fromarray((np.clip(np.dstack([m, a / (ss * ss)]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------------------------------------ couleurs symboliques (générateur du jeu, voir symboles.py)
from symboles import Sym, V  # noqa: E402

_rgb0, _hx0 = rgb, hx


def rgb(c):
    if isinstance(c, Sym):
        return c
    if isinstance(c, str) and c.startswith("§"):
        return Sym.lire(c)
    return _rgb0(c)


def hx(c):
    q = rgb(c)
    return q.jeton() if isinstance(q, Sym) else _hx0(q)
