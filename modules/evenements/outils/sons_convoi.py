#!/usr/bin/env python3
"""Bruits du convoi et des soldats d'événement, tous fabriqués par le calcul (aucun enregistrement).

    python modules/evenements/outils/sons_convoi.py                   refait les .ogg et sounds.json
    python modules/evenements/outils/sons_convoi.py --ecoute DOSSIER  écrit aussi des .wav

Besoins : numpy, et soundfile ou ffmpeg (libvorbis). Mono, 44,1 kHz, Vorbis. On modifie ce script, jamais les .ogg.
- moteur (boucle) : gros diesel de près : claquement des cylindres, turbo, boîte ; moteur_loin (boucle) : le grondement qui
  arrive avant le convoi ; freins : air comprimé et patins ; minigun_chauffe : canons qui montent en régime (l'avertissement du
  tireur lourd, reconnaissable) ; recharge ; tole : balle sur le blindage (trois variantes).
"""
import argparse, json, subprocess, sys, tempfile, wave
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "monde" / "outils"))
from sons_helico import SR, enveloppe, filtre, filtre_rond, normer, periodique  # noqa: E402

ASSETS = ICI.parent / "src" / "client" / "resources" / "assets" / "heraliz_evenements"


def moteur(loin=False):
    """Diesel à six cylindres au ralenti rapide : 38 explosions par seconde, chacune un peu différente, dans une boucle de 2 s."""
    n = 2 * SR
    r = np.random.default_rng(5 + loin)
    t = np.arange(n) / SR
    m = np.arange(int(0.05 * SR)) / SR
    x = np.zeros(n)
    coups = 76
    force = 0.8 + 0.2 * np.tile(np.array([1.0, 0.72, 0.9, 0.78, 0.95, 0.7]), 13)[:coups] + r.normal(0, 0.05, coups)
    for k in range(coups):
        i = (int(k * n / coups) + np.arange(len(m))) % n
        boum = np.sin(2 * np.pi * (62 * m - 210 * m * m)) * enveloppe(m, 0.003, 0.016)
        claque = r.normal(0, 1, len(m)) * enveloppe(m, 0.0006, 0.0035)
        np.add.at(x, i, force[k] * (boum + (0 if loin else 0.42) * claque))
    gronde = filtre_rond(r.normal(0, 1, n), 24, 110, 2)
    if loin:
        y = filtre_rond(x, 26, 190, 3) + 0.8 * normer(gronde)
        return normer(np.tanh(1.4 * normer(y)), 0.8)
    x = filtre_rond(x, 38, 3600, 2)
    turbo = (np.sin(2 * np.pi * 2350 * t + 2.2 * np.sin(2 * np.pi * 1.5 * t)) + 0.5 * np.sin(2 * np.pi * 3520 * t)) * 0.018
    boite = sum(np.sin(2 * np.pi * 228 * k * t) / k ** 1.4 for k in range(1, 7)) * 0.05
    souffle = 0.10 * normer(filtre_rond(r.normal(0, 1, n), 500, 2600, 2))
    return normer(np.tanh(1.7 * normer(x + 0.4 * normer(gronde) + souffle)) + turbo + boite, 0.85)


def freins():
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(8)
    air = filtre(r.normal(0, 1, n), 1500, 9000, 2) * (enveloppe(t, 0.02, 0.10) + 0.9 * np.where(t > 0.55, enveloppe(t - 0.55, 0.01, 0.22), 0))
    patin = np.sin(2 * np.pi * np.cumsum(1130 - 180 * t) / SR) * np.exp(-((t - 0.28) / 0.16) ** 2) * (1 + 0.5 * np.sin(2 * np.pi * 47 * t))
    return normer(normer(air) + 0.16 * filtre(patin, 500, 4000))


