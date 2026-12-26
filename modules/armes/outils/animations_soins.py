"""Animations en main du Bandage et de l'Attelle (26/10, demande du propriétaire : « chaque objet doit avoir une animation
adaptée et distincte » ; refaites le 24/12 : pendant l'attelle, les mains descendaient sous l'image et on ne voyait rien ; pendant le
bandage, on ne voyait que les bras).

    python modules/armes/outils/animations_soins.py [--vers DOSSIER]

Écrit assets/heralisz_heal/animations/consumable/bandage.animation.json et attelle.animation.json (format Bedrock de TaCZ, os de la
trousse CAR : mag_and_lefthand, gun_and_righthand, medic, bandage, bone, camera ; plus « tours », la bande qui s'allonge sur l'avant-bras).
Les animations de sortie, de repos, d'inspection et de rangement restent celles d'attelle_bandage ; seule l'utilisation (« use ») change.
Les gestes sont décrits dans le repère des yeux (x à droite, y en haut, z vers soi, 16 = 1 bloc) : où est le poing, où pointe le bras,
où est l'objet ; le programme en tire les angles et les positions des os.
- Bandage (2,5 s) : l'avant-bras gauche se met en travers de l'écran, la main droite tourne trois fois autour avec le rouleau, la bande
  s'allonge du coude vers le poignet, puis la main tire et noue ;
- Attelle (3,5 s) : la main gauche dresse l'attelle devant soi, la main droite serre deux fois la sangle du haut, deux fois celle du bas,
  puis les deux mains la posent plus bas, sur la jambe, et appuient.
Durées : les mêmes que soins_durees.py. Jamais à la main : changer les clés ci-dessous, puis relancer."""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "lecteur_tacz"))
import moteur as M  # noqa: E402

ASSETS = Path(__file__).resolve().parents[1] / "src/client/resources/assets/heralisz_heal"
BASE = ASSETS / "animations/consumable/attelle_bandage.animation.json"
PAS = 0.05
ALLONGE = {"righthand": {"scale": [1, 1.5, 1]}, "lefthand": {"scale": [1, 1.5, 1]}}


