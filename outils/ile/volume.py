"""Volume : un bâtiment ou un objet de décor de la nouvelle carte, construit bloc par bloc.

Repère : x vers l'est, y vers le haut, z vers le sud. FAÇADE PRINCIPALE AU SUD (z le plus grand) : la rue est là.
y = 0 est le SOL (le plancher du rez-de-chaussée, à hauteur du trottoir) ; on marche à y = 1. y < 0 : cave et fondations.
Un bloc jamais posé = « rien » : le terrain reste. v.vide(...) pose de l'air (creuse). L'intérieur d'un bâtiment doit être posé (air compris).
"""
import json
import math
from collections import deque
from pathlib import Path

import numpy as np

import blocs as B
from blocs import ID, AIR, RIEN, avec, etat, NOMS

ICI = Path(__file__).resolve().parent
CONT = json.loads((ICI / "donnees/conteneurs.json").read_text())
_f = ICI / "donnees/props.json"
PROPS = json.loads(_f.read_text()) if _f.exists() else {}
VEC = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
DROITE = {"north": "east", "east": "south", "south": "west", "west": "north"}         # sens des aiguilles d'une montre
GAUCHE = {b: a for a, b in DROITE.items()}


# décors que l'on traverse ou sur lesquels on marche sans sauter
SANS_CORPS = {"passerelle_corde", "passerelle_poteau", "cable_pente", "bout_poutre", "auvent_toile_rouge", "auvent_toile_bleue", "auvent_toile_safran", "toile_tendue", "guirlande", "lustre_oriental", "mousse_pendante", "cables_pendants", "bouquet_palmier", "fronde_palmier", "fronde_palmier_diagonale", "porte_au_sol", "eau_decor",
              "coussin", "coussin_bleu", "coussin_rouge", "palme", "palme_diagonale", "palme_retombante", "palme_seche", "palmier_coeur", "plaque_egout", "grille_egout",
              "faux_plafond", "faux_plafond_casse", "chemin_cables", "neon_plafonnier", "neon_plafonnier_eteint", "cadre_mural", "horloge_murale", "miroir_mural", "porte_serviettes",
              "cuisine_meuble_haut", "cuisine_hotte", "tableau_blanc", "tableau_liege", "ecran_mural", "ecran_mural_casse", "store_venitien", "rideau_gauche", "rideau_droit", "lampe_operation",
              "lampe_suspendue", "ambiance", "ampoule_fil", "neon_plafond", "applique_laiton", "lampe_grillagee", "affiche", "tag_mur", "jonchee", "dalle_plafond_tombee"}


def cellule(c, face):
    """Case du repère d'un modèle (avant vers +z, +x à droite de celui qui le regarde) -> décalage dans le monde."""
    x, y, z = c
    return {"north": (-x, y, -z), "east": (z, y, -x), "west": (-z, y, x)}.get(face, (x, y, z))


# ------------------------------------------------------------------------------------------------ usure : jamais de damier (règle du propriétaire, 24/12)
_f = ICI / "donnees/clartes.json"
_CLARTES = json.loads(_f.read_text()) if _f.exists() else {}
_D, _M = "heraliz_decors:", "minecraft:"
# mur : ses versions usées, dessinées dans le même ton (vérifié sur les images le 24/12) ; tout autre couple se voyait comme des carrés collés : là, le mur reste uni
USEES = {_D + "enduit_blanc": (_D + "enduit_blanc_use",), _D + "enduit_blanc_use": (_D + "enduit_blanc",), _D + "enduit_sable": (_D + "enduit_sable_use",), _D + "brique_crue": (_D + "brique_crue_usee",),
         _D + "panneau_carlingue": (_D + "panneau_carlingue_use",), _D + "sable_tasse": (_D + "sable_dune",),
         _M + "gray_terracotta": (_M + "light_blue_terracotta",), _M + "white_terracotta": (_M + "lime_concrete",),
         _M + "light_gray_concrete": (_M + "light_gray_wool",), _M + "stone_bricks": (_M + "mossy_stone_bricks", _M + "cracked_stone_bricks"),
         _M + "cobblestone": (_M + "mossy_cobblestone",), _M + "packed_ice": (_M + "blue_ice",), _M + "black_wool": (_D + "bitume_fissure",)}
ECART_SOL = 36                                                         # au sol, une nappe de sable, de terre ou de gravier est naturelle si sa clarté reste proche ; au-delà, elle ferait une tache


