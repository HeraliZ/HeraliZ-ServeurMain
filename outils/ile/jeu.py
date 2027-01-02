"""Données du JEU pour la nouvelle île : tout ce que le serveur lit sur la carte, écrit d'un coup à partir du plan, du terrain fini et des bâtiments posés.

  python jeu.py [--poses sorties/poses.json] [--terrain cache/plan.pkl] [--sortie sorties/jeu] [--sans-blocs]
  python jeu.py --apres-regions        après « assembler.py regions » : retire des zones de loot les conteneurs recouverts par autre chose, puis relit l'île (controles.py :
                                       voie du train, routes, salles à carte, entrées des bâtiments) ; une minute, tout est écrit dans controle.txt

Entrées : plan.py (zones, lieux, hameaux), cache/plan.pkl (terrain retouché et poses, écrit par « assembler.py plan » ; à défaut terrain/terrain.npz),
sorties/poses.json (conteneurs et notes des bâtiments), routes/reseau.json (gares, voie du train), donnees/ (noms des conteneurs) et, dans le dépôt, les réglages actuels à reprendre.
Sorties, dans sorties/jeu/ :
  datapacks/heraliz_carte/…, data/heraliz_zones.json      partent AVEC la carte (dossier /carte_nouvelle du serveur, ou archive)
  depot/…                                                 fichiers du dépôt, au même chemin (à copier tels quels le jour de la bascule)
  propositions/…                                          prêt, mais à décider d'abord
  controle.txt, apercu.jpg                                chiffres, défauts trouvés et carte de contrôle
Le dépôt est trouvé tout seul (dossier parent) ; sinon : HERALIZ_DEPOT=<copie du dépôt>.
Relancer après chaque « assembler.py plan » : tout est recalculé, même résultat pour les mêmes entrées. Les points posés sont contrôlés dans les vrais blocs
(assembler.zone) sauf avec --sans-blocs.
"""
import argparse
import json
import math
import os
import pickle
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI / "terrain"), str(ICI / "routes")]
import controles  # noqa: E402
import plan as PLAN  # noqa: E402
import recycleurs  # noqa: E402
from anciennes import greffer as GREFFE  # noqa: E402     villes et villages repris de l'ancienne carte (28/12)
from anciennes import bareme as BAREME  # noqa: E402     conteneurs par lieu avec les bâtiments fabriqués : le barème du butin (29/12)

DEMI, COTE = 2048, 4096
DEPOT = Path(os.environ.get("HERALIZ_DEPOT") or next((q for q in ICI.parents if (q / "serveur/config/heralisz_clans/zones.json").exists()), ICI.parent.parent))
f32 = np.float32
NEIGE = (10, 11)                                   # biomes du froid (snowy_plains, snowy_beach), terrain/matieres.py
VERSION = "ile_24dec"                              # nom du lot de commandes

# ------------------------------------------------------------------------------------------------ choix (à relire ici, rien n'est caché plus bas)
# Part des conteneurs REMPLIS en même temps, par niveau T1 à T6 (chiffre vu en jeu, bêta comprise). Ancienne carte : 42, 25, 24, 25, 27, 16 % de 55 000 conteneurs. La nouvelle
# en a bien moins par bâtiment (6 à 10 dans une maison au lieu de 14 à 19) : il faut en remplir une plus grande part pour trouver autant de choses par maison ; T5 et T6 au plus
# juste (ce sont eux qui font l'économie). Le nombre total reste sous celui de l'ancienne carte (contrôle écrit dans controle.txt).
REMPLIS = {1: 0.60, 2: 0.50, 3: 0.60, 4: 0.55, 5: 0.45, 6: 0.18}
# en pleine nature (petits lieux, plages, bords de route, découvertes) : presque toujours quelque chose dans un contenant T1 à T3, il y en a deux ou trois par endroit
# (24/12, demande du propriétaire : « que tu te balades pas pendant 5 minutes sans jamais rien trouver »)
REMPLIS_NATURE = {1: 0.85, 2: 0.85, 3: 0.80}
NATURE = ("campagne", "plages", "decouvertes")
MARGE_DECOUVERTE = 8
# petites scènes : villes/zz_decouvertes.py (nature), plages.py (échouages), zx_bord_route.py (bord de route). Rangées dans les zones « decouvertes/… » : ce ne sont pas des lieux de butin,
# la borne de départ peut poser un joueur à LOIN_PETITE blocs (ZonesLoot.conteneurPres) et une base se pose à MARGE_DECOUVERTE blocs
PETITES, LOIN_PETITE = ("zz_decouvertes", "plages", "zx_bord_route"), 12
VALEURS = {1: 9, 2: 14, 3: 27, 4: 54, 5: 113, 6: 232}                                                                # hérals par conteneur plein (audit du 23/12, revente à Mila)
ANCIENS = {1: (17587, 7376), 2: (16567, 4078), 3: (11076, 2665), 4: (7402, 1852), 5: (2540, 680), 6: (103, 17)}     # ancienne carte : (conteneurs, remplis à la fois)
# Avec les villes de l'ancienne carte (28/12), leurs maisons ont de nouveau 14 à 19 meubles : on revient au nombre de meubles pleins de l'ancienne carte, à peine plus
# (les petits lieux et la nature sont en plus), sinon l'île donnerait deux fois plus de butin qu'avant.
PLAFOND_ANCIEN = 1.10
QUARTIER = 220                                     # conteneurs par quartier de ville, à peu près
PETITE = 10                                        # zone de loot plus petite : réunie à sa voisine de même niveau
EXTRACTIONS, RAYON_EXTRACTION = 28, 8
VILLE_MAX = 560                                    # une extraction à moins de tant de blocs du centre de chaque ville
LOIN_BUNKER = 180                                  # et jamais à moins de tant de blocs du bord d'un bunker
ARRIVEES = 24
VALEUR_NEUVES = {"vertigny": 3}                    # territoires qui n'existaient pas : leur valeur (villes 2, prison 4, militaire 5)
BORDURE = 4500
MARGE_RADIATION = 26
# zones à effets de l'ancienne carte (data/heraliz_zones.json) : noms, intensités et largeurs de bord gardés
EFFETS = {"radiation": {"nom": "Zone irradiée de Radio", "intensite": 1.0, "bord": 30}, "froid": {"nom": "Île arctique", "intensite": 1.0, "bord": 40}}
# « de », « du », « de la »… de chaque lieu, pour les noms ; None : jamais cité (les deux bunkers ne doivent pas être montrés sur la carte, demande du propriétaire du 17/11)
DE = {"tcherno": "de Bellerive", "port": "de Port-Margot", "valmont": "de Valmont", "marbois": "de Marbois", "belcourt": "de Belcourt", "clairval": "de Clairval",
      "vertigny": "de Vertigny", "gaz": "de Gaz", "mirage": "de Mirage", "aerodrome": "de l'Aérodrome", "base_sentinelle": "de la Base Sentinelle", "silo": "du Silo",
      "prison": "de la Prison", "arctique": None, "radio": "de Radio", "plateforme": None, "labo": None, "phare": "du Phare", "epave": "du Cargo", "bunker_bois": None, "bunker_pic": None,
      "barrage": "du Barrage", "observatoire": "de l'Observatoire", "mine": "de la Mine", "carriere": "de la Carrière", "chateau": "du Château", "camping": "du Camping",
      "ferme_vent": "des Éoliennes", "casse": "de la Casse", "oasis_sud": "de la Petite Oasis", "epave_avion": "de l'Avion", "valdoree": "de Val-Dorée",
      "saint_aubert": "de Saint-Aubert", "les_etangs": "des Étangs", "rochebrune": "de Rochebrune", "fontclaire": "de Fontclaire", "montoire": "de Montoire", "la_combe": "de la Combe",
      "pont_rouge": "de Pont-Rouge", "bois_noir": "de Bois-Noir", "lavandou": "de l'Anse-Claire", "hautecol": "de Hautecol", "rive_est": "de Rive-Est"}
TYPES_LIEUX = {"plateforme": "usine", "labo": "point", "phare": "point", "epave": "point", "barrage": "usine", "observatoire": "point", "mine": "usine", "carriere": "usine",
               "chateau": "point", "camping": "village", "ferme_vent": "usine", "casse": "usine", "oasis_sud": "point", "epave_avion": "point"}
JAMAIS_SUR_LA_CARTE = {"bunker_bois", "bunker_pic"}                        # les mêmes que SECRETS de outils/zones_construction.py
CARDINAUX = ["est", "sud-est", "sud", "sud-ouest", "ouest", "nord-ouest", "nord", "nord-est"]

NIVEAU = re.compile(r"^(?:t|munitions|nourriture|soins)(\d)")
AVIS = []


def avis(t):
    AVIS.append(t)


def liste(v):
    return v if isinstance(v, list) else [v] if v else []


def slug(s):
    s = unicodedata.normalize("NFD", s.replace("œ", "oe").replace("'", "_").replace("’", "_"))
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9_]", "_", "".join(c for c in s if unicodedata.category(c) != "Mn").lower())).strip("_")


def ecrire(f, t):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(t, encoding="utf-8", newline="\n")


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------ entrées
class Ile:
    """Terrain fini, lieux du plan et bâtiments posés."""

    def __init__(self, terrain, poses):
        if terrain.exists() and terrain.suffix == ".pkl":
            self.plan = pickle.load(open(terrain, "rb"))
            T = self.plan["T"]
        else:
            self.plan = None
            z = np.load(ICI / "terrain/terrain.npz")
            T = {k: z[k] for k in z.files}
            T["occupe"] = np.zeros((COTE, COTE), np.uint8)
            avis("terrain sans routes ni bâtiments (cache/plan.pkl absent) : points à revoir")
        self.T = T
        self.poses = json.loads(poses.read_text(encoding="utf-8")) if poses.exists() else []
        self.h = T["h"].astype(f32)
        self.s = self.h + 1 + T["n"].astype(f32) / 8             # dessus du sol, en blocs
        self.eau = T["eau"] > T["h"]
        self.occ = T["occupe"]
        lab, _ = nd.label(~self.eau)
        self.terre = ~self.eau
        t = np.bincount(lab.ravel())
        t[0] = 0
        self.grande = lab == int(np.argmax(t))                      # la grande île ; les ponts ne comptent pas (la prison et l'Arctique sont à part)
        # mer : l'eau reliée au bord du monde par plus large qu'une rivière (un lac relié à la mer par une rivière reste un lac)
        e = np.pad(self.eau[2::4, 2::4], 8, constant_values=True)
        mer, _ = nd.label(nd.binary_erosion(e, iterations=4))
        bords = np.unique(np.concatenate([mer[5], mer[-6], mer[:, 5], mer[:, -6]]))
        large = nd.binary_dilation(np.isin(mer, bords[bords > 0]), iterations=6)[8:-8, 8:-8]
        self.mer = np.repeat(np.repeat(large, 4, 0), 4, 1) & self.eau
        GREFFE.recentrer()                                              # villes et villages repris de l'ancienne carte : leur vraie place, pour tout ce qui suit
        self.lieux = [dict(z, sorte="zone") for z in PLAN.ZONES] + [dict(z, sorte="lieu") for z in PLAN.LIEUX] + [dict(z, sorte="hameau") for z in PLAN.HAMEAUX]
        # hameaux et petits lieux : leur vraie place, là où les bâtiments ont été posés (le plan ne donne qu'une idée)
        for q in self.lieux:
            if q["sorte"] == "zone":
                continue
            c = [(p["x"] + p["taille"][0] / 2, p["z"] + p["taille"][2] / 2) for p in self.poses if p["taille"][0] and p["zone"] == q["id"] and p["ville"] not in PETITES]      # une scène de bord de route avait déplacé le Barrage de 60 blocs (26/12)
            if len(c) >= (4 if q["sorte"] == "hameau" else 1):
                c = np.array(c)
                m = np.median(c, 0)
                q["x"], q["z"] = int(round(m[0])), int(round(m[1]))
                q["r"] = int(min(q["r"] * 1.5, max(q["r"] * 0.6, np.percentile(np.hypot(*(c - m).T), 90) + 14)))
        self.par = {q["id"]: q for q in self.lieux}

    @staticmethod
    def i(x, z):
        """Indice [ligne, colonne] du bloc (x, z)."""
        return min(COTE - 1, max(0, int(math.floor(z)) + DEMI)), min(COTE - 1, max(0, int(math.floor(x)) + DEMI))

    def sol(self, x, z):
        """Hauteur des pieds sur le terrain en (x, z), au huitième de bloc."""
        return float(self.s[self.i(x, z)])

    def biome(self, x, z):
        return int(self.T["bio"][self.i(x, z)])

    def lieu(self, x, z, marge=1.15, plus=10):
        """Lieu du plan qui contient ce point (le plus serré s'il y en a plusieurs), ou None."""
        best = None
        for q in self.lieux:
            d = math.hypot(x - q["x"], z - q["z"]) / (q["r"] * marge + plus)
            if d < 1 and (best is None or d < best[0]):
                best = (d, q)
        return best and best[1]

    def proche(self, x, z, garde=None):
        return min((q for q in self.lieux if garde is None or garde(q)), key=lambda q: math.hypot(x - q["x"], z - q["z"]) - q["r"])

    def conteneurs(self):
        """[(x, y, z, nom, pose)] de tous les bâtiments et aménagements."""
        for p in self.poses:
            for x, y, z, n in p["loot"]:
                yield int(x), int(y), int(z), n, p


