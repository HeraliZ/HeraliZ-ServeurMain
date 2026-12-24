#!/usr/bin/env python3
"""Sacs à dos : six modèles (maillage OBJ lu par le chargeur de Forge), une image par couleur et un masque des skins (le tissu seulement).
Peints en relief comme les objets de main (modules/armes/outils/objets_main/atelier.py). Repère du sac : 16 = 1 bloc, x à droite et y en
haut quand on regarde le dos du joueur, z vers celui qui regarde ; le dos du joueur est vers z = 8, son buste entre x 4,2 et 11,8, y -2,5
et 9. Pour tout refaire : sacs_poser.py."""
import contextlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "armes/outils/objets_main"))
from atelier import *
from soins_1 import plastique, spirale

BASE_SAC = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.sac", "texture_width": 256, "texture_height": 256}, "bones": [{"name": "sac", "pivot": [0, 0, 0]}]}]}

# ------------------------------------------------------------------------------------------------ couleurs
NOIR, GRIS = "#1c1e22", "#8d949c"
UNIES = {"red": "#b5211f", "blue": "#1f57ab", "green": "#5a6731", "black": "#2c2f34", "orange": "#e3671a", "pink": "#ea86b6", "yellow": "#e5b521", "white": "#e9e8e2"}
CAMOS = {"multicam": ("#a39267", ("#6a7442", 0.56, 1), ("#5c4631", 0.62, 2), ("#cfc19a", 0.66, 3), ("#3a3a26", 0.70, 4)),
         "urban": ("#9aa0a7", ("#646a72", 0.55, 1), ("#c4c9ce", 0.60, 2), ("#393d44", 0.64, 3)),
         "snow": ("#eceff1", ("#c3cbd2", 0.55, 1), ("#929ca6", 0.65, 2)),
         "foret": ("#66743a", ("#3c4a26", 0.52, 1), ("#6d5033", 0.58, 2), ("#20241a", 0.64, 3), ("#8f9455", 0.68, 4)),
         "desert": ("#b9ab84", ("#8c7a55", 0.54, 1), ("#6f7158", 0.61, 2), ("#d9cfae", 0.64, 3), ("#574b38", 0.69, 4)),
         "rouge": ("#d9dadb", ("#b61c24", 0.52, 1), ("#1f2125", 0.59, 2), ("#8d9196", 0.64, 3)),
         "alpin": ("#dfe5ea", ("#8fa3b5", 0.53, 1), ("#475664", 0.60, 2), ("#23292f", 0.66, 3))}


def palette(c):
    """Couleurs d'une variante : tissu, tissu renforcé, sangles, biais, coutures, boucles, dents de la fermeture, tapis de sol."""
    p = dict(c=c, tissu=UNIES.get(c), camo=None, sangle="#1d1f23", biais="#1d1f23", fil="#c9c6bb", boucle="#121316", clair="#5b6067", dents="#c3c8cd", doublure="#24272c", tapis="#3b5a2f", tapis2="#1b1d20")
    if c in CAMOS: p["camo"] = CAMOS[c]; p["tissu"] = CAMOS[c][0]
    if c == "black": p.update(sangle="#474b52", biais="#15171a", fil="#8b9098", tapis="#7a1d1b")
    if c == "green": p.update(sangle="#2d3420", biais="#262c1b", tapis="#b9a472")
    if c == "white": p.update(sangle="#3a3e45", biais="#4a4f57", fil="#8d9299", tapis="#c8431c")
    if c == "snow": p.update(sangle="#59616a", biais="#6c757e", fil="#ffffff", tapis="#5d7488")
    if c == "pink": p.update(sangle="#5c3a4c", biais="#6d3f56", fil="#ffffff", tapis="#f4eef1")
    if c == "yellow": p.update(tapis="#2f3a44")
    if c == "orange": p.update(tapis="#2b3a4a")
    if c == "red": p.update(tapis="#2c3138")
    if c == "blue": p.update(tapis="#d8781f")
    if c in ("multicam", "desert"): p.update(sangle="#6b5b3c", biais="#4e4430", fil="#d9caa0", boucle="#2b2620", clair="#8d7d5e", tapis="#5c5236")
    if c == "foret": p.update(sangle="#2c3220", biais="#23281b", tapis="#8a7a50")
    if c == "urban": p.update(sangle="#2d3137", biais="#23262b", tapis="#454b53")
    if c == "rouge": p.update(sangle="#24262b", biais="#1b1d21", tapis="#8f1a20")
    if c == "alpin": p.update(sangle="#3a4550", biais="#2c353e", tapis="#5b7083")
    p["renfort"] = "#%02x%02x%02x" % tuple(int(v * 255) for v in np.clip(hexa(p["tissu"]) * 0.52 + 0.02, 0, 1)) if c not in ("black",) else "#1d1f23"
    if c in ("white", "snow"): p["renfort"] = "#7d858d"
    return p


# ------------------------------------------------------------------------------------------------ toile : suit la part de tissu (masque des skins)
class ToileSac(Toile):
    def __init__(self, f, D):
        super().__init__(f, D); self.tis = np.zeros(self.s.shape); self.ct = self.n[0] * 0 + 1

    def mettre(self, d, coul, force=1.0, doux=0.35, haut=0.0, rond=0.0, brillant=None, tissu=False):
        k = super().mettre(d, coul, force, doux, haut, rond, brillant)
        if coul is not None and not tissu:
            self.tis = self.tis * (1 - np.clip(k, 0, 1))
        return k


def tissu(T, p, g=3, plis=0.10, renfort=False, camo_k=1.0):
    """Cordura : couleur unie ou camouflage, plis doux, trame."""
    if p["camo"] and not renfort:
        b = p["camo"]; T.fond(b[0]); P = T.P
        for coul, seuil, gg in b[1:]:
            q = 0.72 * bruit3(P, (0.26 * camo_k, 0.52 * camo_k, 0.26 * camo_k), 100 + gg * 7, 3) + 0.28 * bruit3(P, (0.9 * camo_k, 1.5 * camo_k, 0.9 * camo_k), 130 + gg * 5, 2)
            T.c = mel(T.c, hexa(coul), np.clip((q - seuil) / 0.012 + 0.5, 0, 1))
    else:
        T.fond(p["renfort"] if renfort else p["tissu"])
    q = bruit3(T.P, (0.22, 0.34, 0.22), g, 3)
    T.h += plis * 1.6 * q; T.c *= (0.90 + 0.20 * q)[..., None]
    T.grain(0.05, 3.2, g + 1, 2); T.trame(0.04)
    T.tis[:] = 1.0


