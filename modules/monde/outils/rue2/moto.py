"""Moto couchée (vehicules_moto de heraliz_loot, identifiant et collisions d'origine) : trail sans marque, tombé sur le flanc, pneu avant crevé, essence répandue."""
from outils_rue2 import *

ROUGE_, NOIR_ = "#7a352c", "#25272a"
alu = avec(acier, "#85898a", 3001, "s", 0.2); alu.__name__ = "alu"
noir = avec(plastique, NOIR_, 3002, 0.15, 0.4); noir.__name__ = "noir"
cadre = avec(peinture, "#33363a", 3003, 0.6, 0.25); cadre.__name__ = "cadre"


def coque(T): T.fond(ROUGE_); T.c *= (0.86 + 0.26 * bruit3(T.P, 0.25, 3004, 3))[..., None]; T.b += 0.25; T.c = mel(T.c, hexa("#6d604b"), 0.45 * lisse(0.50, 0.8, bruit3(T.P, 0.18, 3005, 3))); T.c = mel(T.c, hexa("#6e4429"), 0.8 * lisse(0.70, 0.80, bruit3(T.P, 0.35, 3006, 4))); T.mettre(np.abs(T.t - T.h_ * 0.5) - T.h_ * 0.09, "#c1bba8", 0.75)


def roue_moto(o, C, r, l):
    """Roue debout, axe des x : pneu à crampons, rayons percés des deux côtés, moyeu et disque."""
    C = np.asarray(C, float); N = 12
    def gomme(T): T.fond("#242527"); u = np.abs((T.s / T.w * 2 + np.abs(T.t / T.h_ - 0.5)) % 1 - 0.5); T.c = np.where((u < 0.28)[..., None], hexa("#323436"), T.c); T.h += 0.5 * (u < 0.28); T.c = mel(T.c, hexa("#75654c"), 0.40 * lisse(0.45, 0.8, bruit3(T.P, 0.4, 3011, 3)))
    def rayons(T):
        x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); a = np.arctan2(y, x); R = T.w / 2; n = 16 / (2 * math.pi); k = np.minimum(np.abs(((a * n + 0.30 * d / R) % 1) - 0.5), np.abs(((a * n - 0.30 * d / R) % 1) - 0.5)) / n * d; T.fond("#8c9091"); g = d > R * 0.78; T.c = np.where(g[..., None], hexa("#222325") * (0.8 + 0.5 * np.sqrt(np.clip(1 - ((d / R - 0.89) / 0.11) ** 2, 0, 1)))[..., None], T.c); T.mettre(np.abs(d - R * 0.74) - R * 0.035, "#6b6f70", 0.9)
        T.mettre(np.where(d < R * 0.40, np.abs(d - R * 0.32) - R * 0.06, 9), "#5f6364", 1); T.mettre(np.where(np.abs(d - R * 0.32) < R * 0.05, 0.2 - np.abs(((a * 9 / math.pi) % 1) - 0.5) * 0.5, 9), "#1a1b1c", 0.8); T.a = np.where((k < 0.15) | (d > R * 0.70) | (d < R * 0.40), 1.0, 0.0) * (d < R)
    with o.piece("roue_moto_%d" % round(r * 10)):
        o.cylindre(C - np.array([l / 2, 0, 0]), (1, 0, 0), [(r, l), (r, 0)], N, gomme, D=2.6, cle="gomme")
        for s in (-1, 1): x = C[0] + s * l * 0.30; q = [(x, C[1] + r, C[2] + r * s), (x, C[1] + r, C[2] - r * s), (x, C[1] - r, C[2] - r * s), (x, C[1] - r, C[2] + r * s)]; ajouree(o.plan(q, rayons, "rayons", 4))
        o.cylindre(C - np.array([l * 0.6, 0, 0]), (1, 0, 0), [(r * 0.16, l * 1.2), (r * 0.16, 0)], 6, alu, D=3, haut=alu, bas=alu, cle="moyeu")


