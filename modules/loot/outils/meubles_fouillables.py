#!/usr/bin/env python3
"""Meubles de la nouvelle île que l'on peut FOUILLER (24/12) : conteneurs heraliz_loot:<niveau>_<meuble>, au modèle du meuble heraliz_decors:<meuble>.
Écrit tout ce qu'il leur faut, jamais à la main :
  - assets/heraliz_loot/meubles_fouillables.json : conteneurs [meuble, niveau] et, par meuble, cases, collisions, matière, lumière (lu des deux côtés) ;
  - états de bloc et objets (tous au modèle de secours : le jeu met à la place celui du meuble, fr.heraliz.loot.client.ModelesMeubles) ;
  - noms en français, anglais et russe (un par meuble, sans son niveau) ; étiquette de blocs heraliz_loot:meubles_fouillables (touche de TaCZ).

Sources : la liste et les cases (outils/ile/donnees/meubles_fouillables.json et conteneurs.json, écrits par faire_fouillables.py) ; les collisions et la
lumière des meubles livrés (toutes les tables Java du module monde : BlocsMeubles…, BlocsRue2, FormesRue) ; les noms et matières ci-dessous. Un meuble pas encore livré reçoit
une boîte simple : à relancer quand il arrive (outils/verifier.py loot le demande).
Contrôle aussi les conteneurs qui restent ouverts une fois fouillés (28/12) : liste conteneurs_ouvrables.json contre états de bloc et modèles « _ouvert ».

    python modules/loot/outils/meubles_fouillables.py [--verifier] [--donnees DOSSIER] [--monde DOSSIER]"""