def bord(T, p, larg=0.34, aretes="hbgd", coul=None, fil=True):
    """Biais cousu autour d'un panneau."""
    e = np.full(T.s.shape, 9e9)
    for a, v in (("h", T.t), ("b", T.h_ - T.t), ("g", T.s), ("d", T.w - T.s)):
        if a in aretes: e = np.minimum(e, v)
    T.mettre(e - larg, coul or p["biais"], haut=0.08, rond=larg * 0.5)
    if fil:
        i = larg + 0.13; x0, y0, x1, y1 = (i if "g" in aretes else 0), (i if "h" in aretes else 0), T.w - (i if "d" in aretes else 0), T.h_ - (i if "b" in aretes else 0)
        for a, l in (("h", ((x0, y0), (x1, y0))), ("b", ((x0, y1), (x1, y1))), ("g", ((x0, y0), (x0, y1))), ("d", ((x1, y0), (x1, y1)))):
            if a in aretes: T.couture(l, p["fil"], pas=0.34, creux=0.02, force=0.75)


def piqure(T, p, pts, **k):
    T.couture(pts, p["fil"], pas=0.34, creux=0.02, force=0.8, **k)


def sangle(T, p, x0, y0, x1, y1, haut=0.12, coul=None):
    T.sangle(x0, y0, x1, y1, coul or p["sangle"], haut)
    T.tis *= 1 - T.m(T.rect(x0, y0, x1, y1))


def molle(T, p, x0, x1, ys, ep=0.62, pas=1.5):
    """Rangées de sangles MOLLE : bandes horizontales cousues à intervalles réguliers."""
    n = max(1, round((x1 - x0) / pas)); q = (x1 - x0) / n
    for y in ys:
        sangle(T, p, x0, y - ep / 2, x1, y + ep / 2, 0.14)
        T.c *= (1 - 0.35 * np.exp(-np.maximum(T.t - (y + ep / 2), 0) / 0.12) * ((T.t > y + ep / 2) & (T.s > x0) & (T.s < x1)))[..., None]     # ombre portée
        for i in range(n + 1):
            x = x0 + i * q; x = min(max(x, x0 + 0.08), x1 - 0.08)
            T.h -= 0.09 * np.exp(-((T.s - x) / 0.10) ** 2) * T.m(T.rect(x0, y - ep / 2, x1, y + ep / 2))
            piqure(T, p, [(x, y - ep / 2 + 0.05), (x, y + ep / 2 - 0.05)])


def boucle(T, p, cx, cy, w, h, horiz=False):
    T.boucle(cx, cy, w, h, p["boucle"], p["clair"], horiz=horiz)


def zip_(T, p, x0, x1, y, vertical=False, larg=0.42):
    T.zip(x0, x1, y, larg, "#17181b", p["dents"], vertical)


def curseur(T, p, x, y, vertical=False):
    """Curseur et cordelette de fermeture."""
    T.mettre(T.rect(x - 0.16, y - 0.16, x + 0.16, y + 0.16, 0.05), "#cfd4d9", haut=0.12, rond=0.06, brillant=0.6)
    T.mettre(T.trait(x, y + 0.1, x, y + 1.0, 0.20), "#d2281f" if p["c"] not in ("red", "rouge") else "#f0c62c", haut=0.08, rond=0.05)


# ------------------------------------------------------------------------------------------------ objet
class Sac(Objet):
    def __init__(self, nom, D=11, taille=(256, 256)):
        self.nom, self.D, self.taille = nom, D, taille
        self.base = json.loads(json.dumps(BASE_SAC)); self.cubes, self.cadres, self.faces, self.vides = {}, {}, [], set()
        self.m0 = M.Modele(json.loads(json.dumps(self.base))); self.p = palette("green"); self.occ = None; self.bret = set()

    @contextlib.contextmanager
    def tourne(self, R, pivot):
        """Toutes les pièces posées dans ce bloc sont tournées ensemble."""
        n = len(self.faces); yield
        R, pv = np.asarray(R, float), np.asarray(pivot, float)
        for f in self.faces[n:]:
            f.tl = R @ (f.tl - pv) + pv; f.eu = R @ f.eu; f.ev = R @ f.ev; f.n = R @ f.n

    def boite(self, a, b, faces, rot=None, pivot=None, **o):
        return self.pave("sac", a, b, faces, rot=rot, pivot=pivot, **o)

    def rond(self, C, axe, profil, N, peintre, **o):
        self.tour("sac", C, axe, profil, N, peintre, **o)

    def image(self, coul):
        """Peint la variante « coul » ; rend l'image et le masque du tissu."""
        self.p.clear(); self.p.update(palette(coul))
        W, H = self.taille
        if self.occ is None:
            self.ranger(); self.occ = self.ombres()
        img, mas = np.zeros((H, W, 4), np.float32), np.zeros((H, W), np.float32); plein = np.zeros((H, W), bool)
        for f in self.faces:
            if f.source is not f: continue
            T = ToileSac(f, f.pw / f.w); f.peindre(T)
            if f.masque is not None: T.a = T.a * T.m(T.poly(f.masque), 0.05)
            r = T.finir(); o = self.occ.get(id(f))
            if o is not None: r[..., :3] *= (1 - 0.78 * f.ao * (1 - o))[..., None]
            t = T.tis.reshape(T.ny // SS, SS, T.nx // SS, SS).mean((1, 3)); t = np.rot90(t, f.tour % 4) if f.tour % 4 else t
            s = (slice(f.y, f.y + f.ph), slice(f.x, f.x + f.pw)); img[s] = r; mas[s] = t; plein[s] = True
        alpha = np.where(plein & (img[..., 3] < 0.45), 0.0, 1.0); plein &= img[..., 3] >= 0.45; mas[~plein] = 0
        # bords étalés dans le vide : aucun liseré de loin (l'image rétrécit avec la distance)
        c, k = img[..., :3].copy(), plein.copy()
        for _ in range(6):
            s, n = np.zeros_like(c), np.zeros(k.shape)
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                q, w = np.roll(c, (dy, dx), (0, 1)), np.roll(k, (dy, dx), (0, 1)); s += q * w[..., None]; n += w
            neuf = ~k & (n > 0); c[neuf] = s[neuf] / n[neuf][:, None]; k |= neuf
        c[~k] = c[plein].mean(0); img[..., :3] = c; img[..., 3] = alpha
        self.img = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8); self.mas = ((mas >= 0.5) * 255).astype(np.uint8)
        return self.img, self.mas

    @contextlib.contextmanager
    def bretelle(self):
        """Pièces qui passent devant le joueur : laissées de côté sur l'icône."""
        n = len(self.faces); yield; self.bret |= {id(f) for f in self.faces[n:]}

    def quads(self, bretelles=True):
        """[(4 points, normale, 4 uv)] dans l'ordre du moteur d'aperçu."""
        W, H = self.taille; out = []
        for f in self.faces:
            if not bretelles and id(f) in self.bret: continue
            P = np.array([f.tl, f.tl + f.eu * f.w, f.tl + f.eu * f.w + f.ev * f.h, f.tl + f.ev * f.h])
            x0, y0, x1, y1 = f.x / W, f.y / H, (f.x + f.pw) / W, (f.y + f.ph) / H
            out.append((P, f.n, np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])))
        return out

    def obj(self):
        """Maillage : faces à quatre points, sens inverse des aiguilles d'une montre vues de dehors ; v compté depuis le haut de l'image."""
        L = ["# sac « %s », écrit par modules/sacs/outils/sacs_modeles.py" % self.nom, "mtllib tgr.mtl", "o " + self.nom, "usemtl sac"]
        vs, vt, vn, F = {}, {}, {}, []
        e = lambda d, x: d.setdefault(x, len(d) + 1)
        for P, n, uv in self.quads():
            k = e(vn, tuple("%.5f" % (v + 0.0) for v in n))
            F.append("f " + " ".join("%d/%d/%d" % (e(vs, tuple("%.5f" % (v / 16 + 0.0) for v in P[i])), e(vt, tuple("%.6f" % v for v in uv[i])), k) for i in (0, 3, 2, 1)))
        L += ["v " + " ".join(v) for v in vs] + ["vt " + " ".join(v) for v in vt] + ["vn " + " ".join(v) for v in vn] + F
        return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------ pièces communes
