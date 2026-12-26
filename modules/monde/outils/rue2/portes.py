"""Portes de l'île : dix-sept portes à deux battants de haut (identifiants, états et place d'origine), et les images des portes et trappes de Minecraft posées sur la carte.

Repère : porte fermée vue de devant, battant de 16 x 32 points et 3 d'épaisseur (z de 0 à 3), poignée à gauche, gonds à droite ; t compte depuis le haut.
Chaque battant est coupé en deux moitiés (un bloc chacune) ; les deux côtés ont la même image, en miroir : la poignée reste au même bord."""
from outils_rue2 import *
from photos import bois, peinture, tole, fonte, acier, ecailler  # vraies matières (photos.py)  # noqa: E402

L_, H_, E_ = 16.0, 32.0, 3.0


# ------------------------------------------------------------------------------------------------ outils de peinture
def zone(T, d, p):
    """Peint « p » seulement là où d < 0."""
    c, h, b = T.c.copy(), T.h.copy(), T.b.copy(); p(T); k = T.m(d, 0.3)[..., None]; T.c = c * (1 - k) + T.c * k; k = k[..., 0]; T.h = h * (1 - k) + T.h * k; T.b = b * (1 - k) + T.b * k


def creux(T, x0, y0, x1, y1, prof=0.30, pente=0.55, filet=True):
    """Panneau en retrait, moulure autour : lumière en bas, ombre en haut."""
    d = T.rect(x0, y0, x1, y1); T.h -= prof * lisse(0, pente, -d); T.c *= (1 - 0.26 * np.exp(-np.maximum(T.t - y0, 0) / 0.5) * (d < 0) - 0.10 * np.exp(-np.maximum(T.s - x0, 0) / 0.5) * (d < 0))[..., None]
    if filet: T.mettre(np.abs(d) - 0.07, "#0c0a08", 0.45)


def bosse(T, x0, y0, x1, y1, haut=0.30, pente=0.7):
    """Plate-bande bombée au milieu d'un panneau."""
    T.h += haut * lisse(0, pente, -T.rect(x0, y0, x1, y1))


def ombre_sous(T, d, force=0.42, large=0.55, dx=0.25, dy=0.45):
    """Ombre portée d'une pièce posée sur le battant (d : distance à la pièce, fonction de s et t décalés)."""
    s, t = T.s, T.t; T.s, T.t = s - dx, t - dy; q = d(T); T.s, T.t = s, t; T.c *= (1 - force * lisse(large, -0.05, q))[..., None]


def crasse_porte(T, force=0.30, g=1, coul="#3a2c1c", main=True):
    """Traces de vie : bas du battant noirci par les pieds, halo de mains autour de la poignée."""
    q = bruit3(T.P, (0.55, 0.30, 0.55), g, 4); k = force * lisse(H_ - 6.0, H_, T.t + 3.2 * (q - 0.5)) * (0.45 + 0.75 * q)
    if main: k = np.maximum(k, force * 0.55 * lisse(4.6, 0.6, np.hypot((T.s - 2.6) * 1.1, (T.t - 16.6) * 0.75)) * (0.4 + 0.8 * q))
    T.c = mel(T.c, hexa(coul), np.clip(k, 0, 0.8))


def rouille(T, force=0.6, g=1, bas=0.6, seuil=0.56, coul="#7a4526", nu=None):
    """Rouille franche : plaques aux bords et en bas, coulures ; peu nombreuses."""
    q = bruit3(T.P, 0.55, g, 4); e = np.minimum(np.minimum(T.s, L_ - T.s), np.minimum(T.t, H_ - T.t)); k = lisse(seuil, seuil + 0.05, q - 0.10 * lisse(0.6, 3.0, e) + 0.10 * np.exp(-e / 0.7) + 0.10 * bas * lisse(H_ - 6, H_, T.t))
    f = bruit3(T.P, 2.6, g + 3, 3); T.h -= 0.10 * k; T.c = mel(T.c, mel(hexa(coul), hexa("#a0623a"), lisse(0.4, 0.7, f)) * (0.8 + 0.4 * f)[..., None], force * k)
    c = bruit3(P3(T.P[..., 0] * 1.6, T.P[..., 1] * 0.13, g), 1, g + 5, 3); T.c = mel(T.c, hexa("#8a5a38"), force * 0.40 * lisse(0.62, 0.84, c)); return k


def ecaille(T, dessous, force=1.0, g=1, seuil=0.60, bas=0.5):
    """Peinture partie par plaques : on voit la matière du dessous (peintre), bord franc et légère marche."""
    q = 0.65 * bruit3(T.P, (0.9, 0.32, 0.9), g, 4) + 0.35 * bruit3(T.P, 2.4, g + 1, 3); e = np.minimum(T.s, L_ - T.s); d = seuil - q - 0.06 * bas * lisse(H_ - 10, H_, T.t) - 0.05 * np.exp(-e / 0.7); zone(T, d * 10, dessous); T.h -= 0.10 * T.m(d * 10, 0.3) * force


def lames(T, n, clair, fonce, g, use=0.4, joint=0.16):
    """Lames de bois debout."""
    l = L_ / n; bois(T, clair, fonce, g, "t", l, 0.7, use); k = np.abs((T.s / l + 0.5) % 1 - 0.5) * l; T.mettre(np.where((T.s > l / 2) & (T.s < L_ - l / 2), k, 9) - joint / 2, "#0e0905", 0.72, haut=-0.22, rond=0.16)


def clous(T, xs, ys, r=0.42, coul="#54504a", clair=0.5):
    """Têtes de clous forgées, bombées, avec leur petite ombre."""
    for x in xs:
        for y in ys: T.c *= (1 - 0.45 * lisse(r * 1.7, r * 0.8, np.hypot(T.s - x - r * 0.35, T.t - y - r * 0.5)))[..., None]; T.mettre(T.disque(x, y, r), coul, 1, haut=r * 0.9, rond=r); T.mettre(T.disque(x - r * 0.3, y - r * 0.35, r * 0.36), "#e8e2d0", clair)


def ecrire(T, txt, x, y, h, coul, force=0.9):
    """Texte à sa place sur la porte entière (écrit seulement sur la moitié qui le porte)."""
    if -h < y - T.dec < 16 + h: T.texte(txt, x, y - T.dec, h, coul, force=force)


