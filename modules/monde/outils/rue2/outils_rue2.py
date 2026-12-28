"""Petites pièces communes aux objets d'industrie, de port, de jardin et de camp (nouvelle île) : tubes, câbles, brides, volants, voyants, plaques.
Formes et peinture : l'atelier des meubles (modules/monde/outils/meubles). Même repère : x à droite, y en haut, z vers celui qui regarde, en points."""
import contextlib
import math
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent / "meubles")]
from atelier_meubles import *  # noqa: E402,F401,F403
from matieres import *  # noqa: E402,F401,F403

_cylindre = Meuble.cylindre


def _rond(self, C, axe, profil, N, p, **k):
    """Objets tournés : pas d'usure ni d'ombre le long des arêtes entre deux côtés (ce ne sont pas de vraies arêtes)."""
    def q(T): T.ang = 0; p(T)
    s = getattr(self, "sobre", None)
    if s: r = max(a for a, _ in profil); N = min(N, s[0] if r < 0.42 else s[1] if r < 1.0 else s[2] if r < 2.3 else s[3])      # objet posé en nombre : tubes fins à trois ou quatre côtés
    q.__name__ = getattr(p, "__name__", "q"); return _cylindre(self, C, axe, profil, N, q, **k)


Meuble.cylindre = _rond
_ajoute = Meuble._ajoute


def _ajoute_a_moi(self, f, cle, *a, **k):
    """Une clé d'image ne vaut que dans son objet (ou dans sa pièce répétée) : deux objets d'une même planche ne se mélangent jamais."""
    return _ajoute(self, f, (self._piece or self.images or self.nom, cle) if cle is not None else None, *a, **k)


Meuble._ajoute = _ajoute_a_moi

# les faces ajourées (vitres, feuillages, grilles) ne font pas d'ombre pleine sur ce qui est derrière elles
import atelier_meubles as _atelier  # noqa: E402

_ombres_pleines = _atelier._ombres
_atelier._ombres = lambda m, recoit, porte, dirs, taille: _ombres_pleines(m, recoit, [f for f in porte if not getattr(f, "ajouree", False)] or porte, dirs, taille)


def ajouree(f):
    """Marque une face ajourée : pas d'ombre portée."""
    f.ajouree = True; return f


# ------------------------------------------------------------------------------------------------ conteneurs fouillés (28/12)
# Un conteneur fouillé reste ouvert jusqu'à son remplissage (état « fouille » du bloc, module loot) : il lui faut un second modèle, « nom_ouvert ».
# Le même programme monte les deux : o.ouvert dit lequel. Tout est monté dans les deux cas, dans le même ordre (les images se partagent par leur rang) :
# les faces montées sous « with o.si_ferme(): » ne restent que dans le modèle fermé, celles sous « with o.si_ouvert(): » que dans l'ouvert ; une pièce
# qui bouge garde ses images (o.ouv(angle fermé, angle ouvert)). Une face peinte autrement dans les deux états se monte deux fois, une sous chacun.
OUVRABLES = {}                                                                                                  # conteneur -> son modèle ouvert
Meuble.ouvert, Meuble.images = False, None


def _cle_partagee(self):
    self._n += 1; return (self._piece or self.images or self.nom, self._n)


Meuble._cle = _cle_partagee


@contextlib.contextmanager
def _si(self, etat):
    n = len(self.faces); yield
    if self.ouvert != etat: del self.faces[n:]


Meuble.si_ferme = lambda self: _si(self, False)
Meuble.si_ouvert = lambda self: _si(self, True)
Meuble.ouv = lambda self, ferme, ouvert: ouvert if self.ouvert else ferme


def ouvrable(nom, cases=(1, 1, 1), **k):
    """Comme « meuble », pour un conteneur qui a une partie à ouvrir : déclare aussi « nom_ouvert », monté par la même fonction avec o.ouvert vrai."""
    def deco(fn):
        def monter(etat):
            def f():
                o = Meuble(nom + "_ouvert" if etat else nom, cases, **k); o.ouvert, o.images = etat, nom; fn(o); return o
            return f
        FACES[nom], FACES[nom + "_ouvert"] = monter(False), monter(True); OUVRABLES[nom] = nom + "_ouvert"; return FACES[nom]
    return deco