def bretelles(o, p, z_dos=8.0, y=9.02, large=1.62, bas=2.7, sternum=True):
    """Deux bretelles matelassées par-dessus les épaules, réglage en sangle, retour sous le bras, sangle de poitrine."""
    def mat(T):
        tissu(T, p, 41, 0.06); bord(T, p, 0.26, "gd" if T.h_ > T.w else "hb"); 
        if T.h_ > T.w: sangle(T, p, T.w / 2 - 0.28, 0, T.w / 2 + 0.28, T.h_, 0.10)
        else: sangle(T, p, 0, T.h_ / 2 - 0.28, T.w, T.h_ / 2 + 0.28, 0.10)
    def dev(T):
        mat(T); boucle(T, p, T.w / 2, T.h_ * 0.62, 0.95, 0.80); T.mettre(T.rect(T.w / 2 - 0.42, T.h_ - 0.42, T.w / 2 + 0.42, T.h_ - 0.12, 0.05), p["boucle"], haut=0.08, rond=0.05)
    def ch(T): tissu(T, p, 42, 0.03, renfort=True)
    def sg(T): T.fond(p["sangle"]); T.cotes("s" if T.w > T.h_ else "t", 1, 0.10); T.grain(0.06, 3, 43, 2)
    for s, x in ((-1, 5.55), (1, 10.45)):
        a, b = x - large / 2, x + large / 2; k = {"cle": "dessus_br"}
        o.boite((a, y, 3.66), (b, y + 0.42, z_dos + 0.25), {"haut": (mat, {**k, "tour": 0}), "est": (ch, {"cle": "ch1"}), "ouest": (ch, {"cle": "ch1"}), "nord": (ch, {"cle": "ch2"}), "bas": (ch, {"cle": "ch3", "D": 5})}, rond=0.16)
        o.boite((a, bas, 3.62), (b, y, 4.02), {"nord": (dev, {"cle": "dev"}), "est": (ch, {"cle": "ch4"}), "ouest": (ch, {"cle": "ch4"}), "bas": (ch, {"cle": "ch2"})}, rond=0.16)
        o.boite((x - 0.32, 0.80, 3.73), (x + 0.32, bas, 3.92), {"nord": (sg, {"cle": "sg1"}), "est": (sg, {"cle": "sg2"}), "ouest": (sg, {"cle": "sg2"})}, rond=0.03)
        e = 3.92 if s < 0 else 11.86
        o.boite((min(e, x), 0.30, 3.70), (max(e + 0.22, x + 0.32) if s < 0 else e + 0.22, 0.86, 3.90) if s < 0 else (e + 0.22, 0.86, 3.90), {"nord": (sg, {"cle": "sg3"}), "haut": (sg, {"cle": "sg4", "D": 6})}, rond=0.03)
        o.boite((e, 0.32, 3.72), (e + 0.22, 0.84, z_dos + 0.6), {("ouest" if s < 0 else "est"): (sg, {"cle": "sg5"}), "haut": (sg, {"cle": "sg6", "D": 6}), "bas": (sg, {"cle": "sg6", "D": 6})}, rond=0.03)
    if sternum:
        def st(T): sg(T); boucle(T, p, T.w / 2, T.h_ / 2, 1.15, 0.52, horiz=True)
        o.boite((6.36, 6.35, 3.68), (9.64, 6.80, 3.86), {"nord": st, "haut": (sg, {"cle": "sg4", "D": 6})}, rond=0.03)


def poignee(o, p, x0, x1, y, z0, z1, h=0.7, ep=0.26):
    """Poignée de portage en sangle, cousue sur le dessus."""
    def sg(T): T.fond(p["sangle"]); T.cotes("s" if T.w > T.h_ else "t", 1, 0.10); T.ombre_bord(0.15, 0.08)
    for a in (x0, x1 - ep):
        o.boite((a, y, z0), (a + ep, y + h, z1), {"est": (sg, {"cle": "po1"}), "ouest": (sg, {"cle": "po1"}), "sud": (sg, {"cle": "po2"})}, rond=0.03)
    o.boite((x0, y + h, z0), (x1, y + h + ep, z1), {"haut": (sg, {"cle": "po3"}), "sud": (sg, {"cle": "po4"}), "nord": (sg, {"cle": "po4"}), "bas": (sg, {"cle": "po3"}), "est": (sg, {"cle": "po5"}), "ouest": (sg, {"cle": "po5"})}, rond=0.05)


def matelas(p):
    """Panneau du côté du joueur : mousse et filet."""
    def f(T):
        T.fond(p["doublure"]); T.grain(0.08, 3, 44, 3); T.trame(0.08); T.tis[:] = 0
        for a in (0.12, 0.56): T.mettre(T.rect(T.w * a, T.h_ * 0.08, T.w * (a + 0.32), T.h_ * 0.92, 0.5), "#33373d", haut=0.3, rond=0.5)
    return f