def _matiere_usee(ancien, neuf, mur):
    """La matière d'usure, ou None si elle ferait une tache : la surface reste alors d'une seule matière."""
    if B.base(neuf) in USEES.get(ancien, ()):
        return neuf
    a, b = _CLARTES.get(ancien), _CLARTES.get(B.base(neuf))
    return neuf if not mur and a is not None and b is not None and abs(a - b) <= ECART_SOL else None


def _voisines(m):
    """Nombre de voisines (par une face) vraies de chaque case d'un masque."""
    n = np.zeros(m.shape, np.int8)
    for ax in range(m.ndim):
        a, b = [slice(None)] * m.ndim, [slice(None)] * m.ndim
        a[ax], b[ax] = slice(1, None), slice(None, -1)
        n[tuple(a)] += m[tuple(b)]
        n[tuple(b)] += m[tuple(a)]
    return n


def _grandes(m, mini):
    """Le masque sans ses nappes de moins de `mini` cases."""
    r, reste = np.zeros(m.shape, bool), m.copy()
    for p in np.argwhere(m):
        p = tuple(int(k) for k in p)
        if not reste[p]:
            continue
        reste[p] = False
        l, i = [p], 0
        while i < len(l):
            y, z, x = l[i]
            i += 1
            for e in ((y + 1, z, x), (y - 1, z, x), (y, z + 1, x), (y, z - 1, x), (y, z, x + 1), (y, z, x - 1)):
                if min(e) >= 0 and e[0] < m.shape[0] and e[1] < m.shape[1] and e[2] < m.shape[2] and reste[e]:
                    reste[e] = False
                    l.append(e)
        if len(l) >= mini:
            for e in l:
                r[e] = True
    return r


