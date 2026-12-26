"""Film de visite de la nouvelle île (24/12, demande du propriétaire) : tourné dans le VRAI jeu par un client automatique, sur les machines de GitHub
(jeu_essai.py, étape « travelling » de HeraliZ Capture), image par image, puis monté ici avec ffmpeg.

    python outils/film_ile.py ecrire [--parties 5] [--reperage | --reprise] [plans...]      écrit outils/capture/scripts/ci_film_<n>.json : les plans de PLANS,
        répartis entre plusieurs machines ; --reperage : six photos par plan au lieu du film (ci_film_reperage_<n>.json, 2 minutes de machine au lieu de 10) ;
        --reprise : quelques plans à retourner (ci_film_reprise_<n>.json) ; au montage, donner aussi les anciennes parties : le plan le plus récent est pris
    python outils/film_ile.py verifier <carte_ile.zip> [plans...]                la caméra passe-t-elle dans un bloc, ou trop près ? Chaque image de chaque plan,
        dans les vrais blocs de l'île (Release « carte-ile ») ; à refaire à chaque nouvelle île, avant de tourner
    python outils/film_ile.py trajet                                            le chemin calculé ici est-il celui du jeu (Trajet.java) ?
    python outils/film_ile.py monter <dossier des plans .mp4> <film.mp4> [--mo 29] [--carte <dossier>] [--son]      fondus, nom des lieux, titre et fin ; --mo : poids
        voulu ; --carte : l'île vue du ciel au début (fond_carte.tar.gz de la Release « carte-ile », bunkers cachés). Écrit aussi <film>_haute_qualite.mp4,
        <film>_planche.jpg (douze images) et, avec --son, <film>_son.mp4 (ambiances fabriquées par outils/film_son.py)

Tournage : envoyer les scripts sur la branche, lancer « Vrai jeu automatique » avec chacun (les plans reviennent dans l'artefact, film/<plan>.mp4), puis une
dernière fois avec les numéros de ces parties dans « montage » : le film monté est dans l'artefact « film ».
Un plan : {nom, titre écrit à l'écran, points clés [x, y, z de l'œil, lacet, tangage, champ], secondes} et ce que l'étape « travelling » accepte en plus (vers,
heure, nuages, train... : en tête de Travelling.java). Lacet comme F3 : 0 sud (+z), 90 ouest, 180 nord, 270 est ; tangage positif : vers le bas."""
import argparse
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SCRIPTS = RACINE / "outils/capture/scripts"
IPS, TAILLE = 25, (1600, 900)
VUE = 8                                  # morceaux de carte vus autour de la caméra, comme les joueurs
FENETRE = "3200x1800"                    # le jeu dessine deux fois plus grand, chaque image est réduite : bords lisses, feuillages qui ne scintillent pas