def fond_fouille(coul="#1c1b19", g=1, restes=3, papier="#b9b29c"):
    """Fond d'un conteneur qui vient d'être vidé : sombre, poussière dans les coins, deux ou trois restes sans valeur (papier, ficelle)."""
    def f(T):
        T.fond(coul); T.grain(0.10, 2.2, g, 3); q = bruit3(T.P, 0.45, g + 1, 3); T.c *= (0.80 + 0.45 * q)[..., None]; b = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.c = mel(T.c, hexa("#6b6455"), 0.38 * lisse(1.3, 0.0, b + 1.2 * (q - 0.5)))
        a = np.random.default_rng(g)
        for i in range(restes if min(T.w, T.h_) > 2.2 else 0):
            x, y, t = a.uniform(1.0, T.w - 1.0), a.uniform(0.8, T.h_ - 0.8), a.uniform(0, 3.1); l, h = a.uniform(0.5, 1.1), a.uniform(0.3, 0.6); u, w = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t)
            T.mettre(np.maximum(np.abs(u) - l, np.abs(w) - h), (papier, "#8a7a58", "#6f6a5c")[i % 3], 0.85, haut=0.05)
    return f


def caisse_vide(o, x0, x1, z0, z1, y0, y1, p, e=0.4, D=2.6, fond=None, g=1, bord=True, faces="agdr", ombre=0.6, Db=4.0):
    """Dedans d'une caisse ouverte par le dessus, vide : tranche du bord (un cadre percé), quatre parois vues de l'intérieur (peintre p, dans l'ombre) et le fond."""
    if bord:
        def cadre(T): p(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(e, e, T.w - e, T.h_ - e), 0.1))
        ajouree(o.plan([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], cadre, D=Db))
    def paroi(T): p(T); T.c *= ombre * (0.72 + 0.28 * lisse(T.h_, 0.0, T.t))[..., None]
    n = len(o.faces); o.boite((x0 + e, y0, z0 + e), (x1 - e, y1 - 0.02, z1 - e), (paroi, {"ao": 0.5}), faces, D=D, rond=0.0)
    for f in o.faces[n:]: f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n
    o.plan([(x0 + e, y0, z0 + e), (x1 - e, y0, z0 + e), (x1 - e, y0, z1 - e), (x0 + e, y0, z1 - e)], fond or fond_fouille(g=g), D=D + 0.6, ao=0.5)


def tourner(F, pivot, rx=0, ry=0, rz=0):
    """Tourne des faces déjà montées autour de « pivot » (couvercle ou porte d'un conteneur fouillé) : leurs images ne changent pas."""
    R, pv = _atelier.rot(rx, ry, rz), np.asarray(pivot, float)
    for f in F:
        f.tl = R @ (f.tl - pv) + pv; f.eu, f.ev, f.n = R @ f.eu, R @ f.ev, R @ f.n
        if getattr(f, "exact", None) is not None: f.exact = (f.exact - pv) @ R.T + pv


def a_soi(o, *F):
    """Dans le modèle ouvert, ces faces reçoivent leurs propres images : leurs ombres sont recalculées sans ce qui est parti (sinon l'ombre d'un objet retiré y reste peinte)."""
    for f in F if o.ouvert else ():
        if f is not None and f.cle is not None: f.cle = (o.nom, f.cle[1])


@contextlib.contextmanager
def _refait(self):
    """Ce qui est monté ici (un couvercle, une porte qui bouge) reçoit ses propres images dans le modèle ouvert : voir « a_soi »."""
    n = len(self.faces); yield; a_soi(self, *self.faces[n:])


Meuble.refait = _refait


@contextlib.contextmanager
def _pivote(self, pivot, rx=0, ry=0, rz=0):
    """Porte ou couvercle fermé d'un conteneur : fouillé, tout ce qui est monté ici tourne autour de « pivot » (dans le repère en cours) et reçoit ses propres images."""
    n = len(self.faces); yield
    if self.ouvert: tourner(self.faces[n:], pivot, rx, ry, rz); a_soi(self, *self.faces[n:])


Meuble.pivote = _pivote


