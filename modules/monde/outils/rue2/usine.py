"""Usine : pompe, cuve, vanne, tapis roulant."""
from outils_rue2 import *

TUY = "#6e7359"                                                                   # la teinte du tuyau peint de la carte (heralisz_utils:tuyau, 10 points de large)
tuyau = avec(peinture, TUY, 51, 0.55, 0.18); tuyau.__name__ = "tuyau"
rouge = avec(peinture, ROUGE, 52, 0.55, 0.12); rouge.__name__ = "rouge"


def bout_tuyau(o, C, axe):
    """Bride du bord de case, à la taille de celle du tuyau peint."""
    C, axe = np.asarray(C, float), np.asarray(axe, float); bride(o, C, axe, 6.6, 1.3, tuyau, 8, 4, "h", 8)
    def trou(T): T.fond("#17191a"); T.mettre(-T.disque(T.w / 2, T.h_ / 2, T.w * 0.34), "#5f644e", 1); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.34)) - 0.25, "#8d6a46", 0.6)
    o._bout_plat(C, -axe, 6.6, 8, trou, "trou", 2.5)


@meuble("vanne_volant", (1, 1, 1), matiere="metal", noms=("Vanne à volant", "Valve Wheel", "Вентиль"), sol=False)
def vanne_volant(o):
    co = avec(fonte, "#494d4b", 54, 0.35)
    for a, s in ((0, 1), (16, -1)):
        bout_tuyau(o, (a, 8, 8), (s, 0, 0)); o.cylindre((a + s * 1.3, 8, 8), (s, 0, 0), [(5.4, 2.7), (4.6, 0)], 8, tuyau, D=3.5, cle="cone", avant=(0, -1, 0))
    o.cylindre((4.0, 8, 8), (1, 0, 0), [(5.4, 8.0), (5.4, 0)], 8, co, D=3.5, avant=(0, -1, 0))
    o.cylindre((8, 8, 12.6), (0, 0, 1), [(3.0, 0.9), (3.0, 0)], 6, co, D=4, haut=co); volant(o, (8, 8, 15.0), 6.6, rouge, 12, 1.1, 4)
    def ecrou(T): acier(T, "#a19a86", 55)
    o.cylindre((8, 8, 13.4), (0, 0, 1), [(0.7, 1.4), (0.7, 0)], 4, ecrou, D=5)
    o.solide((0, 2.0, 2.0, 16, 14.0, 13.6), (1.4, 1.4, 14.4, 14.6, 14.6, 15.8))


@meuble("pompe_industrielle", (1, 1, 1), matiere="metal", noms=("Pompe industrielle", "Industrial Pump", "Промышленный насос"))
def pompe_industrielle(o):
    B = "#3d5f78"; bl = avec(peinture, B, 56, 0.45, 0.18); so = avec(fonte, "#55595b", 57, 0.35)
    o.boite((0.6, 0, 2.4), (15.4, 1.8, 13.6), so, "agdhr", D=3)
    for x in (7.6, 13.0): o.boite((x, 1.8, 4.6), (x + 1.4, 4.0, 11.4), bl, "agdhr", D=3, cle="pied")
    def ailettes(T): bl(T); q = np.abs(((T.s / 0.95) % 1) - 0.5); T.h += 0.30 * (q < 0.24); T.c *= np.where(q < 0.24, 1.08, 0.66)[..., None]
    o.cylindre((7.4, 7.4, 8), (1, 0, 0), [(3.3, 7.8), (4.0, 7.0), (4.0, 0)], 10, ailettes, D=4, haut=lambda T: (bl(T), [T.mettre(T.rect(T.w / 2 - 2.0, 2.2 + 0.7 * i, T.w / 2 + 2.0, 2.55 + 0.7 * i), "#121314", 0.9) for i in range(6)]))
    def boitier(T): bl(T); T.ombre_bord(0.2, 0.3); plaque(T, 0.6, 0.6, T.w - 0.6, 1.9, 9)
    o.boite((9.0, 10.6, 6.0), (13.0, 13.2, 10.0), bl, "agdhr", a=(boitier, {"D": 5}), D=4)
    ga = avec(acier, "#9b9c98", 58, "t"); o.cylindre((5.6, 7.4, 8), (1, 0, 0), [(1.4, 1.9), (1.4, 0)], 6, ga, D=4)
    fo = avec(peinture, "#4a6c84", 59, 0.4)
    def volute(T): fo(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 2.6)) - 0.12, "#2b4354", 0.8, haut=-0.08, rond=0.05); [T.vis(T.w / 2 + 3.5 * math.cos(a), T.h_ / 2 + 3.5 * math.sin(a), 0.36) for a in np.arange(6) * math.pi / 3 + 0.3]
    o.cylindre((1.6, 7.4, 8), (1, 0, 0), [(4.3, 4.0), (4.9, 3.3), (4.9, 0)], 10, fo, D=4, haut=fo, bas=volute, avant=(0, 0, -1))
    o.cylindre((0.0, 7.4, 8), (1, 0, 0), [(1.9, 1.7), (1.9, 0)], 6, fo, D=4); bride(o, (0.0, 7.4, 8), (1, 0, 0), 2.9, 0.8, fo, 8, 5, "b", 6)
    tube(o, (3.6, 11.6, 8), (3.6, 15.0, 8), 1.8, fo, 6, 4); bride(o, (3.6, 15.0, 8), (0, 1, 0), 2.8, 1.0, fo, 8, 5, "h", 6)
    tube(o, (3.6, 8.6, 12.0), (3.6, 8.6, 14.0), 0.9, fo, 6, 4); volant(o, (3.6, 8.6, 14.6), 2.6, rouge, 8, 0.55)
    fil(o, [(11.0, 10.8, 9.8), (11.4, 8.0, 13.2), (12.6, 2.0, 13.4), (14.8, 0.6, 15.2)], 0.35, avec(caoutchouc), 4, 3)
    o.solide((0.6, 0, 2.4, 15.4, 4.0, 13.6), (0, 2.6, 3.2, 15.4, 13.2, 12.8), (0.8, 13.2, 5.2, 6.4, 16, 10.8))


