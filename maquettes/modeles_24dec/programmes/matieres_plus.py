"""Matières en plus de celles d'atelier3d (mêmes aides : Graphe, salir...)."""
import atelier3d as at
from atelier3d import Graphe, salir, tole_peinte  # noqa: F401


def jauge(nom, cx, cy, r, axe="z", fond=(0.62, 0.60, 0.54), aiguille=55.0):
    """Cadran rond de manomètre vu de face : fond clair, graduations, zone rouge, aiguille (aucun chiffre)."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    u = g.m2("SUBTRACT", cx, p[0]) if axe == "z" else g.m2("SUBTRACT", p[2], cx)
    dx, dy = u, g.m2("SUBTRACT", p[1], cy)
    d = g.fois(g.m2("SQRT", g.plus(g.fois(dx, dx), g.fois(dy, dy))), 1.0 / r)
    a = g.fois(g.m2("ARCTAN2", dy, dx), 1.0 / (2 * math.pi))
    f = g.m2("FRACT", g.plus(g.fois(a, 16.0), 100.5))
    trait = g.plage(g("Math", {0: g.m2("SUBTRACT", f, 0.5)}, operation="ABSOLUTE"), 0.13, 0.20, 1.0, 0.0)
    trait = g.fois(trait, g.fois(g.plage(d, 0.68, 0.72), g.plage(d, 0.90, 0.94, 1.0, 0.0)))
    trait = g.fois(trait, g.plage(dy, -0.55 * r, -0.45 * r))
    rouge = g.fois(g.fois(g.plage(d, 0.68, 0.72), g.plage(d, 0.90, 0.94, 1.0, 0.0)), g.fois(g.plage(dx, 0.25 * r, 0.32 * r), g.plage(dy, -0.3 * r, -0.2 * r)))
    c = g.melange(fond, (0.55, 0.035, 0.02), rouge)
    c = g.melange(c, (0.015, 0.014, 0.013), trait)
    t = math.radians(aiguille)
    q = g.plus(g.fois(dx, math.cos(t)), g.fois(dy, math.sin(t)))
    e = g("Math", {0: g.plus(g.fois(dx, -math.sin(t)), g.fois(dy, math.cos(t)))}, operation="ABSOLUTE")
    aig = g.fois(g.fois(g.plage(e, 0.045 * r, 0.075 * r, 1.0, 0.0), g.plage(q, -0.2 * r, -0.15 * r)), g.plage(q, 0.70 * r, 0.76 * r, 1.0, 0.0))
    aig = g.maxi(aig, g.plage(d, 0.12, 0.16, 1.0, 0.0))
    c = g.melange(c, (0.03, 0.02, 0.018), aig)
    c = salir(g, c, 0.6, 0.6)
    return g.finir(c, 0.25, 0.0, None, 0.6)


def gomme(nom, couleur=(0.020, 0.020, 0.021), arete=(0.095, 0.092, 0.088), usure=0.7, poussiere=0.35, sol=None):
    """Caoutchouc noir : mat, arêtes grises, poussière au creux."""
    g = Graphe(nom)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(g.bruit(0.8, 4, 0.6), 0.3, 0.7, 0.75, 1.30, doux=False), g.plage(g.hasard(), 0, 1, 0.85, 1.2, doux=False)))
    if poussiere:
        c = g.melange(c, (0.17, 0.14, 0.10), g.fois(g.plage(g.bruit(2.6, 5, 0.65, graine=3), 0.42, 0.72), poussiere))
    c = salir(g, c, 0.75, 1.0, (0.004, 0.004, 0.004), sol=sol)
    c = g.melange(c, arete, g.fois(g.aretes(0.30, 0.01, 0.13, 0.4), usure))
    return g.finir(c, 0.75, 0.0, g.relief(g.bruit(0.35, 3, 0.6), 0.12, 0.05), 0.25)


def verre_lampe(nom, allume, eteint, est_allume, cx, cy, r, axe="z", force=6.0):
    """Voyant rond bombé : point chaud si allumé, reflet froid sinon."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    u = g.m2("SUBTRACT", p[0], cx) if axe == "z" else g.m2("SUBTRACT", p[2], cx)
    v = g.m2("SUBTRACT", p[1], cy)
    d = g.fois(g.m2("SQRT", g.plus(g.fois(u, u), g.fois(v, v))), 1.0 / r)
    if est_allume:
        c = g.melange(g.melange(tuple(0.35 * q + 0.65 for q in allume), allume, g.plage(d, 0.05, 0.62)), tuple(0.35 * q for q in allume), g.plage(d, 0.70, 1.10))
        vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
        g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, force, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
        return g.m
    du, dv = g.m2("ADD", u, 0.32 * r), g.m2("SUBTRACT", v, 0.36 * r)
    if axe == "z":
        du = g.m2("SUBTRACT", u, 0.32 * r)
    e = g.fois(g.m2("SQRT", g.plus(g.fois(du, du), g.fois(dv, dv))), 1.0 / r)
    c = g.melange(eteint, tuple(0.35 * q for q in eteint), g.plage(d, 0.35, 1.05))
    c = g.melange(c, (0.55, 0.57, 0.58), g.plage(e, 0.12, 0.34, 0.75, 0.0))
    return g.finir(c, 0.2, 0.0, None, 0.6)


def toile(nom, couleur, pas=0.42, usure=0.5, crasse=0.8, trame=0.30, tache=0.35, tache_c=(0.05, 0.035, 0.02), axes="xy", distance=1.4):
    """Toile tissée (jute, sangle, coton) : fils croisés en relief, usure claire, taches."""
    import math
    g = Graphe(nom)
    uv = g.uv(1.0, melange=False)
    p = g("SeparateXYZ", {0: uv}, sortie=None).outputs
    w = g.fois(g.plus(g.bruit(3.0, 3, 0.5, graine=5), -0.5), 0.9)
    def fil(k, q):
        s = g("Math", {0: g.fois(g.plus(p[k], g.fois(w, q)), 2 * math.pi / pas)}, operation="SINE")
        return g.plage(s, -1, 1, 0, 1, doux=False)
    a, b = fil(0, 1.0), fil(1, 0.7)
    h = g.fois(g.plus(g.fois(a, 0.55), g.fois(b, 0.45)), 1.0)
    ton = g.fois(g.plage(h, 0.1, 0.9, 1 - trame, 1 + trame, doux=False), g.plage(g.bruit(2.2, 5, 0.6), 0.3, 0.7, 0.80, 1.20, doux=False))
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, ton)
    if tache:
        c = g.melange(c, tache_c, g.fois(g.plage(g.bruit(3.6, 5, 0.65, graine=9), 0.52, 0.70), tache))
    c = salir(g, c, crasse, distance)
    c = g.melange(c, g.teinte(c, 0.7, 1.9), g.fois(g.aretes(0.35, 0.01, 0.15, 0.4), usure))
    return g.finir(c, 0.95, 0.0, g.relief(h, 0.55, 0.08), 0.1)


def carton(nom, couleur=(0.36, 0.215, 0.105), crasse=0.75, distance=1.3, coulures=0.15, taches=0.25, usure=0.5, variation=0.06):
    """Carton ondulé : grain fin, fibres, arêtes écrasées plus claires, taches d'humidité."""
    g = Graphe(nom)
    ton = g.fois(g.plage(g.bruit(5.0, 4, 0.55), 0.3, 0.7, 0.88, 1.12, doux=False), g.plage(g.bruit(0.5, 4, 0.6, etire=(5, 1, 1)), 0.3, 0.7, 0.94, 1.07, doux=False))
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(ton, g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False)))
    if taches:
        c = g.melange(c, (0.13, 0.070, 0.030), g.fois(g.plage(g.bruit(3.4, 5, 0.65, graine=8), 0.55, 0.72), taches))
    c = salir(g, c, crasse, distance, (0.045, 0.026, 0.012), coulures=coulures)
    c = g.melange(c, g.teinte(c, 0.75, 1.8), g.fois(g.aretes(0.32, 0.006, 0.12, 0.35), usure))
    return g.finir(c, 0.95, 0.0, g.relief(g.bruit(0.45, 4, 0.65), 0.18, 0.05), 0.1)