@meuble("motorcycle_2", (1, 1, 1), matiere="metal")
def motorcycle_2(o):
    with o.place(4.4, 4.6, 5.0, rz=-77, ry=4):                                                               # debout dans ce repère : l'avant vers -z, le haut vers +y
        roue_moto(o, (0, 9.4, -17.4), 9.4, 2.8); roue_moto(o, (0, 9.0, 18.0), 9.0, 3.8)
        for x in (-2.7, 2.7): tube(o, (x, 9.4, -17.4), (x, 17.5, -13.8), 0.95, cadre, 6, 3, "a"); tube(o, (x, 17.5, -13.8), (x, 25.4, -10.4), 0.7, alu, 6, 3, "b"); tube(o, (x, 9.0, 18.0), (x * 0.9, 10.4, 5.0), 0.75, cadre, 5, 3)
        for a, b, r in (((0, 23.0, -11.0), (0, 8.6, -5.0), 1.0), ((0, 8.6, -5.0), (0, 7.6, 5.0), 0.9), ((0, 7.6, 5.0), (0, 19.0, 8.0), 0.9), ((0, 21.0, -9.6), (0, 19.0, 10.0), 0.9), ((0, 11.0, 7.0), (0, 18.4, 15.0), 0.7)): tube(o, a, b, r, cadre, 5, 3)
        def ailettes(T): fonte(T, "#55585a", 3021, 0.35); k = np.abs((T.t / 0.9) % 1 - 0.5); T.c *= (0.55 + 0.6 * (k < 0.27))[..., None]; T.h += 0.8 * (k < 0.27)
        def carter(T): fonte(T, "#5f6263", 3022, 0.35); T.mettre(np.abs(T.disque(T.w * 0.5, T.h_ * 0.5, T.h_ * 0.36)) - 0.15, "#2b2d2e", 0.7); [T.vis(T.w * 0.5 + T.h_ * 0.36 * math.cos(a), T.h_ * 0.5 + T.h_ * 0.36 * math.sin(a), 0.28) for a in np.arange(6) * math.pi / 3]
        o.boite((-3.6, 6.4, -4.2), (3.6, 11.8, 5.6), carter, "agdrhb", D=3); o.boite((-2.6, 11.8, -4.0), (2.6, 17.4, 1.8), ailettes, "agdrh", D=3)
        for s in (-1, 1): q = [(0, 24.6, -9.0), (0, 23.4, 3.0), (4.0 * s, 18.4, 3.4), (4.4 * s, 18.0, -8.4)]; o.plan(q if s > 0 else [q[1], q[0], q[3], q[2]], coque, "reservoir", 3.2, double=True)
        o.plan([(4.4, 18.0, -8.4), (0, 24.6, -9.0), (-4.4, 18.0, -8.4), (-4.4, 18.0, -8.4)][::-1], coque, D=3, double=True)
        def selle(T): tissu(T, "#2a2826", 3031, 0.04, 0.4); T.c = mel(T.c, hexa("#b59a5c"), 0.9 * (bruit3(T.P, 0.35, 3032, 3) > 0.72))
        with o.place(0, 0, 0, rx=-5, pivot=(0, 20, 3)): o.coussin((-2.8, 18.8, 2.8), (2.8, 21.6, 17.4), selle, 0.9, "agdr", D=3)
        for x in (-3.2, 3.2): o.plan([(x, 18.8, 5.0), (x, 19.6, 19.0), (x * 0.9, 15.2, 19.0), (x, 14.0, 8.0)] if x < 0 else [(x, 19.6, 19.0), (x, 18.8, 5.0), (x, 14.0, 8.0), (x * 0.9, 15.2, 19.0)], coque, "flanc", 3, double=True)
        o.plan([(-2.6, 19.4, 17.0), (2.6, 19.4, 17.0), (2.2, 17.6, 25.4), (-2.2, 17.6, 25.4)], noir, D=2.6, double=True); o.boite((-2.0, 17.6, 23.6), (2.0, 19.4, 24.8), avec(plastique, "#771c17", 3041, 0.3), "agdhr", D=3)
        o.plan([(-2.4, 19.6, -24.4), (2.4, 19.6, -24.4), (2.4, 21.0, -11.6), (-2.4, 21.0, -11.6)], coque, D=3, double=True)
        def phare(T): T.fond("#c0c6c1"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(T.w * 0.42 - d, "#1b1c1d", 1); T.mettre(T.poly([(1.2, 1.0), (3.4, 0.8), (2.6, 2.6), (3.8, 3.6), (1.6, 3.4)]), "#131414", 0.95)
        o.cylindre((0, 22.8, -12.4), (0, 0, -1), [(2.9, 2.0), (2.2, 0)], 8, noir, D=3, haut=phare, avant=(0, -1, 0))
        fil(o, [(-8.6, 26.0, -6.8), (-3.0, 26.4, -9.6), (3.0, 26.4, -9.6), (8.6, 26.0, -6.8)], 0.55, alu, 5, 3)
        for s in (-1, 1): tube(o, (6.0 * s, 26.15, -8.1), (9.4 * s, 25.9, -6.4), 0.85, noir, 6, 3, "b", cle="poignee"); fil(o, [(5.6 * s, 26.6, -8.6), (7.2 * s, 29.6, -8.8)], 0.25, noir, 3, 3, cle="tige"); o.boite((6.0 * s, 29.4, -9.3), (9.2 * s, 31.4, -8.7), noir, "agdhr", D=3, cle="retro")
        fil(o, [(3.4, 13.0, -4.0), (4.6, 7.6, -5.0), (4.8, 6.6, 4.0)], 0.75, avec(fonte, "#6b5444", 3042, 0.7), 5, 3); tube(o, (4.8, 6.6, 4.0), (5.0, 9.4, 21.0), 1.5, avec(fonte, "#6f7172", 3043, 0.5), 7, 3, "ab", r1=1.7)
        for s in (-1, 1): tube(o, (3.0 * s, 7.4, 3.0), (6.4 * s, 7.2, 3.4), 0.6, noir, 5, 3, "b", cle="repose")
    def flaque(T): T.fond("#1b1a17"); q = bruit3(T.P, 0.22, 3051, 3); T.b += 0.6; T.c = mel(T.c, hexa("#3d3a30"), 0.4 * lisse(0.4, 0.7, q)); d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)); T.a = np.where(d + 0.7 * (q - 0.5) < 0.72, 1.0, 0.0)
    ajouree(o.plan([(4, 0.12, -8), (30, 0.12, -8), (30, 0.12, 12), (4, 0.12, 12)], flaque, D=2)); o.solide((0, 0, -21, 27, 16, 32))


