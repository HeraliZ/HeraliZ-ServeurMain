"""Bande son du film de l'île (film_ile.py monter --son) : ambiances fabriquées ici par le calcul (mer, vent, ruisseau, sous l'eau...), une nappe très douce
dessous et, pour le viaduc, les vrais sons du train de notre jeu. Aucun enregistrement ni musique d'un autre auteur.

    python outils/film_son.py essai <sortie.wav>            quelques secondes de chaque ambiance, à la suite

Chaque plan de film_ile.PLANS dit ce qu'on y entend : « son » : ["mer", "vent"]."""
import subprocess
import sys
import wave
import zlib
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parent.parent
TRAIN = RACINE / "modules/monde/src/client/resources/assets/heralisz_utils/sounds/train"
SR = 48000


def filtre(x, haut=None, bas=None, pente=3):
    """Garde ce qui est entre haut (coupe les graves) et bas (coupe les aigus), en Hz."""
    X, f = np.fft.rfft(x), np.fft.rfftfreq(x.shape[-1], 1 / SR)
    g = np.ones_like(f)
    if bas:
        g /= np.sqrt(1 + (f / bas) ** (2 * pente))
    if haut:
        g /= np.sqrt(1 + (haut / np.maximum(f, 1e-3)) ** (2 * pente))
    return np.fft.irfft(X * g, n=x.shape[-1])


def rose(rng, n):
    """Bruit rose stéréo : plus de graves que d'aigus, comme le vent et l'eau de loin."""
    X = np.fft.rfft(rng.standard_normal((2, n)))
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X / np.sqrt(np.maximum(f, 20)), n=n) * 14


def lent(rng, n, periode, bas, haut):
    """Courbe au hasard qui bouge doucement, un nouveau point toutes les « periode » secondes."""
    p = int(n / SR / periode) + 4
    v, t = rng.uniform(bas, haut, p), np.arange(n) / SR / periode + 0.5
    i, u = t.astype(int), t % 1
    u = u * u * (3 - 2 * u)
    return v[i] * (1 - u) + v[i + 1] * u


def mer(rng, n):
    s = filtre(rose(rng, n), 50, 420) * 0.55
    t, vagues = np.arange(n) / SR, filtre(rose(rng, n), 220, 4200)
    env, t0 = np.zeros((2, n)), rng.uniform(0.2, 1.5)
    while t0 < n / SR + 3:
        for c in (0, 1):
            d, a = t - t0 - 0.35 * c * rng.uniform(0.2, 1), rng.uniform(0.6, 1)
            env[c] += a * np.where(d < 0, np.exp(-(d / 1.15) ** 2), np.exp(-np.maximum(d, 0) / 2.3))
        t0 += rng.uniform(4.6, 7.2)
    return s + vagues * (0.1 + env)


def vent(rng, n, bandes=((90, 260, 1.0), (240, 620, 0.7), (600, 1500, 0.3))):
    s = np.zeros((2, n))
    for bas, haut, g in bandes:
        s += filtre(rose(rng, n), bas, haut) * g * np.stack([lent(rng, n, 1.7, 0.25, 1.1)] * 2) * lent(rng, n, 4.5, 0.6, 1.1)
    return s


def blizzard(rng, n):
    """Vent de neige : le même, plus aigu, avec un sifflement qui monte et descend."""
    t = np.cumsum(lent(rng, n, 2.4, 430, 760)) / SR
    souffle = filtre(rng.standard_normal((2, n)), None, 38) * 3
    return vent(rng, n, ((160, 420, 0.8), (400, 1100, 0.8), (1000, 3200, 0.35))) + souffle * np.sin(2 * np.pi * t) * lent(rng, n, 3.1, 0.05, 0.6)


def sable(rng, n):
    return vent(rng, n) + filtre(rng.standard_normal((2, n)), 3500, 9000) * 0.10 * lent(rng, n, 1.3, 0.0, 1.0) ** 2


def feuilles(rng, n):
    return vent(rng, n) * 0.5 + filtre(rng.standard_normal((2, n)), 1800, 6500) * 0.16 * lent(rng, n, 1.9, 0.1, 1.0) ** 2


def oiseaux(rng, n):
    """Quelques petits chants, loin, à gauche et à droite."""
    s, t0 = np.zeros((2, n)), rng.uniform(0.4, 1.4)
    while t0 < n / SR - 0.8:
        f0, cote, force, pas = rng.uniform(2600, 4300), rng.uniform(0.15, 0.85), rng.uniform(0.25, 0.9), rng.uniform(0.09, 0.17)
        for k in range(rng.integers(2, 6)):
            d = np.arange(int(rng.uniform(0.05, 0.09) * SR)) / SR
            u = d / d[-1]
            f = f0 * (1 + rng.uniform(-0.12, 0.16) * np.sin(np.pi * u) + rng.uniform(-0.1, 0.1) * u)
            c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 2 * force
            i = int((t0 + k * pas) * SR)
            j = min(n, i + len(c))
            if j > i:
                s[0, i:j] += c[:j - i] * (1 - cote)
                s[1, i:j] += c[:j - i] * cote
        t0 += rng.uniform(0.9, 2.6)
    return salle(rng, s, 0.9) * 0.3 + s * 0.5