import argparse
import json
import re
import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1]
DEPOT = MODULE.parents[1]
COMMUN, CLIENT, SERVEUR = (MODULE / "src" / c / "resources" for c in ("commun", "client", "serveur"))
ASSETS = CLIENT / "assets/heraliz_loot"
SORTIE = COMMUN / "assets/heraliz_loot/meubles_fouillables.json"
LANGUES = {"fr_fr": COMMUN / "assets/heraliz_loot/lang/fr_fr.json", "en_us": ASSETS / "lang/en_us.json", "ru_ru": COMMUN / "assets/heraliz_loot/lang/ru_ru.json"}
ETIQUETTE = SERVEUR / "data/heraliz_loot/tags/blocks/meubles_fouillables.json"
# meuble | matière (bruit en l'ouvrant : bois, metal, carton, plastique, tissu) | français | anglais | russe
NOMS = """
cuisine_meuble_bas|bois|Meuble de cuisine|Kitchen cabinet|Кухонная тумба
cuisine_evier|bois|Meuble sous évier|Sink cabinet|Тумба под раковиной
cuisine_meuble_haut|bois|Placard mural|Wall cabinet|Навесной шкаф
cuisine_meuble_casse|bois|Meuble de cuisine cassé|Broken kitchen cabinet|Сломанная кухонная тумба
refrigerateur|metal|Réfrigérateur|Refrigerator|Холодильник
refrigerateur_ouvert|metal|Réfrigérateur ouvert|Open refrigerator|Открытый холодильник
refrigerateur_tombe|metal|Réfrigérateur renversé|Toppled refrigerator|Опрокинутый холодильник
table_chevet|bois|Table de chevet|Nightstand|Прикроватная тумбочка
armoire_chambre|bois|Armoire|Wardrobe|Платяной шкаф
armoire_renversee|bois|Armoire renversée|Toppled wardrobe|Опрокинутый шкаф
bibliotheque|bois|Bibliothèque|Bookcase|Книжный шкаф
bibliotheque_renversee|bois|Bibliothèque renversée|Toppled bookcase|Опрокинутый книжный шкаф
meuble_tele|bois|Meuble télé|TV stand|Тумба под телевизор
machine_a_laver|metal|Lave-linge|Washing machine|Стиральная машина
lavabo_colonne|plastique|Lavabo|Washbasin|Умывальник
bureau_chambre|bois|Petit bureau|Small desk|Письменный столик
canape_use|tissu|Canapé usé|Worn sofa|Потёртый диван
bureau_travail|bois|Bureau|Desk|Рабочий стол
bureau_metal|metal|Bureau en métal|Metal desk|Металлический стол
bureau_renverse|bois|Bureau renversé|Overturned desk|Перевёрнутый стол
classeur_metal|metal|Classeur à tiroirs|Filing cabinet|Картотечный шкаф
classeur_ouvert|metal|Classeur ouvert|Open filing cabinet|Открытый картотечный шкаф
classeur_tombe|metal|Classeur renversé|Toppled filing cabinet|Опрокинутый картотечный шкаф
etagere_archives|carton|Étagère d'archives|Archive shelf|Архивный стеллаж
etagere_archives_penchee|carton|Étagère d'archives penchée|Leaning archive shelf|Накренившийся архивный стеллаж
etagere_archives_tombee|carton|Étagère d'archives tombée|Fallen archive shelf|Упавший архивный стеллаж
cartons_archives|carton|Cartons d'archives|Archive boxes|Архивные коробки
cartons_eventres|carton|Cartons éventrés|Torn boxes|Разорванные коробки
baie_serveurs_ouverte|metal|Baie de serveurs ouverte|Open server rack|Открытая серверная стойка
baie_serveurs_tombee|metal|Baie de serveurs tombée|Fallen server rack|Упавшая серверная стойка
comptoir_accueil|bois|Comptoir d'accueil|Reception desk|Стойка регистрации
photocopieur|plastique|Photocopieur|Photocopier|Копировальный аппарат
poubelle_bureau|carton|Corbeille à papier|Wastepaper bin|Корзина для бумаг
armoire_pharmacie|plastique|Armoire à pharmacie|Medicine cabinet|Аптечный шкаф
paillasse_labo|plastique|Paillasse de laboratoire|Lab bench|Лабораторный стол
paillasse_labo_cassee|plastique|Paillasse saccagée|Wrecked lab bench|Разгромленный лабораторный стол
moniteur_medical|plastique|Moniteur médical|Medical monitor|Медицинский монитор
rack_carottes|plastique|Carottes de glace|Ice core rack|Стеллаж с ледяными кернами
rayon_magasin|metal|Rayon de magasin|Store shelf|Магазинный стеллаж
rayon_magasin_tombe|metal|Rayon de magasin renversé|Toppled store shelf|Опрокинутый магазинный стеллаж
caisse_supermarche|metal|Caisse de supermarché|Checkout counter|Касса супермаркета
vitrine_refrigeree|metal|Vitrine réfrigérée|Refrigerated display|Холодильная витрина
chariot_courses|metal|Chariot de courses|Shopping cart|Тележка для покупок
portant_vetements|tissu|Portant à vêtements|Clothes rack|Вешалка с одеждой
pupitre_ecole|bois|Pupitre d'écolier|School desk|Школьная парта
casiers_ecole|metal|Casiers d'école|School lockers|Школьные шкафчики
casiers_ecole_ouverts|metal|Casiers d'école ouverts|Open school lockers|Открытые школьные шкафчики
casier_militaire|metal|Casier militaire|Military locker|Армейский шкафчик
table_tactique|bois|Table tactique|Tactical table|Тактический стол
armoire_electrique_ouverte|metal|Armoire électrique ouverte|Open electrical cabinet|Открытый электрощит
pupitre_commande|metal|Pupitre de commande|Control console|Пульт управления
pupitre_commande_eteint|metal|Pupitre de commande éteint|Dead control console|Обесточенный пульт управления
etal_bois|bois|Étal en bois|Wooden stall|Деревянный прилавок
sacs_epices|tissu|Sacs d'épices|Spice sacks|Мешки со специями
etagere_poteries|bois|Étagère à poteries|Pottery shelf|Полка с глиняной посудой
casier_peche|plastique|Casier de pêche|Lobster trap|Рыболовная ловушка
boite_lettres_pied|metal|Boîte aux lettres|Mailbox|Почтовый ящик
poubelle_ville|metal|Poubelle de rue|Street bin|Уличная урна
niche_chien|bois|Niche|Doghouse|Собачья будка
tente_igloo|tissu|Tente de camping|Camping tent|Туристическая палатка
caisses_militaires_renversees|metal|Caisses militaires renversées|Spilled military crates|Опрокинутые армейские ящики
cartons_medicaux_eventres|carton|Cartons médicaux éventrés|Torn medical boxes|Разорванные медицинские коробки
casier_militaire_ouvert|metal|Casier militaire ouvert|Open military locker|Открытый армейский шкафчик
casier_militaire_tombe|metal|Casier militaire renversé|Toppled military locker|Опрокинутый армейский шкафчик
bureau_militaire|metal|Bureau militaire|Military desk|Армейский стол
bureau_militaire_renverse|metal|Bureau militaire renversé|Overturned military desk|Перевёрнутый армейский стол
armoire_fusils_ouverte|metal|Armoire à fusils forcée|Forced gun cabinet|Взломанный оружейный шкаф
etabli_outils|bois|Établi|Workbench|Верстак
chariot_soins_renverse|metal|Chariot de soins renversé|Overturned medical cart|Опрокинутая медицинская тележка
caisse_scelles_ouverte|carton|Caisse de scellés ouverte|Open evidence crate|Открытый ящик с вещдоками
ratelier_pompier|metal|Râtelier de pompier|Firefighter rack|Пожарный стеллаж
table_autopsie|metal|Table d'autopsie|Autopsy table|Секционный стол
brancard_renverse|tissu|Brancard renversé|Overturned stretcher|Опрокинутые носилки
chariot_linge|tissu|Chariot à linge|Laundry cart|Тележка для белья
casier_mineur_suspendu|metal|Panier de mineur|Miner's basket|Корзина шахтёра
wagonnet_renverse|metal|Wagonnet renversé|Overturned mine cart|Опрокинутая вагонетка
etagere_mine|metal|Étagère à outils de mine|Mining tool shelf|Стеллаж с шахтёрским инструментом
comptoir_pharmacie_saccage|plastique|Comptoir de pharmacie saccagé|Ransacked pharmacy counter|Разграбленный аптечный прилавок
coffre_fort_ouvert|metal|Coffre-fort ouvert|Open safe|Открытый сейф
table_navigation|bois|Table à cartes marines|Chart table|Штурманский стол
poste_timonerie|bois|Poste de timonerie|Helm station|Рулевой пост
couchette_marin|tissu|Couchettes de marin|Sailor's bunks|Матросские койки
camion_militaire_abime_fouille|metal|Camion militaire abandonné|Abandoned military truck|Брошенный военный грузовик
semi_remorque_couche_arriere_fouille|metal|Remorque renversée|Overturned trailer|Опрокинутый прицеп
barque_peche_fouille|bois|Barque de pêche|Fishing boat|Рыбацкая лодка
barque_a_flot_fouille|bois|Barque à flot|Moored boat|Лодка на воде
caravane_abandonnee_fouille|metal|Caravane abandonnée|Abandoned caravan|Брошенный дом на колёсах
"""
# étagères par thème : pleine, penchée, tombée
THEMES = """
militaire|metal|Étagère militaire|military shelf|армейский стеллаж
medicale|plastique|Étagère médicale|medical shelf|медицинский стеллаж
garage|metal|Étagère de garage|garage shelf|гаражный стеллаж
conserves|metal|Étagère de conserves|canned food shelf|стеллаж с консервами
labo|plastique|Étagère de laboratoire|laboratory shelf|лабораторный стеллаж
scelles|carton|Étagère de scellés|evidence shelf|стеллаж с вещдоками
atelier|metal|Étagère d'atelier|workshop shelf|стеллаж мастерской
polaire|tissu|Étagère d'expédition|expedition shelf|экспедиционный стеллаж
vetements|tissu|Étagère de vêtements|clothing shelf|стеллаж с одеждой
"""
# boîte simple des meubles pas encore livrés qui ne remplissent pas leurs cases (points ; z = 16 devant, 0 au dos) ; les autres : leurs cases, à un point près
SIMPLES = {"boite_lettres_pied": [5, 0, 5, 11, 16, 11], "poubelle_ville": [3, 0, 3, 13, 15, 13], "poubelle_bureau": [4, 0, 4, 12, 8, 12], "sacs_epices": [1, 0, 1, 15, 9, 15], "casier_peche": [1, 0, 2, 15, 9, 14],
           "moniteur_medical": [3, 0, 3, 13, 26, 13], "casier_mineur_suspendu": [4, 6, 4, 12, 32, 12], "pupitre_ecole": [1, 0, 2, 15, 13, 14], "chariot_courses": [2, 0, 1, 14, 15, 15]}