def raies(nom, c1, c2, pas=2.6, ecaille=0.5, angle=1.0):
    """Bande d'avertissement à deux couleurs, peinte sur la tôle, éclats jusqu'à l'acier."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    u = g.m2("FRACT", g.fois(g.plus(g.plus(p[0], p[2]), g.plus(g.fois(p[1], angle), 100.0)), 1.0 / pas))
    r = g.plage(g("Math", {0: g.m2("SUBTRACT", u, 0.5)}, operation="ABSOLUTE"), 0.235, 0.265)
    c = g.melange(c1, c2, r)
    c = g.teinte(c, 1.0, g.plage(g.bruit(3.0, 4, 0.6, graine=2), 0.3, 0.7, 0.82, 1.12, doux=False))
    s = g.separer(g.image("PaintedMetal004", "Color", g.uv(18.0)))
    eclat = g.plage(g.m2("SUBTRACT", s[0], s[1]), 0.30, 0.62, 1.0, 0.0)
    nu = g.fois(eclat, g.plage(g.bruit(3.0, 3, 0.6, graine=5), 0.62 - 0.25 * ecaille, 0.80 - 0.25 * ecaille))
    nu = g.maxi(nu, g.fois(g.aretes(0.30, 0.01, 0.13, 0.7, 1.2), 0.9))
    c = g.melange(c, (0.17, 0.155, 0.14), nu)
    c = salir(g, c, 0.7, 0.9, coulures=0.35)
    return g.finir(c, 0.55, g.fois(nu, 0.4), g.relief(g.inv(nu), 0.35, 0.07), 0.15)


def panneau_perce_rond(nom, cx, cz, pas=0.52, r=0.15, couleur=(0.40, 0.40, 0.39)):
    """Tôle d'acier percée de trous ronds, enroulée autour d'un axe vertical (pare-chaleur)."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    a = g.fois(g.m2("ARCTAN2", g.m2("SUBTRACT", p[2], cz), g.m2("SUBTRACT", p[0], cx)), 15 / (2 * math.pi))
    v = g.fois(p[1], 1.0 / pas)
    ligne = g.m2("FLOOR", v)
    dec = g.fois(g.m2("FRACT", g.fois(ligne, 0.5)), 1.0)
    fx = g.m2("SUBTRACT", g.m2("FRACT", g.plus(g.plus(a, dec), 100.0)), 0.5)
    fy = g.m2("SUBTRACT", g.m2("FRACT", v), 0.5)
    d = g.m2("SQRT", g.plus(g.fois(fx, fx), g.fois(fy, fy)))
    trou = g.plage(d, r / pas, r / pas + 0.08, 1.0, 0.0)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(1.5, 5, 0.65), 0.3, 0.7, 0.7, 1.2, doux=False))
    c = salir(g, c, 0.7, 0.8, coulures=0.3)
    c = g.melange(c, (0.004, 0.004, 0.004), trou)
    return g.finir(c, 0.4, 0.4, g.relief(g.inv(trou), 0.4, 0.06), 0.4)


def dome_gyro(nom, cx, cy, cz, allume):
    """Dôme de gyrophare : plastique orange strié ; allumé, l'ampoule brille au milieu."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    a = g.fois(g.m2("ARCTAN2", g.m2("SUBTRACT", p[2], cz), g.m2("SUBTRACT", p[0], cx)), 22 / (2 * math.pi))
    s = g.plage(g("Math", {0: g.fois(a, 2 * math.pi)}, operation="SINE"), -1, 1, 0.78, 1.18, doux=False)
    h = g("Math", {0: g.m2("SUBTRACT", p[1], cy)}, operation="ABSOLUTE")
    if allume:
        c = g.melange((1.0, 0.80, 0.42), (1.0, 0.30, 0.012), g.plage(h, 0.05, 0.75))
        c = g.teinte(c, 1.0, s)
        vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
        g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, 3.0, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
        return g.m
    c = g.teinte(g.melange((0.40, 0.085, 0.006), (0.22, 0.045, 0.004), g.plage(h, 0.0, 0.9)), 1.0, s)
    c = salir(g, c, 0.6, 0.6)
    return g.finir(c, 0.18, 0.0, None, 0.7)


def film_plastique(nom, couleur, crasse=0.7):
    """Pain d'explosif sous film plastique : couleur mate dessous, plis et reflets du film dessus."""
    g = Graphe(nom)
    ton = g.fois(g.plage(g.bruit(3.0, 4, 0.55), 0.3, 0.7, 0.84, 1.18, doux=False), g.plage(g.bruit(0.4, 3, 0.6), 0.3, 0.7, 0.93, 1.07, doux=False))
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, ton)
    pli = g.plage(g.bruit(1.3, 6, 0.75, etire=(1.0, 1.0, 2.6), graine=4), 0.56, 0.70)              # plis brillants
    c = g.melange(c, g.teinte(c, 0.55, 2.3), g.fois(pli, 0.40))
    c = salir(g, c, crasse, 0.9, (0.018, 0.018, 0.008))
    c = g.melange(c, g.teinte(c, 0.6, 2.4), g.fois(g.aretes(0.30, 0.01, 0.14, 0.35), 0.55))
    return g.finir(c, 0.22, 0.0, g.relief(g.bruit(0.9, 5, 0.7, etire=(1, 1, 2)), 0.35, 0.10), 0.6)


def ecran_c4(nom, x0, x1, z0, z1, cadres):
    """Verre de l'écran du minuteur vu du dessus : noir rougeâtre, segments éteints à peine visibles, reflet en biais."""
    import numpy as np
    from PIL import Image
    import bpy
    from base import CUIT
    from explosifs3d import image_chiffre
    E = 60
    W, H = round((x1 - x0) * E), round((z1 - z0) * E)
    a = np.zeros((H, W, 3)) + np.array([0.030, 0.012, 0.011])
    yy, xx = np.mgrid[0:H, 0:W]
    u, v = xx / W * 2 - 1, yy / H * 2 - 1
    a *= (1.15 - 0.55 * (np.abs(u) ** 3 + np.abs(v) ** 3))[..., None]
    for (cx0, cx1, cz0, cz1) in cadres:
        w, h = round((cx1 - cx0) * E), round((cz1 - cz0) * E)
        al = np.clip(image_chiffre(8, w, h)[0][..., 0] - 0.45, 0, 0.55) / 0.55
        px, py = round((cx0 - x0) * E), round((cz0 - z0) * E)
        a[py:py + h, px:px + w] += al[..., None] * np.array([0.055, 0.010, 0.008])
    r = np.clip(1 - np.abs((u * 0.9 + v * 0.7) - 0.75) / 0.22, 0, 1) * 0.045 + np.clip(1 - np.abs((u * 0.9 + v * 0.7) - 0.33) / 0.05, 0, 1) * 0.03
    a += r[..., None] * np.array([0.9, 0.95, 1.0])
    CUIT.mkdir(exist_ok=True)
    f = CUIT / "ecran_c4.png"
    Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f)
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    uv = g("CombineXYZ", {0: g.plage(p[0], x0, x1, 0, 1, doux=False), 1: g.plage(p[2], z1, z0, 0, 1, doux=False)})
    t = g.n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(f), check_existing=False)
    t.extension = "EXTEND"
    g.l.new(uv, t.inputs[0])
    g.l.new(g("Emission", {0: t.outputs[0], 1: 1.0}), g.n["Material Output"].inputs[0])
    return g.m


def voyant_dessus(nom, cx, cz, r):
    """Voyant rouge allumé, vu du dessus."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    u, v = g.m2("SUBTRACT", p[0], cx), g.m2("SUBTRACT", p[2], cz)
    d = g.fois(g.m2("SQRT", g.plus(g.fois(u, u), g.fois(v, v))), 1.0 / r)
    c = g.melange(g.melange((1.0, 0.72, 0.62), (1.0, 0.06, 0.03), g.plage(d, 0.05, 0.60)), (0.30, 0.008, 0.005), g.plage(d, 0.70, 1.15))
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, 2.0, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
    return g.m


def corde(nom, couleur, pas=0.34, crasse=0.75):
    """Corde de chanvre torsadée : brins en biais, fibres, salissures (projection par la position)."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    s = g.plus(g.plus(p[0], p[1]), p[2])
    b = g("Math", {0: g.fois(g.plus(s, g.fois(g.bruit(0.8, 3, 0.5), 0.25)), 2 * math.pi / pas)}, operation="SINE")
    h = g.plage(b, -1, 1, 0, 1, doux=False)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(h, 0.0, 0.8, 0.60, 1.14, doux=False), g.plage(g.bruit(0.5, 5, 0.7), 0.3, 0.7, 0.8, 1.2, doux=False)))
    c = salir(g, c, crasse, 0.8, (0.040, 0.026, 0.013))
    return g.finir(c, 0.95, 0.0, g.relief(h, 0.6, 0.08), 0.1)