# ------------------------------------------------------------------------------------------------ 1. sac de randonnée
def randonnee():
    """Grand sac de randonnée : corps, rabat à deux boucles, poche à soufflet, sangles MOLLE, poches de côté, tapis de sol roulé dessous."""
    o = Sac("hiking", D=11.4); p = o.p

    def cote(T):
        tissu(T, p, 5); T.ombre_bord(0.12, 0.8, "hb")
        for y in (2.2, 7.6): sangle(T, p, 0, y - 0.36, T.w, y + 0.36, 0.12); boucle(T, p, T.w * 0.5, y, 1.1, 0.86, True)
        piqure(T, p, [(0.3, 0), (0.3, T.h_)]); piqure(T, p, [(T.w - 0.3, 0), (T.w - 0.3, T.h_)])
    def face(T):
        tissu(T, p, 6); bord(T, p, 0.30, "gd"); T.ombre_bord(0.10, 0.8, "b")
    def fond_(T): tissu(T, p, 7, renfort=True); bord(T, p, 0.3)
    o.boite((3.9, -1.7, 8.0), (12.1, 8.2, 12.2), {"sud": (face, {"D": 8}), "est": (cote, {"cle": "cote"}), "ouest": (cote, {"cle": "cote"}), "bas": (fond_, {"D": 5}), "nord": (matelas(p), {"D": 5})}, rond=0.45, relief=1.0)

    # rabat
    def dessus(T):
        tissu(T, p, 8, 0.12); bord(T, p, 0.34)
        zip_(T, p, 1.0, T.w - 1.0, T.h_ * 0.60); curseur(T, p, T.w - 1.5, T.h_ * 0.60)
        for x in (1.9, T.w - 1.9): sangle(T, p, x - 0.36, T.h_ * 0.60 + 0.5, x + 0.36, T.h_, 0.12)
    def dr(T):
        tissu(T, p, 9, 0.08); bord(T, p, 0.30, "hb")
        for x in (1.9, T.w - 1.9): sangle(T, p, x - 0.36, 0, x + 0.36, T.h_, 0.12)
    def dc(T): tissu(T, p, 10, 0.08); bord(T, p, 0.30, "hb")
    o.boite((3.65, 7.75, 7.96), (12.35, 9.40, 12.75), {"haut": (dessus, {"tour": 2}), "sud": dr, "est": (dc, {"cle": "dc"}), "ouest": (dc, {"cle": "dc"}), "bas": (fond_, {"D": 4}), "nord": (fond_, {"D": 4})}, rond=0.42, relief=1.0)

    # poche haute MOLLE, avec les deux sangles du rabat qui descendent et leurs boucles
    def haute(T):
        tissu(T, p, 11, 0.06); bord(T, p, 0.28); molle(T, p, 1.55, T.w - 1.55, (1.05, 2.15, 3.25), pas=1.25)
        for x in (0.95, T.w - 0.95): sangle(T, p, x - 0.36, 0, x + 0.36, T.h_, 0.13); boucle(T, p, x, 1.15, 0.98, 1.0)
    hc = lambda T: tissu(T, p, 12, 0.04)
    o.boite((4.60, 3.75, 12.2), (11.40, 8.0, 12.95), {"sud": haute, "est": (hc, {"cle": "hc"}), "ouest": (hc, {"cle": "hc"}), "haut": (hc, {"D": 5})}, rond=0.3, relief=1.0)

    # poche à soufflet
    def poche(T):
        tissu(T, p, 13, 0.14); bord(T, p, 0.32); zip_(T, p, 0.7, T.w - 0.7, 1.25); curseur(T, p, T.w - 1.25, 1.25)
        piqure(T, p, [(0.8, T.h_ - 0.9), (T.w - 0.8, T.h_ - 0.9)])
        T.mettre(T.rect(T.w / 2 - 1.15, 2.35, T.w / 2 + 1.15, 3.75, 0.12), p["renfort"], haut=0.06, rond=0.06)      # écusson de tissu gratté
        T.couture([(T.w / 2 - 1.02, 2.48), (T.w / 2 + 1.02, 2.48), (T.w / 2 + 1.02, 3.62), (T.w / 2 - 1.02, 3.62)], p["fil"], ferme=True, pas=0.3, force=0.7)
        T.mettre(T.poly([(T.w / 2 - 0.62, 3.40), (T.w / 2, 2.62), (T.w / 2 + 0.62, 3.40), (T.w / 2 + 0.30, 3.40), (T.w / 2, 3.02), (T.w / 2 - 0.30, 3.40)]), "#e9e6da" if p["c"] not in ("white", "snow", "pink") else "#2b2e33")
    def pc(T): tissu(T, p, 14, 0.10); T.ombre_bord(0.15, 0.3)
    def ph(T): tissu(T, p, 15, 0.08); bord(T, p, 0.25, "gd")
    o.boite((4.35, -1.5, 12.2), (11.65, 3.55, 14.15), {"sud": poche, "est": (pc, {"cle": "pc"}), "ouest": (pc, {"cle": "pc"}), "haut": ph, "bas": (fond_, {"D": 5})}, rond=0.42, relief=1.0)

    # poches de côté (bouteille)
    def laterale(T):
        tissu(T, p, 16, 0.12); bord(T, p, 0.30, "h"); sangle(T, p, 0, 1.7, T.w, 2.4, 0.12); boucle(T, p, T.w / 2, 2.05, 1.0, 0.82, True); T.ombre_bord(0.12, 0.5, "b")
    def lf(T): tissu(T, p, 17, 0.08); T.ombre_bord(0.12, 0.3)
    for s, a, b in ((-1, 2.45, 3.9), (1, 12.1, 13.55)):
        ext, inn = ("ouest", "est") if s < 0 else ("est", "ouest")
        o.boite((a, -1.55, 8.75), (b, 3.55, 11.75), {ext: (laterale, {"cle": "lat"}), "sud": (lf, {"cle": "lf"}), "nord": (lf, {"cle": "lf"}), "haut": (lf, {"cle": "lh", "D": 6}), "bas": (fond_, {"cle": "lb", "D": 4})}, rond=0.34, relief=1.0)

    # tapis de sol roulé sous le sac
    def tapis(T, i, k):
        T.fond(p["tapis"]); T.grain(0.08, 2.2, 18, 3); T.h += 0.02 * np.sin(T.t * 5.2); T.trame(0.03)
        for y in (2.3, T.h_ - 2.3): sangle(T, p, -9, y - 0.36, 9, y + 0.36, 0.14)
        if k == 2:
            for y in (2.3, T.h_ - 2.3): boucle(T, p, T.w / 2, y, 0.95, 0.95)
    def tranche(T): spirale(T, 1.30, 4.5, p["tapis"], "#%02x%02x%02x" % tuple(int(v * 255) for v in hexa(p["tapis"]) * 0.42), 0.12); T.tis[:] = 0
    with o.tourne(np.eye(3), (0, 0, 0)):
        o.rond((8, -3.05, 10.6), (1, 0, 0), [(1.36, 5.35), (1.36, -5.35)], 12, tapis, avant=(0, 1, 0), D=9.5)
        for s in (1, -1): bout_rond(o, (8 + s * 5.35, -3.05, 10.6), (s, 0, 0), 1.36, 12, tranche, avant=(0, 1, 0))
    with o.bretelle(): bretelles(o, p)
    poignee(o, p, 6.9, 9.1, 9.35, 8.3, 8.8)
    return o


def bout_rond(o, C, n, R, N, peintre, D=9.5, avant=(0, 0, 1)):
    """Bout d'un rouleau : une seule face, coins transparents (même polygone que le rouleau)."""
    o.disque("sac", np.asarray(C, float), n, R, N, peintre, avant=avant, D=D, rond=0.0)


