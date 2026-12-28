#!/usr/bin/env python3
"""Refait les objets d'industrie, de port, de jardin et de camp de la nouvelle île : images (textures/block/rue2), maillages et modèles
(models/block/rue2), états de bloc, objets, noms (fr, en, ru) et la table BlocsRue2.java. Jamais à la main : changer les programmes de ce dossier.
Mêmes règles que les meubles d'intérieur (modules/monde/outils/meubles, à garder à côté).

    python modules/monde/outils/rue2/fabriquer_rue2.py [familles] [--copie DOSSIER]

familles : usine, quai, jardin... (toutes par défaut) ; --copie : copie des fichiers de ressources, pour l'aperçu de la carte."""
import argparse
import importlib.util
import json
import math
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outils_rue2  # noqa: E402,F401
import atelier_meubles as A  # noqa: E402
import fabriquer_meubles as F  # noqa: E402

ICI = Path(__file__).resolve().parent
VEHICULES_1 = ("civilian_vehicle_1", "civilian_vehicle_5", "police_car", "pickup")                              # débuts de nom : un programme partagé entre plusieurs images
VEHICULES_2 = ("civilian_vehicle_2", "civilian_vehicle_3", "civilian_vehicle_4", "civilian_vehicle_6", "civilian_vehicle_7", "civilian_vehicle_8", "civilian_vehicle_9", "van_", "ambulance")
VEHICULES_3 = ("bus_", "tanker_", "tractor_")
CONTENEURS_1 = ("t2_armoire", "t1_bac_roulant", "t1_bac_recyclage", "t2_sac_randonnee", "t2_commode", "t1_matelas", "t2_trousse_secours", "t2_malle", "t1_etagere_garage", "t2_etagere_conserves", "t1_pots_peinture", "t1_palette_cartons")
CONTENEURS_3 = ("t1_coffre_jouets", "t2_etabli", "t1_benne", "t1_pneus", "t2_caisse_bouteilles", "t1_etal_marche", "t2_buffet", "t1_jerricans", "t3_jerricans_essence", "t4_jerricans", "t2_servante", "t2_vaisselier", "t2_casier_vin", "t2_brouette", "t3_caisse_cartouches", "t3_glaciere_gibier")
CONTENEURS_2 = ("t2_caisse_outils", "t2_outils_jardin", "t2_boite_aux_lettres", "t2_frigo", "t2_sacs_grain", "t2_glaciere", "t2_coffre_jardin", "t1_mini_frigo", "t1_bibliotheque", "t1_cuisiniere", "t1_range_chaussures", "t1_sacs_poubelle")
CONTENEURS_4 = ("t1_poussette", "t1_valise_ouverte", "t1_cartons_ecrases", "t1_cartons_demenagement", "t1_poubelle_metal", "t1_poubelle_cuisine", "t1_table_chevet", "t1_caisses_biere", "t1_corbeille_rue", "t1_fut_brule", "t1_tas_vetements", "t1_panier_linge", "t1_sac_a_main", "t1_presentoir_journaux", "t1_classeur_metal", "t1_distributeur_snacks", "t1_caddie_renverse")
CONTENEURS_5 = ("t1_tiroir_tombe", "t1_meuble_vasque", "t1_chariot_menage", "t1_vestiaire", "t1_cagettes_marche", "t1_frigo_boissons", "t1_sacs_courses", "t1_cartable", "t1_grand_cabas", "t1_fauteuil", "t1_canape", "t1_lave_linge", "t1_bureau_ecolier", "t1_paquets_journaux", "t1_micro_ondes", "t1_element_cuisine", "t1_meuble_tv", "t1_boites_pizza")
CONTENEURS_6 = ("t2_valise", "t2_tonneau", "t2_valises_anciennes", "t2_seau", "t2_machine_coudre", "t2_materiel_camping", "t2_sacoche", "t2_tondeuse", "t2_cuisiniere_bois", "t2_coffre_bois", "t2_caisse_peche", "t2_clapier", "t2_bidons_lait")
CONTENEURS_7 = ("t2_caisse_ferme", "t2_boites_chaussures", "t2_panier", "t2_sac_sport", "t2_congelateur_coffre", "t2_ruche", "t2_caisses_pommes", "t2_bottes_paille", "t2_sacs_engrais", "t2_cartons", "t2_bac_rangement", "t2_caisse_lait")
CONTENEURS_8 = ("t3_sac_secours", "t3_valise_scientifique", "t3_sac_carabine", "t3_caisse_police", "t3_sac_chasse", "t3_sac_tactique", "t3_extincteurs", "t3_casier_police", "t3_caisse_securite_civile", "t3_caisse_preuves", "t3_extincteur_chariot", "t3_brancard", "t3_armoire_fusils", "t3_caisse_pieges", "t3_trousse_soins", "t3_caisse_douane", "t3_bouee_sauvetage", "t3_boucliers", "t3_valise_arme")
CONTENEURS_9 = ("t3_tenue_feu", "t3_ratelier_chasse", "t3_sac_saisie", "t3_sac_police", "t3_malle_pompier", "t3_motopompe", "t3_housse_fusil", "t3_gilet_caisse", "t3_malle_balisage", "t3_herse_cloutee", "t3_coffre_chasse", "t3_devidoir_lances", "t3_sacs_appats", "t3_bureau_police", "t3_cage_scelles", "t3_mirador_coffre", "t3_mallette_radar", "t3_topcase_moto", "t3_coffre_pickup")
CONTENEURS_10 = ("t4_sac_a_dos", "t4_caisse_genie", "t4_paquetage", "t4_rations", "t4_caisse_radio", "t4_sac_marin", "t4_poste_radio", "t4_futs", "t4_cantine", "t4_caisses_munitions", "t4_caisse_munitions_bois", "t4_bobine_cable", "t4_sac_infirmier", "t4_caisse_bois_longue", "t4_lit_picot", "t4_porte_cartes", "t4_caisse_medicale", "t4_caisse_explosifs", "t4_cantine_officier")
CONTENEURS_11 = ("t4_caisse_filet", "t4_caisse_grenades", "t4_caisse_conserves", "t4_cantine_ouverte", "t4_gilets_pare_balles", "t4_caisse_fusils", "t4_norvegiens_cuisine", "t4_sac_eau", "t4_sacs_sable", "t4_ratelier_campagne", "t4_table_armurier", "t4_caisse_obus", "t4_paquetage_tente", "t4_filet_camouflage", "t4_caisse_fumigenes", "t4_caisse_rangers", "t4_caisse_lampes", "t4_caisse_claymore", "t4_portant_brelages")
CONTENEURS_12 = ("t5_caisse_optiques", "t5_poste_observation", "t5_caisse_transmissions", "t5_bloc_batteries", "t5_groupe_electrogene", "t5_mitrailleuse_trepied", "t5_kit_decontamination", "t5_cantine_onu", "t5_caisse_nrbc", "t5_glaciere_vaccins", "t5_sac_radio", "t5_palette_largage", "t5_bidons_eau_onu", "t5_caisse_pieces_blinde", "t5_caisse_munitions_lourdes", "t5_projecteur_campagne", "t5_armoire_armes")
CONTENEURS_13 = ("t5_caisse_fusees", "t5_caisse_medicale_onu", "t5_sac_parachute", "t5_poste_commandement", "t5_aide_humanitaire", "t5_table_operations", "t5_reservoir_souple", "t5_coffre_vehicule", "t5_robot_demineur", "t5_caisse_lance_roquettes", "t5_rack_obus", "t5_caisse_armes_onu", "t5_caisse_tentes_onu", "t5_caisse_mines", "t5_caisse_mortier", "t5_caisse_casques_bleus")
CONTENEURS_14 = ("t6_frigo_labo", "t6_caisse_labo", "t6_dewar_azote", "t6_mallette_ouverte", "t6_caisse_scellee", "t6_poste_securite", "t6_capsule_echantillons", "t6_station_satellite", "t6_caisse_missiles", "t6_coffre_fort_grand", "t6_armoire_forte", "t6_caisse_prototype", "t6_caisson_plomb", "t6_cage_munitions", "t6_boite_noire", "t6_coffre_code", "t6_coffres_banque", "t6_fut_biologique")
CONTENEURS_15 = ("t6_conteneur_securise", "t6_valise_drone", "t6_pupitre_lancement", "t6_ratelier_mural", "t6_valise_diplomatique", "t6_coffre_munitions_blinde", "t6_chariot_urgence", "t6_armoire_cles", "t6_coffre_mural", "t6_terminal_biometrique", "t6_vitrine_arme", "t6_caisse_lingots", "t6_baie_serveurs", "t6_distributeur_billets", "t6_valise_fonds", "t6_chariot_fonds", "t6_malle_bijoux", "t6_brouilleur", "t6_coffre_sol")
FAMILLES = [("usine", ("energie", "commande"), 512), ("quai", ("usine", "port", "camp"), 512), ("jardin", ("jardin",), 512),
            ("rue", ("signalisation", "rue", "poteaux"), 512), ("desert", ("desert",), 512),
            ("epaves", ("epaves",), 512),
            ("mobilier", ("mobilier",), 256), ("vehicules_1", ("vehicules",), 1024, VEHICULES_1), ("vehicules_2", ("vehicules",), 1024, VEHICULES_2), ("vehicules_3", ("vehicules",), 1024, VEHICULES_3), ("accidentee", ("vehicules",), 256, ("voiture_accidentee",)), ("moto", ("moto",), 256),
            ("conteneurs_1", ("conteneurs",), (512, None), CONTENEURS_1), ("conteneurs_2", ("conteneurs_2",), (512, None), CONTENEURS_2), ("conteneurs_3", ("conteneurs_3",), (512, None), CONTENEURS_3), ("conteneurs_4", ("conteneurs_4",), (512, None), CONTENEURS_4), ("conteneurs_5", ("conteneurs_5",), (512, None), CONTENEURS_5), ("conteneurs_6", ("conteneurs_6",), (512, None), CONTENEURS_6), ("conteneurs_7", ("conteneurs_7",), (512, None), CONTENEURS_7), ("conteneurs_8", ("conteneurs_8",), (512, None), CONTENEURS_8), ("conteneurs_9", ("conteneurs_9",), (512, None), CONTENEURS_9), ("conteneurs_10", ("conteneurs_10",), (512, None), CONTENEURS_10), ("conteneurs_11", ("conteneurs_11",), (512, None), CONTENEURS_11), ("conteneurs_12", ("conteneurs_12",), (512, None), CONTENEURS_12), ("conteneurs_13", ("conteneurs_13",), (512, None), CONTENEURS_13), ("conteneurs_14", ("conteneurs_14",), (512, None), CONTENEURS_14), ("conteneurs_15", ("conteneurs_15",), (512, None), CONTENEURS_15)]        # image, programmes, taille
