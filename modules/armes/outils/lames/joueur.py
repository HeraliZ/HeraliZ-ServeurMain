#!/usr/bin/env python3
"""Le lecteur d'animations de TaCZ, recopié (ObjectAnimationRunner, AnimationController) : pistes, fondus en 1 - (1 - x)^4,
mouvement ajouté par-dessus. Les vidéos montrent donc ce que le jeu fait, fondus d'entrée compris."""
import math

import numpy as np

import moteur as M
from pistes import mat_de_q, q_de_mat

ARRET, TENU, BOUCLE = "PLAY_ONCE_STOP", "PLAY_ONCE_HOLD", "LOOP"


def q_euler(v):
    """Angles du fichier (degrés) -> quaternion (repère du fichier, Rz Ry Rx)."""
    return q_de_mat(M.rot_xyz(v))


def euler_q(q):
    from fabrique import euler_zyx
    return np.array(euler_zyx(mat_de_q(q)))


def slerp(a, b, t):
    if a @ b < 0:
        b = -b
    d = min(1.0, a @ b)
    if 1 - d < 1e-6:
        q = a * (1 - t) + b * t
    else:
        o = math.acos(d)
        q = (math.sin((1 - t) * o) * a + math.sin(t * o) * b) / math.sin(o)
    return q / np.linalg.norm(q)


class Lecture:
    def __init__(self, clip, type_):
        self.clip, self.type = clip, type_
        self.t, self.court = 0.0, True
        self.arrete = self.tenu = False
        self.vers = None
        self.fondu = 0.0
        self.tf = 0.0

    def valeur(self, os_, canal, t=None):
        v = self.clip.os[os_][canal].en(self.t if t is None else t)
        return q_euler(v) if canal == "rotation" else np.array(v, float)

    def passer(self, suivante, duree):
        """Fondu vers une autre lecture (transition de TaCZ)."""
        if self.vers is not None and self.fondu > 0:
            depart = self.melange()
        else:
            depart = {(o, c): self.valeur(o, c) for o, cs in self.clip.os.items() for c in cs}
        self.depart = depart
        self.vers, self.fondu, self.tf = suivante, duree, 0.0
        self.court = False

    def melange(self):
        x = min(1.0, self.tf / self.fondu)
        k = 1 - (1 - x) ** 4
        out = {}
        for (o, c), a in self.depart.items():
            if o in self.vers.clip.os and c in self.vers.clip.os[o]:
                b = self.vers.valeur(o, c)
                out[(o, c)] = slerp(a, b, k) if c == "rotation" else a * (1 - k) + b * k
            elif self.type != ARRET:
                n = np.array([1.0, 0, 0, 0]) if c == "rotation" else np.ones(3) if c == "scale" else np.zeros(3)
                out[(o, c)] = slerp(a, n, k) if c == "rotation" else a * (1 - k) + n * k
        return out

    def avancer(self, dt):
        if self.court:
            self.t += dt
            d = self.clip.duree
            if self.t > d:
                if self.type == BOUCLE:
                    self.t = self.t % d if d > 0 else 0.0
                elif self.type == TENU:
                    self.t, self.court, self.tenu = d, False, True
                else:
                    self.t, self.court, self.arrete = d, False, True


class Joueur:
    """Pistes 0 (pose de repos), 1 (gestes) et 2 (mouvement, ajouté)."""

    def __init__(self, clips):
        self.clips = clips
        self.pistes = [None, None, None]
        self.sons = []
        self.temps = 0.0
        self.lancer(0, "static_idle", BOUCLE, 0)
        if "idle" in clips:
            self.lancer(2, "idle", BOUCLE, 0)

    def lancer(self, piste, nom, type_, fondu):
        if nom not in self.clips:
            return False
        l = Lecture(self.clips[nom], type_)
        a = self.pistes[piste]
        if fondu > 0 and a is not None:
            a.passer(l, fondu)
        else:
            self.pistes[piste] = l
        for t, s in self.clips[nom].sons():
            self.sons.append((self.temps + t, s))
        return True

    def avancer(self, dt):
        self.temps += dt
        for i, l in enumerate(self.pistes):
            if l is None:
                continue
            l.avancer(dt)
            if l.vers is not None:
                l.tf += dt
                l.vers.avancer(dt)
                if l.tf >= l.fondu:
                    self.pistes[i] = l.vers

    def pose(self):
        out = {}

        def poser(o, c, v, ajoute):
            d = out.setdefault(o, {})
            if not ajoute:
                d[c] = v
            elif c == "rotation":
                e = euler_q(d[c]) if c in d else np.zeros(3)
                d[c] = q_euler(e + euler_q(v))
            elif c == "scale":
                d[c] = d.get(c, np.ones(3)) * v
            else:
                d[c] = d.get(c, np.zeros(3)) + v
        for i, l in enumerate(self.pistes):
            if l is None:
                continue
            aj = i == 2
            if l.vers is not None:
                m = l.melange()
                for (o, c), v in m.items():
                    poser(o, c, v, aj)
                for o, cs in l.vers.clip.os.items():
                    for c in cs:
                        if (o, c) not in l.depart:
                            poser(o, c, l.vers.valeur(o, c), aj)
            elif not l.arrete:
                for o, cs in l.clip.os.items():
                    for c in cs:
                        poser(o, c, l.valeur(o, c), aj)
        for d in out.values():
            if "rotation" in d:
                d["rotation"] = euler_q(d["rotation"])
        return out