def ruisseau(rng, n):
    s = filtre(rng.standard_normal((2, n)), 700, 5200) * 0.30 * np.stack([lent(rng, n, 0.09, 0.35, 1.0), lent(rng, n, 0.09, 0.35, 1.0)])
    s += filtre(rose(rng, n), 180, 900) * 0.5
    for _ in range(int(n / SR * 22)):                                 # petites bulles
        i, d = rng.integers(0, n), np.arange(int(rng.uniform(0.02, 0.06) * SR)) / SR
        c = np.sin(2 * np.pi * (rng.uniform(420, 1500) * d + 900 * d * d)) * np.exp(-d / 0.013) * rng.uniform(0.05, 0.32)
        j, cote = min(n, i + len(c)), rng.uniform(0, 1)
        s[0, i:j] += c[:j - i] * (1 - cote)
        s[1, i:j] += c[:j - i] * cote
    return s


def chute(rng, n):
    """Eau du barrage : grave et large."""
    return filtre(rose(rng, n), 60, 2600) * lent(rng, n, 0.6, 0.85, 1.0) + filtre(rng.standard_normal((2, n)), 1500, 7000) * 0.10


def interieur(rng, n):
    """Souterrain : ventilation lointaine, bourdonnement des lampes, une goutte de temps en temps."""
    t = np.arange(n) / SR
    s = filtre(rose(rng, n), 40, 210) * 0.9 + sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((50, 0.10, 0), (100, 0.16, 1), (150, 0.05, 2), (300, 0.012, 3)))
    g, t0 = np.zeros((2, n)), rng.uniform(0.8, 2)
    while t0 < n / SR - 0.3:
        d = np.arange(int(0.09 * SR)) / SR
        c = np.sin(2 * np.pi * (rng.uniform(1300, 1900) * d - 3800 * d * d)) * np.exp(-d / 0.016) * rng.uniform(0.3, 0.8)
        i, cote = int(t0 * SR), rng.uniform(0.2, 0.8)
        j = min(n, i + len(c))
        g[0, i:j] += c[:j - i] * (1 - cote)
        g[1, i:j] += c[:j - i] * cote
        t0 += rng.uniform(1.6, 3.6)
    return s + salle(rng, g, 3.2) * 0.9


def sous_eau(rng, n):
    s = filtre(rose(rng, n), 25, 170) * 1.3 * lent(rng, n, 2.2, 0.6, 1.0)
    b, t0 = np.zeros((2, n)), rng.uniform(0.3, 1)
    while t0 < n / SR - 0.5:                                            # chapelets de bulles
        for k in range(rng.integers(3, 9)):
            d = np.arange(int(0.07 * SR)) / SR
            c = np.sin(2 * np.pi * (rng.uniform(240, 520) * d + 2300 * d * d)) * np.sin(np.pi * d / d[-1]) * rng.uniform(0.1, 0.4)
            i, cote = int((t0 + k * rng.uniform(0.05, 0.12)) * SR), rng.uniform(0.2, 0.8)
            j = min(n, i + len(c))
            if j > i:
                b[0, i:j] += c[:j - i] * (1 - cote)
                b[1, i:j] += c[:j - i] * cote
        t0 += rng.uniform(1.1, 2.6)
    return s + filtre(b, None, 900)


def radiation(rng, n):
    """Zone morte : deux notes graves qui battent, vent creux, compteur."""
    t = np.arange(n) / SR
    s = vent(rng, n, ((120, 330, 1.0), (320, 700, 0.35))) + 0.09 * (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 57.1 * t)) * lent(rng, n, 3, 0.5, 1)
    c = np.zeros((2, n))
    for i in rng.integers(0, n - 400, int(n / SR * 5)):
        c[:, i:i + 220] += rng.standard_normal(220) * np.exp(-np.arange(220) / 38) * rng.uniform(0.15, 0.6)
    return s + filtre(c, 1200, 6000) * 0.8


def ogg(nom):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(TRAIN / (nom + ".ogg")), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).T.astype(float)