# une journée sur l'île : l'aube sur le phare, midi dans les villes, le soir dans le désert et sur la neige, le couchant pour finir ; jamais un bunker (secret voulu
# par le propriétaire, 26/12)
PLANS = [
    {"nom": "phare", "titre": "Pointe du phare", "son": ["mer", "vent"], "secondes": 7.5, "heure": "05:45",
     "points": [[-1520, 67.8, 1560.5], [-1496, 72.3, 1550.5], [-1475, 83.5, 1540.5]], "vers": [[-1440, 88, 1520], [-1438, 97, 1516], [-1437, 106, 1515]]},
    {"nom": "chateau", "titre": "Ruines du château", "son": ["vent", "oiseaux"], "secondes": 7, "heure": "05:35",
     "points": [[-1149, 132.3, 1203], [-1140, 136.5, 1211], [-1132, 147, 1215.5], [-1126, 156, 1216.5]],
     "vers": [[-1112, 140, 1209], [-1109, 140, 1213], [-1095, 140, 1216], [-1078, 141, 1217]]},
    {"nom": "viaduc", "titre": "Viaduc", "son": ["ruisseau", "train"], "secondes": 7.5, "heure": "06:20", "train": [-1161, 114, 0.32],
     "points": [[-1245, 66.5, 28], [-1229, 67, 31.5], [-1215, 68, 42.5], [-1206, 69, 45.5]], "vers": [[-1183, 74, 28]]},
    {"nom": "foret_chenes", "titre": "Forêt", "son": ["feuilles", "oiseaux"], "secondes": 5, "heure": "07:40",
     "points": [[-615.4, 83.1, 1151.5], [-620.2, 83.8, 1149.9], [-625.2, 84.9, 1149.3], [-630.3, 85.8, 1149.9]], "vers": [[-652.2, 88.7, 1147.6]]},
    {"nom": "foret_pente", "titre": "Forêt", "son": ["feuilles", "oiseaux"], "secondes": 5, "heure": "07:40",
     "points": [[-582, 80.9, 1203.3], [-577, 80.1, 1203.9], [-572, 78.7, 1204.3], [-567, 77.6, 1204.7]], "vers": [[-545.1, 77.3, 1206.7]]},
    {"nom": "foret_bouleaux", "titre": "Forêt", "son": ["feuilles", "oiseaux"], "secondes": 5, "heure": "07:40",
     "points": [[1609.3, 73.7, 563.9], [1613.9, 73.4, 561.8], [1618.7, 72.9, 560.4], [1623.7, 72.6, 559.8]], "vers": [[1644.9, 73.5, 553.8]]},
    {"nom": "plateforme", "titre": "Plateforme pétrolière", "son": ["mer", "vent"], "secondes": 6, "heure": "08:30",
     "points": [[-1834, 79, 401], [-1850, 85, 411], [-1869, 91, 415]], "vers": [[-1886, 92, 336]]},
    {"nom": "clairval", "titre": "Clairval", "son": ["vent", "oiseaux"], "secondes": 6, "heure": "10:30",
     "points": [[235, 78, 474, 180, -3], [235.5, 78.6, 457, 180, -6], [234.3, 79.8, 440, 180, -9.7]]},
    {"nom": "bord_de_route", "titre": "Bord de route", "son": ["vent", "oiseaux"], "secondes": 5, "heure": "10:50",
     "points": [[173.5, 75.3, 933.5], [178.5, 75.2, 932.3], [184, 75.6, 932]], "vers": [[182.5, 74.4, 944.5]]},
    {"nom": "camping", "titre": "Camping du lac", "son": ["ruisseau", "oiseaux"], "secondes": 5.5, "heure": "11:00",
     "points": [[-18, 72.8, 817], [-25.5, 75.2, 829], [-33, 79.5, 839]], "vers": [[-44, 74, 855], [-49, 73, 862], [-58, 72, 872]]},
    {"nom": "vertigny_riviere", "titre": "Vertigny", "son": ["ruisseau", "oiseaux"], "secondes": 7, "heure": "11:00",
     "points": [[457, 68.6, 367], [460.5, 68.6, 357], [467, 68.8, 344], [472, 69, 331], [470.8, 69.6, 317]],
     "vers": [[472, 76, 316], [472, 76.5, 314], [471, 78, 305], [470, 81, 280], [467, 86, 255]]},
    {"nom": "vertigny_figuier", "titre": "", "son": ["feuilles", "oiseaux"], "secondes": 5.5, "heure": "11:00",
     "points": [[368, 77, 283.6], [379, 77.6, 284.5], [390, 78.8, 285.8]], "vers": [[425, 90, 290], [425, 93, 290], [425, 97, 290]]},
    {"nom": "vertigny_passerelle", "titre": "", "son": ["vent", "feuilles"], "secondes": 5, "heure": "11:00",
     "points": [[429.8, 115.1, 362, 270, 9], [437, 113.7, 362, 270, 6], [446, 111.9, 362, 270, 2]]},
    {"nom": "barrage", "titre": "Barrage", "son": ["chute"], "secondes": 5.5, "heure": "14:00",
     "points": [[400, 80, -31], [403, 93, -43], [408, 108, -52]], "vers": [[438, 84, -86], [444, 88, -98], [450, 87, -118]]},
    {"nom": "bellerive_arbre", "titre": "Bellerive", "son": ["vent"], "secondes": 6, "heure": "15:30",
     "points": [[-371, 74.2, 1546, 270, -4.5], [-358, 73.8, 1546, 270, -9], [-345, 74.5, 1546, 270, -12.7]]},
    {"nom": "bellerive_tours", "titre": "", "son": ["vent"], "secondes": 5.5, "heure": "15:30",
     "points": [[-128, 84, 1454], [-137, 94, 1450], [-148, 104.5, 1443]], "vers": [[-149, 95, 1425], [-149, 98, 1423], [-149.5, 97, 1414]]},
    {"nom": "aerodrome", "titre": "Aérodrome", "son": ["vent"], "secondes": 5.5, "heure": "09:30",
     "points": [[157.5, 80.6, -943], [167, 83, -955.5], [181, 85.6, -961.5]], "vers": [[188, 79, -926]]},
    {"nom": "prison", "titre": "Prison", "son": ["interieur"], "secondes": 6, "heure": "12:00",
     "points": [[1566, 81.8, -1111.5, 90, 5.5], [1550, 81.8, -1111.5, 90, 3], [1536, 81.8, -1111.5, 90, 1]]},
    {"nom": "labo", "titre": "Labo sous-marin", "son": ["sous_eau"], "secondes": 6.5, "heure": "12:00", "luminosite": 1,
     "points": [[1886, 46, 1773], [1870, 43, 1762], [1857, 40.4, 1747]], "vers": [[1838, 33, 1724]]},
    {"nom": "arctique", "titre": "Arctique", "son": ["neige", "mer"], "secondes": 6, "heure": "10:00",
     "points": [[-243, 67.9, -1236.5], [-260, 69.7, -1239], [-279.5, 74.4, -1237.3]], "vers": [[-292.5, 72.3, -1262.5], [-295, 75, -1266], [-299.5, 77.7, -1271]]},
    {"nom": "marbois", "titre": "Marbois", "son": ["feuilles", "oiseaux"], "secondes": 5.5, "heure": "17:00",
     "points": [[-1373, 97.5, -123], [-1363, 93.6, -138], [-1351.5, 88.8, -151]], "vers": [[-1337, 91, -186]]},
    {"nom": "mirage_porte", "titre": "Mirage", "son": ["sable"], "secondes": 7.5, "heure": "17:20",
     "points": [[1151, 75.2, 289], [1168, 76, 281.9], [1182, 76, 279], [1192.5, 76, 278.6]], "vers": [[1196, 77, 279], [1203, 77, 279], [1215, 77, 279], [1229, 77, 279]]},
    {"nom": "mirage_caravanserail", "titre": "", "son": ["sable"], "secondes": 5.5, "heure": "17:20",
     "points": [[1211.5, 78, 140, 180, -4], [1211.5, 82.5, 141, 180, 7], [1211.5, 89, 141.4, 180, 20]]},
    {"nom": "radio_roue", "titre": "Radio", "son": ["radiation"], "secondes": 6, "heure": "17:30",
     "points": [[1286, 78.7, 1356.5, 270, -8.4], [1298, 80, 1356.5, 270, -10], [1310, 81.8, 1356.5, 270, -11.8]]},
    {"nom": "avion", "titre": "Avion écrasé", "son": ["feuilles", "vent"], "secondes": 7.5, "heure": "18:00",
     "points": [[-1620.2, 79.2, 92.6], [-1628.8, 82.2, 81.4], [-1638, 86, 76], [-1647, 93, 73.6], [-1655, 99, 73.5]],
     "vers": [[-1640, 81, 72], [-1650, 82, 62], [-1660, 81, 50], [-1670, 80, 36], [-1676, 80, 27]]},
    {"nom": "belcourt_ligne", "titre": "Belcourt", "son": ["neige"], "secondes": 5.5, "heure": "18:00",
     "points": [[-932.5, 101.8, -802.5], [-938.5, 105.3, -790], [-945.5, 110, -776.5]], "vers": [[-964, 113, -752]]},
    {"nom": "belcourt_nuit", "titre": "", "son": ["neige"], "secondes": 6, "heure": ["19:05", "19:15"],
     "points": [[-757, 86.4, -949.5], [-775, 83, -946.5], [-793, 80.8, -941]], "vers": [[-850, 80, -950]]},
    {"nom": "couchant", "titre": "", "son": ["mer", "vent"], "secondes": 8, "heure": ["18:08", "18:45"],
     "points": [[1444, 83.7, -949, 90, -1.7], [1420, 88.5, -949, 90, 0], [1395, 97, -949, 90, 3.7]]},
]
# ce que le montage lit seulement (le reste part dans le script)
MONTAGE = ("titre", "nom", "son")