def rosace(T, x, y, w=1.5, h=4.6, coul="#8f9396", r=0.35, cle_=True, vis_=True):
    """Plaque de poignée et trou de serrure."""
    d = lambda T: T.rect(x - w / 2, y - h * 0.36, x + w / 2, y + h * 0.64, r); ombre_sous(T, d); T.mettre(d(T), coul, 1, haut=0.14, rond=0.18, brillant=0.4); T.c *= (1 + 0.10 * T.m(d(T)) * np.sin(T.t * 23))[..., None]
    if cle_: T.mettre(T.disque(x, y + h * 0.36, 0.24), "#0b0c0d", 1); T.mettre(T.rect(x - 0.10, y + h * 0.36, x + 0.10, y + h * 0.36 + 0.62), "#0b0c0d", 1)
    if vis_: [T.vis(x, q, 0.17, "#b9bcbd") for q in (y - h * 0.36 + 0.42, y + h * 0.64 - 0.42)]


def carreau(T, x0, y0, x1, y1, g=1, reflet=0.16, teinte="#aebfc0", bord=0.10, d=None, voile_=0.10):
    """Vitre qu'on traverse du regard : vide, sauf deux reflets en biais et un peu de poussière dans les coins (points pleins ou vides, jamais entre les deux)."""
    d = T.rect(x0, y0, x1, y1) if d is None else d; w = max(x1 - x0, y1 - y0); q = ((T.s - x0) * 0.92 + (T.t - y0)) / w; k = d < 0
    r = (np.abs(q - 0.46) < reflet * 0.5) | (np.abs(q - 0.66) < reflet * 0.16); r |= (d > -bord) | ((bruit3(T.P, 2.8, g, 2) > 1.02 - voile_ * 2.6 * lisse(1.1, 0.1, -d) - voile_) & (d > -1.2))
    T.c = np.where(k[..., None], hexa(teinte) * (0.86 + 0.28 * bruit3(T.P, 0.8, g + 1, 2))[..., None], T.c); T.a = np.where(k, np.where(r, 1.0, 0.0), T.a); T.h = np.where(k, T.h.min() * 0, T.h); T.b = np.where(k, 0.3, T.b)


# ------------------------------------------------------------------------------------------------ battant et ferrures en relief
class Moitie:
    """Peintre du battant entier, posé sur une moitié : t repris depuis le haut de la porte."""
    def __init__(self, p, haut, l=L_): self.p, self.haut, self.l = p, haut, l; self.__name__ = p.__name__ + ("_h" if haut else "_b")
    def __call__(self, T): T.dec = 0.0 if self.haut else 16.0; T.t = T.t + T.dec; T.h_ = H_; self.p(T)


def battant(o, p, chant, D=4, z0=0.0, z1=E_, dessus=True):
    """Battant de deux moitiés : deux côtés en miroir, chants, dessus et dessous."""
    for haut in (True, False):
        y1, y0 = (32.0, 16.0) if haut else (16.0, 0.0); m = Moitie(p, haut); f = Face((0, y1, z1), (1, 0, 0), (0, -1, 0), 16, 16, m, rond=0.12, D=D); o._ajoute(f, ("face", haut)); f = Face((16, y1, z0), (-1, 0, 0), (0, -1, 0), 16, 16, m, rond=0.12, D=D); o._ajoute(f, ("face", haut), True)
        c = Moitie(chant, haut)
        f = Face((0, y1, z0), (0, 0, 1), (0, -1, 0), z1 - z0, 16, c, rond=0.12, D=D * 0.75); o._ajoute(f, ("chant", haut)); f = Face((16, y1, z1), (0, 0, -1), (0, -1, 0), z1 - z0, 16, c, rond=0.12, D=D * 0.75); o._ajoute(f, ("chant", haut), True)
    f = Face((0, 32, z0), (1, 0, 0), (0, 0, 1), 16, z1 - z0, chant, D=2); o._ajoute(f, ("dessus",)); f = Face((0, 0, z1), (1, 0, 0), (0, 0, -1), 16, z1 - z0, chant, D=2); o._ajoute(f, ("dessus",))


def deux_cotes(o, monter, z0=0.0, z1=E_):
    """Monte la même ferrure des deux côtés (z = 0 : la surface du battant, vers celui qui regarde) ; de l'autre côté, son reflet : même bord de la porte."""
    n = len(o.faces); monter(); L = o.faces[n:]
    for f in L:
        g = Face(f.tl, f.eu, f.ev, f.w, f.h, f.peindre, rond=f.rond, aretes=f.aretes, relief=f.relief, nettete=f.nettete, D=f.D, ao=f.ao); P = o.coins(f)[0].copy(); P[:, 2] = z0 - P[:, 2]
        q = o._ajoute(g, None, not f.miroir if f.pts is None else f.miroir, f.double, f.lumiere); q.cle, q.exact, q.n = f.cle, P[[1, 0, 3, 2]], f.n * np.array([1, 1, -1.0]); q.pts = None if f.pts is None else f.pts[[1, 0, 3, 2]]
    for f in L: f.tl = f.tl + np.array([0, 0, z1]); f.exact = None if f.exact is None else f.exact + np.array([0, 0, z1])


def bequille(o, x=2.6, y=15.2, p=None, l=3.0, ep=0.62, sortie=1.0):
    """Poignée à levier : tige et bras d'un seul tenant, quatre faces."""
    p = p or avec(acier, "#a3a7a9", 31, "s", 0.45)
    o.boite((x - 0.35, y - ep / 2, 0), (x + l, y + ep / 2, sortie), p, "ahbd", D=4, cle=("bequille", l, sortie), rond=0.16)


def tirant(o, x, y0, y1, p, ep=0.6, sortie=1.3):
    """Barre de tirage debout."""
    o.boite((x - ep / 2, y0, 0.0), (x + ep / 2, y1, sortie), p, "agdh", D=4, cle=("tirant", round(y1 - y0, 1), sortie), rond=0.16)


def barre_poussoir(o, y, p, x0=1.6, x1=14.4, ep=0.9, sortie=1.4):
    o.boite((x0, y - ep / 2, 0.0), (x1, y + ep / 2, sortie), p, "ahbgd", D=4, cle=("poussoir", ep, sortie), rond=0.18)