def creux(o, x0, x1, z0, z1, y, c, parois, dedans, D=4.6, ao=0.4, plus=2.6, fond=None, g=1, Dp=2.2):
    """Dedans d'une caisse ouverte par le dessus : quatre parois sur « c » de profondeur et, au fond, ce qu'elle contient (peintre « dedans »).
    Conteneur fouillé : parois plus profondes de « plus », fond vide (deux ou trois restes)."""
    cr = o.ouv(c, c + plus); n = len(o.faces); o.boite((x0, y - cr, z0), (x1, y, z1), (parois, {"ao": 0.6}), "agdr", D=Dp)
    for f in o.faces[n:]: f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n
    pl = [(x0, y - cr, z0), (x1, y - cr, z0), (x1, y - cr, z1), (x0, y - cr, z1)]
    with o.si_ferme(): o.plan(pl, dedans, D=D, ao=ao)
    with o.si_ouvert(): o.plan(pl, fond or fond_fouille(g=g), D=3.2, ao=0.5)


def couvercle_leve(o, dessus, x0, x1, z0, z1, y, p, angle=-66, creux=3.0, fond=None, g=1, e=0.45, D=2.2, bord=True, dessous=None):
    """Caisse fermée dont le couvercle est sa face du dessus (« dessus », rendue par o.boite) : conteneur fouillé, cette face se lève autour de son arête arrière, on voit
    son dessous et la caisse vide (parois, fond, deux ou trois restes). À appeler juste après la boîte ; ce qui est posé sur le couvercle se monte sous « o.si_ferme() »."""
    with o.si_ouvert():
        caisse_vide(o, x0, x1, z0, z1, max(y - creux, 0.4), y, p, e, D, fond or fond_fouille(g=g), bord=bord)
        d = o.plan([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], dessous or (lambda T: (p(T), setattr(T, "c", T.c * 0.8))), D=D)
        if o.ouvert: tourner([dessus, d], (0, y, z0), rx=angle); a_soi(o, dessus)


GRIS_CLAIR, GRIS, ANTHRA, NOIR = "#a9aca6", "#83898a", "#3a3e42", "#1d1f21"
KAKI, KAKI_CLAIR, ROUGE, JAUNE, BLEU = "#5b5f47", "#77795c", "#9c2f26", "#c99a2c", "#34556e"


def caoutchouc(T, coul="#1c1d1f", g=1):
    T.fond(coul); voile(T, 0.10, g); T.grain(0.05, 7, g + 1, 2); T.b += 0.05


def fonte(T, coul="#4b4f51", g=1, rouille=0.25):
    """Fonte ou acier brut : gros grain, un peu de rouille dans les creux."""
    T.fond(coul); voile(T, 0.16, g, 0.3); T.grain(0.07, 5, g + 1, 3)
    if rouille: T.c = mel(T.c, hexa("#6e4526"), rouille * lisse(0.52, 0.80, bruit3(T.P, 0.55, g + 2, 4)))
    T.b += 0.08


def peinture(T, coul, g=1, rouille=0.35, sale=0.12):
    """Acier peint dehors : arêtes écaillées sur la rouille, coulures brunes discrètes."""
    tole(T, coul, g, 0.0, sale=sale)
    if rouille:
        q = bruit3(P3(T.P[..., 0] * 1.4 + T.P[..., 2] * 1.4, T.P[..., 1] * 0.16, g), 1, g + 4, 3); T.c = mel(T.c, hexa("#7d5230"), 0.5 * rouille * lisse(0.62, 0.86, q))
        T.usure("#7a4a28", 0.85, 0.30 * rouille, g + 3, 1.1); T.usure("#a9a59b", 0.5, 0.10 * rouille, g + 5, 2.2)


def toile_jute(T, coul="#a08a60", g=1):
    """Toile de sac : trame, plis, poussière."""
    T.fond(coul); q = bruit3(T.P, (0.30, 0.45, 0.30), g, 3); T.h += 0.55 * q; T.c *= (0.82 + 0.34 * q)[..., None]; T.grain(0.08, 3.2, g + 1, 2); T.trame(0.025)


def corde_tex(T, coul="#a88f62", g=1, pas=0.7):
    """Cordage : torons en biais."""
    T.fond(coul); q = 0.5 + 0.5 * np.sin(2 * math.pi * (T.s + T.t * 0.9) / pas); T.h += 0.10 * q; T.c *= (0.70 + 0.42 * q)[..., None]; T.grain(0.06, 5, g, 2)