# ------------------------------------------------------------------------------------------------ le chemin de la caméra (jumeau de Trajet.java : mêmes noms)
X, Y, Z, LACET, TANGAGE, CHAMP, N = range(7)
DEGRE, FIN, DOUX = 0.15, 4000, 0.22


def proche(a, autre):
    return a - 360 * math.floor((a - autre + 180) / 360)


def ecart(a, b):
    return math.sqrt(sum((b[i] - a[i]) ** 2 for i in (X, Y, Z)) + sum(((b[i] - a[i]) * DEGRE) ** 2 for i in (LACET, TANGAGE)))


def avance(t, duree, elan, bout):
    if t > duree / 2:
        return 2 * avance(duree / 2, duree, elan, bout) - avance(duree - t, duree, elan, bout)
    x = min(1, t / elan)
    return bout * min(t, elan) + (1 - bout) * elan * (x ** 3 - x ** 4 / 2) + max(0, t - elan)


def courbe(cles, vises):
    n, suivi = len(cles), vises is not None and len(vises) == len(cles) > 1
    if vises is not None and len(vises) not in (1, n):
        raise SystemExit("« vers » : un point, ou un par point clé (%d points, %d regards)" % (n, len(vises)))
    p, t = [], [0.0] * n
    for i, c in enumerate(cles):
        q = [float(v) for v in c] + [0.0] * 3
        if vises is not None:
            q[LACET] = q[TANGAGE] = 0.0
            q[N:] = [float(v) for v in vises[i if suivi else 0]]
        if i:
            q[LACET] = proche(q[LACET], p[-1][LACET])
            t[i] = t[i - 1] + math.sqrt(max(1e-3, ecart(p[-1], q)))
        p.append(q)
    m = [[0.0] * (N + 3) for _ in range(n)]
    for j in range(N + 3 if n > 1 else 0):
        for i in range(1, n - 1):
            a, b = t[i] - t[i - 1], t[i + 1] - t[i]
            m[i][j] = ((p[i + 1][j] - p[i][j]) / b * a + (p[i][j] - p[i - 1][j]) / a * b) / (a + b)
        d, e = (p[1][j] - p[0][j]) / (t[1] - t[0]), (p[-1][j] - p[-2][j]) / (t[-1] - t[-2])
        m[0][j] = d if n == 2 else 1.5 * d - 0.5 * m[1][j]
        m[-1][j] = e if n == 2 else 1.5 * e - 0.5 * m[-2][j]
    c, i = [], 0
    for k in range(FIN + 1):
        u = t[-1] * k / FIN
        while i < n - 2 and t[i + 1] < u:
            i += 1
        if n == 1:
            q = list(p[0])
        else:
            h = t[i + 1] - t[i]
            x = (u - t[i]) / h
            a, b, d, e = 2 * x ** 3 - 3 * x * x + 1, (x ** 3 - 2 * x * x + x) * h, 3 * x * x - 2 * x ** 3, (x ** 3 - x * x) * h
            q = [a * p[i][j] + b * m[i][j] + d * p[i + 1][j] + e * m[i + 1][j] for j in range(N + 3)]
        if vises is not None:
            a, b, d = (q[N + v] - q[v] for v in (X, Y, Z))
            q[LACET], q[TANGAGE] = math.degrees(math.atan2(-a, d)), -math.degrees(math.atan2(b, math.hypot(a, d)))
            if k:
                q[LACET] = proche(q[LACET], c[-1][LACET])
        c.append(q[:N])
    return c