def scotch(nom, couleur=(0.255, 0.262, 0.270)):
    """Ruban adhésif gris armé : trame fine, plis, reflets satinés, poussière collée aux bords."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    s = g("Math", {0: g.fois(g.plus(p[0], p[1]), 2 * math.pi / 0.16)}, operation="SINE")
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(s, -1, 1, 0.94, 1.05, doux=False), g.plage(g.bruit(1.6, 5, 0.6, etire=(1.5, 1, 1)), 0.3, 0.7, 0.75, 1.25, doux=False)))
    pli = g.plage(g.bruit(0.9, 6, 0.75, etire=(1, 1, 3), graine=5), 0.58, 0.70)
    c = g.melange(c, g.teinte(c, 0.6, 1.8), g.fois(pli, 0.5))
    c = salir(g, c, 0.85, 0.7, (0.040, 0.032, 0.022))
    c = g.melange(c, (0.50, 0.50, 0.50), g.fois(g.aretes(0.25, 0.01, 0.14, 0.4), 0.5))
    return g.finir(c, 0.30, 0.15, g.relief(g.bruit(0.7, 5, 0.7), 0.35, 0.08), 0.6)


def tresse(nom, clair, sombre_, pas=0.55):
    """Mèche tressée : losanges clairs et sombres."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    w = g.plus(p[0], p[1])
    a = g("Math", {0: g.fois(g.plus(p[2], w), 2 * math.pi / pas)}, operation="SINE")
    b = g("Math", {0: g.fois(g.m2("SUBTRACT", p[2], w), 2 * math.pi / pas)}, operation="SINE")
    h = g.plage(g.maxi(a, b), 0.0, 0.9)
    c = g.melange(sombre_, clair, h)
    c = g.teinte(c, 1.0, g.plage(g.bruit(0.6, 4, 0.65), 0.3, 0.7, 0.8, 1.2, doux=False))
    c = salir(g, c, 0.6, 0.5)
    return g.finir(c, 0.9, 0.0, g.relief(h, 0.5, 0.05), 0.1)


def braise(nom, cx, cy, cz):
    """Bout de mèche incandescent."""
    g = Graphe(nom)
    v = g.bruit(0.28, 5, 0.7)
    c = g.melange((1.0, 0.16, 0.01), (1.0, 0.70, 0.22), g.plage(v, 0.40, 0.62))
    c = g.melange(c, (0.10, 0.018, 0.006), g.plage(g.bruit(0.22, 4, 0.7, graine=4), 0.60, 0.70))
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, 2.5, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
    return g.m


def _usure_papier(g, c, usure, crasse=0.65):
    """Papier ou tôle imprimée : arêtes blanchies, petites rayures, salissures."""
    s = g.separer(g.image("PaintedMetal004", "Color", g.uv(16.0)))
    eclat = g.plage(g.m2("SUBTRACT", s[0], s[1]), 0.30, 0.62, 1.0, 0.0)
    nu = g.fois(eclat, g.plage(g.bruit(2.2, 4, 0.6, graine=5), 0.62 - 0.35 * usure, 0.78 - 0.35 * usure))
    nu = g.maxi(nu, g.fois(g.aretes(0.22, 0.01, 0.13, 0.55, 0.9), 0.9))
    c = g.teinte(c, 1.0, g.plage(g.bruit(2.6, 4, 0.55, graine=2), 0.3, 0.7, 0.86, 1.10, doux=False))
    c = g.melange(c, (0.50, 0.49, 0.46), g.fois(nu, 0.85))
    return salir(g, c, crasse, 0.7, coulures=0.15)


def etiquette_ronde(nom, image, cx, cz, y0, y1, usure=0.3):
    """Étiquette enroulée autour d'un axe vertical ; le milieu du dessin est au sud (devant)."""
    import math
    import bpy
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    a = g.m2("ARCTAN2", g.m2("SUBTRACT", p[0], cx), g.m2("SUBTRACT", p[2], cz))
    # deux motifs par tour, centrés à 1/4 et 3/4 : le devant tombe au milieu du premier
    u = g.m2("FRACT", g.plus(g.fois(a, 1 / (2 * math.pi)), 1.25))
    uv = g("CombineXYZ", {0: u, 1: g.plage(p[1], y0, y1, 0, 1, doux=False)})
    t = g.n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(image), check_existing=False)
    t.extension = "REPEAT"
    g.l.new(uv, t.inputs[0])
    return g.finir(_usure_papier(g, t.outputs[0], usure), 0.42, 0.0, None, 0.4)


def dessin_plat(nom, image, u0, u1, v0, v1, axe, usure=0.3):
    """Dessin posé à plat : axe z (vu de face : u = x, v = y) ou y (vu du dessus : u = x, v = z, haut du dessin au nord)."""
    import bpy
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    a = g.plage(p[0], min(u0, u1), max(u0, u1), 0 if u0 < u1 else 1, 1 if u0 < u1 else 0, doux=False)
    b = g.plage(p[1], v0, v1, 0, 1, doux=False) if axe == "z" else g.plage(p[2], v0, v1, 1, 0, doux=False)
    t = g.n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(image), check_existing=False)
    t.extension = "EXTEND"
    g.l.new(g("CombineXYZ", {0: a, 1: b}), t.inputs[0])
    return g.finir(_usure_papier(g, t.outputs[0], usure), 0.45, 0.0, None, 0.35)


def jute_fin(nom, couleur, fil=0.085, crasse=0.80, distance=1.8, huile=(), huile_c=(0.026, 0.019, 0.012), usure=0.75, plis=0.55, use_c=1.75):
    """Jute terne : brins très fins et irréguliers (aucune trame régulière), grandes zones passées, plis marqués, taches d'huile à bord net, arêtes usées.
    huile : (x, y, z, rayon) dans l'espace du modèle."""
    g = Graphe(nom)
    brins = None
    for k, e in enumerate(((13, 1, 1), (1, 13, 1), (1, 1, 13))):
        b = g.bruit(0.085, 3, 0.65, etire=e, graine=k + 1)
        brins = b if brins is None else g.plus(brins, b)
    brins = g.fois(brins, 1 / 3)
    ton = g.plage(brins, 0.40, 0.60, 1 - fil, 1 + fil, doux=False)
    ton = g.fois(ton, g.plage(g.bruit(4.6, 5, 0.62, graine=5), 0.30, 0.70, 0.78, 1.20, doux=False))
    ton = g.fois(ton, g.plage(g.bruit(1.2, 4, 0.60, graine=6), 0.30, 0.70, 0.93, 1.07, doux=False))
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, ton)
    c = g.melange(c, g.teinte(c, 0.70, 1.15), g.plage(g.bruit(3.1, 4, 0.6, graine=8), 0.45, 0.70))                # zones délavées
    # plis : lignes de creux irrégulières, sombres, bord clair
    r = g("Math", {0: g.plus(g.bruit(3.4, 2.5, 0.45, etire=(1.0, 1.0, 1.7), graine=12), -0.5)}, operation="ABSOLUTE")
    zone = g.plage(g.bruit(4.0, 2, 0.5, graine=14), 0.40, 0.58)
    pli = g.fois(g.plage(r, 0.0, 0.028, 1.0, 0.0), zone)
    c = g.melange(c, g.teinte(c, 1.05, 0.50), g.fois(pli, plis))
    haut = g.fois(g.plage(r, 0.0, 0.11, 0.0, 1.0), 1.0)
    # taches d'huile
    if huile:
        p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
        w = g.fois(g.plus(g.bruit(1.5, 5, 0.62, graine=21), -0.5), 1.5)
        for x, y, z, ray in huile:
            d = None
            for k, v in enumerate((x, y, z)):
                q = g.m2("SUBTRACT", p[k], v)
                q = g.fois(q, q)
                d = q if d is None else g.plus(d, q)
            d = g.plus(g.fois(g.m2("SQRT", d), 1.0 / ray), g.fois(w, 0.55 / ray))
            c = g.melange(c, huile_c, g.fois(g.plage(d, 0.80, 0.98, 1.0, 0.0), 0.62))
            c = g.melange(c, huile_c, g.fois(g.fois(g.plage(d, 0.80, 0.92), g.plage(d, 0.95, 1.06, 1.0, 0.0)), 0.35))       # auréole plus sombre au bord
    c = salir(g, c, crasse, distance, (0.024, 0.017, 0.010))
    pt = g("NewGeometry", sortie=None).outputs["Pointiness"]
    use = g.fois(g.plage(pt, 0.512, 0.560), g.plage(g.bruit(0.9, 5, 0.65, graine=9), 0.36, 0.60))
    c = g.melange(c, g.teinte(c, 0.72, use_c), g.fois(use, usure))
    c = g.melange(c, g.teinte(c, 0.72, use_c), g.fois(g.aretes(0.30, 0.01, 0.16, 0.6), usure * 0.8))
    n = g.relief(haut, 0.55 * min(1.0, plis * 1.6), 0.22)
    return g.finir(c, 0.97, 0.0, g.relief(brins, 0.16, 0.03, n), 0.06)