def sobre(o, *n, seuil=0.2, mur=False):
    """Objet posé en nombre : moins de côtés aux tubes et aux disques (rayon < 0,42 ; < 1 ; < 2,3 ; au-delà), et les faces jamais vues sont retirées à la fabrication."""
    o.sobre = n or (3, 4, 6, 8); o.elague = dict(seuil=seuil, mur=mur)


def tube(o, a, b, r, p, N=6, D=4, bouts="", cle=None, r1=None, **k):
    """Tube droit de a vers b ; bouts : « a », « b » ou les deux pour fermer ces extrémités."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a))
    o.cylindre(a, b - a, [(r1 if r1 is not None else r, L), (r, 0)], N, p, cle=cle, D=D, haut=p if "b" in bouts else None, bas=p if "a" in bouts else None, **k)


def fil(o, pts, r, p, N=4, D=3, cle=None):
    """Câble ou cordage le long d'une ligne brisée."""
    for a, b in zip(pts[:-1], pts[1:]): tube(o, a, b, r, p, N, D, cle=cle)


def courbe(a, b, creux, n=4):
    """Points d'un câble qui pend entre a et b."""
    a, b = np.asarray(a, float), np.asarray(b, float); return [tuple(a + (b - a) * t - np.array([0, 4 * creux * t * (1 - t), 0])) for t in np.linspace(0, 1, n + 1)]


def bride(o, C, axe, r, e, p, N=10, D=5, faces="hb", boulons=8):
    """Bride boulonnée : couronne épaisse de « e » le long de l'axe ; faces : « h » côté de l'axe, « b » de l'autre."""
    def rond(T):
        p(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, r * 0.70)) - 0.10, "#1a1c1d", 0.5, haut=-0.05, rond=0.05)
        for i in range(boulons):
            a = 2 * math.pi * (i + 0.5) / boulons; T.vis(T.w / 2 + r * 0.84 * math.cos(a), T.h_ / 2 + r * 0.84 * math.sin(a), r * 0.085, "#8b8a84")
    C, axe = np.asarray(C, float), np.asarray(axe, float)
    o.cylindre(C, axe, [(r, e), (r, 0)], N, p, D=D, cle=("bride", round(r * 10), round(e * 10), p.__name__), haut=rond if "h" in faces else None, bas=rond if "b" in faces else None)


def volant(o, C, r, p, N=10, ep=0.8, rayons=3, axe=(0, 0, 1)):
    """Volant de manœuvre, face à « axe » : la tranche de la jante à N côtés, et le dessin (jante, rayons, moyeu) percé, devant et derrière."""
    Z = np.asarray(axe, float) / np.linalg.norm(axe); C = np.asarray(C, float); A = np.array([0, 1.0, 0]) if abs(Z[1]) < 0.9 else np.array([1.0, 0, 0]); X = np.cross(A, Z); X /= np.linalg.norm(X); Y = np.cross(Z, X); R = r + ep / 2
    def dessin(T):
        p(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); j = np.abs(d - r) - ep * 0.62; m = d - r * 0.26; e = np.full(d.shape, 9.0)
        for i in range(rayons): a = 2 * math.pi * i / rayons - math.pi / 2; e = np.minimum(e, T.trait(T.w / 2, T.h_ / 2, T.w / 2 + r * math.cos(a), T.h_ / 2 + r * math.sin(a)) - ep * 0.40)
        k = np.minimum(np.minimum(j, m), e); T.a = np.where(k < 0, 1.0, 0.0); T.h += 0.5 * np.sqrt(np.clip(-k / (ep * 0.5), 0, 1)); T.mettre(d - r * 0.11, "#7c7b75", 1, haut=0.2, rond=0.2)
    with o.piece("volant%d_%d" % (round(r * 10), N)):
        for s in (1, -1):
            c = C + Z * s * ep * 0.45; q = [c - X * R * s + Y * R, c + X * R * s + Y * R, c + X * R * s - Y * R, c - X * R * s - Y * R]; o.plan(q, dessin, "face", 5)
        o.cylindre(C - Z * ep * 0.45, Z, [(R / math.cos(math.pi / N) * 0.985, ep * 0.9), (R / math.cos(math.pi / N) * 0.985, 0)], N, p, D=4, cle="tranche")


