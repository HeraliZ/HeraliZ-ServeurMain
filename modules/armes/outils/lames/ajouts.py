#!/usr/bin/env python3
"""Gestes ajoutés par-dessus la pose (piste « mouvement » de TaCZ) : respiration, marche, course. Ils portent sur les parents
des mains (« knife_and_right », « fn_lefthand »), que les autres pistes ne touchent pas : rien ne se mélange, rien ne saute."""
import math

import numpy as np

import moteur as M
import rig as RG


def ecart(pivot, dep=(0, 0, 0), haut=0.0, gauche=0.0, roulis=0.0):
    """Petit déplacement rigide dans le repère des yeux : tourne autour de « pivot » (haut : la pointe monte ; gauche : elle
    part à gauche ; roulis : sens inverse des aiguilles d'une montre), puis se décale de dep."""
    r = M.rot_axe((0, 1, 0), gauche) @ M.rot_axe((1, 0, 0), haut) @ M.rot_axe((0, 0, 1), roulis)
    p = np.asarray(pivot, float)
    return M.mat4(r, p - r @ p + np.asarray(dep, float))


class Ajout(RG.Geste):
    """Animation ajoutée : droite(t), gauche(t) rendent des écarts (4 x 4, repère des yeux) ; camera(t) en degrés."""
    ajoute = True

    def __init__(self, rig, duree, droite, gauche=None, boucle=False, sons=(), camera=None):
        super().__init__(rig, duree, None, sons, boucle)
        self.droite, self.gauche, self.cam = droite, gauche, camera

    def pose(self, t):
        out = {}
        for os_, f in (("knife_and_right", self.droite), ("fn_lefthand", self.gauche)):
            if f is None:
                continue
            r, p = self.rig.vers_os(os_, f(t) @ self.rig.cam)
            out[os_] = {"rotation": r, "position": p}
        if self.cam:
            out["camera"] = {"rotation": RG.camera_bedrock(*self.cam(t))}
        return out


def onde(t, T, k=1, ph=0.0):
    return math.sin(2 * math.pi * (k * t / T + ph))


def melanger(a, b, w):
    """Écart intermédiaire entre deux écarts rigides (rotation au plus court)."""
    from pistes import mat_de_q, q_de_mat, q_exp, q_inv, q_log, q_mul
    qa, qb = q_de_mat(a[:3, :3]), q_de_mat(b[:3, :3])
    q = q_mul(qa, q_exp(q_log(q_mul(q_inv(qa), qb)) * w))
    return M.mat4(mat_de_q(q), a[:3, 3] * (1 - w) + b[:3, 3] * w)


def doux(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def respiration(R, pd, pg, T=4.0, force=1.0):
    """Souffle lent, main qui se resserre une fois par boucle."""
    f = force
    d = lambda t: ecart(pd, (0.10 * f * onde(t, T, 1, 0.10), 0.20 * f * onde(t, T), 0.06 * f * onde(t, T, 1, 0.25)),
                        0.55 * f * onde(t, T, 1, -0.12), 0.35 * f * onde(t, T, 1, 0.2) + 0.18 * f * onde(t, T, 2), 0.45 * f * onde(t, T, 1, 0.05) + 0.30 * f * onde(t, T, 2, 0.3))
    g = lambda t: ecart(pg, (-0.08 * f * onde(t, T, 1, 0.05), 0.18 * f * onde(t, T, 1, -0.06), 0.0), 0.35 * f * onde(t, T, 1, -0.2), 0.0, -0.3 * f * onde(t, T, 1, 0.1))
    return Ajout(R, T, d, g, True)


def marche(R, pd, pg, sens="avant", force=1.0):
    """Balancement de la marche, un pas de chaque côté par boucle (la machine d'états cale la boucle sur la distance)."""
    T = 1.0
    cote, haut, roul = {"avant": (0.42, 0.26, 0.9), "arriere": (0.36, 0.22, 0.7), "cote": (0.30, 0.24, 1.1)}[sens]
    s = -1.0 if sens == "arriere" else 1.0
    f = force
    d = lambda t: ecart(pd, (f * cote * onde(t, T, 1), -f * haut * abs(onde(t, T, 1, 0.25)) + f * haut * 0.6, f * 0.18 * onde(t, T, 2, 0.1) * s),
                        f * 0.5 * onde(t, T, 2, 0.05), -f * 0.6 * onde(t, T, 1, -0.05), f * roul * onde(t, T, 1, 0.08))
    g = lambda t: ecart(pg, (f * cote * 0.8 * onde(t, T, 1, 0.03), -f * haut * abs(onde(t, T, 1, 0.22)) + f * haut * 0.6, -f * 0.2 * onde(t, T, 1, 0.1) * s),
                        f * 0.4 * onde(t, T, 2, 0.1), 0.0, f * 0.7 * roul * onde(t, T, 1, 0.12))
    return Ajout(R, T, d, g, True)