def ruban(o, p, A, B, nrm, larg, ep, peintre=None, faces="sud est ouest", cle=None, D=None):
    """Sangle plate tendue de A à B, dont l'endroit regarde « nrm »."""
    A, B = np.asarray(A, float), np.asarray(B, float); d = B - A; L = np.linalg.norm(d); ey = -d / L
    n = np.asarray(nrm, float); n = n - ey * (n @ ey); n /= np.linalg.norm(n); ex = np.cross(ey, n); c = (A + B) / 2
    def sg(T): T.fond(p["sangle"]); T.cotes("t", 1, 0.10); T.grain(0.06, 3, 43, 2); T.ombre_bord(0.18, 0.08, "gd")
    def ch(T): T.fond(p["sangle"]); T.c *= 0.75; T.cotes("t", 1, 0.08)
    F = {}
    for f in faces.split():
        F[f] = (peintre or sg, {}) if f == "sud" else (sg, {"D": 6}) if f == "nord" else (ch, {"cle": (cle or "ru") + "c" if f in ("est", "ouest") else (cle or "ru") + "b", "D": 7})
    o.boite(c - np.array([larg, L, ep]) / 2, c + np.array([larg, L, ep]) / 2, F, rot=np.stack([ex, ey, n], 1), pivot=c, rond=0.04)


# ------------------------------------------------------------------------------------------------ 2. sac tactique
def tactique():
    """Sac d'assaut compact : deux poches zippées, velours pour écusson, MOLLE, sangles de compression à boucles."""
    o = Sac("tactical", D=12.2); p = o.p

    def cote(T):
        tissu(T, p, 5); bord(T, p, 0.26, "hb"); molle(T, p, 0.45, T.w - 0.45, (1.9, 3.1, 4.3), ep=0.56, pas=1.0); T.ombre_bord(0.10, 0.6, "hb")
        sangle(T, p, 0, 6.05, T.w, 6.65, 0.12); boucle(T, p, T.w / 2, 6.35, 1.0, 0.82, True)
    def face(T): tissu(T, p, 6); bord(T, p, 0.28)
    def dessus(T): tissu(T, p, 7, 0.08); bord(T, p, 0.26); zip_(T, p, 0.5, T.w - 0.5, T.h_ * 0.62)
    def fond_(T): tissu(T, p, 8, renfort=True); bord(T, p, 0.3)
    o.boite((4.35, 0.2, 8.0), (11.65, 9.15, 10.75), {"sud": (face, {"D": 7}), "est": (cote, {"cle": "cote"}), "ouest": (cote, {"cle": "cote"}), "haut": (dessus, {"tour": 2}), "bas": (fond_, {"D": 6}), "nord": (matelas(p), {"D": 5})}, rond=0.42, relief=1.0)

    def haute(T):
        tissu(T, p, 9, 0.08); bord(T, p, 0.26); zip_(T, p, 0.6, T.w - 0.6, 0.78); curseur(T, p, 1.1, 0.78)
        x0, y0, x1, y1 = T.w / 2 - 1.75, 1.42, T.w / 2 + 1.75, 3.05                          # panneau de velours et son écusson
        T.mettre(T.rect(x0, y0, x1, y1, 0.1), p["renfort"], haut=0.06, rond=0.06); T.c *= (1 + 0.10 * (bruit3(T.P, 9, 51, 2) - 0.5) * T.m(T.rect(x0, y0, x1, y1, 0.1)))[..., None]
        T.couture([(x0 + 0.12, y0 + 0.12), (x1 - 0.12, y0 + 0.12), (x1 - 0.12, y1 - 0.12), (x0 + 0.12, y1 - 0.12)], p["fil"], ferme=True, pas=0.3, force=0.7)
        cl = "#e9e6da" if p["c"] not in ("white", "snow", "pink") else "#2b2e33"
        for i in range(3): T.mettre(T.poly([(T.w / 2 - 0.70, y0 + 0.62 + 0.34 * i), (T.w / 2, y0 + 0.28 + 0.34 * i), (T.w / 2 + 0.70, y0 + 0.62 + 0.34 * i), (T.w / 2 + 0.70, y0 + 0.80 + 0.34 * i), (T.w / 2, y0 + 0.46 + 0.34 * i), (T.w / 2 - 0.70, y0 + 0.80 + 0.34 * i)]), cl)
        for x in (0.95, T.w - 0.95): sangle(T, p, x - 0.30, 1.05, x + 0.30, T.h_, 0.13)
    hc = lambda T: (tissu(T, p, 10, 0.05), T.ombre_bord(0.12, 0.25))
    o.boite((4.85, 5.05, 10.75), (11.15, 8.55, 11.65), {"sud": haute, "est": (hc, {"cle": "hc"}), "ouest": (hc, {"cle": "hc"}), "haut": (hc, {"D": 7})}, rond=0.30, relief=1.0)

    def basse(T):
        tissu(T, p, 11, 0.12); bord(T, p, 0.28); zip_(T, p, 0.6, T.w - 0.6, 0.85); curseur(T, p, T.w - 1.05, 0.85); molle(T, p, 1.55, T.w - 1.55, (1.95, 3.05), ep=0.58, pas=1.1)
        for x in (0.95, T.w - 0.95): sangle(T, p, x - 0.30, 0, x + 0.30, T.h_, 0.13); boucle(T, p, x, 1.75, 0.92, 1.0)
        piqure(T, p, [(0.7, T.h_ - 0.75), (T.w - 0.7, T.h_ - 0.75)])
    bc = lambda T: (tissu(T, p, 12, 0.10), T.ombre_bord(0.14, 0.3))
    bh = lambda T: (tissu(T, p, 13, 0.06), bord(T, p, 0.22, "gd"))
    o.boite((4.75, 0.45, 10.75), (11.25, 4.75, 12.35), {"sud": basse, "est": (bc, {"cle": "bc"}), "ouest": (bc, {"cle": "bc"}), "haut": bh, "bas": (fond_, {"D": 5})}, rond=0.36, relief=1.0)
    with o.bretelle(): bretelles(o, p)
    poignee(o, p, 6.8, 9.2, 9.1, 8.5, 9.0)
    return o


# ------------------------------------------------------------------------------------------------ sac de sport rond (bandoulière et militaire)
def polochon(o, p, C, ang, R, demi, N, corps, bout, D, pan=None):
    """Rouleau couché, penché de « ang » degrés ; face 0 vers celui qui regarde, face N / 4 vers le haut."""
    with o.tourne(M.rot_xyz([0, 0, ang]), C):
        o.rond(C, (-1, 0, 0), [(R, demi), (R, -demi)], N, corps, avant=(0, 0, 1), D=D, rond=0.0)
        for s in (1, -1):
            bout_rond(o, (C[0] + s * demi, C[1], C[2]), (s, 0, 0), R, N, bout, D=D)