# ------------------------------------------------------------------------------------------------------- lampes (24/12)
def email_peint(nom, couleur, eclats=0.5, rouille=(0.23, 0.070, 0.018), crasse=0.7):
    """Tôle émaillée : fond brillant profond, éclats noirs auréolés de rouille, coulures fines, arêtes ébréchées."""
    g = Graphe(nom)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(3.5, 4, 0.55), 0.3, 0.7, 0.82, 1.20, doux=False))
    b = g.bruit(1.35, 5, 0.62, graine=3)
    s = 0.700 - 0.10 * eclats
    aur = g.plage(b, s - 0.055, s)
    c = g.melange(c, rouille, g.fois(aur, 0.80))
    c = g.melange(c, (0.018, 0.013, 0.010), g.plage(b, s + 0.005, s + 0.020))
    co = g.fois(g.plage(g.bruit(0.8, 4, 0.6, etire=(1, 9, 1), graine=4), 0.56, 0.74), 0.40)
    c = g.melange(c, tuple(0.8 * v for v in rouille), co)
    c = salir(g, c, crasse, 1.2, (0.016, 0.015, 0.012))
    a = g.aretes(0.22, 0.01, 0.13, 0.8)
    c = g.melange(c, (0.42, 0.40, 0.34), g.fois(a, 0.75))
    return g.finir(c, g.plage(aur, 0, 1, 0.22, 0.75, doux=False), 0.0, None, 0.55)


def email_eclaire(nom, cx, cz, cy, r):
    """Dedans d'abat-jour émaillé blanc, éclairé par son ampoule : chaud et clair au centre, doré au bord, quelques piqûres de rouille."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    x, z = g.m2("SUBTRACT", p[0], cx), g.m2("SUBTRACT", p[2], cz)
    d = g.fois(g.m2("SQRT", g.plus(g.fois(x, x), g.fois(z, z))), 1.0 / r)
    c = g.melange((1.0, 0.86, 0.56), (1.0, 0.62, 0.24), g.plage(d, 0.15, 0.62))
    c = g.melange(c, (0.74, 0.35, 0.10), g.plage(d, 0.60, 0.98))
    t = g.plage(g.bruit(1.5, 4, 0.6, graine=6), 0.35, 0.65, 0.90, 1.06, doux=False)
    c = g.teinte(c, 1.0, t)
    b = g.bruit(0.9, 5, 0.62, graine=9)
    c = g.melange(c, (0.34, 0.12, 0.03), g.fois(g.plage(b, 0.66, 0.72), 0.7))
    bord = g.plage(d, 0.955, 0.985)
    c = g.melange(c, (0.30, 0.17, 0.07), g.fois(bord, 0.7))
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, 0.3, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
    return g.m


def verre_chaud(nom, y0, y1):
    """Ampoule allumée : cœur presque blanc, bas doré, col orangé."""
    g = Graphe(nom)
    v = g.fois(g.plus(g.hauteur(), -y0), 1.0 / (y1 - y0))
    c = g.melange((1.0, 0.70, 0.26), (1.0, 0.95, 0.74), g.plage(v, 0.02, 0.32))
    c = g.melange(c, (1.0, 0.55, 0.14), g.plage(v, 0.58, 0.98))
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, 0.0, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
    return g.m


# ------------------------------------------------------------------------------------------------------- pierre et gravats (24/12)
def beton(nom, teinte=(1.0, 0.95, 0.86), val=1.0, photo="Concrete042A", echelle=15.0, crasse=0.75, distance=1.2, mousse=0.0, cassure=None, sat=0.7, arete=1.45, relief=0.8):
    """Béton ou enduit photographié, teinté ; arêtes cassées plus claires, creux terreux, mousse au creux."""
    g = Graphe(nom)
    uv = g.uv(echelle)
    c = g.teinte(g.image(photo, "Color", uv), sat, val)
    c = g.melange(c, teinte, 1.0, "MULTIPLY")
    c = g.teinte(c, 1.0, g.fois(g.plage(g.bruit(2.2, 4, 0.6), 0.3, 0.7, 0.84, 1.16, doux=False), g.plage(g.hasard(), 0, 1, 0.90, 1.10, doux=False)))
    if cassure:
        c = g.melange(c, cassure, g.plage(g.bruit(1.3, 5, 0.65, graine=5), 0.55, 0.64))
    c = salir(g, c, crasse, distance, (0.050, 0.037, 0.024))
    if mousse:
        q = g.fois(g.creux(1.6, 0.30, 0.92), g.plage(g.bruit(1.6, 5, 0.65, graine=7), 0.42, 0.60))
        c = g.melange(c, (0.105, 0.135, 0.022), g.fois(q, mousse))
    c = g.melange(c, g.teinte(c, 0.85, arete), g.fois(g.aretes(0.22, 0.01, 0.15, 0.6), 0.8))
    return g.finir(c, 0.95, 0.0, g.normale(photo, uv, relief), 0.12)


def gravois(nom, clair=(0.40, 0.335, 0.250), sombre_=(0.20, 0.150, 0.102), brique=(0.36, 0.125, 0.055)):
    """Fond de tas de gravats : poussière de plâtre et de béton, grains, poudre de brique."""
    g = Graphe(nom)
    c = g.melange(sombre_, clair, g.plage(g.bruit(1.1, 6, 0.68), 0.36, 0.66))
    c = g.melange(c, brique, g.fois(g.plage(g.bruit(2.0, 5, 0.62, graine=4), 0.52, 0.68), 0.65))
    v = g("TexVoronoi", {"Vector": g("Mapping", {0: g.position(), "Scale": (2.6, 2.6, 2.6)}), "Scale": 1.0}, sortie=None)
    c = g.teinte(c, 1.0, g.plage(v.outputs["Distance"], 0.05, 0.62, 1.30, 0.62, doux=False))
    c = salir(g, c, 0.85, 1.2, (0.050, 0.036, 0.022))
    return g.finir(c, 0.97, 0.0, g.relief(g.inv(v.outputs["Distance"]), 0.5, 0.15), 0.08)


def peint_rouille(nom, peinture, part=0.40, pied=None, crasse=0.65, taille=1.9, rouille=(0.33, 0.115, 0.030), coeur=(0.115, 0.042, 0.018), usure=0.9, variation=0.05, graine=0.0, coulures=0.6):
    """Acier peint qui rouille franchement : plaques orangées à cœur brun, liseré de peinture qui se soulève, coulures, arêtes au métal. pied : hauteur
    sous laquelle la rouille gagne."""
    g = Graphe(nom)
    c = g.teinte(g.melange(peinture, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(g.bruit(3.0, 4, 0.55, graine=graine + 2), 0.3, 0.7, 0.86, 1.18, doux=False), g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False)))
    b = g.bruit(taille, 6, 0.66, graine=graine + 5)
    if pied:
        b = g.plus(b, g.plage(g.hauteur(), 0.0, pied, 0.17, 0.0))
    s = 0.66 - 0.20 * part
    c = g.melange(c, g.teinte(c, 0.8, 1.45), g.fois(g.plage(b, s - 0.030, s - 0.006), 0.55))
    rr = g.teinte(g.melange(rouille, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(0.45, 5, 0.7, graine=graine + 8), 0.3, 0.7, 0.66, 1.42, doux=False))
    pl = g.plage(b, s, s + 0.012)
    c = g.melange(c, rr, pl)
    c = g.melange(c, coeur, g.fois(g.plage(b, s + 0.050, s + 0.115), 0.80))
    if coulures:
        co = g.fois(g.plage(g.bruit(0.9, 4, 0.6, etire=(1, 8, 1), graine=graine + 4), 0.54, 0.72), g.plage(b, s - 0.17, s - 0.01))
        c = g.melange(c, tuple(0.85 * v for v in rouille), g.fois(co, coulures))
    c = salir(g, c, crasse, 0.9, (0.028, 0.020, 0.013))
    a = g.aretes(0.20, 0.01, 0.13, 0.7)
    c = g.melange(c, (0.46, 0.44, 0.40), g.fois(a, g.fois(g.inv(pl), usure)))
    return g.finir(c, g.plage(pl, 0, 1, 0.45, 0.92, doux=False), 0.0, g.relief(g.inv(pl), 0.35, 0.05), 0.3)


def beton_casse(nom, ciment=(0.46, 0.415, 0.345), crasse=0.65):
    """Béton cassé : cailloux clairs, bruns et gris dans un ciment granuleux."""
    g = Graphe(nom)
    v = g("TexVoronoi", {"Vector": g("Mapping", {0: g.position(), "Scale": (2.4, 2.4, 2.4)}), "Scale": 1.0}, sortie=None)
    d, coul = v.outputs["Distance"], v.outputs["Color"]
    k = g.separer(coul)
    cail = g.melange(g.melange((0.52, 0.46, 0.38), (0.30, 0.235, 0.170), g.plage(k[0], 0.35, 0.55)), (0.62, 0.57, 0.49), g.plage(k[1], 0.68, 0.78))
    c = g.melange(cail, g.teinte(g.melange(ciment, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(0.5, 5, 0.7), 0.3, 0.7, 0.75, 1.2, doux=False)), g.plage(d, 0.30, 0.44))
    c = salir(g, c, crasse, 1.0, (0.060, 0.045, 0.030))
    return g.finir(c, 0.96, 0.0, g.relief(g.inv(d), 0.7, 0.14), 0.08)


def terre_cuite(nom, couleur, crasse=0.75, distance=1.6):
    """Terre cuite : fond chaud, voiles de calcaire, grains, éclats clairs aux arêtes."""
    g = Graphe(nom)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(g.bruit(3.6, 4, 0.55), 0.3, 0.7, 0.80, 1.22, doux=False), g.plage(g.bruit(0.7, 4, 0.6, etire=(5, 1, 5), graine=4), 0.3, 0.7, 0.92, 1.09, doux=False)))
    c = g.melange(c, tuple(min(1, v * 0.7 + 0.24) for v in couleur), g.fois(g.plage(g.bruit(2.4, 5, 0.62, graine=6), 0.54, 0.72), 0.45))
    c = salir(g, c, crasse, distance, (0.045, 0.026, 0.015))
    c = g.melange(c, g.teinte(c, 0.85, 1.6), g.fois(g.aretes(0.25, 0.01, 0.14, 0.6), 0.7))
    return g.finir(c, 0.8, 0.0, g.relief(g.bruit(0.5, 4, 0.6), 0.10, 0.05), 0.2)


def toxique(nom):
    """Liquide toxique : vert vif, plus sombre au bord, traînées claires."""
    g = Graphe(nom)
    c = g.melange((0.10, 0.42, 0.012), (0.34, 0.78, 0.030), g.plage(g.bruit(1.8, 4, 0.55), 0.36, 0.64))
    c = g.melange(c, (0.72, 0.95, 0.22), g.fois(g.plage(g.bruit(1.0, 3, 0.5, etire=(3, 1, 1), graine=3), 0.60, 0.70), 0.8))
    c = salir(g, c, 0.7, 0.9, (0.012, 0.075, 0.006))
    return g.finir(c, 0.12, 0.0, None, 0.8)


# ------------------------------------------------------------------------------------------------------- verres et tissus (24/12)
def _emettre(g, c, autour=0.0):
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, autour, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
    return g.m


def verre_flamme(nom, cx, cy, cz):
    """Verre ambré : flamme claire au milieu, or, puis orange brûlé vers les bords ; bulles et traînées."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    dx, dz = g("Math", {0: g.m2("SUBTRACT", p[0], cx)}, operation="ABSOLUTE"), g("Math", {0: g.m2("SUBTRACT", p[2], cz)}, operation="ABSOLUTE")
    u = g.m2("MINIMUM", dx, dz)                                              # distance à l'axe, quelle que soit la face
    v = g.m2("SUBTRACT", p[1], cy)
    d = g.m2("SQRT", g.plus(g.fois(g.fois(u, u), 1.9), g.fois(g.fois(v, v), 0.55)))
    d = g.plus(d, g.fois(g.plus(g.bruit(1.3, 4, 0.6), -0.5), 0.9))
    c = g.melange((1.0, 0.93, 0.62), (1.0, 0.66, 0.17), g.plage(d, 0.35, 1.5))
    c = g.melange(c, (0.94, 0.36, 0.045), g.plage(d, 1.3, 3.1))
    c = g.melange(c, (0.62, 0.17, 0.020), g.plage(d, 2.8, 4.8))
    return _emettre(g, c, 0.25)