def trajet(plan, images=None):
    """[x, y, z, lacet, tangage, champ] de chaque image d'un plan."""
    duree = plan.get("secondes", 8)
    nombre = images or plan.get("images") or round(duree * plan.get("ips", IPS))
    c = courbe([list(p) + ([70] if len(p) == 5 else []) + ([0, 0, 70] if len(p) == 3 else []) for p in plan["points"]], plan.get("vers"))
    longueurs = [0.0]
    for a, b in zip(c, c[1:]):
        longueurs.append(longueurs[-1] + max(1e-9, ecart(a, b)))
    r, bout = max(1e-6, min(plan.get("elan", 1.5), duree / 2.5)), plan.get("bout", 0.25)
    fin, i, b = avance(duree, duree, r, bout), 0, []
    for k in range(nombre):
        s = 0 if nombre == 1 else longueurs[-1] * avance(duree * k / (nombre - 1), duree, r, bout) / fin
        while i < len(c) - 2 and longueurs[i + 1] < s:
            i += 1
        f = max(0, min(1, (s - longueurs[i]) / (longueurs[i + 1] - longueurs[i])))
        b.append([c[i][j] + (c[i + 1][j] - c[i][j]) * f for j in range(N)])
    sigma = DOUX * nombre / duree                                   # aucun à-coup aux points clés
    r = min(nombre - 1, math.ceil(3 * sigma))
    if sigma < 0.5 or r < 1:
        return b
    poids = [math.exp(-0.5 * d * d / (sigma * sigma)) for d in range(-r, r + 1)]
    lu = lambda i, j: 2 * b[0][j] - b[-i][j] if i < 0 else 2 * b[-1][j] - b[2 * nombre - 2 - i][j] if i >= nombre else b[i][j]  # noqa: E731
    return [[sum(w * lu(k + d, j) for w, d in zip(poids, range(-r, r + 1))) / sum(poids) for j in range(N)] for k in range(nombre)]


def comparer_trajet():
    """Le même chemin ici et dans le jeu : Trajet.java compilé et lancé à part, sur chaque plan."""
    src = RACINE / "modules/capture/src/client/java/fr/heraliz/capture/client/Trajet.java"
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        essai = ["package fr.heraliz.capture.client;", "public class Essai { public static void main(String[] a) {"]
        for p in PLANS:
            cles = [list(q) + ([70] if len(q) == 5 else []) + ([0, 0, 70] if len(q) == 3 else []) for q in p["points"]]
            java = lambda t: "new double[][]{%s}" % ", ".join("{%s}" % ", ".join(repr(float(v)) for v in q) for q in t) if t else "null"  # noqa: E731
            s = p.get("secondes", 8)
            essai.append("{ Trajet t = new Trajet(%s, %s, %d, %r, %r, %r); for (int k = 0; k < t.nombre(); k++) for (double v : t.image(k)) System.out.println(v); }"
                         % (java(cles), java(p.get("vers")), round(s * IPS), float(s), float(p.get("elan", 1.5)), float(p.get("bout", 0.25))))
        (d / "Essai.java").write_text("\n".join(essai + ["}}"]), encoding="utf-8")
        subprocess.run(["javac", "-d", str(d), str(src), str(d / "Essai.java")], check=True)
        sortie = subprocess.run(["java", "-cp", str(d), "fr.heraliz.capture.client.Essai"], check=True, stdout=subprocess.PIPE).stdout.decode().split()
    ici = [v for p in PLANS for q in trajet(p) for v in q]
    assert len(ici) == len(sortie), (len(ici), len(sortie))
    pire = max(abs(a - float(b)) for a, b in zip(ici, sortie))
    print("chemin de %d plans : écart le plus grand entre Trajet.java et film_ile.py : %.2g" % (len(PLANS), pire))
    return 0 if pire < 1e-6 else 1


# ------------------------------------------------------------------------------------------------ scripts du tournage
def ecrire(parties, reperage, reprise, voulus):
    plans = [p for p in PLANS if not voulus or p["nom"] in voulus]
    lots = [[] for _ in range(min(parties, len(plans)))]
    for p in sorted(plans, key=lambda p: -p.get("secondes", 8)):      # la partie la moins chargée prend le plan suivant, le plus long d'abord
        min(lots, key=lambda l: sum(q.get("secondes", 8) + 3 for q in l)).append(p)
    base = "ci_film_reperage_%d.json" if reperage else "ci_film_reprise_%d.json" if reprise else "ci_film_%d.json"
    for f in SCRIPTS.glob(base.replace("%d", "*")):
        if re.fullmatch(base.replace("%d", r"\d+"), f.name):
            f.unlink()
    for n, lot in enumerate(lots, 1):
        etapes = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"},
                  {"console": "weather clear 100000"}, {"console": "brume leger 0"},    # sinon le serveur la tire au sort : chaque partie aurait la sienne
                  {"profil": "qualite"}, {"lumiere_douce": True}, {"attendre": 40}]
        for p in sorted(lot, key=plans.index):
            h = p.get("heure", "12:00")
            etapes.append({"console": "cycle heure " + (h if isinstance(h, str) else h[0])})
            # pose longue : la brume d'une zone quittée (radiation, froid, désert) met six secondes à s'effacer
            e = {"travelling": p["nom"], **{k: v for k, v in p.items() if k not in MONTAGE}, "taille": list(TAILLE), "vue": VUE, "pose": p.get("pose", 240)}
            etapes.append({**e, "images": 6, "pose": p.get("pose", 60)} if reperage else e)
        s = {"_lisez_moi": ["Film de la nouvelle île (%d sur %d) : %s." % (n, len(lots), ", ".join(p["nom"] for p in sorted(lot, key=plans.index))),
                            "Écrit par outils/film_ile.py ecrire : changer les plans là-bas, jamais ici."],
             "options": {"vue": VUE, "largeur": 960, "carte": "carte-ile", "taille": "1600x900" if reperage else FENETRE}, "depart": 120, "etapes": etapes + [{"fin": True}]}
        (SCRIPTS / (base % n)).write_text(re.sub(r"\n {4,}|\n {3}(?=[\]}])", " ", json.dumps(s, ensure_ascii=False, indent=1)) + "\n", encoding="utf-8")
        print("%s : %s (%d s de film)" % (base % n, ", ".join(p["nom"] for p in lot), sum(p.get("secondes", 8) for p in lot)))
    return 0