def gonds(o, ys, p, h=2.2):
    """Nœuds de charnière, au bord droit, des deux côtés."""
    for y in ys: o.boite((15.2, y - h / 2, 0), (16.0, y + h / 2, 0.55), p, "agh", D=4, cle="gond", rond=0.2)


def penture(o, y, l, p, h=1.7, ep=0.35):
    """Penture de fer plat, clouée, qui part des gonds."""
    o.boite((16.0 - l, y - h / 2, 0), (16.0, y + h / 2, ep), p, "ahbg", D=4, cle=("penture", l, h), rond=0.14)


FER_F = avec(fonte, "#3a3836", 41, 0.22); FER_F.__name__ = "fer_forge"
def LAITON(T): acier(T, "#a98a4a", 43, "s", 0.45); T.crasse(0.25, 44, 1.2, 0.3, (0.24, 0.17, 0.07))
INOX = avec(acier, "#a7abad", 45, "s", 0.45); INOX.__name__ = "inox"


def plat_cloue(coul="#3a3836", n=4, pointe=True):
    """Fer plat clouté ; son bout (à gauche) est taillé en pointe."""
    def f(T):
        fonte(T, coul, 47, 0.22); a = T.h_ / 2
        if T.w > 4:
            for i in range(n): x = T.w * (0.20 + 0.72 * i / max(1, n - 1)); clous(T, [x], [a], 0.36, "#5a5650", 0.35)
            if pointe: T.a = np.where(np.abs(T.t - a) < 0.30 + T.s * 0.75, T.a, 0.0)
    return f


# ------------------------------------------------------------------------------------------------ portes de bois
def cadre_bois(T, clair, fonce, g, panneaux, montant=2.5, use=0.35, vernis=0.14, prof=0.34, plate=True):
    """Porte à panneaux : montants debout, traverses couchées, panneaux en retrait à plate-bande."""
    bois(T, clair, fonce, g, "t", 0, 0.62, use); trav = np.full(T.s.shape, 9.0); y = 0.0
    for x0, y0, x1, y1 in panneaux: pass
    ys = sorted({(q[1], q[3]) for q in panneaux}); b = 0.0
    for y0, y1 in ys: trav = np.minimum(trav, T.rect(montant, b, L_ - montant, y0)); b = y1
    trav = np.minimum(trav, T.rect(montant, b, L_ - montant, H_)); zone(T, trav, avec(bois, clair, fonce, g + 5, "s", 0, 0.62, use)); T.mettre(np.maximum(np.abs(np.minimum(np.abs(T.s - montant), np.abs(T.s - L_ + montant))), 0) - 0.045, "#1b1008", 0.45)
    for i, (x0, y0, x1, y1) in enumerate(panneaux):
        zone(T, T.rect(x0, y0, x1, y1), avec(bois, clair, fonce, g + 9 + i, "t", 0, 0.70, 0)); creux(T, x0, y0, x1, y1, prof)
        if plate: bosse(T, x0 + 0.9, y0 + 0.9, x1 - 0.9, y1 - 0.9, prof * 0.9, 0.75)
    T.b += vernis


def P_motel(T):
    cadre_bois(T, "#b58a58", "#8c6337", 51, [(2.7, 2.6, 13.3, 14.0), (2.7, 19.2, 13.3, 29.2)], 2.5, 0.25); crasse_porte(T, 0.34, 52); rosace(T, 2.6, 16.8, 1.4, 4.2, "#9b9d9d")
def C_bois(clair, fonce, g):
    def f(T): bois(T, clair, fonce, g, "t" if T.h_ > T.w else "s", 0, 0.6, 0.3); T.c *= 0.9
    return f


@meuble("porte_motel", (1, 2, 1), matiere="bois", sol=True)
def porte_motel(o):
    battant(o, P_motel, C_bois("#a87d4c", "#7d5730", 53))
    deux_cotes(o, lambda: (bequille(o), gonds(o, (4.6, 27.4), INOX)))


def P_maison(T):
    bleu = avec(peinture_bois, "#536a78", 61); bois_nu = avec(bois, "#a5804f", "#6f5030", 62, "t", 0, 0.7, 0.2)
    bleu(T); [(creux(T, *q, 0.34), bosse(T, q[0] + 0.8, q[1] + 0.8, q[2] - 0.8, q[3] - 0.8, 0.3, 0.7)) for q in ((2.4, 19.6, 7.4, 29.0), (8.6, 19.6, 13.6, 29.0), (2.4, 11.6, 13.6, 14.6))]; creux(T, 2.4, 2.6, 13.6, 10.0, 0.30); ecaille(T, bois_nu, 1, 63, 0.665, 0.7); crasse_porte(T, 0.35, 64)
    for x0, x1 in ((2.9, 7.7), (8.3, 13.1)): carreau(T, x0, 3.1, x1, 9.5, 65)
    d = lambda T: T.rect(6.0, 12.3, 12.6, 13.9, 0.2); ombre_sous(T, d, 0.35); zone(T, d(T), LAITON); T.mettre(T.rect(6.5, 12.7, 12.1, 13.3, 0.1), "#1d160a", 1, haut=-0.15); rosace(T, 2.6, 16.8, 1.4, 4.2, "#8c7340")


def peinture_bois(T, coul, g=1, brosse=0.05):
    """Bois peint au pinceau : poils visibles dans le fil, teinte franche."""
    T.fond(coul); voile(T, 0.12, g); T.c *= (1 - brosse + 2 * brosse * bruit3(P3(T.s * 5.0, T.t * 0.22, g), 1, g + 1, 2))[..., None]; T.h += 0.05 * bruit3(P3(T.s * 4.0, T.t * 0.18, g), 1, g + 2, 2); T.b += 0.10


def C_peint(coul, g):
    def f(T): peinture_bois(T, coul, g); T.c *= 0.9; T.usure("#9a7a52", 0.7, 0.18, g + 1, 1.4)
    return f


@meuble("porte_maison", (1, 2, 1), matiere="bois")
def porte_maison(o):
    battant(o, P_maison, C_peint("#536a78", 66)); deux_cotes(o, lambda: (bequille(o, p=LAITON), gonds(o, (4.6, 27.4), LAITON)))


