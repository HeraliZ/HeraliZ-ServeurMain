"""Lumière, ciel et brume de la carte : le jeu d'aujourd'hui et la proposition du 24/12, avec les MÊMES formules que le code Java.

Repris du code : module monde, `CielHeraliz` (carte de lumière), `Lumiere` (proposition), `Ciel` et `ciel_degrade.vsh/.fsh` (ciel),
`Brouillard` (brume), plus Minecraft 1.20.1 (heure, pluie, couleur du ciel et de la brume) et les zones dangereuses de Décors.
Un contrôle compare ces valeurs à celles du Java et du vrai programme de dessin (controle_java.sh)."""
import colorsys
import json
import math
import sys
from pathlib import Path

import numpy as np

ANCIENS = Path(__file__).resolve().parents[3] / "visuel_23dec/outils"
sys.path.insert(0, str(ANCIENS))
from rendu import scene as S  # noqa: E402
from rendu.scene import BIOMES, _lire, lisse, mix  # noqa: E402

LUM = np.array((0.2126, 0.7152, 0.0722))

# =========================================================================================== RÉGLAGES (mêmes noms qu'en Java)
# --- Lumiere.java : couleur de la lumière (rouge, vert, bleu) selon la hauteur du soleil (0 : à l'horizon, 1 : au zénith)
HAUTEURS = np.array((0.00, 0.12, 0.28, 0.50, 0.75, 1.00))
PLEIN_SOLEIL = np.array(((1.00, 0.76, 0.54), (1.00, 0.825, 0.62), (1.00, 0.895, 0.74), (1.00, 0.95, 0.84), (1.00, 0.98, 0.90), (1.00, 0.985, 0.915)))
OMBRE = np.array(((0.90, 0.86, 1.08), (0.92, 0.90, 1.10), (0.92, 0.945, 1.12), (0.93, 0.975, 1.13), (0.94, 0.99, 1.13), (0.95, 0.99, 1.12)))
COUVERT = np.array((0.97, 1.00, 1.045))                                  # ciel couvert ou pluie : pas de soleil, lumière douce
SOLEIL_DEBUT, SOLEIL_FIN = 11.0, 15.0                                    # niveaux de lumière du ciel : ombre franche -> plein soleil
OMBRE_PLUS = 1.05                                                        # l'ombre, de jour, un peu plus claire qu'aujourd'hui
LAMPE_PRES, LAMPE_LOIN = np.array((1.00, 0.93, 0.70)), np.array((1.00, 0.79, 0.48))
LAMPE_MAX = 0.955                                                        # tout près d'une lampe : assez de place pour la couleur
LAMPE_PLUS = 1.06                                                        # un peu plus de portée, pour ne rien perdre en clarté

# --- Ciel.java : couleurs du ciel (haut, milieu, bas) selon la hauteur du soleil
C_HAUTEURS = np.array((-0.10, 0.03, 0.14, 0.30, 0.55, 1.00))
C_HAUT = np.array(((38, 50, 98), (52, 72, 134), (62, 98, 170), (58, 108, 196), (52, 110, 208), (50, 110, 212))) / 255.0
C_MILIEU = np.array(((88, 84, 128), (128, 122, 168), (140, 160, 206), (130, 172, 226), (118, 170, 234), (116, 170, 236))) / 255.0
C_BAS = np.array(((150, 120, 140), (206, 168, 164), (222, 198, 184), (222, 216, 210), (216, 224, 228), (214, 224, 230))) / 255.0
C_BAS_SOLEIL = np.array(((236, 118, 66), (255, 160, 84), (255, 194, 122), (246, 220, 182), (228, 226, 216), (218, 225, 228))) / 255.0
BRUME_HAUT, BRUME_FORME, BRUME_ETALON = 0.225, 1.9, 78.0                 # épaisseur de la brume claire au-dessus de l'horizon
RAS_BAS, RAS_HAUT = 0.015, 0.17                                          # sous cette hauteur, exactement la couleur de la brume
HALO_LARGE, HALO_PRES = 5.0, 40.0                                        # largeur des deux halos du soleil (grand = serré)
GRIS_HAUT, GRIS_BAS = np.array((104, 130, 168)) / 255.0, np.array((190, 202, 210)) / 255.0        # ciel couvert
PLUIE_FORCE = np.array((0.70, 0.735, 0.775))                              # sous la pluie, tout le ciel est multiplié par cette couleur


