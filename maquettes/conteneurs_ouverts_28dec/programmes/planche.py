#!/usr/bin/env python3
"""Planches « fermé / ouvert » des conteneurs qui restent ouverts une fois fouillés (28/12). Tout est lu dans les fichiers du jeu (états de bloc, modèles OBJ
et images du module loot) et rendu par l'aperçu des meubles du dépôt (modules/monde/outils/meubles/apercu_meubles.py : lumière des blocs du jeu, textures
sans lissage). Ce ne sont pas des captures du jeu. Écrit aussi la liste des faces et du dépassement de chaque modèle ouvert (faces.txt).

    python maquettes/conteneurs_ouverts_28dec/programmes/planche.py                  toutes les planches, dans planches/
    python maquettes/conteneurs_ouverts_28dec/programmes/planche.py --essai a,b,c --sortie f.jpg    une planche d'essai avec ces conteneurs

Demande numpy, Pillow, moderngl et un OpenGL 3.3 (Mesa suffit)."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[2]
sys.path[:0] = [str(DEPOT / "modules/monde/outils/meubles"), str(DEPOT / "modules/armes/outils/objets_main")]
import apercu_meubles as AP  # noqa: E402

LOOT = DEPOT / "modules/loot/src/client/resources/assets/heraliz_loot"
CASES = {o["nom"]: o for o in json.loads((DEPOT / "modules/loot/src/commun/resources/assets/heraliz_loot/conteneurs.json").read_text(encoding="utf-8"))}
CELLULES = json.loads((DEPOT / "outils/ile/donnees/conteneurs.json").read_text(encoding="utf-8"))
OUVRABLES = json.loads((DEPOT / "modules/loot/src/commun/resources/assets/heraliz_loot/conteneurs_ouvrables.json").read_text(encoding="utf-8"))
_IMG = {}


def modeles(bloc):
    """(modèle fermé, modèle ouvert) d'un conteneur, d'après son état de bloc, tourné vers le sud."""
    v = json.loads((LOOT / "blockstates" / (bloc + ".json")).read_text(encoding="utf-8"))["variants"]
    return v["facing=south,fouille=false"]["model"], v["facing=south,fouille=true"]["model"]


def lire(modele):
    """Faces d'un modèle du jeu ([(4 points en seizièmes, normale, 4 uv, lumineux)]) et son image."""
    ns, chemin = modele.split(":"); j = json.loads((LOOT / "models" / (chemin + ".json")).read_text(encoding="utf-8")); obj = LOOT / j["model"].split(":")[1]
    V, T, N, Q, lum, mtl = [], [], [], [], False, None
    for l in obj.read_text(encoding="utf-8").split("\n"):
        p = l.split()
        if not p: continue
        if p[0] == "v": V.append([float(x) * 16 for x in p[1:4]])
        elif p[0] == "vt": T.append([float(x) for x in p[1:3]])
        elif p[0] == "vn": N.append([float(x) for x in p[1:4]])
        elif p[0] == "mtllib": mtl = obj.parent / p[1]
        elif p[0] == "usemtl": lum = p[1] == "lumiere"
        elif p[0] == "f":
            I = [tuple(int(x) - 1 for x in q.split("/")) for q in p[1:]][::-1]                    # le fichier tourne dans l'autre sens que l'atelier
            if len(I) == 3: I.append(I[-1])
            Q.append((np.array([V[i[0]] for i in I]), np.array(N[I[0][2]]), np.array([T[i[1]] for i in I]), lum))
    t = next(l.split()[1] for l in mtl.read_text(encoding="utf-8").split("\n") if l.startswith("map_Kd")).split(":")[1]
    if t not in _IMG: _IMG[t] = np.asarray(Image.open(LOOT / "textures" / (t + ".png")).convert("RGBA"))
    return Q, _IMG[t]


def bornes(Q):
    P = np.concatenate([q[0] for q in Q]); return P.min(0), P.max(0)


def cases(bloc):
    """Boîte de toutes les cases du conteneur (bloc principal et parties), en seizièmes, repère du modèle (avant vers +z)."""
    c = np.array(CELLULES[bloc]["cellules"]); return c.min(0) * 16.0, c.max(0) * 16.0 + 16


def depassement(bloc, Qf, Qo):
    """De combien le modèle ouvert sort du volume du conteneur (ses cases, ou le modèle fermé s'il en sort déjà) : (côtés, dos, devant, dessus), en seizièmes."""
    lo, hi = cases(bloc); a, b = bornes(Qf); lo, hi = np.minimum(lo, a), np.maximum(hi, b); a, b = bornes(Qo)
    return max(0.0, lo[0] - a[0], b[0] - hi[0]), max(0.0, lo[2] - a[2]), max(0.0, b[2] - hi[2]), max(0.0, b[1] - hi[1])


