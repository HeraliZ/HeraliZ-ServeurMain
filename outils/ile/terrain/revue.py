"""Revue du terrain (29/12) : les mesures des deux juges de la carte, refaites sur terrain.npz seul (sans fabriquer l'île), pour compter avant et après chaque passe.

    python terrain/revue.py mesurer [dossier] [--ou]     les chiffres de terrain.npz (ou de dossier/terrain.npz) ; --ou : les dix pires endroits de chaque sorte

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
sys.path[:0] = [str(ICI.parent), str(ICI)]
import cotes as CT  # noqa: E402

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


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["mesurer"]:
        d = next((Path(q) for q in a[1:] if not q.startswith("--")), ICI); z = np.load(d / "terrain.npz")
        for l in mesurer({k: z[k] for k in z.files}, "--ou" in a)[0]: print(l)
