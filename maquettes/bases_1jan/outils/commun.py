"""Commun aux maquettes des bases de clan (1/01) : chemins, aperçu, petits textes. Rien ici ne touche au jeu ni à la carte.

Arbres modelés en fond (facultatif, 4 min, jamais dans le dépôt) :
    python modules/monde/outils/rue/fabriquer.py --seulement arbres --sortie CACHE/s/assets/heraliz_decors --apercu CACHE/arbres/assets/heraliz_decors
Images de Minecraft (jamais dans le dépôt) : python outils/ile/images_minecraft.py DOSSIER, puis HZ_MC=DOSSIER (par défaut atelier/b15_visuel/mc/jeu)."""
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
SORTIE = ICI.parent
CACHE = Path(os.environ.get("HZ_CACHE", RACINE / "atelier/cache_bases"))
os.environ.setdefault("NUMBA_CACHE_DIR", str(CACHE / "nb"))
os.environ.setdefault("FILS", "4")
CACHE.mkdir(parents=True, exist_ok=True)
ILE = RACINE / "outils/ile"
sys.path[:0] = [str(RACINE / "maquettes/visuel_23dec/outils"), str(ILE), str(ICI)]
import rendu  # noqa: E402,F401  (celui de ce dépôt, avant que l'aperçu cherche le sien)
from rendu import ressources as _R  # noqa: E402
import apercu as AP  # noqa: E402
import numba  # noqa: E402

numba.set_num_threads(min(numba.config.NUMBA_NUM_THREADS, int(os.environ["FILS"])))
MC = Path(os.environ.get("HZ_MC", RACINE / "atelier/b15_visuel/mc/jeu"))

ARBRES = CACHE / "arbres/assets"


def _pile():
    if AP._pile is None:
        AP._pile = _R.Pile(str(MC), [str(SORTIE / "modeles")] + ([str(ARBRES)] if ARBRES.is_dir() else []))
    return AP._pile


AP.pile = _pile
import blocs as B  # noqa: E402,F401
from volume import Volume  # noqa: E402,F401
from PIL import Image, ImageDraw  # noqa: E402,F401

# la lumière du jour entre dans la case d'une dalle ou d'un escalier, comme dans le jeu (sinon les blocs pleins voisins sortent presque noirs)
_eclairer = AP.Scene.eclairer


def _eclairer_juste(self, *a, **k):
    for i, n in enumerate(self.noms):
        q = n.split("[")[0]
        if q.endswith(("_slab", "_dalle", "_stairs", "_escalier")) and "type=double" not in n:
            self.s_opac[i] = 0
    return _eclairer(self, *a, **k)


AP.Scene.eclairer = _eclairer_juste


# ------------------------------------------------------------------------------------------ grandes portes ouvertes : le cadre seul, battants rentrés dans le mur
def _portes_ouvertes():
    import _portes_apercu as PA
    PA.R = RACINE / PA.R
    d = CACHE / "portes"
    d.mkdir(exist_ok=True)
    for nom, garde in (("large_vehicle_door", {"doorRight": None, "doorLeft": None}), ("qe_containment_door", {"door": None})):
        t, objet, mats = [], "", set()
        for l in (PA.R / (nom + ".obj")).read_text().splitlines():
            if l.startswith("o "):
                objet = l[2:].strip()
            if l.startswith("usemtl"):
                mats.add(l.split()[1])
            if not (objet in garde and l.startswith("f ")):
                t.append(l)
        (d / (nom + "_ouverte.obj")).write_text("\n".join(t))
        PA.P[nom + "_ouverte"] = ({m: PA.T + nom for m in mats | {None}}, *PA.P[nom][1:])
        B.DEFS["heralisz_bunker:" + nom + "_ouverte"] = dict(B.DEFS["heralisz_bunker:" + nom], dur=False)
    q0, r0 = PA.quads, PA.R

    def quads(nom, face, A):
        PA.R = d if nom.endswith("_ouverte") else r0
        try:
            return q0(nom, face, A)
        finally:
            PA.R = r0
    PA.quads = quads


_portes_ouvertes()
# nos propositions de modèles (planche 4), connues des aperçus seulement
for _f in sorted((SORTIE / "modeles/maquette_bases/blockstates").glob("*.json")):
    B.DEFS["maquette_bases:" + _f.stem] = {"p": {"facing": ["north", "east", "south", "west"]}, "lum": 6 if _f.stem == "alarme" else 0, "plein": False, "opaque": False, "dur": False, "be": False}
police = AP.police
FOND, CLAIR, GRIS = (24, 26, 30), (240, 242, 245), (165, 171, 181)