def train(rng, n):
    """Le train de notre jeu qui traverse le viaduc : roulement et joints de la voie, de plus en plus près, puis qui s'éloigne un peu."""
    s = np.zeros((2, n))
    for nom, g in (("roulement", 0.8), ("voie", 0.6), ("moteur", 0.35)):
        x = ogg(nom)
        s += np.tile(x, (1, n // x.shape[1] + 1))[:, :n] * g
    joints, t0, k = [ogg("joint_%d" % i) for i in (1, 2, 3, 4)], 0.2, 0
    while t0 < n / SR - 0.4:                                            # bogies : deux coups rapprochés, puis un temps
        x, i = joints[rng.integers(0, 4)], int(t0 * SR)
        j = min(n, i + x.shape[1])
        s[:, i:j] += x[:, :j - i] * 0.7
        t0 += 0.17 if k % 2 == 0 else 0.62
        k += 1
    u = np.linspace(0, 1, n)
    return filtre(s, 40, 3200) * np.clip((u - 0.02) / 0.42, 0, 1) ** 1.6 * (1 - 0.25 * np.clip((u - 0.8) / 0.2, 0, 1))


def salle(rng, s, duree):
    """Écho d'une grande salle."""
    m = int(duree * SR)
    r = filtre(rng.standard_normal((2, m)), 180, 4200) * np.exp(-np.arange(m) / SR / (duree / 4.5))
    r /= np.sqrt((r ** 2).sum(1, keepdims=True))
    k = 1 << (s.shape[1] + m).bit_length()
    return np.fft.irfft(np.fft.rfft(s, k) * np.fft.rfft(r, k), k)[:, :s.shape[1]]


# (fonction, niveau en dB)
SONS = {"mer": (mer, -23), "vent": (vent, -29), "neige": (blizzard, -27), "sable": (sable, -28), "feuilles": (feuilles, -30), "oiseaux": (oiseaux, -39), "ruisseau": (ruisseau, -28),
        "chute": (chute, -25), "interieur": (interieur, -29), "sous_eau": (sous_eau, -25), "radiation": (radiation, -28), "train": (train, -21)}


def ambiance(nom, secondes, graine):
    """Une ambiance (2, n), à son niveau."""
    f, db = SONS[nom]
    s = filtre(f(np.random.default_rng(zlib.crc32(("%s %s" % (nom, graine)).encode())), int(secondes * SR)), 38)
    return s / max(1e-9, np.sqrt((s ** 2).mean())) * 10 ** (db / 20)


ACCORDS = [(57, 64, 69, 71, 76), (53, 60, 69, 72, 76), (48, 55, 64, 67, 74), (55, 59, 62, 69, 74)]       # la mineur, fa, do, sol : notes tenues, communes d'un accord à l'autre


def nappe(secondes):
    """Accords tenus très doux, sans attaque ni mélodie, qui se fondent l'un dans l'autre toutes les neuf secondes."""
    n, rng, s, pas = int(secondes * SR), np.random.default_rng(24), np.zeros((2, int(secondes * SR))), 9.0
    for k in range(int(secondes / pas) + 1):
        d = np.arange(int(min(pas + 5, secondes + 5 - k * pas) * SR)) / SR
        if len(d) < SR:
            break
        env = np.sin(np.pi / 2 * np.clip(d / 4.5, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((d[-1] - d) / 5.0, 0, 1)) ** 2
        for note in ACCORDS[k % 4]:
            f = 440 * 2 ** ((note - 69) / 12)
            for c in (0, 1):
                v = sum(np.sin(2 * np.pi * f * h * (1 + e) * d + rng.uniform(0, 6.3)) / h ** 2.2 for h in (1, 2, 3, 4) for e in (-0.0016, 0.0014 + 0.0004 * c))
                i = int(k * pas * SR)
                j = min(n, i + len(v))
                s[c, i:j] += (v * env)[:j - i] * (0.7 if note > 72 else 1)
    s = filtre(s, 90, 1500, 2)
    s = 0.45 * s + salle(rng, s, 4.5)
    return s / np.sqrt((s ** 2).mean()) * 10 ** (-31 / 20)


def bande(plans, sortie, avec_nappe=True, fondu=1.0):
    """plans : [(début, fin, [sons], graine)] en secondes ; écrit un .wav de la longueur du film."""
    total = max(b for _, b, _, _ in plans)
    n = int(total * SR)
    s = nappe(total) if avec_nappe else np.zeros((2, n))
    for a, b, sons, graine in plans:
        a, b = max(0, a - fondu / 2), min(total, b + fondu / 2)
        for nom in sons:
            x = ambiance(nom, b - a, graine)
            t = np.arange(x.shape[1]) / SR
            x *= np.sin(np.pi / 2 * np.clip(t / (2 * fondu), 0, 1)) * np.sin(np.pi / 2 * np.clip((t[-1] - t) / (2 * fondu), 0, 1))
            i = int(a * SR)
            j = min(n, i + x.shape[1])
            s[:, i:j] += x[:, :j - i]
    t = np.arange(n) / SR
    s *= np.clip(t / 1.5, 0, 1) * np.clip((total - t) / 2.5, 0, 1)
    s = np.tanh(s * 1.25 / 0.9) * 0.9 / 1.25                            # jamais de saturation
    with wave.open(str(sortie), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(s, -1, 1).T * 32767).astype("<i2").tobytes())
    return sortie


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "essai":
        sys.exit(__doc__)
    bande([(6 * k, 6 * k + 6, [nom], "essai") for k, nom in enumerate(SONS)], sys.argv[2], avec_nappe=False)
