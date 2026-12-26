"""Îlots de médina dessinés en lettres : une case = 2 x 2 blocs, '.' ruelle, ',' placette, '=' passage couvert (la ruelle passe dessous), ' ' rien, lettre ou chiffre = une maison
(un rectangle). Chaque maison est vraiment habitable : pièces, meubles, escalier intérieur, toit en terrasse ; les toits voisins communiquent (ouvertures, escaliers, planches)."""
import textwrap
from collections import deque

import blocs as B
import _desert as D
from _desert import BLANC, BRIQUE, SABLE
from volume import CONT, DROITE, OPP, PROPS, VEC, cellule

COTES = ("south", "north", "east", "west")
FENETRES = ("moucharabieh", "arc", "volets", "moucharabieh_blanc")
PORTES = ("d:porte_orientale", "d:porte_orientale_bleue", "d:porte_orientale_verte", "d:porte_cloutee_sombre")


# ------------------------------------------------------------------------------------------------ meubler une pièce sans couper le passage
def _cases(nature, nom, face):
    if nature == "c":
        return [cellule(k, face) for k in CONT[nom]["cellules"]]
    t = (B.PREVUS.get("heraliz_decors:" + nom) or PROPS.get("heraliz_decors:" + nom) or {}).get("taille") or [1, 1, 1]
    return [cellule((i, j, -k), face) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])]