def par_hauteur(h, xs, t):
    return np.array([np.interp(h, xs, t[:, k]) for k in range(3)])


def g_oeil(c, gamma):
    """Réglage « luminosité » de Minecraft."""
    c = np.clip(c, 0, 1)
    return c + (1 - (1 - c) ** 4 - c) * gamma


def avant_oeil(f, gamma):
    """Inverse de g_oeil : la valeur à donner pour voir f à l'écran."""
    f = np.clip(f, 0, 1)
    if gamma <= 0:
        return f
    c = np.where(f < 0.999, f / (1 + 3 * gamma * (1 - f)), f)
    for _ in range(5):
        d = 1 + gamma * (4 * (1 - c) ** 3 - 1)
        c = np.clip(c - (g_oeil(c, gamma) - f) / np.maximum(d, 0.05), 0, 1)
    return c


class Zones:
    """Zones dangereuses de la carte (data/heraliz_zones.json) : brume jaune (radiation), blanche (froid)."""

    def __init__(self, fichier):
        self.z = json.loads(Path(fichier).read_text(encoding="utf8"))["zones"] if fichier and Path(fichier).exists() else []

    def niveau(self, x, z):
        out = {"gaz": 0.0, "radiation": 0.0, "froid": 0.0}
        for q in self.z:
            p = np.array(q["points"], float)
            a, b = p, np.roll(p, 1, 0)
            dedans = False
            for (xi, zi), (xj, zj) in zip(a, b):
                if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi:
                    dedans = not dedans
            d = b - a
            t = np.clip(((x - a[:, 0]) * d[:, 0] + (z - a[:, 1]) * d[:, 1]) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1)
            m = float(np.sqrt(((a + t[:, None] * d - (x, z)) ** 2).sum(1)).min())
            bord, k = q.get("bord", 24.0), q.get("intensite", 1.0)
            v = min(1.0, 0.5 + m / bord * 0.5) * k if dedans else (1 - m / bord) * 0.5 * k if m < bord else 0.0
            out[q["genre"]] = max(out[q["genre"]], v)
        return out