SECOURS = {"parent": "minecraft:block/block", "render_type": "minecraft:solid", "textures": {"particle": "minecraft:block/barrel_side", "cote": "minecraft:block/barrel_side", "dessus": "minecraft:block/barrel_top"},
           "elements": [{"from": [1, 0, 1], "to": [15, 13, 15], "faces": {c: {"texture": "#dessus" if c in ("up", "down") else "#cote", **({"cullface": "down"} if c == "down" else {})}
                                                                           for c in ("down", "up", "north", "south", "west", "east")}}]}


def fiches():
    F = {}
    for l in NOMS.strip().split("\n"):
        m, matiere, *noms = l.split("|")
        F[m] = (matiere, noms)
    for l in THEMES.strip().split("\n"):
        t, matiere, fr, en, ru = l.split("|")
        maj = lambda s: s[0].upper() + s[1:]  # noqa: E731
        F["etagere_" + t] = (matiere, [fr, maj(en), maj(ru)])
        F["etagere_%s_penchee" % t] = (matiere, [fr + " penchée", "Leaning " + en, "Накренившийся " + ru])
        F["etagere_%s_tombee" % t] = (matiere, [fr + " tombée", "Fallen " + en, "Упавший " + ru])
    return F


def livres(monde):
    """Meubles livrés par le module monde : {nom: (boîtes en points dans le repère du modèle, lumière)}."""
    o = {}
    for f in sorted((monde / "src/commun/java/fr/heraliz/decors").rglob("*.java")):
        t = f.read_text(encoding="utf-8")
        for m in re.finditer(r'\b[a-z]\("(\w+)", (\d+), (\d+), (\d+), \w+, (\d+), (?:true|false), "([^"]*)"\)', t):      # m(…) dedans, o(…) dehors
            l, h, p, lum = map(int, m.group(2, 3, 4, 5))
            b = []
            for n, c in enumerate(m[6].split(";")):              # boîtes de chaque case : largeur d'abord, puis profondeur (vers le fond), puis hauteur
                i, k, j = n % l, n // l % p, n // (l * p)
                for q in filter(None, c.split(",")):
                    v = [float(x) for x in q.split()]
                    b.append([v[0] + 16 * i, v[1] + 16 * j, v[2] - 16 * k, v[3] + 16 * i, v[4] + 16 * j, v[5] - 16 * k])
            o[m[1]] = (b, lum)
        for m in re.finditer(r'Map\.entry\("(\w+)", new double\[\]\[\] \{(.*?)\}\)', t, re.S):
            b = [[float(x) for x in q.split(",")] for q in re.findall(r"\{([-0-9., ]+)\}", m[2])]
            if m[1] != "_" and b:
                o.setdefault(m[1], (b, 0))
    return o