def P_chalet(T):
    rouge = avec(peinture_bois, "#7e3b30", 71, 0.07); nu = avec(bois, "#a2855c", "#6d5333", 72, "t", 0, 0.7, 0.2); rouge(T)
    l = 11.2 / 5
    creux(T, 2.4, 16.8 + 1.9, 13.6, 29.4, 0.28); k = np.abs(((T.s - 2.4) / l + 0.5) % 1 - 0.5) * l; T.mettre(np.where(T.rect(2.6, 18.9, 13.4, 29.2) < 0, k, 9) - 0.09, "#2a100b", 0.8, haut=-0.2, rond=0.15)
    creux(T, 2.4, 2.6, 13.6, 14.4, 0.30); ecaille(T, nu, 1, 73, 0.655, 0.8); crasse_porte(T, 0.35, 74)
    bl = avec(peinture_bois, "#cfc6b2", 75)
    zone(T, T.rect(2.7, 2.9, 13.3, 14.1), bl)
    for i in range(2):
        for j in range(2): carreau(T, 3.4 + 4.8 * i, 3.6 + 5.1 * j, 7.8 + 4.8 * i, 8.3 + 5.1 * j, 76 + i + 2 * j, 0.16, "#c2cfd0", 0.10, voile_=0.2)
    rosace(T, 2.5, 16.8, 1.4, 4.2, "#3b3936")


@meuble("porte_chalet_isolee", (1, 2, 1), matiere="bois")
def porte_chalet_isolee(o):
    battant(o, P_chalet, C_peint("#7e3b30", 78)); deux_cotes(o, lambda: (bequille(o, p=FER_F), penture(o, 11.6, 5.2, plat_cloue(n=2), 1.3), penture(o, 29.0 + 1.3, 5.2, plat_cloue(n=2), 1.3)))


def anneau(o, x, y, r, p, z=0.55, ep=0.34):
    """Anneau de tirage ou heurtoir : percé, des deux côtés du battant."""
    def f(T): p(T); d = np.abs(T.disque(T.w / 2, T.h_ / 2, r)) - ep; T.a = np.where(d < 0, 1.0, 0.0); T.h += 0.3 * np.sqrt(np.clip(-d / ep, 0, 1)); T.mettre(T.rect(T.w / 2 - 0.5, 0, T.w / 2 + 0.5, 0.9, 0.2), "#4a4640", 1); T.a = np.where(T.rect(T.w / 2 - 0.5, 0, T.w / 2 + 0.5, 0.9, 0.2) < 0, 1.0, T.a)
    R = r + ep; ajouree(o.plan([(x - R, y + R, z * 0.6), (x + R, y + R, z * 0.6), (x + R, y - R, z), (x - R, y - R, z)], f, ("anneau", r), 5, ao=0.3))


def P_cloutee(T):
    lames(T, 5, "#765235", "#4a301d", 81, 0.45); crasse_porte(T, 0.3, 82, "#1a120b"); clous(T, (1.6, 4.8, 8.0, 11.2, 14.4), (8.6, 23.4), 0.40, "#4c4842", 0.40)
    d = lambda T: T.disque(3.0, 16.6, 1.15); ombre_sous(T, d); zone(T, d(T), FER_F); T.h += 0.2 * lisse(0, 0.3, -d(T)); T.mettre(T.rect(2.75, 19.0, 3.25, 20.0, 0.1), "#0a0908", 1); T.mettre(np.abs(T.rect(2.3, 18.6, 3.7, 20.4, 0.2)) - 0.12, "#4c4842", 1)


@meuble("porte_cloutee_sombre", (1, 2, 1), matiere="bois")
def porte_cloutee_sombre(o):
    battant(o, P_cloutee, C_bois("#6b4a2e", "#432b19", 83))
    deux_cotes(o, lambda: (penture(o, 4.6, 12.6, plat_cloue(n=5), 1.7), penture(o, 27.4, 12.6, plat_cloue(n=5), 1.7), anneau(o, 3.0, 14.4, 1.35, FER_F)))


def P_orientale(coul, nu, laiton, g, peint=True):
    """Porte de médina : planches épaisses, arc sculpté, rangs de clous de laiton terni."""
    def f(T):
        base = avec(peinture_bois, coul, g, 0.07) if peint else avec(bois, coul, nu, g, "t", 0, 0.65, 0.3); base(T); k = np.abs((T.s / 4.0 + 0.5) % 1 - 0.5) * 4.0; T.mettre(np.where((T.s > 2) & (T.s < 14), k, 9) - 0.08, "#120d08", 0.55, haut=-0.15, rond=0.12)
        # encadrement et arc en fer à cheval, en creux
        x, y = T.s - 8, T.t; r = 5.0; arc = np.maximum(np.hypot(x, y - 9.4) - r, -(9.4 - y + 1.2)); bas = np.maximum(np.abs(x) - 4.4, np.maximum(9.4 - y, y - 28.8)); d = np.minimum(arc, bas)
        T.h -= 0.34 * lisse(0, 0.5, -d); T.c *= (1 - 0.22 * lisse(0.5, 0.0, np.abs(d)) * (d < 0.2))[..., None]; T.mettre(np.abs(d) - 0.08, "#0f0a06", 0.5); T.mettre(np.abs(np.abs(d + 0.05) - 0.55) - 0.05, "#120d08", 0.35)
        e = T.rect(1.3, 1.5, 14.7, 30.5, 0.1); T.mettre(np.abs(e) - 0.09, "#120d08", 0.5, haut=-0.1); T.mettre(np.abs(e + 0.45) - 0.05, "#120d08", 0.3)
        # rosace à huit branches dans l'arc
        for a in (0, math.pi / 4): c, s = math.cos(a), math.sin(a); u, v = x * c + (y - 8.6) * s, -x * s + (y - 8.6) * c; T.mettre(np.abs(np.maximum(np.abs(u), np.abs(v)) - 1.9) - 0.16, "#120d08", 0.35, haut=-0.14, rond=0.1)
        T.mettre(T.disque(8, 8.6, 0.7), None, 1, haut=0.25, rond=0.5)
        if peint: ecaille(T, avec(bois, "#927049", "#5f452a", g + 2, "t", 0, 0.7, 0.2), 1, g + 3, 0.665, 0.9)
        crasse_porte(T, 0.32, g + 4); clous(T, (5.0, 7.0, 9.0, 11.0), (16.0 + 3.0, 16.0 + 6.0, 16.0 + 9.0), 0.40, laiton, 0.55); clous(T, (2.6, 13.4), (3.0, 29.0), 0.42, laiton, 0.5)
        clous(T, (2.6, 13.4), (6.6, 10.2, 13.8, 21.4, 25.0), 0.36, laiton, 0.45); q = lambda T: T.rect(1.9, 16.0, 3.3, 19.6, 0.4); ombre_sous(T, q); zone(T, q(T), avec(acier, laiton, g + 5, "t", 0.4)); T.mettre(T.disque(2.6, 18.6, 0.26), "#0a0806", 1)
    f.__name__ = "orientale%d" % g; return f


