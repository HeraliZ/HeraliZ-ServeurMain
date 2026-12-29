"""Bosquets semés dans les grandes étendues nues (29/12, revue de la carte) : prairies, neige et désert où un joueur à découvert n'avait aucun abri à moins de 40 blocs
(« qu'on se fasse pas tirer dessus à l'autre bout de la map »). Quelques arbres modelés, des fourrés et un rocher par bosquet ; jamais une forêt, jamais une rangée.

    python terrain/bosquets.py semer        après un « assembler.py plan » : écrit terrain/bosquets.json, la liste [x, z, rayon, phase] des bosquets
    python terrain/bosquets.py mesurer      cases découvertes à plus de LOIN blocs d'un abri, arbres et fourrés (avec la liste d'aujourd'hui)

La liste est une donnée : vegetation.py y plante des arbres de l'essence du pays (feuillus et sapins dans les prés, sapins enneigés dans la neige, palmiers et arbres
morts dans le désert) et un rocher, sous_bois.py y met ses fourrés (les 17 modèles existants, aucun identifiant nouveau). terrain.npz ne change pas.
Un abri : un arbre, un fourré, un rocher modelé ou un bâtiment. Un bosquet est tiré au sort parmi les cases à plus de SEUIL blocs de tout abri, puis le suivant parmi
celles qui restent : pas de grille. Jamais sur une voie, une parcelle, un replat de base, une zone d'extraction, ni à moins de VOIE blocs d'une voie ou de BATI blocs
du bâti tenu, ni dans le cercle d'une ville, d'une zone ou d'un hameau (la végétation y est réglée par le lieu) ; à l'aérodrome, on sème au large de la piste, dont
les abords restent dégagés (PISTE blocs). Les chiffres sont comptés hors de ces lieux. Supprimer un bosquet : ôter sa ligne de bosquets.json."""
import json
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
FICHIER = ICI / "bosquets.json"
N, O = 4096, 2048
f32 = np.float32
SEUIL, LOIN = 30.0, 40.0                       # on sème au-delà de SEUIL blocs d'un abri ; on compte les cases au-delà de LOIN
RAYON = (5.5, 10.0)                            # rayon d'un bosquet
VOIE, BATI, PISTE, EAU = 9.0, 14.0, 45.0, 6.0
_CHAMP = None


def champ(liste=None):
    """Densité 0..1 des bosquets (N x N) : 1 au cœur, 0 au bord ; contour irrégulier. Gardée."""
    global _CHAMP
    if _CHAMP is not None and liste is None: return _CHAMP
    A = np.zeros((N, N), f32)
    for x, z, r, g in (json.loads(FICHIER.read_text(encoding="utf8")) if liste is None and FICHIER.exists() else liste or ()):
        k = int(r * 1.5) + 2; i, j = int(z) + O, int(x) + O; s = np.s_[max(0, i - k):i + k + 1, max(0, j - k):j + k + 1]; zz, xx = np.mgrid[s]; a = np.arctan2(zz - i, xx - j)
        rho = np.hypot(zz - i, xx - j) / (r * (1 + 0.28 * np.sin(2 * a + g) + 0.16 * np.sin(3 * a + 2.3 * g))); A[s] = np.maximum(A[s], np.clip(1 - rho * rho, 0, 1))
    if liste is None: _CHAMP = A
    return A


def _plan():
    """Le plan de l'île (occupation du sol) avec les matières d'aujourd'hui, et le module de la végétation."""
    import pickle
    sys.path[:0] = [str(ICI.parent), str(ICI)]
    import assembler as AS
    VE = AS.module(ICI / "vegetation.py", "ile_vegetation"); T = pickle.load(open(ICI.parent / "cache/plan.pkl", "rb"))["T"]; z = np.load(ICI / "terrain.npz")
    for k in ("mat", "bio", "foret", "essence"): T[k] = z[k]
    return T, VE


def abris(T, VE):
    """(distance de chaque case à l'abri le plus proche, nombre d'arbres, de fourrés, de rochers)."""
    from scipy import ndimage as nd
    for k in ("_plantes", "_pris", "_arbres"): T.pop(k, None)
    P = np.asarray(VE.disposer(T)); F = VE.formes(); nom = {}
    for k, l in F["idx"].items():
        for i in np.array(l).ravel().tolist(): nom[int(i)] = k
    n = np.array([nom.get(int(f), nom.get(int(f) - int(f) % 4, "?")) for f in P[:, 2]]); arbre = P[:, 4] == 0; fourre = np.char.startswith(n, "fourre"); rocher = np.char.startswith(n, "rocher")
    a = T["occupe"] == 9; g = arbre | fourre | rocher; a[P[g, 1], P[g, 0]] = True
    return nd.distance_transform_edt(~a).astype(f32), int(arbre.sum()), int(fourre.sum()), int(rocher.sum())