def net(v):
    v = round(v, 2)
    return int(v) if v == int(v) else v


def fondre(b):
    """Boîtes coupées en cases recollées deux à deux tant qu'elles se touchent par une face entière."""
    b, encore = [list(q) for q in b], True
    while encore:
        encore = False
        for i in range(len(b)):
            for j in range(i + 1, len(b)):
                for a in range(3):
                    autres = [k for k in (0, 1, 2) if k != a]
                    if all(abs(b[i][k] - b[j][k]) < 0.02 and abs(b[i][k + 3] - b[j][k + 3]) < 0.02 for k in autres) and (abs(b[i][a + 3] - b[j][a]) < 0.02 or abs(b[j][a + 3] - b[i][a]) < 0.02):
                        b[i][a], b[i][a + 3] = min(b[i][a], b[j][a]), max(b[i][a + 3], b[j][a + 3])
                        del b[j]
                        encore = True
                        break
                if encore:
                    break
            if encore:
                break
    return b


def fabriquer(donnees, monde):
    liste = json.loads((donnees / "meubles_fouillables.json").read_text(encoding="utf-8"))
    cases = json.loads((donnees / "conteneurs.json").read_text(encoding="utf-8"))
    F, V, meubles, defauts, attendus = fiches(), livres(monde), {}, [], []
    for nom, (m, niveau) in liste.items():
        if m not in F:
            defauts.append("%s : ni nom ni matière pour %s (tables NOMS et THEMES de cet outil)" % (nom, m))
        if not re.fullmatch(r"t[1-6]|soins[1-6]|munitions[1-6]|nourriture[1-6]", niveau) or not nom.startswith(niveau + "_"):
            defauts.append("%s : niveau %s inconnu ou absent du nom" % (nom, niveau))
        c = [tuple(q) for q in cases[nom]["cellules"]]
        if m in meubles:
            if meubles[m]["_c"] != sorted(c):
                defauts.append("%s : cases différentes d'un autre conteneur au même meuble" % nom)
            continue
        x, y, z = zip(*c)
        boite = [min(x) * 16, min(y) * 16, min(z) * 16, max(x) * 16 + 16, max(y) * 16 + 16, max(z) * 16 + 16]
        if len(c) * 4096 != (boite[3] - boite[0]) * (boite[4] - boite[1]) * (boite[5] - boite[2]) or c[0] != (0, 0, 0) or max(map(abs, x)) > 3 or max(map(abs, z)) > 3 or not 0 <= max(y) <= 3 or min(y) < 0:
            defauts.append("%s : cases %s impossibles (parties à 3 cases au plus du bloc principal, pavé plein)" % (nom, boite))
        entier = m[:-8] if m.endswith("_fouille") else m               # grand véhicule : le bloc principal est au milieu
        if entier in V:
            b, lum = V[entier]
            if entier != m:
                dx, dz = boite[0], boite[5] - 16                        # repère de l'objet entier (coin gauche, devant) -> bloc du milieu
                b = [[q[0] + dx, q[1], q[2] + dz, q[3] + dx, q[4], q[5] + dz] for q in b]
            b = fondre(b)
        else:
            attendus.append(m)
            lum = 0
            b = [SIMPLES[m]] if m in SIMPLES else [[boite[0] + 1, 0, boite[2] + 1, boite[3] - 1, boite[4] - 1, boite[5] - 1]]
        b = [[net(max(boite[i % 3], min(boite[i % 3 + 3], v))) for i, v in enumerate(q)] for q in b]           # jamais hors de ses cases
        b = [q for q in b if q[3] - q[0] > 0.05 and q[4] - q[1] > 0.05 and q[5] - q[2] > 0.05]
        if not b:
            defauts.append("%s : aucune collision, il ne pourrait pas être visé" % m)
        meubles[m] = {"matiere": F[m][0] if m in F else "bois", "lumiere": lum, "place": [net(v / 16) for v in boite], "boites": b, "_c": sorted(c)}
    if defauts:
        sys.exit("[meubles] ERREUR\n  " + "\n  ".join(defauts))
    for v in meubles.values():
        del v["_c"]
        if not v["lumiere"]:
            del v["lumiere"]
    ordre = {n: i for i, n in enumerate(["t%d" % i for i in range(1, 7)] + [f + str(i) for f in ("nourriture", "soins", "munitions") for i in range(1, 7)])}
    conteneurs = dict(sorted(liste.items(), key=lambda e: ordre[e[1][1]]))
    ligne = lambda o: json.dumps(o, ensure_ascii=False)  # noqa: E731
    S = {SORTIE: "{\n \"meubles\": {\n" + ",\n".join("  %s: %s" % (ligne(k), ligne(v)) for k, v in meubles.items()) + "\n },\n \"conteneurs\": {\n"
         + ",\n".join("  %s: %s" % (ligne(k), ligne(v)) for k, v in conteneurs.items()) + "\n }\n}\n",
         ASSETS / "models/block/meuble_secours.json": json.dumps(SECOURS, indent=1) + "\n",
         ETIQUETTE: json.dumps({"replace": False, "values": ["heraliz_loot:" + n for n in conteneurs]}, indent=1) + "\n"}
    for n in conteneurs:
        S[ASSETS / "blockstates" / (n + ".json")] = '{"variants": {"": {"model": "heraliz_loot:block/meuble_secours"}}}\n'
        S[ASSETS / "models/item" / (n + ".json")] = '{"parent": "heraliz_loot:block/meuble_secours"}\n'
    for k, f in enumerate(LANGUES.values()):
        S[f] = langue(f.read_bytes().decode("utf-8"), {"block.heraliz_loot.meuble." + m: F[m][1][k] for m in sorted(meubles)})
    return S, meubles, conteneurs, attendus