# ------------------------------------------------------------------------------------------------ la caméra dans les vrais blocs
# ce que l'œil traverse sans gêne : l'air, l'eau et les petites plantes
PASSE = re.compile(r":(air|cave_air|void_air|light|barrier|structure_void|water|bubble_column|snow|vine|grass|fern|tall_grass|large_fern|seagrass|tall_seagrass|kelp|kelp_plant|lily_pad|"
                   r"dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|couche_.*|herbe.*|fleur.*|tache.*|jonchee.*|papiers.*|cables_au_sol.*|flaque.*)$")


class Ile:
    """Blocs de l'île lus dans le zip de la Release « carte-ile », tronçon par tronçon."""

    def __init__(self, archive):
        self.z, self.regions, self.troncons = zipfile.ZipFile(archive), {}, {}
        for n in self.z.namelist():
            m = re.search(r"(?:^|/)region/r\.(-?\d+)\.(-?\d+)\.mca$", n)
            if m:
                self.regions[int(m[1]), int(m[2])] = n

    def __call__(self, x, y, z):
        import carte_monde as cm
        cx, cz = x >> 4, z >> 4
        if (cx, cz) not in self.troncons:
            s, r = {}, self.regions.get((cx >> 5, cz >> 5))
            if r:
                if isinstance(r, str):
                    r = self.regions[cx >> 5, cz >> 5] = self.z.read(r)
                ou = (struct.unpack_from(">I", r, ((cz & 31) * 32 + (cx & 31)) * 4)[0] >> 8) * 4096
                if ou:
                    c = cm.lire_chunk(zlib.decompress(r[ou + 5:ou + 4 + struct.unpack_from(">I", r, ou)[0]]))
                    s = {q["Y"]: (q["pal"], cm.indices(q["data"], len(q["pal"]), 4096, 4)) for q in c["sections"] if q["pal"]}
            self.troncons[cx, cz] = s
        s = self.troncons[cx, cz].get(y >> 4)
        return s[0][s[1][(y & 15) << 8 | (z & 15) << 4 | (x & 15)]] if s else "minecraft:air"


def feuillages(chemin, voisins, faits, pres=3.0):
    """Les arbres et les fourrés débordent de leurs cases : distance de l'œil à leur face la plus proche, et part de l'image couverte par des feuilles à moins de
    3 blocs. (distance, image, modèle et pied), (part, image)."""
    import numpy as np
    from PIL import Image, ImageDraw
    import changements_film as C
    proche_, couvre = (99.0, 0, ""), (0.0, 0)
    pas = np.linspace(0, 1, 5)
    for nom, vers, *pied in voisins:
        q = C.tourner(np.concatenate([v[0] for _, v in faits[nom]]), vers) + np.array(pied, float)
        a = [q[:, 0] + (q[:, 1] - q[:, 0]) * u for u in pas]
        b = [q[:, 3] + (q[:, 2] - q[:, 3]) * u for u in pas]
        points = np.concatenate([x + (y - x) * v for x, y in zip(a, b) for v in pas])
        for k in range(0, len(chemin), 2):
            d = float(np.sqrt(((points - np.array(chemin[k][:3])) ** 2).sum(1).min()))
            if d < proche_[0]:
                proche_ = (d, k, "%s au pied %d %d %d" % (nom, *pied))
            if d < pres:
                bouts, av = C.ecran(chemin[k], q)
                im = Image.new("1", (160, 90))
                for f, n, z in zip(bouts / 10, av.min(1), np.linalg.norm(q.mean(1) - np.array(chemin[k][:3]), axis=1)):
                    if n > 0.05 and z < pres:
                        ImageDraw.Draw(im).polygon([tuple(p) for p in f], fill=1)
                couvre = max(couvre, (float(np.asarray(im).mean()), k))
    return proche_, couvre


