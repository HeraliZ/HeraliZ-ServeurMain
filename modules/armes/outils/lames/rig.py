#!/usr/bin/env python3
"""Du geste (décrit dans le repère des yeux) aux os du fichier : arme, bras droit, bras gauche, caméra.

Repère des yeux : x à droite, y en haut, z vers soi, en points (16 = 1 bloc) ; l'œil est à l'origine et regarde vers -z."""
import json
import math

import numpy as np

import moteur as M
from fabrique import B, euler_zyx
from pistes import Piste, PisteRot

ECHELLE_BRAS = 1.5      # « righthand_1 » / « lefthand_1 » : bras allongés, comme les autres armes
LONG = 12.0 * ECHELLE_BRAS
PRISE = 2.6             # le manche passe à cette distance du bout du poing


class Rig:
    def __init__(self, geo, arme, fab, prise):
        """fab : Fabrique (origine du repère de la lame) ; prise : point du manche tenu au repos (s, h, e)."""
        self.m = geo if isinstance(geo, M.Modele) else M.Modele(geo)
        self.arme = arme
        self.o = np.array([0.0, fab.y0, fab.z0])
        self.prise = np.asarray(prise, float)
        self.cam = self.m.camera()
        self.icam = np.linalg.inv(self.cam)
        self.avant = {}
        # bras : point du poing et coude dans l'os « righthand » (bras penché de 0,1 rad, étiré de 1,5)
        self.bras = {}
        for os_, pos, s in (("righthand", "righthand_pos", 1.0), ("lefthand", "lefthand_pos", -1.0)):
            r = M.rot_axe((0, 0, 1), math.degrees(0.1) * s)
            piv = np.array([-5.0 * s, 2.0, 0.0])
            f = lambda p: r @ (np.array(p, float) - piv) + piv
            pose = {os_ + "_1": {"scale": [1, ECHELLE_BRAS, 1]}}
            m = np.eye(4)
            for n in (os_ + "_1", pos):
                m = m @ self.m.locale(n, pose)
            m = m @ M.mat4(t=self.m._pv[pos])
            pt = lambda p: (m @ np.append(f(p), 1))[:3]
            bas, haut = pt((-6.0 * s, 0, 0)), pt((-6.0 * s, 12.0, 0))
            y = (haut - bas) / np.linalg.norm(haut - bas)
            x = np.array([1.0, 0, 0])
            x = x - y * (x @ y)
            x /= np.linalg.norm(x)
            R = np.stack([x, y, np.cross(x, y)], 1)
            self.bras[os_] = (haut - y * PRISE, R)

    # --- matrices

    def lame_vers_modele(self, q):
        """Point (s, h, e) -> repère du modèle au repos (vu)."""
        return self.o + B @ np.asarray(q, float)

    def m_arme(self, p, R, ancre):
        """Matrice œil <- modèle au repos : le point « ancre » de la lame arrive en p, la lame est tournée de R (repère lame -> œil)."""
        r = R @ B.T
        t = np.asarray(p, float) - r @ self.lame_vers_modele(ancre)
        return M.mat4(r, t)

    def m_bras(self, os_, p, R):
        """Matrice œil <- modèle au repos du bras : poing en p, orientation R (colonnes : côté droit, axe vers le poing, dessus)."""
        p0, R0 = self.bras[os_]
        r = R @ R0.T
        return M.mat4(r, np.asarray(p, float) - r @ p0)

    def vers_os(self, os_, m_oeil, parent=None):
        """(rotation, position) Bedrock de l'os pour que ses points au repos arrivent par m_oeil (parents au repos)."""
        g = self.icam @ m_oeil
        if parent is not None:
            g = np.linalg.inv(parent) @ g
        pv = self.m._pv[os_]
        rg = self.m._rg[os_]
        r = g[:3, :3]
        off = r @ pv + g[:3, 3] - pv
        e = self.euler(os_, np.linalg.inv(rg) @ r)
        return [-e[0], -e[1], e[2]], [-off[0], off[1], off[2]]

    def euler(self, os_, r):
        """Angles continus d'une image à l'autre (déroulés, blocage de cardan compris)."""
        av = self.avant.get(os_)
        b = math.asin(max(-1.0, min(1.0, -r[2, 0])))
        if av is not None and abs(math.cos(b)) < 0.015:
            c = math.radians(av[2])
            m = M.rot_xyz([0, math.degrees(b), 0]).T @ M.rot_xyz([0, 0, math.degrees(c)]).T @ r
            s = [math.degrees(math.atan2(m[2, 1], m[1, 1])), math.degrees(b), math.degrees(c)]
            e = [v + 360.0 * round((p - v) / 360.0) for v, p in zip(s, av)]
        else:
            s0 = euler_zyx(r)
            sols = [s0, [s0[0] + 180.0, 180.0 - s0[1], s0[2] + 180.0]]
            if av is None:
                e = s0
            else:
                best = None
                for s in sols:
                    s = [v + 360.0 * round((p - v) / 360.0) for v, p in zip(s, av)]
                    d = sum((v - p) ** 2 for v, p in zip(s, av))
                    if best is None or d < best[0]:
                        best = (d, s)
                e = best[1]
        self.avant[os_] = e
        return e