class Etat:
    """Un moment et un temps qu'il fait. neuf : proposition du 24/12, sinon le jeu d'aujourd'hui. nuit_claire : version à part de
    la nuit bleutée (étude b15), jamais mise sans accord."""

    def __init__(self, tick=6000, nuages=0.0, pluie=0.0, lune=1.0, brume=0.0, neuf=True, gamma=0.5, zone=None, nuit_claire=False,
                 lumiere_neuve=None, ciel_neuf=None, voile=0.0):
        self.neuf, self.gamma, self.nuit_claire = neuf, gamma, nuit_claire
        self.lumiere_neuve = neuf if lumiere_neuve is None else lumiere_neuve
        self.ciel_neuf = neuf if ciel_neuf is None else ciel_neuf
        d = (tick / 24000.0 - 0.25) % 1.0
        self.jour = (d * 2.0 + 0.5 - math.cos(d * math.pi) / 2.0) / 3.0
        self.soleil = math.cos(self.jour * 2 * math.pi)
        self.pluie, self.nuages, self.lune, self.brume = pluie, max(nuages, min(1.0, pluie * 1.3)), lune, brume * (1 - pluie)
        self.nuit = float(lisse(0, 1, (0.12 - self.soleil) / 0.42))
        self.clair = max(0.0, min(1.0, self.soleil * 2.0 + 0.5))
        self.sombre_ciel = max(0.0, min(1.0, self.soleil * 2.0 + 0.2)) * (1 - pluie * 5 / 16) * 0.8 + 0.2     # getSkyDarken
        self.zone = zone or {"gaz": 0.0, "radiation": 0.0, "froid": 0.0}
        a = self.jour * 2 * math.pi
        self.dir_soleil = np.array((-math.sin(a), math.cos(a), 0.0))      # le soleil se lève à l'est (+x) : sin(a) < 0 le matin
        self.voile = voile

    # ---------------------------------------------------------------------------------------------- carte de lumière
    def lumiere(self, scintille=1.5):
        """16 x 16 (ciel, blocs), telle que le jeu l'envoie à la carte graphique."""
        f, out = self.sombre_ciel, np.zeros((16, 16, 3))
        n = float(lisse(0, 1, (0.62 - f) / 0.38))
        clair = 1 - self.nuages
        if self.nuit_claire:
            att_n = mix(0.80, 1.05, self.lune) * mix(0.85, 1.0, clair)
        else:
            att_n = mix(0.08, 0.50, self.lune) * mix(0.6, 1.0, clair)
        att = mix(mix(0.96, 0.88, self.nuages), att_n, n)
        br = np.array([(i / 15) / (4 - 3 * i / 15) for i in range(16)])
        t_soleil, t_ombre = self.teintes_du_jour()
        for i in range(16):
            for j in range(16):
                b, k = br[j] * scintille, br[i] * (f * 0.95 + 0.05) * att
                bloc = np.array([b, b * ((b * 0.6 + 0.4) * 0.6 + 0.4), b * (b * b * 0.6 + 0.4)])
                sr = (f + (1 - f) * 0.35) * k * (1 - 0.12 * n)
                ciel = np.array([sr, sr * (1 + 0.18 * n * self.nuit_claire), k * (1 + 0.08 * n)])
                c = bloc + ciel
                c = c + (0.75 - c) * 0.04 * (1 - 0.8 * n)
                if self.lumiere_neuve:
                    c = self.teinter(c, bloc, ciel, i, j, n, t_soleil, t_ombre)
                c = g_oeil(c, self.gamma)
                out[i, j] = np.clip(c + (0.75 - c) * 0.04, 0, 1)
        return out

    def teintes_du_jour(self):
        s = max(0.0, self.soleil)
        k = self.nuages
        return mix(par_hauteur(s, HAUTEURS, PLEIN_SOLEIL), COUVERT, k), mix(par_hauteur(s, HAUTEURS, OMBRE), COUVERT, k)

    def teinter(self, c, bloc, ciel, i, j, n, t_soleil, t_ombre):
        """Lumiere.teinter : donne sa couleur à la lumière sans jamais en enlever (même clarté à l'écran, ou un peu plus)."""
        g = self.gamma
        vu = g_oeil(c, g)                                                # ce que le joueur voit aujourd'hui
        l0 = float(vu @ LUM)
        if l0 <= 1e-4:
            return c
        lb, lc = float(bloc @ LUM), float(ciel @ LUM)
        pb = lb / max(lb + lc, 1e-4)
        pb = pb * pb * (3 - 2 * pb)                                      # part des lampes dans cette case
        w = float(lisse(SOLEIL_DEBUT, SOLEIL_FIN, i))
        jour = mix(t_ombre, t_soleil, w)
        plus = 1 + (OMBRE_PLUS - 1) * (1 - w) * float(lisse(2, 6, i)) * (1 - n)
        teinte = mix(jour / float(jour @ LUM), vu / l0, n)              # la nuit : exactement la lumière d'aujourd'hui
        cible = l0 * mix(plus, 1.0, pb)
        if pb > 0:
            lampe = mix(LAMPE_LOIN, LAMPE_PRES, float(lisse(6, 14, j)))
            teinte = mix(teinte, lampe / float(lampe @ LUM), pb)
            cible = mix(cible, min(l0 * LAMPE_PLUS, max(LAMPE_MAX, 0.0)), pb * n)
        v = teinte * cible
        if v.max() > 1:                                                  # trop fort : on va vers le blanc juste ce qu'il faut
            v = np.minimum(v, 1.0)
            l1 = float(v @ LUM)
            if cible > l1:
                v = v + (cible - l1) * (1 - v) / max(1 - l1, 1e-4)
        return avant_oeil(v, g)

    # ---------------------------------------------------------------------------------------------- couleurs du ciel
    def teinte(self, c):
        """Ambiance.teinte (aujourd'hui)."""
        c = np.array(c, float)
        l = float(c @ LUM)
        sat = mix(mix(0.86, 0.45, self.nuages), 0.55, self.nuit)
        lum = mix(mix(0.97, 0.84, self.nuages), mix(0.42, 0.62, 1 - self.nuages) * mix(0.75, 1.0, self.lune), self.nuit)
        c = (l + (c - l) * sat) * lum
        return np.maximum(c, self.nuit * np.array([0.032, 0.050, 0.100])) if self.nuit_claire else c

    def ciel_brut(self, biome):
        """ClientLevel.getSkyColor : biome, heure, pluie."""
        f = max(-1.0, min(1.0, BIOMES.get(biome.split(":")[-1], (0.8, 0.4))[0] / 3.0))
        c = np.array(colorsys.hsv_to_rgb(0.62222224 - f * 0.05, 0.5 + f * 0.1, 1.0)) * self.clair
        gris = float(c @ (0.30, 0.59, 0.11)) * 0.6
        return mix(c, gris, 0.75 * self.pluie)

    def leve(self):
        if abs(self.soleil) > 0.4:
            return None
        f = self.soleil / 0.4 * 0.5 + 0.5
        return f * 0.3 + 0.7, f * f * 0.7 + 0.2, 0.2, (1.0 - (1.0 - math.sin(f * math.pi)) * 0.99) ** 2

    def brume_brute(self, biome, vue, regard):
        """FogRenderer.setupColor (sans autre mod). regard : direction de la caméra."""
        c = np.array([0xC0, 0xD8, 0xFF]) / 255.0 * (np.array([0.94, 0.94, 0.91]) * self.clair + (0.06, 0.06, 0.09))
        lv = self.leve()
        if lv is not None:
            k = max(0.0, float(regard[0]) * (-1.0 if math.sin(self.jour * 2 * math.pi) > 0 else 1.0)) * lv[3]
            c = mix(c, np.array(lv[:3]), k)
        c = mix(c, self.ciel_brut(biome), 1.0 - (0.25 + 0.75 * vue / 32.0) ** 0.25)
        return c * (1 - self.pluie * np.array((0.5, 0.5, 0.4)))

    # --- proposition
    def palette(self, biome):
        """(haut, milieu, bas, bas côté soleil) : Ciel.palette."""
        s = self.soleil
        haut, milieu, bas, bas_s = (par_hauteur(s, C_HAUTEURS, t) for t in (C_HAUT, C_MILIEU, C_BAS, C_BAS_SOLEIL))
        # le biome garde sa nuance (désert plus turquoise, neige plus lavande)
        r = np.clip(self.ciel_brut(biome) / np.maximum(self.ciel_brut("plains"), 1e-3), 0.85, 1.15) if self.clair > 0.01 else np.ones(3)
        haut, milieu = haut * r, milieu * r
        k, cl = self.nuages, 0.25 + 0.75 * self.clair
        haut, milieu = mix(haut, GRIS_HAUT * cl, 0.80 * k), mix(milieu, mix(GRIS_HAUT, GRIS_BAS, 0.55) * cl, 0.80 * k)
        bas, bas_s = mix(bas, GRIS_BAS * cl, 0.75 * k), mix(bas_s, GRIS_BAS * cl, 0.85 * k)
        p = mix(np.ones(3), PLUIE_FORCE, self.pluie)
        return haut * p, milieu * p, bas * p, bas_s * p

    def bas_vers(self, bas, bas_s, x, z):
        """Couleur du bas du ciel dans la direction (x, z)."""
        sx = self.dir_soleil[0]
        n = np.hypot(x, z)
        a = np.where(n > 1e-6, x * np.sign(sx) / np.maximum(n, 1e-6), 0.0)
        k = lisse(-0.35, 1.0, a) ** 1.5
        return bas + (bas_s - bas) * np.asarray(k)[..., None]

    def brume_couleur(self, biome, vue, regard):
        """Couleur finale de la brume (terrain et bas du ciel) ; (couleur, écart dû aux zones)."""
        z = self.zone
        local = max(z["gaz"], z["radiation"], z["froid"])
        base = self.brume_brute(biome, vue, regard)
        externe = local > 0.01                                          # zone de Décors : la teinte d'ambiance ne s'applique pas
        auj = base if externe else self.teinte(base)
        c = auj
        if self.ciel_neuf:
            _, _, bas, bas_s = self.palette(biome)
            c = mix(self.bas_vers(bas, bas_s, np.float64(regard[0]), np.float64(regard[2])), auj, self.nuit)
        voulu = c
        if local > 0.01:
            t = (0.38, 0.48, 0.20) if z["gaz"] >= max(z["radiation"], z["froid"]) else (0.55, 0.56, 0.25) if z["radiation"] >= z["froid"] else (0.82, 0.88, 0.95)
            c = mix(c, np.array(t), min(0.85, local))
        if self.brume > 0.01 and not externe:
            c = mix(c, np.array((0.92, 0.94, 0.97)) * mix(0.78, 0.16, self.nuit), self.brume * 0.75)
        return c, float(np.clip((np.abs(c - voulu).max() - 0.06) / 0.20, 0, 1)) * (1 - self.brume)

    def brume_distances(self, vue):
        far, z = vue * 16.0, self.zone
        local = max(z["gaz"], z["radiation"] * 0.7, z["froid"] * 0.8)
        if local > 0.01:
            fl = 24 + (1 - local) * 120
            return min(far, far * 0.5 * (1 - local)), min(far, fl + (far - fl) * (1 - local))
        d, f = mix(far * mix(0.62, 0.36, self.nuages), far * 0.10, self.nuit), mix(far, far * 0.88, self.nuit)
        d, f = mix(d, 12.0, self.pluie), mix(f, min(f, 140.0), self.pluie)
        return mix(d, 0.0, self.brume), mix(f, min(f, 72.0), self.brume)

    def brume_ciel(self, vue):
        """Fin de la brume pour le ciel (FOG_SKY)."""
        return mix(vue * 16.0, 22.0, max(self.brume, self.pluie * 0.7))


