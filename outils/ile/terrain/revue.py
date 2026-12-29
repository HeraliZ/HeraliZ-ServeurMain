"""Revue du terrain (29/12) : les mesures des deux juges de la carte, refaites sur terrain.npz seul (sans fabriquer l'île), pour compter avant et après chaque passe.

    python terrain/revue.py mesurer [dossier] [--ou]     les chiffres de terrain.npz (ou de dossier/terrain.npz) ; --ou : les dix pires endroits de chaque sorte
    python outils/ile/terrain/revue.py vues avant|apres [ile=dossier]   depuis la racine du dépôt, après un « assembler.py plan » : images de l'aperçu aux endroits et sous
                                                         l'angle des photos du juge (il faut atelier/b15_visuel/mc/jeu : python outils/ile/images_minecraft.py) ;
                                                         ile= : un autre dossier outils/ile (l'île d'avant, sortie de Git, avec son plan et son terrain) ; puis « planche »
    python terrain/revue.py planche                      maquettes/revue_29dec/terrain_avant_apres.jpg
    python terrain/revue.py photos                       écrit le script de captures du vrai jeu : outils/capture/scripts/ci_revue_terrain.json

Ce que le juge de logique comptait sur les blocs du monde fabriqué (maquettes/revue_29dec/logique_rapport.md, partie 7), compté ici sur le sol nu, hors du bâti tenu :
- colonne isolée : dépasse de plus de 3 blocs tout ce qui l'entoure (ouverture 3 x 3) ; trou isolé et crevasse : l'inverse (fermetures 3 x 3 et 5 x 5, plus de 3 et de 4 blocs) ;
- falaise : marche de 6 blocs ou plus entre deux cases voisines ; on compte celles de plus de 10 blocs, par endroits de 3 cases au moins ;
- eau tenue par rien : une case d'eau plus haute que l'eau ou le sol d'une case voisine (une marche de rivière d'un bloc en fait partie) ;
- rive de la mer : cases de terre à 3 cases de la mer ou moins, plus de 10 blocs au-dessus d'elle (la mesure de terrain/cotes.py) ;
- cuvette : cases au fond d'un creux fermé et sec de plus de 3 blocs (terrain/cuvettes.py, sur toute l'île)."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
ILE = ICI.parent

MER, N = 62, 4096
f32 = np.float32
C8 = np.ones((3, 3), bool)


def amas(masque, valeur, mini=1):
    """[(valeur la plus forte, x, z, cases)] des amas de `masque`, du pire au moins grave."""
    lab, k = nd.label(masque, C8)
    if not k: return []
    i = np.arange(1, k + 1); mx = nd.maximum(valeur, lab, i); n = nd.sum(masque, lab, i); p = nd.maximum_position(valeur, lab, i)
    return sorted(((round(float(mx[q]), 1), int(p[q][1]) - 2048, int(p[q][0]) - 2048, int(n[q])) for q in range(k) if n[q] >= mini), reverse=True)


def tenu():
    q = np.load(ICI / "collines_tenus.npz"); return np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) | (q["descendu"] != 0)


def accidents(T, bati=None):
    """{sorte: [(valeur, x, z, cases)]} : colonnes, trous, crevasses, falaises de plus de 10 blocs, eau tenue par rien."""
    h, n, eau = T["h"], T["n"], T["eau"]; E = (eau > -90) & (eau > h)
    H = np.where(E, eau + 1.0, h + 1.0 + n / 8.0).astype(f32); libre = ~E
    if bati is not None: libre &= ~bati
    o = {}
    P = H - nd.grey_opening(H, size=(3, 3)); o["colonnes"] = amas((P > 3) & libre, P)
    C3 = nd.grey_closing(H, size=(3, 3)) - H; o["trous"] = amas((C3 > 3) & libre, C3)
    C5 = nd.grey_closing(H, size=(5, 5)) - H; o["crevasses"] = amas((C5 > 4) & libre & ~(C3 > 3), C5, 3)
    D = np.zeros(H.shape, f32); haut = np.zeros(H.shape, bool)
    for ax in (0, 1):
        d = np.diff(H, axis=ax); a, b = [slice(None)] * 2, [slice(None)] * 2; a[ax], b[ax] = slice(1, None), slice(None, -1); a, b = tuple(a), tuple(b)
        D[a] = np.maximum(D[a], np.abs(d)); D[b] = np.maximum(D[b], np.abs(d)); haut[a] |= d >= 6; haut[b] |= d <= -6
    fal = haut & libre; o["falaises"] = amas(fal & (D > 10), D, 3); o["_falaises_cases"] = (int(fal.sum()), int((fal & (D > 10)).sum()))
    croix = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
    bas = nd.minimum_filter(np.where(E, eau, h).astype(np.int16), footprint=croix); air = E & (bas < eau)
    o["eau_tenue_par_rien"] = amas(air, (eau - bas).astype(f32)); o["_eau_cases"] = int(air.sum())
    return o


def mesurer(T, ou=False):
    """Les lignes du tableau avant / après."""
    sys.path[:0] = [str(ILE), str(ICI)]
    import cotes as CT
    hf, E, mer, lv = CT.lire(T, np.s_[:, :]); t = tenu(); loin = nd.binary_dilation(t, iterations=6)
    c, m1 = CT.chiffres(hf, E, mer, lv, loin); a = accidents(T, nd.binary_dilation(t, iterations=3)); f, v = CT.fonds(hf, E, lv)
    rive = amas(nd.binary_dilation(m1 > 10, iterations=12), m1)
    l = ["rive de la mer à plus de 10 blocs, hors bâti : %d cases en %d endroits (la plus haute : %.1f blocs)" % (c["bord_de_mer_au_dessus_de_10"], len(rive), c["marche_mer"]),
         "colonnes isolées : %d ; trous isolés : %d ; crevasses : %d" % (len(a["colonnes"]), len(a["trous"]), len(a["crevasses"])),
         "falaises de plus de 10 blocs : %d endroits, %d cases (marches de 6 blocs et plus : %d cases)" % (len(a["falaises"]), a["_falaises_cases"][1], a["_falaises_cases"][0]),
         "eau tenue par rien d'un côté : %d endroits, %d cases, dont %d endroits de plus d'un bloc" % (len(a["eau_tenue_par_rien"]), a["_eau_cases"], sum(q[0] > 1 for q in a["eau_tenue_par_rien"])),
         "cuvettes fermées et sèches de plus de 3 blocs : %d cases ; vallons d'un plan d'eau : %d cases" % (int(f.sum()), int(v.sum()))]
    if ou:
        for k in ("colonnes", "trous", "crevasses", "falaises", "eau_tenue_par_rien"): l.append("   %s : %s" % (k, a[k][:10]))
        l.append("   rive : %s" % rive[:10])
    return l, dict(a, rive=rive, fonds=f)


# ---------------------------------------------------------------------------------------------------- images : mêmes endroits et même angle que les photos du juge
# titre, x, z du point de vue (30 blocs au-dessus du sol), côté (a : vers le sud-ouest, b : vers le nord-est), dans la planche
VUES = (("Côte ouest : falaise de 20 blocs vers (-1585, -650)", -1568.5, -608.5, "b", True), ("Côte nord : falaise vers (-20, -1398)", -32.5, -1376.5, "a", True),
        ("Presqu'île de la prison : rive ouest (1464, -1010)", 1504.5, -992.5, "a", True), ("Bunker du Pic (290, -590)", 352.5, -608.5, "a", True),
        ("Chemin porté par un mur de roche (-1140, 1110)", -1184.5, 1120.5, "b", True), ("Sable et herbe en plaques nettes (700, -570)", 736.5, -608.5, "a", True),
        ("Prairie nue du sud (-260, 960)", -224.5, 928.5, "a", True), ("Désert nu (890, 580)", 928.5, 544.5, "a", True),
        ("Côte sud et aiguille en mer (125, 1160)", 160.5, 1120.5, "a", False), ("Presqu'île de la prison : pointe nord (1712, -1256)", 1696.5, -1184.5, "b", False),
        ("Ravine sèche (-1186, 1270)", -1184.5, 1312.5, "b", False), ("Ruisseau au fond d'une fente (-777, -618)", -800.5, -608.5, "b", False),
        ("Sable dans la neige (-950, -1210)", -992.5, -1184.5, "b", False), ("Abords de l'aérodrome (320, -960)", 352.5, -992.5, "a", False),
        ("Bunker du Pic, vu de derrière (290, -590)", 200.5, -512.5, "b", True), ("Belcourt : limite de la neige (-590, -800)", -560.5, -832.5, "a", True))
IMAGES = ILE / "cache" / "revue"
PLANCHE = ILE.parent.parent / "maquettes" / "revue_29dec" / "terrain_avant_apres.jpg"
SCRIPT = ILE.parent / "capture" / "scripts" / "ci_revue_terrain.json"
LACET = {"a": 45, "b": 225}; TANGAGE, HAUT, PORTEE = 30, 30, 170


def vues(quand, ile=None, seulement=None):
    """Images de l'aperçu de l'île de `ile` (par défaut celle-ci), d'après son plan (cache/plan.pkl)."""
    racine = Path(ile).resolve() if ile else ILE; sys.path[:0] = [str(racine), str(racine / "villes"), str(racine / "terrain")]
    import assembler as AS
    import _essai as ES
    AS.R.charger(); P = AS.charger_plan(); sol = AS.surface(P["T"]); IMAGES.mkdir(parents=True, exist_ok=True)
    for i, (_, x, z, cote, _p) in enumerate(VUES):
        if seulement is not None and i not in seulement: continue
        sx, sz = (-1, 1) if cote == "a" else (1, -1); xa, xb = sorted((int(x) - sx * 24, int(x) + sx * PORTEE)); za, zb = sorted((int(z) - sz * 24, int(z) + sz * PORTEE))
        y = float(sol[int(np.floor(z)) + 2048, int(np.floor(x)) + 2048]) + HAUT; sc = ES.scene(P, xa, za, xb, zb, haut=150)
        ES.photo(sc, (x, y, z), LACET[cote], TANGAGE, 960, 540, 70, 1.5, 24).save(IMAGES / ("%s_%d.jpg" % (quand, i)), quality=92); print(quand, i, flush=True)


