"""Petites pièces communes aux objets d'industrie, de port, de jardin et de camp (nouvelle île) : tubes, câbles, brides, volants, voyants, plaques.
Formes et peinture : l'atelier des meubles (modules/monde/outils/meubles). Même repère : x à droite, y en haut, z vers celui qui regarde, en points."""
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
    q.__name__ = getattr(p, "__name__", "q"); return _cylindre(self, C, axe, profil, N, q, **k)


Meuble.cylindre = _rond
_ajoute = Meuble._ajoute


def _ajoute_a_moi(self, f, cle, *a, **k):
    """Une clé d'image ne vaut que dans son objet (ou dans sa pièce répétée) : deux objets d'une même planche ne se mélangent jamais."""
    return _ajoute(self, f, (self._piece or self.nom, cle) if cle is not None else None, *a, **k)


Meuble._ajoute = _ajoute_a_moi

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