# ================================================================================================ ciel
def ciel_ancien(D, e, biome, vue, fog, pile):
    """Ciel.java d'aujourd'hui : un disque d'une seule couleur fondu dans la brume, lueur du lever, soleil."""
    y = D[..., 1]
    r = np.where(y > 1e-4, 16.0 * np.hypot(D[..., 0], D[..., 2]) / np.maximum(y, 1e-4), 1e9)
    c = mix(e.teinte(e.ciel_brut(biome)), fog, lisse(0.0, e.brume_ciel(vue), np.where(r < 512, 16 + 496 * r / 512, 1e9))[..., None])
    lv = e.leve()
    if lv is not None:
        x = D[..., 0] * (-1.0 if math.sin(e.jour * 2 * math.pi) >= 0 else 1.0)
        k = np.where(x <= 0, 1.0, np.clip(np.tan(np.minimum(np.arctan2(np.hypot(y, D[..., 2]), x), 1.5)) / 1.2, 0, 1))
        c = mix(c, np.array(lv[:3]), (lv[3] * (1 - 0.55 * e.nuages) * (1 - k))[..., None])
    return np.clip(c + soleil_image(D, e, pile, 34.0, (1.0, 1.0, 1.0)) * (1 - 0.9 * e.nuages) * (1 - e.pluie), 0, 1)