@meuble("motorcycle_2_loin", (1, 1, 1), matiere="metal")
def motorcycle_2_loin(o):
    """De loin : la silhouette découpée, posée sur le flanc, et le réservoir."""
    def f(T):
        z, y = T.s - 27.0, T.h_ - T.t; T.fond("#33363a"); T.a[:] = 0
        for zc, yc, r in ((-17.4, 9.4, 9.4), (18.0, 9.0, 9.0)): d = np.hypot(z - zc, y - yc); T.a = np.where((d < r) & ((d > r * 0.72) | (d < r * 0.3)), 1.0, T.a); T.c = np.where((d < r)[..., None], hexa("#242527"), T.c)
        for p, c in (([(-9, 24.6), (3, 23.4), (4, 17), (-9, 17)], ROUGE_), ([(3, 21.6), (20, 21), (24, 18), (8, 14)], "#2a2826"), ([(-6, 17), (6, 17), (7, 6), (-6, 6)], "#55585a"), ([(-18.6, 9), (-16, 9), (-9, 26), (-11.5, 26)], "#7d8182"), ([(-24, 20.5), (-12, 21.5), (-12, 19.5), (-24, 18.8)], ROUGE_)): s, t = T.s, T.t; T.s, T.t = z, y; d = T.poly(p); T.s, T.t = s, t; T.a = np.where(d < 0, 1.0, T.a); T.c = np.where((d < 0)[..., None], hexa(c), T.c)
    with o.place(4.4, 4.6, 5.0, rz=-77, ry=4):
        for x in (-1.2, 1.2): o.plan([(x, 28, -27), (x, 28, 27), (x, 0, 27), (x, 0, -27)], f, "silhouette", 1.2, double=True)
        o.boite((-3.6, 17.6, -8.6), (3.6, 22.6, 3.0), coque, "agdrh", D=1.2)