def anses(o, p, C, ang, R, x, h=1.25, larg=0.62, z=0.35):
    """Deux poignées réunies au-dessus du sac par un manchon."""
    def sg(T): T.fond(p["sangle"]); T.cotes("s" if T.w > T.h_ else "t", 1, 0.10); T.ombre_bord(0.15, 0.08)
    def man(T): plastique(T, p["boucle"], 55, 0.3); T.ombre_bord(0.18, 0.12); [T.mettre(T.rect(q, 0, q + 0.1, T.h_), "#000000", 0.35) for q in np.arange(0.4, T.w - 0.3, 0.35)]
    with o.tourne(M.rot_xyz([0, 0, ang]), C):
        y = C[1] + R * 0.96; Z = C[2]
        for s in (-1, 1):
            a, b = (C[0] - x - larg, C[0] - x) if s < 0 else (C[0] + x, C[0] + x + larg)
            o.boite((a, y, Z - z), (b, y + h, Z + z), {"sud": (sg, {"cle": "an1"}), "nord": (sg, {"cle": "an1"}), "est": (sg, {"cle": "an2"}), "ouest": (sg, {"cle": "an2"})}, rond=0.05)
        o.boite((C[0] - x - larg, y + h - 0.05, Z - z), (C[0] + x + larg, y + h + 0.28, Z + z), {"sud": (sg, {"cle": "an3"}), "nord": (sg, {"cle": "an3"}), "haut": (sg, {"cle": "an4"}), "bas": (sg, {"cle": "an4"})}, rond=0.06)
        o.boite((C[0] - 1.05, y + h - 0.13, Z - z - 0.10), (C[0] + 1.05, y + h + 0.36, Z + z + 0.10), {"sud": (man, {"cle": "ma1"}), "nord": (man, {"cle": "ma1"}), "haut": (man, {"cle": "ma2"})}, rond=0.1)


def bandouliere():
    """Sac de sport porté en bandoulière : polochon à bouts renforcés, zip, deux sangles, épaulière."""
    o = Sac("sports_bag", D=11.0); p = o.p; C, ang, R, demi = (7.3, -1.9, 10.95), -17.0, 2.55, 5.9

    def corps(T, i, k):
        """t suit la longueur du sac, s fait le tour ; k = 0 face visible, vers le haut quand k augmente."""
        tissu(T, p, 5, 0.10); u = T.t                                         # 0 : bout droit
        for a, b in ((-1, 1.75), (T.h_ - 1.75, 99)):                            # bouts renforcés
            d = T.rect(-9, a, 9, b); tm = T.m(d); T.mettre(d, p["renfort"], tissu=True)
        for y in (1.75, T.h_ - 1.75): T.mettre(np.abs(T.t - y) - 0.10, p["biais"], haut=0.06, rond=0.06); piqure(T, p, [(-0.1, y + 0.28), (T.w + 0.1, y + 0.28)])
        if k == 3: zip_(T, p, 1.9, T.h_ - 1.9, T.w / 2, vertical=True); curseur(T, p, T.w / 2, 2.5)
        for y in (3.55, T.h_ - 3.55): sangle(T, p, -9, y - 0.42, 9, y + 0.42, 0.14)
        if k in (0, 1, 15):                                                    # bande claire sur le flanc, d'un seul tenant
            x = T.s - T.w / 2 + {0: 0.0, 1: T.w, 15: -T.w}[k]
            cl = "#f0eee6" if p["c"] not in ("white", "snow", "yellow") else "#2b2e33"
            d = np.maximum(np.abs(x + 0.10) - 0.30, np.abs(T.t - T.h_ / 2) - 1.55); T.mettre(d, cl, haut=0.02)
            d = np.maximum(np.abs(x - 0.72) - 0.12, np.abs(T.t - T.h_ / 2) - 1.55); T.mettre(d, cl, haut=0.02)
    def bout(T):
        tissu(T, p, 6, 0.10, renfort=True); r = T.w / 2; T.mettre(np.abs(T.disque(r, r, r - 0.30)) - 0.11, p["biais"], haut=0.08, rond=0.08)
        T.couture([(r + (r - 0.62) * math.cos(a), r + (r - 0.62) * math.sin(a)) for a in np.arange(16) * math.pi / 8], p["fil"], ferme=True, pas=0.34, force=0.7)
        sangle(T, p, r - 0.42, 0.55, r + 0.42, 2 * r - 0.55, 0.14)
        T.mettre(np.abs(T.disque(r, r, 0.52)) - 0.13, "#c3c9cf", haut=0.12, rond=0.1, brillant=0.6)
    polochon(o, p, C, ang, R, demi, 16, corps, bout, 11)
    anses(o, p, C, ang, R, 1.5)
    bandeau_corps(o, p, (2.15, 1.9, 10.6), (12.75, -2.6, 9.9))
    return o


def bandeau_corps(o, p, gauche, droite, larg=1.25):
    """Bandoulière : du bout gauche du sac à l'épaule gauche, en travers de la poitrine, sous le bras droit, jusqu'au bout droit."""
    def pad(T): tissu(T, p, 61, 0.06); bord(T, p, 0.24); sangle(T, p, T.w / 2 - 0.36, 0, T.w / 2 + 0.36, T.h_, 0.1)
    def reg(T): T.fond(p["sangle"]); T.cotes("t", 1, 0.10); T.ombre_bord(0.18, 0.08, "gd"); boucle(T, p, T.w / 2, T.h_ * 0.30, T.w * 0.98, 1.0)
    e1, e2 = (4.25, 9.28, 8.35), (4.75, 9.28, 3.80); c1, c2 = (4.75, 9.30, 3.80), (12.0, 1.9, 3.80)
    ruban(o, p, gauche, e1, (0, 0.45, 1), larg, 0.26, faces="sud nord est ouest", cle="b1")
    ruban(o, p, (4.22, 9.36, 8.75), (4.78, 9.36, 3.62), (0, 1, 0), larg + 0.55, 0.42, pad, faces="sud est ouest haut bas", cle="b2", D=11)
    ruban(o, p, c1, c2, (0, 0, -1), larg, 0.26, reg, faces="sud est ouest", cle="b3")
    ruban(o, p, (11.98, 2.35, 3.72), (droite[0] - 0.35, droite[1], droite[2]), (1, 0, 0), larg, 0.26, faces="sud nord est ouest", cle="b4")