def soleil_image(D, e, pile, taille, couleur):
    """Image du soleil ajoutée au ciel (carré à 100 de la caméra)."""
    a = e.jour * 2 * math.pi
    y = D[..., 1]
    ys, xs = y * math.cos(a) - D[..., 0] * math.sin(a), y * math.sin(a) + D[..., 0] * math.cos(a)
    t = pile.texture("heralisz_utils:environment/soleil")[0].astype(float) / 255
    u, v = (np.where(ys > 1e-3, q / np.maximum(ys, 1e-3) * 100 / taille, 9) * 0.5 + 0.5 for q in (xs, D[..., 2]))
    ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    p = _lire(t, np.where(ok, u, 0) * t.shape[1], np.where(ok, v, 0) * t.shape[0])
    return p[..., :3] * p[..., 3:4] * ok[..., None] * np.array(couleur)


def ciel_neuf(D, e, biome, vue, fog, ecart, pile, tex_nuages=None, temps=0.0):
    """D : directions ; ecart : 1 quand une zone (radiation, gaz...) a changé la couleur de la brume."""
    return _ciel_neuf(D, e, biome, vue, fog, ecart, tex_nuages, temps)


def brume_epaisseur(e, vue):
    """Plus la brume du terrain est proche, plus elle monte haut dans le ciel (sinon les arbres noyés s'y découpent en blanc)."""
    d, f = e.brume_distances(vue)
    return BRUME_HAUT * max(1.0, BRUME_ETALON * vue / 6.0 / max(0.5 * (d + f), 8.0)) ** 1.2