class Volume:
    def __init__(self, l, h, p, cave=0, nom="", graine=0):
        """l : est-ouest, h : hauteur au-dessus du sol (y de 0 à h-1), p : nord-sud, cave : blocs sous le sol."""
        self.l, self.h, self.p, self.cave, self.nom = l, h, p, cave, nom
        self.a = np.zeros((h + cave, p, l), np.uint16)
        self.donnees = {}                       # (x, y, z) -> données de bloc (dict NBT), rare
        self.loot = []                          # (x, y, z, nom)
        self.notes = {}                         # tout ce que l'assembleur doit savoir : entrees, salle, points…
        self.alea = np.random.default_rng(graine)
        self.avis = []

    # ------------------------------------------------------------------ bas niveau
    def dedans(self, x, y, z):
        return 0 <= x < self.l and -self.cave <= y < self.h and 0 <= z < self.p

    def lire(self, x, y, z):
        return int(self.a[y + self.cave, z, x]) if self.dedans(x, y, z) else 0

    def nom_de(self, x, y, z):
        return NOMS[self.lire(x, y, z)]

    def pose(self, x, y, z, e):
        """Pose un bloc ; hors du volume : signalé, pas d'erreur."""
        if not self.dedans(x, y, z):
            self.avis.append("hors du volume : %s" % ((x, y, z, e),))
            return
        self.a[y + self.cave, z, x] = ID(e)

    def libre(self, x, y, z):
        return self.lire(x, y, z) in (0, 1)

    def boite(self, x0, y0, z0, x1, y1, z1, e):
        """Bornes comprises, dans n'importe quel ordre."""
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        s = self.a[max(0, y0 + self.cave):y1 + self.cave + 1, max(0, z0):z1 + 1, max(0, x0):x1 + 1]
        s[...] = ID(e)
        return s

    def vide(self, x0, y0, z0, x1, y1, z1):
        self.boite(x0, y0, z0, x1, y1, z1, "air")

    def murs(self, x0, y0, z0, x1, y1, z1, e):
        """Les quatre côtés d'une boîte (sans sol ni plafond)."""
        self.boite(x0, y0, z0, x1, y1, z0, e)
        self.boite(x0, y0, z1, x1, y1, z1, e)
        self.boite(x0, y0, z0, x0, y1, z1, e)
        self.boite(x1, y0, z0, x1, y1, z1, e)

    def piece(self, x0, y0, z0, x1, y1, z1, mur=None, sol=None, plafond=None):
        """Pièce : murs de x0 à x1 et z0 à z1 compris ; y0 = plancher, y1 = plafond ; l'intérieur est vidé."""
        self.vide(x0, y0, z0, x1, y1, z1)
        if mur:
            self.murs(x0, y0, z0, x1, y1, z1, mur)
        if sol:
            self.boite(x0, y0, z0, x1, y0, z1, sol)
        if plafond:
            self.boite(x0, y1, z0, x1, y1, z1, plafond)

    def remplacer(self, x0, y0, z0, x1, y1, z1, ancien, neuf, part=1.0):
        """Remplace un bloc par un autre dans une boîte. part < 1 : seulement cette proportion, en nappes (voir usure)."""
        s = self.boite_vue(x0, y0, z0, x1, y1, z1)
        n = B.base(ancien)
        ids = [i for i in np.unique(s) if i > 1 and B.base(int(i)) == n]
        m = np.isin(s, ids)
        if part < 1:
            o = self._bruit(s.shape)[0]                              # mêmes tirages qu'avant le 24/12 : rien d'autre ne bouge dans le bâtiment
            neuf = _matiere_usee(n, neuf, s.shape[0] >= 3)
            if neuf is None or not m.any():
                return
            m = self._nappes((x0, y0, z0, x1, y1, z1), m, part, o)
            t = np.zeros(self.a.shape, bool)
            t[self._tranches(x0, y0, z0, x1, y1, z1)] = m
            self.__dict__.setdefault("usees", []).append((self.a.shape, np.flatnonzero(t), self.a[t], ID(neuf)))
        s[m] = ID(neuf)

    def _nappes(self, boite, m, part, o):
        """Cases usées parmi celles de `m` : de grandes nappes d'un seul tenant, plutôt au pied des murs, sans une case seule. Seules les cases qui se voient comptent ; o : bruit doux."""
        x0, y0, z0, x1, y1, z1 = boite
        x0, x1, y0, y1, z0, z1 = max(0, min(x0, x1)), max(x0, x1), max(0, min(y0, y1) + self.cave), max(y0, y1) + self.cave, max(0, min(z0, z1)), max(z0, z1)
        d = [max(0, k - 1) for k in (y0, z0, x0)]
        g = self.a[d[0]:y1 + 2, d[1]:z1 + 2, d[2]:x1 + 2]
        us, inv = np.unique(g, return_inverse=True)
        plein = np.array([int(i) > 1 and bool(B.DEFS[B.base(int(i))]["plein"]) for i in us])[inv].reshape(g.shape)
        q = [y0 - d[0], z0 - d[1], x0 - d[2]]
        vu = (_voisines(plein) < 6)[q[0]:q[0] + m.shape[0], q[1]:q[1] + m.shape[1], q[2]:q[2] + m.shape[2]] & m
        if vu.sum() < 6:
            return np.zeros(m.shape, bool)
        for ax in range(3):                                          # bruit étalé : des nappes de quatre à huit blocs, pas des carrés semés
            if o.shape[ax] > 2:
                for _ in range(5):
                    c = [(1, 1) if k == ax else (0, 0) for k in range(3)]
                    e = np.pad(o, c, mode="edge")
                    o = (np.take(e, range(0, e.shape[ax] - 2), ax) + np.take(e, range(1, e.shape[ax] - 1), ax) + np.take(e, range(2, e.shape[ax]), ax)) / 3
        o = o / max(1e-6, o[vu].std())
        if m.shape[0] >= 4:                                          # un mur s'use d'abord par le pied
            h = np.arange(m.shape[0])[:, None, None] - np.argmax(m, axis=0)[None]
            o = o - 0.9 * np.exp(-np.maximum(h, 0) / 1.8)
        r = vu & (o <= np.quantile(o[vu], min(1, max(0, part))))
        for _ in range(3):
            n = _voisines(r)
            r = (r & (n >= 2)) | (vu & (n >= 3))                      # ni pointe d'une case, ni trou d'une case
        while True:
            seul = r & (_voisines(r) < 2)
            if not seul.any():
                break
            r[seul] = False
        return _grandes(r, 6)

    def _tranches(self, x0, y0, z0, x1, y1, z1):
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        return np.s_[max(0, y0 + self.cave):y1 + self.cave + 1, max(0, z0):z1 + 1, max(0, x0):x1 + 1]

    def boite_vue(self, x0, y0, z0, x1, y1, z1):
        return self.a[self._tranches(x0, y0, z0, x1, y1, z1)]

    def _bruit(self, forme, taille=2.2):
        """(bruit doux, grain) aux dimensions `forme` ; toujours les mêmes tirages, dans le même ordre."""
        g = self.alea.normal(size=[int(n / taille) + 3 for n in forme])
        ix = [np.arange(n) / taille + self.alea.random() for n in forme]
        o = g
        for ax, i in enumerate(ix):
            k = np.floor(i).astype(int)
            f = (i - k).reshape([-1 if j == ax else 1 for j in range(o.ndim)])
            o = np.take(o, k, ax) * (1 - f) + np.take(o, k + 1, ax) * f
        return o, self.alea.normal(size=forme)

    def taches(self, forme, part, taille=2.2):
        """Masque de taches naturelles (pas un damier) couvrant à peu près `part` de la boîte."""
        o, grain = self._bruit(forme, taille)
        o = o + grain * 0.25
        return o <= np.quantile(o, min(1, max(0, part)))

    def usure(self, x0, y0, z0, x1, y1, z1, ancien, neuf, part=0.15):
        """Usure : une seule matière proche de l'ancienne, en grandes nappes d'un seul tenant (au moins six cases, jamais une seule), plutôt au pied des murs.
        Sur un mur, seulement sa propre version usée (USEES) ; toute autre matière le laisse uni. Le tirage au sort est fait quand même : rien d'autre ne bouge."""
        self.remplacer(x0, y0, z0, x1, y1, z1, ancien, neuf, part)

    # ------------------------------------------------------------------ objets
    def porte(self, x, y, z, bloc="spruce_door", face="south", charniere="left", ouverte=False):
        """Porte de 2 de haut. face : côté vers lequel on sort (comme un joueur dedans qui la pose en regardant dehors)."""
        for k, h in enumerate(("lower", "upper")):
            self.pose(x, y + k, z, avec(bloc, facing=face, half=h, hinge=charniere, open=ouverte))

    def porte_double(self, x, y, z, bloc, face="south", ouverte=False):
        """Deux battants côte à côte : (x, z) est celui de gauche quand on regarde vers `face`."""
        dx, dz = VEC[DROITE[face]]
        self.porte(x, y, z, bloc, face, "left", ouverte)
        self.porte(x + dx, y, z + dz, bloc, face, "right", ouverte)

    def lit(self, x, y, z, bloc="white_bed", face="north"):
        """Lit de Minecraft : (x, z) = pied, la tête va vers `face`."""
        dx, dz = VEC[face]
        self.pose(x, y, z, avec(bloc, facing=face, part="foot"))
        self.pose(x + dx, y, z + dz, avec(bloc, facing=face, part="head"))

    def plante(self, x, y, z, bloc):
        """Plante d'un ou deux blocs de haut."""
        if "half" in B.DEFS[B.decouper(bloc)[0]]["p"]:
            self.pose(x, y, z, avec(bloc, half="lower"))
            self.pose(x, y + 1, z, avec(bloc, half="upper"))
        else:
            self.pose(x, y, z, bloc)

    def conteneur(self, x, y, z, nom, face="south", forcer=False):
        """Conteneur de loot (l:<nom>) tourné vers `face`, avec ses parties invisibles. Renvoie vrai s'il tient."""
        nom = nom.split(":")[-1]
        c = CONT.get(nom)
        if c is None:
            import difflib
            raise B.BlocInconnu("conteneur inconnu : %s ; proches : %s" % (nom, ", ".join(difflib.get_close_matches(nom, CONT, 6, 0.4))))
        places = [cellule(k, face) for k in c["cellules"]]
        if not forcer:
            for d in places:
                if not self.libre(x + d[0], y + d[1], z + d[2]) or not self.dedans(x + d[0], y + d[1], z + d[2]):
                    self.avis.append("%s ne tient pas en %s (face %s) : place prise en %s par %s" % (nom, (x, y, z), face, (x + d[0], y + d[1], z + d[2]),
                                                                                                self.nom_de(x + d[0], y + d[1], z + d[2]) or "le bord"))
                    return False
        for d in places:
            if d == (0, 0, 0):
                self.pose(x, y, z, "l:%s[facing=%s]" % (nom, face))
            elif abs(d[0]) <= 3 and abs(d[2]) <= 3 and 0 <= d[1] <= 3:
                self.pose(x + d[0], y + d[1], z + d[2], "l:partie[dx=%d,dy=%d,dz=%d]" % (d[0] + 3, d[1], d[2] + 3))
        if not nom.startswith("vehicules_"):
            self.loot.append((x, y, z, nom))
        return True

    def meuble(self, x, y, z, nom, face="south", forcer=False, **props):
        """Décor heraliz_decors d'une ou plusieurs cases : (x, y, z) = case en bas à gauche, devant, pour celui qui le regarde ; `face` = côté qu'il montre.
        Les autres cases vont à sa droite, vers le haut et vers le fond."""
        nom = nom.split(":")[-1]
        full = "heraliz_decors:" + nom
        d = B.DEFS.get(full)
        if d is None:
            etat(full)
        t = (B.PREVUS.get(full) or PROPS.get(full) or {}).get("taille") or [1, 1, 1]
        cases = [(i, j, -k) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])]
        lieux = [cellule(c, face) for c in cases]
        if not forcer:
            for e in lieux:
                if not self.dedans(x + e[0], y + e[1], z + e[2]) or not self.libre(x + e[0], y + e[1], z + e[2]):
                    self.avis.append("%s ne tient pas en %s (face %s) : place prise en %s par %s" % (nom, (x, y, z), face, (x + e[0], y + e[1], z + e[2]),
                                                                                                self.nom_de(x + e[0], y + e[1], z + e[2]) or "le bord"))
                    return False
        for n, e in enumerate(lieux):
            pr = dict(props)
            if "facing" in d["p"]:
                pr["facing"] = face
            if len(lieux) > 1:
                pr["case"] = n
            self.pose(x + e[0], y + e[1], z + e[2], avec(full, **pr) if pr else full)
        return True

    def volee(self, x, y, z, face, marches, bloc="oak_stairs", largeur=1, sous=None, degager=3):
        """Volée d'escalier qui MONTE vers `face` : première marche en (x, y, z), largeur vers la droite de celui qui monte ; dégage au-dessus."""
        dx, dz = VEC[face]
        rx, rz = VEC[DROITE[face]]
        for i in range(marches):
            for k in range(largeur):
                a, b, c = x + dx * i + rx * k, y + i, z + dz * i + rz * k
                for q in range(1, degager + 1):
                    if self.dedans(a, b + q, c):
                        self.pose(a, b + q, c, "air")
                self.pose(a, b, c, avec(bloc, facing=face, half="bottom"))
                if sous:
                    for q in range(y, b):
                        self.pose(a, q, c, sous)

    def toit_pentes(self, x0, z0, x1, z1, y, bloc, axe="x", pignon=None, debord=1, faitage=None, pente=1.0):
        """Toit à deux pentes en marches d'escalier. axe : sens du faîtage (« x » = est-ouest). bloc : …_stairs ou …_escalier.
        x0..z1 : contour des murs ; y : première rangée (au ras du haut du mur). pignon : matière des triangles. pente 0.5 : une rangée sur deux en dalles."""
        dalle = bloc.replace("_stairs", "_slab").replace("_escalier", "_dalle")
        a0, a1 = (z0 - debord, z1 + debord) if axe == "x" else (x0 - debord, x1 + debord)
        b0, b1 = (x0 - debord, x1 + debord) if axe == "x" else (z0 - debord, z1 + debord)
        av, ar = ("south", "north") if axe == "x" else ("east", "west")
        n = (a1 - a0 + 1) // 2
        haut = y
        for i in range(n):
            yy = y + (i if pente >= 1 else i // 2)
            for c, f in ((a0 + i, av), (a1 - i, ar)):
                if pente < 1:
                    e = avec(dalle, type="bottom" if i % 2 == 0 else "top")
                else:
                    e = avec(bloc, facing=f, half="bottom")
                for b in range(b0, b1 + 1):
                    q = (b, yy, c) if axe == "x" else (c, yy, b)
                    if self.dedans(*q):
                        self.pose(*q, e)
            if pignon:
                for b in ((x0, x1) if axe == "x" else (z0, z1)):
                    for c in range(max(a0 + i + 1, z0 if axe == "x" else x0), min(a1 - i - 1, z1 if axe == "x" else x1) + 1):
                        q = (b, yy, c) if axe == "x" else (c, yy, b)
                        self.pose(*q, pignon)
            # sous le toit : de l'air (comble)
            for b in range((x0 if axe == "x" else z0) + 1, (x1 if axe == "x" else z1)):
                for c in range(a0 + i + 1, a1 - i):
                    q = (b, yy, c) if axe == "x" else (c, yy, b)
                    if self.dedans(*q) and self.lire(*q) == 0:
                        self.pose(*q, "air")
            haut = yy
        if (a1 - a0 + 1) % 2:
            c = a0 + n
            for b in range(b0, b1 + 1):
                q = (b, haut + 1 if pente >= 1 else haut + (n % 2 == 0), c) if axe == "x" else (c, haut + 1 if pente >= 1 else haut + (n % 2 == 0), b)
                if self.dedans(*q):
                    self.pose(*q, faitage or avec(dalle, type="bottom"))
        return haut

    # ------------------------------------------------------------------ assemblage
    def coller(self, v, x, y, z, quarts=0):
        """Pose un autre volume (son coin 0,0,0 en x, y, z), tourné de `quarts` quarts de tour."""
        w = v.tourne(quarts) if quarts % 4 else v
        for yy in range(-w.cave, w.h):
            if not (-self.cave <= y + yy < self.h):
                continue
            s = w.a[yy + w.cave]
            for zz, xx in zip(*np.nonzero(s)):
                if self.dedans(x + int(xx), y + yy, z + int(zz)):
                    self.a[y + yy + self.cave, z + zz, x + xx] = s[zz, xx]
        self.loot += [(x + a, y + b, z + c, n) for a, b, c, n in w.loot]
        self.donnees.update({(x + a, y + b, z + c): d for (a, b, c), d in w.donnees.items()})

    def tourne(self, quarts):
        """Nouveau volume tourné dans le sens des aiguilles d'une montre."""
        q = quarts % 4
        w = Volume.__new__(Volume)
        w.__dict__.update(self.__dict__)
        w.loot, w.donnees, w.notes, w.usees = list(self.loot), dict(self.donnees), json.loads(json.dumps(self.notes)), []
        a, L, P = self.a, self.l, self.p
        pts = lambda t: t  # noqa: E731
        for _ in range(q):
            a = np.rot90(a, -1, axes=(1, 2))
            pp = P
            pts = (lambda f, m: lambda t: (lambda u: (m - 1 - u[2], u[1], u[0]))(f(t)))(pts, pp)
            L, P = P, L
        w.a = B.table_tour(q)[a].copy() if q else a.copy()
        w.l, w.p = L, P
        w.loot = [(*pts((x, y, z)), n) for x, y, z, n in self.loot]
        w.donnees = {pts(k): d for k, d in self.donnees.items()}
        for k, l in w.notes.items():                                 # listes de points [[x, y, z, …], …] ou {"face": …}
            if isinstance(l, list):
                for e in l:
                    if isinstance(e, dict) and "p" in e:
                        e["p"] = list(pts(tuple(e["p"])))
                        for c in ("face",):
                            for _ in range(q):
                                if c in e:
                                    e[c] = DROITE[e[c]]
        for cle in ("salle", "pose"):                                # salles à carte et pose : points et boîte
            e = w.notes.get(cle)
            for s in (e if isinstance(e, list) else [e] if isinstance(e, dict) else []):
                if not isinstance(s, dict):
                    continue
                for k in ("porte", "lecteur", "lecteurs"):
                    if isinstance(s.get(k), list) and s[k] and isinstance(s[k][0], (int, float)):
                        s[k] = list(pts(tuple(s[k])))
                    elif isinstance(s.get(k), list):
                        s[k] = [list(pts(tuple(u))) for u in s[k]]
                if isinstance(s.get("boite"), list) and len(s["boite"]) == 6:
                    a0, b0 = pts(tuple(s["boite"][:3])), pts(tuple(s["boite"][3:]))
                    s["boite"] = [min(a0[0], b0[0]), min(a0[1], b0[1]), min(a0[2], b0[2]), max(a0[0], b0[0]), max(a0[1], b0[1]), max(a0[2], b0[2])]
                for _ in range(q):
                    if s.get("face") in DROITE:
                        s["face"] = DROITE[s["face"]]
        for k, d in list(w.donnees.items()):                         # parties d'une porte à carte : décalage vers le bloc maître
            if isinstance(d, dict) and "ControllerRel" in d:
                x, y, z = d["ControllerRel"]
                for _ in range(q):
                    x, z = -z, x
                w.donnees[k] = {**d, "ControllerRel": [x, y, z]}
        return w

    def entree(self, x, z, face="south", y=1, principale=True):
        """Note une entrée (porte) : l'assembleur y amène un chemin, le contrôle part de là."""
        self.notes.setdefault("entrees", []).append({"p": [x, y, z], "face": face, "principale": principale})

    def raccords(self):
        for forme, i, anciens, neuf in self.__dict__.get("usees", ()):  # une case usée restée seule (une fenêtre a coupé sa nappe) reprend la matière du mur
            while forme == self.a.shape:
                seule = (self.a.flat[i] == neuf) & (_voisines(self.a == neuf).flat[i] < 2)
                if not seule.any():
                    break
                self.a.flat[i[seule]] = anciens[seule]
        B.raccorder(self.a)
        return self

    def enregistrer(self, f):
        self.raccords()
        u, inv = np.unique(self.a, return_inverse=True)
        np.savez_compressed(f, b=inv.reshape(self.a.shape).astype(np.uint16), palette=np.array([NOMS[i] or "minecraft:air" for i in u]),
                            rien=np.array([i for i, k in enumerate(u) if k == 0]), origine=np.array([0, -self.cave, 0]),
                            loot=np.array(json.dumps([[*map(int, l[:3]), l[3]] for l in self.loot])), notes=np.array(json.dumps(self.notes)))

    # ------------------------------------------------------------------ contrôle
    def controler(self, detail=True):
        """Circulation (tout est accessible à pied depuis les entrées ?), objets qui flottent, portes bouchées, loot hors d'atteinte. Renvoie la liste des défauts."""
        self.raccords()
        d = list(dict.fromkeys(self.avis))
        A = self.a
        H, P, L = A.shape
        dur = np.zeros(len(NOMS), np.int8)                           # 0 passe, 1 plein, 2 demi (marche), 3 échelle, 4 porte
        for i in np.unique(A):
            i = int(i)
            if i < 2:
                continue
            n = B.base(i)
            c = n.split(":")[1]
            q = B.DEFS[n]
            if "hinge" in q["p"] or "part_role" in q["p"] or c == "universal_machine_part":
                dur[i] = 4
            elif "arcade_" in c:
                dur[i] = 1 if "rang=haut" in NOMS[i] else 0
            elif c in SANS_CORPS or c == "gravats" and "taille=petit" in NOMS[i]:
                dur[i] = 0
            elif c in ("ladder", "vine") or c.startswith("echelle"):
                dur[i] = 3
            elif c.endswith(("_slab", "_dalle")):
                dur[i] = 1 if "type=bottom" not in NOMS[i] else 2
            elif c.endswith(("_stairs", "_escalier")):
                dur[i] = 2 if "half=bottom" in NOMS[i] else 1
            elif c.endswith(("_carpet", "_button", "_sign", "_banner", "torch", "_trapdoor", "_fence_gate")) or c in ("snow", "tache_sang", "garde_corps", "garde_corps_gris", "jonchee",
                                                                                                "papiers_au_sol", "cables_au_sol", "tapis_berbere", "tapis_kilim", "tapis_salon"):
                dur[i] = 0
            elif q["dur"]:
                dur[i] = 1
        D = dur[A]
        D[:self.cave + 1][A[:self.cave + 1] == 0] = 1            # sous le sol, un bloc jamais posé = le terrain : on marche dessus
        ent = self.notes.get("entrees", [])
        if not ent:
            d.append("aucune entrée notée (v.entree(x, z, face))")
        # cases où un joueur tient debout : pieds libres, tête libre, appui dessous
        passe = (D == 0) | (D == 3) | (D == 4) | (D == 2)
        vu = np.zeros((H, P, L), bool)
        f = deque()
        for e in ent:
            x, y, z = e["p"]
            y += self.cave
            if 0 <= x < L and 0 <= z < P and 0 <= y < H:
                f.append((y, z, x))
                vu[y, z, x] = True

        def debout(y, z, x):
            if not passe[y, z, x] or D[y, z, x] == 1:
                return False
            if y + 1 < H and (D[y + 1, z, x] in (1, 2)):
                return False
            return True
        while f:
            y, z, x = f.popleft()
            ech = D[y, z, x] == 3
            for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                z2, x2 = z + dz, x + dx
                if not (0 <= z2 < P and 0 <= x2 < L):
                    continue
                for dy in (0, 1, -1, -2, -3):
                    y2 = y + dy
                    if not (0 <= y2 < H) or vu[y2, z2, x2] or not debout(y2, z2, x2):
                        if dy == 0 and 0 <= y2 < H and (D[y2, z2, x2] == 1):
                            pass
                        continue
                    if dy == 1 and y + 2 < H and D[y + 2, z, x] in (1, 2):
                        continue                                     # pas la place de sauter
                    if dy < 0 and any(D[y + k, z2, x2] in (1, 2) for k in range(dy + 1, 2) if 0 <= y + k < H):
                        continue
                    app = y2 == 0 or D[y2 - 1, z2, x2] in (1, 2, 4) or D[y2, z2, x2] in (2, 3)
                    if not app:
                        continue
                    vu[y2, z2, x2] = True
                    f.append((y2, z2, x2))
            if ech or (y + 1 < H and D[y + 1, z, x] == 3) or (y > 0 and D[y - 1, z, x] == 3):
                for dy in (1, -1):
                    y2 = y + dy
                    if 0 <= y2 < H and not vu[y2, z, x] and (D[y2, z, x] in (3, 0)):
                        vu[y2, z, x] = True
                        f.append((y2, z, x))
        self.vu = vu
        n_loin = 0
        for x, y, z, n in self.loot:
            cel = [cellule(k, B.decouper(self.nom_de(x, y, z))[1].get("facing", "south")) for k in CONT[n]["cellules"]]
            ok = False
            for c in cel:
                a, b, c2 = x + c[0], y + c[1] + self.cave, z + c[2]
                for dy in (0, -1, 1, -2):
                    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                        if 0 <= b + dy < H and 0 <= c2 + dz < P and 0 <= a + dx < L and vu[b + dy, c2 + dz, a + dx]:
                            ok = True
                if ok:
                    break
            if not ok:
                n_loin += 1
                if n_loin <= 12:
                    d.append("loot hors d'atteinte : %s en %s" % (n, (x, y, z)))
        if n_loin > 12:
            d.append("… et %d autres conteneurs hors d'atteinte" % (n_loin - 12))
        # espaces fermés jamais atteints (pièces sans accès) : amas de cases où l'on tiendrait debout
        sol = np.zeros((H, P, L), bool)
        cube = np.array([i > 1 and B.DEFS[B.base(i)]["plein"] for i in range(len(NOMS))])
        sol[1:] = ((D[:-1] == 1) & cube[A[:-1]]) | (D[:-1] == 2)     # le dessus d'un meuble n'est pas un plancher
        tient = (A == 1) & sol & ~vu
        tient[:-1] &= (A[1:] == 1)
        reste = np.argwhere(tient)
        if len(reste):
            marque = np.zeros((H, P, L), bool)
            for y, z, x in reste:
                if marque[y, z, x]:
                    continue
                pile, n = [(y, z, x)], 0
                marque[y, z, x] = True
                while pile:
                    b, c, a = pile.pop()
                    n += 1
                    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        q = (b, c + dz, a + dx)
                        if 0 <= q[1] < P and 0 <= q[2] < L and tient[q] and not marque[q]:
                            marque[q] = True
                            pile.append(q)
                if n >= 4:
                    d.append("endroit sans accès : %d cases autour de %s" % (n, (int(x), int(y) - self.cave, int(z))))
        # objets qui flottent
        for y, z, x in np.argwhere(np.isin(A, [i for i in np.unique(A) if i > 1 and any(k in NOMS[i] for k in ("_carpet", "torch", "_button", "pressure", "flower", "lantern[hanging=false"))
                                               and "wall_" not in NOMS[i]])):
            if y > 0 and D[y - 1, z, x] == 0 and A[y - 1, z, x] < 2:
                d.append("flotte : %s en %s" % (NOMS[A[y, z, x]], (int(x), int(y) - self.cave, int(z))))
        if detail:
            for k in d[:40]:
                print("  -", k)
            if len(d) > 40:
                print("  … et", len(d) - 40, "autres")
        return d

    def bilan(self):
        """Nombre de conteneurs par niveau, blocs posés, états différents."""
        from collections import Counter
        t = Counter()
        for *_, n in self.loot:
            p = n.split("_")[0]
            t[p] += 1
        return {"taille": (self.l, self.h, self.p, self.cave), "blocs": int((self.a > 1).sum()), "conteneurs": len(self.loot), "niveaux": dict(sorted(t.items()))}