def orientale(nom, coul, nu, laiton, g, peint=True):
    @meuble(nom, (1, 2, 1), matiere="bois")
    def monter(o):
        battant(o, P_orientale(coul, nu, laiton, g, peint), C_peint(coul, g + 7) if peint else C_bois(coul, nu, g + 7)); la = avec(acier, laiton, g + 8, "s", 0.4)
        deux_cotes(o, lambda: (anneau(o, 8.0, 14.6, 1.25, la), anneau(o, 2.6, 14.8, 0.72, la, 0.5, 0.22), gonds(o, (4.6, 27.4), FER_F, 2.6)))
    return monter


orientale("porte_orientale", "#7d5433", "#51341d", "#a88748", 91, False); orientale("porte_orientale_bleue", "#46607a", "#5f452a", "#9a7f49", 101); orientale("porte_orientale_verte", "#566d59", "#5f452a", "#9a7f49", 111)


def P_grange(T):
    nu = avec(lames, 5, "#8d7d66", "#5f513f", 121, 0.3); lames(T, 5, "#8d7d66", "#5f513f", 121, 0.3); h = T.h.copy(); ro = avec(peinture_bois, "#6f3a30", 122, 0.10)
    q = 0.6 * bruit3(T.P, (1.1, 0.22, 1.1), 123, 4) + 0.4 * bruit3(T.P, 2.2, 124, 3); zone(T, (q - 0.565 + 0.05 * lisse(H_ - 9, H_, T.t)) * 9, ro); T.h = h; l = L_ / 5; k = np.abs((T.s / l + 0.5) % 1 - 0.5) * l; T.mettre(np.where((T.s > l / 2) & (T.s < L_ - l / 2), k, 9) - 0.09, "#140d09", 0.75); crasse_porte(T, 0.35, 125, main=False)
    clous(T, [l * (i + 0.5) for i in range(5)], (4.6, 27.4), 0.22, "#3d3833", 0.2)


@meuble("porte_grange", (1, 2, 1), matiere="bois")
def porte_grange(o):
    battant(o, P_grange, C_bois("#837159", "#574936", 126)); pl = lambda T: (bois(T, "#8f8069", "#5e503e", 127, "s", 0, 0.65, 0.5), clous(T, (1.0, T.w - 1.0), (T.h_ / 2,), 0.25, "#3d3833", 0.2) if T.w > 4 else None)
    def z():
        for y in (4.4, 27.6): o.boite((0.6, y - 1.1, 0), (15.4, y + 1.1, 0.6), pl, "ahb", D=4, cle="traverse")
        # écharpe en biais, coupée au milieu (une moitié par bloc)
        for (xa, ya), (xb, yb), k in (((1.4, 26.5), (8.0, 16.0), 0), ((8.0, 16.0), (14.6, 5.5), 1)):
            e = 1.45; o.plan([(xa - (0 if k else 0) + e, ya, 0.5), (xb + e, yb, 0.5), (xb - e, yb, 0.5), (xa - e, ya, 0.5)][::1], lambda T: (bois(T, "#8f8069", "#5e503e", 128, "s", 0, 0.65, 0.5), T.ombre_bord(0.25, 0.3)), ("echarpe", k), 4, ao=0.4)
        o.boite((2.0, 12.6, 0), (2.9, 16.0, 1.1), FER_F, "agdh", D=4, cle="tirant")
    deux_cotes(o, z)


# ------------------------------------------------------------------------------------------------ portes de métal
def C_metal(coul, g, r=0.3):
    def f(T): peinture(T, coul, g, r, 0.15); T.c *= 0.88
    return f


def pictogrammes(T, cx, cy, h, coul="#e9ebe8"):
    """Homme et femme, blancs."""
    for s, robe in ((-1, False), (1, True)):
        x = cx + s * h * 0.30; T.mettre(T.disque(x, cy - h * 0.38, h * 0.10), coul, 1)
        if robe: T.mettre(T.poly([(x - h * 0.07, cy - h * 0.25), (x + h * 0.07, cy - h * 0.25), (x + h * 0.19, cy + h * 0.16), (x - h * 0.19, cy + h * 0.16)]), coul, 1); T.mettre(T.rect(x - h * 0.09, cy + h * 0.1, x - h * 0.02, cy + h * 0.46), coul, 1); T.mettre(T.rect(x + h * 0.02, cy + h * 0.1, x + h * 0.09, cy + h * 0.46), coul, 1)
        else: T.mettre(T.rect(x - h * 0.15, cy - h * 0.25, x + h * 0.15, cy + h * 0.10, h * 0.04), coul, 1); T.mettre(T.rect(x - h * 0.10, cy, x - h * 0.015, cy + h * 0.46), coul, 1); T.mettre(T.rect(x + h * 0.015, cy, x + h * 0.10, cy + h * 0.46), coul, 1)


def plinthe(T, y0, p, vis_=True):
    d = T.rect(0.7, y0, L_ - 0.7, H_ - 0.7, 0.1); zone(T, d, p); T.mettre(np.abs(d) - 0.07, "#14171a", 0.5); T.h += 0.08 * T.m(d)
    if vis_: [T.vis(x, y, 0.16, "#c2c5c6") for x in (1.2, 8.0, 14.8) for y in (y0 + 0.5, H_ - 1.2)]