def _ciel_neuf(D, e, biome, vue, fog, ecart, tex_nuages, temps):
    """ciel_degrade.vsh/.fsh : dégradé, brume de l'horizon, lueur du soleil, nuages doux ; puis le soleil."""
    haut, milieu, bas, bas_s = e.palette(biome)
    anc = e.teinte(e.ciel_brut(biome))
    k = max(e.nuit, ecart)                                              # nuit, zones colorées : le ciel d'aujourd'hui
    haut, milieu = mix(haut, anc, k), mix(milieu, anc, k)
    bas, bas_s = mix(bas, fog, k), mix(bas_s, fog, k)
    h = np.clip(D[..., 1], 0, 1)
    r = 16.0 + 15.5 * np.hypot(D[..., 0], D[..., 2]) / np.maximum(h, 1e-3)
    v_anc = lisse(0.0, e.brume_ciel(vue), r)
    ep = brume_epaisseur(e, vue)
    v = 1 / (1 + (h / ep) ** BRUME_FORME)
    v = mix(v, v_anc, k)
    v = np.maximum(v, e.brume * v_anc)
    c = haut + (milieu - haut) * (1 - lisse(0.12, 0.85, h))[..., None]
    b = e.bas_vers(bas, bas_s, D[..., 0], D[..., 2])
    c = c + (b - c) * v[..., None]
    # halos du soleil
    mu = np.clip(D @ e.dir_soleil, 0, 1)
    f = halo_force(e) * (1 - ecart)
    c = c + (halo_couleur(e) - c * 0.55) * np.clip(f * (0.30 * mu ** HALO_LARGE + 0.42 * mu ** HALO_PRES), 0, 1)[..., None]
    # nuages
    if tex_nuages is not None:
        c = nuages(D, c, e, tex_nuages, temps, ecart, ep)
    c = fog + (c - fog) * lisse(RAS_BAS, RAS_HAUT, h)[..., None]
    return c


def halo_force(e):
    return (1 - e.nuit) * (1 - 0.85 * e.nuages) * (1 - e.pluie)


def halo_couleur(e):
    return par_hauteur(max(0.0, e.soleil), np.array((0.0, 0.2, 0.5, 1.0)), np.array(((1.0, 0.60, 0.28), (1.0, 0.76, 0.46), (1.0, 0.92, 0.76), (1.0, 0.97, 0.90))))


def soleil_neuf(D, e, pile, taille=34.0):
    c = par_hauteur(max(0.0, e.soleil), np.array((0.0, 0.2, 0.5, 1.0)), np.array(((1.0, 0.62, 0.30), (1.0, 0.82, 0.56), (1.0, 0.96, 0.86), (1.0, 1.0, 1.0))))
    return soleil_image(D, e, pile, taille, c) * (1 - 0.9 * e.nuages) * (1 - e.pluie)


# --- nuages du ciel (dessinés avec le dégradé, une seule lecture d'image)
N_PLAN, N_ECHELLE, N_VENT = 0.16, 0.20, 0.00045                          # courbure, taille, vitesse (tours d'image par seconde)
N_COUVERT = (0.70, 0.06)                                                  # seuil par ciel dégagé, par ciel couvert


def nuages(D, c, e, tex, temps, ecart, ep=BRUME_HAUT):
    h = np.clip(D[..., 1], 0, 1)
    q = N_ECHELLE / (h + N_PLAN)
    u, v = D[..., 0] * q + temps * N_VENT + 0.13, D[..., 2] * q + temps * N_VENT * 0.25 + 0.41
    n = tex.shape[0]
    t = np.pad(tex, ((1, 1), (1, 1), (0, 0)), mode="wrap")
    p = _lire(t, (u % 1.0) * n + 1, (v % 1.0) * n + 1)
    seuil = mix(*N_COUVERT, e.nuages)
    a = lisse(seuil, seuil + 0.22, p[..., 0])
    a = a * lisse(0.13 * ep, 0.9 * ep, h) * mix(0.86, 0.94, e.nuages) * (1 - ecart) * (1 - e.brume) * (1 - e.nuit)
    clair, ombre = nuages_couleurs(e)
    col = ombre + (clair - ombre) * p[..., 1:2]
    return c + (col - c) * a[..., None]


