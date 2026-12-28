"""Couleurs « à remplir plus tard » : le générateur dessine un personnage sans connaître ses couleurs (peau, cheveux, vêtements...).

Une couleur symbolique est une combinaison des couleurs de base du personnage : somme de (coefficient par canal x couleur de base) + constante.
Toutes les opérations des maquettes (plus sombre, plus clair, mélange) gardent cette forme : le jeu n'a plus qu'à faire le calcul avec les vraies couleurs.
Dans les dessins, une couleur symbolique s'écrit §numéro§ ; la table des numéros part avec les dessins (generer.py).
"""
import numpy as np


class Sym:
    __array_ufunc__ = None                      # numpy nous laisse faire les opérations
    table, numeros = [], {}

    def __init__(self, co, k=(0, 0, 0)):
        self.co = {v: np.array(a, float) for v, a in co.items()}
        self.k = np.array(k, float) * np.ones(3)

    @staticmethod
    def var(nom):
        return Sym({nom: (1, 1, 1)})

    def __mul__(self, o):
        o = np.array(o, float) * np.ones(3)
        return Sym({v: a * o for v, a in self.co.items()}, self.k * o)

    __rmul__ = __mul__

    def __add__(self, o):
        if isinstance(o, Sym):
            co = dict(self.co)
            for v, a in o.co.items():
                co[v] = co.get(v, 0) + a
            return Sym(co, self.k + o.k)
        return Sym(self.co, self.k + np.array(o, float))

    __radd__ = __add__

    def __neg__(self):
        return self * -1

    def __sub__(self, o):
        return self + (-o if isinstance(o, Sym) else -np.array(o, float))

    def __rsub__(self, o):
        return (-self) + o

    def jeton(self):
        cle = (tuple(sorted((v, tuple(np.round(a, 5))) for v, a in self.co.items() if np.abs(a).max() > 1e-9)), tuple(np.round(self.k, 3)))
        if cle not in Sym.numeros:
            Sym.numeros[cle] = len(Sym.table)
            Sym.table.append(cle)
        return "§%d§" % Sym.numeros[cle]

    @staticmethod
    def lire(s):
        cle = Sym.table[int(s[1:-1])]
        return Sym({v: a for v, a in cle[0]}, cle[1])


def V(nom):
    """Le jeton d'une couleur de base."""
    return Sym.var(nom).jeton()
