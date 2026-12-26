"""Lumière, ciel et brume de la carte : le jeu d'aujourd'hui et la proposition du 24/12, avec les MÊMES formules que le code Java.

Repris du code : module monde, `CielHeraliz` (carte de lumière), `Lumiere` (proposition), `Ciel` et `ciel_degrade.vsh/.fsh` (ciel),
`Brouillard` (brume), plus Minecraft 1.20.1 (heure, pluie, couleur du ciel et de la brume) et les zones dangereuses de Décors.
Un contrôle compare ces valeurs à celles du Java et du vrai programme de dessin (controle_java.sh)."""
import colorsys
import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np

ANCIENS = Path(__file__).resolve().parents[3] / "visuel_23dec/outils"
sys.path.insert(0, str(ANCIENS))
from rendu import scene as S  # noqa: E402
from rendu.scene import BIOMES, _lire, lisse, mix  # noqa: E402

LUM = np.array((0.2126, 0.7152, 0.0722))

# =========================================================================================== RÉGLAGES : lus dans le code Java
_AMB = "modules/monde/src/client/java/fr/heralisz/utils/ambiance"
JAVA = Path(os.environ.get("HZ_JAVA") or Path(__file__).resolve().parents[4] / _AMB)       # HZ_JAVA : essai d'un correctif pas encore posé


def reglages(fichier):
    """Constantes « static final » d'une classe Java (nombres et tableaux) : les images utilisent toujours les valeurs du jeu."""
    t = re.sub(r"/\*.*?\*/|//[^\n]*", "", (JAVA / fichier).read_text(encoding="utf8"), flags=re.S)
    out = {}
    for m in re.finditer(r"static final (?:float|double|boolean|int)(?:\[\])* ([^;]+);", t):
        for nom, v in re.findall(r"(\w+)\s*=\s*(\{.*?\}(?=\s*(?:,\s*[A-Z_]+\s*=|$))|[^,;{]+)", m.group(1), flags=re.S):
            v = re.sub(r"(?<=[0-9.])f\b", "", v).replace("{", "[").replace("}", "]").replace("true", "True").replace("false", "False").strip()
            try:
                out[nom] = np.array(eval(v, {"__builtins__": {}})) if v.startswith("[") else eval(v, {"__builtins__": {}})
            except (SyntaxError, NameError, TypeError):
                pass
    return out