def cardinal(dx, dz):
    return CARDINAUX[int(round(math.atan2(dz, dx) / (math.pi / 4))) % 8]


# ------------------------------------------------------------------------------------------------ 1. zones de loot
def quartiers(pts, k, graine=0):
    """k-moyennes sur (x, z), départ écarté (toujours le même) -> étiquette de chaque point, centres."""
    pts = np.asarray(pts, float)
    alea = np.random.default_rng(graine)
    c = [pts[np.argmin(np.hypot(*(pts - pts.mean(0)).T))]]
    while len(c) < k:
        d = np.min([np.hypot(*(pts - q).T) for q in c], 0)
        c.append(pts[int(np.argmax(d + alea.random(len(d)) * 1e-3))])
    c = np.array(c)
    for _ in range(30):
        e = np.argmin(np.hypot(pts[:, None, 0] - c[None, :, 0], pts[:, None, 1] - c[None, :, 1]), 1)
        n = np.array([pts[e == i].mean(0) if (e == i).any() else c[i] for i in range(len(c))])
        if np.allclose(n, c):
            break
        c = n
    return e, c


def noms_quartiers(centres, q):
    """« centre », « nord », « sud-est »… : un nom par quartier, jamais deux fois le même."""
    out, pris = [], Counter()
    m = np.array([[q["x"], q["z"]]])
    d = np.hypot(*(centres - m).T)
    for i, c in enumerate(centres):
        n = "centre" if d[i] < 0.28 * q["r"] and "centre" not in pris else cardinal(c[0] - q["x"], c[1] - q["z"])
        pris[n] += 1
        out.append(n if pris[n] == 1 else "%s %d" % (n, pris[n]))
    return out