def voyant(T, x, y, r=0.42, coul="#58d060", allume=True):
    """Voyant rond peint : bague et lentille."""
    T.mettre(T.disque(x, y, r * 1.45), "#0f1011", 1, haut=0.04, rond=0.06)
    c = hexa(coul); T.mettre(T.disque(x, y, r), c if allume else c * 0.30, 1, haut=0.05, rond=r)
    if allume: T.mettre(T.disque(x - r * 0.25, y - r * 0.25, r * 0.38), mel(c, [1, 1, 1], 0.6), 0.9)


def cadran(T, x, y, r, a=0.6, fond="#e9e4d2"):
    """Cadran à aiguille."""
    T.mettre(T.disque(x, y, r * 1.18), "#141516", 1, haut=0.08, rond=0.10); T.mettre(T.disque(x, y, r), fond, 1, haut=-0.05, rond=0.05)
    for i in range(9):
        t = math.radians(220 - 32.5 * i); T.mettre(T.trait(x + r * 0.68 * math.cos(t), y - r * 0.68 * math.sin(t), x + r * 0.90 * math.cos(t), y - r * 0.90 * math.sin(t)) - r * 0.035, "#9c2f26" if i > 6 else "#26282a", 0.95)
    t = math.radians(220 - 260 * a); T.mettre(T.trait(x, y, x + r * 0.78 * math.cos(t), y - r * 0.78 * math.sin(t)) - r * 0.045, "#1a1b1c", 1); T.mettre(T.disque(x, y, r * 0.14), "#2a2c2e", 1)


def danger(T, x, y, h):
    """Triangle jaune « électricité »."""
    d = T.poly([(x, y - h * 0.62), (x + h * 0.62, y + h * 0.45), (x - h * 0.62, y + h * 0.45)]); T.mettre(d - h * 0.04, "#17181a", 1); T.mettre(d + h * 0.05, "#d9a520", 1)
    T.mettre(T.poly([(x + h * 0.08, y - h * 0.32), (x - h * 0.16, y + h * 0.10), (x, y + h * 0.08), (x - h * 0.08, y + h * 0.36), (x + h * 0.17, y - h * 0.04), (x + h * 0.02, y - h * 0.03)]), "#17181a", 1)


def plaque(T, x0, y0, x1, y1, g=1, fond="#c3c2ba"):
    """Plaque signalétique vissée."""
    T.mettre(T.rect(x0, y0, x1, y1, 0.08), fond, 1, haut=0.05, rond=0.05); lignes(T, x0 + 0.25, y0 + 0.2, x1 - 0.25, y1 - 0.15, max(0.34, (y1 - y0) / 6), "#3c4146", 0.8, g, 0.15, 0.05, 9)


def persiennes(T, x0, y0, x1, y1, pas=0.8, coul="#101112"):
    """Ouïes d'aération."""
    n = int((y1 - y0) / pas)
    for i in range(n): T.mettre(T.rect(x0, y0 + pas * i + pas * 0.30, x1, y0 + pas * i + pas * 0.72, 0.10), coul, 0.92, haut=-0.12, rond=0.08)


def rivets(T, m=0.5, pas=2.2, r=0.13, coul="#8f9290"):
    for x in np.linspace(m, T.w - m, max(2, int(round((T.w - 2 * m) / pas)) + 1)):
        for y in (m, T.h_ - m): T.mettre(T.disque(x, y, r), coul, 0.6, haut=0.06, rond=r)