# ------------------------------------------------------------------------------------------------ 4. sac de sport militaire
def sport_militaire():
    """Grand sac polochon de l'armée, en travers du dos : toile, deux sangles à boucles, porte-étiquette, numéro au pochoir."""
    o = Sac("military_sport_bag", D=9.6); p = o.p; C, ang, R, demi = (7.8, 4.9, 11.05), -22.5, 3.05, 9.9

    def corps(T, i, k):
        tissu(T, p, 5, 0.14); H = T.h_
        for a, b in ((-1, 1.9), (H - 1.9, 99)): T.mettre(T.rect(-9, a, 9, b), p["renfort"], tissu=True)
        for y in (1.9, H - 1.9): T.mettre(np.abs(T.t - y) - 0.12, p["biais"], haut=0.06, rond=0.06)
        for y in (2.35, H - 2.35, H / 2 - 4.0, H / 2 + 4.0): piqure(T, p, [(-0.1, y), (T.w + 0.1, y)])
        if k == 3: zip_(T, p, 2.3, H - 2.3, T.w / 2, vertical=True, larg=0.5); curseur(T, p, T.w / 2, 3.2)
        for y in (5.3, H - 5.3):
            sangle(T, p, -9, y - 0.52, 9, y + 0.52, 0.16)
            if k == 0: boucle(T, p, T.w / 2, y, T.w * 0.98, 1.15, True)
        if k in (0, 1, 2, 14, 15):
            x = T.s - T.w / 2 + {0: 0.0, 1: T.w, 2: 2 * T.w, 15: -T.w, 14: -2 * T.w}[k]         # hauteur déroulée : 0 au milieu, positif vers le haut
            y = T.t - H / 2; cl = "#e9e6da" if p["c"] not in ("white", "snow", "yellow", "pink") else "#2b2e33"
            # texte au pochoir le long du sac : lu de gauche à droite, « vers le haut » = x croissant
            texte_long(T, "07", y, 0.72 - x, 1.50, cl, 0.82); texte_long(T, "FIELD BAG", y, -0.86 - x, 0.62, cl, 0.82)
    def bout(T):
        tissu(T, p, 6, 0.12, renfort=True); r = T.w / 2; T.mettre(np.abs(T.disque(r, r, r - 0.34)) - 0.13, p["biais"], haut=0.08, rond=0.08)
        sangle(T, p, 0.7, r - 0.45, 2 * r - 0.7, r + 0.45, 0.16); T.vis(1.15, r, 0.2, "#aab0b6"); T.vis(2 * r - 1.15, r, 0.2, "#aab0b6")
    polochon(o, p, C, ang, R, demi, 16, corps, bout, 9.6)
    anses(o, p, C, ang, R, 2.4, h=1.1, larg=0.75, z=0.42)
    with o.bretelle(): bandeau_corps(o, p, (2.4, 6.6, 9.4), (12.7, 0.4, 9.2), larg=1.4)
    return o


def texte_long(T, txt, x, y, haut, coul, force=1.0):
    """Texte sur une surface déroulée : x vers la droite, y vers le bas (unités), centré sur 0."""
    k = 48; ft = ImageFont.truetype(GRAS, int(round(haut * k / 0.70))); bb = ft.getbbox(txt); w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, font=ft, fill=255); A = np.asarray(im, float) / 255
    u, v = x * k + w / 2, y * k + h / 2; ok = (u >= 0) & (u < w - 1) & (v >= 0) & (v < h - 1)
    q = np.where(ok, A[np.clip(v.astype(int), 0, h - 1), np.clip(u.astype(int), 0, w - 1)], 0) * force * (0.86 + 0.14 * bruit3(T.P, 4, 71, 2))
    T.c = mel(T.c, hexa(coul), q); T.tis *= 1 - np.clip(q * 1.4, 0, 1)


# ------------------------------------------------------------------------------------------------ 5. étui de tireur
def etui():
    """Fourreau pour fusil de précision : long étui matelassé, trois sangles, deux poches à chargeurs, poche longue, poignée sur le côté."""
    o = Sac("sniper_case", D=9.4); p = o.p; C, ang = (7.4, 9.0, 10.0), -22.5; w, h = 2.85, 12.3

    def cote(T):
        tissu(T, p, 5); zip_(T, p, 0.8, T.h_ - 0.8, T.w * 0.36, vertical=True, larg=0.46); curseur(T, p, T.w * 0.36, 2.2)
        for y in (4.3, 12.3, 20.4): sangle(T, p, 0, y - 0.48, T.w, y + 0.48, 0.14)
        T.ombre_bord(0.10, 0.6)
    def face(T):
        tissu(T, p, 6, 0.12); bord(T, p, 0.34)
        for y in (4.3, 12.3, 20.4): sangle(T, p, 0, y - 0.48, T.w, y + 0.48, 0.14)
        T.ombre_bord(0.08, 0.8)
    def bt(T): tissu(T, p, 7, renfort=True); bord(T, p, 0.3)
    with o.tourne(M.rot_xyz([0, 0, ang]), C):
        x0, x1, y0, y1 = C[0] - w, C[0] + w, C[1] - h, C[1] + h
        o.boite((x0, y0, 8.45), (x1, y1, 11.3), {"sud": (face, {"D": 7.5}), "est": (cote, {"cle": "cote"}), "ouest": (cote, {"cle": "cote"}), "haut": bt, "bas": bt, "nord": (matelas(p), {"D": 4})}, rond=0.5, relief=1.0)
        # embouts renforcés
        def emb(T): tissu(T, p, 8, renfort=True); bord(T, p, 0.28, "hb"); piqure(T, p, [(0.3, T.h_ / 2), (T.w - 0.3, T.h_ / 2)])
        for a, b in ((y0 - 0.12, y0 + 2.1), (y1 - 2.1, y1 + 0.12)):
            o.boite((x0 - 0.12, a, 8.38), (x1 + 0.12, b, 11.42), {"sud": (emb, {"cle": "emb"}), "est": (emb, {"cle": "emc"}), "ouest": (emb, {"cle": "emc"}), "haut": (bt, {"cle": "emh", "D": 6}), "bas": (bt, {"cle": "emh", "D": 6})}, rond=0.42, relief=1.0)
        # poches à chargeurs : rabat, sangle et boucle
        def poche(T):
            tissu(T, p, 9, 0.12); bord(T, p, 0.26); r = T.h_ * 0.42
            T.mettre(T.rect(0.18, 0.12, T.w - 0.18, r, 0.25), p["renfort"], haut=0.14, rond=0.2, tissu=True); T.c *= (1 - 0.35 * np.exp(-np.maximum(T.t - r, 0) / 0.16) * (T.t > r))[..., None]
            piqure(T, p, [(0.45, r - 0.25), (T.w - 0.45, r - 0.25)])
            for x in (T.w * 0.28, T.w * 0.72): sangle(T, p, x - 0.32, 0.12, x + 0.32, r + 1.0, 0.13); boucle(T, p, x, r + 0.25, 0.92, 0.95)
        pc = lambda T: (tissu(T, p, 10, 0.08), T.ombre_bord(0.14, 0.3))
        for y in (C[1] - 9.9, C[1] + 4.2):
            o.boite((x0 + 0.35, y, 11.3), (x1 - 0.35, y + 4.6, 13.0), {"sud": (poche, {"cle": None}), "est": (pc, {"cle": "pc"}), "ouest": (pc, {"cle": "pc"}), "haut": (pc, {"cle": "ph"}), "bas": (pc, {"cle": "ph"})}, rond=0.36, relief=1.0)
        # poche longue au milieu : MOLLE et zip
        def longue(T):
            tissu(T, p, 11, 0.10); bord(T, p, 0.26); zip_(T, p, 0.5, T.w - 0.5, 0.85); curseur(T, p, T.w - 1.0, 0.85); molle(T, p, 0.55, T.w - 0.55, (2.35, 3.6, 4.85), ep=0.62, pas=1.1)
        o.boite((x0 + 0.35, C[1] - 4.7, 11.3), (x1 - 0.35, C[1] + 1.6, 12.2), {"sud": longue, "est": (pc, {"cle": "lc"}), "ouest": (pc, {"cle": "lc"}), "haut": (pc, {"cle": "ph2"}), "bas": (pc, {"cle": "ph2"})}, rond=0.3, relief=1.0)
        # poignée de portage sur le côté
        def sg(T): T.fond(p["sangle"]); T.cotes("t" if T.h_ > T.w else "s", 1, 0.10); T.ombre_bord(0.15, 0.08)
        for y in (C[1] - 2.2, C[1] + 1.6):
            o.boite((x1, y, 9.44), (x1 + 0.95, y + 0.6, 10.06), {"sud": (sg, {"cle": "p1"}), "nord": (sg, {"cle": "p1"}), "haut": (sg, {"cle": "p2"}), "bas": (sg, {"cle": "p2"})}, rond=0.04)
        o.boite((x1 + 0.80, C[1] - 2.24, 9.4), (x1 + 1.12, C[1] + 2.24, 10.1), {"est": (sg, {"cle": "p3"}), "ouest": (sg, {"cle": "p3"}), "sud": (sg, {"cle": "p4"}), "nord": (sg, {"cle": "p4"}), "haut": (sg, {"cle": "p5"}), "bas": (sg, {"cle": "p5"})}, rond=0.05)
    with o.bretelle(): bretelles(o, p, z_dos=8.2)
    return o