JAVA = ICI.parents[1] / "src/commun/java/fr/heraliz/decors/BlocsRue2.java"
LOOT = ICI.parents[2] / "loot/src"
# conteneurs fouillés qui restent ouverts (28/12) : un programme déclaré par « ouvrable » (outils_rue2) écrit aussi « nom_ouvert », que l'état de bloc donne à
# « fouille=true ». Voitures : leurs blocs (identifiants figés) gardent leur état de bloc, seul le modèle de l'état fouillé s'ajoute.
VOITURES_FOUILLEES = {"civilian_vehicle_%d" % i: "t1_vehicule_civil_%d" % i for i in range(1, 10)} | {"van_blue": "t1_camionnette_bleue"}
OUVRABLES = LOOT / "commun/resources/assets/heraliz_loot/conteneurs_ouvrables.json"


# image : mod dont les blocs existent déjà (ni Java, ni noms) ; ETATS : leurs états de bloc sont réécrits aussi (notre avant est au sud), le modèle entier dans la partie nommée
AILLEURS = {"epaves": "heralisz_utils", "mobilier": "heraliz_decors", "vehicules_1": "heraliz_loot", "vehicules_2": "heraliz_loot", "vehicules_3": "heraliz_loot", "accidentee": "heraliz_decors", "moto": "heraliz_loot", "conteneurs_1": "heraliz_loot", "conteneurs_2": "heraliz_loot", "conteneurs_3": "heraliz_loot", "conteneurs_4": "heraliz_loot", "conteneurs_5": "heraliz_loot", "conteneurs_6": "heraliz_loot", "conteneurs_7": "heraliz_loot", "conteneurs_8": "heraliz_loot", "conteneurs_9": "heraliz_loot", "conteneurs_10": "heraliz_loot", "conteneurs_11": "heraliz_loot", "conteneurs_12": "heraliz_loot", "conteneurs_13": "heraliz_loot", "conteneurs_14": "heraliz_loot", "conteneurs_15": "heraliz_loot"}
DOSSIER = {"heraliz_loot": "ark/"}                                                                              # dossier des modèles remplacés, sous models/block (conteneurs de butin : « conteneurs »)
ETATS = {"banc_parc": (None, 0), "banc_parc_casse": (None, 0), "lampadaire_casse": (None, 0), "lampadaire_tombe": ("pied", 0), "voiture_accidentee": ("r0_g", 180)}     # partie, quart de tour (180 : modèle au nez vers le nord)