@meuble("cuve_inox", (2, 2, 2), matiere="metal", noms=("Cuve en inox", "Stainless Tank", "Стальной резервуар"))
def cuve_inox(o):
    ino = avec(acier, "#a6abad", 61, "t", 0.30); N = 12; C = (16, 0, 15.6)
    def virole(T): ino(T); T.mettre(np.abs(T.s) - 0.09, "#6d7274", 0.45); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.12, "#7c8183", 0.6, haut=0.06, rond=0.1); [T.mettre(np.abs(T.t - q) - 0.45, "#8a8f91", 1, haut=0.35, rond=0.3) for q in (4.4, 16.6)]; T.c *= (0.94 + 0.08 * bruit3(T.P, 0.25, 62, 2))[..., None]
    def dome(T): ino(T); T.mettre(np.abs(T.s) - 0.08, "#7c8183", 0.35)
    o.cylindre(C, (0, 1, 0), [(13.8, 26.4), (13.8, 5.2)], N, virole, D=2.6, avant=(-1, 0, 0.3))
    o.cylindre(C, (0, 1, 0), [(4.0, 30.2), (10.0, 28.8), (13.8, 26.4)], N, dome, D=2.6, haut=ino, avant=(-1, 0, 0.3))
    ce = avec(acier, "#8a8f91", 63, "s", 0.25)
    for a in (35, 145, 215, 325): x, z = 16 + 11.6 * math.cos(math.radians(a)), 15.6 + 11.6 * math.sin(math.radians(a)); o.boite((x - 0.9, 0, z - 0.9), (x + 0.9, 7.0, z + 0.9), ce, "agdr", D=3, cle="pied"); o.boite((x - 1.6, 0, z - 1.6), (x + 1.6, 0.5, z + 1.6), ce, "agh", D=2, cle="semelle")
    def trappe(T): ino(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 2.5)) - 0.12, "#5d6264", 0.8, haut=-0.08, rond=0.05); [T.vis(T.w / 2 + 3.0 * math.cos(a), T.h_ / 2 + 3.0 * math.sin(a), 0.32) for a in np.arange(8) * math.pi / 4]
    o.cylindre((16, 31.4 - 1.6, 15.6), (0, 1, 0), [(3.6, 1.7), (3.6, 0)], 8, ce, D=4, haut=trappe)
    def niveau(T): T.fond("#2c3133"); T.mettre(T.rect(0.35, 0.5, T.w - 0.35, T.h_ - 0.5, 0.1), "#c9d4cf", 1); T.mettre(T.rect(0.35, T.h_ * 0.42, T.w - 0.35, T.h_ - 0.5, 0.1), "#5e8a86", 1); [T.mettre(T.rect(0.35, 1 + 1.4 * i, 0.8, 1.15 + 1.4 * i), "#1c1f20", 0.8) for i in range(8)]
    with o.place(12.55, 0, 28.48, ry=-15): o.boite((-0.8, 9.8, -0.1), (0.8, 21.6, 0.9), ce, "agdhb", a=(niveau, {"D": 5}), D=4)
    def fiche(T): acier(T, "#b9bcbc", 64); T.ombre_bord(0.1, 0.2); lignes(T, 0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.62, "#3a3f42", g=5, ep=0.2)
    with o.place(19.45, 0, 28.48, ry=15): o.boite((-2.7, 14.2, -0.1), (2.7, 18.4, 0.3), ce, "agdhb", a=(fiche, {"D": 5}), D=3)
    tube(o, (21.6, 6.8, 26.0), (21.6, 6.8, 29.0), 1.2, ce, 6, 4); bride(o, (21.6, 6.8, 29.0), (0, 0, 1), 2.0, 0.7, ce, 6, 5, "h", 6)
    with o.place(21.6, 6.8, 27.8, rx=-90): volant(o, (0, 0, 2.6), 1.7, rouge, 8, 0.4)
    tube(o, (21.6, 7.6, 27.8), (21.6, 9.4, 27.8), 0.4, ce, 4, 4)
    tube(o, (24.0, 27.6, 12.0), (24.0, 31.6, 12.0), 0.8, ce, 6, 3); tube(o, (24.0, 31.2, 12.4), (24.0, 31.2, 1.0), 0.8, ce, 6, 3, "ab")
    o.solide((3.4, 0, 3.0, 28.6, 27.4, 28.2), (7, 27.4, 6.6, 25, 31.4, 24.6))