def P_sanitaires(T):
    peinture(T, "#8fa0a3", 131, 0.10, 0.14); creux(T, 1.4, 1.4, 14.6, 25.4, 0.10, 0.35); crasse_porte(T, 0.26, 132, "#4a4a42")
    d = lambda T: T.rect(4.0, 4.4, 12.0, 12.4, 0.7); ombre_sous(T, d, 0.3); T.mettre(d(T), "#2f4d68", 1, haut=0.12, rond=0.15); T.mettre(np.abs(d(T) + 0.45) - 0.09, "#d9dedd", 0.9); pictogrammes(T, 8, 8.4, 5.6)
    q = T.rect(4.0, 20.6, 12.4, 24.6, 0.1); zone(T, q, avec(acier, "#9ba0a1", 133)); persiennes(T, 4.5, 20.9, 11.9, 24.4, 0.72, "#15181a"); T.mettre(np.abs(q) - 0.07, "#20262a", 0.6); plinthe(T, 26.6, INOX); rosace(T, 2.6, 16.8, 1.5, 4.4, "#a7abad")


@meuble("porte_sanitaires", (1, 2, 1), matiere="metal")
def porte_sanitaires(o):
    battant(o, P_sanitaires, C_metal("#8fa0a3", 134)); deux_cotes(o, lambda: (bequille(o, p=INOX), gonds(o, (4.6, 27.4), INOX)))


def larmee(T, coul="#8c9092", g=1):
    """Tôle larmée : petits reliefs croisés, réguliers."""
    acier(T, coul, g); u, v = T.s / 1.75, T.t / 1.75; i, j = np.floor(u), np.floor(v); a = np.where((i + j) % 2 > 0, 1, -1) * math.pi / 4; x, y = (u % 1 - 0.5), (v % 1 - 0.5); p, q = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a); d = np.hypot(p / 0.40, q / 0.15) - 1; T.h += 0.16 * lisse(0.1, -0.6, d); T.c *= (0.86 + 0.16 * (d < 0))[..., None]; T.crasse(0.25, g + 1, 0.8, 0.6)


def hublot(T, cx, cy, r, bague, g=1, arme=False, boulons=8, reflet=0.18):
    """Hublot rond : bague boulonnée, vitre qu'on traverse du regard ; arme : verre à fils croisés."""
    d = lambda T: T.disque(cx, cy, r + 0.95); ombre_sous(T, d, 0.40); zone(T, d(T), bague); k = d(T); T.h += 0.30 * np.sqrt(np.clip(1 - ((-k - 0.5) / 0.5) ** 2, 0, 1)) * (k < 0) * (k > -1.0); T.mettre(np.abs(k) - 0.06, "#0d0e0f", 0.6)
    for i in range(boulons): a = 2 * math.pi * (i + 0.5) / boulons; T.vis(cx + (r + 0.5) * math.cos(a), cy + (r + 0.5) * math.sin(a), 0.17, "#c9c8c0")
    e = T.disque(cx, cy, r); T.mettre(np.abs(e) - 0.14, "#0f1011", 1); carreau(T, cx - r, cy - r, cx + r, cy + r, g, reflet, "#a9bcbd", 0.10, e)
    if arme: m = (np.minimum(np.abs((T.s / 1.0) % 1 - 0.5), np.abs((T.t / 1.0) % 1 - 0.5)) < 0.10) & (e < 0); T.a = np.where(m, 1.0, T.a); T.c = np.where(m[..., None], hexa("#6d7675"), T.c)


def P_atelier(T):
    peinture(T, "#5d6f79", 141, 0.25, 0.15); creux(T, 1.3, 1.3, 14.7, 24.0, 0.12, 0.35); rouille(T, 0.75, 142, 0.9, 0.655); crasse_porte(T, 0.30, 143, "#33302a"); hublot(T, 8, 8.2, 3.0, avec(acier, "#7f8688", 144), 145, True); plinthe(T, 25.0, avec(larmee, "#83888a", 146))


@meuble("porte_atelier", (1, 2, 1), matiere="metal")
def porte_atelier(o):
    battant(o, P_atelier, C_metal("#5d6f79", 147)); ba = avec(peinture, "#a33a2c", 148, 0.3, 0.2); deux_cotes(o, lambda: (barre_poussoir(o, 14.7, avec(acier, "#a0a4a5", 149), 1.4, 14.6), gonds(o, (4.6, 27.4), avec(fonte, "#4d5356", 150))))


def P_douane(T):
    ve = "#525c45"; peinture(T, ve, 151, 0.30, 0.18); T.mettre(np.abs(T.rect(1.5, 1.5, 14.5, 30.5)) - 0.09, "#1d2118", 0.55, haut=-0.12); rouille(T, 0.7, 152, 0.8, 0.665); crasse_porte(T, 0.3, 153, "#2b2a20"); clous(T, (0.8, 15.2), [1.0 + 2.5 * i for i in range(13)], 0.24, "#6d745c", 0.35)
    persiennes(T, 4.6, 25.0, 11.4, 28.6, 0.85, "#12140f"); T.mettre(np.abs(T.rect(4.2, 24.6, 11.8, 29.0)) - 0.08, "#1d2118", 0.6)
    # guichet grillagé, percé aux mêmes places que l'ancien
    d = lambda T: T.rect(4.4, 6.6, 11.6, 13.0, 0.15); ombre_sous(T, d, 0.4); zone(T, d(T), avec(fonte, "#40453c", 154, 0.2)); T.h += 0.15 * lisse(0, 0.25, -d(T)); T.mettre(np.abs(d(T)) - 0.06, "#0c0d0a", 0.6)
    for i in range(4):
        for j in range(4): q = T.rect(5.1 + 1.52 * i, 7.3 + 1.36 * j, 6.2 + 1.52 * i, 8.3 + 1.36 * j, 0.1); T.mettre(q - 0.12, "#0c0d0a", 0.8); T.a = np.where(q < 0, 0.0, T.a)
    e = T.rect(3.9, 2.9, 12.1, 5.6, 0.1); T.mettre(e, "#c9c3ad", 1, haut=0.06, rond=0.08); ecrire(T, "RÉSERVÉ", 8, 4.35, 1.30, "#8c2f26"); rosace(T, 2.8, 16.8, 1.6, 4.4, "#5d6156")