def zones_de_loot(I, reglages):
    """Un fichier par quartier et par niveau. Un quartier vidé se remplit chez lui (4 à 6 minutes plus tard, ailleurs dans le même quartier) ; à partir du T4, une seule zone par lieu :
    camper une pièce ne la remplit pas plus vite. Campagne : par grands secteurs ; les surprises (gros niveau dans un petit lieu) sont réunies par secteur, pour qu'une promenade en
    croise toujours une quelque part, jamais au même endroit."""
    connus = set(json.loads((ICI / "donnees/conteneurs.json").read_text(encoding="utf-8")))
    f = ICI / "donnees/meubles_fouillables.json"
    connus |= set(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else set()
    par, vus, inconnus = defaultdict(list), {}, Counter()
    for x, y, z, n, p in I.conteneurs():
        m = NIVEAU.match(n)
        if n not in connus or not m:
            inconnus[n] += 1
            continue
        if (x, y, z) in vus:
            avis("deux conteneurs à la même place %s : %s et %s (%s)" % ((x, y, z), vus[x, y, z], n, p["nom"]))
            continue
        vus[x, y, z] = n
        q = (I.par.get(p["nom"]) if p["nom"].startswith("bunker_") else None) or I.lieu(x, z)      # un bunker garde tous ses conteneurs : il dépasse de son cercle (26/12, la moitié allait à la campagne)
        if p["ville"] in PETITES:                                   # une petite scène n'est jamais à une ville : sa marge de 80 blocs mangeait la place des bases (26/12 : 0,6 km²)
            q = None
        if q is None:                                               # campagne : neuf secteurs, la plage à part
            i, j = I.i(x, z)
            plage = I.mer[max(0, i - 22):i + 23, max(0, j - 22):j + 23].any() and I.s[i, j] < 68
            s = "%s_%s" % (("ouest", "centre", "est")[min(2, (x + DEMI) * 3 // COTE)], ("nord", "milieu", "sud")[min(2, (z + DEMI) * 3 // COTE)])
            cle = ("decouvertes" if p["ville"] in PETITES else "plages" if plage else "campagne", s)
        else:
            cle = (q["id"], "")
        par[cle].append((x, y, z, n, int(m[1])))
    for n, k in inconnus.most_common(20):
        avis("conteneur inconnu de HeraliZ Loot, laissé hors des zones : %s (%d)" % (n, k))
    zones = []                                                      # (dossier, nom de fichier, nom affiché, niveau, [conteneurs])
    for (lieu, sect), l in sorted(par.items()):
        q = I.par.get(lieu)
        titre = q["nom"] if q else {"plages": "Plages", "campagne": "Campagne", "decouvertes": "Nature"}[lieu] + " " + sect.replace("_", ", ")
        niveaux = np.array([c[4] for c in l])
        bas = [c for c in l if c[4] <= 3]
        k = max(1, min(8, round(len(bas) / QUARTIER))) if q else 1
        etiq = {}
        if k > 1:
            e, c = quartiers([(a[0], a[2]) for a in bas], k)
            noms = noms_quartiers(c, q)
            etiq = {a[:3]: noms[i] for a, i in zip(bas, e)}
            centres = dict(zip(noms, c))
        for niv in sorted(set(niveaux.tolist())):
            groupes = defaultdict(list)
            for c_ in l:
                if c_[4] == niv:
                    groupes[etiq.get(c_[:3], "") if niv <= 3 else ""].append(c_)
            while len(groupes) > 1:                                 # quartier trop maigre à ce niveau : réuni au plus proche
                petit = min(groupes, key=lambda g: len(groupes[g]))
                if len(groupes[petit]) >= PETITE:
                    break
                r = groupes.pop(petit)
                a = np.mean([(c_[0], c_[2]) for c_ in r], 0)
                groupes[min(groupes, key=lambda g: np.hypot(*(centres[g] - a)))] += r
            for g, r in sorted(groupes.items()):
                nom = titre + (", " + g if g else "") + " - T%d" % niv
                zones.append((lieu, "_".join(x_ for x_ in (sect, slug(g), "t%d" % niv) if x_), nom, niv, sorted(r)))
    # part d'actifs : la part voulue en jeu, divisée par les facteurs que le serveur applique ensuite ; les conteneurs des salles à carte sortent de la rotation (Bunker les remplit)
    n, dans_salle = Counter(), Counter()
    boites = [[s["boite"][k] + (p["x"], p["y"], p["z"])[k % 3] for k in range(6)] for p in I.poses for s in liste(p["notes"].get("salle")) if "boite" in s]
    for _, _, _, niv, r in zones:
        n[niv] += len(r)
        dans_salle[niv] += sum(any(b[0] <= c[0] <= b[3] and b[1] <= c[1] <= b[4] and b[2] <= c[2] <= b[5] for b in boites) for c in r)
    parts = {}
    reprises = any(p["nom"].startswith(("ancienne_", "ancien_")) and p["loot"] for p in I.poses)      # villes entières ou bâtiments un par un : leurs meubles d'origine
    for niv in range(1, 7):
        vu = REMPLIS[niv]
        m = max(1, n[niv] - dans_salle[niv])
        if m * vu > ANCIENS[niv][1] * (1.0 if niv >= 5 else PLAFOND_ANCIEN) and (niv >= 5 or reprises):      # gros niveaux : jamais plus de conteneurs pleins à la fois qu'avant ; avec les anciennes villes, aucun niveau
            vu = ANCIENS[niv][1] * (1.0 if niv >= 5 else PLAFOND_ANCIEN) / m
        parts[niv] = min(1.0, vu / (reglages["facteurs"][niv - 1] * reglages["beta"]))
    # barème par lieu (29/12) : les anciens bâtiments gardent tous leurs meubles ; un lieu qui a ainsi plus de conteneurs qu'avec ses bâtiments fabriqués en remplit
    # moins à la fois, pour ne pas donner plus qu'avant. Aucun conteneur n'est retiré, aucun bâtiment vidé.
    bareme, ici, ramenes, moins = (BAREME.lire() if reprises else {}), Counter(), [], 0.0
    for d, _, _, niv, r in zones:
        ici[d, niv] += len(r)
    avec = {q["id"] for q in (I.lieu(p["x"] + p["taille"][0] // 2, p["z"] + p["taille"][2] // 2) for p in I.poses if p["nom"].startswith("ancien_")) if q}      # seulement les lieux qui ont des anciens bâtiments

    def frein(d, niv):
        b = bareme.get(d) if d in avec else None
        return min(1.0, max(b[niv - 1], 10) * PLAFOND_ANCIEN / ici[d, niv]) if b and niv <= 5 and ici[d, niv] else 1.0

    def part(d, niv):
        return min(1.0, REMPLIS_NATURE[niv] / (reglages["facteurs"][niv - 1] * reglages["beta"])) if d in NATURE and niv in REMPLIS_NATURE else parts[niv] * frein(d, niv)
    for (d, niv), k in sorted(ici.items()):
        if frein(d, niv) < 1:
            ramenes.append("%s T%d ×%.2f" % (d, niv, frein(d, niv)))
            moins += VALEURS[niv] * k * min(1.0, parts[niv] * reglages["facteurs"][niv - 1] * reglages["beta"]) * (1 - frein(d, niv))
    pack = {"%s/%s" % (d, f_): {"nom": nom, "actifs": round(part(d, niv), 3), "conteneurs": [[x, y, z, c] for x, y, z, c, _ in r]} for d, f_, nom, niv, r in zones}
    bilan = ["Zones de loot : %d, conteneurs : %d" % (len(pack), sum(n.values()))]
    stock = 0
    for niv in range(1, 7):
        e = min(1.0, parts[niv] * reglages["facteurs"][niv - 1] * reglages["beta"])
        nat = sum(len(r) for d, _, _, k, r in zones if k == niv and d in NATURE and niv in REMPLIS_NATURE)      # nature : plus souvent remplie
        stock += VALEURS[niv] * ((n[niv] - dans_salle[niv] - nat) * e + nat * REMPLIS_NATURE.get(niv, e))
        bilan.append("  T%d : %5d conteneurs, %4.0f %% remplis à la fois = %5d (ancienne carte : %5d conteneurs, %5d remplis) ; « actifs » du fichier %.3f"
                     % (niv, n[niv] - dans_salle[niv], 100 * e, round((n[niv] - dans_salle[niv]) * e), *ANCIENS[niv], parts[niv]))
    stock -= moins
    if ramenes:
        bilan.append("  lieux ramenés à leur barème (moins de conteneurs remplis à la fois, aucun retiré) : " + ", ".join(ramenes))
    bilan.append("  dans les salles à carte (à part, remplies par leur carte) : %s ; loot disponible à un instant : environ %d 000 hérals (ancienne carte : 377 000)"
                 % (", ".join("T%d %d" % (k, v) for k, v in sorted(dans_salle.items()) if v) or "aucun", round(stock / 1000)))
    # T6 ailleurs que dans les salles à carte et les labos : décision du 24/12, environ 70 au plus (les autres seraient presque toujours vides)
    ailleurs = Counter(p["nom"] for x, y, z, c, p in I.conteneurs() if c[:c.find("_")].endswith("6") and "labo" not in p["nom"]
                       and not any(b[0] <= x <= b[3] and b[1] <= y <= b[4] and b[2] <= z <= b[5] for b in boites))
    bilan.append("  T6 hors salles à carte et labos : %d (70 voulus) : %s" % (sum(ailleurs.values()), ", ".join("%s %d" % q for q in ailleurs.most_common(12))))
    return pack, bilan


def reglages_du_loot(texte):
    """(facteurs, bêta) du fichier heraliz_loot-server.toml et son texte, parts par niveau rendues au pack de la carte."""
    import tomllib
    d = tomllib.loads(texte)
    r = {"facteurs": d["rotation"]["facteurs_actifs"], "beta": d["beta"]["conteneurs_remplis"] if d["beta"]["actif"] else 1.0}
    neuf = re.sub(r"(\n\t#17/11 \(demande du propriétaire, carte en île\)[^\n]*\n\t#[^\n]*)?\n\tparts_par_niveau = \[[^\]]*\]",
                  "\n\t#24/12 (nouvelle île) : -1 partout : la part de chaque niveau est écrite dans les zones de loot de la carte (jeu.py, REMPLIS).\n"
                  "\tparts_par_niveau = [-1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0]", texte, count=1)
    assert tomllib.loads(neuf)["rotation"]["parts_par_niveau"] == [-1.0] * 7
    return r, neuf


# ------------------------------------------------------------------------------------------------ 2. zones à effets, contours
def contour(m, pas):
    """Contour extérieur du plus gros morceau d'un masque (cases de `pas` blocs, coin du monde en -2048) : liste de points (x, z) serrés, dans l'ordre."""
    lab, n = nd.label(m)
    if n == 0:
        return np.zeros((0, 2))
    t = np.bincount(lab.ravel())
    t[0] = 0
    g = nd.binary_fill_holes(np.pad(lab == int(np.argmax(t)), 1))
    # suivi du bord : arêtes entre une case pleine et une vide, mises bout à bout (l'intérieur à droite)
    suite = {}
    zz, xx = np.nonzero(g)
    for z, x in zip(zz.tolist(), xx.tolist()):
        if not g[z - 1, x]:
            suite.setdefault((x, z), []).append((x + 1, z))
        if not g[z, x + 1]:
            suite.setdefault((x + 1, z), []).append((x + 1, z + 1))
        if not g[z + 1, x]:
            suite.setdefault((x + 1, z + 1), []).append((x, z + 1))
        if not g[z, x - 1]:
            suite.setdefault((x, z + 1), []).append((x, z))
    p = d = min(suite)
    out = []
    while True:
        out.append(p)
        p = suite[p].pop()
        if p == d:
            break
    return (np.array(out, float) - 1) * pas - DEMI


def adoucir(c, sigma, n):
    """Contour lissé (moyenne glissante, `sigma` en blocs de longueur) et réduit à `n` points régulièrement espacés."""
    d = np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    k = 1024
    u = np.linspace(0, s[-1], k, endpoint=False)
    f = np.vstack([c, c[:1]])
    p = np.stack([np.interp(u, s, f[:, 0]), np.interp(u, s, f[:, 1])], 1)
    p = nd.gaussian_filter1d(p, sigma * k / s[-1], axis=0, mode="wrap")
    return p[(np.arange(n) * k // n)]


def dans(poly, x, z):
    """Points dans le polygone et distance au bord (tableaux)."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    ded, best = np.zeros(x.shape, bool), np.full(x.shape, 1e18)
    p = np.asarray(poly, float)
    for (xi, zi), (xj, zj) in zip(p, np.roll(p, 1, 0)):
        c = (zi > z) != (zj > z)
        with np.errstate(divide="ignore", invalid="ignore"):
            ded ^= c & (x < (xj - xi) * (z - zi) / (zj - zi if zj != zi else 1e-9) + xi)
        dx, dz = xi - xj, zi - zj
        l2 = dx * dx + dz * dz
        t = np.clip(((x - xj) * dx + (z - zj) * dz) / l2, 0, 1) if l2 else 0
        best = np.minimum(best, (xj + t * dx - x) ** 2 + (zj + t * dz - z) ** 2)
    return ded, np.sqrt(best)


def zones_a_effets(I):
    """Radiation autour de Radio et froid sur l'île arctique : même genre, même intensité, même largeur de bord que l'ancienne carte (EFFETS), contours neufs."""
    pas, reg = 4, EFFETS
    # radiation : tout ce qui est bâti dans la zone, agrandi, arrondi ; jamais plus loin que le rayon du lieu (la gare et la route restent propres)
    q = PLAN.ZONE["radio"]
    zz, xx = np.mgrid[0:COTE // pas, 0:COTE // pas]
    X, Z = xx * pas - DEMI + pas / 2, zz * pas - DEMI + pas / 2
    d = np.hypot(X - q["x"], Z - q["z"])
    bati = np.zeros(X.shape, bool)
    for p in I.poses:
        if p["zone"] == "radio" and p["taille"][0]:
            a, b = (p["z"] + DEMI) // pas, (p["x"] + DEMI) // pas
            bati[a:a + p["taille"][2] // pas + 1, b:b + p["taille"][0] // pas + 1] = True
    for nom, x0, z0, F in GREFFE.masques():                          # l'ancienne Radio reprise : tout ce qui est posé
        if nom == "radio":
            zz2, xx2 = np.nonzero(F)
            bati[(zz2 + z0 + DEMI) // pas, (xx2 + x0 + DEMI) // pas] = True
    alea = np.random.default_rng(7)
    ang = np.arctan2(Z - q["z"], X - q["x"])
    onde = sum(a * np.sin(k * ang + f) for k, a, f in zip((2, 3, 5), (14, 11, 7), alea.random(3) * 6.28))
    m = d < q["r"] * 0.80 + onde
    if bati.sum() > 40:
        m |= nd.binary_closing(nd.binary_dilation(bati, iterations=MARGE_RADIATION // pas), iterations=10)
    m &= d < q["r"] * 0.97
    gare = next((g for g in I.reseau.get("gares", []) if g["nom"] == "Radio"), None)
    if gare:
        m &= np.hypot(X - gare["x"], Z - gare["z"]) > 60 + reg["radiation"]["bord"]
    radiation = adoucir(contour(m, pas), 26, 36)
    # froid : la terre enneigée du nord, un peu d'eau autour ; le bord (dégradé) ne touche pas la grande île
    # (Belcourt et la gare de montagne, enneigés mais sur la grande île, restent sans danger : ce sont des lieux de débutants)
    neige = np.isin(I.T["bio"][::pas, ::pas], NEIGE) & I.terre[::pas, ::pas] & ~I.grande[::pas, ::pas]
    loin = nd.distance_transform_edt(~nd.binary_erosion(I.grande[::pas, ::pas], iterations=2)) * pas
    marge = 26
    m = nd.binary_closing(np.pad(nd.binary_dilation(neige, iterations=marge // pas), 24), iterations=20)[24:-24, 24:-24]
    m &= loin > reg["froid"]["bord"] + 12
    froid = adoucir(contour(m, pas), 34, 72)
    out = []
    for genre, p in (("radiation", radiation), ("froid", froid)):
        out.append({"nom": reg[genre]["nom"], "genre": genre, "points": [[int(round(a)), int(round(b))] for a, b in p], "intensite": reg[genre]["intensite"], "bord": reg[genre]["bord"]})
    # contrôle : tout l'Arctique est dans le froid, tout Radio dans la radiation, rien d'autre
    e, _ = dans(froid, X[neige], Z[neige])
    if e.mean() < 0.985:
        avis("zone de froid : %.1f %% de la terre enneigée est dehors" % (100 - 100 * e.mean()))
    return out


def nappe_de_gaz(I):
    """Proposition (pas dans le fichier de la carte : l'ancienne n'avait pas de gaz) : nappe sur les cuves de la raffinerie."""
    q = PLAN.ZONE["gaz"]
    pts = [(p["x"] + p["taille"][0] / 2, p["z"] + p["taille"][2] / 2) for p in I.poses if p["zone"] == "gaz" and re.search("cuve|sphere|torchere|unite|colonne|reservoir|gaz_", p["nom"])]
    c = np.mean(pts, 0) if pts else np.array([q["x"], q["z"]], float)
    a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    r = 0.42 * q["r"] * (1 + 0.13 * np.sin(2 * a + 1) + 0.09 * np.sin(3 * a + 2))
    return {"nom": "Nappe de gaz de la raffinerie", "genre": "gaz", "points": [[int(round(c[0] + b * math.cos(t))), int(round(c[1] + 0.8 * b * math.sin(t)))] for t, b in zip(a, r)], "intensite": 1.0, "bord": 25}


# ------------------------------------------------------------------------------------------------ 3. vrais blocs (contrôle des points)
class Blocs:
    """Blocs finis (terrain, routes, bâtiments, végétation) de petits carrés de l'île, faits par l'assembleur et gardés."""

    def __init__(self, I, actif=True):
        self.I, self.a, self.vus = I, None, {}
        if actif and I.plan is not None:
            import assembler
            import blocs
            self.a, self.b = assembler, blocs
            assembler.charger_plan()
            assembler._PLAN["T"] = I.T                                # le même terrain que nous : nos clairières y sont
            n = len(blocs.NOMS)
            self.dur = np.zeros(n, bool)
            self._classer(0)

    def _classer(self, debut):
        b = self.b
        d = np.zeros(len(b.NOMS), bool)
        d[:len(self.dur)] = self.dur[:len(d)] if debut else False
        for i in range(max(2, debut), len(b.NOMS)):
            n = b.base(i)
            c = n.split(":")[1]
            # une couche de sol arrête les pieds : des programmes de bâtiments la disent « pas dure » pour leur propre contrôle de passage (warps du 24/12 posés dans l'herbe)
            d[i] = c.startswith("couche_") or b.DEFS[n]["dur"] and not re.search(r"palme|palmier_coeur|palmier_jeune|_carpet|_sign|_button|torch|jonchee|papiers|tache_|toile_|guirlande|rail$", c)
        self.dur = d

    def carre(self, x, z, r):
        """(tableau de blocs [y + 64, z, x] du carré de côté 2 r + 1 centré en (x, z), même carré : solide ?)."""
        c = (x, z, r)
        if c not in self.vus:
            A, _ = self.a.zone(self.a._PLAN, x - r, z - r, 2 * r + 1, 2 * r + 1)
            if len(self.b.NOMS) > len(self.dur):
                self._classer(len(self.dur))
            self.vus[c] = (A, self.dur[A])
        return self.vus[c]

    def porte(self, i):
        """Ce bloc porte-t-il un joueur ? Sol en couches, bloc plein, dalle, marche ; jamais une échelle, un pneu ni un garde-corps."""
        if i <= 1:
            return False
        n = self.b.base(int(i))
        return bool(re.search(r":couche_|_slab$|_dalle$|_stairs$|_escalier$", n)) or self.b.DEFS[n]["plein"] and not n.endswith(":pneu")

    def vide(self, x, y, z):
        """La case est-elle vraiment vide (0 : jamais écrite, 1 : air, ou une herbe qui s'efface) ? Une touffe dans sa couche ne se remplace pas (drapeau de Vertigny refusé le 24/12)."""
        if self.a is None:
            return True
        i = int(self.carre(x, z, 3)[0][y + 64, 3, 3])
        return i <= 1 or self.b.base(i) in ("minecraft:grass", "minecraft:fern", "minecraft:dead_bush")

    def appui(self, x, y, z):
        """Le bloc du dessous porte-t-il ? (une cour d'entrée de métro est creusée sous le niveau du terrain : drapeau de Vertigny refusé le 24/12)"""
        return self.a is None or self.porte(self.carre(x, z, 3)[0][y + 63, 3, 3])

    def degage(self, x, z, r, ecart=1.3, haut=40, part_ciel=0.94):
        """Un cercle dégagé autour de (x, z) : sol presque plat, sec, rien de solide au-dessus. Renvoie "" ou ce qui gêne."""
        if self.a is None:
            return ""
        A, D = self.carre(x, z, r + 1)
        I = self.I
        zz, xx = np.mgrid[-r - 1:r + 2, -r - 1:r + 2]
        m = np.hypot(xx, zz) <= r + 0.5
        i, j = I.i(x, z)
        S = I.s[i - r - 1:i + r + 2, j - r - 1:j + r + 2]
        if I.eau[i - r - 1:i + r + 2, j - r - 1:j + r + 2][m].any():
            return "eau"
        if np.ptp(S[m]) > ecart:
            return "pente de %.1f blocs" % np.ptp(S[m])
        y = np.ceil(S).astype(int) + 64                             # première case au-dessus du sol
        libre = np.ones(m.shape, bool)
        for k in range(haut):
            q = np.clip(y + k, 0, 383)
            libre &= ~np.take_along_axis(D, q[None], 0)[0]
        if not libre[r + 1 - 2:r + 1 + 3, r + 1 - 2:r + 1 + 3].all():
            return "centre pas libre"
        if libre[m].mean() < part_ciel:
            return "%.0f %% du ciel bouché" % (100 - 100 * libre[m].mean())
        return ""


# ------------------------------------------------------------------------------------------------ 4. territoires, drapeaux
def territoires(I, anciens):
    """zones.json des clans : mêmes identifiants, noms et valeurs ; centres et rayons du plan. Les zones neuves s'ajoutent à la fin."""
    out, par = [], {z["id"]: z for z in anciens}
    for id_ in [z["id"] for z in anciens] + [z["id"] for z in PLAN.ZONES if z["id"] not in par]:
        q = PLAN.ZONE.get(id_)
        if q is None:
            avis("territoire %s : plus de zone de ce nom dans le plan, retiré" % id_)
            continue
        a = par.get(id_, {})
        if a and a["nom"] != q["nom"]:
            avis("territoire %s : nom « %s » gardé (plan : « %s »)" % (id_, a["nom"], q["nom"]))
        z = {"id": id_, "nom": a.get("nom", q["nom"]), "x": q["x"], "z": q["z"], "rayon": int(round(q["r"] / 10) * 10), "valeur": a.get("valeur", VALEUR_NEUVES.get(id_, 2)), "drapeau": None, "centreFixe": True}
        for k, v in a.items():
            z.setdefault(k, v)                                      # réglages à la main (demiHauteur, difficulte) gardés
        out.append(z)
    return out


def place_du_drapeau(I, B, q):
    """Un endroit dégagé près du centre du lieu : place, pelouse ou cour, jamais la chaussée, un bâtiment ni une pente ; tourné vers le centre."""
    ci, cj = I.i(q["x"], q["z"])
    R = min(70, int(q["r"] * 0.4))
    zz, xx = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.hypot(xx, zz)
    a, b = slice(ci - R, ci + R + 1), slice(cj - R, cj + R + 1)
    occ = I.occ[a, b]
    S = I.s[a, b]
    plat = nd.maximum_filter(S, 5) - nd.minimum_filter(S, 5)
    bati = nd.binary_dilation(np.isin(occ, (9,)), iterations=3)
    route = nd.binary_dilation(np.isin(occ, (1, 4, 5)), iterations=2)
    ok = (d <= R) & ~I.eau[a, b] & ~bati & ~route & (plat <= 0.5)
    n = I.T["n"][a, b]
    note = d + 10 * plat + 40 * ((n > 0) & (n < 7))                 # sur une couche fine, le mât flotterait un peu : seulement s'il n'y a rien d'autre
    for k in np.argsort(np.where(ok, note, 1e9), axis=None)[:4000:7]:
        i, j = divmod(int(k), 2 * R + 1)
        if not ok[i, j]:
            break
        x, z = q["x"] + int(xx[i, j]), q["z"] + int(zz[i, j])
        y = int(math.floor(I.s[I.i(x, z)] + 0.999))
        if not B.degage(x, z, 2, 0.6, 14, 0.99) and B.vide(x, y, z) and B.appui(x, y, z):
            c = ("est" if x < q["x"] else "ouest") if abs(x - q["x"]) > abs(z - q["z"]) else ("sud" if z < q["z"] else "nord")
            return x, y, z, c
    avis("drapeau %s : aucun endroit dégagé près du centre, posé au centre" % q["id"])
    return q["x"], int(math.ceil(I.sol(q["x"], q["z"]))), q["z"], "sud"


# ------------------------------------------------------------------------------------------------ 5. extractions
def loin_des_lieux(I, X, Z, zone, autres, radio):
    """Vrai là où l'on est à `zone` blocs du bord des grandes zones, à `autres` des petits lieux (LOIN_BUNKER des bunkers : on n'en sort pas les T6 et le coffre T7 en dix
    secondes de course), hors de la radiation."""
    ok = np.ones(X.shape, bool)
    for q in I.lieux:
        ok &= np.hypot(X - q["x"], Z - q["z"]) > q["r"] + (zone if q["sorte"] == "zone" else LOIN_BUNKER if q.get("genre") == "bunker" else autres)
    e, d = dans(radio, X, Z)
    return ok & ~e & (d > 60)


LOIN_TERRAIN = 60                                     # une extraction ou une arrivée ne se met jamais à moins de ça d'un terrain de clan (02/01)


def terrains_de_clan():
    """Milieux (x, z) des terrains de clan de donnees/terrains.json (villes/zx_terrains.py)."""
    f = ICI / "donnees/terrains.json"
    return [(t["x"], t["z"]) for t in json.loads(f.read_text(encoding="utf-8"))["terrains"]] if f.exists() else []


def bord_des_terrains(X, Z):
    """Distance de chaque point au bord du terrain de clan de 31 × 31 le plus proche ; très loin s'il n'y en a pas."""
    d = np.full(X.shape, 1e9, f32)
    for x, z in terrains_de_clan():
        d = np.minimum(d, np.hypot(np.maximum(np.abs(X - x) - 15, 0), np.maximum(np.abs(Z - z) - 15, 0)))
    return d


def clairiere(I, x, z, r=10, bord=6):
    """Pas d'arbre à moins de r blocs de (x, z), et de moins en moins de forêt en approchant : l'herbe reste. Écrit dans le terrain du plan, donc dans les régions (main() le range)."""
    i, j = I.i(x, z)
    m = r + bord
    a, b = slice(max(0, i - m), i + m + 1), slice(max(0, j - m), j + m + 1)
    f = I.T["foret"][a, b]
    zz, xx = np.mgrid[a.start:a.start + f.shape[0], b.start:b.start + f.shape[1]]
    f[...] = f * np.clip((np.hypot(zz - i, xx - j) - r) / bord, 0, 1)
    I.clairieres = getattr(I, "clairieres", 0) + 1


def extractions(I, B, radio):
    """Points à ciel ouvert, plats, secs, loin des villes et des bâtiments, jamais en Arctique, étalés au mieux sur la grande île."""
    pas = 6
    zz, xx = np.mgrid[pas // 2:COTE:pas, pas // 2:COTE:pas]
    X, Z = xx - DEMI, zz - DEMI
    R = RAYON_EXTRACTION + 1
    plat = (nd.maximum_filter(I.s, 2 * R + 1) - nd.minimum_filter(I.s, 2 * R + 1))[zz, xx]
    sec = nd.distance_transform_edt(~I.eau)[zz, xx]
    libre = nd.distance_transform_edt(I.occ == 0)[zz, xx]
    foret = nd.uniform_filter(I.T["foret"].astype(f32), 21)[zz, xx] / 255
    terrain = bord_des_terrains(X, Z) > LOIN_TERRAIN + R + 2            # les terrains de clan sont posés avant : l'extraction s'en écarte
    base = I.grande[zz, xx] & (sec > R + 2) & (libre > R + 6) & (np.abs(X) < 1880) & (np.abs(Z) < 1880) & terrain
    ok = base & (plat <= 3.2) & ~np.isin(I.T["bio"][zz, xx], NEIGE) & (foret < 0.45) & loin_des_lieux(I, X, Z, 110, 45, radio)
    # montagnes du nord-ouest : rien d'aussi plat ; là où la meilleure place serait à plus de 380 blocs, une pente un peu plus forte ou enneigée est admise
    vide = nd.distance_transform_edt(~ok) * pas > 380 if ok.any() else ~ok
    pire = base & vide & (plat <= 5.4) & (foret < 0.85) & loin_des_lieux(I, X, Z, 80, 40, radio)
    cout = np.where(pire, 150, 0) + np.minimum(plat, 6) * 45 + foret * 80
    ok |= pire
    c = np.stack([X[ok], Z[ok]], 1).astype(float)
    cout = cout[ok]
    if len(c) < EXTRACTIONS:
        avis("extractions : seulement %d places possibles" % len(c))
    # étalement : on part d'un bon endroit, puis toujours le plus loin des zones déjà prises (à qualité égale) ; ensuite chacune se recentre dans son secteur
    alea = np.random.default_rng(3)
    best = None
    for essai in range(24):
        pris = [int(alea.integers(len(c)))]
        d = np.hypot(*(c - c[pris[0]]).T)
        while len(pris) < EXTRACTIONS:
            k = int(np.argmax(d - cout * 0.6))
            pris.append(k)
            d = np.minimum(d, np.hypot(*(c - c[k]).T))
        q = c[pris]
        dm = np.hypot(q[:, None, 0] - q[None, :, 0], q[:, None, 1] - q[None, :, 1]) + np.eye(len(q)) * 1e9
        note = dm.min(), -d.mean()
        if best is None or note > best[0]:
            best = (note, pris)
    for k in best[1]:
        clairiere(I, *c[k])
    out = []
    for k in best[1]:
        # autour du point choisi, le meilleur endroit vérifié dans les vrais blocs (arbres, rochers, clôtures) : d'abord la clairière
        l = np.argsort(np.hypot(*(c - c[k]).T) + cout)[:260]
        for j in l:
            x, z = int(c[j][0]), int(c[j][1])
            if min((math.hypot(x - a, z - b) for a, b in out), default=1e9) < 240:
                continue
            if not B.degage(x, z, RAYON_EXTRACTION, 5.6 if cout[j] > 150 and pire[(z + DEMI) // pas, (x + DEMI) // pas] else 3.4, 45, 0.93):
                out.append((x, z))
                break
        else:
            avis("extraction près de %d %d : aucun endroit dégagé, laissée de côté" % tuple(c[k]))

    def ouvrir(x, z, ecart):
        """Fait la clairière et contrôle l'endroit dans les vrais blocs ; raté : la forêt revient."""
        i, j = I.i(x, z)
        a, b = slice(max(0, i - 16), i + 17), slice(max(0, j - 16), j + 17)
        avant = I.T["foret"][a, b].copy()
        clairiere(I, x, z)
        B.vus.pop((x, z, RAYON_EXTRACTION + 1), None)                # vu avant la clairière
        if not B.degage(x, z, RAYON_EXTRACTION, ecart, 45, 0.93):
            return True
        I.T["foret"][a, b] = avant
        return False

    # aucune ville de la grande île à plus de VILLE_MAX blocs d'une extraction (Silo : montagnes) : règles de moins en moins strictes, la clairière est faite exprès. L'Arctique est
    # de l'autre côté de la mer : la côte d'en face à cette distance, c'est Belcourt ou la piste de l'aérodrome ; on en revient par le pont, comme sur l'ancienne carte
    for q in sorted((q for q in I.lieux if q["sorte"] == "zone" and I.grande[I.i(q["x"], q["z"])]), key=lambda q: -min((math.hypot(q["x"] - a, q["z"] - b) for a, b in out), default=1e9)):
        if min((math.hypot(q["x"] - a, q["z"] - b) for a, b in out), default=1e9) <= VILLE_MAX:
            continue
        D = np.hypot(X - q["x"], Z - q["z"])
        loin = np.min([np.hypot(X - a, Z - b) for a, b in out], 0) if out else np.full(X.shape, 1e9)
        mieux = None
        for pente, marge, bati in ((3.2, 110, 6), (5.4, 80, 6), (7.5, 60, 2), (9.5, 40, 1)):
            t = I.grande[zz, xx] & (sec > R + 2) & (libre > R + bati) & (np.abs(X) < 1880) & (np.abs(Z) < 1880) & (plat <= pente) & (D <= VILLE_MAX) & (loin >= 240) & loin_des_lieux(I, X, Z, marge, 30, radio) \
                & terrain
            l = np.flatnonzero(t)
            for k in l[np.argsort((plat * 45 + foret * 60 + D * 0.15).flat[l])][:90]:
                x, z = int(X.flat[k]), int(Z.flat[k])
                if ouvrir(x, z, pente + 0.4):
                    mieux = x, z
                    break
            if mieux:
                break
        if mieux:
            out.append(mieux)
        else:
            avis("extraction à moins de %d blocs de %s : aucune place" % (VILLE_MAX, q["nom"]))
    return nommer_extractions(I, out)


def nommer_extractions(I, pts):
    """[(identifiant, nom affiché, x, y, z)] : le terrain et le lieu le plus proche ; les bunkers et l'Arctique ne sont jamais cités."""
    AUTRES = {"Plage": ("Crique", "Anse", "Grève", "Pointe"), "Rive": ("Berge", "Ponton"), "Dunes": ("Sables", "Erg", "Reg"), "Steppe": ("Garrigue", "Causse", "Terres sèches"), "Lande": ("Friche", "Terres mortes"),
              "Alpage": ("Col", "Crête"), "Clairière": ("Futaie", "Bosquet", "Sous-bois"), "Prairie": ("Plaine", "Pâture", "Champs", "Haute prairie")}
    noms, out = Counter(), []
    for x, z in sorted(pts, key=lambda p: (p[1], p[0])):
        q = I.proche(x, z, lambda q: DE.get(q["id"]))
        i, j = I.i(x, z)
        b = I.biome(x, z)
        mer = I.mer[max(0, i - 40):i + 41, max(0, j - 40):j + 41].any()
        foret = I.T["foret"][max(0, i - 40):i + 41, max(0, j - 40):j + 41].mean() / 255
        eau = I.eau[max(0, i - 30):i + 31, max(0, j - 30):j + 31].mean() > 0.12
        t = "Plage" if mer and I.s[i, j] < 69 else "Dunes" if b == 8 else "Steppe" if b == 9 else "Rive" if eau else "Lande" if b == 14 else "Alpage" if I.s[i, j] > (95 if b == 15 else 118) else \
            "Clairière" if foret > 0.28 else "Prairie"
        nom = next("%s %s" % (m, DE[q["id"]]) for m in (t, *AUTRES[t], *("%s %s" % (t, c) for c in CARDINAUX)) if noms["%s %s" % (m, DE[q["id"]])] == 0)
        noms[nom] += 1
        id_ = slug(nom.replace(" des ", " ").replace(" de la ", " ").replace(" de l'", " ").replace(" du ", " ").replace(" de ", " "))
        out.append((id_, nom, x + 0.5, I.sol(x, z), z + 0.5))
    if len({o[0] for o in out}) != len(out):
        avis("extractions : deux identifiants pareils")
    return out


# ------------------------------------------------------------------------------------------------ 6. arrivées de la borne
def arrivees(I, terr, radio, froid, reg, ext):
    """Zones d'arrivée : rivages et bois tranquilles, sans ville, sans loot ni zone dangereuse à côté (les règles de la borne), à portée de marche des villes faciles ; jamais
    contre une zone d'extraction, que la borne ne regarde pas : on n'arrive pas les mains vides au milieu de ceux qui repartent chargés."""
    pas = 8
    zz, xx = np.mgrid[pas // 2:COTE:pas, pas // 2:COTE:pas]
    X, Z = xx - DEMI, zz - DEMI
    ok = I.grande[zz, xx] & (I.occ[zz, xx] == 0) & (np.abs(X) < BORDURE / 2 - 64) & (np.abs(Z) < BORDURE / 2 - 64)
    for t in terr:
        ok &= np.hypot(X - t["x"], Z - t["z"]) >= t["rayon"] + reg["villes"]
    for p in (radio, froid):
        e, d = dans(p, X, Z)
        ok &= ~e & (d > 48)
    # loot : la borne regarde les tronçons à « distance_loot » blocs
    lo = np.zeros((COTE // 16, COTE // 16), bool)
    for x, y, z, n, p in I.conteneurs():
        i, j = I.i(x, z)
        if p["ville"] in PETITES:                                  # petite scène : pas une zone de loot pour la borne, mais on ne tombe pas dedans (ZonesLoot.conteneurPres, 24/12)
            ok &= np.hypot(X - x, Z - z) > LOIN_PETITE + 1
            continue
        lo[i // 16, j // 16] = True
    r = math.ceil(reg["loot"] / 16)
    lo = nd.binary_dilation(lo, np.ones((2 * r + 1, 2 * r + 1)))
    ok &= ~lo[zz // 16, xx // 16]
    # arbres : sous un feuillage la place est refusée ; montagne : personne n'a envie d'arriver sur une crête
    raide = (nd.maximum_filter(I.s, 9) - nd.minimum_filter(I.s, 9))[zz, xx]
    chance = ok * (1 - np.clip(I.T["foret"][zz, xx] / 255.0, 0, 1) * 0.8) * (raide < 7)
    facile = np.full(X.shape, 1e9)
    dur = np.full(X.shape, 1e9)
    for q in I.lieux:
        d = np.hypot(X - q["x"], Z - q["z"]) - q["r"]
        n = q.get("niveau", (1, 2))[0]
        if n <= 1:
            facile = np.minimum(facile, d)
        if n >= 3 or q["sorte"] == "lieu" and q["genre"] == "bunker":
            dur = np.minimum(dur, d)
    cote = nd.distance_transform_edt(~I.mer)[zz, xx]
    sortie = np.min([np.hypot(X - e[2], Z - e[4]) for e in ext], 0) if ext else np.full(X.shape, 1e9)
    out = []
    note0 = lisse(1000, 300, facile) * 0.7 + lisse(150, 420, dur) * 0.8 + 0.8 * lisse(150, 50, cote) - 0.9 * lisse(110, 140, I.s[zz, xx])
    pris = np.zeros((0, 2))
    terrain = bord_des_terrains(X, Z)                                   # on n'arrive pas devant la base d'un clan : toute la zone d'arrivée reste à LOIN_TERRAIN d'un terrain
    for ray, combien, bord in ((60, ARRIVEES * 2 // 3, 170), (110, ARRIVEES, 9999), (80, ARRIVEES, 9999), (50, ARRIVEES, 9999)):
        k = int(ray // pas)
        yy, xa = np.mgrid[-k:k + 1, -k:k + 1]
        dis = (np.hypot(yy, xa) <= k).astype(f32)
        part = nd.convolve(chance.astype(f32), dis / dis.sum(), mode="constant")
        while len(out) < combien:
            d = np.min(np.hypot(X[..., None] - pris[:, 0], Z[..., None] - pris[:, 1]), -1) if len(pris) else np.full(X.shape, 1e9)
            n = np.where((part > 0.42) & (d > 2.1 * ray + 90) & (cote < bord) & (sortie > ray + 90) & (terrain > ray + LOIN_TERRAIN), note0 + part + 0.5 * lisse(200, 800, d), -1)
            i, j = np.unravel_index(int(np.argmax(n)), n.shape)
            if n[i, j] < 0.9:
                break
            out.append((int(X[i, j]), int(Z[i, j]), ray, float(part[i, j])))
            pris = np.vstack([pris, [X[i, j], Z[i, j]]])
    noms = Counter()
    res = []
    for x, z, ray, p in out:
        q = I.proche(x, z, lambda q: DE.get(q["id"]))
        s = "%s_%s" % (slug(q["nom"]), slug(cardinal(x - q["x"], z - q["z"])))
        noms[s] += 1
        res.append((s if noms[s] == 1 else "%s_%d" % (s, noms[s]), x, I.sol(x, z), z, ray, p))
    if len(res) < 12:
        avis("arrivées : seulement %d zones (règles de la borne : %d blocs des villes, %d du loot)" % (len(res), reg["villes"], reg["loot"]))
    return res, 100 * float(ok.sum() / max(1, (I.grande[zz, xx]).sum()))


# ------------------------------------------------------------------------------------------------ 7. salles à carte, portes de bunker, coffres T7
SALLES_VOULUES = {"arctique": "rouge", "plateforme": "rouge", "aerodrome": "rouge", "base_sentinelle": "bleue", "labo": "bleue", "radio": "bleue", "silo": "rouge",
                  "port": "verte", "tcherno": "verte", "clairval": "verte", "belcourt": "verte", "prison": "verte"}


def salles(I):
    """[(identifiant, couleur, boîte du monde, porte du monde, lieu)] d'après v.notes["salle"] des bâtiments posés ; dit celles qui manquent."""
    out, vus = [], Counter()
    for p in I.poses:
        l = p["notes"].get("salle")
        for s in l if isinstance(l, list) else [l] if l else []:
            if "boite" not in s or "couleur" not in s:
                avis("salle à carte de %s incomplète : %s" % (p["nom"], s))
                continue
            b = s["boite"]
            o = (p["x"], p["y"], p["z"])
            bo = [b[k] + o[k % 3] for k in range(6)]
            po = [s["porte"][k] + o[k] for k in range(3)] if s.get("porte") else None
            q = I.lieu(p["x"] + p["taille"][0] / 2, p["z"] + p["taille"][2] / 2)
            id_ = q["id"] if q else p["zone"] or "campagne"
            if GREFFE.SALLES.get(p.get("ville")) == p["nom"] and GREFFE.reprise(p["ville"]):           # ville reprise : le bâtiment de sa salle est reposé à son bord, parfois hors du cercle
                id_ = GREFFE._lieu(p["ville"])
            vus[id_] += 1
            nom = slug(PLAN.ZONE[id_]["nom"] if id_ in PLAN.ZONE else id_) + ("" if vus[id_] == 1 else "_%d" % vus[id_])
            n = sum(bo[0] <= x <= bo[3] and bo[1] <= y <= bo[4] and bo[2] <= z <= bo[5] for x, y, z, _ in p["loot"])
            if not 4 <= n <= 16:
                avis("salle %s : %d conteneurs dedans" % (nom, n))
            if po and not (bo[0] - 3 <= po[0] <= bo[3] + 3 and bo[1] - 3 <= po[1] <= bo[4] + 3 and bo[2] - 3 <= po[2] <= bo[5] + 3):
                avis("salle %s : sa porte %s est à plus de 3 blocs de la boîte %s" % (nom, po, bo))
            if bo[3] - bo[0] + 1 > 128 or bo[5] - bo[2] + 1 > 128 or bo[4] - bo[1] + 1 > 64:
                avis("salle %s : trop grande (128 x 64 x 128 au plus)" % nom)
            out.append((nom, s["couleur"], bo, po, id_))
    for id_, c in SALLES_VOULUES.items():
        l = [s for s in out if s[4] == id_]
        if not l:
            avis("salle à carte %s de %s : pas encore de bâtiment posé qui la porte" % (c, PLAN.ZONE[id_]["nom"]))
        elif c not in [s[1] for s in l]:
            avis("salle de %s : carte %s au lieu de %s" % (PLAN.ZONE[id_]["nom"], l[0][1], c))
    return out


def portes_de_bunker(I, B):
    """[(nom du bunker, x, y, z)] : le bloc maître de chaque écluse désignée « bunker » dans les données des bâtiments."""
    out = []
    if B.a is None:
        return out
    for p in I.plan["poses"]:
        if p["genre"] != "bunker" and "bunker" not in p["nom"]:
            continue
        v = B.a.volume(p["nom"], p["graine"], p["quarts"], p["opts"])
        for (x, y, z), d in v.donnees.items():
            if isinstance(d, dict) and d.get("bunker"):
                out.append((d["bunker"], x + p["x"], y + p["y"], z + p["z"]))
    for n in ("Bunker des Bois", "Bunker du Pic"):
        if n not in [o[0] for o in out]:
            avis("porte de bunker « %s » : pas encore posée" % n)
    return out


T7 = {"bunker_bois": "coffre_fort", "bunker_pic": "coffre_fort", "arctique": "capsule", "silo": "coffre_armes", "radio": "conteneur_heraliz", "plateforme": "mallette", "labo": "capsule",
      "base_sentinelle": "coffre_armes"}


def points_t7(I, B, chambres):
    """Un point de coffre T7 par lieu dangereux, à côté de son meilleur conteneur, hors des salles à carte : [(nom, type, x, y, z, lacet)]."""
    out = []
    if B.a is None:
        return out
    eau = B.b.ID("water")
    for id_, t in T7.items():
        q = I.par[id_]
        l = [(int(NIVEAU.match(n)[1]), x, y, z) for x, y, z, n, _ in I.conteneurs() if math.hypot(x - q["x"], z - q["z"]) < q["r"] * 1.15 + 10 and NIVEAU.match(n)]
        l = [c for c in l if not any(b[0] <= c[1] <= b[3] and b[1] <= c[2] <= b[4] and b[2] <= c[3] <= b[5] for _, _, b, _, _ in chambres)]
        l = sorted(l, key=lambda c: (-c[0], c[1], c[3]))[:60]
        for mouille, x, y, z in [(0, *c[1:]) for c in l] + [(1, *c[1:]) for c in l]:                      # au sec d'abord (cale noyée du labo sous-marin)
            A, D = B.carre(x, z, 5)
            fait = None
            for dz in range(-3, 4):
                for dx in range(-3, 4):
                    a, b, k = 5 + dz, 5 + dx, y + 64
                    # 3 x 3 cases libres sur 2 de haut, sol plein dessous (le plus grand coffre fait deux blocs de large)
                    if not D[k:k + 2, a - 1:a + 2, b - 1:b + 2].any() and D[k - 1, a - 1:a + 2, b - 1:b + 2].all() and (mouille or A[k, a, b] != eau):
                        fait = (x + dx, y, z + dz)
                        break
                if fait:
                    break
            if fait:
                # dos au mur le plus proche : le coffre regarde du côté le plus dégagé
                a, b, k = fait[2] - z + 5, fait[0] - x + 5, fait[1] + 64
                vues = {0: D[k, a + 1:, b], 90: D[k, a, :b][::-1], 180: D[k, :a, b][::-1], 270: D[k, a, b + 1:]}
                lac = max(vues, key=lambda v: (int(np.argmax(vues[v])) if vues[v].any() else 99, -v))
                out.append((id_, t, *fait, lac))
                break
        else:
            avis("coffre T7 de %s : aucune place trouvée (bâtiment pas encore posé ?)" % q["nom"])
    return out


# ------------------------------------------------------------------------------------------------ 8. noms de la carte M, zombies
def noms_de_la_carte(I):
    """[(type, nom, x, z)] : gares, hameaux et lieux ; les villes ont déjà leur nom par les territoires, les bunkers restent secrets, rien en Arctique."""
    out = []
    for g in I.reseau.get("gares", []):
        n = g["nom"]
        out.append(("gare", "Gare de l'" + n if n[0] in "AEÉIOU" else "Gare de " + n, g["x"], g["z"]))
    out += [("village", q["nom"], q["x"], q["z"]) for q in I.lieux if q["sorte"] == "hameau"]
    out += [(TYPES_LIEUX.get(q["id"], "point"), q["nom"], q["x"], q["z"]) for q in I.lieux if q["sorte"] == "lieu" and q["id"] not in JAMAIS_SUR_LA_CARTE]
    for t, n, x, z in out:
        if len(n) > 40:
            avis("nom trop long pour la carte M (40) : " + n)
    return out


def warps_du_staff(I, B, drapeaux):
    """[(identifiant, nom, x, y, z, lacet)] : une place où l'on tient debout, dans les vrais blocs, près du drapeau de chaque ville et devant l'entrée du plus grand bâtiment de chaque
    lieu ; on regarde le lieu. Pour le staff seulement (/warp set <nom> staff)."""
    out = []
    if B.a is None:
        return out
    par = {d[0]: d for d in drapeaux}
    for q in I.lieux:
        if q["sorte"] == "hameau":
            continue
        d = par.get(q["id"])
        if d:
            depart = [(d[1], d[2], d[3])]
        else:                                                         # les plus grands bâtiments d'abord, leur entrée principale, un pas dehors
            l = sorted((p for p in I.poses if p["taille"][0] and (p["zone"] == q["id"] or math.hypot(p["x"] + p["taille"][0] / 2 - q["x"], p["z"] + p["taille"][2] / 2 - q["z"]) <= q["r"] * 1.15 + 10)),
                       key=lambda p: -p["taille"][0] * p["taille"][2])[:8]
            depart = []
            for p in l:
                for e in sorted(liste(p["notes"].get("entrees")), key=lambda e: not e.get("principale", True)):
                    dx, dz = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}.get(e.get("face"), (0, 0))
                    depart.append((p["x"] + e["p"][0] + 3 * dx, p["y"] + e["p"][1], p["z"] + e["p"][2] + 3 * dz))
            depart.append((int(q["x"]), int(math.ceil(I.sol(q["x"], q["z"]))), int(q["z"])))
        place, eau = None, B.b.ID("water")
        for pente, (x, y, z) in ((p, c) for p in (0, 1) for c in depart):
            A, D = B.carre(x, z, 9)
            for u, w in sorted(((u, w) for u in range(1, 18) for w in range(1, 18)), key=lambda c: (abs(math.hypot(c[0] - 9, c[1] - 9) - (3 if d else 0)), c)):
                for k in sorted(range(y + 58, y + 71), key=lambda k: abs(k - y - 64)):
                    # un sol plein sous les pieds, au sec, et 3 x 3 cases libres sur 2 de haut ; faute de mieux (pente, plage) le sol peut monter d'un bloc tout autour
                    if not D[k:k + 2, w, u].any() and not D[k + pente:k + 2 + pente, w - 1:w + 2, u - 1:u + 2].any() and A[k, w, u] != eau and B.porte(A[k - 1, w, u]):
                        place = (x - 9 + u, k - 64, z - 9 + w)
                        break
                if place:
                    break
            if place:
                break
        if not place:
            avis("warp du staff de %s : aucune place où tenir debout" % q["nom"])
            continue
        cx, cz = (d[1], d[3]) if d else (q["x"], q["z"])
        lacet = math.degrees(math.atan2(-(cx - place[0] - 0.5), cz - place[2] - 0.5))
        out.append((slug(q["nom"])[:32], q["nom"], place[0] + 0.5, place[1], place[2] + 0.5, int(round(lacet / 15) * 15)))
    return out


def resume_par_lieu(I, ext, arr, chambres, bunkers, t7, machines, zomb):
    """Une ligne par lieu : conteneurs par palier, salles à carte et coffres, zombies, extraction et arrivée les plus proches."""
    n, zone = defaultdict(Counter), {z[0]: z[1] for z in zomb}
    for x, _, z, nom, _ in I.conteneurs():
        q, m = I.lieu(x, z), NIVEAU.match(nom)
        n[q["id"] if q else ""][int(m[1]) if m else 0] += 1
    out = ["", "Lieu par lieu (conteneurs T1 à T6, salles à carte comprises ; distances depuis le centre)"]
    for q in sorted(I.lieux, key=lambda q: ("zone", "lieu", "hameau").index(q["sorte"])):
        c = n[q["id"]]
        plus = ["salle " + s[1] for s in chambres if s[4] == q["id"]] + ["porte de bunker" for b in bunkers if math.hypot(b[1] - q["x"], b[3] - q["z"]) < q["r"] * 1.15 + 10]
        plus += ["coffre T7"] * any(t[0] == q["id"] for t in t7) + ["recycleur"] * any(m[5] == q["nom"] for m in machines)
        genre = "ville" if q["sorte"] == "zone" else zone.get(q["id"], "campagne")
        def pres(l, i, j):
            return min((math.hypot(e[i] - q["x"], e[j] - q["z"]) for e in l), default=0)
        out.append("- %s : %d conteneurs (%s)%s ; zombies « %s » ; extraction à %d blocs, arrivée à %d" % (
            q["nom"], sum(c.values()), " ".join(str(c[k]) for k in range(1, 7)), " ; " + ", ".join(plus) if plus else "", genre, pres(ext, 2, 4), pres(arr, 1, 3)))
    out.append("- Campagne (hors de tout lieu) : %d conteneurs (%s)" % (sum(n[""].values()), " ".join(str(n[""][k]) for k in range(1, 7))))
    return out


def lieux_vides(I, lieux, peu=5):
    """[défaut] : un lieu nommé sur la carte M doit avoir quelque chose à voir et à fouiller à l'endroit de son nom (dans son rayon et un peu plus, environ 60 blocs)."""
    R = {q["nom"]: q["r"] for q in I.lieux}
    out = []
    for _, nom, x, z in lieux:
        d = R.get(nom, 50) * 1.15 + 10
        l = [p for p in I.poses if p["taille"][0] and math.hypot(p["x"] + p["taille"][0] / 2 - x, p["z"] + p["taille"][2] / 2 - z) <= d]
        n = sum(len(p["loot"]) for p in l)
        v = sum(math.hypot(c[0] - x, c[2] - z) <= d for p in I.poses if p["nom"].startswith("ancienne_") for c in p["loot"])      # ancien village repris
        if v >= peu:
            continue
        if not l or n < peu:
            pres = min((math.hypot(max(p["x"] - x, 0, x - p["x"] - p["taille"][0]), max(p["z"] - z, 0, z - p["z"] - p["taille"][2])) for p in I.poses if p["taille"][0]), default=9999)
            out.append("%s (%d %d) : %s ; le bâtiment le plus proche est à %d blocs" % (nom, x, z, "%d conteneur(s) seulement" % n if l else "RIEN de construit", pres))
    return out


def recycleurs_poses(I):
    """[(x, y, z, face, bâtiment, lieu)] des recycleurs de terrain (recycleurs.py, posés dans leur bâtiment) ; dit ceux qui manquent."""
    out = []
    for p in I.poses:
        for e in liste(p["notes"].get("recycleur")):
            x, z = (e["p"][0], e["p"][2]) if not p["taille"][0] else (p["x"] + p["taille"][0] / 2, p["z"] + p["taille"][2] / 2)      # ville reprise : la machine est sur un trottoir
            q = I.lieu(x, z)
            out.append((e["p"][0] + p["x"], e["p"][1] + p["y"], e["p"][2] + p["z"], e["face"], p["nom"], q["nom"] if q else "campagne"))
    for nom, zone in recycleurs.LIEUX:
        if nom not in {m[4] for m in out} and "ancienne_" + zone not in {m[4] for m in out}:
            avis("recycleur de %s (%s) : pas posé (%s)" % (PLAN.ZONE[zone]["nom"], nom, "aucun trottoir contre un mur, face à la rue, dans l'ancienne ville" if GREFFE.reprise(zone)
                                                          else "bâtiment absent, ou aucune place dedans"))
    return out


def zones_de_zombies(I):
    """Zones de peuplement hors des villes à drapeau : villages (3 zombies par carré de 64), police autour des commissariats, danger autour des bunkers et du labo."""
    out = [(q["id"], "village", q["x"], q["z"], int(q["r"] + 14)) for q in I.lieux if q["sorte"] == "hameau" or q["id"] in ("camping", "epave_avion")]
    n = 0
    for p in I.poses:
        if "commissariat" in p["nom"] or "gendarmerie" in p["nom"]:
            n += 1
            out.append(("commissariat_%d" % n, "police", p["x"] + p["taille"][0] // 2, p["z"] + p["taille"][2] // 2, max(p["taille"][0], p["taille"][2]) // 2 + 24))
    out += [(i, t, I.par[i]["x"], I.par[i]["z"], I.par[i]["r"] + 25) for i, t in (("bunker_bois", "danger"), ("bunker_pic", "danger"), ("labo", "danger"), ("plateforme", "militaire")) if i in I.par]
    return out


# ------------------------------------------------------------------------------------------------ 9. commandes de console
def nb(v):
    return ("%.3f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


# Protection de la carte : sans région WorldGuard, un joueur pose pierre, torches et TNT n'importe où (essayé le 24/12 ; nos mods ne refusent que de casser). La région __global__
# couvre tout le monde, sans coordonnées ; « interact », « use », « chest-access », « pvp » : tout le jeu (conteneurs, portes, véhicules, combat) passe par là.
REGLES_CARTE = [("passthrough", "deny"), ("interact", "allow"), ("use", "allow"), ("chest-access", "allow"), ("pvp", "allow"), ("ride", "allow"), ("fire-spread", "deny"), ("lava-fire", "deny")]
MONDE = "dayz_map"                                 # level-name du serveur : le nom du monde de la carte pour WorldGuard


def commandes(I, terr, drapeaux, ext, arr, chambres, bunkers, t7, lieux, zomb, warps, regles=REGLES_CARTE):
    O = "execute in minecraft:overworld "
    l = ["# 24/12 : réglages de la nouvelle île, juste après la bascule de la carte (écrit par jeu.py, à relancer avec lui ; ne pas modifier à la main).",
         "# Envoyé par le workflow « Commandes du serveur » (lot %s). Une commande de console par ligne." % VERSION, "",
         "# Bordure (centre de l'île), train, points de quête restés sur l'ancienne carte",
         "worldborder center 0 0", "worldborder set %d" % BORDURE, "train reseau reseau_v4", "train actif true", "quete points vider_carte confirmer", "",
         "# Protection de toute la carte (WorldGuard) : ni bloc, ni seau, ni feu hors des bases ; ouvrir, conduire et se battre restent permis"]
    l += ["rg flag __global__ -w %s %s %s" % (MONDE, *q) for q in regles]
    l += ["",
         "# Drapeaux des %d territoires (centreFixe : le centre de la zone ne bouge pas)" % len(terr)]
    l += ["territoire drapeau %s en %d %d %d %s" % (i, x, y, z, c) for i, x, y, z, c in drapeaux]
    l += ["", "# Noms de la carte M : gares, villages, lieux (les villes ont le leur par les territoires ; les deux bunkers n'y sont pas)"]
    l += [O + "positioned %s 100 %s run carte lieu ajouter %s %s" % (nb(round(float(x))), nb(round(float(z))), t, n) for t, n, x, z in lieux]
    l += ["", "# %d zones d'extraction (rayon %d) en rotation, puis leur nom affiché" % (len(ext), RAYON_EXTRACTION)]
    l += [O + "positioned %s %s %s run extraction create %s %d" % (nb(x), nb(y), nb(z), i, RAYON_EXTRACTION) for i, _, x, y, z in ext]
    l += ["extraction label %s %s" % (i, n) for i, n, _, _, _ in ext]
    l += ["", "# Une vraie vague de 6 tout de suite (la première est partie avec une seule zone)", "extraction rotation next", "",
          "# Zones d'arrivée de la borne de départ : un point sûr est tiré dedans, avec toutes les règles de la borne"]
    l += [O + "positioned %d %s %d run depart zone ajouter %s %d" % (x, nb(y), z, i, r) for i, x, y, z, r, _ in arr]
    if chambres:
        l += ["", "# Salles à carte : couleur, puis deux coins de l'intérieur (la porte est trouvée toute seule)"]
        l += [O + "run salle creer %s %s %d %d %d %d %d %d" % (n, c, *b) for n, c, b, _, _ in chambres]
    if bunkers:
        l += ["", "# Portes des bunkers"]
        l += [O + "run salle bunker porte %d %d %d %s" % (x, y, z, n) for n, x, y, z in bunkers]
    if t7:
        l += ["", "# Points de coffres T7 : ils n'apparaissent que sur demande (/heralizloot point declencher <nom>), 15 minutes"]
        l += [O + "positioned %d %d %d rotated %d 0 run heralizloot point ajouter %s %s evenement 900" % (x, y, z, a, i, t) for i, t, x, y, z, a in t7]
    l += ["", "# Zombies hors des villes à drapeau"]
    l += [O + "positioned %d 100 %d run zombies zone ajouter %s %s %d" % (x, z, i, t, r) for i, t, x, z, r in zomb]
    if warps:
        l += ["", "# Warps du staff : un par ville et par grand lieu, invisibles des joueurs (« /warp <nom> »)"]
        l += [O + "positioned %s %s %s rotated %d 0 run warp set %s staff" % (nb(x), nb(y), nb(z), a, i) for i, _, x, y, z, a in warps]
        l += ["warp nom %s %s" % (i, n) for i, n, _, _, _, _ in warps]
    l += ["", "# Recycleurs de la carte M, puis contrôles", "carte recycleurs chercher", "salle liste", "territoire liste", "depart liste", "extraction rotation"]
    return "\n".join(l) + "\n"


def controler_lot(texte):
    """Passe le lot dans les contrôles du workflow « Commandes du serveur » (mots permis, longueur, nombre)."""
    f = DEPOT / "outils/commandes_serveur.py"
    if not f.exists():
        return avis("outils/commandes_serveur.py introuvable (HERALIZ_DEPOT) : lot non contrôlé")
    import importlib.util
    import tempfile
    sys.path.insert(0, str(f.parent))
    s = importlib.util.spec_from_file_location("commandes_serveur", f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / (VERSION + ".txt")).write_text(texte, encoding="utf-8")
        m.DOSSIER = Path(d)
        try:
            _, c = m.lire_lot(VERSION)
            return c
        except SystemExit:
            avis("le lot de commandes est refusé par outils/commandes_serveur.py")
    return []


# ------------------------------------------------------------------------------------------------ 10. autres réglages du dépôt qui citent des coordonnées
def cercle_du_lieu(I, id_, marge, mini):
    """Cercle (x, z, rayon) qui contient tous les bâtiments posés dans un lieu, sinon celui du plan."""
    q = PLAN.ZONE[id_]
    pts = [(p["x"] + a * p["taille"][0], p["z"] + b * p["taille"][2]) for p in I.poses if p["taille"][0] and math.hypot(p["x"] + p["taille"][0] / 2 - q["x"], p["z"] + p["taille"][2] / 2 - q["z"]) < q["r"] * 1.6 + 30
           for a in (0, 1) for b in (0, 1)]
    if not pts:
        return q["x"], q["z"], max(mini, q["r"] + marge)
    a = np.array(pts)
    c = (a.min(0) + a.max(0)) / 2
    return int(round(c[0])), int(round(c[1])), int(max(mini, math.ceil(np.hypot(*(a - c).T).max() + marge)))


def lire_depot(chemin):
    return (DEPOT / chemin).read_text(encoding="utf-8")


def reglages_du_depot(I, froid):
    """{chemin: texte} des réglages à changer le jour de la bascule : version actuelle du dépôt, où seuls les morceaux de la carte changent (outils/reglages_carte.py les y
    remet de même : sa liste PARTAGES suit cette fonction)."""
    out = {}
    # récolte : zone de neige = le froid de la nouvelle carte
    c = "serveur/config/heraliz_recolte/recolte.json"
    t = lire_depot(c)
    pts = ", ".join("[%d, %d]" % (a, b) for a, b in froid)
    n, k = re.subn(r'("contour":\s*)\[\s*(?:\[\s*-?\d+\s*,\s*-?\d+\s*\]\s*,?\s*)+\]', lambda m: m[1] + "[" + pts + "]", t)
    assert k == 1 and json.loads(n)["neige"]["contour"] == [list(p) for p in froid]
    out[c] = n
    # labo sous-marin : eaux où il faut la tenue de plongée, vitres incassables
    x, z, r = cercle_du_lieu(I, "labo", 24, 80)
    c = "serveur/config/heraliz_armory-common.toml"
    t, k = re.subn(r'labo_zones = \[[^\]]*\]', 'labo_zones = ["%d %d %d"]' % (x, z, r), lire_depot(c))
    assert k == 1
    out[c] = re.sub(r"1980 2025 110 : tout le labo \(son verre est a 87 blocs au plus de ce centre\)", "%d %d %d : tout le labo de la nouvelle ile" % (x, z, r), t)
    c = "serveur/defaultconfigs/heralisz_tactical-server.toml"
    t, k = re.subn(r'zones_protegees = \[[^\]]*\]', 'zones_protegees = ["%d %d %d"]' % (x, z, r), lire_depot(c))
    assert k == 1
    out[c] = re.sub(r"dont les 2 226 blocs de verre sont sous\n(\s*#)l'eau \(x 1902\.\.2036, z 1955\.\.2071, à 87 blocs au plus de son centre\)", r"dont tout le verre est sous\n\1l'eau (nouvelle île, 24/12)", t)
    # zones sans téléportation : les deux gros lieux sans drapeau (le fichier n'était que sur le serveur, avec les places de l'ancienne carte)
    a = []
    for id_ in ("plateforme", "labo"):
        x, z, r = cercle_du_lieu(I, id_, 60, 150)
        a.append({"nom": PLAN.ZONE[id_]["nom"], "x": x, "z": z, "rayon": r})
    out["serveur/config/heraliz_grades/zones_sans_tp.json"] = json.dumps(a, ensure_ascii=False, indent=2) + "\n"
    return out


REVETUS = (40, 41, 42, 43, 44, 45, 56)             # matières des voies en dur (routes/matieres_routes.py) : chemins, pistes et sentiers restent libres


def zones_de_construction(I, S, effets, ext):
    """Masque de CRac (outils/zones_construction.py) : loin du butin et de tout bâtiment, des rails, des routes en dur et des zones d'extraction. -> masque, bilan."""
    f = DEPOT / "outils/zones_construction.py"
    if not f.exists():
        avis("outils/zones_construction.py introuvable : masque des bases pas refait")
        return None, []
    sys.path.insert(0, str(DEPOT / "outils"))
    import zones_construction as zc
    if not hasattr(zc, "produire"):
        avis("outils/zones_construction.py n'est pas encore la version de la nouvelle île : masque des bases pas refait")
        return None, []
    # petites scènes en pleine nature (villes/zz_decouvertes.py) : une base s'installe à MARGE_DECOUVERTE blocs, pas à 25 (cinq cents scènes auraient pris un tiers de la place)
    if "decouvertes" not in zc.MAISONS:
        zc.MAISONS.add("decouvertes")
        calcul = zc.calculer

        def calculer(*a, **k):
            cercles, polys, nord = calcul(*a, **k)
            for c in cercles:
                if c["nom"].startswith("decouvertes_"):
                    c["rayon"] += MARGE_DECOUVERTE - c["marge"]
                    c["marge"] = MARGE_DECOUVERTE
            return cercles, polys, nord
        zc.calculer = calculer
    emprises = defaultdict(list)
    for p in I.poses:
        l, _, d, _ = p["taille"]
        if l:
            q = I.lieu(p["x"] + l / 2, p["z"] + d / 2)
            emprises["decouvertes" if p["ville"] in PETITES else q["id"] if q else "campagne"].append((p["x"], p["z"], p["x"] + l - 1, p["z"] + d - 1))
    rails = [(q[0], q[2]) for q in I.reseau.get("rail", {}).get("points", [])[::4]]
    dur = np.isin(I.occ, (1, 2)) & np.isin(I.T["mat"], REVETUS)
    dur = nd.distance_transform_edt(~dur) <= zc.ROUTE if dur.any() else dur

    def routes(x0, z0, w, h, pas):
        g = np.zeros((h * pas, w * pas), bool)
        a, b = max(0, -DEMI - z0), max(0, -DEMI - x0)
        c = dur[max(0, z0 + DEMI):z0 + DEMI + h * pas, max(0, x0 + DEMI):x0 + DEMI + w * pas]
        g[a:a + c.shape[0], b:b + c.shape[1]] = c
        return g.reshape(h, pas, w, pas).any((1, 3))
    m, x0, z0, pas, cercles = zc.produire(S / "depot/serveur/config/crac", S / "datapacks/heraliz_carte/data/heraliz_loot/zones", {"zones": effets}, rails, emprises, [(e[2], e[4]) for e in ext], routes,
                                          (-BORDURE // 2, -BORDURE // 2, BORDURE // 2, BORDURE // 2))
    # part de la grande île où l'on peut bâtir, et ce qui est assez plat pour une vraie base
    zz, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]] * pas + pas // 2
    a, b = zz + z0 + DEMI, xx + x0 + DEMI
    d = (a >= 0) & (a < COTE) & (b >= 0) & (b < COTE)
    t = np.zeros(m.shape, bool)
    t[d] = I.grande[a[d], b[d]]
    raide = nd.maximum_filter(I.s, 13) - nd.minimum_filter(I.s, 13)
    plat = np.zeros(m.shape, bool)
    plat[d] = raide[a[d], b[d]] < 6
    k = pas * pas / 1e6
    return m, ["Bases : on peut bâtir sur %.0f %% de la grande île (%.2f km² sur %.2f), dont %.2f km² en pente douce (moins de 6 blocs d'écart sur 13) ; ancienne carte : 5,57 km² sur 11,18, 50 %%"
               % (100 * (t & ~m).sum() / max(1, t.sum()), (t & ~m).sum() * k, t.sum() * k, (t & ~m & plat).sum() * k)]


# ------------------------------------------------------------------------------------------------ 11. image de contrôle
def apercu(I, f, terr, drapeaux, effets, ext, arr, chambres, bunkers, t7, lieux, interdit=None):
    from PIL import Image, ImageDraw, ImageFont
    N = 2048
    s = I.s[::2, ::2]
    omb = np.clip(0.75 + 0.35 * (np.roll(s, 1, 1) - np.roll(s, -1, 1) + np.roll(s, 1, 0) - np.roll(s, -1, 0)) / 3, 0.35, 1.35)[..., None]
    C = np.zeros((N, N, 3), f32) + (74, 126, 168)
    bio = I.T["bio"][::2, ::2]
    for b, c in {2: (214, 200, 150), 4: (126, 152, 84), 5: (98, 132, 72), 6: (110, 142, 80), 7: (84, 116, 74), 8: (212, 184, 128), 9: (176, 164, 100), 10: (232, 238, 242), 11: (216, 224, 230), 13: (100, 120, 80),
                 14: (142, 132, 96), 15: (132, 132, 128)}.items():
        C[(bio == b) & I.terre[::2, ::2]] = c
    t = I.terre[::2, ::2]
    C[t] *= np.broadcast_to(omb, C.shape)[t]
    occ = I.occ[::2, ::2]
    C[np.isin(occ, (1, 2, 4))] = (70, 70, 72)
    C[occ == 9] = (150, 60, 50)
    im = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8))
    if interdit is not None:                                        # voile rouge : on n'y bâtit pas
        v = Image.fromarray((interdit * 120).astype(np.uint8)).resize((BORDURE // 2, BORDURE // 2), Image.NEAREST)
        e = (BORDURE - COTE) // 4
        im.paste((205, 40, 40), (0, 0), v.crop((e, e, e + N, e + N)))
    d = ImageDraw.Draw(im, "RGBA")
    p = lambda x, z: ((x + DEMI) / 2, (z + DEMI) / 2)  # noqa: E731
    f_ = next((q for q in Path("/usr/share/fonts").rglob("*.ttf") if "Bold" in q.name and "Sans" in q.name and "Oblique" not in q.name), None)
    police = [ImageFont.truetype(str(f_), k) if f_ else ImageFont.load_default(k) for k in (22, 16, 13)]

    def rond(x, z, r, **k):
        a, b = p(x, z)
        d.ellipse([a - r, b - r, a + r, b + r], **k)

    def mot(x, z, t_, k, c=(255, 255, 255)):
        d.text(p(x, z), t_, font=police[k], fill=c, anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))
    for z in effets:
        c = {"radiation": (190, 230, 40), "froid": (110, 200, 255), "gaz": (120, 220, 90)}[z["genre"]]
        q = [p(*a) for a in z["points"]]
        d.polygon(q, fill=c + (46,))
        d.line(q + q[:1], fill=c + (255,), width=4)
    for z in terr:
        rond(z["x"], z["z"], z["rayon"] / 2, outline=(255, 255, 255, 200), width=2)
        mot(z["x"], z["z"] - 24, "%s (%d)" % (z["nom"], z["valeur"]), 0)
    for i, x, y, z, r, _ in arr:
        rond(x, z, r / 2, outline=(90, 230, 255, 255), width=3, fill=(90, 230, 255, 40))
    for t_, n, x, z in lieux:
        rond(x, z, 4, fill=(255, 220, 90, 255), outline=(0, 0, 0, 255))
        mot(x, z + 22, n, 2, (255, 235, 170))
    for i, n, x, y, z in ext:
        rond(x, z, 9, fill=(235, 60, 60, 255), outline=(255, 255, 255, 255), width=2)
        mot(x, z - 34, n, 2, (255, 170, 170))
    for i, x, y, z, c in drapeaux:
        a, b = p(x, z)
        d.line([a, b, a, b - 16], fill=(255, 255, 255, 255), width=3)
        d.polygon([(a, b - 16), (a + 14, b - 11), (a, b - 6)], fill=(255, 120, 30, 255))
    for n, c, b, _, _ in chambres:
        x, z = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
        a, e = p(x, z)
        d.rectangle([a - 7, e - 7, a + 7, e + 7], fill={"verte": (60, 200, 90, 255), "bleue": (70, 130, 255, 255), "rouge": (240, 50, 50, 255)}[c], outline=(255, 255, 255, 255), width=2)
    for i, t_, x, y, z, a in t7:
        rond(x, z, 6, fill=(200, 80, 255, 255), outline=(255, 255, 255, 255))
    im.save(f, quality=88)


# ------------------------------------------------------------------------------------------------ programme
def apres_regions(S, monde, poses):
    """Compare chaque conteneur des zones de loot aux blocs vraiment écrits dans les régions ; retire les absents (lierre, feuillage ou autre bâtiment posé dessus) et les dit."""
    sys.path.insert(0, str(DEPOT / "outils"))
    import carte_monde as cm
    fichiers = {f: json.loads(f.read_text(encoding="utf-8")) for f in sorted((S / "datapacks/heraliz_carte/data/heraliz_loot/zones").rglob("*.json"))}
    attendus = {(x, y, z): n for d in fichiers.values() for x, y, z, n in d["conteneurs"]}
    vrais, regions = {}, sorted((monde / "region").glob("r.*.mca"))
    for f in regions:
        for _, data in cm.chunks_region(f):
            if b"heraliz_loot:" not in data:
                continue
            c = cm.lire_chunk(data)
            x0, z0 = c["xPos"] * 16, c["zPos"] * 16
            for s in c["sections"]:
                q = [i for i, n in enumerate(s["pal"]) if n.startswith("heraliz_loot:") and n != "heraliz_loot:partie"]
                if q:
                    v = cm.indices(s["data"], len(s["pal"]), 4096, 4)
                    for i in np.flatnonzero(np.isin(v, q)).tolist():
                        vrais[x0 + (i & 15), s["Y"] * 16 + (i >> 8), z0 + (i >> 4 & 15)] = s["pal"][v[i]][13:]
    if not vrais:
        raise SystemExit("aucun conteneur dans %s : régions pas encore écrites ?" % (monde / "region"))
    absents = {p for p, n in attendus.items() if vrais.get(p) != n}
    dehors = sorted(p for p, n in vrais.items() if attendus.get(p) != n and not n.startswith("vehicules_"))
    changes = set()
    for p in dehors:                                                # posé par un programme qui ne l'a pas déclaré (sac au bord d'un sentier…) : même niveau, zone la plus proche
        niv = NIVEAU.match(vrais[p])
        l = [(min(math.hypot(c[0] - p[0], c[2] - p[2]) for c in d["conteneurs"]), f) for f, d in fichiers.items() if niv and d["nom"].endswith("T" + niv[1])]
        if l:
            f = min(l, key=lambda q: q[0])[1]
            fichiers[f]["conteneurs"] = sorted(fichiers[f]["conteneurs"] + [[*p, vrais[p]]])
            changes.add(f)
    de = {(c[0], c[1], c[2], c[3]): p["nom"] for p in json.loads(poses.read_text(encoding="utf-8")) for c in p["loot"]}
    for f, d in fichiers.items():
        g = [c for c in d["conteneurs"] if vrais.get(tuple(c[:3])) == c[3]]
        if len(g) == len(d["conteneurs"]) and f not in changes:
            continue
        if not g:
            f.unlink()
            continue
        l = ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in g)
        ecrire(f, '{\n "nom": %s,\n "actifs": %s,\n "conteneurs": [\n%s\n ]\n}\n' % (json.dumps(d["nom"], ensure_ascii=False), d["actifs"], l))
    par = Counter(de.get((*p, attendus[p]), "?") for p in absents)
    t = ["", "Conteneurs comparés aux %d régions écrites : %d bien posés, %d recouverts (retirés des zones de loot), %d posés sans être déclarés (ajoutés à la zone de même niveau la plus proche)"
         % (len(regions), len(attendus) - len(absents), len(absents), len(dehors))]
    t += ["- recouverts : " + ", ".join("%s %d" % q for q in par.most_common(20))] if absents else []
    t += ["- " + " ".join(map(str, p)) + " : %s, recouvert (il y a %s)" % (attendus[p], vrais.get(p, "autre chose")) for p in sorted(absents)[:60]]
    t += ["- %d %d %d : %s, pas déclaré par son programme" % (*p, vrais[p]) for p in dehors[:20]]
    l = json.loads(poses.read_text(encoding="utf-8"))
    vus = controles.voie_libre(cm, monde, l) + controles.routes_ouvertes(cm, monde, l) + controles.salles_fermees(cm, monde, l) + controles.batiments_accessibles(cm, monde, l)
    try:                                                    # meubles entiers, posés, contre leur mur ou sous leur plafond (24/12) : jamais une raison d'arrêter
        import poses_meubles
        vus += poses_meubles.meubles_bien_poses(cm, monde, l)
    except Exception as ex:                                 # noqa: BLE001
        vus += ["", "Meubles posés : contrôle impossible (%s)" % ex]
    try:                                                    # chaînes, câbles, lampes et blocs qui ne tiennent à rien (équipe des routes, 24/12)
        import accroches
        vus += accroches.accroches(cm, monde, l, S / "accroches.json")
    except Exception as ex:                                 # noqa: BLE001
        vus += ["", "Accroches : contrôle impossible (%s)" % ex]
    try:                                                    # colonnes d'air ouvertes dans la mer, les lacs et les rivières (24/12) : terrain/eau_sure.py doit les avoir remplies
        import controle_eau
        vus += controle_eau.murs_d_eau(cm, monde, l)
    except Exception as ex:                                 # noqa: BLE001
        vus += ["", "Murs d'eau : contrôle impossible (%s)" % ex]
    if (S / "points.json").exists():
        vus += controles.points_du_lot(cm, monde, json.loads((S / "points.json").read_text(encoding="utf-8")))
    f = S / "controle.txt"
    ecrire(f, (f.read_text(encoding="utf-8") if f.exists() else "").rstrip("\n") + "\n" + "\n".join(t + vus) + "\n")
    print("\n".join(t[1:3] + vus))


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--apres-regions", action="store_true", help="retire des zones de loot les conteneurs recouverts dans les régions écrites")
    a.add_argument("--monde", type=Path, default=ICI / "sorties/monde", help="dossier qui contient region/ (avec --apres-regions)")
    a.add_argument("--poses", type=Path, default=ICI / "sorties/poses.json")
    a.add_argument("--terrain", type=Path, default=ICI / "cache/plan.pkl")
    a.add_argument("--sortie", type=Path, default=ICI / "sorties/jeu")
    a.add_argument("--sans-blocs", action="store_true", help="ne contrôle pas les points dans les vrais blocs (rapide)")
    o = a.parse_args()
    if o.apres_regions:
        return apres_regions(o.sortie, o.monde, o.poses)
    I = Ile(o.terrain, o.poses)
    r = ICI / "routes/reseau.json"
    I.reseau = json.loads(r.read_text(encoding="utf-8")) if r.exists() else {}
    B = Blocs(I, not o.sans_blocs)
    S = o.sortie
    dit = []

    # avec la carte
    reg, toml = reglages_du_loot(lire_depot("serveur/defaultconfigs/heraliz_loot-server.toml"))
    pack, bilan = zones_de_loot(I, reg)
    dit += bilan
    d = S / "datapacks/heraliz_carte"
    for f in d.rglob("*.json"):
        f.unlink()
    ecrire(d / "pack.mcmeta", json.dumps({"pack": {"pack_format": 15, "description": "HeraliZ - zones de loot de la nouvelle ile"}}, ensure_ascii=False) + "\n")
    for k, v in pack.items():
        l = ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in v["conteneurs"])
        ecrire(d / "data/heraliz_loot/zones" / (k + ".json"), '{\n "nom": %s,\n "actifs": %s,\n "conteneurs": [\n%s\n ]\n}\n' % (json.dumps(v["nom"], ensure_ascii=False), v["actifs"], l))
    effets = zones_a_effets(I)
    ecrire(S / "data/heraliz_zones.json", json.dumps({"zones": effets}, ensure_ascii=False, indent=1) + "\n")
    ecrire(S / "propositions/nappe_de_gaz.json", json.dumps(nappe_de_gaz(I), ensure_ascii=False, indent=1) + "\n")
    radio, froid = effets[0]["points"], effets[1]["points"]

    # dépôt
    terr = territoires(I, json.loads(lire_depot("serveur/config/heralisz_clans/zones.json")))
    ecrire(S / "depot/serveur/config/heralisz_clans/zones.json", json.dumps(terr, ensure_ascii=False, indent=2) + "\n")
    ecrire(S / "depot/serveur/defaultconfigs/heraliz_loot-server.toml", toml)
    for c, t in reglages_du_depot(I, froid).items():
        ecrire(S / "depot" / c, t)
    ext = extractions(I, B, radio)                                   # en premier : leurs clairières changent la végétation
    if I.plan is not None and getattr(I, "clairieres", 0) and o.terrain == ICI / "cache/plan.pkl":            # le plan que lira « assembler.py regions », jamais un autre
        tmp = o.terrain.with_name("%s_%d.tmp" % (o.terrain.stem, os.getpid()))
        tmp.write_bytes(pickle.dumps(dict(I.plan, T={k: v for k, v in I.T.items() if not k.startswith("_")}), 4))
        tmp.replace(o.terrain)
    drapeaux = [(z["id"], *place_du_drapeau(I, B, PLAN.ZONE[z["id"]])) for z in terr]
    arr, part = arrivees(I, terr, radio, froid, {"villes": 200, "loot": 40}, ext)
    chambres = salles(I)
    bunkers = portes_de_bunker(I, B)
    t7 = points_t7(I, B, chambres)
    lieux = noms_de_la_carte(I)
    zomb = zones_de_zombies(I)
    pret = '"rg"' in lire_depot("outils/commandes_serveur.py")        # dépôt sans le lot 12 : ces commandes y seraient refusées
    warps = warps_du_staff(I, B, drapeaux) if pret else avis("protection de la carte et warps du staff pas dans le lot : outils/commandes_serveur.py du dépôt pas à jour") or []
    lot = commandes(I, terr, drapeaux, ext, arr, chambres, bunkers, t7, lieux, zomb, warps, REGLES_CARTE if pret else [])
    ecrire(S / "depot/serveur/commandes" / (VERSION + ".txt"), lot)
    interdit, b = zones_de_construction(I, S, effets, ext)
    dit += b
    c = controler_lot(lot)

    # contrôles
    if len(ext) > 1:
        m = np.array([(e[2], e[4]) for e in ext])
        dm = np.hypot(m[:, None, 0] - m[None, :, 0], m[:, None, 1] - m[None, :, 1]) + np.eye(len(m)) * 1e9
        zz, xx = np.nonzero(I.grande[::16, ::16])
        cv = np.min(np.hypot(xx[:, None] * 16 - DEMI - m[:, 0], zz[:, None] * 16 - DEMI - m[:, 1]), 1)
        dit.append("Extractions : %d, écart entre voisines %.0f à %.0f blocs ; de n'importe où sur la grande île, la plus proche est à %.0f blocs en moyenne, %.0f au pire" % (len(ext), dm.min(), dm.min(1).max(), cv.mean(), cv.max()))
    dit.append("Arrivées : %d zones, %.0f %% de leurs places sont bonnes en moyenne ; places permises sur la grande île : %.0f %%" % (len(arr), 100 * np.mean([e[5] for e in arr] or [0]), part))
    dit.append("Territoires : %d ; drapeaux posés : %d ; salles à carte : %d sur 12 ; portes de bunker : %d sur 2 ; points T7 : %d sur %d ; noms de lieux : %d ; zones de zombies : %d"
               % (len(terr), len(drapeaux), len(chambres), len(bunkers), len(t7), len(T7), len(lieux), len(zomb)))
    machines = recycleurs_poses(I)
    dit.append("Recycleurs de terrain : %d%s" % (len(machines), " (" + ", ".join("%s %d %d %d" % (m[5], *m[:3]) for m in machines) + ")" if machines else ""))
    dit.append("Lot de commandes %s : %d commandes, dont %d warps du staff" % (VERSION, len(c or []), len(warps)))
    dit += ["", "%d point(s) à revoir :" % len(AVIS)] + ["- " + t for t in AVIS] + resume_par_lieu(I, ext, arr, chambres, bunkers, t7, machines, zomb)
    vides = lieux_vides(I, lieux)
    if vides:                                                       # tout en haut : le joueur lit ce nom sur sa carte et ne trouve rien
        dit = ["DÉFAUT : %d lieu(x) nommé(s) sur la carte M et presque vides" % len(vides)] + ["- " + t for t in vides] + [""] + dit
    ecrire(S / "controle.txt", "\n".join(dit) + "\n")
    ecrire(S / "points.json", json.dumps({"extractions": ext, "arrivees": arr, "drapeaux": drapeaux, "salles": chambres, "bunkers": bunkers, "t7": t7, "lieux": lieux, "zombies": zomb, "recycleurs": machines, "warps": warps}, ensure_ascii=False, indent=1) + "\n")
    apercu(I, S / "apercu.jpg", terr, drapeaux, effets, ext, arr, chambres, bunkers, t7, lieux)
    if interdit is not None:
        apercu(I, S / "apercu_bases.jpg", terr, [], effets, ext, [], [], [], [], [], interdit)
    print("\n".join(dit))


if __name__ == "__main__":
    main()