def lieux():
    """Cases où la végétation est réglée par un lieu (cercles des villes, des zones et des hameaux de plan.py) : on n'y sème rien. Sauf l'aérodrome, où l'on sème au large
    de la piste : là, ce sont la piste et ses abords (PISTE blocs autour du bâti tenu) qui restent dégagés."""
    from scipy import ndimage as nd
    import cotes as CT
    import plan as PL
    zz, xx = np.ogrid[-O:O, -O:O]; m = np.zeros((N, N), bool); df = nd.distance_transform_edt(~CT.fixes())
    for q in PL.ZONES + PL.HAMEAUX:
        c = np.hypot(xx - q["x"], zz - q["z"]) < q["r"] + 10; m |= (c & (df < PISTE)) if q.get("id") == "aerodrome" else c
    return m, df


def pays(T):
    """{nom: cases à découvert de ce pays}, hors de l'eau, de tout ce qui est occupé et des lieux."""
    import matieres as MA
    m, b = T["mat"], T["bio"]; terre = (T["eau"] < -90) & (T["occupe"] == 0) & (T["h"] >= 62) & ~lieux()[0]
    return {"prairie": terre & np.isin(m, (MA.HERBE, MA.HERBE_SECHE)), "neige": terre & (m == MA.NEIGE), "désert": terre & np.isin(m, (MA.SABLE, MA.SABLE_TASSE)) & np.isin(b, (8, 9))}


def mesurer(T, VE):
    d, a, f, r = abris(T, VE); l = ["arbres %d, fourrés %d, rochers %d" % (a, f, r)]
    for k, q in pays(T).items(): l.append("%s : %d cases à plus de %d blocs d'un abri (sur %d), au pire %d blocs" % (k, int((q & (d > LOIN)).sum()), LOIN, int(q.sum()), int(d[q].max())))
    return l, d


def semer():
    global _CHAMP
    from scipy import ndimage as nd
    T, VE = _plan(); _CHAMP = np.zeros((N, N), f32)                                                        # on mesure sans les bosquets d'avant
    import sous_bois as SB
    avant, d = mesurer(T, VE); P = pays(T); ou = P["prairie"] | P["neige"] | P["désert"]; oc = T["occupe"]; hf = T["h"].astype(f32) + T["n"].astype(f32) / 8
    df = lieux()[1]
    ok = ou & (nd.distance_transform_edt(oc == 0) > VOIE) & (df > BATI) & (nd.distance_transform_edt(T["eau"] < -90) > EAU) & (nd.uniform_filter(np.hypot(*np.gradient(hf)), 5) < 0.45) & ~SB.replats() & ~SB.extractions()
    g = np.random.default_rng(291230); c = np.flatnonzero(ok & (d > SEUIL)); g.shuffle(c); L = []
    for q in c.tolist():
        i, j = divmod(q, N)
        if d[i, j] <= SEUIL: continue
        r = float(g.uniform(*RAYON)); L.append([j - O, i - O, round(r, 1), round(float(g.uniform(0, 6.28)), 2)])
        s = np.s_[max(0, i - 90):i + 91, max(0, j - 90):j + 91]; a, b = np.mgrid[s]; d[s] = np.minimum(d[s], np.maximum(np.hypot(a - i, b - j) - 0.6 * r, 0))
    FICHIER.write_text("[\n" + ",\n".join(json.dumps(q) for q in L) + "\n]\n", encoding="utf8"); _CHAMP = None
    apres, _ = mesurer(T, VE)
    print("bosquets semés : %d" % len(L)); print("avant :", *avant, sep="\n   "); print("après :", *apres, sep="\n   ")


if __name__ == "__main__":
    sys.path[:0] = [str(ICI.parent), str(ICI)]
    import bosquets as BQ                                                                                  # le même module que celui que lit vegetation.py (champ gardé)
    a = sys.argv[1:]
    if a[:1] == ["semer"]: BQ.semer()
    elif a[:1] == ["mesurer"]:
        for l in BQ.mesurer(*BQ._plan())[0]: print(l)