def verre_colore(nom, couleur):
    """Verre de couleur éclairé par derrière : cœur pâle, bords saturés."""
    g = Graphe(nom)
    chaud = (1.0, 0.74, 0.34) if couleur[0] > couleur[2] else (0.55, 0.78, 1.0)
    pale = tuple(0.45 * v + 0.55 * w for v, w in zip(couleur, chaud))
    return _emettre(g, g.melange(couleur, pale, g.plage(g.bruit(1.4, 4, 0.6), 0.46, 0.72)), 0.0)


def verre_verrine(nom, couleur, y0, y1):
    """Verrine allumée : flamme pâle au milieu, couleur franche au bord."""
    g = Graphe(nom)
    v = g.fois(g.plus(g.hauteur(), -y0), 1.0 / (y1 - y0))
    pale = tuple(min(1.0, 0.62 + 0.45 * q) for q in couleur)
    c = g.melange(couleur, pale, g.fois(g.fois(g.plage(v, 0.05, 0.40), g.plage(v, 0.55, 0.98, 1.0, 0.0)), 0.55))
    return _emettre(g, g.teinte(c, 1.0, g.plage(g.bruit(0.8, 3, 0.5), 0.3, 0.7, 0.86, 1.10, doux=False)), 0.0)


def coutil(nom, fond, raie, pas=1.5, crasse=0.75):
    """Toile à matelas : rayures passées, irrégulières, auréoles jaunes et brunes."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    w = g.fois(g.plus(g.bruit(3.0, 3, 0.5, graine=5), -0.5), 0.35)
    u = g.m2("FRACT", g.fois(g.plus(g.plus(p[0], w), 200.0), 1.0 / pas))
    r = g.plage(g("Math", {0: g.m2("SUBTRACT", u, 0.5)}, operation="ABSOLUTE"), 0.12, 0.17, 1.0, 0.0)
    c = g.melange(fond, raie, g.fois(r, 0.62))
    c = g.teinte(c, 1.0, g.plage(g.bruit(0.4, 4, 0.6), 0.3, 0.7, 0.93, 1.07, doux=False))
    b = g.bruit(4.2, 5, 0.62, graine=9)
    c = g.melange(c, (0.40, 0.265, 0.110), g.fois(g.plage(b, 0.50, 0.60), 0.50))
    c = g.melange(c, (0.24, 0.145, 0.065), g.fois(g.fois(g.plage(b, 0.575, 0.60), g.plage(b, 0.605, 0.63, 1.0, 0.0)), 0.55))
    c = salir(g, c, crasse, 1.8, (0.060, 0.042, 0.026))
    return g.finir(c, 0.95, 0.0, g.relief(g.bruit(1.2, 4, 0.6), 0.25, 0.10), 0.1)


def laine(nom, couleur, crasse=0.8):
    """Couverture de laine : feutrée, bouloches, usure pâle sur les plis."""
    g = Graphe(nom)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(g.bruit(0.28, 4, 0.7), 0.3, 0.7, 0.80, 1.22, doux=False), g.plage(g.bruit(3.0, 4, 0.6, graine=3), 0.3, 0.7, 0.86, 1.16, doux=False)))
    c = salir(g, c, crasse, 1.6, (0.020, 0.014, 0.010))
    pt = g("NewGeometry", sortie=None).outputs["Pointiness"]
    c = g.melange(c, g.teinte(c, 0.8, 1.35), g.fois(g.plage(pt, 0.510, 0.580), 0.35))
    return g.finir(c, 0.97, 0.0, g.relief(g.bruit(0.30, 4, 0.7), 0.20, 0.05), 0.05)


# ------------------------------------------------------------------------------------------------------- roche, porcelaine, vitre cassée (24/12)
def roche_mousse(nom, photo="Rock022", echelle=13.0, val=2.1, teinte=(1.0, 0.93, 0.82), mousse=1.0):
    """Roche photographiée, chaude ; mousse et herbe rase sur ce qui regarde le ciel, lichen clair, terre au pied."""
    g = Graphe(nom)
    uv = g.uv(echelle)
    c = g.melange(g.teinte(g.image(photo, "Color", uv), 0.9, val), teinte, 1.0, "MULTIPLY")
    c = g.teinte(c, 1.0, g.plage(g.bruit(3.0, 5, 0.6), 0.3, 0.7, 0.80, 1.20, doux=False))
    c = g.melange(c, (0.52, 0.50, 0.38), g.fois(g.plage(g.bruit(0.9, 5, 0.65, graine=6), 0.62, 0.68), 0.6))
    c = salir(g, c, 0.8, 1.8, (0.045, 0.036, 0.024))
    n = g("SeparateXYZ", {0: g("NewGeometry", sortie=None).outputs["Normal"]}, sortie=None).outputs[1]
    m = g.fois(g.plage(g.plus(n, g.fois(g.plus(g.bruit(1.5, 5, 0.65, graine=3), -0.5), 1.1)), 0.42, 0.72), mousse)
    v = g.melange((0.070, 0.120, 0.016), (0.215, 0.250, 0.036), g.plage(g.bruit(0.42, 5, 0.7, graine=8), 0.35, 0.68))
    c = g.melange(c, v, m)
    return g.finir(c, 0.95, 0.0, g.normale(photo, uv, 1.2), 0.1)


def porcelaine(nom, blanc=(0.66, 0.635, 0.555)):
    """Porcelaine crasseuse : jaunie, coulures brunes, éclats, fissures fines."""
    g = Graphe(nom)
    c = g.teinte(g.melange(blanc, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(4.0, 4, 0.55), 0.3, 0.7, 0.88, 1.10, doux=False))
    c = g.melange(c, (0.42, 0.315, 0.120), g.fois(g.plage(g.bruit(2.6, 5, 0.62, graine=4), 0.44, 0.62), 0.80))
    co = g.fois(g.plage(g.bruit(1.0, 4, 0.6, etire=(1, 9, 1), graine=7), 0.55, 0.72), 0.75)
    c = g.melange(c, (0.200, 0.115, 0.042), co)
    r = g("Math", {0: g.plus(g.bruit(3.6, 3, 0.6, graine=12), -0.5)}, operation="ABSOLUTE")
    c = g.melange(c, (0.060, 0.042, 0.026), g.fois(g.plage(r, 0.0, 0.006, 1.0, 0.0), g.plage(g.bruit(5.0, 2, 0.5, graine=15), 0.50, 0.56)))
    c = salir(g, c, 0.85, 1.3, (0.085, 0.056, 0.026))
    return g.finir(c, 0.22, 0.0, None, 0.5)


def verre_casse(nom):
    """Vitre brisée : trous noirs, éclats pâles bleu-vert aux bords clairs."""
    g = Graphe(nom)
    v = g("TexVoronoi", {"Vector": g("Mapping", {0: g.position(), "Scale": (0.62, 0.62, 0.62)}), "Scale": 1.0}, sortie=None, feature="DISTANCE_TO_EDGE")
    k = g("TexVoronoi", {"Vector": g("Mapping", {0: g.position(), "Scale": (0.62, 0.62, 0.62)}), "Scale": 1.0}, sortie=None)
    a = g.separer(k.outputs["Color"])
    plein = g.plage(a[0], 0.60, 0.62)
    c = g.melange((0.085, 0.125, 0.135), (0.170, 0.225, 0.230), g.plage(a[1], 0.2, 0.8))
    c = g.melange(c, (0.62, 0.70, 0.68), g.plage(v.outputs["Distance"], 0.015, 0.055, 1.0, 0.0))
    c = g.melange((0.020, 0.024, 0.026), c, plein)
    return g.finir(c, 0.2, 0.0, None, 0.5)


def cuir_vieux(nom, couleur, crasse=0.75):
    """Cuir vieilli : grain fin, plis, arêtes polies plus claires."""
    g = Graphe(nom)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(g.bruit(2.2, 5, 0.6), 0.3, 0.7, 0.76, 1.26, doux=False), g.plage(g.bruit(0.35, 4, 0.65, graine=3), 0.3, 0.7, 0.92, 1.08, doux=False)))
    c = salir(g, c, crasse, 1.2, (0.026, 0.013, 0.007))
    pt = g("NewGeometry", sortie=None).outputs["Pointiness"]
    c = g.melange(c, g.teinte(c, 0.85, 1.7), g.fois(g.plage(pt, 0.51, 0.57), 0.6))
    c = g.melange(c, g.teinte(c, 0.85, 1.8), g.fois(g.aretes(0.22, 0.01, 0.14, 0.6), 0.75))
    v = g("TexVoronoi", {"Vector": g("Mapping", {0: g.position(), "Scale": (4.5, 4.5, 4.5)}), "Scale": 1.0}, sortie=None).outputs["Distance"]
    return g.finir(c, 0.55, 0.0, g.relief(v, 0.12, 0.03), 0.35)


# ------------------------------------------------------------------------------------------------------- écorce, glace, tissus de coussin (24/12)
def ecorce_branche(nom, couleur=(0.150, 0.098, 0.052)):
    """Branche écorcée par endroits : écorce brune crevassée, bois clair mis à nu, nœuds."""
    g = Graphe(nom)
    b = g.bruit(0.75, 5, 0.68, etire=(1, 4, 1), graine=2)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.plage(b, 0.32, 0.68, 0.50, 1.55, doux=False))
    nu = g.plage(g.bruit(1.9, 5, 0.6, graine=6), 0.60, 0.66)
    c = g.melange(c, (0.350, 0.225, 0.115), g.fois(nu, 0.85))
    c = salir(g, c, 0.7, 1.0, (0.020, 0.013, 0.008))
    c = g.melange(c, g.teinte(c, 0.9, 1.6), g.fois(g.aretes(0.2, 0.01, 0.14, 0.7), 0.5))
    return g.finir(c, 0.95, 0.0, g.relief(b, 0.6, 0.12), 0.08)


def glace_bleue(nom):
    """Glace et givre : bleu pâle, veines blanches, bulles, bords clairs."""
    g = Graphe(nom)
    c = g.melange((0.240, 0.470, 0.620), (0.520, 0.740, 0.840), g.plage(g.bruit(1.6, 5, 0.6), 0.34, 0.66))
    r = g("Math", {0: g.plus(g.bruit(1.8, 4, 0.6, graine=5), -0.5)}, operation="ABSOLUTE")
    c = g.melange(c, (0.86, 0.93, 0.96), g.fois(g.plage(r, 0.0, 0.022, 1.0, 0.0), 0.85))
    c = salir(g, c, 0.45, 0.8, (0.060, 0.170, 0.260))
    c = g.melange(c, (0.88, 0.94, 0.97), g.fois(g.aretes(0.24, 0.01, 0.14, 0.4), 0.8))
    return g.finir(c, 0.12, 0.0, g.relief(g.bruit(0.7, 3, 0.5), 0.15, 0.06), 0.7)


def tissu_coussin(nom, sorte):
    """Étoffes des trois coussins, mêmes dessins qu'avant : rayures rouge, or et bleu ; bleu à neuf rosettes ; rouge à médaillon d'or."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    w = g.fois(g.plus(g.bruit(2.2, 3, 0.5, graine=5), -0.5), 0.28)
    x, z = g.plus(g.plus(p[0], -8.0), w), g.plus(g.plus(p[2], -8.0), g.fois(w, -1.0))
    dessus = g.plage(p[1], 2.45, 2.55)
    ab = lambda v: g("Math", {0: v}, operation="ABSOLUTE")
    OR, ROUGE, BLEU, CREME = (0.52, 0.300, 0.050), (0.215, 0.011, 0.014), (0.021, 0.036, 0.150), (0.62, 0.57, 0.46)
    dist = lambda cx, cz: g.m2("SQRT", g.plus(g.fois(g.plus(x, -cx), g.plus(x, -cx)), g.fois(g.plus(z, -cz), g.plus(z, -cz))))
    if sorte == "coussin":
        c = ROUGE
        for k in (-6.0, -2.0, 2.0, 6.0):
            c = g.melange(c, OR, g.plage(ab(g.plus(x, -k)), 0.62, 0.70, 1.0, 0.0))
            c = g.melange(c, BLEU, g.plage(ab(g.plus(x, -(k + 1.75))), 0.26, 0.33, 1.0, 0.0))
    else:
        c = BLEU if sorte == "coussin_bleu" else ROUGE
        m = g("Math", {0: ab(x), 1: ab(z)}, operation="MAXIMUM")
        cadre = g.fois(g.plage(m, 5.15, 5.22), g.plage(m, 5.55, 5.62, 1.0, 0.0))
        d = g.melange(c, OR, cadre)
        if sorte == "coussin_bleu":
            for cx in (-3.3, 0.0, 3.3):
                for cz in (-3.3, 0.0, 3.3):
                    r = dist(cx, cz)
                    d = g.melange(d, CREME, g.fois(g.plage(r, 0.68, 0.74), g.plage(r, 1.02, 1.08, 1.0, 0.0)))
                    d = g.melange(d, OR, g.plage(r, 0.38, 0.45, 1.0, 0.0))
        else:
            r = dist(0.0, 0.0)
            a = g.fois(g.m2("ARCTAN2", z, x), 8.0)
            lob = g.plus(r, g.fois(g("Math", {0: a}, operation="COSINE"), 0.22))
            d = g.melange(d, OR, g.plage(lob, 3.10, 3.18, 1.0, 0.0))
            d = g.melange(d, (0.130, 0.008, 0.016), g.plage(lob, 2.55, 2.63, 1.0, 0.0))
            for k in range(8):
                t = math.pi / 4 * k
                d = g.melange(d, OR, g.plage(dist(1.65 * math.cos(t), 1.65 * math.sin(t)), 0.30, 0.37, 1.0, 0.0))
            d = g.melange(d, (0.80, 0.62, 0.30), g.plage(r, 0.85, 0.92, 1.0, 0.0))
        c = g.melange(c, d, dessus)
    t = g.fois(g.plage(g.bruit(0.16, 3, 0.6), 0.3, 0.7, 0.88, 1.13, doux=False), g.plage(g.bruit(3.4, 4, 0.6, graine=3), 0.3, 0.7, 0.82, 1.20, doux=False))
    c = g.teinte(c, 1.0, t)
    c = salir(g, c, 0.75, 1.4, (0.028, 0.012, 0.012))
    return g.finir(c, 0.9, 0.0, g.relief(g.bruit(0.16, 3, 0.6), 0.10, 0.03), 0.12)