def _bout_plat(self, C, n, r, N, p, cle, D):
    """Disque plat à N côtés tourné vers n."""
    n = np.asarray(n, float); C = np.asarray(C, float); A = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0]); A = A - n * (A @ n); A /= np.linalg.norm(A); B = np.cross(n, A)
    V = [C + (A * math.cos(2 * math.pi * (k - 0.5) / N) + B * math.sin(2 * math.pi * (k - 0.5) / N)) * r for k in range(N)]
    for i in range((N - 2) // 2 + (N % 2)):
        q = [V[i], V[i + 1], V[N - 2 - i], V[N - 1 - i]] if N - 2 - i > i + 1 else [V[i], V[i + 1], V[N - 1 - i], V[N - 1 - i]]
        self._bout(q, V, p, cle, D, n, A, C, r, False)


Meuble._bout_plat = _bout_plat


# ------------------------------------------------------------------------------------------------ rue : panneaux, verre, usure
def impacts(T, n=3, g=1, marge=1.6, r=0.28):
    """Impacts de balles : trou noir, collerette de métal nu, coulure de rouille."""
    a = np.random.default_rng(g)
    for _ in range(n):
        x, y = a.uniform(marge, T.w - marge), a.uniform(marge, T.h_ - marge); q = r * a.uniform(0.8, 1.3)
        T.mettre(np.maximum(np.abs(T.s - x) - q * 0.5, np.maximum(y - T.t, T.t - y - q * a.uniform(5, 9))), "#7a4a28", 0.45); T.mettre(T.disque(x, y, q * 1.7), "#a9a59b", 0.75); T.mettre(T.disque(x, y, q * 1.25), "#8a5a34", 0.6); T.mettre(T.disque(x, y, q * 0.8), "#0c0c0d", 1, haut=-0.1, rond=0.1)


def nom_efface(T, x0, y0, x1, y1, g=1, coul="#1d1e20", reste=0.55):
    """Nom de lieu devenu illisible : lettres mangées par le soleil et la rouille."""
    a = np.random.default_rng(g); av = T.c.copy(); h = (y1 - y0); x = x0
    while x < x1 - h * 0.5:
        l = h * a.uniform(0.55, 0.85); k = a.integers(4); m = x + l / 2
        for d in ([T.rect(x, y0, x + h * 0.2, y1), T.rect(x, y0, x + l, y0 + h * 0.2)], [T.rect(x, y0, x + h * 0.2, y1), T.rect(x + l - h * 0.2, y0, x + l, y1)], [np.abs(T.disque(m, (y0 + y1) / 2, h * 0.40)) - h * 0.10], [T.trait(x, y1, m, y0) - h * 0.1, T.trait(m, y0, x + l, y1) - h * 0.1])[k]: T.mettre(d, coul, 0.9)
        x += l + h * 0.22
        if a.random() < 0.12: x += h * 0.4
    q = lisse(1 - reste, 1 - reste + 0.12, bruit3(T.P, 0.55, g + 9, 4)); T.c = mel(T.c, av, 0.25 + 0.75 * q)


def bombe(T, pts, ep=0.7, coul="#17181a", g=1):
    """Trait à la bombe : bord flou, coulures."""
    a = np.random.default_rng(g); c = hexa(coul)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        d = T.trait(x0, y0, x1, y1); T.c = mel(T.c, c, 0.92 * lisse(ep * 0.72, ep * 0.36, d))
        if a.random() < 0.6: k = a.uniform(0.2, 0.9); x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k; T.c = mel(T.c, c, 0.85 * lisse(ep * 0.22, ep * 0.10, T.trait(x, y, x, y + a.uniform(1.0, 3.2))))


def vitre(T, etat=0, g=1, cadre=0.35, teinte="#b3c4c0"):
    """Vitre découpée (sans vraie transparence) : 0 entière (reflets et poussière), 1 étoilée, 2 brisée : il ne reste que des éclats le long du cadre."""
    a = np.random.default_rng(g); T.fond(teinte); T.c *= (0.86 + 0.24 * bruit3(T.P, 0.4, g, 3))[..., None]; b = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); al = b < cadre * 0.45
    if etat < 2:
        q = (T.s * 0.9 + T.t) ; pas = max(T.w, T.h_) * 0.62
        for k, e in ((0.30, 0.34), (0.42, 0.14), (0.78, 0.20)): al |= np.abs((q / pas) % 1 - k) * pas < e
        al |= (bruit3(T.P, 2.6, g + 3, 2) > 0.60 + 0.22 * np.clip((T.h_ - T.t) / 3.0, 0, 1)) & (T.t > T.h_ - 3.2)
        if etat == 1:
            cx, cy = T.w * a.uniform(0.35, 0.65), T.h_ * a.uniform(0.3, 0.6); m = np.zeros(T.s.shape, bool); an = np.sort(a.uniform(0, 2 * math.pi, 11))
            for i, t in enumerate(an):
                x, y, u = cx, cy, t
                for _ in range(5):
                    x1, y1 = x + math.cos(u) * T.w * 0.14, y + math.sin(u) * T.w * 0.14; m |= T.trait(x, y, x1, y1) < 0.11; x, y = x1, y1; u += a.uniform(-0.5, 0.5)
            for r in (0.7, 1.6, 2.8): m |= (np.abs(np.hypot(T.s - cx, T.t - cy) - r - 0.5 * np.sin(5 * np.arctan2(T.t - cy, T.s - cx))) < 0.10)
            T.c = np.where(m[..., None], hexa("#dfe9e6"), T.c); al |= m; al &= ~(np.hypot(T.s - cx, T.t - cy) < 0.45)
    else:
        for cote, L in (("h", T.w), ("b", T.w), ("g", T.h_), ("d", T.h_)):
            x = 0.0; u, v = (T.s, T.t if cote == "h" else T.h_ - T.t) if cote in "hb" else (T.t, T.s if cote == "g" else T.w - T.s)
            while x < L:
                l = a.uniform(1.2, 3.2); p = a.uniform(0.4, 0.36 * min(T.w, T.h_)) * (1.3 if cote == "b" else 0.8); m = x + l * a.uniform(0.2, 0.8)
                al |= (u > x) & (u < x + l) & (v < p * np.clip(np.minimum((u - x) / max(0.1, m - x), (x + l - u) / max(0.1, x + l - m)), 0, 1)); x += l
        T.c = np.where((~_dedans(al, 2))[..., None], hexa("#dce7e3"), T.c)
    T.a = np.where(al, 1.0, 0.0); T.b += 0.3