L, P = reglages("Lumiere.java"), reglages("PaletteCiel.java")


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
                 lumiere_neuve=None, ciel_neuf=None, froid=0.0):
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
        self.froid = froid                                                # 1 dans un biome froid
        self.soir_permis = "S_LUEUR" in P                                 # lever et coucher aux couleurs franches (26/12)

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
        self.dore = 1 + (L["DORE_PLUS"] - 1) * (1 - float(lisse(0.25, 0.60, s))) * (1 - k)
        soleil = mix(par_hauteur(s, L["HAUTEURS"], L["PLEIN_SOLEIL"]), L.get("SOLEIL_FROID", np.ones(3)), L.get("FROID_PART", 0.0) * self.froid)
        return mix(soleil, L["COUVERT"], k), mix(par_hauteur(s, L["HAUTEURS"], L["OMBRE"]), L["COUVERT"], k)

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
        w = float(lisse(L["SOLEIL_DEBUT"], L["SOLEIL_FIN"], i))
        jour = mix(t_ombre, t_soleil, w)
        plus = 1 + ((L["OMBRE_PLUS"] - 1) * (1 - w) * float(lisse(2, 6, i)) + (self.dore - 1) * w) * (1 - n)
        teinte = mix(jour / float(jour @ LUM), vu / l0, n)              # la nuit : exactement la lumière d'aujourd'hui
        plus = min(plus, max(1.0, 1 / (float(teinte.max()) * l0)))      # pas au point de blanchir la couleur
        cible = l0 * mix(plus, 1.0, pb)
        if pb > 0:
            lampe = mix(L["LAMPE_LOIN"], L["LAMPE_PRES"], float(lisse(6, 14, j)))
            teinte = mix(teinte, lampe / float(lampe @ LUM), pb)
            cible = mix(cible, min(l0 * L["LAMPE_PLUS"], L["LAMPE_MAX"]), pb * max(n, 1 - float(lisse(0, L["DEDANS"], i))))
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
        s, t = self.soleil, lambda n: par_hauteur(self.soleil, P["HEURES"], P[n]) / 255.0
        haut, milieu, bas, bas_s = t("C_HAUT"), t("C_MILIEU"), t("C_BAS"), t("C_BAS_SOLEIL")
        # le biome garde sa nuance (désert plus turquoise, neige plus lavande)
        r = np.clip(self.ciel_brut(biome) / np.maximum(self.ciel_brut("plains"), 1e-3), 0.85, 1.15) if self.clair > 0.01 else np.ones(3)
        k, f = self.nuages, (0.25 + 0.75 * self.clair) / 255.0
        gh, gb = P["GRIS_HAUT"] * f, P["GRIS_BAS"] * f
        p = 1 + (P["PLUIE_FORCE"] - 1) * self.pluie
        self.clair_nuage = mix(t("C_NUAGE_CLAIR"), P["GRIS_CLAIR"] * f, 0.85 * k) * p
        self.ombre_nuage = mix(t("C_NUAGE_OMBRE"), P["GRIS_OMBRE"] * f, 0.85 * k) * p
        self.halo = par_hauteur(max(0.0, s), P["HALO_HEURES"], P["C_HALO"]) / 255.0
        self.disque = par_hauteur(max(0.0, s), P["HALO_HEURES"], P["C_DISQUE"]) / 255.0
        self.loin_nuage = self.clair_nuage
        self.soir = (1 - self.nuit) * (1 - 0.85 * k) * (1 - self.pluie) * (1 - float(lisse(P["SOIR_FIN"], P["SOIR_DEBUT"], s))) if self.soir_permis else 0.0
        if self.soir > 0:
            q = lambda n: par_hauteur(max(0.0, s), P["SOIR_HEURES"], P[n]) / 255.0
            self.halo, self.disque = mix(self.halo, q("S_LUEUR"), self.soir), mix(self.disque, q("S_DISQUE"), self.soir)
            self.rose, self.anneau = q("S_ROSE"), q("S_ANNEAU")
            self.clair_nuage, self.loin_nuage = mix(self.clair_nuage, q("S_NUAGE_PRES"), self.soir), mix(self.loin_nuage, q("S_NUAGE_LOIN"), self.soir)
            self.ombre_nuage = mix(self.ombre_nuage, q("S_NUAGE_VENTRE"), 0.9 * self.soir)
        return (mix(haut * r, gh, 0.80 * k) * p, mix(milieu * r, mix(gh, gb, 0.55), 0.80 * k) * p, mix(bas, gb, 0.75 * k) * p, mix(bas_s, gb, 0.85 * k) * p)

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
            if externe and self.ciel_neuf and self.froid:                # neige, soleil bas : un peu de rose et d'or
                c = mix(c, voulu, P.get("FROID_DORE", 0.0) * self.froid * (1 - float(lisse(0.20, 0.55, max(0.0, self.soleil)))) * (1 - self.nuit) * (1 - self.nuages))
        if self.brume > 0.01 and not externe:
            t = np.array((0.92, 0.94, 0.97)) * mix(0.78, 0.16, self.nuit)
            if self.ciel_neuf and "MATIN_SOLEIL" in P:                   # dorée face au soleil levant
                t = mix(self.bas_vers(P["MATIN_DOS"] / 255.0, P["MATIN_SOLEIL"] / 255.0, np.float64(regard[0]), np.float64(regard[2])), t, self.nuit)
            c = mix(c, t, self.brume * 0.75)
        return c, float(np.clip((np.abs(c - voulu).max() - 0.06) / 0.20, 0, 1)) * (1 - self.brume) * (1 - 0.75 * self.froid)

    def brume_distances(self, vue):
        far, z = vue * 16.0, self.zone
        local = max(z["gaz"], z["radiation"] * 0.7, z["froid"] * 0.8)
        if local > 0.01:
            fl = 24 + (1 - local) * 120
            return min(far, far * 0.5 * (1 - local)), min(far, fl + (far - fl) * (1 - local))
        clair, couvert = (0.72, 0.52) if self.ciel_neuf else (0.62, 0.36)     # 24/12 : voile de jour plus loin (on voit mieux un joueur)
        d, f = mix(far * mix(clair, couvert, self.nuages), far * 0.10, self.nuit), mix(far, far * 0.88, self.nuit)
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
    return P["BRUME_HAUT"] * max(1.0, P["BRUME_ETALON"] * vue * 16.0 / max(0.5 * (d + f), 8.0)) ** 1.2