@meuble("convoyeur", (1, 1, 1), matiere="metal", noms=("Tapis roulant", "Conveyor Belt", "Конвейер"))
def convoyeur(o):
    ch = avec(peinture, "#8a7a3c", 66, 0.6, 0.2); ac = avec(acier, "#83888a", 67, "s", 0.2)
    def bande(T):
        caoutchouc(T, "#2a2c2e", 68); T.c *= (0.90 + 0.16 * bruit3(P3(T.s * 0.7, T.t * 0.12, 1), 1, 69, 2))[..., None]; T.mettre(np.abs(((T.t + 2) % 8) - 4) - 0.10, "#17181a", 0.8, haut=0.10, rond=0.1); poussiere(T, 0.22, 70)
        for x in (0.45, T.w - 0.45): T.mettre(np.abs(T.s - x) - 0.10, "#55585a", 0.5)
    def flanc(T):
        ch(T); T.mettre(np.abs(T.t - 0.7) - 0.12, "#5e5328", 0.7, haut=0.1, rond=0.1); T.mettre(np.abs(T.t - T.h_ + 0.6) - 0.12, "#5e5328", 0.7, haut=0.1, rond=0.1)
        for x in (2, 6, 10, 14): T.mettre(T.disque(x, T.h_ / 2, 0.75), "#3b3e40", 1, haut=0.1, rond=0.1); T.vis(x, T.h_ / 2, 0.34)
    o.plan([(2.0, 11.4, 0), (14.0, 11.4, 0), (14.0, 11.4, 16), (2.0, 11.4, 16)], bande, D=4.5)
    for x, f in ((0.6, "g"), (14.0, "d")): o.boite((x, 8.4, 0), (x + 1.4, 12.4, 16), ch, "hbar", g=(flanc, {"D": 4}), d=(flanc, {"D": 4}), D=3, cle="rive")
    o.plan([(2.0, 8.8, 16), (14.0, 8.8, 16), (14.0, 8.8, 0), (2.0, 8.8, 0)], avec(caoutchouc, "#232527", 71), D=1.5)
    for z in (0.9, 15.1): o.cylindre((2.0, 10.1, z), (1, 0, 0), [(1.1, 12.0), (1.1, 0)], 4, ac, D=3, cle="rouleau")
    for x in (0.8, 13.8): o.boite((x, 0, 7.0), (x + 1.4, 8.4, 9.0), ch, "agdr", D=3, cle="jambe"); o.boite((x - 0.4, 0, 6.0), (x + 1.8, 0.6, 10.0), ch, "agdhr", D=2.5, cle="platine")
    o.boite((2.2, 3.4, 7.6), (13.8, 4.6, 8.4), ch, "ahbr", D=2.5)
    o.solide((0.6, 8.4, 0, 15.4, 11.4, 16), (0.6, 0, 6, 15.4, 8.4, 10), (0.6, 11.4, 0, 2.0, 12.4, 16), (14.0, 11.4, 0, 15.4, 12.4, 16))