def charger(nom):
    """Charge un programme de CE dossier (celui des meubles a des noms voisins)."""
    cle = "rue2_" + nom
    if cle not in sys.modules: d = importlib.util.spec_from_file_location(cle, ICI / f"{nom}.py"); sys.modules[cle] = m = importlib.util.module_from_spec(d); d.loader.exec_module(m)
    return sys.modules[cle]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("familles", nargs="*"); ap.add_argument("--copie", type=Path); a = ap.parse_args(); B, faits, tous = A.ASSETS, [], []
    for q in ("blockstates", "models/block/rue2", "models/item", "textures/block/rue2"): (B / q).mkdir(parents=True, exist_ok=True)
    M = B / "models/block/rue2"
    for image, programmes, taille, *debuts in FAMILLES:
        if image in AILLEURS and a.familles and image not in a.familles: continue
        avant = set(A.FACES) if not debuts else {n for n in A.FACES if not n.startswith(debuts[0])}
        for q in programmes: charger(q)
        L = [A.FACES[n]() for n in A.FACES if n not in avant and (not debuts or n.startswith(debuts[0]))]
        if image in AILLEURS: ailleurs(image, AILLEURS[image], L, taille, a.copie); continue
        tous += L
        if a.familles and image not in a.familles: continue
        P = A.Planche(image, L, taille).peindre(); t = "heraliz_decors:block/rue2/" + image
        f = B / f"textures/block/rue2/{image}.png"; Image.fromarray(P.img, "RGBA").save(f, optimize=True); faits.append(f); f = M / f"{image}.mtl"; F.ecrire(f, F.MTL.format(t=t)); faits.append(f)
        print(f"[rue2] {image} : {len(L)} objets, image {taille} x {taille} remplie à {P.plein:.0%} (finesse x {P.k:.2f})")
        for m in L:
            F.ecrire(M / f"{m.nom}.obj", m.obj(image).replace("outils/meubles", "outils/rue2")); troue = any((P.img[f.source.y:f.source.y + f.source.ph, f.source.x:f.source.x + f.source.pw, 3] < 128).any() for f in m.faces)
            F.ecrire(M / f"{m.nom}.json", json.dumps({"loader": "forge:obj", "model": f"heraliz_decors:models/block/rue2/{m.nom}.obj", "flip_v": False, "automatic_culling": m.cases[0] == 1, "shade_quads": True, "emissive_ambient": True,
                                                      "ambientocclusion": False, "render_type": "minecraft:cutout_mipped" if troue else "minecraft:solid", "textures": {"particle": F.PARTICULE[m.matiere]}}, indent=1) + "\n")
            n = m.cases[0] * m.cases[1] * m.cases[2]; v = {}
            for c in range(n):
                for fa, y in F.ANGLE.items(): q = {"model": f"heraliz_decors:block/rue2/{m.nom}" if c == 0 else f"heraliz_decors:block/rue2/vide_{m.matiere}"}; q.update({"y": y} if y and c == 0 else {}); v[(f"case={c}," if n > 1 else "") + f"facing={fa}"] = q
            F.ecrire(B / f"blockstates/{m.nom}.json", json.dumps({"variants": v}, indent=1) + "\n"); F.ecrire(B / f"models/item/{m.nom}.json", json.dumps({"parent": f"heraliz_decors:block/rue2/{m.nom}", "display": F.affichage(m)}, indent=1) + "\n")
            faits += [M / f"{m.nom}.obj", M / f"{m.nom}.json", B / f"blockstates/{m.nom}.json", B / f"models/item/{m.nom}.json"]
    for q in sorted({m.matiere for m in tous if m.cases[0] * m.cases[1] * m.cases[2] > 1}): faits.append(M / f"vide_{q}.json"); F.ecrire(faits[-1], json.dumps({"textures": {"particle": F.PARTICULE[q]}, "elements": []}) + "\n")
    java(tous); langues(tous, B); ouvrables()
    if a.copie:
        for f in faits: c = a.copie / f.relative_to(B); c.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, c)
    print("[rue2]", len(tous), "objets,", sum(m.compte() for m in tous), "faces"); return tous