def vues(bloc, L, H, yaw=None, pitch=None):
    """Les deux images (fermé, ouvert), cadrées de la même façon, et les nombres de faces."""
    f, o = modeles(bloc); Qf, _ = lire(f); Qo, img = lire(o); P = np.concatenate([q[0] for q in Qf + Qo]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; r = float(np.linalg.norm(hi - lo)) / 2 * 1.04
    grand = hi[2] - lo[2] > 40; yaw = (30 if grand else 28) if yaw is None else yaw; pitch = (27 if grand else 22) if pitch is None else pitch
    if grand: c = np.array([7.5, 13.0, hi[2] - 27.0]); r = 37.0                                             # voiture : on regarde l'arrière, de près
    sol = (int(lo[0] // 16) * 16 - 16, int(lo[2] // 16) * 16 - 16, int(hi[0] // 16) * 16 + 32, int(hi[2] // 16) * 16 + 32)
    return [AP.image([(Q, img)], yaw, pitch, L, H, c, r, sol, cacher=False) for Q in (Qf, Qo)], len(Qf), len(Qo), depassement(bloc, Qf, Qo)


def planche(titre, sous, blocs, sortie, col=4, L=300, H=250, noms=None):
    f = AP.police; lig = (len(blocs) + col - 1) // col; W = 24 + col * (2 * L + 22); o = Image.new("RGB", (W, 96 + lig * (H + 52) + 10), (19, 21, 24)); D = ImageDraw.Draw(o)
    D.text((18, 12), titre, font=f(30), fill=(240, 240, 240)); D.text((18, 54), sous, font=f(16), fill=(165, 170, 180)); T = []
    for i, b in enumerate(blocs):
        (a, c), nf, no, dep = vues(b, L, H); x, y = 14 + (i % col) * (2 * L + 22), 92 + (i // col) * (H + 52); o.paste(a, (x, y)); o.paste(c, (x + L + 2, y))
        D.text((x + 6, y + 4), "fermé", font=f(13), fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 32, 36)); D.text((x + L + 8, y + 4), "fouillé", font=f(13), fill=(245, 200, 90), stroke_width=2, stroke_fill=(30, 32, 36))
        D.text((x + 4, y + H + 4), (noms or {}).get(b, b), font=f(17), fill=(245, 200, 90)); D.text((x + 4, y + H + 26), "%d faces fermé, %d ouvert" % (nf, no), font=f(14), fill=(200, 205, 212)); T.append((b, nf, no, dep)); print(b, nf, no, "%.1f %.1f %.1f %.1f" % dep, flush=True)
    sortie.parent.mkdir(parents=True, exist_ok=True); o.save(sortie, quality=90); return T


BEAUX = ("t6_coffre_fort_grand", "t6_armoire_forte", "t6_coffre_code", "t6_coffre_mural", "t6_coffre_sol", "t6_coffres_banque", "t5_armoire_armes", "t3_armoire_fusils", "t3_casier_police",
         "t3_valise_arme", "t5_caisse_armes_onu", "t4_caisse_fusils", "t5_coffre_vehicule", "t3_coffre_pickup", "t3_coffre_chasse", "t5_cantine_onu", "t6_frigo_labo", "t6_caisse_scellee",
         "t6_caisse_prototype", "t6_caisse_missiles", "t4_caisses_munitions")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--essai"); ap.add_argument("--sortie", type=Path); a = ap.parse_args()
    if a.essai: v = "vehicule" in a.essai or "camionnette" in a.essai; planche("Essai", "", a.essai.split(","), a.sortie or ICI.parent / "planches/essai.jpg", **(dict(col=3, L=380, H=300) if v else {})); return
    V = [b for b in OUVRABLES if "vehicule" in b or "camionnette" in b]; C = [b for b in OUVRABLES if b not in V]; S = "À gauche : plein, tel qu'il est aujourd'hui. À droite : fouillé, il reste ouvert jusqu'à ce qu'il se remplisse. Rendus calculés avec les fichiers du jeu (pas des captures)."
    T = planche("Voitures et camionnette fouillées : coffre, hayon, ridelle ou portes arrière restent ouverts", S, V, ICI.parent / "planches/1_voitures.jpg", col=3, L=380, H=300)
    B = [b for b in BEAUX if b in C]; C = [b for b in C if b not in B]                                      # les plus beaux butins, en grand
    T += planche("Coffres et armes fouillés : porte grande ouverte ou couvercle levé, plus rien dedans", S, B, ICI.parent / "planches/2_coffres_et_armes.jpg", col=3, L=400, H=330)
    n = 24
    for k in range(0, len(C), n): T += planche("Conteneurs fouillés (%d à %d sur %d)" % (k + 1, min(k + n, len(C)), len(C)), S, C[k:k + n], ICI.parent / ("planches/%d_conteneurs.jpg" % (k // n + 3)))
    L = ["# Conteneurs qui restent ouverts une fois fouillés : faces du modèle fermé et du modèle ouvert, et de combien l'ouvert sort du volume du conteneur", "# (seizièmes de bloc : côtés, dos, devant, dessus). Écrit par programmes/planche.py, jamais à la main.", "# conteneur fermé ouvert écart côtés dos devant dessus"]
    L += ["%s %d %d %+d %.1f %.1f %.1f %.1f" % (b, nf, no, no - nf, *d) for b, nf, no, d in T]; (ICI.parent / "faces.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("%d conteneurs ; écart de faces le plus grand : %+d ; dépassement le plus grand : côtés %.1f, dos %.1f, devant %.1f, dessus %.1f" % (len(T), max(t[2] - t[1] for t in T), *(max(t[3][i] for t in T) for i in range(4))))


if __name__ == "__main__":
    main()
