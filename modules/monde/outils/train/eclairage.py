"""Lumière cuite : ombre douce dehors, lampes, fenêtres et ombre douce dedans."""
import numpy as np

JOUR = np.array([0.90, 0.96, 1.0]); CHAUD = np.array([1.0, 0.80, 0.52])


def dehors(scene, rayons=48, portee=2.6, sol=-0.32, bas=0.45, force=0.80, mini=0.10):
    def f(P, N):
        v = scene.voir(P, N, rayons, portee, sol)
        ny = N[:, 1] / (np.linalg.norm(N, axis=1) + 1e-9)
        e = v[:, 0] + bas * v[:, 1]; r = (1 + ny) / 2 + bas * (1 - ny) / 2
        k = np.clip(e / r, 0, 1) ** force
        return np.repeat((mini + (1 - mini) * k)[:, None], 3, 1)
    return f


def dedans(scene, lampes, rayons=48, portee=2.2, amb=0.20, fen=0.9, expo=1.0, ombres=5):
    """lampes : (x, y, z, taille, portée, r, v, b) ; le ciel vu par les fenêtres éclaire aussi ; le résultat est une couleur 0..1."""
    lampes = np.asarray(lampes, float).reshape(-1, 8)
    def f(P, N):
        v = scene.voir(P, N, rayons, portee, -99)
        # rayons sortis par une fenêtre : ce sont ceux qui ne touchent rien ; à portée courte on ne les distingue pas du milieu de la pièce,
        # donc un second passage à longue portée
        w = scene.voir(P, N, rayons // 2, 60.0, -99)
        e = amb * np.array([1.0, 0.93, 0.82]) * v[:, 2:3] ** 1.3 + fen * JOUR * w[:, 0:1]
        e = e + scene.lampes(P, N, lampes, ombres)
        e = e * expo
        e = e / (1 + 0.45 * e) * 1.12                                           # doux dans les hautes lumières
        return np.clip(e, 0.0, 1.0) ** (1 / 2.2)
    return f