class Geste:
    """Une animation : fonctions du temps, puis clés Bedrock. etat(t) rend un dictionnaire :
    arme = (p, R, ancre) ; droit, gauche = (poing, R) ; camera = (haut, gauche, roulis) degrés ; os = {nom: {canal: valeur}}."""
    ajoute = False      # True : joué par-dessus la pose (piste « mouvement »), sans les os figés

    def __init__(self, rig, duree, etat, sons=(), boucle=False):
        self.rig, self.duree, self.etat, self.sons, self.boucle = rig, duree, etat, list(sons), boucle

    def pose(self, t):
        rig = self.rig
        e = self.etat(t)
        out = {}
        if "arme" in e:
            r, p = rig.vers_os(rig.arme, rig.m_arme(*e["arme"]))
            out[rig.arme] = {"rotation": r, "position": p}
        for cle, os_ in (("droit", "righthand"), ("gauche", "lefthand")):
            if cle in e:
                r, p = rig.vers_os(os_, rig.m_bras(os_, *e[cle]))
                out[os_] = {"rotation": r, "position": p}
        c = e.get("camera")
        if c is not None:
            out["camera"] = {"rotation": camera_bedrock(*c)}
        for n, v in e.get("os", {}).items():
            out.setdefault(n, {}).update(v)
        return out

    def cles(self, pas=1 / 240.0, tol_r=0.08, tol_p=0.008):
        """{os: {canal: [(t, valeur)]}} : clés serrées, puis celles qu'une ligne droite rend inutiles sont retirées."""
        self.rig.avant = {}
        n = max(1, int(math.ceil(self.duree / pas - 1e-6)))
        T = [min(self.duree, i * self.duree / n) for i in range(n + 1)]
        brut = {}
        for t in T:
            for os_, c in self.pose(t).items():
                for k, v in c.items():
                    brut.setdefault(os_, {}).setdefault(k, []).append((t, np.asarray(v, float)))
        out = {}
        for os_, c in brut.items():
            for k, l in c.items():
                out.setdefault(os_, {})[k] = simplifier(l, tol_r if k == "rotation" else tol_p if k == "position" else 0.002)
        return out


def ecarte(d, b, mini, doux=4.0):
    """Poignet : bras b (colonnes côté, axe vers le poing, dessus) écarté d'au moins « mini » degrés de la direction d, pour que
    le manche sorte de la main sans rentrer dans l'avant-bras. Passage adouci : aucun à-coup quand la règle se met à jouer."""
    if mini <= 0:
        return b
    y = b[:, 1]
    d = d / np.linalg.norm(d)
    phi = math.degrees(math.acos(max(-1.0, min(1.0, float(y @ d)))))
    x = (phi - mini) / doux
    vise = phi if x > 30 else mini + doux * math.log1p(math.exp(x))
    n = np.cross(d, y)
    l = np.linalg.norm(n)
    if l < 1e-6 or vise - phi < 1e-6:
        return b
    return M.rot_axe(n / l, vise - phi) @ b


