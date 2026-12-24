"""Terrain de la nouvelle île, étapes 1 et 2 : côte, chaînes, places des zones, puis érosion. Hauteurs en blocs au-dessus de la mer (0 = y 62)."""
import math
import os
import sys
import time
os.environ.setdefault("NUMBA_NUM_THREADS", "2")
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent)]
import bruit as B  # noqa: E402
import erosion as E  # noqa: E402
import plan as PL  # noqa: E402

CACHE = ICI / "cache"
GRAINE, MER, T0 = 7, 62, time.time()
f32 = np.float32


def dire(t): print("%6.1f s  %s" % (time.time() - T0, t), flush=True)
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # noqa: E704
def mix(a, b, t): return a + (b - a) * t  # noqa: E704


# côte dessinée : une grande baie au sud, un golfe à l'ouest, une presqu'île au sud-ouest, un bras de mer au nord
ILE = [(-1540, -700), (-1330, -930), (-1010, -900), (-880, -1040), (-600, -1010), (-420, -860), (-170, -900), (40, -1060), (330, -1020), (470, -880), (720, -900), (930, -1050),
       (1240, -960), (1500, -760), (1560, -520), (1740, -330), (1660, -60), (1500, 70), (1560, 330), (1730, 520), (1680, 800), (1460, 900), (1440, 1090), (1600, 1290), (1420, 1500),
       (1130, 1520), (960, 1680), (720, 1640), (640, 1440), (420, 1360), (300, 1150), (130, 1130), (30, 1290), (70, 1500), (-110, 1680), (-400, 1720), (-560, 1590), (-820, 1560),
       (-960, 1700), (-1230, 1690), (-1400, 1520), (-1330, 1300), (-1440, 1130), (-1650, 1020), (-1720, 780), (-1560, 600), (-1290, 540), (-1190, 400), (-1300, 250), (-1560, 210),
       (-1740, 40), (-1690, -230), (-1490, -360), (-1600, -520)]
NORD = [(-1230, -1420), (-1060, -1660), (-760, -1700), (-600, -1830), (-260, -1760), (-40, -1870), (260, -1840), (430, -1730), (720, -1800), (980, -1660), (1150, -1500), (1010, -1310),
        (760, -1330), (600, -1210), (330, -1270), (170, -1390), (-60, -1330), (-220, -1190), (-480, -1230), (-650, -1360), (-900, -1260), (-1090, -1290)]
ILOTS = [(-1810, -880, 60), (-1850, 1230, 80), (1830, 1080, 75), (330, 1660, 70), (210, 1480, 38), (-1530, -1290, 55), (-1790, -960, 32), (1880, 990, 30), (1420, -1560, 50)]
CRETES = [([(-1330, -640), (-1040, -690), (-790, -560), (-420, -590), (-210, -470), (90, -560), (330, -640)], 0.80, 230),
          ([(-420, -590), (-390, -330), (-450, -80), (-330, 130)], 0.58, 190),
          ([(90, -560), (380, -330), (470, -100)], 0.46, 170),
          ([(-1390, 860), (-1130, 930), (-960, 1060), (-900, 1260), (-1130, 1260)], 0.42, 175),
          ([(1080, -800), (1330, -430), (1400, -100)], 0.27, 230),
          ([(-880, -1540), (-560, -1600), (-120, -1650), (300, -1580), (700, -1550)], 0.50, 165),
          ([(1010, 1180), (1270, 1290)], 0.16, 190),
          # le cirque du barrage : deux crêtes qui se resserrent en gorge
          ([(150, -470), (165, -330), (215, -210), (300, -120), (372, -75), (380, 0)], 0.46, 62),
          ([(470, -470), (545, -350), (570, -220), (520, -125), (482, -85), (500, 10)], 0.46, 62)]
