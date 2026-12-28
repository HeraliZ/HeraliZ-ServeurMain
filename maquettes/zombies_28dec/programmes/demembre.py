"""Le même zombie dans tous ses états : jambe, bras et tête touchés l'un après l'autre. Une pièce est remplacée par une autre, rien n'est calculé."""
from zombies2 import *

OS["monde"] = (None, (0, 0, 0))
OS["brisG"] = ("tibiaG", (0, 2.6, 0))
OS["piedbG"] = ("brisG", (0, 2.4, 0))


def morceaux(g, centre, n, r, sang_=26, monte=.6):
    """Bouts de chair et gouttes sombres qui partent de l'impact (6 au plus en jeu, quelques gouttes)."""
    rg, B = np.random.default_rng(g), []
    c = np.array(centre, float)
    for i in range(n + sang_):
        v = rg.normal(size=3); v /= np.linalg.norm(v); v[1] = v[1] * .8 - monte * .3; v[2] = v[2] * .7
        chair = i < n
        p = c + v * r * (rg.uniform(.65, 1.1) if chair else rg.uniform(.45, 1.35))
        l = rg.uniform(.65, 1.25) if chair else rg.choice([.25, .375])
        t = nu(l, l * (rg.uniform(.6, 1) if chair else 1), l * .8)
        if chair:
            muscle2(t, g + i)
            for z in t.zones:
                z.c *= .75
            if i % 3 == 0:
                t.dessus.c[:] = c255(150, 134, 112); t.tour.pose(doux(.3, .2, t.tour.y), c255(150, 134, 112))
        else:
            for z in t.zones:
                z.c[:] = SANG * .75
        B.append(boite("monde", *(p - l / 2), t, TOUT, r=tuple(rg.uniform(-1.4, 1.4, 3)), nom="morceau", ombre=False))
    return B


def flaque(g, x, z_, l=5., p=4., traine=0):
    t = nu(l, .25, p)
    d = t.dessus
    a, b = d.x / (l / 2), (d.y + p / 2) / (p / 2)
    m = (np.hypot(a, b) + 1.5 * frac(d, g, .6, .6, 3)) < .72
    if traine:
        m |= (np.abs(d.x + .5 * np.sin(d.y * .8)) < .55 + 1.6 * frac(d, g + 1, 2, .3, 3)) & (np.abs(b) < .97)
    d.c[:] = SANG * .55; d.b[:] = .35; d.a = np.where(m, 1, 0); d.r += .1 * frac(d, g + 2, 1, 1, 3)
    return [boite("monde", x - l / 2, 23.95, z_ - p / 2, t, DESSUS, nom="flaque", ombre=False)]