def planche():
    from PIL import Image, ImageDraw
    sys.path[:0] = [str(ILE)]
    import apercu as AP
    L, H, M = 800, 450, 10; l = [i for i, v in enumerate(VUES) if v[4]]
    im = Image.new("RGB", (2 * L + M, 60 + len(l) * (H + 34)), (24, 24, 26)); d = ImageDraw.Draw(im); f1, f2 = AP.police(26), AP.police(18, False)
    d.text((12, 14), "Terrain, revue du 29/12 : à gauche avant, à droite après (aperçus sans arbres ni fourrés modelés, pas le vrai jeu)", fill=(245, 245, 245), font=f1)
    for k, i in enumerate(l):
        y = 60 + k * (H + 34)
        for c, quand in enumerate(("avant", "apres")):
            f = IMAGES / ("%s_%d.jpg" % (quand, i))
            if f.exists(): im.paste(Image.open(f).resize((L, H)), (c * (L + M), y))
        d.text((8, y + H + 6), VUES[i][0], fill=(235, 235, 235), font=f2)
    im.save(PLANCHE, quality=88); print(PLANCHE, im.size)


def photos():
    """Le script de captures du vrai jeu : chaque vue en deux temps (hauteur fixe, attente du chargement, puis posé à HAUT blocs au-dessus du sol), comme ci_revue_ciel_1.json."""
    import json
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"}, {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]
    for _, x, z, cote, _p in VUES:
        la = LACET[cote]; nom = "ciel_%s%04d_%s%04d_%s" % ("-" if x < 0 else "+", abs(int(x)), "-" if z < 0 else "+", abs(int(z)), cote)
        e += [{"console": "execute in minecraft:overworld run tp @j %.1f 150 %.1f %d %d" % (x, z, la, TANGAGE)}, {"attendre": 150},
              {"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~%d ~ %d %d" % (x, z, HAUT, la, TANGAGE)}, {"attendre": 20},
              {"regard": [la, TANGAGE]}, {"attendre": 14}, {"capture": nom}]
    e += [{"console": "diag etat"}, {"attendre": 40}, {"fin": True}]
    SCRIPT.write_text(json.dumps({"_lisez_moi": ["Terrain, revue du 29/12 : côtes adoucies, presqu'île de la prison, accidents du relief, raccords de matières, bosquets des étendues nues ; puis le Bunker du Pic "
                                                 "enterré dans sa colline (deux vues : côté cour et de derrière), les épaules des chemins, la limite de la neige de Belcourt.",
                                                 "Mêmes endroits et même angle que les photos du juge (ci_revue_ciel_*.json), sur la carte de la Release « carte-ile ».",
                                                 "Écrit par un programme : python outils/ile/terrain/revue.py photos"],
                                  "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": e}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(SCRIPT, len(VUES), "captures")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["vues"]:
        vues(a[1], next((q.split("=", 1)[1] for q in a if q.startswith("ile=")), None), next(([int(k) for k in q.split("=", 1)[1].split(",")] for q in a if q.startswith("seulement=")), None))
    if a[:1] == ["planche"]: planche()
    if a[:1] == ["photos"]: photos()
    if a[:1] == ["mesurer"]:
        d = next((Path(q) for q in a[1:] if not q.startswith("--")), ICI); z = np.load(d / "terrain.npz")
        for l in mesurer({k: z[k] for k in z.files}, "--ou" in a)[0]: print(l)