DESERT, MORTE = (1230, 40, 620, 760), (1080, 1240, 500, 400)
# largeur du fondu autour d'une zone ; réglages particuliers (écart de hauteur permis en travers, forme)
RECT = {"aerodrome": (320, 150)}
FONDU = {"aerodrome": 110, "prison": 26, "tcherno": 120, "phare": 45, "observatoire": 60, "chateau": 70, "bunker_pic": 90, "bunker_bois": 90, "ferme_vent": 120}
# lits voulus : (points x, z ; force) : la rivière y descend d'elle-même
LITS = [([(-930, 1090), (-810, 1010), (-730, 930), (-690, 820), (-700, 680), (-660, 520), (-640, 400)], 1.0),
        ([(-560, 1070), (-300, 1120), (-60, 1180), (90, 1230)], 0.8),
        ([(330, -470), (350, -340), (390, -210), (428, -120), (436, -60), (446, 60), (470, 180), (478, 300), (452, 420), (405, 560), (330, 760), (250, 960), (210, 1140)], 0.9),
        ([(1130, -230), (980, 60), (1010, 330), (1050, 640), (1240, 760), (1480, 700), (1700, 760)], 0.8),
        ([(-1000, -250), (-1130, 60), (-1230, 330), (-1290, 480)], 0.7)]
DETROIT = [(-760, -1240), (-420, -1235), (-120, -1222), (180, -1215), (420, -1165)]        # bras de mer entre l'aérodrome et l'Arctique
ECART = {"aerodrome": 0.0, "prison": 2.5, "observatoire": 0.5, "phare": 1.0, "silo": 3.0, "arctique": 4.0, "base_sentinelle": 3.0, "radio": 5.0, "mirage": 5.0, "tcherno": 7.0, "valmont": 8.0,
         "marbois": 8.0, "belcourt": 9.0, "clairval": 6.0, "port": 9.0, "gaz": 3.0}
SANS = {"plateforme", "labo", "barrage", "epave", "camping"}                       # traités à part


def poly(points, n):
    im = Image.new("L", (n, n)); k = n / 4096
    ImageDraw.Draw(im).polygon([((x + 2048) * k, (z + 2048) * k) for x, z in points], fill=1)
    return np.asarray(im).astype(bool)


def sdf(m, pas): return (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)).astype(f32) * f32(pas)


def ligne(points, n, pas):
    zz, xx = np.mgrid[0:n, 0:n].astype(f32) * f32(pas) - f32(2048)
    best = np.full((n, n), 1e9, f32)
    for (xa, za), (xb, zb) in zip(points, points[1:]):
        dx, dz = xb - xa, zb - za
        t = np.clip(((xx - xa) * dx + (zz - za) * dz) / (dx * dx + dz * dz), 0, 1)
        best = np.minimum(best, np.hypot(xx - xa - t * dx, zz - za - t * dz))
    return best


def agrandir(a, n): return nd.zoom(a, n / a.shape[0], order=3, mode="nearest", grid_mode=True).astype(f32)