def verifier(archive, voulus, marge=0.45):
    """Distance de l'œil au bloc le plus proche à chaque image, et part de l'image bouchée par un bloc à moins de 2,5 blocs ; de même pour les vraies feuilles."""
    sys.path[:0] = [str(RACINE / "outils"), str(RACINE / "outils/capture")]
    import changements_film as C
    ile, fautes, faits = Ile(archive), 0, C.modeles()
    regions = dict(ile.regions)
    for p in PLANS:
        if voulus and p["nom"] not in voulus:
            continue
        chemin, pire, bouche = trajet(p), (9.0, 0, ""), (0.0, 0)
        for k, (x, y, z, lacet, tangage, champ) in enumerate(chemin):
            for bx in range(math.floor(x) - 2, math.floor(x) + 3):
                for by in range(math.floor(y) - 2, math.floor(y) + 3):
                    for bz in range(math.floor(z) - 2, math.floor(z) + 3):
                        d = math.sqrt(sum(max(b - v, 0, v - b - 1) ** 2 for b, v in ((bx, x), (by, y), (bz, z))))
                        if d < pire[0] and not PASSE.search(ile(bx, by, bz)):
                            pire = (d, k, "%s en %d %d %d" % (ile(bx, by, bz).split(":")[1], bx, by, bz))
            if k % 5:
                continue
            a, b, th, n = math.radians(lacet), math.radians(tangage), math.tan(math.radians(champ) / 2), 0
            for i in range(-4, 5):
                for j in range(-2, 3):
                    u, v = th * TAILLE[0] / TAILLE[1] * i / 4.5, th * j / 2.5
                    dx, dy, dz = -math.cos(a) * u, v, 1.0                   # à droite, en haut, devant
                    dy, dz = dy * math.cos(b) - dz * math.sin(b), dy * math.sin(b) + dz * math.cos(b)
                    dx, dz = dx - math.sin(a) * dz, -math.sin(a) * u + math.cos(a) * dz
                    n += any(not PASSE.search(ile(math.floor(x + dx * t / 4), math.floor(y + dy * t / 4), math.floor(z + dz * t / 4))) for t in range(1, 11))
            bouche = max(bouche, (n / 45, k))
        long = sum(math.dist(a[:3], b[:3]) for a, b in zip(chemin, chemin[1:]))
        vite = max(math.dist(a[:3], b[:3]) for a, b in zip(chemin, chemin[1:])) * IPS
        tourne = max(math.hypot(a[LACET] - b[LACET], a[TANGAGE] - b[TANGAGE]) for a, b in zip(chemin, chemin[1:])) * IPS
        xs, zs = [int(c[0]) for c in chemin], [int(c[2]) for c in chemin]
        feuille, couvre = feuillages(chemin, [a for a in C.pieds(ile.z, regions, min(xs) - 18, min(zs) - 18, max(xs) + 18, max(zs) + 18) if a[0] in faits], faits)
        mauvais = pire[0] < marge or bouche[0] > 0.35 or feuille[0] < marge or couvre[0] > 0.35
        fautes += mauvais
        print("%s %-22s %5.1f blocs, %4.1f blocs/s et %4.1f °/s au plus ; au plus près : %.2f (image %d, %s) ; bouché à %d %% (image %d) ; "
              "feuillage : %.2f (image %d, %s), couvre %d %% (image %d)" % (
            "À REVOIR" if mauvais else "bon     ", p["nom"], long, vite, tourne, pire[0], pire[1] + 1, pire[2] or "rien", 100 * bouche[0], bouche[1] + 1,
            feuille[0], feuille[1] + 1, feuille[2] or "rien", 100 * couvre[0], couvre[1] + 1))
    return 1 if fautes else 0


# ------------------------------------------------------------------------------------------------ montage
POLICES = RACINE / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
FONDU, OUVERTURE = 0.6, 5.8              # secondes : fondu entre deux plans, carte vue du ciel au début
DROITS = ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def ffmpeg(*a, entree=None):
    return subprocess.run(["ffmpeg", "-v", "error", "-y"] + [str(x) for x in a], input=entree, check=True)