# ------------------------------------------------------------------------------------------------ rotations
def q_de(R):
    """Matrice -> quaternion (w, x, y, z)."""
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2; q = [s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2; q = [0, 0, 0, 0]
        q[0] = (R[k, j] - R[j, k]) / s; q[1 + i] = s / 4; q[1 + j] = (R[j, i] + R[i, j]) / s; q[1 + k] = (R[k, i] + R[i, k]) / s
    return np.array(q) / np.linalg.norm(q)


def mat_de(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def tourne(a, b, k):
    """D'une orientation à l'autre, par le plus court."""
    p, q = q_de(a), q_de(b)
    if p @ q < 0: q = -q
    d = min(1.0, p @ q)
    if 1 - d < 1e-7: return mat_de((p * (1 - k) + q * k) / np.linalg.norm(p * (1 - k) + q * k))
    o = math.acos(d); return mat_de((math.sin((1 - k) * o) * p + math.sin(k * o) * q) / math.sin(o))


def repere(axe, dessus):
    """Orientation d'un bras : colonnes (côté, axe vers le poing, dessus)."""
    y = np.asarray(axe, float); y = y / np.linalg.norm(y); z = np.asarray(dessus, float); z = z - y * (z @ y); z /= np.linalg.norm(z)
    return np.stack([np.cross(y, z), y, z], 1)


def objet(x, y):
    """Orientation d'un objet : où pointent sa longueur (x) et son dessus (y)."""
    x = np.asarray(x, float); x = x / np.linalg.norm(x); y = np.asarray(y, float); y = y - x * (y @ x); y /= np.linalg.norm(y)
    return np.stack([x, y, np.cross(x, y)], 1)


def doux(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def bosse(t, a, b):
    """0 -> 1 -> 0 entre a et b, montée vive et retour plus lent."""
    if t <= a or t >= b: return 0.0
    k = (t - a) / (b - a); return doux(k / 0.38) if k < 0.38 else 1 - doux((k - 0.38) / 0.62)


# ------------------------------------------------------------------------------------------------ montage
class Montage:
    """Le squelette du modèle : passe des poses vues par le joueur aux os du fichier."""

    def __init__(self, nom, repos):
        self.m = M.Modele(ASSETS / f"geo_models/consumable/{nom}_geo.json"); self.cam = self.m.camera(); self.icam = np.linalg.inv(self.cam)
        self.repos = {o: dict(c) for o, c in repos.items()}; self.avant = {}
        mo = self.m.mondes(ALLONGE); self.bras = {}
        for cote, os_, s in (("droit", "righthand_pos", 1.0), ("gauche", "lefthand_pos", -1.0)):
            r = M.rot_axe((0, 0, 1), math.degrees(0.1) * s); piv = np.array([-5.0 * s, 2.0, 0.0])          # bras de Minecraft, penché de 0,1 radian
            p = lambda q, w=mo[os_] @ M.mat4(t=self.m._pv[os_]), r=r, piv=piv: (w @ np.append(r @ (np.array(q, float) - piv) + piv, 1))[:3]
            f, e = p((-6 * s, 12, 0)), p((-6 * s, 0, 0)); self.bras[cote] = (f, repere(f - e, p((-6 * s, 12, 2)) - f))
        self.mondes = self.m.mondes(self.repos)

    def repos_bras(self, cote):
        """(poing, orientation) au repos, vus par le joueur."""
        g = self.cam @ self.mondes["gun_and_righthand" if cote == "droit" else "mag_and_lefthand"]; f, A = self.bras[cote]
        return (g @ np.append(f, 1))[:3], g[:3, :3] @ A

    def repos_objet(self, os_, centre):
        g = self.cam @ self.mondes[os_]; return (g @ np.append(centre, 1))[:3], g[:3, :3]

    def m_bras(self, cote, poing, R):
        """Matrice de l'os (repère du modèle) qui met le poing là où on le veut."""
        f, A = self.bras[cote]; r = R @ A.T; return self.icam @ M.mat4(r, np.asarray(poing, float) - r @ f)

    def m_objet(self, centre_modele, centre, R):
        return self.icam @ M.mat4(R, np.asarray(centre, float) - R @ np.asarray(centre_modele, float))

    def cle(self, os_, monde, parent=None):
        """(rotation, position) du fichier pour que l'os arrive en « monde », angles déroulés d'une image à l'autre."""
        g = monde if parent is None else np.linalg.inv(parent) @ monde
        pv, r = self.m._pv[os_], self.m._rg[os_].T @ g[:3, :3]; off = g[:3, 3] - (pv - g[:3, :3] @ pv)
        b = math.asin(max(-1.0, min(1.0, -r[2, 0]))); s = [math.degrees(v) for v in (math.atan2(r[2, 1], r[2, 2]), b, math.atan2(r[1, 0], r[0, 0]))]
        av = self.avant.get(os_)
        if av is None and "rotation" in self.repos.get(os_, {}): q = self.repos[os_]["rotation"]; av = [-q[0], -q[1], q[2]]
        if av is not None:
            essais = [[v + 360 * round((p - v) / 360) for v, p in zip(e, av)] for e in (s, [s[0] + 180, 180 - s[1], s[2] + 180])]
            s = min(essais, key=lambda e: sum((v - p) ** 2 for v, p in zip(e, av)))
        self.avant[os_] = s
        return [-s[0], -s[1], s[2]], [-off[0], off[1], off[2]]


class Chemin:
    """Suite de poses (temps, position, orientation), passage adouci de l'une à l'autre."""

    def __init__(self, *cles):
        self.c = [(t, np.asarray(p, float), R) for t, p, R in cles]

    def en(self, t):
        c = self.c
        if t <= c[0][0]: return c[0][1].copy(), c[0][2]
        for (t0, p0, r0), (t1, p1, r1) in zip(c[:-1], c[1:]):
            if t <= t1:
                k = doux((t - t0) / (t1 - t0)); return p0 * (1 - k) + p1 * k, tourne(r0, r1, k)
        return c[-1][1].copy(), c[-1][2]


def pistes(duree, f):
    """{os: {canal: {temps: clé}}} : f(t) rend {os: {canal: valeur}}."""
    n = int(round(duree / PAS)); out = {}
    for i in range(n + 1):
        t = round(i * PAS, 4)
        for o, c in f(t).items():
            for k, v in c.items(): out.setdefault(o, {}).setdefault(k, {})[f"{t:g}"] = {"post": [round(float(x), 4) + 0.0 for x in v], "lerp_mode": "catmullrom"}
    return out


def visible(entree, sortie, taille=(1, 1, 1)):
    """Taille 0 hors de l'intervalle (bascule en 0,02 s)."""
    return {"0": [0, 0, 0], f"{max(0.0, entree - 0.02):g}": [0, 0, 0], f"{entree:g}": list(taille), f"{sortie:g}": list(taille), f"{sortie + 0.02:g}": [0, 0, 0]}


# ------------------------------------------------------------------------------------------------ attelle
def attelle(repos):
    D = 3.5; g = Montage("attelle", repos); C0 = (0, 0.4, 0)
    pg, rg = g.repos_bras("gauche"); pd, rd = g.repos_bras("droit"); po, ro = g.repos_objet("medic", C0)
    # l'attelle dressée devant soi : longueur vers le haut, mousse et boucles vers soi ; puis posée plus bas, vers la jambe
    droite_ = objet((0.16, 0.97, 0.16), (-0.10, -0.12, 0.98)); jambe = objet((0.10, 0.62, -0.78), (-0.05, 0.80, 0.60))
    P1, P2 = np.array([-2.5, -2.3, -12.6]), np.array([-1.6, -5.6, -14.6])
    item = Chemin((0, po, ro), (0.42, P1, droite_), (2.15, P1, droite_), (2.62, P2, jambe), (3.02, P2, jambe), (D, po, ro))
    g1, g2 = repere((0.40, 0.72, -0.57), (0.55, 0.30, 0.78)), repere((0.42, 0.42, -0.80), (0.35, 0.80, 0.48))
    gauche = Chemin((0, pg, rg), (0.42, P1 + [-3.3, -1.5, -0.9], g1), (2.15, P1 + [-3.3, -1.5, -0.9], g1), (2.62, P2 + [-3.5, 0.4, 0.6], g2), (3.02, P2 + [-3.5, 0.4, 0.6], g2), (D, pg, rg))
    # main droite : boucle du haut, boucle du bas, puis le bord de l'attelle
    b = lambda x: P1 + droite_ @ np.array([x, 0.9, 0.85])
    d0, d1, d2 = repere((-0.52, 0.66, -0.54), (0.30, 0.72, 0.62)), repere((-0.66, 0.50, -0.56), (0.30, 0.76, 0.58)), repere((-0.40, 0.44, -0.80), (-0.35, 0.80, 0.48))
    S1, S2 = b(1.6) + [2.7, -1.1, 1.0], b(-1.6) + [2.7, -1.1, 1.0]
    droit = Chemin((0, pd, rd), (0.36, S1 + [3.0, -2.6, 0.6], d0), (0.60, S1, d1), (1.18, S1, d1), (1.36, S2, d1), (1.94, S2, d1), (2.15, P1 + [3.6, -2.2, -0.4], d0), (2.62, P2 + [3.5, 0.4, 0.6], d2),
                   (3.02, P2 + [3.5, 0.4, 0.6], d2), (D, pd, rd))
    TIRE = ((0.62, 0.90), (0.92, 1.18), (1.38, 1.64), (1.66, 1.94)); APPUI = ((2.60, 2.80), (2.80, 3.02))

    def f(t):
        k = sum(bosse(t, a, z) for a, z in TIRE); q = sum(bosse(t, a, z) for a, z in APPUI)
        p, R = item.en(t); p = p + np.array([0.30, -0.08, 0.10]) * k + np.array([0, -0.75, -0.35]) * q; R = M.rot_axe((0, 0, 1), -3.5 * k) @ R
        a, A = gauche.en(t); a = a + np.array([0.22, -0.05, 0.10]) * k + np.array([0, -0.75, -0.35]) * q
        e, E = droit.en(t); e = e + np.array([2.5, -0.55, 0.9]) * k + np.array([0, -0.75, -0.35]) * q; E = M.rot_axe((0, 0, 1), -7 * k) @ E
        mg, md = g.m_bras("gauche", a, A), g.m_bras("droit", e, E); r1, p1 = g.cle("mag_and_lefthand", mg); r2, p2 = g.cle("gun_and_righthand", md); r3, p3 = g.cle("medic", g.m_objet(C0, p, R), mg)
        v = doux(t / 0.42) * (1 - doux((t - 3.02) / 0.48)); bas = doux((t - 2.15) / 0.47) * (1 - doux((t - 3.02) / 0.48))
        return {"mag_and_lefthand": {"rotation": r1, "position": p1}, "gun_and_righthand": {"rotation": r2, "position": p2}, "medic": {"rotation": r3, "position": p3},
                "camera": {"rotation": [1.0 * v + 3.2 * bas + 1.3 * q, 0.5 * k, -0.6 * k]}}
    son = lambda n: {"effect": "heralisz_heal:consumable/" + n}
    return {"loop": "hold_on_last_frame", "animation_length": D, "bones": {**pistes(D, f), **ALLONGE},
            "sound_effects": {"0.2": son("item_cloth_generic_pickup"), "0.66": son("item_rollupkit_01_fastex1"), "0.96": son("item_rollupkit_02_fastex2"), "1.42": son("item_rollupkit_01_fastex1"),
                              "1.7": son("item_rollupkit_02_fastex2"), "2.6": son("item_cloth_generic_pickup"), "2.84": son("item_rollupkit_04_close")}}


# ------------------------------------------------------------------------------------------------ bandage
def bandage(repos):
    D = 2.5; g = Montage("bandage", repos); C0 = (0, 1.8, 0)
    pg, rg = g.repos_bras("gauche"); pd, rd = g.repos_bras("droit")
    axe = np.array([0.90, 0.40, -0.16]); axe = axe / np.linalg.norm(axe); A1 = repere(axe, (0.10, 0.05, 0.99)); F1 = np.array([3.4, -1.7, -14.0])     # avant-bras en travers, poing à droite
    haut_, vers_soi = A1[:, 0] * (1 if A1[1, 0] > 0 else -1), A1[:, 2]
    gauche = Chemin((0, pg, rg), (0.36, F1, A1), (2.05, F1, A1), (D, pg, rg))
    T0, T1, TOURS = 0.42, 1.85, 3; LONG = 6.2; DEB = 9.6                       # la bande va de 9,6 à 3,4 points du bout du poing
    d1 = repere((-0.60, 0.42, -0.68), (0.25, 0.80, 0.55)); rayon = 3.5
    centre = lambda u: F1 - axe * (DEB - LONG * u)

    def tour(t):
        u = max(0.0, min(1.0, (t - T0) / (T1 - T0))); a = 2 * math.pi * TOURS * u + math.pi * 0.5
        return centre(u) + haut_ * rayon * math.sin(a) + vers_soi * (rayon * 0.72 * math.cos(a) + 1.6)
    N1 = centre(1.0) + haut_ * 1.6 + vers_soi * 3.2
    aller, noue = Chemin((0, pd, rd), (T0, tour(T0), d1)), Chemin((T1, tour(T1), d1), (1.98, N1, d1), (2.10, N1, d1), (D, pd, rd))

    # la bande posée sur l'avant-bras : manchon de même sens que le bras, qui s'allonge vers le poignet
    f0, a0 = g.bras["gauche"]; m0 = M.mat4(A1 @ a0.T, F1 - (A1 @ a0.T) @ f0); mg1 = g.icam @ m0; EP = 2.30; piv = g.m._pv["tours"]
    R_t = np.stack([A1[:, 1], A1[:, 0], -A1[:, 2]], 1); debut = centre(0.0)
    rt, pt = g.cle("tours", g.m_objet(piv, debut, R_t), mg1)

    def f(t):
        a, A = gauche.en(t)
        if t < T0: e, E = aller.en(t)
        elif t <= T1: e, E = tour(t), d1
        else: e, E = noue.en(t)
        k = bosse(t, 1.96, 2.24); e = e + (vers_soi * 1.2 + np.array([3.0, 1.0, 0])) * k; E = M.rot_axe((0, 0, 1), -12 * k) @ E
        s = math.sin(2 * math.pi * TOURS * (t - T0) / (T1 - T0)) * (T0 < t < T1); a = a + np.array([0.10, 0.22, 0]) * s + np.array([0.35, 0.10, 0]) * k
        r1, p1 = g.cle("mag_and_lefthand", g.m_bras("gauche", a, A)); r2, p2 = g.cle("gun_and_righthand", g.m_bras("droit", e, E))
        v = doux(t / 0.36) * (1 - doux((t - 2.05) / 0.45)); u = max(0.0, min(1.0, (t - T0) / (T1 - T0)))
        ch = EP if T0 - 0.02 <= t <= 2.20 else 0.0
        return {"mag_and_lefthand": {"rotation": r1, "position": p1}, "gun_and_righthand": {"rotation": r2, "position": p2}, "bandage": {"rotation": [1080 * u, 0, 0]},
                "tours": {"scale": [max(0.02, LONG * u / 3.0) if ch else 0.0, ch, ch]}, "camera": {"rotation": [1.2 * v + 0.5 * s, 0.4 * s, -0.9 * k]}}
    son = lambda n: {"effect": "heralisz_heal:consumable/" + n}
    os_ = {**pistes(D, f), **ALLONGE}
    os_["tours"].update({"rotation": [round(v, 4) for v in rt], "position": [round(v, 4) for v in pt]})
    # le rouleau passe de la main gauche à la main droite
    r = repos["medic"]; os_["medic"] = {"rotation": [float(v) for v in r["rotation"]], "position": [float(v) for v in r["position"]], "scale": {"0": [1, 1, 1], "0.16": [1, 1, 1], "0.18": [0, 0, 0], "2.32": [0, 0, 0], "2.34": [1, 1, 1]}}
    os_["bandage"]["scale"] = visible(0.18, 2.32)
    return {"loop": "hold_on_last_frame", "animation_length": D, "bones": os_,
            "sound_effects": {"0.1": son("item_cloth_generic_pickup"), "0.5": son("bandage_use2"), "1.0": son("bandage_use2"), "1.5": son("bandage_use2"), "2.0": son("item_rollupkit_04_close")}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--vers", type=Path, default=ASSETS); a = ap.parse_args()
    base = json.loads(BASE.read_text(encoding="utf-8")); repos = M.lire_animations(BASE)["static_idle"].pose(0)
    for nom, geste in (("bandage", bandage), ("attelle", attelle)):
        anims = {k: json.loads(json.dumps(v)) for k, v in base["animations"].items() if k != "use"}
        if nom == "bandage":                                              # la bande sur l'avant-bras ne se voit que pendant l'usage
            for v in anims.values(): v.setdefault("bones", {})["tours"] = {"scale": 0}
        anims["use"] = geste(repos)
        out = {"format_version": base.get("format_version", "1.8.0"), "animations": anims}
        f = a.vers / f"animations/consumable/{nom}.animation.json"; f.parent.mkdir(parents=True, exist_ok=True)
        src = ASSETS / f"animations/consumable/{nom}.animation.json"; crlf = b"\r\n" in src.read_bytes()
        t = json.dumps(out, indent=1) + "\n"; f.write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8"))
        print(f"[animations] {nom} : {f.name}")


if __name__ == "__main__":
    main()