def _ciel_neuf(D, e, biome, vue, fog, ecart, tex_nuages, temps):
    haut, milieu, bas, bas_s = e.palette(biome)
    anc = e.teinte(e.ciel_brut(biome))
    k = max(e.nuit, ecart)                                              # nuit, zones colorées : le ciel d'aujourd'hui
    haut, milieu, bas, bas_s = mix(haut, anc, k), mix(milieu, anc, k), mix(bas, fog, k), mix(bas_s, fog, k)
    h = np.clip(D[..., 1], 0, 1)
    ep = brume_epaisseur(e, vue)
    v_anc = lisse(0.0, e.brume_ciel(vue), 16.0 + 15.5 * np.hypot(D[..., 0], D[..., 2]) / np.maximum(h, 1e-3))
    v = np.maximum(mix(1 / (1 + (h / ep) ** P["BRUME_FORME"]), v_anc, k), e.brume * v_anc)
    c = milieu + (haut - milieu) * lisse(0.12, 0.85, h)[..., None]
    soir, vers = e.soir * (1 - ecart), D[..., 0] * np.sign(e.dir_soleil[0]) / np.maximum(np.hypot(D[..., 0], D[..., 2]), 1e-4)
    cote = lisse(-0.35, 1.0, vers) ** 1.5
    if soir > 0:                                                        # voile rose au-dessus de l'or, anneau rose dos au soleil
        c = c + (e.rose - c) * (soir * 0.85 * cote * (1 - lisse(0.16, 0.62, h)))[..., None]
        c = c + (e.anneau - c) * (soir * 0.60 * lisse(0.1, 1.0, -vers) * (1 - lisse(0.14, 0.46, h)))[..., None]
    c = c + (e.bas_vers(bas, bas_s, D[..., 0], D[..., 2]) - c) * v[..., None]
    mu = np.clip(D @ e.dir_soleil, 0, 1)                                # lueur du soleil : une large, une serrée
    f = (1 - e.nuit) * (1 - 0.85 * e.nuages) * (1 - e.pluie) * (1 - ecart)
    c = c + (e.halo - (0.55 + 0.45 * soir) * c) * np.clip(f * (0.30 * mu ** 5 + 0.42 * mu ** 40), 0, 1)[..., None]
    ras = lisse(0.015, 0.17, h)
    c = fog + (c - fog) * ras[..., None]
    if tex_nuages is not None:                                          # une seule lecture d'image par point de l'écran
        q, t = 0.20 / (h + 0.16), temps * P["NUAGES_VENT"]
        n = tex_nuages.shape[0]
        p = _lire(np.pad(tex_nuages, ((1, 1), (1, 1), (0, 0)), mode="wrap"), ((D[..., 0] * q + t + 0.13) % 1.0) * n + 1, ((D[..., 2] * q + t * 0.25 + 0.41) % 1.0) * n + 1)
        s = mix(P["NUAGES_CLAIR"], P["NUAGES_COUVERT"], e.nuages)
        a = lisse(s, s + mix(P["BORD_CLAIR"], P["BORD_COUVERT"], e.nuages), p[..., 0]) * mix(0.86, 0.94, e.nuages) * (1 - e.nuit) * (1 - ecart) * lisse(0.13 * ep, 0.9 * ep, h) * ras * (1 - e.brume)
        nuage = e.loin_nuage + (e.clair_nuage - e.loin_nuage) * np.clip(0.7 * mu ** 3 + 0.5 * cote, 0, 1)[..., None]
        c = c + (e.ombre_nuage + (nuage - e.ombre_nuage) * p[..., 1:2] - c) * a[..., None]
    return c


def soleil_neuf(D, e, pile, taille=34.0):
    return soleil_image(D, e, pile, taille, e.disque) * (1 - 0.9 * e.nuages) * (1 - e.pluie)


# ================================================================================================ image
def image(sc, cam, lacet, tangage, e, L=1600, H=900, champ=70.0, vue=6, doux=False, tex_nuages=None, temps=0.0, verdure=None):
    """Image (H, L, 3) 0..1, comme rendu.scene.image mais avec cet état du ciel ; verdure : teintes qui varient (verdure24.py)."""
    import moteur24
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
    moteur24.rendre(L, H, np.array(cam, float), av, dr, ht, tx, ty, sc.b, np.array(sc.org, float), sc.ciel, sc.blocs, e.lumiere(),
                         sc.s_nv, sc.s_v0, sc.s_wt, sc.s_full, sc.s_op, sc.s_ao, sc.s_eau, sc.s_off, sc.s_lum, sc.s_verre, sc.v_w, sc.v_q0, sc.v_qn, *sc.q,
                         sc.td, sc.toff, sc.tw, sc.th, sc.tnl, t, sc.tex_eau, 1.0, t[5], 8 / 9, doux, debut, fin, fog, (vue + 1.5) * 16.0,
                         img, prof, masque, qtex, qbloc, np.ones((4, 256, 256, 3)) if verdure is None else verdure)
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