def modele(ns, chemin, planche, m, particule):
    """Fichier de modèle d'un maillage ; percé seulement s'il a des trous."""
    troue = any((planche.img[f.source.y:f.source.y + f.source.ph, f.source.x:f.source.x + f.source.pw, 3] < 128).any() for f in m.faces)
    return {"loader": "forge:obj", "model": f"{ns}:models/block/{chemin}.obj", "flip_v": False, "automatic_culling": False, "shade_quads": True, "emissive_ambient": True, "ambientocclusion": False,
            "render_type": "minecraft:cutout_mipped" if troue else "minecraft:solid", "textures": {"particle": particule}}


def serrer(F, W, H):
    """Range les images au plus serré (rectangles libres les plus grands, meilleur petit reste) ; plusieurs ordres essayés. Vrai si tout tient."""
    for ordre in (lambda f: (-f.ph, -f.pw), lambda f: (-max(f.pw, f.ph), -min(f.pw, f.ph)), lambda f: -f.pw * f.ph, lambda f: (-f.pw, -f.ph)):
        libres, ou = [(0, 0, W + 1, H + 1)], []
        for f in sorted(F, key=ordre):
            w, h, m = f.pw, f.ph, None
            for x, y, a, b in libres:
                if w <= a and h <= b and (m is None or (min(a - w, b - h), y, x) < m): m = (min(a - w, b - h), y, x)
            if m is None: break
            _, y, x = m; ou.append((f, x, y)); neuf = []
            for q in libres:
                X, Y, a, b = q
                if x >= X + a or x + w <= X or y >= Y + b or y + h <= Y: neuf.append(q); continue
                if x > X: neuf.append((X, Y, x - X, b))
                if x + w < X + a: neuf.append((x + w, Y, X + a - x - w, b))
                if y > Y: neuf.append((X, Y, a, y - Y))
                if y + h < Y + b: neuf.append((X, y + h, a, Y + b - y - h))
            neuf = [q for q in set(neuf) if q[2] >= 2 and q[3] >= 2]; libres = [q for q in neuf if not any(r != q and r[0] <= q[0] and r[1] <= q[1] and r[0] + r[2] >= q[0] + q[2] and r[1] + r[3] >= q[1] + q[3] for r in neuf)]
        else:
            for f, x, y in ou: f.x, f.y = x, y
            return True
    return False