def langue(t, noms):
    """Lignes des meubles refaites à leur place (à la fin s'il n'y en avait pas), le reste du fichier intact."""
    nl = "\r\n" if "\r\n" in t else "\n"
    L, ou = [], None
    for l in t.split(nl):
        if re.match(r'\s*"block\.heraliz_loot\.meuble\.', l):
            ou = len(L) if ou is None else ou
        else:
            L.append(l)
    marge = re.search(r'^([ \t]*)"', t, re.M)[1]                    # même retrait que le reste du fichier
    neuves = ["%s%s: %s," % (marge, json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in noms.items()]
    fin = max(i for i, l in enumerate(L) if l.strip() == "}")
    if ou is None:
        ou = fin
    if ou == fin:                                                    # à la fin : la virgule change de ligne
        L[fin - 1] = L[fin - 1].rstrip().rstrip(",") + ","
        neuves[-1] = neuves[-1][:-1]
    L[ou:ou] = neuves
    t = nl.join(L)
    json.loads(t)
    return t


def ouverts():
    """Conteneurs qui restent ouverts une fois fouillés (28/12) : la liste lue par le serveur (conteneurs_ouvrables.json, écrite avec les modèles par
    modules/monde/outils/rue2/fabriquer_rue2.py) et les états de bloc doivent dire la même chose. Rend (nombre, défauts)."""
    liste = COMMUN / "assets/heraliz_loot/conteneurs_ouvrables.json"; noms = json.loads(liste.read_text(encoding="utf-8")) if liste.exists() else []; D = []
    connus = {c["nom"] for c in json.loads((COMMUN / "assets/heraliz_loot/conteneurs.json").read_text(encoding="utf-8"))}
    for n in noms:
        e = ASSETS / ("blockstates/%s.json" % n)
        if n not in connus or not e.exists(): D.append("%s : dans conteneurs_ouvrables.json, mais %s" % (n, "inconnu de conteneurs.json" if n not in connus else "sans état de bloc")); continue
        V = json.loads(e.read_text(encoding="utf-8")).get("variants", {}); cles = {"facing=%s,fouille=%s" % (f, o) for f in ("south", "west", "north", "east") for o in ("false", "true")}
        if set(V) != cles: D.append("%s : états de bloc sans « fouille » (attendu : quatre sens × fouille=false et true)" % n); continue
        for c, v in V.items():
            m = v["model"].split(":", 1)[1]; f = ASSETS / ("models/%s.json" % m)
            if not f.exists() or not (ASSETS / json.loads(f.read_text(encoding="utf-8")).get("model", "x:x").split(":", 1)[1]).exists(): D.append("%s : modèle absent pour « %s » (%s)" % (n, c, m)); break
            if ("fouille=true" in c) != m.endswith("_ouvert"): D.append("%s : « %s » ne montre pas le bon modèle (%s)" % (n, c, m)); break
    for e in sorted((ASSETS / "blockstates").glob("*.json")):
        if e.stem not in noms and "fouille=true" in e.read_text(encoding="utf-8") and "meuble_secours" not in e.read_text(encoding="utf-8"): D.append("%s : un état « fouille=true », mais absent de conteneurs_ouvrables.json (le serveur ne l'ouvrirait jamais)" % e.stem)
    return len(noms), D


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verifier", action="store_true", help="n'écrit rien ; code de sortie 1 si un fichier n'est pas à jour")
    ap.add_argument("--donnees", type=Path, default=DEPOT / "outils/ile/donnees")
    ap.add_argument("--monde", type=Path, default=DEPOT / "modules/monde")
    a = ap.parse_args()
    S, meubles, conteneurs, attendus = fabriquer(a.donnees, a.monde)
    vieux = [f for d in (ASSETS / "blockstates", ASSETS / "models/item") for f in d.glob("*.json") if f not in S and "heraliz_loot:block/meuble_secours" in f.read_text(encoding="utf-8")]
    faux = [f for f, t in S.items() if not f.exists() or f.read_bytes() != t.encode("utf-8")]; n_ouverts, defauts = ouverts()
    for d in defauts[:12]:
        print("[ouverts] %s" % d)
    if defauts:
        print("[ouverts] %d défaut(s) : relancer python modules/monde/outils/rue2/fabriquer_rue2.py pour les familles concernées" % len(defauts))
    if a.verifier:
        if defauts: sys.exit(1)
        for f in (faux + vieux)[:12]:
            print("[meubles] pas à jour : %s" % f.relative_to(DEPOT))
        if faux or vieux:
            print("[meubles] %d fichier(s) : relancer python modules/loot/outils/meubles_fouillables.py" % len(faux + vieux))
        sys.exit(1 if faux or vieux else 0)
    for f in vieux:
        f.unlink()
    for f in faux:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(S[f].encode("utf-8"))
    print("[ouverts] %d conteneurs ont un modèle ouvert (fouillés, ils restent ouverts jusqu'à leur remplissage)" % n_ouverts)
    if defauts: sys.exit(1)
    print("[meubles] %d conteneurs, %d meubles, %d fichiers écrits, %d retirés ; boîte simple en attendant le meuble : %d%s" % (
        len(conteneurs), len(meubles), len(faux), len(vieux), len(attendus), " (" + ", ".join(attendus[:6]) + "…)" if attendus else ""))


if __name__ == "__main__":
    main()
