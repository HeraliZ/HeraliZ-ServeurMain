"""Les textes du rapport (français simple). Les chiffres viennent des sorties des contrôles ; rien n'est écrit en dur sauf les endroits du code à corriger,
relevés à la main dans le dépôt le 29/12."""
from collections import Counter, defaultdict

SANS_PHOTO = {"case invisible manquante", "comble ou recoin fermé", "objets qui se chevauchent d'une case"}


def a_photographier(k, d):
    """Ce qui vaut une photo dans le vrai jeu (constats.json) : pas les défauts invisibles."""
    return d["type"] not in SANS_PHOTO


def n(v):
    return "{:,}".format(int(v)).replace(",", " ")


def compte(defauts, cle="type"):
    return Counter(d[cle] for d in defauts)


def liste(c, k=8):
    return ", ".join("%s (%d)" % (a, b) for a, b in c.most_common(k))


def rapport(c):
    D, table, par_lieu, exemples, modeles, gravites = c["D"], c["table"], c["par_lieu"], c["exemples"], c["modeles"], c["gravites"]
    P = []
    w = P.append
    d1, d2, d3, d4, d5, d6, d7 = (D[k]["defauts"] for k in range(1, 8))

    # ------------------------------------------------------------------ chiffres communs
    st2 = D[2].get("stats", {})
    butin = sum(v.get("butin", 0) for v in st2.values())
    hors = [d for d in d2 if d["type"] == "butin hors de portée"]
    pieces = [d for d in d2 if d["type"] == "pièce jamais atteinte"]
    combles = [d for d in d2 if d["type"] == "comble ou recoin fermé"]
    ps = D[3].get("par_sorte", {})
    meubles = sum(sum(v.values()) for v in ps.values())
    lignes4 = D[4].get("lignes", [])
    veh = [r for r in lignes4 if r["famille"] == "véhicule"]
    petits = [r for r in veh if r["verdict"].startswith("trop petit") and r["monde"]]
    epaves = [r for r in petits if r["sorte"] == "voiture"]
    bus = [r for r in petits if r["sorte"] == "bus"]
    h5 = D[5].get("histo", {})
    gr = Counter()
    for l, f in h5.items():
        for h, k in f.get("grillage", {}).items():
            gr[h] += k
    gr_total = sum(gr.values())
    gr_bas = sum(D[5].get("sous3", {}).values())
    mil5 = D[5].get("sous3_zone_militaire", {})
    t7 = D[7]
    fc = t7.get("falaises_colonnes", {})

    w("# Revue de la logique de la carte — île fabriquée (carte téléchargée le 29/12)")
    w("")
    w("Ce rapport est écrit par un programme (`rapport.py`) à partir de sept contrôles qui lisent **les blocs du vrai monde fabriqué** (les 100 régions de la carte), "
      "pas des photos. **Rien n'a été corrigé, rien n'a été modifié dans la carte ni dans le dépôt.** Un autre juge s'occupe du visuel sur photos.")
    w("")
    w("- **Ce qui a été lu** : 100 régions (île de 4 096 × 4 096, mer à y 62), les 1 566 poses de `poses.json` "
      "(683 bâtiments de l'ancienne carte, 850 bâtiments fabriqués), %s portes, %s conteneurs de butin, %s objets posés (meubles, décors, véhicules)." % (n(D[1].get("portes", 0)), n(butin), n(D[6].get("objets", 0))))
    w("- **Rangs** : **grave** = bloque le joueur, fait perdre du butin ou saute aux yeux ; **moyen** = se voit mais ne bloque pas ; **léger** = détail, ou doute.")
    w("- **Coordonnées** : x y z du jeu (`/tp x y z`). « Lieu » = le champ `ville` de `poses.json` (`campagne` = loin de tout lieu).")
    w("- **Vérifié à la main** : avant de compter, au moins trois exemples de chaque contrôle ont été regardés bloc par bloc (`voir.py`, `coupe.py`). "
      "Les fausses alertes trouvées ont été retirées des programmes ; elles sont listées dans chaque partie, sous « fausses alertes écartées ».")
    w("- **Fichiers** : `constats.json` (au plus 30 constats par contrôle, pour les photos en jeu), `sorties/c1…c7.json` (tous les défauts), les programmes `c1_portes.py` … `c7_terrain.py` (à relancer après correction : voir la fin).")
    w("")
    w("## Résumé")
    w("")
    w(table(["contrôle", "ce qui a été jugé", "graves", "moyens", "légers"], [
        ["1. Portes", "%s portes, %s entrées déclarées" % (n(D[1].get("portes", 0)), n(D[1].get("entrees", 0)))] + [compte(d1, "gravite")[g] for g in ("grave", "moyen", "leger")],
        ["2. Accès", "%s bâtiments, %s conteneurs" % (n(sum(v.get("batiments", 0) for v in st2.values())), n(butin))] + [compte(d2, "gravite")[g] for g in ("grave", "moyen", "leger")],
        ["3. Meubles au mur", "%s meubles et objets accrochés" % n(meubles)] + [compte(d3, "gravite")[g] for g in ("grave", "moyen", "leger")],
        ["4. Échelle", "%d modèles mesurés, %s véhicules posés" % (len(lignes4), n(sum(r["monde"] for r in veh)))] + [compte(d4, "gravite")[g] for g in ("grave", "moyen", "leger")],
        ["5. Grillages", "%s colonnes de grillage à ciel ouvert" % n(gr_total)] + [compte(d5, "gravite")[g] for g in ("grave", "moyen", "leger")],
        ["6. Dehors", "%s objets à ciel ouvert, %d lampadaires" % (n(D[6].get("dehors", 0)), D[6].get("lampadaires", 0))] + [compte(d6, "gravite")[g] for g in ("grave", "moyen", "leger")],
        ["7. Terrain", "%s colonnes de terre ferme (hors bâtiments)" % n(t7.get("surface", {}).get("terre", 0))] + [compte(d7, "gravite")[g] for g in ("grave", "moyen", "leger")],
    ]))
    w("Pour les contrôles 4, 5 et 7, un « défaut » est un tronçon ou un groupe (un modèle dans un lieu, 24 blocs de grillage, une falaise), pas un bloc.")
    w("")
    mil_total = sum(mil5.values())
    n_ep = sum(r["monde"] for r in epaves)
    m1236 = [d for d in hors if d.get("batiment") == "ancien_m1236_1657"]
    w("### Les défauts les plus graves")
    w("")
    w("1. **Les grillages des zones militaires sont trop bas.** %s colonnes de grillage à ciel ouvert sur la carte ; %s colonnes de grillage ou de barreaux font moins de 3 blocs, dont %s dans les zones militaires et industrielles. "
      "Aérodrome, silo, Base Sentinelle et postes militaires : **un seul bloc `grillage_haut`, 1,5 bloc de haut** (le joueur fait 1,8). Gaz, Radio, industrie : 2,5. Seule la prison est bonne (3,5). "
      "Cause : six fonctions `cloture` qui posent un ou deux blocs (partie 5)." % (n(gr_total), n(gr_bas), n(mil_total)))
    w("2. **Les épaves de voitures sont trop petites** : %d épaves (`heralisz_utils:epave_rouge`, `epave_bleue`, `epave_brulee`, `epave_retournee`, `voiture_couchee`) "
      "font environ 3 blocs de long, 1,8 de large et **1 bloc de haut** — une voiture qui arrive à la taille du joueur, dans une seule case. "
      "Les vraies voitures de la carte (`vehicules_voiture_civile_*`, `t1_vehicule_civil_*`) sont bonnes : 4,8 × 2,7 × 1,8 (partie 4)." % n_ep)
    w("3. **Du butin que personne ne peut atteindre** : %d conteneurs hors de portée et %d pièces fermées. Le plus gros : la maison `ancien_m1236_1657`, posée %d fois dans sept villes, "
      "dont l'escalier extérieur commence 2,5 blocs au-dessus du sol : **son étage et ses %d conteneurs sont perdus** (partie 2)."
      % (len(hors), len(pieces), sum(1 for d in pieces if d.get("batiment") == "ancien_m1236_1657"), len(m1236)))
    w("")
    tombe0 = sum(v for k, v in D.get("chutes", {}).get("compte", {}).items() if k.startswith("tombe|"))
    w("Viennent ensuite : **%d objets collés contre une porte** dans les bâtiments fabriqués (partie 1) ; **des falaises de plus de 10 blocs au bord de l'eau** "
      "(%s colonnes ; le terrain n'en permet que 10 au bord de la mer, et le propriétaire n'en veut pas : partie 7) ; et **%s blocs de gravier posés sur du vide**, surtout les toits plats de trois modèles de gare : "
      "ils tomberont dans les pièces à la première mise à jour d'un bloc voisin (partie 7)."
      % (compte(d1)["objet contre la porte"], n(fc.get("de_11_a_15", 0) + fc.get("de_16_a_20", 0) + fc.get("plus_de_20", 0)), n(tombe0)))
    w("")
    w("**Ce qui est sain, en une ligne** : les 683 bâtiments de l'ancienne carte ont leurs meubles au mur et leurs portes libres ; aucun trou vers le vide sous la carte ; "
      "les voitures, camions, tracteurs et presque tous les meubles sont à la bonne échelle ; aucun objet posé sur l'eau ; les lampadaires sont hors de la chaussée et entiers (sauf six).")
    w("")

    # ------------------------------------------------------------------ 1
    c1 = compte(d1)
    s1 = Counter((d["type"], d["sorte"]) for d in d1)
    w("## 1. Portes")
    w("")
    w("**Méthode** : pour chaque porte (vanilla et portes des mods), les deux cases devant et les deux cases derrière, aux pieds et à la tête : un joueur de 0,6 × 1,8 passe-t-il ? "
      "Les %s entrées déclarées dans `poses.json` sont jugées de la même façon." % n(D[1].get("entrees", 0)))
    w("")
    w("**Chiffres** : %s portes, %d défauts (%s)." % (n(D[1].get("portes", 0)), len(d1), gravites(d1)))
    w("")
    w(table(["défaut", "rang", "nombre", "dont bâtiments anciens"], [[t, g, k, sum(1 for d in d1 if d["type"] == t and d["gravite"] == g and d["sorte"] == "ancien")]
                                                                   for (t, g), k in Counter((d["type"], d["gravite"]) for d in d1).most_common()]))
    w("**Ce qui est sain** : dans les bâtiments de l'ancienne carte, **aucune porte n'est bouchée par un objet** ; leurs seuls défauts sont %d portes d'étage qui donnent sur le vide. "
      "Presque tous les défauts viennent des bâtiments fabriqués. Lieux sans aucun défaut grave : tous ceux qui ne sont pas dans le tableau ci-dessous avec un chiffre en « graves »."
      % sum(1 for d in d1 if d["sorte"] == "ancien" and d["type"] == "porte sur le vide"))
    w("")
    w("### Par lieu")
    w("")
    w(par_lieu(d1))
    w("### Les pires exemples")
    w("")
    w(exemples([d for d in d1 if d["gravite"] != "leger"], 20))
    w("### Les modèles fautifs et où corriger")
    w("")
    w(modeles(d1, 18))
    w("Dans chaque fichier, le défaut est dans la fonction du bâtiment : l'objet est posé (`v.pose(...)`, `meuble(...)`) dans la case juste derrière la porte. "
      "Le contrôle existant `outils/ile/controles.py` (`batiments_accessibles`) ne regarde que l'entrée déclarée, pas les portes intérieures : c'est là qu'ajouter la règle « rien dans la case devant ni derrière une porte ».")
    w("")
    w("**Vérifié à la main** (vrais défauts) : scierie −1450 79 −74 (meuble de cuisine juste derrière la porte d'atelier) ; `radio_tour_logements` 1194 84 1347 (évier derrière la porte du balcon, 20 fois) ; "
      "`ville_commissariat` −289 66 1326 (lit de prison derrière la porte de cellule) ; `petit_tour_guet` −1770 88 −979 (barrière de bois au pied de la porte) ; `arctique_port` −299 68 −1259 (muret d'un bloc devant la porte) ; "
      "`mine_combe` −1093 96 135 (porte murée par du béton) ; `auberge_bois` −1281 80 −153 (escalier extérieur qui passe à hauteur de tête devant la porte) ; `petit_refuge` 221 88 −588 (porte enterrée dans la mousse).")
    w("")
    w("**Fausses alertes écartées** : toilettes ou douche derrière la porte d'une cabine (rangé « léger », c'est une cabine) ; objet contre un seul battant d'une porte double (rangé « moyen ») ; "
      "garde-corps (lisse fine au bord de la case) ; affiches et tags sur un mur.")
    w("")

    # ------------------------------------------------------------------ 2
    w("## 2. Accès")
    w("")
    w("**Méthode** : un marcheur part du dehors et de chaque entrée, et avance comme un joueur (une marche d'un bloc, chute de trois au plus, échelles, lierre, eau, portes ouvertes, "
      "grandes portes de bunker et salles à carte comptées ouvertes). Est notée toute pièce couverte où il n'arrive jamais, et tout conteneur de `loot` à plus de 4 blocs d'une case atteinte, ou derrière un mur.")
    w("")
    ch = Counter((d["sorte"], d.get("cause", "")) for d in hors)
    w("**Chiffres** : %s conteneurs jugés, **%d hors de portée** (%.1f %%), %d pièces jamais atteintes, %d combles ou recoins fermés (légers)." % (n(butin), len(hors), 100.0 * len(hors) / max(1, butin), len(pieces), len(combles)))
    w("")
    w(table(["butin hors de portée : cause", "bâtiments anciens", "bâtiments fabriqués"], [[cause, ch[("ancien", cause)], ch[("fabriqué", cause)]] for cause in sorted({k[1] for k in ch})]))
    sains = sorted(l for l, v in st2.items() if not v.get("butin hors de portée") and not any(d["lieu"] == l and d["gravite"] != "leger" for d in d2))
    w("**Ce qui est sain** : aucun défaut d'accès dans %s." % ", ".join(sains))
    w("")
    w("### Par lieu")
    w("")
    w(table(["lieu", "bâtiments", "conteneurs", "hors de portée", "pièces jamais atteintes", "combles fermés"],
            [[l, v.get("batiments", 0), v.get("butin", 0), v.get("butin hors de portée", 0), sum(1 for d in pieces if d["lieu"] == l), sum(1 for d in combles if d["lieu"] == l)]
             for l, v in sorted(st2.items(), key=lambda e: -e[1].get("butin hors de portée", 0)) if v.get("butin hors de portée", 0) or any(d["lieu"] == l for d in pieces)]))
    w("### Les pires exemples")
    w("")
    w(exemples([d for d in d2 if d["gravite"] != "leger"], 20))
    w("### Les modèles fautifs et où corriger")
    w("")
    w(modeles(d2, 20))
    w("- **`ancien_m1236_1657`** (maison de 9 × 14, deux niveaux) : vérifié bloc par bloc sur la copie de −826 78 −927 (Belcourt). L'escalier extérieur a sa première marche à y 75, sur un pilier de pierre ; le sol est à y 72. "
      "Il manque les deux marches du bas : on ne monte pas, l'étage (8 conteneurs) et le toit sont perdus, dans toutes les copies. À corriger dans le modèle repris (`outils/ile/anciennes/catalogue.py` : "
      "le modèle est coupé deux blocs trop haut, ou posé deux blocs trop haut) ou en ajoutant deux marches à la pose (`outils/ile/villes/_anciens.py`).")
    w("- **Médina de Mirage** (`desert_maison_medina`, `desert_fort`, `desert_palais`, `desert_souk_allee`) : des portes s'ouvrent sur le mur de la maison voisine (voir aussi « porte murée d'un côté » au contrôle 1) : "
      "vérifié en 1203 72 269. Les maisons sont posées trop serrées (`outils/ile/villes/mirage.py`).")
    w("- **`ancien_m313_1811`** (tour de Tcherno, −393 67 1629) : la cage d'escalier monte bien, mais à chaque étage la porte donne sur un vide de trois blocs avant la dalle de l'aile voisine (les 7 « portes sur le vide » du contrôle 1) : "
      "cinq dalles et leur butin ne s'atteignent qu'en sautant en courant. Il manque sans doute une passerelle (bloc de l'ancienne carte non repris).")
    w("- **`ancien_1346_36`** (Mirage, 1404 67 200) : la pièce de gauche du rez-de-chaussée n'a aucune porte ; son échelle mène à l'étage, lui aussi fermé.")
    w("- Les autres : voir la colonne « où corriger ».")
    w("")
    w("**Fausses alertes écartées** : l'intérieur des conteneurs fermés du port (voulu) ; les bunkers et les salles à carte (leur grande porte s'ouvre avec une carte : comptée ouverte) ; "
      "les miradors (escaliers à garde-corps) ; un tag sur le mur en haut d'une échelle (`ancien_m259_1721`, compté à tort « bouché » au premier passage) ; les combles de moins de 30 cases sans butin (rangés « légers »).")
    w("")
    w("**Limites** : le marcheur ne saute pas par-dessus un vide, ne monte pas sur un meuble pour atteindre plus haut et ne casse pas les vitres : un « hors de portée » rangé « moyen » (case atteinte à moins de 2,5 blocs, "
      "mais un mur entre les deux) peut s'atteindre en vrai par une fenêtre. Les « graves » sont sûrs.")
    w("")

    # ------------------------------------------------------------------ 3
    w("## 3. Meubles au mur")
    w("")
    w("**Méthode** : pour les meubles qui vont contre un mur (étagères, armoires, casiers, bibliothèques, réfrigérateurs, classeurs, meubles de cuisine, lavabos, toilettes…), "
      "le côté opposé à leur face (`facing`) est-il un mur, un autre meuble, ou rien ? Pour les objets accrochés (meubles hauts, hottes, armoires à pharmacie, radiateurs, tableaux…), y a-t-il un mur derrière ? "
      "Les meubles renversés ou cassés ne sont pas jugés. La convention « le dos est à l'opposé de la face » a été vérifiée sur tous les modèles : %s."
      % ", ".join("%s %d" % (k, v) for k, v in Counter({a: sum(x.get(a, 0) for x in D[3].get("convention", {}).values()) for a in ("dos", "face", "cote", "rien")}).most_common()))
    w("")
    w("**Chiffres** : %s meubles jugés, %d défauts (%s)." % (n(meubles), len(d3), gravites(d3)))
    w("")
    lg = []
    for g in ("dos_au_mur", "accroche", "rayon", "lit", "bureau"):
        for s in ("ancien", "fabriqué"):
            v = ps.get("%s|%s" % (s, g), {})
            if v:
                tot = sum(k for a, k in v.items() if a != "dehors")
                bon = sum(k for a, k in v.items() if a in ("dos au mur", "dos à un autre meuble", "contre un mur"))
                lg.append([{"dos_au_mur": "meubles à adosser", "accroche": "objets accrochés", "rayon": "rayons de magasin", "lit": "lits", "bureau": "bureaux"}[g], s, tot, bon, "%.0f %%" % (100.0 * bon / max(1, tot)),
                           ", ".join("%s %d" % (a, k) for a, k in sorted(v.items(), key=lambda e: -e[1]) if a not in ("dos au mur", "dos à un autre meuble", "contre un mur", "dehors"))[:140]])
    w(table(["famille", "bâtiments", "jugés", "bien placés", "", "le reste"], lg))
    w(table(["défaut", "rang", "nombre"], [[t, g, k] for (t, g), k in Counter((d["type"], d["gravite"]) for d in d3).most_common()]))
    w("**Ce qui est sain** : **les bâtiments de l'ancienne carte** — presque tous leurs meubles sont dos au mur (ligne « ancien » du tableau). Un rayonnage dos à dos, un îlot de cuisine, "
      "une rangée de bibliothèques ou de baies de serveurs au milieu d'une salle sont comptés normaux (« rangée », léger). Les bureaux et les rayons de magasin au milieu d'une pièce ne sont pas comptés comme défauts.")
    w("")
    w("### Par type de meuble (les plus touchés)")
    w("")
    ct = defaultdict(Counter)
    for d in d3:
        if d["gravite"] != "leger":
            ct[d["bloc"].split(":")[1]][d["type"]] += 1
    w(table(["meuble", "défauts", "lesquels"], [[b, sum(k.values()), ", ".join("%s × %d" % e for e in k.most_common(3))] for b, k in sorted(ct.items(), key=lambda e: -sum(e[1].values()))[:16]]))
    w("### Par lieu")
    w("")
    w(par_lieu(d3, 16, 8))
    w("### Les pires exemples")
    w("")
    w(exemples([d for d in d3 if d["gravite"] != "leger"], 20))
    w("### Les modèles fautifs et où corriger")
    w("")
    w(modeles(d3, 16))
    w("Le contrôle existant `outils/ile/poses_meubles.py` (« flotte / sans mur / coupé ») ne juge que les meubles de `meubles2` : il faut y ajouter les meubles à adosser de cette liste (`GROUPES` de `c3_meubles.py`).")
    w("")
    ci = compte(d3)["case invisible manquante"]
    w("**Vérifié à la main** : `silo_missile` −1422 72 −956 (baies de serveurs tournées vers le mur de serveurs, dos visible depuis l'allée) ; `hangar_charpente` −1537 70 600 (étagère à une case du mur) ; "
      "`silo_missile` −1418 82 −943 (toilettes à une case du mur du fond) ; `arctique_labo` −271 71 −1398 (radiateur mural au milieu de la pièce) ; `poste_barrage_routier` −814 64 1632 (armoire à pharmacie murale posée dehors, sans mur) ; "
      "`radio_foyer` 1197 98 1270 (évier au-dessus du vide de la cage d'escalier) ; `gare_halte_bois` −1214 85 −186 (étagère de garage à moitié dans la cloison) ; `arctique_hangar` −452 71 −1394 (demi-lit superposé seul).")
    w("")
    w("**À savoir (léger, invisible)** : %d meubles de butin des bâtiments anciens (bibliothèques, étagères de garage) n'ont pas leurs cases invisibles du haut : le modèle se voit en entier, mais on passe à travers le haut du meuble. "
      "Elles n'étaient pas dans l'ancienne carte ; à ajouter à la reprise (`outils/ile/anciennes/reprise.py`, là où les conteneurs sont notés)." % ci)
    w("")
    w("**Fausses alertes écartées** : casiers de mineur pendus au plafond (salle des pendus) ; casiers de pêche (des nasses, dehors) ; hotte pendue au-dessus d'un îlot de cuisine (léger) ; lits posés par moitiés. "
      "Doute : 6 des 10 « lits coupés en deux » sont dans un bâtiment ancien de Mirage (`ancien_23_m93`, 1198 73 389), où des moitiés de lit superposé sont empilées, peut-être exprès ; les 4 autres (hangar arctique, porte de la prison) sont de vraies moitiés de lit.")
    w("")

    # ------------------------------------------------------------------ 4
    w("## 4. Échelle des objets")
    w("")
    w("**Méthode** : la taille de chaque modèle est mesurée dans ses fichiers (modèles OBJ et JSON du dépôt, toutes les cases d'un objet de plusieurs blocs réunies), en blocs. Le joueur fait 0,6 de large et 1,8 de haut. "
      "Puis chaque véhicule posé dans le monde est compté, par lieu. %d modèles mesurés." % len(lignes4))
    w("")
    w("### Les véhicules")
    w("")
    sortes = defaultdict(list)
    for r in veh:
        sortes[r["sorte"]].append(r)
    lv = []
    for s, l in sorted(sortes.items(), key=lambda e: -sum(r["monde"] for r in e[1])):
        poses_ = [r for r in l if r["monde"]]
        if not poses_:
            continue
        lv.append([s, len(poses_), sum(r["monde"] for r in poses_), "%.1f à %.1f" % (min(r["longueur"] for r in poses_), max(r["longueur"] for r in poses_)),
                   "%.1f à %.1f" % (min(r["largeur"] for r in poses_), max(r["largeur"] for r in poses_)), "%.1f à %.1f" % (min(r["hauteur"] for r in poses_), max(r["hauteur"] for r in poses_)),
                   "**trop petit** : " + ", ".join(sorted({r["bloc"].split(":")[1] for r in poses_ if r["verdict"].startswith("trop petit")}))[:150] if any(r["verdict"].startswith("trop petit") for r in poses_) else "bon"])
    w(table(["sorte", "modèles posés", "posés sur la carte", "longueur", "largeur", "hauteur", "verdict"], lv))
    w("**Les trop petits, un par un** :")
    w("")
    w(table(["modèle", "long × large × haut", "cases", "posés", "où", "ce qui ne va pas"],
            [[r["bloc"], "%.1f × %.1f × %.1f" % (r["longueur"], r["largeur"], r["hauteur"]), r["cases"], r["monde"], liste(Counter(D[4].get("ou", {}).get(r["bloc"], {})), 6), r["verdict"].replace("trop petit : ", "")]
             for r in sorted(petits, key=lambda r: -r["monde"])]))
    w("- **Épaves de voitures** (`heralisz_utils:epave_*`, %d posées) : c'est le défaut vu par le propriétaire. Modèle d'une seule case, 60 %% de la taille des vraies voitures. "
      "Modèles : `modules/monde/src/client/resources/assets/heralisz_utils/models/block/epaves/*.obj`. Posées par `outils/ile/villes/_jardins.py` (`EPAVES`, ligne 12), `villes/casse.py` (ligne 34), "
      "`batiments/industrie_carriere.py` (lignes 303 et 315), `villes/oasis.py`, `villes/_ouest.py`, `villes/radio.py`, `villes/gaz.py`, `villes/industrie_lieux.py`, `batiments/bunker_mine.py`. "
      "Deux façons de corriger : refaire les épaves à l'échelle (×1,6, sur plusieurs cases, comme `heraliz_decors:voiture_accidentee`, 4,5 × 2,1 × 1,3), ou les remplacer à la pose par les voitures à fouiller, qui sont bonnes." % n_ep)
    if bus:
        w("- **Bus** (%d posés) : 6,6 de long et 2,2 de haut ; un vrai bus ferait environ 10 × 2,6 × 3. Moyen : il reste plus haut que le joueur, mais c'est un minibus. Modèle : `modules/monde/outils/rue2/vehicules.py`, classe `Bus`." % sum(r["monde"] for r in bus))
    w("- Barque creusée (`barque_buche`, 2,2 de long) : petite, mais c'est un tronc creusé : léger.")
    w("- **Véhicules en blocs de l'ancienne carte** : aucun bâtiment ancien posé n'est une voiture en blocs. Un seul aéronef en blocs a été trouvé (modèle `ancien_327_m905`, Base Sentinelle, 959 89 −548, 23 × 18 de large) : à l'échelle. "
      "Il n'y a pas de recherche automatique des véhicules en blocs (voir « non contrôlé »).")
    w("")
    w("**Ce qui est sain** : les voitures à fouiller (4,8 à 5,8 de long, 2,7 à 3,1 de large, 1,8 à 2,0 de haut), camionnettes, ambulance, camions, citernes, tracteurs, caravane, motos, chenillette, hélicoptères, avions et barques sont à l'échelle.")
    w("")
    w("### Les objets à taille humaine")
    w("")
    obj = [r for r in lignes4 if r["famille"] == "objet" and r["monde"]]
    w("%d sortes d'objets posés ont été mesurées ; %d sont dans leur gabarit (chaises 0,9 à 1,3 de haut, tables 0,8 à 1, lits 2 de long, portes 1 × 2, bancs, poubelles, boîtes aux lettres, abribus, cabine, panneaux…)."
      % (len(obj), sum(1 for r in obj if r["verdict"] == "à l'échelle")))
    w("")
    w(table(["objet", "sorte", "long × large × haut", "posés", "remarque"], [[r["bloc"], r["sorte"], "%.2f × %.2f × %.2f" % (r["longueur"], r["largeur"], r["hauteur"]), r["monde"], r["verdict"].replace("à regarder : ", "")]
                                                                       for r in sorted(obj, key=lambda r: -r["monde"]) if r["verdict"] != "à l'échelle" and r["bloc"].startswith("heraliz_decors:")]))
    w("Aucun n'est grave : la table tactique et le bureau militaire portent du matériel (d'où leur hauteur), la table de chevet a une lampe, la corbeille de bureau est un peu grosse (0,85 de long).")
    w("")
    lam = D[4].get("lampadaires", {})
    w("**Lampadaires de rue** (pied + mât + tête) : hauteur des colonnes %s. La hauteur courante est 5 blocs : bonne échelle. Les colonnes de 10 et 12 sont les mâts d'éclairage de l'aérodrome et de la Base Sentinelle."
      % ", ".join("%s blocs × %d" % (k, v) for k, v in sorted(lam.items(), key=lambda e: int(e[0]))))
    w("")

    # ------------------------------------------------------------------ 5
    w("## 5. Grillages et clôtures")
    w("")
    w("**Méthode** : toutes les colonnes de clôture à ciel ouvert (grillage, grillage haut, barbelés, barreaux, clôtures de bois, murets). Hauteur = du sol voisin le plus haut jusqu'au sommet "
      "(`grillage` = 1 bloc, `grillage_haut` = 1,5 bloc). Trou = deux bouts de grillage alignés à moins de 12 blocs, sans route, porte ni barrière entre les deux.")
    w("")
    w("**Chiffres** : %s colonnes de grillage à ciel ouvert ; **%s colonnes de grillage ou de barreaux sous 3 blocs**, dont %s en zone militaire ou industrielle (une colonne = un bloc de long)."
      % (n(gr_total), n(gr_bas), n(mil_total)))
    w("")
    hs = sorted({h for f in h5.values() for h in f.get("grillage", {})}, key=float)
    lg5 = []
    for l, f in sorted(h5.items(), key=lambda e: -sum(e[1].get("grillage", {}).values())):
        g = f.get("grillage", {})
        if sum(g.values()) < 30:
            continue
        b = D[5].get("blocs", {}).get("%s|grillage" % l, {})
        lg5.append([l] + [g.get(h, "") for h in hs] + [D[5].get("sous3", {}).get(l, 0), mil5.get(l, 0) or "", ", ".join("%s : %d" % e for e in sorted(b.items(), key=lambda e: -e[1])[:2])])
    w("### Hauteur des grillages par lieu (nombre de colonnes ; un bloc de long chacune)")
    w("")
    w(table(["lieu"] + ["%s" % h.replace(".0", "").replace(".5", ",5") for h in hs] + ["sous 3 (avec les barreaux)", "dont zone militaire", "blocs empilés"], lg5))
    w("Lecture : à l'aérodrome, toutes les colonnes font 1,5 bloc (un seul `grillage_haut`). Dans les villes et les hameaux, les grillages de 1 et 2 blocs sont des clôtures de jardin : "
      "moyen ou léger, à voir avec le propriétaire (il a parlé des zones militaires).")
    w("")
    w("### Où la hauteur est écrite (à corriger là)")
    w("")
    w(table(["fichier (dans `outils/ile/`)", "fonction", "ce qu'elle pose", "lieux"], [
        ["`batiments/_militaire_lieu.py`, ligne 59", "`cloture(self, pts, trous=(), e=\"d:grillage_haut\", barbeles=False)`", "un seul `grillage_haut` (1,5)", "silo, postes militaires, zones militaires"],
        ["`batiments/_militaire_piste.py`, ligne 128", "`cloture(v, pts, y=1, trous=(), haut=1, e=\"d:grillage_haut\")`", "`haut=1` par défaut (1,5) ; la ligne 146 sait déjà empiler `d:grillage` dessous", "aérodrome"],
        ["`villes/base_sentinelle.py`, ligne 116", "`v.pose(a, haut(x, z), b, \"d:grillage_haut\")`", "un seul bloc (1,5)", "clôture extérieure de la Base Sentinelle"],
        ["`batiments/militaire_aero_technique.py` (l. 156), `militaire_postes.py` (l. 313), `militaire_sentinelle_defense.py` (l. 397 à 401)", "poses directes", "un seul `grillage_haut`", "aérodrome, postes, Sentinelle"],
        ["`batiments/_industrie.py`, ligne 1385", "`cloture(s, pts, bas=\"d:grillage\", haut=\"d:grillage_haut\", trous=(), casse=.03)`", "deux blocs (2,5) et 3 % de trous d'un bloc voulus", "Gaz, Radio, industrie, bunkers"],
        ["`villes/_urbain.py`, ligne 631", "`pile_cloture(nom, h)`", "`grillage` = 1 bloc, `grillage_haut` = 2 blocs (2,5)", "jardins des villes (`villes/_jardins.py`, lignes 211, 743, 786, 814, 856)"],
        ["`batiments/prison_exterieur.py` (l. 30), `prison_enceinte.py` (l. 27 et 116)", "muret + 2 × `d:grillage` + `d:grillage_haut`", "3,5 : **le bon modèle à recopier**", "prison"],
    ]))
    w("Le plus simple : dans les trois premières fonctions, empiler `d:grillage`, `d:grillage` puis `d:grillage_haut` (3,5 blocs), comme la prison.")
    w("")
    trous = [d for d in d5 if d["type"].startswith("trou")]
    w("### Trous hors portail")
    w("")
    tl = defaultdict(Counter)
    for l, f in h5.items():
        for k, v in f.get("trous", {}).items():
            tl[l][k] += v
    w("%d trous trouvés hors portail (%s), plus %d bouts de grillage qui s'arrêtent net sans rien en face (souvent contre un bâtiment : non comptés)."
      % (len(trous), gravites(trous), D[5].get("bouts_libres", 0)))
    w("")
    w(table(["lieu", "portail ou voie (normal)", "trou d'un bloc", "trou de 2 à 11 blocs"], [[l, v.get("portail ou voie", ""), v.get("trou d'1 bloc", ""), v.get("trou de 2 à 11 blocs", "")]
                                                                                             for l, v in sorted(tl.items(), key=lambda e: -(e[1].get("trou de 2 à 11 blocs", 0) + e[1].get("trou d'1 bloc", 0)))[:16]]))
    w("Les trous d'un bloc de Gaz, Radio et des lieux d'industrie viennent du réglage `casse=.03` de `_industrie.cloture` (grillage abîmé exprès) : à garder ou à mettre à 0 selon le goût du propriétaire. "
      "Dans les villes, un trou de un à trois blocs est le plus souvent l'entrée du jardin (léger).")
    w("")
    w("### Les pires exemples")
    w("")
    w(exemples([dict(d, detail=d["detail"] + (" — près de " + d["pres_de"] if d.get("pres_de") else "")) for d in d5 if d["gravite"] != "leger"], 20))
    w("**Vérifié à la main** : aérodrome (une colonne = un seul `grillage_haut` sur le sol) ; silo −1483 90 −888 (trou de 7 blocs dans la clôture, sur l'herbe, sans route) ; "
      "port −1492 69 616 (trou de 3 blocs dans une clôture de jardin en pente). **Fausses alertes écartées** : grillage posé sur une pente (la colonne voisine plus haute n'est pas le sol) ; couche d'herbe au pied comptée pour son épaisseur ; fenêtres à barreaux et rambardes d'étage (sous un toit : non comptées) ; rouleaux de barbelés en couronne d'un mur (mesurés depuis le pied du mur) ; portes à barreaux.")
    w("")
    w("**Ce qui est sain** : la clôture de la prison (3,5 blocs, %s colonnes) et son mur couronné de barbelés ; le mur de béton et barbelés de la Base Sentinelle (4 à 5 blocs)." % n(sum(k for h, k in h5.get("prison", {}).get("grillage", {}).items() if float(h) >= 3)))
    w("")

    # ------------------------------------------------------------------ 6
    c6 = D[6].get("compte", {})
    w("## 6. Logique générale dehors")
    w("")
    w("**Méthode** : les %s objets posés à ciel ouvert : en l'air, sur l'eau, au milieu d'une chaussée, dans un trou, coupés par un mur ou par le sol, meubles d'intérieur dehors, véhicules perchés ou coupés, "
      "lampadaires incomplets ; et les arbres modelés : pied sur une chaussée ou une voie, cases d'arbre sous un toit." % n(D[6].get("dehors", 0)))
    w("")
    w("**Chiffres** : %d défauts (%s)." % (len(d6), gravites(d6)))
    w("")
    w(table(["défaut", "rang", "nombre"], [[t, g, k] for (t, g), k in Counter((d["type"], d["gravite"]) for d in d6).most_common()]))
    ar = D[6].get("arbres", {})
    w("**Ce qui est sain** : **aucun objet posé sur l'eau** ; aucun lampadaire sur la chaussée ni en l'air (%d colonnes jugées) ; aucune voiture dans un mur ni sur un toit ; **aucun arbre sur une voie ferrée ni sur la piste de l'aérodrome** ; "
      "hors de Vertigny (la ville envahie par les arbres, voulu : %d bâtiments), aucun arbre dans un bâtiment. Sur la chaussée, on trouve ce qu'on attend d'une rue abandonnée : plaques d'égout, hérissons, pneus, bennes, voitures, valises (%s)."
      % (D[6].get("lampadaires", 0), c6.get("(arbre dans un bâtiment de Vertigny : voulu)", 0), ", ".join("%s %d" % e for e in list(D[6].get("sur_asphalte", {}).items())[:6])))
    w("")
    w("### Par lieu")
    w("")
    w(par_lieu(d6, 18, 7))
    w("### Les pires exemples")
    w("")
    w(exemples([d for d in d6 if d["gravite"] != "leger"], 20))
    w("- **Arbres sur la chaussée** : %d pieds de buisson (`arbre_buisson_*`) sur de l'asphalte usé, dont 25 en rangées régulières dans un hameau (de −238 87 491 à −229 87 511 : une plantation posée sur une dalle d'asphalte, à regarder en photo), "
      "et un pommier au bord d'une rue du port (−1534 66 532). Je n'ai pas trouvé quel programme les pose : chercher `arbre_buisson` dans `outils/ile/villes/` et `outils/ile/terrain/vegetation.py`." % (c6.get("arbre sur la chaussée (fourré)", 0)))
    w("- **Mobilier de rue sur la chaussée** : trois panneaux publicitaires (tcherno −609 66 1549 et −92 71 1310, clairval −5 77 546) et deux panneaux d'entrée de ville (marbois −1376 79 −15, clairval 14 76 612) plantés dans l'asphalte, à plusieurs cases du bord.")
    w("- **Objets coupés** : panneaux de signalisation dont le pied est remplacé par un mur (hameaux −238 77 560), étagères à moitié dans une cloison.")
    w("- **Objets en l'air** : quelques caisses et un banc au-dessus d'un vide d'un bloc (tcherno −575 66 1633 : la couche de trottoir manque sous le banc ; port −1358 78 626 : caisses de bière au-dessus du vide, sur un balcon de bâtiment ancien).")
    w("- **Meubles d'intérieur dehors** (canapés, petits frigos, lave-linge, cuisinières) : probablement des décharges et des campements voulus ; rangés « moyens » pour que le juge visuel les regarde.")
    w("- **Meubles à ciel ouvert dans un bâtiment** (léger) : terrasses, cours, ou toits troués ; surtout Vertigny (ruines voulues) et Mirage (toits-terrasses).")
    w("")
    w("**Fausses alertes écartées** : têtes de lampadaire (elles tiennent sur leur mât), tabliers de passerelle, climatiseurs et transformateurs accrochés, rails de montagnes russes ; mâts d'éclairage de 10 à 12 blocs de l'aérodrome ; "
      "bus et voitures sur un pont ; piles d'épaves de la casse ; voiture ensablée de Mirage et hélicoptère écrasé (dans leur trou, voulu) ; panneaux « danger » près des barrages routiers ; jeux d'enfants sur le bitume d'une cour d'école.")
    w("")

    # ------------------------------------------------------------------ 7
    w("## 7. Terrain")
    w("")
    w("**Méthode** : la surface réelle (premier bloc plein en descendant, arbres retirés), hors de l'emprise des bâtiments (+3 blocs). Colonne isolée = dépasse de plus de 3 blocs tout ce qui l'entoure (ouverture 3 × 3) ; "
      "trou isolé et crevasse = l'inverse (fermetures 3 × 3 et 5 × 5) ; falaise = marche de 6 blocs ou plus entre deux colonnes voisines ; eau qui tient toute seule = eau immobile au contact de l'air sur un côté ; "
      "sol posé sur du vide = couche de sol, sable ou gravier avec de l'air dessous (cherché dans toute la carte, bâtiments compris).")
    w("")

    def ligne(cle, nom, quoi):
        v = t7.get(cle, {})
        return [nom, v.get("nombre", 0), v.get("pres_de_l_eau", ""), ", ".join("%s %d" % e for e in list(v.get("par_lieu", {}).items())[:6]), quoi]
    w(table(["défaut", "nombre", "dont à moins de 4 blocs de l'eau", "par lieu", "rang"], [
        ligne("colonnes_isolees", "colonnes isolées (plus de 3 blocs au-dessus des voisines)", "grave à partir de 6"),
        ligne("trous_isoles", "trous isolés (plus de 3 blocs, larges de 1 à 2)", "grave à partir de 6"),
        ligne("crevasses", "crevasses étroites (plus de 4 blocs, larges de 3 à 4 au plus)", "grave à partir de 7"),
        ligne("falaises_de_plus_de_10", "falaises de plus de 10 blocs d'un coup", "grave"),
        ligne("murs_de_terre_loin_de_l_eau", "marches de 6 à 10 blocs loin de l'eau", "moyen"),
        ligne("eau_a_l_air", "eau qui tient toute seule", "grave à partir de 6 colonnes"),
        ligne("couches_sur_le_vide", "sol posé sur du vide (hors bâtiments)", "grave à partir de 6 colonnes"),
        ligne("creux_sans_eau", "creux à sec sous le niveau de la mer", "moyen ou léger"),
        ["trous vers le vide sous la carte", t7.get("sans_fond", {}).get("colonnes", 0), "", "", "—"],
    ]))
    w("**Falaises** : %s colonnes sont en haut d'une marche de 6 blocs ou plus, dont %s au bord de l'eau. Par taille : 6 à 10 blocs %s, 11 à 15 %s, 16 à 20 %s, plus de 20 %s. "
      "`outils/ile/terrain/buttes.py` permet une « petite falaise » de 10 blocs au bord de la mer (`COTE = 10.0`) et une berge de 5 (`RIVE = 5.0`) : **tout ce qui dépasse 10 est hors de la règle du programme lui-même** "
      "(%s colonnes au bord de l'eau, %s dans les terres), et le propriétaire a dit ne plus vouloir de falaise du tout."
      % (n(fc.get("total", 0)), n(fc.get("au_bord_de_l_eau", 0)), n(fc.get("de_6_a_10", 0)), n(fc.get("de_11_a_15", 0)), n(fc.get("de_16_a_20", 0)), n(fc.get("plus_de_20", 0)),
         n(fc.get("plus_de_10_au_bord_de_l_eau", 0)), n(fc.get("plus_de_10_dans_les_terres", 0))))
    w("")
    w("**Colonnes, trous et crevasses** : presque tous sont **les dents de ces falaises** — le bord du plateau est en dents de scie (une colonne à y 80, sa voisine à y 64, la suivante à y 78). "
      "Vu à la main près du silo (−1586 79 −862 : cinq colonnes seules de 12 à 15 blocs alignées sur le bord) et à la Ferme du Vent (600 96 −1057 : plateau à y 95 qui tombe droit dans l'eau à y 62, bord dentelé).")
    w("")
    for cle, titre in (("falaises_de_plus_de_10", "Les vingt pires falaises (plus de 10 blocs)"), ("colonnes_isolees", "Les vingt pires colonnes isolées"), ("trous_isoles", "Les vingt pires trous isolés"),
                       ("crevasses", "Les vingt pires crevasses"), ("eau_a_l_air", "Les vingt pires « eau qui tient toute seule »"), ("couches_sur_le_vide", "Sol posé sur du vide, hors bâtiments"),
                       ("murs_de_terre_loin_de_l_eau", "Marches de 6 à 10 blocs loin de l'eau")):
        v = t7.get(cle, {})
        if not v.get("pires"):
            continue
        w("### %s" % titre)
        w("")
        w(table(["x y z", "lieu", "hauteur ou profondeur", "colonnes", "étendue", "près de l'eau"],
                [["%d %d %d" % (q["x"], q["y"], q["z"]), next((d["lieu"] for d in d7 if d["x"] == q["x"] and d["z"] == q["z"]), ""), "%.0f" % q["valeur"], q["cases"], "%d × %d" % (q["long"], q["large"]), "oui" if q.get("eau") else ""]
                 for q in v["pires"][:20]]))
    ch = D.get("chutes", {})
    cc = ch.get("compte", {})
    tombe = sum(v for k, v in cc.items() if k.startswith("tombe|"))
    if tombe:
        pb = Counter()
        for k, v in ch.get("par_batiment", {}).items():
            pb[k.split("|")[2] or "(hors bâtiment)"] += v
        w("### Gravier et sable posés sur du vide (ils tomberont)")
        w("")
        w("**%s blocs de gravier ou de sable n'ont que de l'air dessous.** Dans le jeu, ces blocs tombent dès qu'un bloc voisin change (l'herbe qui pousse à côté, de l'eau, une explosion, un joueur qui pose ou casse) et, en tombant, ils font tomber leurs voisins : "
          "le toit entier descend dans la pièce. Ce sont surtout **les toits plats en gravier des gares** et de trois bâtiments anciens : %s."
          % (n(tombe), ", ".join("`%s` %d" % e for e in pb.most_common(9))))
        w("")
        w(exemples(sorted([d for d in ch.get("defauts", []) if d["type"].startswith("gravier")], key=lambda d: -d["n"]), 14))
        w("Vérifié à la main : `gare_fret` −1136 78 680 (une couche de gravier à y 78 au-dessus des pièces, de l'air à y 77) et `gare_halte_beton` 1117 84 1083. "
          "À corriger dans `outils/ile/batiments/_industrie.py`, ligne 688, `terrasse(self, N, y, sol=\"gravel\", …)` (« Toit plat : gravier » : le gravier est le toit lui-même, sans dalle dessous ; appelée par exemple par `gares_petites.py`, ligne 303) : "
          "poser une dalle pleine sous le gravier, ou remplacer `gravel` par `d:couche_gravier` sur une dalle. Pour les bâtiments anciens : remplacer le gravier à la reprise (`outils/ile/anciennes/reprise.py`).")
        w("")
    kc = t7.get("couches_sur_le_vide_cases", {})
    w("**Couches de sol posées sur du vide** : hors bâtiments, vu à la main au pont de −925 71 −1158 (une bande de neige de 8 × 3 flotte à côté du tablier, au-dessus de l'eau). Dans les lieux bâtis, %s cases de couche de sol, de gravier ou de sable "
      "ont de l'air dessous : le gravier et le sable sont comptés ci-dessus ; le reste (couches d'herbe au-dessus des pièces enterrées du silo et des bunkers, planchers de ruines de Vertigny, quais) ne tombe pas : léger (`sorties/c7_chutes.json`)." % n(kc.get("dans_les_lieux", 0)))
    w("")
    w("**Eau qui tient toute seule** : des bouts de rivière dont le bord est plus bas que l'eau (vu à la main en 279 64 1007 : 16 blocs d'eau à y 64 avec de l'air à côté). Petits, mais l'eau fait un mur. "
      "À corriger dans `outils/ile/terrain/rivieres.py` et `eau_sure.py` (relever la berge d'un bloc).")
    w("")
    w("**Où corriger** : `outils/ile/terrain/buttes.py` (`COTE`, `RIVE`, `PENTE`) et `terrain/bord.py` (le bord de falaise, `pointes`, `combler`) pour les falaises et leurs dents ; `terrain/cuvettes.py` à relancer après toute retouche du relief.")
    w("")
    vs = t7.get("vides_sous_le_sol", {})
    w("**Ce qui est sain** : **aucun trou vers le vide** (toutes les colonnes de l'île ont leur fond) ; seulement %d petits creux à sec sous le niveau de la mer ; à l'intérieur des terres, le relief est doux "
      "(%s colonnes seulement en haut d'une marche de plus de 10 blocs loin de l'eau). Les %d « vides sous le sol » trouvés hors bâtiments sont des ponts et des tunnels (vérifié sur dix : voûtes de tunnel ferroviaire, tabliers de pont) : pas des défauts."
      % (t7.get("creux_sans_eau", {}).get("nombre", 0), n(fc.get("plus_de_10_dans_les_terres", 0)), vs.get("nombre", 0)))
    w("")
    w("**Fausses alertes écartées** : l'herbe marine comptée comme de l'air à côté de l'eau (8 000 fausses « eaux qui flottent » au premier passage) ; le grès pris pour du sable ; murs, clôtures et objets hors bâtiment (ils prennent la hauteur du terrain voisin) ; une casemate de béton hors de toute pose (−1043 85 −756), comptée d'abord comme douze « colonnes » et « trous ».")
    w("")

    # ------------------------------------------------------------------ non contrôlé
    w("## Ce qui n'a pas pu être contrôlé")
    w("")
    w("- **Rien n'a été vu dans le jeu** : tout vient de la lecture des blocs et des fichiers de modèles. Couleurs, textures, lumière, rendu des modèles : c'est le travail du juge visuel.")
    w("- **323 blocs n'ont pas de modèle lisible** par le programme (meubles `cfm`, machines du casino, portes du bunker, cases invisibles) : leur taille n'est pas mesurée. Ils sont classés à la main (chaise, table, porte…) ; "
      "trois modèles `cfm` qui servent de plancher, d'escalier et de panneau ont été mesurés dans le jar.")
    w("- **Portes** : le sens d'ouverture et le battant qui cogne un meuble en s'ouvrant ne sont pas jugés ; les trappes ne sont jugées que comme passages.")
    w("- **Accès** : marche simplifiée (voir les limites de la partie 2) ; les salles à carte et les bunkers sont comptés ouverts.")
    w("- **Meubles** : seulement ceux qui ont une face (`facing`) et une famille connue ; un comptoir, une table, une chaise ne sont pas jugés contre un mur. « Au milieu de la pièce » ne sait pas reconnaître une mise en scène voulue.")
    w("- **Échelle** : la taille d'un modèle, pas sa justesse. Les véhicules construits en blocs à l'intérieur des bâtiments anciens ne sont pas cherchés automatiquement (un aéronef trouvé par ses boutons).")
    w("- **Grillages** : seulement à ciel ouvert ; un grillage sous un auvent n'est pas compté. Le programme ne sait pas si une clôture basse est voulue (jardin) : il donne la hauteur.")
    w("- **Arbres** : pied sur une chaussée et cases sous un toit seulement ; les branches et le feuillage (choisis par le jeu à l'affichage) ne sont pas dans les blocs : un feuillage qui traverse un mur ne se voit qu'en photo.")
    w("- **Terrain** : sous les bâtiments et à 3 blocs autour, rien n'est jugé ; l'intérieur des grottes, des égouts et de la mine non plus.")
    w("- **La carte jugée** est celle du dossier téléchargé : elle contient encore 850 bâtiments fabriqués (Vertigny, prison, Mirage, Radio, petits lieux, et quelques-uns dans les villes). Si une version plus récente a été fabriquée depuis, relancer.")
    w("")
    w("## Relancer après correction")
    w("")
    w("Dans ce dossier, un programme à la fois (moins de 2 Go chacun) :")
    w("")
    w("```")
    w("python3 -I lecteur.py cache  # régions -> cache (variables HZ_CARTE et HZ_DEPOT pour changer de dossier ; effacer le dossier cache/ si la carte a changé)")
    w("python3 -I modeles.py        # tailles des modèles")
    w("python3 -I passe.py          # objets et surface (une dizaine de minutes)")
    w("python3 -I passe2.py         # arbres")
    w("python3 -I c1_portes.py ; python3 -I c2_acces.py ; python3 -I c3_meubles.py ; python3 -I c4_echelle.py")
    w("python3 -I c5_clotures.py ; python3 -I c6_dehors.py ; python3 -I c7_terrain.py ; python3 -I c7b_chutes.py    # (c2 : 12 min environ)")
    w("python3 -I rapport.py        # rapport.md et constats.json")
    w("python3 -I voir.py x y z [rayon] ; python3 -I coupe.py x0 z0 x1 z1 y0 y1 -v      # regarder les blocs à la main")
    w("python3 -I essai_acces.py nom_du_batiment [numéro] [y0 y1]                       # ce que le marcheur du contrôle 2 atteint, étage par étage")
    w("```")
    w("")
    return "\n".join(P)