class Piece:
    """Rectangle intérieur (bornes comprises), plancher y ; garder : cases (x, z) à laisser libres (portes, escalier)."""

    def __init__(self, v, x0, z0, x1, z1, y, alea, garder=(), interdit=()):
        self.interdit = set(interdit)
        self.v, self.x0, self.z0, self.x1, self.z1, self.y, self.alea = v, x0, z0, x1, z1, y, alea
        self.garder = {c for c in garder if x0 <= c[0] <= x1 and z0 <= c[1] <= z1}
        self.rates = []

    def libre(self, x, z):
        return self.x0 <= x <= self.x1 and self.z0 <= z <= self.z1 and self.v.libre(x, self.y + 1, z) and self.v.lire(x, self.y, z) > 1

    def relie(self, pris):
        """Les cases libres restent d'un seul tenant et comprennent toutes les cases à garder."""
        L = {(x, z) for x in range(self.x0, self.x1 + 1) for z in range(self.z0, self.z1 + 1) if self.libre(x, z)} - pris
        if self.garder & pris or self.interdit & pris:
            return False
        if not L:
            return False
        g = self.garder & L
        dep = next(iter(g)) if g else next(iter(L))
        vu, f = {dep}, deque([dep])
        while f:
            x, z = f.popleft()
            for d in VEC.values():
                q = (x + d[0], z + d[1])
                if q in L and q not in vu:
                    vu.add(q)
                    f.append(q)
        return g <= vu and len(L - vu) <= 0

    def mur(self, nature, nom, prefere=None, haut=None):
        """Pose un meuble dos à un mur, là où il ne bouche ni fenêtre, ni porte, ni passage."""
        v, y = self.v, self.y + 1
        haut = haut or max(c[1] for c in _cases(nature, nom, "south")) + 1
        c = []
        for f, l in (("south", [(x, self.z0) for x in range(self.x0, self.x1 + 1)]), ("north", [(x, self.z1) for x in range(self.x0, self.x1 + 1)]),
                     ("east", [(self.x0, z) for z in range(self.z0, self.z1 + 1)]), ("west", [(self.x1, z) for z in range(self.z0, self.z1 + 1)])):
            c += [(f, x, z) for x, z in l]
        self.alea.shuffle(c)
        if prefere:
            c.sort(key=lambda t: t[0] != prefere)
        for f, x, z in c:
            f = str(f)
            x, z = int(x), int(z)
            K = _cases(nature, nom, f)
            # l'ancre est devant à gauche : on recule le meuble pour que son dos touche le mur
            dx, dz = VEC[f]
            prof = max(-(k[0] * dx + k[2] * dz) for k in K)
            ax, az = x + dx * prof, z + dz * prof
            P = [(ax + k[0], y + k[1], az + k[2]) for k in K]
            if any(not (self.x0 <= a <= self.x1 and self.z0 <= b2 <= self.z1) or not v.libre(a, h, b2) for a, h, b2 in P):
                continue
            au_sol = {(a, b2) for a, h, b2 in P if h == y}
            if any(v.lire(a, self.y, b2) < 2 for a, b2 in au_sol):
                continue
            # dos au mur : du plein derrière à la hauteur du meuble (pas de porte ; pas de fenêtre derrière un meuble haut)
            ok = True
            for a, h, b2 in P:
                q = (a - dx, h, b2 - dz)
                if (q[0], q[2]) in {(k[0], k[2]) for k in P}:
                    continue
                n = v.nom_de(*q)
                if v.lire(*q) < 2 or "door" in n or "porte" in n or haut > 1 and "fenetre" in n:
                    ok = False
                    break
            if not ok or not self.relie(au_sol):
                continue
            (v.conteneur if nature == "c" else v.meuble)(ax, y, az, nom, f)
            return ax, az, f
        self.rates.append(nom)
        return None

    def centre(self, nature, nom, face="south", tapis=None):
        """Pose un meuble vers le milieu, sur un tapis."""
        v, y = self.v, self.y + 1
        c = [(x, z) for x in range(self.x0 + 1, self.x1) for z in range(self.z0 + 1, self.z1)]
        mx, mz = (self.x0 + self.x1) / 2, (self.z0 + self.z1) / 2
        c.sort(key=lambda t: abs(t[0] - mx) + abs(t[1] - mz))
        for x, z in c:
            P = [(x + k[0], z + k[2]) for k in _cases(nature, nom, face)]
            if all(self.libre(*p) for p in P) and self.relie(set(P)):
                (v.conteneur if nature == "c" else v.meuble)(x, y, z, nom, face)
                if tapis:
                    for a in range(x - 2, x + 4):
                        for b in range(z - 1, z + 2):
                            if self.libre(a, b) and (a, b) not in self.garder:
                                v.pose(a, y, b, "d:tapis_" + tapis)
                return x, z
        return None

    def lampe(self, h, bloc="d:lanterne_orientale[pose=plafond]"):
        x, z = (self.x0 + self.x1) // 2, (self.z0 + self.z1) // 2
        if self.v.libre(x, self.y + h, z) and self.v.lire(x, self.y + h + 1, z) > 1:
            self.v.pose(x, self.y + h, z, bloc)

    def garnir(self, genre):
        a, m = self.alea, self.mur
        n = (self.x1 - self.x0 + 1) * (self.z1 - self.z0 + 1)
        de = lambda *l: l[int(a.integers(len(l)))]  # noqa: E731
        if genre == "sejour":
            r = m("m", "banquette_orientale")
            for _ in range(min(3, n // 8)):
                if r:
                    r2 = m("m", "banquette_orientale", prefere=r[2])
                    r = r2 or r
            self.centre("m", "table_plateau", tapis=de("berbere", "kilim"))
            m("c", de("t2_buffet", "t1_meuble_tv", "t1_bibliotheque"))
            if n > 18:
                m("m", de("bibliotheque", "lampadaire_salon", "etagere_poteries", "meuble_tele"))
        elif genre == "cuisine":
            r = m("m", "cuisine_evier")
            m("c", de("t1_cuisiniere", "t2_cuisiniere_bois"), prefere=r and r[2])
            m("m", "cuisine_meuble_bas", prefere=r and r[2])
            m(*de(("m", "refrigerateur"), ("m", "refrigerateur_ouvert"), ("c", "t2_etagere_conserves")))
            if n > 14:
                self.centre("m", "table_cuisine")
                m("m", de("etagere_poteries", "chaise_bois", "cuisine_meuble_casse"))
        elif genre == "chambre":
            r = m("m", de("lit_double", "lit_defait", "lit_double") if n > 14 else "lit_simple")
            m("m", "table_chevet", prefere=r and r[2])
            m(*de(("c", "t2_armoire"), ("c", "t2_commode"), ("m", "armoire_chambre")))
            if n > 16:
                m("c", de("t1_table_chevet", "t1_tas_vetements", "t2_valise", "t2_boites_chaussures"))
        elif genre == "enfants":
            m("m", "lit_enfant"); m("m", "lit_enfant" if n > 14 else "pupitre_ecole"); m("c", de("t1_coffre_jouets", "t1_bureau_ecolier"))
        elif genre == "bain":
            r = m("m", de("baignoire", "douche")); m("m", "lavabo_colonne"); m("m", "toilettes")
            if a.random() < 0.6:
                m("c", de("t1_panier_linge", "t1_meuble_vasque", "t1_lave_linge"))
        elif genre == "reserve":
            m("m", "etagere_poteries"); m("c", de("t2_sacs_grain", "t2_tonneau", "t2_caisse_ferme", "t1_cartons_demenagement")); m("m", de("sacs_epices", "rouleaux_tapis", "etagere_archives_vide"))
        elif genre == "atelier":
            m("c", "t2_etabli"); m("m", de("metier_a_tisser", "tour_potier", "touret_cable")); m("c", de("t2_caisse_outils", "t2_machine_coudre", "t1_pots_peinture")); m("m", "etagere_poteries")
        elif genre == "boutique":
            self.centre("m", "comptoir_accueil"); m("m", de("rayon_magasin", "etagere_poteries")); m("m", de("rayon_magasin_vide", "rouleaux_tapis", "sacs_epices")); m("c", de("t1_cagettes_marche", "t1_cartons_ecrases", "t1_frigo_boissons"))
        self.lampe(3)


# ------------------------------------------------------------------------------------------------ une maison dans un rectangle
class Maison:
    def __init__(self, v, x0, z0, x1, z1, n, m, alea, dehors, genre="maison", porte=None):
        """dehors(x, z) : vrai si la case hors de la maison est une ruelle ; n : nombre de niveaux (toit à y = 4 n)."""
        self.v, self.x0, self.z0, self.x1, self.z1, self.n, self.m, self.alea, self.dehors, self.genre = v, x0, z0, x1, z1, n, m, alea, dehors, genre
        self.toit = 4 * n
        self.prises = set()                                          # cases de façade déjà prises (portes, fenêtres) : (x, y, z)
        self.fen = FENETRES[int(alea.integers(3 if m is not BLANC else 4))]
        self.porte_pref = porte
        self.gardes = {k: set() for k in range(n + 1)}
        self.murs()
        self.noyau()
        self.pieces()
        self.portes()
        self.fenetres()

    def bords(self, cote):
        """[(x, z)] du mur de ce côté, sans les angles."""
        x0, z0, x1, z1 = self.x0, self.z0, self.x1, self.z1
        return {"north": [(x, z0) for x in range(x0 + 1, x1)], "south": [(x, z1) for x in range(x0 + 1, x1)], "west": [(x0, z) for z in range(z0 + 1, z1)], "east": [(x1, z) for z in range(z0 + 1, z1)]}[cote]

    def expose(self, cote):
        dx, dz = VEC[cote]
        return [(x, z) for x, z in self.bords(cote) if self.dehors(x + dx, z + dz)]

    def murs(self):
        v, m = self.v, self.m
        v.boite(self.x0, -3, self.z0, self.x1, 0, self.z1, m.bas)
        v.boite(self.x0, 1, self.z0, self.x1, self.toit, self.z1, m.mur)
        for k in range(self.n):
            v.boite(self.x0 + 1, 4 * k, self.z0 + 1, self.x1 - 1, 4 * k, self.z1 - 1, "d:carreaux_terre_cuite" if k == 0 else "d:bois_palmier")
            v.vide(self.x0 + 1, 4 * k + 1, self.z0 + 1, self.x1 - 1, 4 * k + 3, self.z1 - 1)
        v.murs(self.x0, 0, self.z0, self.x1, 1, self.z1, m.bas)
        v.vide(self.x0, self.toit + 1, self.z0, self.x1, self.toit + 4, self.z1)

    def noyau(self):
        """Escalier à deux volées dans un rectangle de 2 x 6 contre un mur ; la dernière mène au toit."""
        ix0, iz0, ix1, iz1 = self.x0 + 1, self.z0 + 1, self.x1 - 1, self.z1 - 1
        w, d = ix1 - ix0 + 1, iz1 - iz0 + 1
        self.core = None
        l = []
        if d >= 6:
            for cote in ("west", "east"):
                for a in {iz0, iz1 - 5}:
                    l.append(("z", cote, a))
        if w >= 6:
            for cote in ("north", "south"):
                for a in {ix0, ix1 - 5}:
                    l.append(("x", cote, a))
        if not l:
            return
        # loin de la façade principale, plutôt contre un mur aveugle
        def note(t):
            return len(self.expose(t[1])) + self.alea.random() * 3 + (0 if (d if t[0] == "z" else w) > 6 else 1)
        axe, cote, a = min(l, key=note)
        self.core = (axe, cote, a)
        if axe == "z":
            c0, c1 = (ix0, ix0 + 1) if cote == "west" else (ix1, ix1 - 1)
            self.rect = (min(c0, c1), a, max(c0, c1), a + 5)
            self.dir = lambda col, k: ((c0 if col == 0 else c1), a + k)
            fA, fB = "north", "south"
        else:
            c0, c1 = (iz0, iz0 + 1) if cote == "north" else (iz1, iz1 - 1)
            self.rect = (a, min(c0, c1), a + 5, max(c0, c1))
            self.dir = lambda col, k: (a + k, (c0 if col == 0 else c1))
            fA, fB = "west", "east"
        dehors = {"z": (1 if cote == "west" else -1, 0), "x": (0, 1 if cote == "north" else -1)}[axe]
        self.vers = dehors                                           # du mur vers la pièce
        for k in range(self.n):
            y = 4 * k
            if k % 2 == 0:
                x, z = self.dir(0, 4)
                self.v.volee(x, y + 1, z, fA, 4, "d:bois_palmier_escalier", sous=self.m.mur)
                bas, haut = (self.dir(0, 5), self.dir(1, 5)), (self.dir(0, 0), self.dir(1, 0))
            else:
                x, z = self.dir(1, 1)
                self.v.volee(x, y + 1, z, fB, 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
                bas, haut = (self.dir(1, 0), self.dir(0, 0)), (self.dir(1, 5), self.dir(0, 5))
            for c in bas:
                self.gardes[k].add(c)
            for c in haut:
                self.gardes[k + 1].add(c)
            p = bas[0] if bas[0] in (self.dir(1, 0), self.dir(1, 5)) else bas[1]
            self.gardes[k].add((p[0] + dehors[0], p[1] + dehors[1]))
            p = haut[0] if haut[0] in (self.dir(1, 0), self.dir(1, 5)) else haut[1]
            self.gardes[k + 1].add((p[0] + dehors[0], p[1] + dehors[1]))
        # kiosque sur le toit
        y, t = self.toit, self.m.mur
        rx0, rz0, rx1, rz1 = self.rect
        self.v.murs(rx0 - 1, y + 1, rz0 - 1, rx1 + 1, y + 2, rz1 + 1, t)
        self.v.vide(rx0, y + 1, rz0, rx1, y + 2, rz1)
        self.v.boite(rx0 - 1, y + 3, rz0 - 1, rx1 + 1, y + 3, rz1 + 1, t)
        self.v.boite(rx0 - 1, y + 4, rz0 - 1, rx1 + 1, y + 4, rz1 + 1, self.m.dalle + "[type=bottom]")
        fin = self.dir(1, 0) if self.n % 2 else self.dir(1, 5)
        px, pz = fin[0] + dehors[0], fin[1] + dehors[1]
        f = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[dehors]
        self.v.vide(px, y + 1, pz, px, y + 2, pz)
        self.v.porte(px, y + 1, pz, "dark_oak_door", f, "left", bool(self.alea.random() < 0.4))
        self.kiosque = (rx0 - 1, rz0 - 1, rx1 + 1, rz1 + 1)
        self.sortie_toit = (px + dehors[0], pz + dehors[1])

    def pieces(self):
        """Partage chaque niveau en deux pièces quand il est assez grand, sans couper l'escalier."""
        ix0, iz0, ix1, iz1 = self.x0 + 1, self.z0 + 1, self.x1 - 1, self.z1 - 1
        self.rooms = []
        for k in range(self.n):
            w, d = ix1 - ix0 + 1, iz1 - iz0 + 1
            r = [(ix0, iz0, ix1, iz1)]
            if w * d >= 40 and self.genre not in ("atelier",):
                opts = []
                c = self.rect if self.core else None
                for x in range(ix0 + 3, ix1 - 2):
                    if c is None or not (c[0] - 1 <= x <= c[2] + 1):
                        opts.append(("x", x))
                for z in range(iz0 + 3, iz1 - 2):
                    if c is None or not (c[1] - 1 <= z <= c[3] + 1):
                        opts.append(("z", z))
                if opts:
                    def note(t):
                        a, b = (t[1] - ix0, ix1 - t[1]) if t[0] == "x" else (t[1] - iz0, iz1 - t[1])
                        return abs(a - b) + self.alea.random() * 2 + (4 if (t[0] == "x") == (w < d) else 0)
                    ax, q = min(opts, key=note)
                    y = 4 * k
                    if ax == "x":
                        self.v.boite(q, y + 1, iz0, q, y + 3, iz1, self.m.mur)
                        l = [(q, z) for z in range(iz0 + 1, iz1)]
                        r = [(ix0, iz0, q - 1, iz1), (q + 1, iz0, ix1, iz1)]
                        voisins = lambda p: ((p[0] - 1, p[1]), (p[0] + 1, p[1]))  # noqa: E731
                        f = "east"
                    else:
                        self.v.boite(ix0, y + 1, q, ix1, y + 3, q, self.m.mur)
                        l = [(x, q) for x in range(ix0 + 1, ix1)]
                        r = [(ix0, iz0, ix1, q - 1), (ix0, q + 1, ix1, iz1)]
                        voisins = lambda p: ((p[0], p[1] - 1), (p[0], p[1] + 1))  # noqa: E731
                        f = "south"
                    l = [p for p in l if all(self.v.libre(a, y + 1, b) and self.v.libre(a, y + 2, b) and self.v.lire(a, y, b) > 1 for a, b in voisins(p))]
                    if not l:
                        l = [(q, iz0 + 1)] if ax == "x" else [(ix0 + 1, q)]
                    p = l[int(self.alea.integers(len(l)))]
                    self.v.vide(p[0], y + 1, p[1], p[0], y + 2, p[1])
                    if self.alea.random() < 0.65:
                        self.v.porte(p[0], y + 1, p[1], "dark_oak_door", f, "left", bool(self.alea.random() < 0.3))
                    self.gardes[k] |= set(voisins(p))
            self.rooms.append(r)

    def portes(self):
        """Porte de rue (et une seconde si la maison donne sur deux côtés)."""
        v = self.v
        c = sorted(COTES, key=lambda s: (s != self.porte_pref, -len(self.expose(s)), self.alea.random()))
        self.rues = []
        for s in c[:2 if len(self.expose(c[1])) >= 4 else 1]:
            dx, dz = VEC[s]
            l = [p for p in self.expose(s) if v.libre(p[0] - dx, 1, p[1] - dz) and v.libre(p[0] - dx, 2, p[1] - dz) and v.lire(p[0] - dx, 0, p[1] - dz) > 1]
            if self.core and l:
                l = [p for p in l if not (self.rect[0] <= p[0] - dx <= self.rect[2] and self.rect[1] <= p[1] - dz <= self.rect[3])] or l
            if not l:
                continue
            l.sort(key=lambda p: abs(p[0] - (self.x0 + self.x1) / 2) + abs(p[1] - (self.z0 + self.z1) / 2) + self.alea.random() * 4)
            x, z = l[0]
            v.vide(x, 1, z, x, 2, z)
            v.porte(x, 1, z, PORTES[int(self.alea.integers(4))], s)
            v.pose(x, 0, z, self.m.bas)
            for h, q in ((1, -1), (2, -1), (1, 1), (2, 1), (3, -1), (3, 0), (3, 1)):    # encadrement de pierre
                a, b = (x + q, z) if dz else (x, z + q)
                if v.nom_de(a, h, b) in (B.etat(self.m.mur), B.etat(self.m.bas)):
                    v.pose(a, h, b, self.m.cadre)
            self.prises |= {(x + (q if dz else 0), h, z + (0 if dz else q)) for q in (-1, 0, 1) for h in (1, 2, 3)}
            self.gardes[0].add((x - dx, z - dz))
            self.rues.append((x, z, s))
            if not v.dedans(x + dx, 1, z + dz):                       # porte sur une rue de la ville, hors de l'îlot
                v.entree(x, z, s, principale=False)

    def fenetres(self):
        v = self.v
        for s in COTES:
            dx, dz = VEC[s]
            E = self.expose(s)
            for k in range(self.n):
                y = 4 * k + 2
                l = [p for p in E if v.libre(p[0] - dx, y, p[1] - dz) and v.libre(p[0] - dx, y + 1, p[1] - dz)]
                der = None
                pas = 3 if len(E) < 9 else 4
                for x, z in l:
                    u = x if dz else z
                    if der is not None and u - der < pas or any((x, h, z) in self.prises for h in (y - 1, y, y + 1)):
                        continue
                    if min(abs(u - (self.x0 if dz else self.z0)), abs(u - (self.x1 if dz else self.z1))) < 2:
                        continue
                    if k == 0:
                        D.fenetre(v, x, 3, z, s, "claustra", 1)
                    elif self.alea.random() < 0.85:
                        D.fenetre(v, x, y, z, s, self.fen, 2)
                    der = u

    def garnir(self):
        for k, r in enumerate(self.rooms):
            if self.genre == "ruine":
                continue
            if k == 0:
                e = self.rues[0] if self.rues else None
                r = sorted(r, key=lambda q: 0 if e and q[0] - 1 <= e[0] <= q[2] + 1 and q[1] - 1 <= e[1] <= q[3] + 1 else 1)
                g = {"boutique": ["boutique", "reserve"], "atelier": ["atelier", "reserve"]}.get(self.genre, ["sejour", "cuisine"] if len(r) > 1 else ["cuisine"])
            elif k == self.n - 1 and self.n > 2:
                g = ["enfants", "chambre"]
            else:
                g = ["chambre", "bain"] if len(r) > 1 else ["chambre"]
                r = sorted(r, key=lambda q: -(q[2] - q[0] + 1) * (q[3] - q[1] + 1))
            for q, t in zip(r, g):
                if t == "bain":
                    for x in range(q[0], q[2] + 1):
                        for z in range(q[1], q[3] + 1):
                            if self.v.nom_de(x, 4 * k, z).endswith("bois_palmier"):
                                self.v.pose(x, 4 * k, z, "white_wool")
                c = self.rect if self.core else (0, 0, -1, -1)
                Piece(self.v, *q, 4 * k, self.alea, self.gardes[k], {(x, z) for x in range(c[0], c[2] + 1) for z in range(c[1], c[3] + 1)}).garnir(t)


# ------------------------------------------------------------------------------------------------ l'îlot entier
class Ilot:
    def __init__(self, v, carte, alea, x0=0, z0=0, E=2, fiches=None, passages=True):
        """fiches : {lettre: {"n": niveaux, "m": matière, "genre": …, "porte": côté}} ; ce qui manque est tiré au hasard."""
        L = textwrap.dedent(carte.strip("\n")).split("\n")
        n = max(map(len, L))
        self.L = [l.ljust(n) for l in L]
        self.v, self.alea, self.x0, self.z0, self.E = v, alea, x0, z0, E
        self.W, self.H = n * E, len(L) * E
        self.fiches = fiches or {}
        self.lots = {}
        for j, l in enumerate(self.L):
            for i, c in enumerate(l):
                if c not in ".,= ":
                    a = self.lots.setdefault(c, [i, j, i, j, 0])
                    a[0], a[1], a[2], a[3], a[4] = min(a[0], i), min(a[1], j), max(a[2], i), max(a[3], j), a[4] + 1
        for c, a in self.lots.items():
            if (a[2] - a[0] + 1) * (a[3] - a[1] + 1) != a[4]:
                raise ValueError("maison %s : pas un rectangle (%s)" % (c, a))
        self.sols()
        self.maisons = {}
        for c in sorted(self.lots, key=lambda c: (self.lots[c][1], self.lots[c][0])):
            self.batir(c)
        if passages:
            self.couverts()
        for h in self.maisons.values():                               # les meubles en dernier : ils respectent portes et passages
            h.garnir()
        self.toits()
        self.murs_hauts()

    def car(self, x, z):
        i, j = (x - self.x0) // self.E, (z - self.z0) // self.E
        return self.L[j][i] if 0 <= j < len(self.L) and 0 <= i < len(self.L[0]) else "."

    def ruelle(self, x, z):
        return self.car(x, z) in ".,="

    def boite(self, c):
        i0, j0, i1, j1 = self.lots[c][:4]
        E = self.E
        return self.x0 + i0 * E, self.z0 + j0 * E, self.x0 + (i1 + 1) * E - 1, self.z0 + (j1 + 1) * E - 1

    def sols(self):
        v = self.v
        for j in range(self.H):
            for i in range(self.W):
                x, z = self.x0 + i, self.z0 + j
                c = self.car(x, z)
                if c in ".,=" and v.dedans(x, 0, z):
                    v.pose(x, 0, z, "d:dallage_sable" if c == "," else "d:paves_medina")
                    v.pose(x, -1, z, "sandstone")
                    v.vide(x, 1, z, x, min(v.h - 1, 19), z)
        v.usure(self.x0, 0, self.z0, self.x0 + self.W - 1, 0, self.z0 + self.H - 1, "d:paves_medina", "d:sable_tasse", 0.16)

    def batir(self, c):
        f = dict(self.fiches.get(c, {}))
        x0, z0, x1, z1 = self.boite(c)
        a = self.alea
        if f.get("reserve"):                                         # place laissée à un bâtiment posé à part
            return
        # matière différente des voisines déjà bâties
        vois = {self.maisons[d].m for d in self.maisons if self.touche(c, d)}
        m = f.get("m")
        if m is None:
            l = [SABLE, SABLE, BLANC, BLANC, BRIQUE]
            a.shuffle(l)
            m = next((q for q in l if q not in vois), l[0])
        n = f.get("n") or int(a.choice([1, 2, 2, 3])) if min(x1 - x0, z1 - z0) >= 7 else 1
        self.maisons[c] = Maison(self.v, x0, z0, x1, z1, int(n), m, a, self.ruelle, f.get("genre", "maison"), f.get("porte"))

    def touche(self, c, d):
        a, b = self.lots[c], self.lots[d]
        return a[0] <= b[2] + 1 and b[0] <= a[2] + 1 and a[1] <= b[3] + 1 and b[1] <= a[3] + 1

    def maison_en(self, x, z):
        return self.maisons.get(self.car(x, z))

    # ---- toits : garde-corps côté ruelle, communications entre voisines
    def toits(self):
        v, a = self.v, self.alea
        for c, h in self.maisons.items():
            y = h.toit
            st = str(a.choice(["muret", "plein", "chaperon"]))
            for s in COTES:
                dx, dz = VEC[s]
                bord = {"north": [(x, h.z0) for x in range(h.x0, h.x1 + 1)], "south": [(x, h.z1) for x in range(h.x0, h.x1 + 1)], "west": [(h.x0, z) for z in range(h.z0, h.z1 + 1)],
                        "east": [(h.x1, z) for z in range(h.z0, h.z1 + 1)]}[s]
                for x, z in bord:
                    if v.lire(x, y + 1, z) > 1:
                        continue
                    q = self.maison_en(x + dx, z + dz)
                    if q is None or q.toit < y:
                        v.pose(x, y + 1, z, h.m.muret if st == "muret" else h.m.mur)
                        if st == "chaperon":
                            v.pose(x, y + 2, z, h.m.dalle + "[type=bottom]")
                    elif q.toit == y and (x + z) % 7 < 3 and c < self.car(x + dx, z + dz):
                        v.pose(x, y + 1, z, h.m.muret)
            for x, z in ((h.x0, h.z0), (h.x1, h.z0), (h.x0, h.z1), (h.x1, h.z1)):
                if v.lire(x, y + 1, z) > 1 and v.libre(x, y + 2, z) and st != "muret":
                    v.pose(x, y + 2, z, h.m.mur)
                    v.pose(x, y + 3, z, h.m.dalle + "[type=bottom]")
        # escaliers d'un toit au toit voisin plus haut d'un étage
        self.liens = 0
        for c, h in self.maisons.items():
            for d, q in self.maisons.items():
                if q.toit - h.toit == 4 and self.touche(c, d):
                    self.monter(h, q)
        for h in self.maisons.values():
            self.habiter(h)

    def murs_hauts(self):
        """Murs qui dépassent des toits voisins : fenêtres et bouts de poutres, jamais de grand mur nu ; une petite claustra sur chaque côté des cages d'escalier."""
        v = self.v
        plein = lambda x, y, z: B.famille(v.lire(x, y, z))[1]  # noqa: E731
        for c in sorted(self.maisons):
            h = self.maisons[c]
            if h.genre == "ruine":
                continue
            for s in COTES:
                dx, dz = VEC[s]
                lo, hi = (h.x0, h.x1) if dz else (h.z0, h.z1)
                fixe = {"north": h.z0, "south": h.z1, "west": h.x0, "east": h.x1}[s]
                der = None
                for u in range(lo, hi + 1):
                    x, z = (u, fixe) if dz else (fixe, u)
                    q = self.maison_en(x + dx, z + dz)
                    if q is None or q is h or q.toit >= h.toit:
                        continue
                    if u % 2 == 0 and lo < u < hi and v.dedans(x + dx, h.toit - 1, z + dz) and v.libre(x + dx, h.toit - 1, z + dz) and plein(x, h.toit - 1, z):
                        D.bout(v, x + dx, h.toit - 1, z + dz, s)
                    if min(u - lo, hi - u) < 2 or der is not None and u - der < 4:
                        continue
                    for k in range(h.n):
                        y = 4 * k + 2
                        if y > q.toit + 1 and all(v.libre(x + a * dx, y + b, z + a * dz) for a in (-1, 1) for b in (0, 1)) and plein(x, y, z) and plein(x, y + 1, z):
                            D.fenetre(v, x, y, z, s, h.fen, 2)
                            der = u
                k = getattr(h, "kiosque", None)
                if k:
                    x, z = ((k[0] + k[2]) // 2, k[1] if s == "north" else k[3]) if dz else (k[0] if s == "west" else k[2], (k[1] + k[3]) // 2)
                    y = h.toit + 2
                    if plein(x, y, z) and v.libre(x - dx, y, z - dz) and v.dedans(x + dx, y, z + dz) and v.libre(x + dx, y, z + dz):
                        D.fenetre(v, x, y, z, s, "claustra", 1)

    def libre_toit(self, h, x, z):
        k = getattr(h, "kiosque", None)
        if not (h.x0 < x < h.x1 and h.z0 < z < h.z1) or k and k[0] <= x <= k[2] and k[1] <= z <= k[3]:
            return False
        return self.v.libre(x, h.toit + 1, z) and self.v.libre(x, h.toit + 2, z) and self.v.lire(x, h.toit, z) > 1

    def monter(self, h, q):
        """Volée de quatre marches sur le toit de h, contre le mur de q, puis brèche dans son garde-corps."""
        v, y = self.v, h.toit
        essais = []
        if q.x0 == h.x1 + 1 or q.x1 == h.x0 - 1:
            x, bx = (h.x1 - 1, q.x0) if q.x0 == h.x1 + 1 else (h.x0 + 1, q.x1)
            for z in range(max(h.z0 + 1, q.z0 + 2), min(h.z1 - 5, q.z1 - 6) + 1):
                essais.append(([(x, z + k) for k in range(5)], "south", (bx, z + 4)))
                essais.append(([(x, z + 4 - k) for k in range(5)], "north", (bx, z)))
        if q.z0 == h.z1 + 1 or q.z1 == h.z0 - 1:
            z, bz = (h.z1 - 1, q.z0) if q.z0 == h.z1 + 1 else (h.z0 + 1, q.z1)
            for x in range(max(h.x0 + 1, q.x0 + 2), min(h.x1 - 5, q.x1 - 6) + 1):
                essais.append(([(x + k, z) for k in range(5)], "east", (x + 4, bz)))
                essais.append(([(x + 4 - k, z) for k in range(5)], "west", (x, bz)))
        self.alea.shuffle(essais)
        for l, f, b in essais:
            l = [(int(p[0]), int(p[1])) for p in l]
            f, b = str(f), (int(b[0]), int(b[1]))
            if not all(self.libre_toit(h, *p) for p in l):
                continue
            s = getattr(h, "sortie_toit", None)
            if s in l:
                continue
            # la case d'arrivée : de la dernière marche, on passe sur le mur mitoyen de h puis sur le toit de q
            dx, dz = VEC[f]
            for k in range(4):
                v.boite(l[k][0], y + 1, l[k][1], l[k][0], y + k, l[k][1], h.m.mur) if k else None
                v.pose(l[k][0], y + 1 + k, l[k][1], B.avec(h.m.esc, facing=f, half="bottom"))
            v.boite(l[4][0], y + 1, l[4][1], l[4][0], y + 4, l[4][1], h.m.mur)
            v.vide(l[4][0], y + 5, l[4][1], l[4][0], y + 6, l[4][1])
            sx, sz = (1 if b[0] > l[4][0] else -1 if b[0] < l[4][0] else 0), (1 if b[1] > l[4][1] else -1 if b[1] < l[4][1] else 0)
            x, z = l[4][0] + sx, l[4][1] + sz
            while (x, z) != (b[0] + sx, b[1] + sz):
                v.pose(x, y + 4, z, q.m.mur)
                v.vide(x, y + 5, z, x, y + 7, z)
                x, z = x + sx, z + sz
            self.liens += 1
            return True
        return False

    def habiter(self, h):
        """Vie sur le toit : pergola, linge, jarres, parabole ; un conteneur de temps en temps."""
        v, a, y = self.v, self.alea, h.toit + 1
        c = [(x, z) for x in range(h.x0 + 1, h.x1) for z in range(h.z0 + 1, h.z1) if self.libre_toit(h, x, z)]
        if len(c) < 14:
            return
        libre = lambda x0, z0, x1, z1: all((x, z) in S for x in range(x0, x1 + 1) for z in range(z0, z1 + 1))  # noqa: E731
        S = set(c)
        s = getattr(h, "sortie_toit", None)
        if s:
            for q in list(S):
                if abs(q[0] - s[0]) + abs(q[1] - s[1]) < 2:
                    S.discard(q)
        a.shuffle(c)
        r = a.random()
        if r < 0.45:
            for x, z in c:
                x, z = int(x), int(z)
                if libre(x, z, x + 3, z + 2):
                    D.pergola(v, x, z, x + 3, z + 2, y, 3, toile_=True)
                    v.meuble(x + 1, y, z + 1, "table_plateau", "south")
                    v.pose(x + 2, y, z + 1, "d:coussin_rouge")
                    S -= {(q, w) for q in range(x, x + 4) for w in range(z, z + 3)}
                    break
        for n, f, w in (("corde_linge", "south", 2), ("jarre", None, 1), ("jarre", None, 1), ("parabole", None, 1), ("loot", None, 1)):
            if a.random() < (0.55 if n != "loot" else 0.4):
                for x, z in c:
                    x, z = int(x), int(z)
                    if libre(x, z, x + w - 1, z):
                        if n == "corde_linge":
                            v.meuble(x, y, z, n, f)
                        elif n == "jarre":
                            v.pose(x, y, z, "d:jarre[taille=%s]" % ("grand", "moyen", "petit")[int(a.integers(3))])
                        elif n == "parabole":
                            v.pose(x, y, z, "d:antenne_parabolique[facing=south]")
                        else:
                            v.conteneur(x, y, z, ("t2_clapier", "t2_tonneau", "t2_seau", "t2_glaciere", "t1_cagettes_marche")[int(a.integers(1, 5))], "south")
                        S -= {(q, z) for q in range(x, x + w)}
                        break

    # ---- passages couverts : une chambre au-dessus de la ruelle
    def couverts(self):
        v = self.v
        vus = set()
        self.passages = []
        for j, l in enumerate(self.L):
            for i, c in enumerate(l):
                if c != "=" or (i, j) in vus:
                    continue
                i1 = i
                while i1 + 1 < len(l) and l[i1 + 1] == "=":
                    i1 += 1
                j1 = j
                while j1 + 1 < len(self.L) and self.L[j1 + 1][i:i1 + 1] == "=" * (i1 - i + 1):
                    j1 += 1
                vus |= {(a, b) for a in range(i, i1 + 1) for b in range(j, j1 + 1)}
                E = self.E
                x0, z0, x1, z1 = self.x0 + i * E, self.z0 + j * E, self.x0 + (i1 + 1) * E - 1, self.z0 + (j1 + 1) * E - 1
                g, d = self.maison_en(x0 - 1, (z0 + z1) // 2), self.maison_en(x1 + 1, (z0 + z1) // 2)
                n, s = self.maison_en((x0 + x1) // 2, z0 - 1), self.maison_en((x0 + x1) // 2, z1 + 1)
                axe = "z" if g and d else "x"                         # sens de la ruelle
                A, Bq = (g, d) if axe == "z" else (n, s)
                m = (A or Bq).m if (A or Bq) else SABLE
                v.boite(x0, 4, z0, x1, 4, z1, "d:bois_palmier")
                v.boite(x0, 5, z0, x1, 8, z1, m.mur)
                v.vide(x0, 5, z0, x1, 7, z1)
                if axe == "z":
                    for z, f in ((z0, "north"), (z1, "south")):
                        v.boite(x0, 4, z, x1, 8, z, m.mur)
                        D.fenetre(v, (x0 + x1) // 2, 6, z, f, "moucharabieh", 2)
                        D.fenetre(v, (x0 + x1) // 2 + 1, 6, z, f, "moucharabieh", 2)
                        for x, e in ((x0, "west"), (x1, "east")):
                            v.pose(x, 3, z, B.avec(m.esc, facing=e, half="top"))
                    portes = [(A, x0 - 1, (z0 + z1) // 2), (Bq, x1 + 1, (z0 + z1) // 2)]
                else:
                    for x, f in ((x0, "west"), (x1, "east")):
                        v.boite(x, 4, z0, x, 8, z1, m.mur)
                        D.fenetre(v, x, 6, (z0 + z1) // 2, f, "moucharabieh", 2)
                        D.fenetre(v, x, 6, (z0 + z1) // 2 + 1, f, "moucharabieh", 2)
                        for z, e in ((z0, "north"), (z1, "south")):
                            v.pose(x, 3, z, B.avec(m.esc, facing=e, half="top"))
                    portes = [(A, (x0 + x1) // 2, z0 - 1), (Bq, (x0 + x1) // 2, z1 + 1)]
                ouvert = 0
                for h, x, z in portes:
                    if h is None or h.n < 2:
                        continue
                    for k in range(0, 4):                             # une case du mur mitoyen qui donne sur du libre des deux côtés
                        for sg in (k, -k):
                            a, b = (x, z + sg) if axe == "z" else (x + sg, z)
                            if axe == "z" and not (z0 < b < z1) or axe == "x" and not (x0 < a < x1):
                                continue
                            ia, ib = (a + (-1 if a < x0 else 1), b) if axe == "z" else (a, b + (-1 if b < z0 else 1))
                            if v.libre(ia, 5, ib) and v.libre(ia, 6, ib) and v.lire(ia, 4, ib) > 1:
                                v.vide(a, 5, b, a, 6, b)
                                h.gardes[1].add((ia, ib))
                                ouvert += 1
                                break
                        else:
                            continue
                        break
                if ouvert and (x1 - x0) * (z1 - z0) >= 9:
                    P = Piece(v, x0 + (axe == "x"), z0 + (axe == "z"), x1 - (axe == "x"), z1 - (axe == "z"), 4, self.alea)
                    P.mur("m", "banquette_orientale"); P.mur("m", "banquette_orientale"); P.lampe(3)
                v.boite(x0, 9, z0, x1, 9, z1, m.dalle + "[type=bottom]")
                v.pose((x0 + x1) // 2, 3, (z0 + z1) // 2, "d:lanterne_orientale[pose=plafond]")
                self.passages.append((x0, z0, x1, z1, axe))

    # ---- planches entre deux toits par-dessus une ruelle
    def planches(self, x, z, axe):
        """Depuis (x, z) dans la ruelle : cherche les deux toits de part et d'autre, à la même hauteur."""
        v = self.v
        if not self.ruelle(x, z):
            return False
        dx, dz = (1, 0) if axe == "x" else (0, 1)
        a = [x, z]
        while self.ruelle(*a) and abs(a[0] - x) + abs(a[1] - z) < 8:
            a = [a[0] - dx, a[1] - dz]
        b = [x, z]
        while self.ruelle(*b) and abs(b[0] - x) + abs(b[1] - z) < 8:
            b = [b[0] + dx, b[1] + dz]
        p, q = self.maison_en(*a), self.maison_en(*b)
        if p is None or q is None or p.toit != q.toit:
            return False
        y = p.toit
        c = [a[0] + dx, a[1] + dz]
        while c != b:
            v.pose(c[0], y, c[1], "d:bois_palmier_dalle[type=top]")
            c = [c[0] + dx, c[1] + dz]
        for k, h, sg in ((a, p, -1), (b, q, 1)):
            v.vide(k[0], y + 1, k[1], k[0], y + 3, k[1])
            e = (k[0] + dx * sg, k[1] + dz * sg)
            if v.lire(e[0], y + 1, e[1]) > 1 and "kiosque" not in dir(h):
                v.vide(e[0], y + 1, e[1], e[0], y + 2, e[1])
        return True

    def liaisons(self, combien=6, echelles=2):
        """Planches de toit en toit au-dessus des ruelles ; si l'autre toit est plus haut, une échelle au bout. Puis quelques échelles de la ruelle au toit."""
        v = self.v
        cand = []
        for j in range(self.H):
            for i in range(self.W):
                x, z = self.x0 + i, self.z0 + j
                if not self.ruelle(x, z):
                    continue
                for dx, dz in ((1, 0), (0, 1)):
                    p = self.maison_en(x - dx, z - dz)
                    if p is None:
                        continue
                    l = [(x, z)]
                    while len(l) <= 6 and self.ruelle(l[-1][0] + dx, l[-1][1] + dz):
                        l.append((l[-1][0] + dx, l[-1][1] + dz))
                    b = (l[-1][0] + dx, l[-1][1] + dz)
                    q = self.maison_en(*b)
                    if q is not None and q is not p and len(l) <= 5:
                        cand.append((l, p, (x - dx, z - dz), q, b, (dx, dz)))
        self.alea.shuffle(cand)
        self.ponts = []
        plein = lambda x, y, z: B.famille(v.lire(x, y, z))[1]  # noqa: E731
        for l, p, ca, q, cb, (dx, dz) in cand:
            if len(self.ponts) >= combien:
                break
            l = [(int(c[0]), int(c[1])) for c in l]
            m = l[len(l) // 2]
            y, haut = min(p.toit, q.toit), max(p.toit, q.toit)
            if haut - y > 5 or haut - y == 1 or any(abs(m[0] - f[0]) + abs(m[1] - f[1]) < 12 for f in self.ponts):
                continue
            ia, ib = (ca[0] - dx, ca[1] - dz), (cb[0] + dx, cb[1] + dz)
            if not self.libre_toit(p, *ia) or not self.libre_toit(q, *ib) or not all(v.libre(c[0], y + k, c[1]) for c in l for k in range(-1, haut - y + 3)):
                continue
            if haut > y:                                              # échelle sur le mur du plus haut
                mur, pied, f = (cb, l[-1], (-dx, -dz)) if q.toit == haut else (ca, l[0], (dx, dz))
                if not all(plein(mur[0], k, mur[1]) for k in range(y + 1, haut + 1)):
                    continue
                cote = [s for s, d in VEC.items() if d == f][0]
                for k in range(y + 1, haut + 1):
                    v.pose(pied[0], k, pied[1], "ladder[facing=%s]" % cote)
            for c in l:
                v.pose(c[0], y, c[1], "d:bois_palmier_dalle[type=top]")
            for c, h in ((ca, p), (cb, q)):
                v.vide(c[0], h.toit + 1, c[1], c[0], h.toit + 3, c[1])
            self.ponts.append(m)
        # de la ruelle au toit : une échelle droite sur un mur plein
        faits = []
        murs = []
        for j in range(self.H):
            for i in range(self.W):
                x, z = self.x0 + i, self.z0 + j
                if self.ruelle(x, z) and self.car(x, z) != "=":
                    for s, (dx, dz) in VEC.items():
                        h = self.maison_en(x - dx, z - dz)
                        if h is not None and h.toit <= 8 and self.libre_toit(h, x - 2 * dx, z - 2 * dz):
                            murs.append((x, z, s))
        self.alea.shuffle(murs)
        for x, z, s in murs:
            x, z, s = int(x), int(z), str(s)
            dx, dz = VEC[s]
            h = self.maison_en(x - dx, z - dz)
            if len(faits) >= echelles or any(abs(x - a) + abs(z - b) < 20 for a, b in faits):
                continue
            if all(plein(x - dx, k, z - dz) for k in range(1, h.toit + 1)) and all(v.libre(x, k, z) for k in range(1, h.toit + 3)) and self.ruelle(x + dx, z + dz):
                for k in range(1, h.toit + 1):
                    v.pose(x, k, z, "ladder[facing=%s]" % s)
                v.vide(x - dx, h.toit + 1, z - dz, x - dx, h.toit + 3, z - dz)
                faits.append((x, z))
        self.echelles = faits
        return len(self.ponts)

    # ---- vie de la rue
    def rue(self, densite=1.0):
        v, a = self.v, self.alea
        murs = []
        for j in range(self.H):
            for i in range(self.W):
                x, z = self.x0 + i, self.z0 + j
                if not self.ruelle(x, z) or not v.libre(x, 1, z):
                    continue
                for f in COTES:
                    dx, dz = VEC[OPP[f]]
                    h = self.maison_en(x + dx, z + dz)
                    if h is not None:
                        murs.append((x, z, f))
        a.shuffle(murs)
        portes = {(x + VEC[s][0] * k, z + VEC[s][1] * k) for h in self.maisons.values() for x, z, s in getattr(h, "rues", ()) for k in (1, 2)}
        n = {"lanterne": 0, "jarre": 0, "banc": 0, "auvent": 0, "loot": 0}
        maxi = {k: int(q * densite * len(murs) / 260) + 1 for k, q in (("lanterne", 9), ("jarre", 12), ("banc", 5), ("auvent", 5), ("loot", 3.2))}
        pris = []
        for x, z, f in murs:
            x, z, f = int(x), int(z), str(f)
            if (x, z) in portes or any(abs(x - p[0]) + abs(z - p[1]) < 3 for p in pris):
                continue
            dx, dz = VEC[f]
            large = sum(self.ruelle(x + dx * k, z + dz * k) for k in range(1, 4))
            bx, bz = VEC[OPP[f]]
            plein = B.famille(v.lire(x + bx, 3, z + bz))[1]
            if n["lanterne"] < maxi["lanterne"] and plein and v.libre(x, 3, z) and all(abs(x - p[0]) + abs(z - p[1]) > 9 for p in pris if p[2] == "l"):
                v.pose(x, 3, z, "d:lanterne_orientale_murale[facing=%s]" % f)
                n["lanterne"] += 1
                pris.append((x, z, "l"))
            elif n["jarre"] < maxi["jarre"] and large >= 2:
                v.pose(x, 1, z, "d:jarre[taille=%s]" % ("grand", "moyen", "petit")[int(a.integers(3))])
                n["jarre"] += 1
                pris.append((x, z, "j"))
            elif n["banc"] < maxi["banc"] and large >= 3:
                nom = ("etal_bois", "banquette_orientale", "sacs_epices", "rouleaux_tapis")[int(a.integers(4))]
                rx, rz = VEC[DROITE[f]]
                if nom != "etal_bois" or self.ruelle(x + rx, z + rz) and v.libre(x + rx, 1, z + rz) and (x + rx, z + rz) not in portes:
                    v.meuble(x, 1, z, nom, f)
                    n["banc"] += 1
                    pris.append((x, z, "b"))
            elif n["loot"] < maxi["loot"] and large >= 2:
                v.conteneur(x, 1, z, ("t1_sacs_poubelle", "t1_cagettes_marche", "t1_cartons_ecrases", "t1_poubelle_metal", "t2_caisses_pommes", "t1_grand_cabas")[int(a.integers(6))], f)
                n["loot"] += 1
                pris.append((x, z, "c"))
        # auvents de toile au-dessus de quelques portes, un étal dessous quand la rue est assez large
        couleurs = ["rouge", "safran", "bleue"]
        for k, h in enumerate(sorted(self.maisons.values(), key=lambda h: (getattr(h, "genre", "") not in ("boutique", "atelier"), h.x0, h.z0))):
            for x, z, s in getattr(h, "rues", ())[:1]:
                dx, dz = VEC[s]
                rx, rz = VEC[DROITE[s]]
                l = [(x + dx + rx * q, z + dz + rz * q) for q in (-1, 0, 1, 2)]
                l = [p for p in l if v.dedans(p[0], 3, p[1]) and self.ruelle(*p) and v.libre(p[0], 3, p[1]) and v.libre(p[0], 2, p[1]) and B.famille(v.lire(p[0] - dx, 3, p[1] - dz))[1]]
                if n["auvent"] >= maxi["auvent"] or len(l) < 3 or not self.ruelle(x + 2 * dx, z + 2 * dz):
                    continue
                for p in l:
                    v.meuble(p[0], 3, p[1], "auvent_toile_" + couleurs[k % 3], s)
                n["auvent"] += 1
        # quelques climatiseurs aux étages
        faits = 0
        for x, z, f in murs[1::7]:
            x, z, f = int(x), int(z), str(f)
            bx, bz = VEC[OPP[f]]
            if faits < 3 and all(v.libre(x, y, z) for y in (5, 6, 7)) and B.famille(v.lire(x + bx, 6, z + bz))[1] and self.car(x, z) != "=":
                v.meuble(x, 6, z, "climatiseur", f)
                faits += 1
        # voiles tendus au-dessus des ruelles, entre deux murs
        faits = 0
        for x, z, f in murs[::3]:
            x, z, f = int(x), int(z), str(f)
            if faits >= int(4 * densite) or f not in ("south", "east"):
                continue
            dx, dz = VEC[f]
            l = []
            c = (x, z)
            while self.ruelle(*c) and len(l) < 6:
                l.append(c)
                c = (c[0] + dx, c[1] + dz)
            if not 3 <= len(l) <= 5 or self.maison_en(*c) is None:
                continue
            tx, tz = abs(dz), abs(dx)
            bande = [(p[0] + tx * k, p[1] + tz * k) for p in l for k in range(4)]
            y = 5
            if all(self.ruelle(*p) and self.car(*p) != "=" and v.libre(p[0], y, p[1]) and v.libre(p[0], y - 1, p[1]) for p in bande) and all(self.maison_en(l[0][0] - dx + tx * k, l[0][1] - dz + tz * k) is not None for k in range(4)):
                for p in bande:
                    v.pose(p[0], y, p[1], "d:toile_tendue[facing=south]")
                faits += 1
        return n
