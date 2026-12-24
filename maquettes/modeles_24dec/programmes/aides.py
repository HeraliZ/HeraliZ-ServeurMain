"""Petites aides communes aux objets : poser un pavé contre une face, rangs de boulons, ouïes, cadre, soudures (rien de Blender ici)."""
import random

from base import mat


def sur(f, plan, u0, v0, u1, v1, e0, e1):
    """Pavé posé contre la face f (plan : sa coordonnée) : u à l'horizontale (x ou z), v en hauteur (z pour le dessus), e vers l'extérieur."""
    s = 1 if f in ("south", "east", "up") else -1
    p0, p1 = sorted((plan + s * e0, plan + s * e1))
    if f in ("north", "south"):
        return (u0, v0, p0), (u1, v1, p1)
    if f in ("west", "east"):
        return (p0, v0, u0), (p1, v1, u1)
    return (u0, p0, v0), (u1, p1, v1)


def pt(f, plan, u, v, e=0.0):
    s = 1 if f in ("south", "east", "up") else -1
    p = plan + s * e
    return (u, v, p) if f in ("north", "south") else ((p, v, u) if f in ("west", "east") else (u, p, v))


def boulons(A, f, plan, us, vs, r, m, haut=None, forme="six", e=0.0):
    for u in us:
        for v in vs:
            A.tete(pt(f, plan, u, v, e), f, r, m, haut, forme)


def cadre(A, f, plan, u0, v0, u1, v1, larg, e0, e1, m, biseau=0.12, fil="x"):
    """Quatre barres autour d'un rectangle (à l'intérieur de u0..u1, v0..v1)."""
    for a in ((u0, v0, u1, v0 + larg), (u0, v1 - larg, u1, v1), (u0, v0 + larg, u0 + larg, v1 - larg), (u1 - larg, v0 + larg, u1, v1 - larg)):
        A.boite(*sur(f, plan, *a, e0, e1), m, biseau, 3, fil)


def ouies(A, f, plan, u0, u1, vs, m, noir, h=0.75, sort=0.30):
    """Ouïes d'aération embouties : fente noire et auvent bombé au-dessus."""
    for v in vs:
        A.boite(*sur(f, plan, u0 + 0.12, v - 0.32, u1 - 0.12, v + 0.05, -0.2, 0.03), noir, 0.02, 1)
        A.boite(*sur(f, plan, u0, v, u1, v + h - 0.35, -0.25, sort), m, 0.16, 4)


def ecrou(A, p, face, r, m, haut=0.3):
    A.tete(p, face, r, m, haut, "six")


def noir(A):
    return mat(A, "noir", "uni", (0.0035, 0.0035, 0.004), 1.0, crasse=0)


def alea(*g):
    random.seed("-".join(map(str, g)))
    return random
