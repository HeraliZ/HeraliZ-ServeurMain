#!/usr/bin/env python3
"""Bruits du cargo en mer, tous fabriqués par le calcul (aucun enregistrement).

    python modules/evenements/outils/sons_cargo.py                   refait les .ogg
    python modules/evenements/outils/sons_cargo.py --ecoute DOSSIER  écrit aussi des .wav

Besoins : numpy, et ffmpeg (libvorbis). Mono, 44,1 kHz, Vorbis. On modifie ce script, jamais les .ogg.
- cargo_sirene : corne de brume à air, deux trompes graves, écho sur l'eau (entendue de très loin) ; cargo_machines (boucle) : gros diesel lent de navire, sous la coque ;
  cargo_chaine : l'ancre qui file, maillon après maillon ; cargo_serrure : verrou électrique d'une caisse qui lâche.
"""
import argparse
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "monde" / "outils"))
from sons_helico import SR, enveloppe, filtre, filtre_rond, normer  # noqa: E402

SORTIE = ICI.parent / "src" / "client" / "resources" / "assets" / "heraliz_evenements" / "sounds"


def sirene():
    n = int(7.5 * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(3)
    y = np.zeros(n)
    souffle = np.clip(t / .35, 0, 1) ** .6 * np.clip((4.4 - t) / .5, 0, 1)
    for f, a, d in ((73.4, 1.0, .0), (110.3, .55, .05), (146.2, .30, .02)):
        derive = 1 - .035 * np.exp(-t / .16) + .0016 * np.sin(2 * np.pi * 4.3 * t + d * 40)
        ph = 2 * np.pi * np.cumsum(f * derive) / SR
        # anche battante : riche en harmoniques, qui s'ouvrent avec la pression
        s = sum(np.sin(k * ph + k * d) / k ** (1.05 + .5 * (1 - souffle)) for k in range(1, 22))
        y += a * s * souffle
    y += .16 * filtre_rond(r.normal(0, 1, n), 200, 1800, 2) * souffle
    y = np.tanh(1.3 * normer(y))
    y = filtre_rond(y, 45, 1500, 2)
    # l'écho de la côte, de plus en plus sourd
    e = y.copy()
    for d, a, h in ((.62, .30, 700), (1.35, .17, 480), (2.3, .09, 330)):
        k = int(d * SR)
        e[k:] += a * filtre_rond(y, 45, h, 2)[:n - k]
    return normer(e * np.clip((7.5 - t) / 1.2, 0, 1), .92)


def machines():
    """Diesel lent (deux temps, 6 cylindres, 105 tours par minute) : 10,5 coups par seconde, boucle de 4 s, tôles qui vibrent."""
    n = 4 * SR
    r = np.random.default_rng(6)
    t = np.arange(n) / SR
    m = np.arange(int(.12 * SR)) / SR
    x = np.zeros(n)
    coups = 42
    f = np.tile(np.array([1.0, .78, .9, .72, .95, .82]), 7) + r.normal(0, .03, coups)
    for k in range(coups):
        i = (int(k * n / coups) + np.arange(len(m))) % n
        np.add.at(x, i, f[k] * np.sin(2 * np.pi * (47 * m - 60 * m * m)) * enveloppe(m, .006, .040) + .10 * f[k] * r.normal(0, 1, len(m)) * enveloppe(m, .002, .012))
    tole = sum(a * np.sin(2 * np.pi * q * t + p) for q, a, p in ((21, .30, 0), (42, .22, 1), (63.25, .12, 2), (126.5, .05, 3))) * (1 + .25 * np.sin(2 * np.pi * .5 * t))
    air = .07 * normer(filtre_rond(r.normal(0, 1, n), 120, 900, 2))
    return normer(np.tanh(1.5 * normer(filtre_rond(x, 24, 1400, 2) + .7 * tole + air)), .82)


def maillon(r, f):
    m = np.arange(int(.16 * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * q * m + r.uniform(0, 6)) * np.exp(-m / d) for q, a, d in ((1, 1, .035), (2.76, .7, .022), (5.4, .45, .012), (8.9, .3, .007))) + .5 * r.normal(0, 1, len(m)) * np.exp(-m / .004)


def chaine():
    n = int(5.2 * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(9)
    y = np.zeros(n)
    q = .15
    while q < 3.9:
        k = int(q * SR)
        s = maillon(r, r.uniform(240, 420)) * r.uniform(.5, 1) * min(1, q / .5)
        y[k:k + len(s)] += s[:n - k]
        q += r.uniform(.035, .075)
    y += .5 * filtre_rond(r.normal(0, 1, n), 60, 420, 2) * np.clip(t / .4, 0, 1) * np.clip((4.0 - t) / .3, 0, 1) * 2
    # l'ancre touche l'eau puis le fond ; le frein serre
    k = int(4.0 * SR)
    m = np.arange(n - k) / SR
    y[k:] += 2.2 * np.sin(2 * np.pi * (58 * m - 30 * m * m)) * enveloppe(m, .004, .16) + .9 * filtre_rond(r.normal(0, 1, n - k), 90, 700, 2) * enveloppe(m, .01, .3)
    return normer(np.tanh(1.5 * normer(y)), .9)


def serrure():
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(12)
    y = np.zeros(n)
    for d in (.0, .14):                                               # deux bips
        y += .22 * np.sin(2 * np.pi * 1870 * t) * ((t > d) & (t < d + .07))
    ronfle = np.sign(np.sin(2 * np.pi * 100 * t)) * ((t > .30) & (t < .62))
    y += .10 * filtre(ronfle, 80, 2500, 2)
    for d, f, a in ((.62, 310, 1.0), (.70, 205, .8), (.95, 150, .55)):
        k = int(d * SR)
        s = a * maillon(r, f)
        y[k:k + len(s)] += s[:n - k]
    return normer(y, .85)


SONS = {"cargo_sirene": sirene, "cargo_machines": machines, "cargo_chaine": chaine, "cargo_serrure": serrure}


def ecrire(nom, x, ecoute):
    d = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "a.wav"
        with wave.open(str(f), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(d)
        if ecoute:
            (Path(ecoute) / (nom + ".wav")).write_bytes(f.read_bytes())
        SORTIE.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                        str(SORTIE / (nom + ".ogg"))], check=True)
    print(nom, round(len(x) / SR, 2), "s", (SORTIE / (nom + ".ogg")).stat().st_size, "octets")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--ecoute")
    a = a.parse_args()
    for nom, f in SONS.items():
        ecrire(nom, f(), a.ecoute)


if __name__ == "__main__":
    main()