def planche(image, L, taille):
    """Image d'une famille ; (largeur, None) : hauteur juste suffisante, multiple de 16, images serrées (jamais moins fines que demandé)."""
    if isinstance(taille, int): return A.Planche(image, L, taille).peindre()
    larg, haut = taille; P = A.Planche(image, L, larg); ancien, P_ = A.Objet._etageres, None; A.Objet._etageres = staticmethod(serrer)
    try:
        P.taille = (larg, 4096); P.ranger(); aire = sum((f.pw + 1) * (f.ph + 1) for f in P.uniques)
        for h in ([haut] if haut else range(max(64, math.ceil(aire / larg / 0.985 / 16) * 16), 2064, 16)):
            P.taille = (larg, h)
            if serrer_essai(P.uniques, larg, h): P_ = P; break
        if P_ is None: raise SystemExit("trop d'objets pour " + image)
        for m in L: m.taille = P.taille
        return P.peindre()
    finally: A.Objet._etageres = staticmethod(ancien)


def serrer_essai(F, W, H):
    for f in F: f.pw += 1; f.ph += 1
    ok = serrer(F, W, H)
    for f in F: f.pw -= 1; f.ph -= 1
    return ok


def ailleurs(image, ns, L, taille, copie):
    """Blocs déjà en jeu d'un autre mod : on ne refait que leur image et leurs modèles (et leurs versions de loin, « _loin »)."""
    B = A.ASSETS.parent / ns if ns != "heraliz_loot" else ICI.parents[2] / "loot/src/client/resources/assets/heraliz_loot"; M = B / "models/block"; P = planche(image, L, taille); t = f"{ns}:block/{image}"; butin = image.startswith("conteneurs"); d_ = "conteneurs" if butin else image
    q = "conteneurs/" if butin else DOSSIER.get(ns, ""); faits = [B / f"textures/block/{image}.png", M / f"{d_}/{image}.mtl"]; noms = {m.nom for m in L}
    for f in faits: f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(P.img, "RGBA").save(faits[0], optimize=True); F.ecrire(faits[1], F.MTL.format(t=t))
    for m in L:
        o = M / f"{d_}/{m.nom}.obj"; j = M / f"{q}{m.nom}.json"; F.ecrire(o, m.obj(image).replace("outils/meubles", "outils/rue2")); d = modele(ns, f"{d_}/{m.nom}", P, m, F.PARTICULE[m.matiere])
        if not m.nom.endswith("_loin"): d["display"] = F.affichage(m)
        F.ecrire(j, json.dumps(d, indent=1) + "\n"); faits += [o, j]
        if butin and not (m.nom.endswith("_ouvert") and m.nom[:-7] in noms):       # conteneur de butin : quatre sens, plus de maillage fabriqué par le jeu ; un modèle « _ouvert » n'est pas un bloc
            e = B / f"blockstates/{m.nom}.json"; i = B / f"models/item/{m.nom}.json"; F.ecrire(e, json.dumps({"variants": etats(ns, q + m.nom, m.nom + "_ouvert" in noms)}, indent=1) + "\n"); F.ecrire(i, json.dumps({"parent": f"{ns}:block/{q}{m.nom}"}, indent=1) + "\n"); faits += [e, i]
        if m.nom in VOITURES_FOUILLEES and m.nom + "_ouvert" in noms: e = B / f"blockstates/{VOITURES_FOUILLEES[m.nom]}.json"; F.ecrire(e, json.dumps({"variants": etats(ns, q + m.nom, True)}, indent=1) + "\n"); faits.append(e)
        if m.nom in ETATS:
            e = B / f"blockstates/{m.nom}.json"; v = {}
            for c in json.loads(e.read_text(encoding="utf-8"))["variants"]: p = dict(x.split("=") for x in c.split(",")); y = (F.ANGLE[p["facing"]] + ETATS[m.nom][1]) % 360; v[c] = {"model": f"{ns}:block/{m.nom}", **({"y": y} if y else {})} if p.get("partie") == ETATS[m.nom][0] else {"model": f"{ns}:block/rue2/vide_{m.matiere}"}
            i = B / f"models/item/{m.nom}.json"; F.ecrire(e, json.dumps({"variants": v}, indent=1) + "\n"); F.ecrire(i, json.dumps({"parent": f"{ns}:block/{m.nom}"}, indent=1) + "\n"); faits += [e, i]
    if copie:
        for f in faits: c = copie.parent / ns / f.relative_to(B); c.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, c)
    print(f"[rue2] {image} ({ns}) : {', '.join('%s %d' % (m.nom, m.compte()) for m in L)} faces ; image {P.taille[0]} x {P.taille[1]} remplie à {P.plein:.0%} (finesse x {P.k:.2f})")