# ------------------------------------------------------------------------------------------------ 6. grand sac militaire camouflé
def montagne():
    """Grand sac de l'armée, 80 litres : corps haut, rabat, deux poches droites à boucles, MOLLE, longues poches de côté, tapis roulé sur le dessus."""
    o = Sac("mountain", D=9.8); p = o.p

    def cote(T):
        tissu(T, p, 5); T.ombre_bord(0.12, 0.8, "hb")
        for y in (1.6, 8.6): sangle(T, p, 0, y - 0.38, T.w, y + 0.38, 0.12); boucle(T, p, T.w * 0.5, y, 1.1, 0.9, True)
    def face(T): tissu(T, p, 6); bord(T, p, 0.30, "gd"); molle(T, p, 1.1, T.w - 1.1, (1.0, 2.15, 3.3), pas=1.3)
    def fond_(T): tissu(T, p, 7, renfort=True); bord(T, p, 0.3)
    o.boite((3.6, -1.9, 8.0), (12.4, 8.75, 12.5), {"sud": (face, {"D": 9.8}), "est": (cote, {"cle": "cote"}), "ouest": (cote, {"cle": "cote"}), "bas": (fond_, {"D": 5}), "nord": (matelas(p), {"D": 4}), "haut": (fond_, {"D": 4})}, rond=0.45, relief=1.0)
    # rabat, derrière la tête
    def dessus(T): tissu(T, p, 8, 0.12); bord(T, p, 0.34); zip_(T, p, 0.9, T.w - 0.9, T.h_ * 0.62); curseur(T, p, 1.5, T.h_ * 0.62)
    def dr(T):
        tissu(T, p, 9, 0.08); bord(T, p, 0.30, "hb")
        for x in (2.0, T.w - 2.0): sangle(T, p, x - 0.38, 0, x + 0.38, T.h_, 0.12); boucle(T, p, x, T.h_ * 0.55, 1.0, 1.05)
    dc = lambda T: (tissu(T, p, 10, 0.08), bord(T, p, 0.30, "hb"))
    o.boite((3.35, 8.35, 9.95), (12.65, 10.75, 13.15), {"haut": (dessus, {"tour": 2}), "sud": dr, "est": (dc, {"cle": "dc"}), "ouest": (dc, {"cle": "dc"}), "bas": (fond_, {"D": 4}), "nord": (fond_, {"D": 4})}, rond=0.42, relief=1.0)
    # deux grandes poches droites
    def poche(T):
        tissu(T, p, 11, 0.13); bord(T, p, 0.28); r = T.h_ * 0.34
        T.h += 0.16 * lisse(0, 0.2, -T.rect(0.16, 0.10, T.w - 0.16, r, 0.3)); T.c *= (1 - 0.42 * np.exp(-np.maximum(T.t - r, 0) / 0.18) * (T.t > r))[..., None]
        piqure(T, p, [(0.45, r - 0.28), (T.w - 0.45, r - 0.28)]); x = T.w / 2; sangle(T, p, x - 0.38, 0.1, x + 0.38, r + 1.35, 0.13); boucle(T, p, x, r + 0.45, 1.08, 1.12)
        molle(T, p, 0.5, T.w - 0.5, (T.h_ - 1.35,), ep=0.6, pas=1.0)
    pc = lambda T: (tissu(T, p, 12, 0.10), T.ombre_bord(0.14, 0.3))
    for a, b in ((3.95, 7.75), (8.25, 12.05)):
        o.boite((a, -1.7, 12.5), (b, 4.2, 14.25), {"sud": poche, "est": (pc, {"cle": "pc"}), "ouest": (pc, {"cle": "pc"}), "haut": (pc, {"cle": "ph"}), "bas": (fond_, {"cle": "pb", "D": 5})}, rond=0.40, relief=1.0)
    # longues poches de côté
    def lat(T): tissu(T, p, 13, 0.12); bord(T, p, 0.28, "h"); sangle(T, p, 0, 2.2, T.w, 2.95, 0.12); boucle(T, p, T.w / 2, 2.57, 1.05, 0.9, True); piqure(T, p, [(0.2, T.h_ - 1.4), (T.w - 0.2, T.h_ - 1.4)])
    lf = lambda T: (tissu(T, p, 14, 0.08), T.ombre_bord(0.12, 0.3))
    for s, a, b in ((-1, 2.2, 3.6), (1, 12.4, 13.8)):
        ext = "ouest" if s < 0 else "est"
        o.boite((a, -1.6, 8.7), (b, 5.9, 11.9), {ext: (lat, {"cle": "lat"}), "sud": (lf, {"cle": "lf"}), "nord": (lf, {"cle": "lf"}), "haut": (lf, {"cle": "lh", "D": 6}), "bas": (fond_, {"cle": "lb", "D": 4})}, rond=0.34, relief=1.0)
    # tapis roulé, sanglé sur le rabat
    def tapis(T, i, k):
        T.fond(p["tapis"]); T.grain(0.08, 2.2, 18, 3); T.h += 0.02 * np.sin(T.t * 5.2); T.trame(0.03)
        for y in (2.6, T.h_ - 2.6): sangle(T, p, -9, y - 0.36, 9, y + 0.36, 0.14)
    def tranche(T): spirale(T, 1.25, 4.5, p["tapis"], "#%02x%02x%02x" % tuple(int(v * 255) for v in hexa(p["tapis"]) * 0.42), 0.12); T.tis[:] = 0
    o.rond((8, 11.95, 11.6), (1, 0, 0), [(1.30, 4.9), (1.30, -4.9)], 12, tapis, avant=(0, 1, 0), D=8.5)
    for s in (1, -1): bout_rond(o, (8 + s * 4.9, 11.95, 11.6), (s, 0, 0), 1.30, 12, tranche, D=8.5, avant=(0, 1, 0))
    with o.bretelle(): bretelles(o, p)
    poignee(o, p, 6.9, 9.1, 8.72, 8.3, 8.8)
    return o