def texte(fichier, lignes, ou):
    """Image transparente avec ce texte (police du serveur), ombre douce ; lignes : [(texte, taille, gras)] ; ou : « coin » (en bas à gauche), « gauche », « bas » (centré)."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    polices = [ImageFont.truetype(str(POLICES / ("dmsans_bold.ttf" if gras else "dmsans_medium.ttf")), taille) for _, taille, gras in lignes]
    hauts = [round(taille * 1.22) for _, taille, _ in lignes]
    y = TAILLE[1] - 64 - sum(hauts) if ou == "coin" else round(TAILLE[1] * (0.76 if ou == "bas" else 0.5) - sum(hauts) / 2)
    masque = Image.new("L", TAILLE, 0)
    d = ImageDraw.Draw(masque)
    for (mots, taille, _), police, haut in zip(lignes, polices, hauts):
        d.text((72 if ou == "coin" else 118 if ou == "gauche" else (TAILLE[0] - d.textlength(mots, font=police)) / 2, y), mots, font=police, fill=255)
        y += haut
    ombre = Image.new("L", TAILLE, 0)
    ombre.paste(masque, (0, 2))
    ombre = Image.eval(ombre.filter(ImageFilter.GaussianBlur(9)), lambda v: min(255, round(v * 1.5)))
    image = Image.new("RGBA", TAILLE, (0, 0, 0, 0))
    image.putalpha(Image.eval(ombre, lambda v: round(v * 0.62)))
    image.alpha_composite(Image.merge("RGBA", [Image.new("L", TAILLE, 255)] * 3 + [masque]))
    image.save(fichier)
    return fichier


def ouverture(dossier, sortie, vers, secondes=OUVERTURE):
    """L'île entière vue du ciel (carte_monde.py --echelle 1), puis la caméra plonge vers le premier plan."""
    from PIL import Image
    c = json.loads((Path(dossier) / "carte.json").read_text(encoding="utf-8"))
    ile = Image.new("RGB", (c["pixelsLargeur"], c["pixelsHauteur"]))
    for i in range(c["colonnes"]):
        for j in range(c["lignes"]):
            ile.paste(Image.open(Path(dossier) / ("satellite_%d_%d.png" % (i, j))).convert("RGB"), (i * c["tuile"], j * c["tuile"]))
    niveaux = [ile]                                                 # petites versions, pour réduire sans scintiller
    while min(niveaux[-1].size) > 900:
        niveaux.append(niveaux[-1].resize([v // 2 for v in niveaux[-1].size], Image.BOX))
    k, n = c["blocsParPixel"], round(secondes * IPS)
    but = [(v - o) / k for v, o in zip(vers, (c["x0"], c["z0"]))]
    # l'île entière à droite (le titre est sur la mer, à gauche) ; largeur de l'image au début et à la fin, en points de la carte
    centre, large, fin = [(v - o) / k for v, o in zip((-1150, -100), (c["x0"], c["z0"]))], 8200 / k, 560 / k
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % TAILLE, "-r", str(IPS), "-i", "-", "-vf",
                          "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p"] + DROITS + ["-c:v", "libx264", "-preset", "fast", "-crf", "12", str(sortie)], stdin=subprocess.PIPE)
    for i in range(n):
        u = i / (n - 1)
        a = max(0, (u - 0.36) / 0.64)                               # d'abord presque immobile (le titre), puis la plongée
        e = 0.04 * u + 0.96 * a ** 3 * (10 - 15 * a + 6 * a * a)
        l = large * (fin / large) ** e
        g = (1 - l / large) / (1 - fin / large)                     # le but reste au même endroit de l'image pendant la plongée
        x, z = (centre[q] + (but[q] - centre[q]) * g for q in (0, 1))
        h, r = l * TAILLE[1] / TAILLE[0], 0
        while r + 1 < len(niveaux) and l / 2 ** (r + 1) >= TAILLE[0]:
            r += 1
        s = 2 ** r
        im = niveaux[r].transform(TAILLE, Image.EXTENT, [v / s for v in (x - l / 2, z - h / 2, x + l / 2, z + h / 2)], Image.BICUBIC, fillcolor=niveaux[0].getpixel((2, 2)))
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ouverture : ffmpeg a échoué")
    return sortie


def duree(video):
    return float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(video)], check=True,
                                stdout=subprocess.PIPE).stdout.decode().strip().strip(",")) / IPS


def fluidite(video):
    """Plus gros à-coup d'un plan : écart d'une image à la suivante, comparé à la moyenne des douze autour (une caméra régulière reste sous 15 %)."""
    import numpy as np
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "scale=320:180,format=gray", "-f", "rawvideo", "-"], check=True, stdout=subprocess.PIPE).stdout
    v = np.frombuffer(b, np.uint8).reshape(-1, 180, 320).astype(np.float32)
    e = np.abs(np.diff(v, axis=0)).mean((1, 2))
    autour = np.convolve(np.pad(e, 6, mode="edge"), np.ones(13) / 13, "valid")
    saut = np.abs(e - autour) / np.maximum(autour, 0.5)
    k = int(saut.argmax())
    print("%-22s %3d images, luminosité %3.0f, %4.1f d'écart entre deux images ; plus gros à-coup : %.0f %% (image %d)" % (Path(video).stem, len(v), v.mean(), e.mean(), 100 * saut[k], k + 2),
          flush=True)