def etats(ns, modele, ouvrable):
    """Variantes d'un conteneur de butin : quatre sens ; s'il a un modèle ouvert, c'est celui de « fouille=true »."""
    if not ouvrable: return {f"facing={fa}": {"model": f"{ns}:block/{modele}", **({"y": y} if y else {})} for fa, y in F.ANGLE.items()}
    return {f"facing={fa},fouille={e}": {"model": f"{ns}:block/{modele}" + ("_ouvert" if e == "true" else ""), **({"y": y} if y else {})} for fa, y in F.ANGLE.items() for e in ("false", "true")}


def ouvrables():
    """Liste des conteneurs qui ont un modèle ouvert (lue par le serveur : fr.heraliz.loot.ConteneurBlock.ouvrable), d'après tous les programmes, fabriqués ou non cette fois-ci."""
    for image, programmes, *_ in FAMILLES:
        if AILLEURS.get(image) == "heraliz_loot":
            for q in programmes: charger(q)
    L = sorted(VOITURES_FOUILLEES.get(n, n) for n in outils_rue2.OUVRABLES); F.ecrire(OUVRABLES, json.dumps(L, indent=1) + "\n"); return L


def langues(L, B):
    """Noms dans les trois langues, rangés après ceux du premier objet de décor (jamais à la fin du fichier : les autres ajouts s'y font)."""
    for k, code in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = B / f"lang/{code}.json"; t = f.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"; d = json.loads(t); ligne = lambda c, v: " " + json.dumps(c, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False) + ","
        l = t.split(nl); ici = 1 + next(i for i, q in enumerate(l) if '"block.heraliz_decors.' in q)
        for m in L:
            c = f"block.heraliz_decors.{m.nom}"
            if c in d: l = [q[:q.index(":")] + ": " + json.dumps(m.noms[k], ensure_ascii=False) + ("," if q.rstrip().endswith(",") else "") if q.strip().startswith(json.dumps(c) + ":") else q for q in l]
            else: l.insert(ici, ligne(c, m.noms[k]))
            ici = 1 + next(i for i, q in enumerate(l) if q.strip().startswith(json.dumps(c) + ":"))
        t = nl.join(l); json.loads(t); f.write_bytes(t.encode("utf-8"))


def java(L):
    """Table des objets dans BlocsRue2.java, entre les deux repères."""
    t = JAVA.read_text(encoding="utf-8"); a, b = "        // <objets>\n", "        // </objets>\n"; nb = lambda v: ("%.2f" % v).rstrip("0").rstrip("."); M = []
    for m in L:
        q = ";".join(",".join(" ".join(nb(v) for v in c) for c in case) for case in F.boites_par_case(m)); M.append('        o("%s", %d, %d, %d, %s, %d, %s, "%s");\n' % (m.nom, *m.cases, m.matiere.upper(), m.lum, "true" if m.traversable else "false", q))
    i, j = t.index(a) + len(a), t.index(b); F.ecrire(JAVA, t[:i] + "".join(M) + t[j:])


if __name__ == "__main__":
    main()