def bois_givre(nom):
    """Montants de bois sombre couverts de givre : plaques blanches bleutées, bois brun visible entre elles."""
    g = Graphe(nom)
    uv = g.uv(13.0)
    c = g.melange(g.teinte(g.image("Wood049", "Color", uv), 0.55, 0.62), (0.92, 0.90, 0.92), 1.0, "MULTIPLY")
    c = g.melange(c, (0.045, 0.034, 0.028), g.fois(g.plage(g.bruit(2.6, 4, 0.6, graine=4), 0.52, 0.66), 0.75))
    n = g.bruit(1.5, 6, 0.68, graine=9)
    c = g.melange(c, (0.40, 0.48, 0.55), g.fois(g.plage(n, 0.43, 0.52), 0.65))
    c = g.melange(c, (0.78, 0.84, 0.89), g.fois(g.plage(n, 0.52, 0.60), 0.95))
    c = g.melange(c, (0.86, 0.91, 0.94), g.fois(g.aretes(0.2, 0.01, 0.13, 0.6), 0.7))
    return g.finir(c, 0.7, 0.0, g.relief(n, 0.5, 0.10), 0.3)


def isolant_blanc(nom):
    """Toile blanche enduite des gaines calorifugées : trame oblique douce, plis, taches jaunies."""
    g = Graphe(nom)
    c = g.teinte(g.melange((0.660, 0.665, 0.650), (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(2.6, 4, 0.6), 0.3, 0.7, 0.88, 1.10, doux=False))
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    d = g.plus(g.plus(p[0], p[1]), g.plus(g.fois(p[2], -1.0), g.fois(g.bruit(1.8, 3, 0.5, graine=3), 0.55)))
    s = g("Math", {0: g.fois(d, 4.6)}, operation="SINE")
    c = g.teinte(c, 1.0, g.plage(s, -1, 1, 0.93, 1.05, doux=False))
    c = g.melange(c, (0.420, 0.360, 0.240), g.fois(g.plage(g.bruit(3.0, 5, 0.65, graine=6), 0.56, 0.72), 0.45))
    c = salir(g, c, 0.55, 1.1, (0.090, 0.080, 0.060))
    return g.finir(c, 0.7, 0.0, g.relief(s, 0.35, 0.05), 0.2)


def bruit_tuile(g, taille, detail=5.0, rug=0.6, etire_y=1.0, graine=0.0, periode=16.0):
    """Bruit qui se répète sans couture tous les 16 points en x et en y (coordonnées enroulées sur un tore, bruit à quatre dimensions)."""
    import math
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    k = 2 * math.pi / periode
    rx, ry = periode / (2 * math.pi * taille), periode / (2 * math.pi * taille * etire_y)
    onde = lambda v, op, r_, d: g.plus(g.fois(g("Math", {0: g.fois(v, k)}, operation=op), r_), d)
    v = g("CombineXYZ", {0: onde(p[0], "COSINE", rx, 3.1 * graine), 1: onde(p[0], "SINE", rx, 1.7 * graine), 2: onde(p[1], "COSINE", ry, 5.3 * graine)})
    return g("TexNoise", {"Vector": v, "W": onde(p[1], "SINE", ry, 2.3 * graine), "Scale": 1.0, "Detail": detail, "Roughness": rug}, noise_dimensions="4D")


def conteneur_peint(nom, peinture, part=0.30, graine=1.0, rouille=(0.310, 0.105, 0.028), coeur=(0.125, 0.044, 0.018)):
    """Tôle de conteneur : peinture passée au soleil, taches et coulures de rouille, creux terreux ; se répète tous les blocs."""
    g = Graphe(nom)
    B = lambda *a, **k: bruit_tuile(g, *a, **k)
    c = g.teinte(g.melange(peinture, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(B(5.0, 4, 0.6, graine=graine + 2), 0.3, 0.7, 0.82, 1.18, doux=False), g.plage(B(0.8, 4, 0.6, etire_y=9, graine=graine + 4), 0.35, 0.65, 0.93, 1.07, doux=False)))
    pale = tuple(min(1.0, 1.22 * v + 0.012) for v in peinture)
    c = g.melange(c, pale, g.fois(g.plage(B(3.0, 5, 0.62, graine=graine + 7), 0.50, 0.70), 0.55))
    b = B(2.2, 6, 0.66, graine=graine + 5)
    s = 0.66 - 0.20 * part
    c = g.melange(c, g.teinte(c, 0.8, 1.35), g.fois(g.plage(b, s - 0.030, s - 0.006), 0.5))
    rr = g.teinte(g.melange(rouille, (1, 1, 1), 0.0), 1.0, g.plage(B(0.6, 5, 0.7, graine=graine + 8), 0.3, 0.7, 0.66, 1.40, doux=False))
    pl = g.plage(b, s, s + 0.012)
    c = g.melange(c, rr, pl)
    c = g.melange(c, coeur, g.fois(g.plage(b, s + 0.050, s + 0.115), 0.80))
    co = g.fois(g.plage(B(0.9, 4, 0.6, etire_y=8, graine=graine + 4), 0.52, 0.70), g.plage(b, s - 0.17, s - 0.01))
    c = g.melange(c, tuple(0.85 * v for v in rouille), g.fois(co, 0.65))
    a = g.fois(g.aretes(0.22, 0.01, 0.14, 0.0), g.plage(B(1.0, 4, 0.6, graine=graine + 9), 0.46, 0.60))
    c = g.melange(c, tuple(0.55 * x + 0.45 * y for x, y in zip(pale, (0.42, 0.36, 0.30))), g.fois(a, 0.8))
    c = g.melange(c, (0.022, 0.017, 0.012), g.fois(g.creux(1.6, 0.35, 0.95), 0.55))
    return g.finir(c, g.plage(pl, 0, 1, 0.48, 0.92, doux=False), 0.0, g.relief(g.inv(pl), 0.35, 0.05), 0.3)


# ------------------------------------------------------------------------------------------------------- tenues (24/12)
def camo(nom, fond, taches, taille=2.6, crasse=0.6, usure=0.6):
    """Toile camouflée : grandes taches superposées aux bords nets, trame fine, coutures claires aux arêtes."""
    g = Graphe(nom)
    c = g.melange(fond, (1, 1, 1), 0.0)
    for i, (coul, seuil) in enumerate(taches):
        n = g.bruit(taille * (1.0, 0.80, 0.62, 0.5)[i], 3, 0.5, etire=(1.35, 0.8, 1.35), graine=7 + 5 * i)
        c = g.melange(c, coul, g.plage(n, seuil - 0.008, seuil + 0.008))
    c = g.teinte(c, 1.0, g.fois(g.plage(g.bruit(0.15, 3, 0.6), 0.3, 0.7, 0.86, 1.14, doux=False), g.plage(g.bruit(3.2, 4, 0.6, graine=3), 0.3, 0.7, 0.84, 1.14, doux=False)))
    c = salir(g, c, crasse, 1.3, (0.026, 0.020, 0.013))
    c = g.melange(c, g.teinte(c, 0.85, 1.75), g.fois(g.aretes(0.24, 0.01, 0.14, 0.4), usure))
    return g.finir(c, 0.92, 0.0, g.relief(g.bruit(0.15, 3, 0.6), 0.10, 0.03), 0.1)


def tricot(nom, couleur, pas=0.62, crasse=0.6):
    """Maille épaisse à côtes (bonnet, bords-côtes) : côtes debout, creux sombres."""
    import math
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    u = g.fois(g.plus(g.plus(p[0], p[2]), g.fois(g.bruit(1.6, 2, 0.5), 0.10)), 2 * math.pi / pas)
    s = g("Math", {0: u}, operation="SINE")
    v = g("Math", {0: g.plus(g.fois(p[1], 2 * math.pi / 0.42), g.fois(s, 1.2))}, operation="SINE")
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(s, -1, 0.6, 0.50, 1.18, doux=False), g.plage(v, -1, 1, 0.88, 1.10, doux=False)))
    c = g.teinte(c, 1.0, g.plage(g.bruit(2.4, 4, 0.6, graine=4), 0.3, 0.7, 0.84, 1.14, doux=False))
    c = salir(g, c, crasse, 1.4, (0.024, 0.018, 0.013))
    return g.finir(c, 0.96, 0.0, g.relief(s, 0.7, 0.14), 0.08)