def _dedans(m, n):
    """Points à plus de n points du bord de la forme."""
    q = m.copy()
    for _ in range(n * SS): q &= np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)
    return q


def feuillage(T, g=1, tiges=26, verts=("#4e6b35", "#6c8142", "#3c552c"), fleurs=None, haut=1.0, sec=0.0, large=0.30, base=None):
    """Touffe découpée : tiges, feuilles, fleurs éventuelles ; pousse depuis le bas de la face."""
    a = np.random.default_rng(g); T.fond(verts[0]); T.a[:] = 0; H = T.h_; b0, b1 = base or (T.w * 0.12, T.w * 0.88)
    def pose(d, c): k = d < 0; T.c = np.where(k[..., None], hexa(c), T.c) if isinstance(c, str) else np.where(k[..., None], c, T.c); T.a = np.where(k, 1.0, T.a)
    for i in range(tiges):
        x0 = a.uniform(b0, b1); h = H * haut * a.uniform(0.45, 0.98); x1 = x0 + a.uniform(-0.28, 0.28) * T.w; x1 = float(np.clip(x1, 0.6, T.w - 0.6)); v = hexa("#8a7a4c") if a.random() < sec else hexa(verts[a.integers(len(verts))]); v = v * a.uniform(0.75, 1.2); xm, ym = (x0 * 0.7 + x1 * 0.3), H - h * 0.55
        pose(np.minimum(T.trait(x0, H, xm, ym), T.trait(xm, ym, x1, H - h)) - 0.10, v * 0.85)
        for k in (0.35, 0.55, 0.75, 0.95):
            x, y = (x0 + (xm - x0) * k * 1.8, H - h * k) if k < 0.55 else (xm + (x1 - xm) * (k - 0.55) / 0.45, H - h * k); t = a.uniform(-0.6, 0.6) + (0 if a.random() < 0.5 else math.pi); l = large * a.uniform(2.2, 4.6); u, w = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t)
            pose(np.hypot((u - l / 2) / (l / 2), w / large) - 1, v * a.uniform(0.9, 1.15))
        if fleurs and a.random() < 0.55:
            c = hexa(fleurs[a.integers(len(fleurs))])
            for _ in range(7): u, w = a.uniform(-0.75, 0.75), a.uniform(-0.55, 0.55); pose(T.disque(x1 + u, H - h + 0.6 + w, 0.27), c * a.uniform(0.7, 1.15))


def cuve_vide(o, haut, bas, p, fond=None, g=1, D=2.4, ombre=0.55):
    """Dedans d'une cuve à pans (glacière, bac) vidée : parois vues de l'intérieur entre les contours « haut » et « bas » (donnés comme pour le dehors), et le fond."""
    o.gaine([haut[::-1], bas[::-1]], lambda T: (p(T), setattr(T, "c", T.c * (ombre + 0.3 * lisse(T.h_, 0.0, T.t))[..., None])), D=D, ao=0.5); o.bouchon(bas[::-1], fond or fond_fouille(g=g), D=D + 0.8, ao=0.5)