def cobaye(jambe_=None, bras_=None, tete_=None):
    g, ton = 9100, c255(156, 146, 122)
    def cars(genre, gg):
        def f(t, d=1, dy=0.):
            for z in t.zones:
                z.y = z.y + dy
            etoffe2(t, c255(150, 140, 116), gg, genre, 1.5, .6)
            if genre == "torse":
                z = t.tour
                couture(z, 0, 0, 12, None)
                for y in (1.6, 3.2, 4.8, 6.4, 8.):
                    z.pose(ellipse(z, .25, y, .14, .14), c255(70, 58, 46))
                poche(z, 1.2, 2.6, 3.2, 4.8, .7)
                ceinture(z, 10.4, 11.4, c255(66, 44, 28), passants=False)
            for z in t.zones:
                z.y = z.y - dy
        return f
    def pant(t, d=1, dy=0.):
        for z in t.zones:
            z.y = z.y + dy
        jean(t, c255(52, 78, 124), g + 2, d); crasse(t, 6, 15, g + 3, k=.55)
        for z in t.zones:
            z.y = z.y - dy
    B = []
    if tete_ != "perdue":
        B += tete(ton, g, moitie=tete_ == "moitie", cheveux_=tif((58, 44, 32), g, 1.3, 2.7, 6.4), fissure=False)
        B += machoire(ton, g + 60, .20, .04)
    else:
        n = nu(4.25, 1.5, 3.25); muscle2(n, g + 70)
        z = n.tour; lim = .55 + 1.6 * frac(z, g + 71, .9, .1, 3) + .3
        n.dessus.c[:] = c255(40, 13, 14); n.dessus.pose(ellipse(n.dessus, 0, -2.2, .6, .5), c255(12, 5, 6)); n.dessus.pose(np.abs(n.dessus.y + 1.6) > 1.25, FIBRE, .6)
        B.append(boite("torse", -2.125, -12.9, -1.7, n, COTES | DESSUS, nom="cou"))
        B.append(vertebres(2.75, g + 72, y=-14.6, z=-.3))
    def taches(t):
        if tete_:
            sang2(t.tour, coulures(t.tour, -3.6, 3.6, 0, 7. if tete_ == "perdue" else 4.5, 12, g + 11, .18), .88, True)
            if tete_ == "perdue":
                sang2(t.tour, coulures(t.tour, 8.6, 15.4, 0, 5., 9, g + 12, .18), .88, True); t.dessus.pose(ellipse(t.dessus, 0, -2, 3.2, 1.9, 0, .3, .3, g), SANG, .9)
    B += tronc(8, 12., 4.5, ton, g + 30, cars("torse", g + 1), None, faces_=COTES | DESSUS, apres=taches)
    m = cars("manche", g + 4)
    B += bras("D", ton, g + 100, m, 6.)
    if bras_ == "arrache":
        B += bras("G", ton, g + 140, m, 12, fin_="coude")
    else:
        B += bras("G", ton, g + 140, m, 4.4 if bras_ else 6.6, os_av=bras_ == "os")
    bo = lambda q: chaussure("", (70, 50, 36), q)
    B += jambe("D", ton, g + 200, pant, 12, chauss=bo)
    if jambe_ == "cassee":
        b = jambe("G", ton, g + 240, pant, 5.2, chauss=bo)
        B += [x for x in b if x.nom == "cuisse"]
        haut = os_nus("tibiaG", g + 260, 3.4, 3.25, deux=False, casse=2.7, bas=False)
        B += haut
        k = nu(3., 3., 3.); muscle2(k, g + 262); z = k.tour
        lim = 1.5 + 2.6 * frac(z, g + 263, .8, .1, 3)
        z.a = np.where(z.y > lim, 1, 0); z.pose(doux(.35, .1, z.y - lim), c255(38, 11, 12), .8)
        B.append(boite("brisG", -1.5, .1, -1.5, k, COTES, nom="gaine"))
        o = nu(1.75, 3.25, .875); os2(o, g + 264, .55, 0, .5); z = o.tour
        d = z.y - .5 - .45 * np.sin(z.x * 6)
        z.a = np.where((d > 0) & (np.abs(u_face(z, o)) < .75), 1, 0); z.pose(doux(.6, 0, d), c255(66, 20, 18), .8); z.c *= (1.05 - .4 * np.abs(u_face(z, o)) ** 2)[..., None]
        B.append(boite("brisG", -.875, -.6, -.44, o, COTES, nom="os"))
        B.append(pied("G", bo(g + 270), "piedb"))
    else:
        B += jambe("G", ton, g + 240, pant, 5.3 if jambe_ else 12, chauss=bo, os_t=jambe_ in ("eclatee", "os"), etat="perdue" if jambe_ == "perdue" else None)
    P = {"bassin": (.02, 0, 0), "torse": (.18, .04, .03), "tete": (-.10, 0, -.08), "brasD": (-1.05, 0, .14), "avbrasD": (-.40, 0, 0), "brasG": (-.80, 0, -.22), "avbrasG": (-.50, 0, .05),
         "cuisseD": (.20, 0, .04), "tibiaD": (.26, 0, 0), "piedD": (-.25, 0, 0), "cuisseG": (-.34, 0, -.05), "tibiaG": (.24, 0, 0), **griffe("D", .4, .12, 61), **griffe("G", .4, .14, 62)}
    if jambe_ == "cassee":
        P.update({"bassin": (.06, -.12, .16), "torse": (.30, .10, -.20), "tete": (-.12, 0, .10), "cuisseD": (-.32, 0, -.10), "tibiaD": (.52, 0, 0), "piedD": (-.22, 0, 0), "cuisseG": (-.05, 0, -.30), "tibiaG": (.10, 0, .10),
                  "brisG": (.30, 0, -.62), "piedbG": (-.35, -.5, .55), "brasG": (-.40, 0, -.42), "avbrasG": (-.55, 0, 0)})
    if jambe_ == "perdue":
        P.update({"bassin": (1.50, 0, .04), "torse": (-.34, .06, .04), "tete": (-1.15, .1, .08), "brasD": (-2.50, 0, .16), "avbrasD": (-.10, 0, 0), "mainD": (-.25, 0, 0), "brasG": (-1.75, 0, -.40), "avbrasG": (-.95, 0, .2), "mainG": (-.1, 0, 0),
                  "cuisseD": (.10, 0, .16), "tibiaD": (.15, 0, 0), "piedD": (.9, 0, 0), "cuisseG": (.06, 0, -.16)})
    if tete_ == "perdue":
        P.update({"torse": (.06, .14, .05), "brasD": (-1.45, 0, .24), "avbrasD": (-.10, 0, 0), "brasG": (-1.25, 0, -.34), "avbrasG": (-.25, 0, 0)})
    if bras_ == "arrache":
        P["brasG"] = (-.35, 0, -.40)
    return B, P


JAMBE = [("Intacte", dict(), None), ("La chair éclate", dict(jambe_="eclatee"), ("j", 7)), ("Os à nu", dict(jambe_="os"), None), ("Os cassé : il boite", dict(jambe_="cassee"), None), ("Jambe perdue : il rampe", dict(jambe_="perdue"), None)]
BRAS = [("Touché : os à nu", dict(bras_="os"), ("b", 6)), ("Arraché au coude", dict(bras_="arrache"), None)]
TETE = [("Intacte", dict(), None), ("Moitié de crâne", dict(tete_="moitie"), ("t", 7)), ("Tête partie : il marche encore", dict(tete_="perdue"), None)]


def etat(k, eff, g=77):
    B, P = cobaye(**k)
    P = au_sol(B, P)
    cuire(B)
    M = reperes(P)
    E_ = []
    if eff:
        os, loc = {"j": ("tibiaG", (0, 2.4, -.6)), "b": ("avbrasG", (0, 2.6, 0)), "t": ("tete", (1.6, -6.2, -1))}[eff[0]]
        R, o = M[os]
        E_ += morceaux(g, R @ np.array(loc) + o, eff[1], {"j": 5.2, "b": 4.2, "t": 5.}[eff[0]])
    j = k.get("jambe_")
    if j in ("os", "cassee", "eclatee"):
        o = M["piedG"][1] if j != "cassee" else M["piedbG"][1]
        E_ += flaque(g + 1, o[0], o[2], 4.5 if j != "cassee" else 6, 4)
    if j == "perdue":
        E_ += flaque(g + 2, 2.4, 9.5, 4.5, 9, 1)
    return B, P, E_