def jean(nom, couleur=(0.058, 0.098, 0.170), crasse=0.65):
    """Toile de jean : fil en biais, zones délavées, plis."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    d = g("Math", {0: g.fois(g.plus(g.plus(p[0], p[2]), p[1]), 11.0)}, operation="SINE")
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(d, -1, 1, 0.90, 1.12, doux=False), g.plage(g.bruit(0.14, 3, 0.6), 0.3, 0.7, 0.86, 1.14, doux=False)))
    c = g.melange(c, tuple(min(1, 2.3 * v + 0.03) for v in couleur), g.fois(g.plage(g.bruit(2.8, 5, 0.6, etire=(0.7, 1.5, 0.7), graine=4), 0.48, 0.70), 0.55))
    c = salir(g, c, crasse, 1.4, (0.030, 0.022, 0.014))
    c = g.melange(c, g.teinte(c, 0.7, 2.0), g.fois(g.aretes(0.22, 0.01, 0.14, 0.5), 0.6))
    return g.finir(c, 0.95, 0.0, g.relief(d, 0.12, 0.03), 0.08)


def drap(nom, couleur, boue=None, boue_c=(0.150, 0.100, 0.055), pas=0.36, trame=0.12, crasse=0.7, delave=0.55, taches=(), taille=2.6, graine=1.0, brillant=0.06):
    """Tissu porté, façon DayZ : crêtes des plis délavées, creux sombres, poussière, boue qui monte du bas (boue = (y sec, y crotté)), camouflage facultatif (taches)."""
    import math
    g = Graphe(nom)
    c = g.melange(couleur, (1, 1, 1), 0.0)
    for i, (coul, seuil) in enumerate(taches):
        n = g.bruit(taille * (1.0, 0.80, 0.62, 0.5)[i], 3, 0.5, etire=(1.35, 0.8, 1.35), graine=7 + 5 * i + graine)
        c = g.melange(c, coul, g.plage(n, seuil - 0.010, seuil + 0.010))
    c = g.teinte(c, 1.0, g.plage(g.bruit(3.4, 5, 0.62, graine=graine), 0.3, 0.7, 0.78, 1.20, doux=False))
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    s = g("Math", {0: g.fois(g.plus(g.plus(p[0], p[2]), p[1]), 2 * math.pi / pas)}, operation="SINE")
    c = g.teinte(c, 1.0, g.fois(g.plage(s, -1, 1, 1 - trame, 1 + trame, doux=False), g.plage(g.bruit(0.14, 3, 0.6), 0.3, 0.7, 0.88, 1.12, doux=False)))
    pt = g("NewGeometry", sortie=None).outputs["Pointiness"]
    c = g.melange(c, g.teinte(c, 0.72, 1.75), g.fois(g.plage(pt, 0.503, 0.545), delave))
    c = g.melange(c, g.teinte(c, 1.05, 0.40), g.fois(g.plage(pt, 0.497, 0.455), 0.85))
    c = salir(g, c, crasse, 1.5, (0.024, 0.018, 0.012))
    c = g.melange(c, (0.260, 0.200, 0.130), g.fois(g.plage(g.bruit(2.0, 5, 0.65, graine=graine + 6), 0.55, 0.75), 0.22))
    if boue:
        h = g.plus(p[1], g.fois(g.plus(g.bruit(1.3, 5, 0.68, graine=graine + 9), -0.5), 5.0))
        c = g.melange(c, g.teinte(g.melange(boue_c, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(0.5, 4, 0.7, graine=2), 0.3, 0.7, 0.7, 1.3, doux=False)), g.fois(g.plage(h, boue[0], boue[1], 0.0, 1.0), 0.80))
    return g.finir(c, 0.95, 0.0, g.relief(s, 0.10, 0.02), brillant)


def treillis(nom, couleurs, pixel=0.20, taille=2.3, boue=None, boue_c=(0.150, 0.100, 0.055), crasse=0.45, delave=0.35, graine=1.0, seuils=(0.505, 0.560, 0.600)):
    """Toile camouflée à pixels : couleurs = (fond, tache 1, tache 2, tache 3), taches découpées sur une grille ; plis délavés, creux sombres, boue du bas."""
    g = Graphe(nom)
    pos = g("VectorMath", {0: g.position(), 1: (pixel, pixel, pixel)}, operation="SNAP")
    c = g.melange(couleurs[0], (1, 1, 1), 0.0)
    for i, coul in enumerate(couleurs[1:]):
        v = g("Mapping", {0: pos, "Location": (13.7 * (i + 1) + graine, 5.1 * (i + 1), 9.3 * (i + 1)), "Scale": (1 / (1.45 * taille), 1 / (0.82 * taille), 1 / (1.45 * taille))})
        n = g("TexNoise", {"Vector": v, "Scale": (1.0, 1.25, 1.7)[i], "Detail": 3.0, "Roughness": 0.55})
        c = g.melange(c, coul, g.plage(n, seuils[i] - 0.002, seuils[i] + 0.002, doux=False))
    c = g.teinte(c, 1.0, g.plage(g.bruit(3.4, 5, 0.62, graine=graine), 0.3, 0.7, 0.86, 1.13, doux=False))
    c = g.teinte(c, 1.0, g.plage(g.bruit(0.10, 3, 0.7), 0.3, 0.7, 0.92, 1.08, doux=False))
    pt = g("NewGeometry", sortie=None).outputs["Pointiness"]
    c = g.melange(c, g.teinte(c, 0.80, 1.55), g.fois(g.plage(pt, 0.503, 0.545), delave))
    c = g.melange(c, g.teinte(c, 1.05, 0.42), g.fois(g.plage(pt, 0.497, 0.455), 0.85))
    c = salir(g, c, crasse, 1.5, (0.024, 0.018, 0.012))
    if boue:
        p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
        h = g.plus(p[1], g.fois(g.plus(g.bruit(1.3, 5, 0.68, graine=graine + 9), -0.5), 5.0))
        c = g.melange(c, boue_c, g.fois(g.plage(h, boue[0], boue[1], 0.0, 1.0), 0.75))
    return g.finir(c, 0.95, 0.0, g.relief(g.bruit(0.12, 2, 0.6), 0.10, 0.02), 0.05)