def paume(d, b, creux):
    """Le manche passe dans la paume, pas au milieu du bras : décalage du poing, du côté opposé à la sortie du manche."""
    y = b[:, 1]
    w = -d + y * float(d @ y)
    l = float(np.linalg.norm(w))
    v = -creux * w / (l + 0.12)
    return v - d * float(v @ d)            # jamais le long du manche : la main reste où elle tient


def poignets(etat, libres=(), mini=42.0, gauche=False, fondu=0.06, creux=1.0):
    """Applique « ecarte » et « paume » aux deux mains qui tiennent l'arme. libres : intervalles où la main droite ne tient pas
    le manche."""
    def tient(t):
        w = 1.0
        for a, b in libres:
            x = min(1.0, max(0.0, min((t - a) / fondu + 1, (b - t) / fondu + 1)))      # 1 dans l'intervalle, fondu autour
            w *= 1 - x * x * (3 - 2 * x)
        return w

    def f(t):
        e = etat(t)
        d = e["arme"][1][:, 0]
        p, b = e["droit"]
        k = tient(t)
        b = ecarte(-d, ecarte(d, b, mini * k), mini * k)
        e["droit"] = (p + paume(d, b, creux * k), b)
        if gauche:
            p, b = e["gauche"]
            k = e.get("tenue", 1.0)
            b = ecarte(d, ecarte(-d, b, mini * k), mini * k)
            e["gauche"] = (p + paume(-d, b, creux * k), b)
        return e
    return f


def camera_bedrock(haut, gauche, roulis):
    """Angles de l'os « camera » : le regard monte de « haut », va à gauche de « gauche », la tête penche de « roulis » degrés.
    TaCZ lit (x, y, -z), en fait des angles et les ajoute au tangage (+ : vers le bas), au lacet (+ : vers la droite), au roulis."""
    return [-haut, -gauche, roulis]


def simplifier(l, tol):
    """Ramer-Douglas-Peucker sur une piste (composantes interpolées en ligne droite, comme TaCZ)."""
    if len(l) <= 2:
        return l
    garde = {0, len(l) - 1}
    pile = [(0, len(l) - 1)]
    T = np.array([a for a, _ in l])
    V = np.array([b for _, b in l])
    while pile:
        a, b = pile.pop()
        if b - a < 2:
            continue
        f = ((T[a + 1:b] - T[a]) / (T[b] - T[a]))[:, None]
        d = np.abs(V[a + 1:b] - (V[a] * (1 - f) + V[b] * f)).max(1)
        i = int(np.argmax(d))
        if d[i] > tol:
            m = a + 1 + i
            garde.add(m)
            pile += [(a, m), (m, b)]
    return [l[i] for i in sorted(garde)]


def animations_json(gestes, commun):
    """gestes : {nom: Geste ou dict Bedrock} ; commun : os figés répétés dans chaque animation des mains."""
    out = {}
    for nom, g in gestes.items():
        if isinstance(g, dict):
            out[nom] = g
            continue
        os_ = {}
        for o, canaux in ({} if g.ajoute else commun).items():
            os_[o] = {k: list(v) for k, v in canaux.items()}
        for o, canaux in g.cles().items():
            for k, l in canaux.items():
                nd = 3 if k == "rotation" else 4
                if len(l) == 1 or (len(l) == 2 and np.allclose(l[0][1], l[1][1], atol=1e-6)):
                    os_.setdefault(o, {})[k] = [round(float(x), nd) + 0.0 for x in l[0][1]]
                else:
                    os_.setdefault(o, {})[k] = {temps(t): [round(float(x), nd) + 0.0 for x in v] for t, v in l}
        a = {"loop": bool(g.boucle)}
        if g.duree > 0.02:
            a["animation_length"] = round(g.duree, 4)
        a["bones"] = os_
        if g.sons:
            a["sound_effects"] = {temps(t): {"effect": s} for t, s in g.sons}
        out[nom] = a
    return {"format_version": "1.8.0", "animations": out}


def temps(t):
    s = ("%.4f" % t).rstrip("0")
    return s + "0" if s.endswith(".") else s