@meuble("porte_douane", (1, 2, 1), matiere="metal")
def porte_douane(o):
    no = avec(fonte, "#474b45", 156, 0.15); battant(o, P_douane, C_metal("#525c45", 155)); deux_cotes(o, lambda: (bequille(o, 2.8, p=no, ep=0.7), gonds(o, (4.6, 16.0 + 10.6), no, 3.0), o.boite((4.2, 18.4, 0), (11.8, 19.1, 1.3), avec(peinture, "#525c45", 157, 0.4), "ahb", D=4, cle="tablette")))


def P_arctique(T):
    T.fond("#c9cecd"); voile(T, 0.07, 161); T.grain(0.015, 6, 162, 2); T.b += 0.16; T.mettre(np.abs(T.rect(0.75, 0.75, 15.25, 31.25, 0.9)) - 0.28, "#23272a", 1, haut=0.14, rond=0.2); T.crasse(0.10, 163, 0.5, 0.6, (0.30, 0.29, 0.26))
    b = T.rect(1.1, 19.6, 14.9, 22.0); T.mettre(b, "#8e352b", 0.95); T.mettre(T.rect(1.1, 22.3, 14.9, 22.7), "#8e352b", 0.9); crasse_porte(T, 0.24, 164, "#54524a"); hublot(T, 8, 8.0, 3.0, avec(acier, "#8d9395", 165), 166, False, 8, 0.2)
    g = lisse(0.66, 0.80, bruit3(T.P, (0.9, 0.9, 0.9), 167, 4) + 0.34 * lisse(3.2, 0.0, H_ - T.t) + 0.20 * lisse(1.1, 0, np.minimum(T.s, L_ - T.s)) + 0.10 * lisse(1.2, 0, T.t) - 0.06) * (T.disque(8, 8, 3.1) > 0); T.c = mel(T.c, hexa("#e9f0f3"), 0.85 * g); T.h += 0.12 * g


@meuble("porte_arctique", (1, 2, 1), matiere="metal")
def porte_arctique(o):
    no = avec(plastique, "#26292c", 168, 0.25, 0.4); battant(o, P_arctique, avec(plastique, "#b9bfbf", 169, 0.1))
    deux_cotes(o, lambda: (o.boite((1.7, 13.2, 0), (3.5, 15.8, 0.8), no, "agdh", D=4, cle="palier"), o.boite((2.2, 14.1, 0.8), (6.4, 15.0, 1.5), avec(acier, "#9da2a4", 170), "ahbd", D=4, cle="levier"), gonds(o, (4.8, 27.2), avec(acier, "#8d9395", 171), 3.0)))


def P_phare(T):
    peinture(T, "#c3c4bc", 181, 0.0, 0.18); T.c = mel(T.c, hexa("#9d9780"), 0.25 * lisse(0.45, 0.8, bruit3(T.P, (0.5, 0.18, 0.5), 182, 3)))
    ma = avec(peinture, "#33475a", 183, 0.1, 0.12); d = -T.rect(1.7, 1.7, 14.3, 30.3); zone(T, np.minimum(d, T.rect(0, 15.2, 16, 18.4)), ma); [creux(T, *q, 0.26, 0.4) for q in ((1.7, 1.7, 14.3, 15.2), (1.7, 18.4, 14.3, 30.3))]
    creux(T, 3.2, 20.0, 12.8, 28.8, 0.22, 0.4); rouille(T, 0.7, 184, 0.7, 0.66); crasse_porte(T, 0.26, 185, "#4c4636"); hublot(T, 8, 8.4, 3.5, LAITON, 186, False, 10, 0.2); rosace(T, 2.8, 16.8, 1.4, 3.4, "#a08449", vis_=False)


@meuble("porte_phare", (1, 2, 1), matiere="metal")
def porte_phare(o): battant(o, P_phare, C_metal("#33475a", 187)); deux_cotes(o, lambda: (bequille(o, 2.8, p=LAITON), gonds(o, (4.6, 27.4), LAITON, 2.6)))


def P_froide(T):
    acier(T, "#a5aaac", 191, "t", 0.35); T.crasse(0.12, 192, 0.5, 0.6); T.mettre(np.abs(T.rect(0.8, 0.8, 15.2, 31.2, 0.5)) - 0.35, "#1f2326", 1, haut=0.12, rond=0.25); creux(T, 1.9, 1.9, 14.1, 30.1, 0.10, 0.3); [T.mettre(np.abs(T.s - x) - 0.05, "#5c6163", 0.55, haut=-0.05) for x in (5.0, 8.0, 11.0)]
    d = lambda T: T.rect(4.6, 4.2, 11.4, 8.2, 0.5); ombre_sous(T, d, 0.3); T.mettre(d(T), "#1f2326", 1, haut=0.1, rond=0.15); carreau(T, 5.2, 4.8, 10.8, 7.6, 193, 0.2, "#b9cbd0", 0.12, None, 0.25)
    g = lisse(0.66, 0.80, bruit3(T.P, 0.9, 194, 4) + 0.24 * np.exp(-np.maximum(T.rect(4.4, 4.0, 11.6, 8.4), 0) / 0.6) + 0.14 * lisse(1.0, 0, np.minimum(T.s, L_ - T.s)) - 0.06); T.c = mel(T.c, hexa("#dfe9ee"), 0.7 * g * (T.rect(4.4, 4.0, 11.6, 8.4) > 0)); plinthe(T, 27.0, avec(larmee, "#959a9b", 195), False); crasse_porte(T, 0.2, 196, "#4c4a42")


@meuble("porte_chambre_froide", (1, 2, 1), matiere="metal")
def porte_chambre_froide(o):
    no = avec(plastique, "#24272a", 197, 0.25, 0.4); battant(o, P_froide, avec(acier, "#8f9496", 198, "t"))
    deux_cotes(o, lambda: (o.boite((1.8, 10.4, 0), (3.6, 15.9, 0.7), no, "agdh", D=4, cle="platine"), o.boite((2.2, 11.0, 0.7), (3.2, 14.8, 1.7), avec(acier, "#b1b5b6", 199, "t"), "agdh", D=4, cle="tirette"), gonds(o, (4.8, 27.2), avec(acier, "#8d9395", 200), 3.2)))