def planche(film, instants, sortie):
    """Douze images du film, trois par ligne."""
    from PIL import Image
    choix = [instants[round(i * (len(instants) - 1) / 11)] for i in range(12)]
    l, h = 800, 450
    o = Image.new("RGB", (3 * l, 4 * h))
    for i, s in enumerate(choix):
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.2f" % s, "-i", str(film), "-frames:v", "1", "-vf", "scale=%d:%d" % (l, h), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                           check=True, stdout=subprocess.PIPE).stdout
        o.paste(Image.frombytes("RGB", (l, h), b), (i % 3 * l, i // 3 * h))
    o.save(sortie, quality=88)


def monter(dossier, sortie, mo, carte, son, brouillon, voulus):
    sortie = Path(sortie)
    trouves = {f.stem: f for f in sorted(Path(dossier).rglob("*.mp4"))}
    plans = [p for p in PLANS if p["nom"] in trouves and (not voulus or p["nom"] in voulus)]
    absents = [p["nom"] for p in PLANS if p["nom"] not in trouves]
    print("%d plans%s" % (len(plans), " ; ABSENTS : " + ", ".join(absents) if absents else ""), flush=True)
    if not brouillon:
        for p in plans:
            fluidite(trouves[p["nom"]])
    with tempfile.TemporaryDirectory(dir=sortie.parent) as d:
        d = Path(d)
        suite = [(trouves[p["nom"]], [(p["titre"], 40, False)] if p.get("titre") else None, "coin") for p in plans]
        if carte:
            fin = plans[0]["points"][-1]
            suite.insert(0, (ouverture(carte, d / "ouverture.mp4", (fin[0], fin[2])), [("HeraliZ", 118, True), ("La nouvelle île", 46, False)], "gauche"))
        suite[-1] = (suite[-1][0], [("play.heraliz.fr", 76, True)], "bas")
        durees, entrees, g = [duree(f) for f, _, _ in suite], [], []
        for i, (f, _, _) in enumerate(suite):
            entrees += ["-i", f]
            g.append("[%d:v]fps=%d,settb=AVTB,setpts=PTS-STARTPTS,format=yuv444p[v%d]" % (i, IPS, i))
        for i, (_, mots, ou) in enumerate(suite):
            if not mots:
                continue
            entrees += ["-loop", "1", "-framerate", IPS, "-t", durees[i], "-i", texte(d / ("titre_%d.png" % i), mots, ou)]
            # titre d'ouverture dès la première image : c'est elle que montrent les aperçus (Discord...)
            entre, sort = {"gauche": (None, 3.4), "bas": (durees[i] - 5.2, None), "coin": (0.9, durees[i] - 1.5)}[ou]
            g.append("[%d:v]format=rgba%s%s[t%d]" % (sum(1 for x in entrees if x == "-i") - 1, "" if entre is None else ",fade=t=in:st=%.2f:d=0.8:alpha=1" % entre,
                                                    "" if sort is None else ",fade=t=out:st=%.2f:d=0.6:alpha=1" % sort, i))
            g.append("[v%d][t%d]overlay=format=yuv444:shortest=1,format=yuv444p[w%d]" % (i, i, i))
        nom, passe = lambda i: "[w%d]" % i if suite[i][1] else "[v%d]" % i, durees[0]  # noqa: E731
        avant = nom(0)
        for i in range(1, len(suite)):
            g.append("%s%sxfade=transition=fade:duration=%.2f:offset=%.2f[x%d]" % (avant, nom(i), FONDU, passe - FONDU, i))
            avant, passe = "[x%d]" % i, passe + durees[i] - FONDU
        g.append("%sfade=t=out:st=%.2f:d=1.2,%sformat=yuv420p[film]" % (avant, passe - 1.2, "scale=800:-2," if brouillon else ""))
        if brouillon:
            ffmpeg(*entrees, "-filter_complex", ";".join(g), "-map", "[film]", *DROITS, "-c:v", "libx264", "-preset", "veryfast", "-crf", 27, sortie)
            print("%s : brouillon de %.0f s" % (sortie.name, passe))
            return 0
        maitre, belle = d / "maitre.mp4", sortie.with_name(sortie.stem + "_haute_qualite.mp4")
        ffmpeg(*entrees, "-filter_complex", ";".join(g), "-map", "[film]", *DROITS, "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, maitre)
        print("monté : %.0f s" % passe, flush=True)
        bande, t, instants = None, 0, []
        for (f, _, _), s in zip(suite, durees):
            instants.append((t, t + s, next((p.get("son", []) for p in plans if trouves[p["nom"]] == f), ["mer", "vent"]), f.stem))
            t += s - FONDU
        if son:                                                      # ambiances fabriquées par le calcul (film_son.py) : <film>_son.mp4
            sys.path.insert(0, str(RACINE / "outils"))
            import film_son
            bande = film_son.bande(instants, d / "son.wav")
        ffmpeg("-i", maitre, *DROITS, "-c:v", "libx264", "-preset", "medium", "-crf", 20, "-movflags", "+faststart", belle)
        debit = int((mo * 8e6 - (128e3 * passe if son else 0)) / passe * 0.985)
        for n in (1, 2):                                             # deux passages : la meilleure image possible pour ce poids
            ffmpeg("-i", maitre, *DROITS, "-c:v", "libx264", "-preset", "slow", "-b:v", debit, "-pass", n, "-passlogfile", d / "passe", "-an",
                   *(["-f", "null", "/dev/null"] if n == 1 else ["-movflags", "+faststart", sortie]))
        planche(sortie, [min(passe - 1.6, (a + b) / 2) if i < len(instants) - 1 else passe - 2 for i, (a, b, _, _) in enumerate(instants)],
                sortie.with_name(sortie.stem + "_planche.jpg"))
        if bande:
            ffmpeg("-i", sortie, "-i", bande, "-c:v", "copy", "-af", "loudnorm=I=-19:TP=-2:LRA=9", "-ar", 48000, "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                   sortie.with_name(sortie.stem + "_son.mp4"))
    print("%s : %.0f s, %.1f Mo ; %s : %.0f Mo" % (sortie.name, passe, sortie.stat().st_size / 1e6, belle.name, belle.stat().st_size / 1e6))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="quoi", required=True)
    e = sp.add_parser("ecrire")
    e.add_argument("plans", nargs="*")
    e.add_argument("--parties", type=int, default=5)
    e.add_argument("--reperage", action="store_true")
    e.add_argument("--reprise", action="store_true")
    v = sp.add_parser("verifier")
    v.add_argument("archive")
    v.add_argument("plans", nargs="*")
    sp.add_parser("trajet")
    m = sp.add_parser("monter")
    m.add_argument("dossier")
    m.add_argument("sortie")
    m.add_argument("plans", nargs="*")
    m.add_argument("--mo", type=float, default=29, help="poids voulu")
    m.add_argument("--carte", help="dossier de fond_carte.tar.gz : ouverture sur l'île vue du ciel")
    m.add_argument("--son", action="store_true", help="en plus, <film>_son.mp4 avec les ambiances de film_son.py")
    m.add_argument("--brouillon", action="store_true", help="petite vidéo vite faite, pour juger l'ordre et les titres")
    a = ap.parse_args()
    if a.quoi == "ecrire":
        return ecrire(a.parties, a.reperage, a.reprise, a.plans)
    if a.quoi == "verifier":
        return verifier(a.archive, a.plans)
    if a.quoi == "monter":
        return monter(a.dossier, a.sortie, a.mo, a.carte, a.son, a.brouillon, a.plans)
    return comparer_trajet()


if __name__ == "__main__":
    sys.exit(main())