def zones(n, br=None):
    """(id, fenêtre, poids 0..1, centre) de chaque place, au pas de la grille."""
    pas = 4096 / n
    for q in PL.ZONES + PL.LIEUX:
        if q["id"] in SANS: continue
        fo = FONDU.get(q["id"], 110)
        a, c = RECT.get(q["id"], (q["r"], q["r"]))
        i0, i1 = (int(max(0, (v + 2048) // pas)) for v in (q["z"] - c - 1.6 * fo - 20, q["z"] + c + 1.6 * fo + 20))
        j0, j1 = (int(max(0, (v + 2048) // pas)) for v in (q["x"] - a - 1.6 * fo - 20, q["x"] + a + 1.6 * fo + 20))
        s = (slice(i0, min(n, i1 + 1)), slice(j0, min(n, j1 + 1)))
        zz, xx = np.mgrid[s].astype(f32) * f32(pas) - f32(2048)
        if q["id"] in RECT: d = np.hypot(np.maximum(np.abs(xx - q["x"]) - a, 0), np.maximum(np.abs(zz - q["z"]) - c, 0))
        else: d = np.hypot(xx - q["x"], zz - q["z"]) - 0.92 * q["r"]
        if br is not None: d = d + br[s] * (1.5 * fo) * (q["id"] not in RECT) + (np.abs(br[s]) * 0.9 - 0.10) * fo * (q["id"] in RECT)
        yield q, s, lisse(fo, 0, d).astype(f32), xx, zz


def plan(n, graine=GRAINE):
    pas = 4096 / n
    d = np.maximum(nd.gaussian_filter(sdf(poly(ILE, n), pas), 26 / pas), nd.gaussian_filter(sdf(poly(NORD, n), pas), 26 / pas))
    zz, xx = np.mgrid[0:n, 0:n].astype(f32) * f32(pas) - f32(2048)
    b = lambda l, o, g, **k: B.champ(n, float(pas), l, graine + g, o, **k)  # noqa: E731
    wx, wz = b(380.0, 4, 1) * 130, b(380.0, 4, 2) * 130
    for x, z, r in ILOTS: d = np.maximum(d, r - np.hypot(xx + wx * 0.6 - x, zz + wz * 0.6 - z))
    rude = 0.55 + 0.75 * lisse(-0.15, 0.25, b(900.0, 2, 30)) + 0.35 * lisse(-900, -1300, zz)
    det = 210 * b(420.0, 3, 3, wx=wx, wy=wz) + 120 * b(130.0, 5, 4, gain=0.58, wx=wx, wy=wz)
    d = d + rude * det
    pr = PL.ZONE["prison"]
    d = np.maximum(d, (pr["r"] + 14 - np.hypot(xx - pr["x"], (zz - pr["z"]) * 1.06)) + 0.30 * det + 260 * np.clip(b(150.0, 4, 31), 0, 1))
    fal = lisse(0.0, 0.20, b(700.0, 2, 5) + 0.17 * (-xx / 1700) + 0.10 * (-zz / 1700) - 0.02)
    # la terre ferme sous les zones, le bon bord d'eau
    for i, (q, s, w, x, z) in enumerate(zones(n)):
        if q["id"] == "prison": fal[s] = np.maximum(fal[s], w); continue
        cote = q.get("eau")
        r = q["r"]
        if cote in ("south", "north", "west", "east"):
            v, lat = {"south": (z - q["z"], x - q["x"]), "north": (q["z"] - z, x - q["x"]), "west": (q["x"] - x, z - q["z"]), "east": (x - q["x"], z - q["z"])}[cote]
            kr = RECT[q["id"]][1] + 34 if q["id"] in RECT else r * 0.60; am = 1.9 if q["id"] in ("aerodrome", "arctique", "belcourt") else 1.0
            sec = kr - v + (0.20 * lat ** 2 / r if q["id"] in ("tcherno", "port", "gaz") else 0) + am * 95 * b(170.0, 4, 32)[s] + am * 40 * b(60.0, 4, 33)[s]
            d[s] = np.maximum(d[s], np.minimum(sec, 60) * w + d[s] * (1 - w))
            if q["id"] in ("tcherno", "port", "arctique", "gaz", "belcourt"): fal[s] *= 1 - w
        elif q["genre"] not in ("mer", "plage"): d[s] = np.maximum(d[s], 40 * w + d[s] * (1 - w))
    dt = ligne(DETROIT, n, pas) - 70 + 210 * b(230.0, 5, 34, gain=0.58)
    d = np.minimum(d, np.where(np.abs(xx + 170) < 900, dt, 1e6)).astype(f32)
    lab, k = nd.label(d > 0); t = np.bincount(lab.ravel()); petit = t < 3800 / pas / pas; petit[0] = False
    d[petit[lab]] = -4                                                # bancs de sable perdus
    ep = PL.ZONE["epave"]; fal *= 1 - lisse(170, 60, np.hypot(xx - ep["x"], zz - ep["z"]))
    ph = PL.ZONE["phare"]; fal = np.maximum(fal, lisse(150, 70, np.hypot(xx - ph["x"], zz - ph["z"])))
    u = 0.075 + 0.22 * np.clip(b(520.0, 4, 6) + 0.22, 0, 1)
    for pts, force, larg in CRETES:
        q = ligne(pts, n, pas) + 90 * b(260.0, 4, 7)
        u = u + force * np.exp(-np.clip(q, 0, None) ** 2 / (2 * (larg * 0.60) ** 2)) * np.clip(0.75 + 0.9 * b(330.0, 3, 8), 0.15, 1.5)
    des = lisse(1.25, 0.75, np.hypot((xx - DESERT[0]) / DESERT[2], (zz - DESERT[1]) / DESERT[3]) + 0.45 * b(420.0, 5, 9))
    mor = lisse(1.38, 0.80, np.hypot((xx - MORTE[0] - 60) / MORTE[2], (zz - MORTE[1]) / MORTE[3]) + 0.95 * b(300.0, 6, 10, gain=0.6))
    froid = lisse(-1165, -1215, zz + 40 * b(420.0, 4, 11)); froid = np.where(xx > 1250, froid * lisse(1500, 1300, xx + 0.5 * (zz + 1300)), froid)
    lit = np.zeros((n, n), f32)
    for pts, force in LITS: lit = np.maximum(lit, force * lisse(75, 15, ligne(pts, n, pas) + 45 * b(120.0, 3, 35)))
    return dict(lit=lit.astype(f32), d=d.astype(f32), fal=fal.astype(f32), u=np.clip(u, 0.03, 2).astype(f32), des=des.astype(f32), mor=mor.astype(f32), froid=froid.astype(f32), pas=pas)


# (zone, dx, dz, rayon, hauteur) : buttes (+) et vallons (-) voulus
BUTTES = [("tcherno", -70, -70, 190, 9.0), ("tcherno", 200, -160, 150, 4.5), ("tcherno", -230, 40, 130, -3.0), ("mirage", 165, 165, 130, 11.0), ("mirage", -150, -120, 170, 5.0), ("mirage", 20, 120, 110, -3.0),
          ("clairval", 60, -90, 130, 6.0), ("clairval", -80, 70, 120, -3.5), ("marbois", -60, -70, 120, 7.0), ("marbois", 90, 60, 110, -4.0), ("valmont", 130, -70, 120, 6.5), ("valmont", -120, 60, 120, 7.0),
          ("radio", -130, -110, 170, 7.0), ("radio", 130, 90, 170, -4.0), ("arctique", 60, 110, 150, -4.0), ("arctique", -90, -90, 140, 8.0), ("port", 100, 110, 120, 4.0), ("silo", 60, 40, 110, 5.0),
          ("base_sentinelle", -80, -90, 130, 5.0), ("gaz", 70, -60, 110, 3.5)]


VERTIGNY = [(446, 60), (470, 180), (478, 300), (452, 420), (405, 560)]        # la rivière dans la ville


def relief_zone(q, x, z, br):
    """Ondulations douces d'une zone (blocs) ; pentes de rue de 8 % au plus."""
    if q["id"] in ("aerodrome", "prison") or q["r"] < 100: return 0
    dx, dz = x - q["x"], z - q["z"]
    o = 7.5 * br
    for nom, a, c, r, h in BUTTES:
        if nom == q["id"]: o = o + h * lisse(r, 0, np.hypot(dx - a, dz - c))
    if q["id"] == "port": o = o + np.where(dz > -60, (dz + 60) * 0.048, (dz + 60) * 0.022)
    if q["id"] == "belcourt":
        v = (dz + 130 + 95 * br + 0.10 * dx) * 0.075; k = np.floor(v / 4.0); o = o + 4.0 * (k + lisse(0.30, 0.75, v / 4.0 - k)) - 9.0
    if q["id"] == "vertigny":                                          # la rivière au milieu, berges basses, les bords de la ville à la hauteur du plan
        r = np.full(x.shape, 1e9, f32)
        for (xa, za), (xb, zb) in zip(VERTIGNY, VERTIGNY[1:]):
            ax, az = xb - xa, zb - za; t = np.clip(((x - xa) * ax + (z - za) * az) / (ax * ax + az * az), 0, 1); r = np.minimum(r, np.hypot(x - xa - t * ax, z - za - t * az))
        o = 0.5 * o - 10.5 + 10.5 * lisse(4, 190, r)
    if q["id"] == "tcherno": o = o - 3.5 * lisse(90, 250, dz)
    if q["id"] == "arctique": o = o - 0.022 * dz
    return o


def cibles(P, h_nat):
    """Hauteur voulue sous chaque zone : la hauteur du plan, avec une pente douce prise dans le relief naturel."""
    n, pas = h_nat.shape[0], P["pas"]
    br = B.champ(n, float(pas), 170.0, GRAINE + 90, 3); on = B.champ(n, float(pas), 260.0, GRAINE + 91, 2)
    L = []
    for q, s, w, x, z in zones(n, br):
        ht = q["y"] - MER
        e = ECART.get(q["id"], 5.0 if q["r"] > 100 else 1.5)
        doux = nd.gaussian_filter(h_nat[s], 55 / pas, mode="nearest")
        ic, jc = int((q["z"] + 2048) / pas) - s[0].start, int((q["x"] + 2048) / pas) - s[1].start
        v = doux - doux[min(max(ic, 0), doux.shape[0] - 1), min(max(jc, 0), doux.shape[1] - 1)]
        c = ht + e * np.tanh(v / 22.0) * np.clip(np.hypot(x - q["x"], z - q["z"]) / (0.7 * q["r"]), 0, 1) + relief_zone(q, x, z, on[s])
        c = np.maximum(c, 2.5 if q["id"] not in ("arctique",) else 3.0)
        L.append((q["id"], s, w, c.astype(f32)))
    return L


def erosion(P, h, n_it, dt, graine, K0=0.24, seuil=2600.0, D0=0.16, places=(), force=0.22):
    n, pas = h.shape[0], P["pas"]
    dom = P["d"] + 190 * P["fal"]
    mer = dom <= 0
    U0 = P["u"] * (1 - 0.35 * P["des"])
    U = ((U0 * lisse(0, 260, dom) + 0.02) * (1 - 0.8 * P["lit"])).astype(f32)
    K = (K0 * np.clip(1 + 0.9 * B.champ(n, float(pas), 220.0, graine + 40, 5), 0.35, 2) * (1 - 0.45 * P["des"]) * (1 + 3 * P["lit"])).astype(f32)
    pl = (pas * pas * (1 - 0.6 * P["des"])).astype(f32)
    D = (mix(0.62, D0, lisse(0.10, 0.42, U0)) + 0.12 * P["froid"]).astype(f32)
    talus = (0.62 + 0.50 * lisse(0.15, 0.6, U0) + 0.30 * P["des"] + 0.28 * B.champ(n, float(pas), 300.0, graine + 41, 3)).astype(f32)
    rg = np.random.default_rng(graine)
    jx, jz = ((rg.random((n, n)) - 0.5).astype(f32) * f32(0.9) for _ in range(2))
    h = h.astype(f32); h[mer] = 0
    for it in range(n_it):
        ordre, recv, plein = E.ecoulement(h, mer, graine + it)
        r, dist = E.plus_raide(plein, recv, mer, jx, jz)
        A = E.drainage(ordre, r, pl)
        E.creuser(h, ordre, r, dist, A, U, K, mer, dt, f32(pas), f32(0.46), f32(seuil))
        h = E.diffuser(h, D, mer, 1)
        h = E.eboulis(h, talus, f32(pas), 2, 0.5); h[mer] = 0
        for _, s, w, c in places: h[s] += force * w * w * (c - h[s]) * (~mer[s]) * (1 - 0.75 * P["lit"][s])
        if it % 25 == 0: dire("érosion %d : %d/%d, sommet %.0f" % (n, it, n_it, h.max()))
    return h, A.reshape(n, n), r, mer


def ombre(h, pas, haut=1.6, az=315, el=42):
    gz, gx = np.gradient(h.astype(f32) * f32(haut), pas)
    a, e = math.radians(az), math.radians(el)
    l = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)])
    k = np.sqrt(gx * gx + 1 + gz * gz)
    return np.clip((-gx * l[0] + l[1] - gz * l[2]) / k, 0, 1)


def noms(im, k):
    """Cercles et noms des zones sur une image (k : points par bloc)."""
    from PIL import ImageFont
    d = ImageDraw.Draw(im); p = Path("launcher/app/assets/fonts"); q = sorted(p.glob("DMSans*Bold*.ttf")) or sorted(p.glob("*.ttf")); t = max(12, int(34 * k)); f = ImageFont.truetype(str(q[0]), t) if q else ImageFont.load_default(t)
    for q in PL.ZONES + PL.LIEUX:
        x, z, r = (q["x"] + 2048) * k, (q["z"] + 2048) * k, q["r"] * k
        a, c = (v * k for v in RECT.get(q["id"], (q["r"], q["r"])))
        (d.rectangle if q["id"] in RECT else d.ellipse)((x - a, z - c, x + a, z + c), outline=(255, 60, 60) if q in PL.ZONES else (255, 220, 60), width=2)
        d.text((x, z), q["nom"], fill=(255, 255, 255), font=f, anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def image(P, h, A, nom, taille=1400, seuil=1500, cercles=True):
    pas = P["pas"]; terre = P["d"] > 0
    s = ombre(np.where(terre, h, 0), pas)
    t = np.clip(h / 120, 0, 1)[..., None]
    c = np.array([0.42, 0.56, 0.30]) * (1 - t) + np.array([0.62, 0.55, 0.45]) * t
    for q, k in ((P["des"], (0.80, 0.68, 0.46)), (P["mor"], (0.45, 0.37, 0.27)), (P["froid"], (0.90, 0.93, 0.97))): c = c * (1 - q[..., None]) + np.array(k) * q[..., None]
    im = c * (0.35 + 0.95 * s[..., None])
    riv = (A > 16 * seuil) & terre; im[riv] = (0.20, 0.40, 0.62)
    prof = np.clip(-P["d"] / 260, 0, 1)[..., None]
    im = np.where(terre[..., None], im, np.array([0.33, 0.56, 0.68]) * (1 - prof) + np.array([0.10, 0.24, 0.42]) * prof)
    im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((taille, taille), Image.LANCZOS)
    if cercles: im = noms(im, taille / 4096)
    im.save(CACHE / (nom + ".jpg"), quality=90)


def etape1(refaire=False):
    f = CACHE / "e1.npz"
    if f.exists() and not refaire: return dict(np.load(f))
    P = plan(1024); dire("plan")
    h0 = (14 * np.clip(B.champ(1024, 4.0, 170.0, GRAINE + 50, 6, gain=0.6) + 0.5, 0, 1)).astype(f32)
    h, *_ = erosion(P, h0, 45, 1.6, GRAINE)
    pl = cibles(P, h)
    h, A, r, mer = erosion(P, h0, 110, 1.0, GRAINE, places=pl); dire("relief 1024, sommet %.0f" % h.max())
    d = dict(h=h, A=A, h_nat=h, **{k: v for k, v in P.items() if k != "pas"})
    np.savez(f, **d)
    image(P, h, A, "e1")
    return d


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    e = etape1("refaire" in sys.argv)
    for q in PL.ZONES + PL.LIEUX:
        i, j = int((q["z"] + 2048) / 4), int((q["x"] + 2048) / 4); r = int(q["r"] / 4)
        w = e["h"][max(0, i - r):i + r, max(0, j - r):j + r]; dd = e["d"][max(0, i - r):i + r, max(0, j - r):j + r]
        print("%-16s voulu %4d  au centre %6.1f  min %6.1f max %6.1f  terre %3d %%  côte à %5.0f" % (q["id"], q["y"], e["h"][i, j] + 62, w.min() + 62, w.max() + 62, 100 * (dd > 0).mean(), e["d"][i, j]))