def minigun_chauffe():
    """1,4 s : moteur électrique qui grimpe, six canons qui tournent de plus en plus vite."""
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(13)
    v = 1 - np.exp(-t / 0.42)
    ph = 2 * np.pi * np.cumsum(70 + 640 * v) / SR
    moteur_ = sum(np.sin(k * ph) / k ** 1.15 for k in range(1, 7)) * (0.35 + 0.65 * v)
    tours = np.cumsum(6 + 62 * v) / SR
    clic = np.maximum(0, 1 - (tours % 1) * 7) * filtre(r.normal(0, 1, n), 900, 6500, 2)
    souffle = filtre(r.normal(0, 1, n), 300, 3000, 2) * v * 0.35
    y = 0.7 * normer(moteur_) + 0.8 * normer(clic) + 0.4 * normer(souffle)
    return normer(filtre(np.tanh(1.3 * y), 90, 8000) * np.clip(t / 0.03, 0, 1) * np.clip((1.4 - t) / 0.12, 0, 1))


def clac(r, d, f, tau, metal):
    n = int(d * SR)
    t = np.arange(n) / SR
    b = filtre(r.normal(0, 1, n), f * 0.5, f * 3, 2) * enveloppe(t, 0.0008, tau)
    return normer(b) + metal * sum(np.sin(2 * np.pi * f * k * t + k) * np.exp(-t / (tau * 2.2 / k)) for k in (1, 2.37, 3.91))


def recharge():
    """Chargeur sorti, chargeur mis, culasse."""
    n = int(1.7 * SR)
    r = np.random.default_rng(17)
    x = np.zeros(n)
    for q, f, tau, g, me in ((0.08, 1500, 0.012, 0.6, 0.25), (0.20, 700, 0.03, 0.35, 0.1), (0.92, 1100, 0.02, 0.9, 0.3), (0.98, 480, 0.03, 0.7, 0.1), (1.34, 1900, 0.014, 0.8, 0.4), (1.46, 1300, 0.018, 1.0, 0.4)):
        c = clac(r, 0.18, f, tau, me)
        i = int(q * SR)
        x[i:i + len(c)] += g * c
    return normer(filtre(x, 180, 9000), 0.8)


def tole(k):
    r = np.random.default_rng(30 + k)
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    f = (620, 840, 1130)[k]
    corps = sum(a * np.sin(2 * np.pi * f * q * t + q) * np.exp(-t / d) for q, a, d in ((1, 0.6, 0.09), (1.83, 0.5, 0.06), (2.71, 0.45, 0.045), (4.17, 0.3, 0.03)))
    coup = filtre(r.normal(0, 1, n), 700, 9000, 2) * enveloppe(t, 0.0005, 0.007)
    return normer(normer(coup) + 0.65 * corps, 0.85)


def wav(f, x):
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def ecrire(f, x):
    """Vorbis mono ; sans soundfile, par ffmpeg (mêmes sons d'une fois sur l'autre : pas de date dans le fichier)."""
    try:
        import soundfile
        soundfile.write(f, x.astype(np.float32), SR, format="OGG", subtype="VORBIS")
    except ImportError:
        with tempfile.TemporaryDirectory() as d:
            w = Path(d) / "s.wav"
            wav(w, x)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(w), "-c:a", "libvorbis", "-q:a", "4", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(f)], check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ecoute")
    a = p.parse_args()
    L = {"moteur": [moteur()], "moteur_loin": [moteur(True)], "freins": [freins()], "minigun_chauffe": [minigun_chauffe()], "recharge": [recharge()], "tole": [tole(k) for k in range(3)]}
    d = ASSETS / "sounds"
    d.mkdir(parents=True, exist_ok=True)
    s = {}
    for nom, l in L.items():
        noms = []
        for i, x in enumerate(l):
            f = nom + (str(i + 1) if len(l) > 1 else "")
            noms.append(f)
            ecrire(d / f"{f}.ogg", x)
            if a.ecoute:
                Path(a.ecoute).mkdir(parents=True, exist_ok=True)
                wav(Path(a.ecoute) / f"{f}.wav", x)
            print(f, round(len(x) / SR, 2), "s", (d / f"{f}.ogg").stat().st_size, "octets")
        s[nom] = {"sounds": [{"name": f"heraliz_evenements:{q}", **({"attenuation_distance": 24} if nom not in ("moteur", "moteur_loin") else {})} for q in noms]}
    (ASSETS / "sounds.json").write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