def P_station(T):
    acier(T, "#9a9fa1", 201, "t", 0.30); T.crasse(0.14, 202, 0.5, 0.6); v0, v1 = T.rect(1.7, 1.7, 14.3, 16.4), T.rect(1.7, 18.6, 14.3, 27.6); [(T.mettre(np.abs(v) - 0.16, "#1b1f21", 1), ) for v in (v0, v1)]
    carreau(T, 1.8, 1.8, 14.2, 16.3, 203, 0.14, "#a8b9ba", 0.12); carreau(T, 1.8, 18.7, 14.2, 27.5, 204, 0.12, "#a8b9ba", 0.12, None, 0.16)
    def pose(d, c): T.c = np.where((d < 0)[..., None], hexa(c), T.c); T.a = np.where(d < 0, 1.0, T.a)
    pose(T.rect(1.8, 12.6, 14.2, 14.2), "#8f3a2e"); pose(T.rect(1.8, 14.4, 14.2, 14.8), "#d6d3c6"); pose(T.rect(7.6, 2.8, 13.9, 5.2, 0.2), "#3f6b4d"); ecrire(T, "OUVERT", 10.75, 4.0, 1.12, "#e8e8dd", 0.95); pose(T.rect(9.8, 6.0, 13.0, 9.8, 0.1), "#d9d5c6"); lignes(T, 10.1, 6.4, 12.7, 9.6, 0.62, "#3e4348", 0.85, 6, 0.24, 0)
    for a, b, c, e in ((3.4, 9.6, 5.4, 8.2), (5.4, 8.2, 5.0, 5.8), (5.4, 8.2, 7.6, 7.2), (5.4, 8.2, 7.0, 10.6), (5.4, 8.2, 4.4, 11.4)): pose(T.trait(a, b, c, e) - 0.11, "#dfe7e6")
    plinthe(T, 28.2, avec(larmee, "#8f9496", 205), False)


@meuble("porte_station_service", (1, 2, 1), matiere="metal")
def porte_station_service(o): battant(o, P_station, avec(acier, "#8b9092", 206, "t")); deux_cotes(o, lambda: (barre_poussoir(o, 14.4, avec(peinture, "#8f3a2e", 207, 0.3), 1.0, 15.0, 0.9, 1.3), gonds(o, (4.6, 27.4), INOX)))


def P_barreaux(g, coul, n=5, bandes=(9.6, 16.0, 24.0), fut=0.62, cadre_=1.7):
    """Grille : cadre plat, barreaux ronds, traverses rivetées ; le vide est vraiment vide."""
    def f(T):
        fonte(T, coul, g, 0.35); ca = -T.rect(cadre_, cadre_, L_ - cadre_, H_ - cadre_); d = ca.copy(); T.h += 0.12 * lisse(0, 0.3, -ca); pas = (L_ - 2 * cadre_) / (n + 1); T.a[:] = 0.0
        for i in range(n):
            x = cadre_ + pas * (i + 1); b = np.abs(T.s - x) - fut; r = np.sqrt(np.clip(1 - ((T.s - x) / fut) ** 2, 0, 1)); T.c *= np.where(b < 0, 0.52 + 0.62 * r - 0.16 * (T.s - x) / fut, 1.0)[..., None]; d = np.minimum(d, b)
        for y in bandes:
            q = np.abs(T.t - y) - 0.8; k = T.m(q); c = T.c.copy(); fonte(T, coul, g + 1, 0.35); T.c = c * (1 - k[..., None]) + T.c * k[..., None]; T.h += 0.2 * lisse(0, 0.25, -q); T.mettre(np.abs(q) - 0.06, "#0c0d0e", 0.5); clous(T, [cadre_ + pas * (i + 1) for i in range(n)], [y], 0.24, "#6b7072", 0.35); d = np.minimum(d, q)
        T.a = np.where(d < 0, 1.0, 0.0); rouille(T, 0.65, g + 2, 0.8, 0.655); d = lambda T: T.rect(1.0, 15.0, 4.8, 19.4, 0.1); T.a = np.where(d(T) < 0, 1.0, T.a)
    f.__name__ = "barreaux%d" % g; return f


def serrure(coul, g):
    def f(T):
        fonte(T, coul, g, 0.25)
        if T.w > 3 and T.h_ > 3: T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3)) - 0.06, "#0d0e0f", 0.5); clous(T, (0.75, T.w - 0.75), (0.75, T.h_ - 0.75), 0.24, "#7a7f81", 0.4); T.mettre(T.disque(T.w * 0.5, T.h_ * 0.52, 0.55), "#8b8d88", 1, haut=0.12, rond=0.2); T.mettre(T.disque(T.w * 0.5, T.h_ * 0.46, 0.22), "#08090a", 1); T.mettre(T.rect(T.w * 0.5 - 0.09, T.h_ * 0.46, T.w * 0.5 + 0.09, T.h_ * 0.46 + 0.6), "#08090a", 1)
    return f


def chant_fer(coul, g):
    def f(T): fonte(T, coul, g, 0.35); T.mettre(np.abs(T.s - T.w / 2) - 0.10, "#15171a", 0.35) if T.h_ > T.w else None
    return f


@meuble("cellule_door", (1, 2, 1), matiere="metal")
def cellule_door(o):
    battant(o, P_barreaux(211, "#596067"), chant_fer("#525960", 214)); s = serrure("#474d53", 215); deux_cotes(o, lambda: (o.boite((0.9, 12.5, 0), (4.9, 16.0, 0.7), s, "agdhb", D=4, cle="serrure"), gonds(o, (4.8, 27.2), avec(fonte, "#474d53", 216), 3.0)))


@meuble("porte_grille", (1, 2, 1), matiere="metal")
def porte_grille(o):
    battant(o, P_barreaux(221, "#4b4f52", 5, (7.0, 16.0, 25.0), 0.55, 1.6), chant_fer("#45494c", 224)); s = serrure("#3b3f42", 225); deux_cotes(o, lambda: (o.boite((0.9, 12.5, 0), (4.9, 16.0, 0.7), s, "agdhb", D=4, cle="serrure"), gonds(o, (4.8, 27.2), avec(fonte, "#3b3f42", 226), 3.0)))


PORTES = ("porte_motel", "porte_maison", "porte_chalet_isolee", "porte_cloutee_sombre", "porte_orientale", "porte_orientale_bleue", "porte_orientale_verte", "porte_grange", "porte_sanitaires", "porte_atelier", "porte_douane", "porte_arctique", "porte_phare",
          "porte_chambre_froide", "porte_station_service", "cellule_door", "porte_grille")