def nuages_couleurs(e):
    s = e.soleil
    xs = np.array((-0.10, 0.03, 0.14, 0.30, 0.55, 1.00))
    cl = par_hauteur(s, xs, np.array(((190, 104, 92), (255, 168, 118), (255, 206, 160), (255, 236, 212), (255, 250, 242), (255, 252, 247))) / 255.0)
    om = par_hauteur(s, xs, np.array(((70, 62, 98), (136, 110, 142), (168, 150, 176), (178, 186, 208), (184, 200, 222), (188, 204, 226))) / 255.0)
    k = e.nuages
    f = 0.25 + 0.75 * e.clair
    p = mix(np.ones(3), PLUIE_FORCE, e.pluie)
    cl, om = mix(cl, np.array((214, 220, 226)) / 255.0 * f, 0.85 * k) * p, mix(om, np.array((136, 150, 172)) / 255.0 * f, 0.85 * k) * p
    anc = e.teinte(e.ciel_brut("plains"))
    return mix(cl, anc * 1.6, e.nuit), mix(om, anc * 0.9, e.nuit)


# ================================================================================================ image
def image(sc, cam, lacet, tangage, e, L=1600, H=900, champ=70.0, vue=6, doux=False, tex_nuages=None, temps=0.0, rendre=None):
    """Image (H, L, 3) 0..1, comme rendu.scene.image mais avec cet état du ciel."""
    from rendu import moteur as M
    a, b = math.radians(lacet), math.radians(tangage)
    av = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)])
    dr = np.array([-math.cos(a), 0.0, -math.sin(a)])
    ht = np.cross(dr, av)
    ty = math.tan(math.radians(champ) / 2)
    tx = ty * L / H
    fog, ecart = e.brume_couleur(sc.biome, vue, av)
    debut, fin = e.brume_distances(vue)
    img, prof, masque = np.zeros((H, L, 4)), np.full((H, L), 1e9), np.zeros((H, L), np.uint8)
    qtex, qbloc, t = np.full((H, L), -1, np.int32), np.zeros((H, L), np.int32), sc.teintes()
    (rendre or M.rendre)(L, H, np.array(cam, float), av, dr, ht, tx, ty, sc.b, np.array(sc.org, float), sc.ciel, sc.blocs, e.lumiere(),
                         sc.s_nv, sc.s_v0, sc.s_wt, sc.s_full, sc.s_op, sc.s_ao, sc.s_eau, sc.s_off, sc.s_lum, sc.s_verre, sc.v_w, sc.v_q0, sc.v_qn, *sc.q,
                         sc.td, sc.toff, sc.tw, sc.th, sc.tnl, t, sc.tex_eau, 1.0, t[5], 8 / 9, doux, debut, fin, fog, (vue + 1.5) * 16.0,
                         img, prof, masque, qtex, qbloc)
    sc.vus = (qtex, qbloc)
    sc.prof = prof
    jj, ii = np.mgrid[0:H, 0:L]
    D = av + ((2 * (ii + 0.5) / L - 1) * tx)[..., None] * dr + ((1 - 2 * (jj + 0.5) / H) * ty)[..., None] * ht
    D /= np.linalg.norm(D, axis=-1, keepdims=True)
    if e.ciel_neuf:
        c = np.clip(ciel_neuf(D, e, sc.biome, vue, fog, ecart, sc.pile, tex_nuages, temps) + soleil_neuf(D, e, sc.pile), 0, 1)
    else:
        c = ciel_ancien(D, e, sc.biome, vue, fog, sc.pile)
    return np.clip(img[..., :3] + img[..., 3:4] * c, 0, 1)


def mesures(im):
    """(clarté moyenne, saturation moyenne HSV) d'une image 0..1."""
    mx, mn = im.max(-1), im.min(-1)
    return float((im @ LUM).mean()), float(np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0).mean())


S  # réexporté
