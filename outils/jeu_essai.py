"""Vrai jeu automatique (23/12, audit avant l'ouverture) : un VRAI serveur HeraliZ (Mohist, nos mods, plugins et réglages du
dépôt, la vraie carte de l'île) et un VRAI client Minecraft (Forge 47.4.0 et exactement les mods du launcher), sur une
machine de GitHub sans écran ni carte graphique (Xvfb et Mesa). Le client joue un script (HeraliZ Capture, module jamais
livré) : captures d'écran, déplacements, clics, comme un joueur SANS droits d'opérateur ; l'outil tape dans la console du
serveur les commandes que le script demande (étape « console »).

    python outils/jeu_essai.py client <lanceur>
        télécharge Minecraft 1.20.1 (site de Mojang), ses bibliothèques et ses fichiers (sans les sons), puis installe Forge
    python outils/jeu_essai.py jouer <serveur> <lanceur> <script.json> --carte <carte.zip> [--rapport <dossier>]
        prépare et démarre le serveur, lance le client, attend la fin du script, range les captures et les journaux
    python outils/jeu_essai.py montrer <rapport> [--largeur 960]
        captures en petit dans le journal de la tâche GitHub (lignes « IMG », pour qui ne peut pas télécharger l'artefact)

Réglages d'un script, dans son champ « options » (tous facultatifs) : {"monde": "plat"} monde plat neuf au lieu de la carte
(essais de tir) ; {"banc": true} bots de charge sur ce serveur (cible des tirs) ; {"reseau": true} ping simulé entre le client
et le serveur (étape « reseau » du script, Relais) ; {"difficulte": "easy"} monstres permits (sinon le serveur démarre en paisible
et refuse tout zombie, même posé par /summon) ; {"taille": "640x360"} fenêtre du jeu ; {"vue": 6} distance de vue ;
{"reglages": {"heralisz_tactical-server.toml": {"places_vues": "false"}}} valeurs changées dans defaultconfigs/ ou config/ de
CE serveur d'essai (comparer avant / après) ; {"carte": "carte-ile"} nouvelle carte (Release choisie par jeu_essai.yml) ;
{"lot": "ile_24dec"} serveur/commandes/<lot>.txt joué dans la console avant l'arrivée du joueur, comme le jour de la bascule (protection de la carte,
salles à carte, extractions, arrivées, territoires, zones de zombies) ; {"monde": "plat", "carte_locale":
"outils/capture/parcelles/foret.zip"} petit monde d'essai du dépôt, monde plat autour ; {"comme": "ci_tirs.json"} étapes et réglages repris d'un autre script ;
{"packs": ["outils/capture/packs/avant_objets26"]} paquets d'images du dépôt copiés dans resourcepacks/ du joueur ; l'étape {"packs": ["file/avant_objets26"]} les met,
{"packs": []} les retire, dans la même partie (mesures « endroit__avant_1 », « endroit__apres_1 »… : tableau d'alternance) ;
{"textures": ["A_feuillages"]} et {"textures_bases": "maquettes/.../assets"} textures proposées, mises dans la copie d'essai du
mod (vues avant / après) ; {"modeles": "maquettes/.../assets"} (ou une liste) pareil pour plusieurs mods, un sous-dossier par mod ;
{"configs": {"heraliz_loot-client.toml": "[rendu]\\n..."}} réglages du joueur, écrits dans config/ de son jeu ;
{"fichiers": {"heraliz_clashwar/clashwar.json": {...}}} fichiers écrits dans le dossier de CE serveur d'essai avant son démarrage (texte, ou JSON) ;
{"bilan": "tournoi"} essai joué par des bots du banc (/bots tournoi) : une ligne « [tournoi] RATÉ » du serveur, ou pas de « [tournoi] BILAN », et la partie
est comptée en échec ;
{"controles": [{"nom": "caisse ouverte", "dans": "joueur", "motif": "^contenu caisse", "apres": "MARQUE 1", "avant": "MARQUE 2", "fois": [1, 1]}]} une ligne « RÉUSSI »
ou « RATÉ » par contrôle, dans le journal et dans <rapport>/controles.txt : combien de lignes du journal du serveur (ou du joueur : "dans": "joueur") répondent au motif entre
deux repères (écrits par exemple par {"console": "say MARQUE 1"} ; sans repère : du début à la fin) ; "fois" [1, null] sinon, [0, 0] : jamais. Un seul raté, et la partie est
comptée en échec ;
{"largeur": 1920} largeur des images montrées dans le journal de la tâche (960 sinon) ; {"avant_apres": true} le même script deux
fois de suite sur la même machine, sans les images proposées (textures, textures_bases, modeles) puis avec : photos « avant_… » et
« apres_… », et tableau des durées d'image (étapes « mesurer ») ; seule façon sûre de comparer la fluidité (les machines de GitHub ont jusqu'à 25 % d'écart) ;
"temoin" au lieu de true : deux fois SANS les images (dit combien le deuxième passage perd ou gagne tout seul) ; "inverse" : avec, puis sans.
{"carte": "carte-ile", "carte_avant": "carte-loot"} deux cartes l'une après l'autre sur la même machine : « etapes_avant » du script sur la
première, puis « etapes » sur la seconde (le serveur redémarre entre les deux), et le même tableau des durées d'image.
{"preuve": true} preuve « aucune trace » (outils/preuve_carte.py, cargo en mer) : les fichiers de région autour des mouillages comparés à la carte livrée, case par
case, à chaque ligne {"console": "!preuve <nom>"}, après chaque arrêt brutal (« tuer ») avant que le serveur ne reparte, et après l'arrêt normal de la fin ; une seule
case du navire différente, et la partie est comptée en échec.
Étape « travelling » (film, outils/film_ile.py) : les images de chaque plan reviennent en vidéo, <rapport>/film/<plan>.mp4, et cinq d'entre elles en captures.

Le client entre comme un nouveau joueur : /register, puis le créateur de personnage (PREAMBULE). Sans ça, AuthMe ne le dit
pas « connecté » et l'anticheat retient tous les messages des mods (tirs, clans, bases) : premier essai du 23/12, 0 balle sur
1 200 acceptée. {"connexion": false} : sans ce début.

Rien n'est envoyé au Ptero ni au site ; aucun secret ; tout est jeté après. Compte hors ligne « HzCapture », inventé.
Workflow : .github/workflows/jeu_essai.yml. Étapes possibles d'un script : en tête de
modules/capture/src/client/java/fr/heraliz/capture/client/Script.java.
"""
import argparse
import asyncio
import base64
import concurrent.futures
import hashlib
import json
import os
import random
import re
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "outils"))

MINECRAFT = "1.20.1"
FORGE = "47.4.0"   # version de Forge des joueurs (gradle.properties, outils/pack_launcher.py)
VERSION = "%s-forge-%s" % (MINECRAFT, FORGE)
PSEUDO = "HzCapture"
# début de chaque script : inscription et connexion à AuthMe (mot de passe au hasard, « @mdp »), puis personnage validé (Entrée)
# fenêtre de chargement de Forge (« early display ») plantée au tout début du lancement
PLANTAGE_FORGE = r"Crash during font initialization|Failed to initialize graphics window"
PREAMBULE = [
    {"attendre": 40}, {"commande": "register @mdp @mdp"}, {"attendre_ecran": "CharacterCreatorScreen", "max": 600}, {"attendre": 40},
    {"capture": "a00_personnage"}, {"touche_ecran": 257}, {"attendre": 60}, {"fermer": True}, {"attendre": 20},
]
# deuxième passe (« avant_apres ») : le compte existe déjà
RETOUR = [{"attendre": 40}, {"commande": "login @mdp"}, {"attendre": 60}, {"fermer": True}, {"attendre": 20}]
MANIFESTE = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
FICHIERS = "https://resources.download.minecraft.net/"
INSTALLEUR = "https://files.minecraftforge.net/maven/net/minecraftforge/forge/{0}-{1}/forge-{0}-{1}-installer.jar".format(MINECRAFT, FORGE)


def dire(*a):
    print("[jeu] " + " ".join(str(x) for x in a), flush=True)


# ------------------------------------------------------------------ Minecraft et Forge

def telecharger(url, dst, sha1=None, essais=4):
    """Fichier téléchargé une fois (gardé s'il a déjà la bonne empreinte), plusieurs essais."""
    if dst.exists() and (not sha1 or hashlib.sha1(dst.read_bytes()).hexdigest() == sha1):
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    for k in range(essais):
        try:
            # le site de Forge refuse les requêtes sans nom de navigateur
            q = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (essai automatique)"})
            with urllib.request.urlopen(q, timeout=60) as r:
                d = r.read()
            if sha1 and hashlib.sha1(d).hexdigest() != sha1:
                raise OSError("empreinte fausse")
            dst.write_bytes(d)
            return True
        except OSError as e:
            if k == essais - 1:
                raise SystemExit("[jeu] téléchargement impossible : %s (%s)" % (url, e))
            time.sleep(2 * (k + 1))


def installer_client(lanceur):
    import client_essai
    lanceur.mkdir(parents=True, exist_ok=True)
    manif = lanceur / "manifeste.json"
    telecharger(MANIFESTE, manif)
    v = next(x for x in json.loads(manif.read_text(encoding="utf-8"))["versions"] if x["id"] == MINECRAFT)
    dv = lanceur / "versions" / MINECRAFT
    telecharger(v["url"], dv / (MINECRAFT + ".json"), v.get("sha1"))
    jeu = json.loads((dv / (MINECRAFT + ".json")).read_text(encoding="utf-8"))
    c = jeu["downloads"]["client"]
    telecharger(c["url"], dv / (MINECRAFT + ".jar"), c["sha1"])

    if not (lanceur / "versions" / VERSION / (VERSION + ".json")).exists():
        inst = lanceur / "forge-installer.jar"
        telecharger(INSTALLEUR, inst)
        (lanceur / "launcher_profiles.json").write_text('{"profiles": {}}', encoding="utf-8")
        dire("installeur de Forge", FORGE)
        r = subprocess.run(["java", "-Djava.awt.headless=true", "-jar", str(inst), "--installClient", str(lanceur)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=lanceur)
        if r.returncode != 0:
            print(r.stdout.decode("utf-8", "replace")[-4000:])
            raise SystemExit("[jeu] installeur de Forge : code %d" % r.returncode)
    forge = json.loads((lanceur / "versions" / VERSION / (VERSION + ".json")).read_text(encoding="utf-8"))

    liste = []
    for lib in jeu["libraries"] + forge["libraries"]:
        art = lib.get("downloads", {}).get("artifact")
        if art and art.get("url") and client_essai.regles_ok(lib.get("rules")):
            liste.append((art["url"], lanceur / "libraries" / art["path"], art.get("sha1")))
    ai = jeu["assetIndex"]
    fi = lanceur / "assets" / "indexes" / (ai["id"] + ".json")
    telecharger(ai["url"], fi, ai["sha1"])
    objets = json.loads(fi.read_text(encoding="utf-8"))["objects"]
    gardes = 0
    for nom, o in objets.items():
        # ni sons (pas de carte son ici) ni les langues que nos joueurs n'ont pas
        if "/sounds/" in nom or (nom.startswith("minecraft/lang/") and not re.search(r"/(fr_fr|en_us|en_gb|ru_ru)\.json$", nom)):
            continue
        h = o["hash"]
        liste.append((FICHIERS + h[:2] + "/" + h, lanceur / "assets" / "objects" / h[:2] / h, h))
        gardes += 1
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        neufs = sum(bool(x) for x in ex.map(lambda t: telecharger(*t), liste))
    dire("client prêt : %d bibliothèques et fichiers (%d neufs), dont %d fichiers du jeu" % (len(liste), neufs, gardes))


# ------------------------------------------------------------------ dossier de jeu et serveur

OPTIONS = {
    "lang": "fr_fr", "pauseOnLostFocus": "false", "fullscreen": "false", "tutorialStep": "none", "onboardAccessibility": "false",
    "skipMultiplayerWarning": "true", "joinedFirstServer": "true", "narrator": "0", "renderDistance": "8", "guiScale": "0",
    "soundCategory_master": "0.0", "fov": "0.0", "bobView": "false",
    # comme chez les joueurs (ReglagesDefaut) ; sans cette ligne, les ombres revenaient au deuxième passage et faussaient les comparaisons (26/12)
    "entityShadows": "false",
}


def lire_script(chemin):
    """Script et ses options ; « comme » : étapes, départ et options d'un autre script du même dossier, les siennes en plus."""
    s = json.loads(Path(chemin).read_text(encoding="utf-8"))
    autre = s.get("options", {}).get("comme")
    if autre:
        base = lire_script(Path(chemin).parent / Path(autre).name)
        s = dict(base, **{k: v for k, v in s.items() if k != "options"}, options=dict(base.get("options", {}), **s["options"]))
        s["options"].pop("comme")
    return s


def textures_dans_jar(mods, repere, prefixe, dossiers):
    """Textures proposées au propriétaire, mises dans la COPIE d'essai du jar qui contient le fichier « repere » : les vues
    avant et après montrent ce que donnerait le vrai mod. (Le jeu refuse tout pack ajouté par un joueur : PackImpose.)"""
    neufs = {prefixe + f.relative_to(d).as_posix(): f for d in dossiers for f in sorted(d.rglob("*")) if f.is_file()}
    if not neufs:
        raise SystemExit("[jeu] aucune texture dans %s" % ", ".join(str(d) for d in dossiers))
    for jar in sorted(mods.glob("*.jar")):
        with zipfile.ZipFile(jar) as z:
            anciens = set(z.namelist())
            if repere not in anciens:
                continue
            copie = jar.with_suffix(".essai")
            with zipfile.ZipFile(copie, "w", zipfile.ZIP_DEFLATED) as n:
                for e in z.infolist():
                    if e.filename not in neufs:
                        n.writestr(e, z.read(e))
                for nom, f in neufs.items():
                    n.write(f, nom)
        os.replace(copie, jar)
        dire("textures d'essai dans %s : %d fichiers, dont %d remplacés" % (jar.name, len(neufs), len(anciens & set(neufs))))
        return
    raise SystemExit("[jeu] aucun jar joueur ne contient " + repere)


def assets_dans_jars(mods, dossier):
    """Modèles et textures proposés au propriétaire pour plusieurs mods (<dossier>/<modid>/…), mis dans la copie d'essai du jar de
    chacun de ces mods, comme textures_dans_jar."""
    reste = {d.name: {"assets/" + f.relative_to(dossier).as_posix(): f for f in sorted(d.rglob("*")) if f.is_file()}
             for d in sorted(dossier.iterdir()) if d.is_dir()}
    if not reste:
        raise SystemExit("[jeu] aucun modèle dans %s" % dossier)
    for jar in sorted(mods.glob("*.jar")):
        with zipfile.ZipFile(jar) as z:
            anciens = set(z.namelist())
            ici = [m for m in reste if "assets/%s/lang/fr_fr.json" % m in anciens]
            if not ici:
                continue
            neufs = {n: f for m in ici for n, f in reste.pop(m).items()}
            copie = jar.with_suffix(".essai")
            with zipfile.ZipFile(copie, "w", zipfile.ZIP_DEFLATED) as n:
                for e in z.infolist():
                    if e.filename not in neufs:
                        n.writestr(e, z.read(e))
                for nom, f in neufs.items():
                    n.write(f, nom)
        os.replace(copie, jar)
        dire("modèles d'essai dans %s : %d fichiers, dont %d remplacés" % (jar.name, len(neufs), len(anciens & set(neufs))))
    if reste:
        raise SystemExit("[jeu] aucun jar joueur pour : " + ", ".join(sorted(reste)))


def dossier_de_jeu(jeu, script, serveur, vue=None, mdp=None, retour=False):
    """Dossier du client : exactement ce que donne le launcher (mods joueurs, gunpacks), plus HeraliZ Capture et le script."""
    mods = jeu / "mods"
    shutil.rmtree(mods, ignore_errors=True)
    mods.mkdir(parents=True)
    livres = sorted((RACINE / "livraison" / "mods client").glob("*.jar"))
    if not livres:
        raise SystemExit("[jeu] livraison/mods client vide : python outils/construire.py d'abord")
    for j in livres:
        shutil.copy2(j, mods / j.name)
    capture = sorted((RACINE / "modules" / "capture" / "build" / "libs").glob("heraliz_capture-*-client.jar"))
    if not capture:
        raise SystemExit("[jeu] HeraliZ Capture pas fabriqué : python outils/construire.py capture")
    shutil.copy2(capture[-1], mods / capture[-1].name)
    shutil.rmtree(jeu / "tacz", ignore_errors=True)
    shutil.copytree(RACINE / "serveur" / "tacz", jeu / "tacz",
                    ignore=lambda d, noms: ["data"] if Path(d).parent == RACINE / "serveur" / "tacz" and "data" in noms else [])
    lots = script.get("options", {}).get("textures")
    if lots:            # décor : lots de maquettes/visuel_24dec, sinon de l'étude du 23 (maquettes/visuel_23dec)
        ou = [RACINE / "maquettes" / "visuel_24dec", RACINE / "maquettes" / "visuel_23dec" / "textures_proposees"]
        textures_dans_jar(mods, "resourcepacks/heraliz_terrain/pack.mcmeta", "resourcepacks/heraliz_terrain/assets/",
                          [next((b / Path(lot).name / "assets" for b in ou if (b / Path(lot).name / "assets").is_dir()),
                                ou[-1] / Path(lot).name / "assets") for lot in lots])
    bases = script.get("options", {}).get("textures_bases")
    if bases:           # pièces et objets de base : un dossier « assets » du dépôt
        textures_dans_jar(mods, "assets/crac/lang/fr_fr.json", "assets/", [RACINE / bases])
    modeles = script.get("options", {}).get("modeles") or []       # modèles de plusieurs mods : un dossier « assets » du dépôt (ou une
    for dossier in [modeles] if isinstance(modeles, str) else modeles:      # liste), un sous-dossier par mod
        assets_dans_jars(mods, RACINE / dossier)
    shutil.rmtree(jeu / "resourcepacks", ignore_errors=True)
    for dossier in script.get("options", {}).get("packs", []):     # paquets d'images posés à côté du jeu : l'étape « packs » les met et les retire en cours de partie
        shutil.copytree(RACINE / dossier, jeu / "resourcepacks" / Path(dossier).name)
    for nom, texte in script.get("options", {}).get("configs", {}).items():      # réglages du joueur : {"mod-client.toml": "texte"}
        (jeu / "config").mkdir(exist_ok=True)
        (jeu / "config" / Path(nom).name).write_text(texte, encoding="utf-8")
    options = dict(OPTIONS, **({"renderDistance": str(vue)} if vue else {}))
    (jeu / "options.txt").write_text("".join("%s:%s\n" % kv for kv in options.items()), encoding="utf-8")
    (jeu / "capture").mkdir(exist_ok=True)
    etapes = ((RETOUR if retour else PREAMBULE) if script.get("options", {}).get("connexion", True) else []) + script["etapes"]
    if not (isinstance(etapes[-1], dict) and etapes[-1].get("fin")):
        etapes = etapes + [{"fin": True}]      # sans elle le jeu reste ouvert et la partie attend son délai d'une heure (24/12)
    texte = json.dumps(dict(script, etapes=etapes), ensure_ascii=False).replace("@mdp", mdp or secrets.token_urlsafe(18))
    (jeu / "capture" / "script.json").write_text(texte, encoding="utf-8")
    (jeu / "capture" / "journal.txt").unlink(missing_ok=True)
    shutil.rmtree(jeu / "screenshots", ignore_errors=True)
    dire("dossier de jeu : %d mods joueurs + capture, serveur %s" % (len(livres), serveur))


def preparer_serveur(d, carte, options):
    import banc_charge
    import demarrage_essai
    monde = demarrage_essai.preparer(d, demarrage_essai.GRAINE)
    plat = options.get("monde") == "plat"
    # la vraie carte : mêmes réglages de monde que le Ptero (pas le monde plat du démarrage d'essai)
    # paisible au départ, sinon un zombie met le faux joueur à terre pendant son inscription (essais du 23/12 : 3 mesures sur 9
    # faites couché, sans pouvoir tirer ; puis une base jamais construite, joueur mort en 10 s sur la carte). Un script qui veut
    # des zombies le dit dans ses options : {"difficulte": "easy"}. La commande « difficulty easy » en cours de partie ne suffit
    # pas (24/12) : Mohist garde « aucun monstre » décidé au démarrage et jette chaque monstre qui arrive, sans rien dire
    # (/summon répond quand même « Summoned »)
    banc_charge.proprietes(d / "server.properties", dict({"white-list": "false", "max-players": "20"},
                                                         **({"generate-structures": "false"} if plat
                                                            else {"level-type": "minecraft\\:normal"}),
                                                         difficulty=options.get("difficulte", "peaceful")))
    comptes = []
    if options.get("banc"):
        jars = sorted((RACINE / "livraison" / "banc").glob("heraliz_banc-*.jar"))
        if not jars:
            raise SystemExit("[jeu] module banc pas fabriqué : python outils/construire.py banc")
        shutil.copy2(jars[-1], d / "mods" / jars[-1].name)
        comptes += ["hzbot%03d" % i for i in range(1, 61)]
    if options.get("carte_locale"):      # petit monde d'essai du dépôt (monde plat autour) : outils/capture/parcelles/<nom>.zip
        carte = RACINE / options["carte_locale"]
    if carte and (not plat or options.get("carte_locale")):
        banc_charge.poser_carte(d, monde, carte)
    # les bots entrent sans mot de passe dans l'AuthMe de CE serveur d'essai seulement ; le client, lui, s'inscrit (PREAMBULE)
    if comptes:
        banc_charge.remplacer(d / "plugins" / "AuthMe" / "config.yml",
                              [(r"^([ \t]*)UnrestrictedName:[ \t]*\[\][ \t]*$",
                                r"\1UnrestrictedName:" + "".join("\\n\\1- '%s'" % c for c in comptes))])
    for nom, cles in options.get("reglages", {}).items():
        # réglages du monde : déjà recopiés dans <monde>/serverconfig par demarrage_essai.preparer
        fichiers = [f for f in (d / "defaultconfigs" / nom, d / monde / "serverconfig" / nom, d / "config" / nom) if f.exists()]
        if not fichiers:
            raise SystemExit("[jeu] réglage introuvable : %s" % nom)
        for f in fichiers:
            banc_charge.remplacer(f, [(r"^(\s*%s\s*=\s*)\S.*$" % re.escape(c), r"\g<1>" + v) for c, v in cles.items()])
        dire("réglages de l'essai : %s %s" % (nom, cles))
    for nom, contenu in options.get("fichiers", {}).items():
        f = (d / nom).resolve()
        if d.resolve() not in f.parents:
            raise SystemExit("[jeu] fichier hors du serveur : %s" % nom)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(contenu if isinstance(contenu, str) else json.dumps(contenu, ensure_ascii=False, indent=1), encoding="utf-8")
        dire("fichier de l'essai : %s" % nom)
    # accès réservé au launcher officiel (jeton, Gardien, jeu identique) : levé ici seulement, ce client d'essai a un mod en plus
    # (HeraliZ Capture) et n'est pas lancé par le launcher. Les contrôles de jeu (combat, déplacements, joueurs cachés) restent.
    banc_charge.remplacer(d / "config" / "spartan-common.toml",
                          [(r"^(\s*%s\s*=\s*)\S+" % cle, r"\g<1>" + v) for cle, v in (
                              ("strictOfficial", "false"), ("required", "false"), ("expulser", "false"),
                              ("refuseCustomResourcePacks", "false"), ("ancienLauncher", '"alerte"'), ("preuveExigee", '"alerte"'))])
    # contrôle des VPN : interroge un site extérieur pour chaque adresse, inutile pour 127.0.0.1
    for j in (d / "plugins").glob("KauriVPN*.jar"):
        j.unlink()
    return monde, demarrage_essai.PORT


class Relais(threading.Thread):
    """Ping simulé : relais local entre le client et le serveur ; chaque sens est retardé de la moitié du ping, plus un
    retard irrégulier (« gigue »), sans jamais changer l'ordre. Réglé en marche par l'étape « reseau » du script."""

    def __init__(self, port, vers):
        super().__init__(daemon=True)
        self.port, self.vers = port, vers
        self.ping = self.gigue = 0
        self.pret = threading.Event()

    def run(self):
        asyncio.run(self.servir())

    async def servir(self):
        srv = await asyncio.start_server(self.relier, "127.0.0.1", self.port)
        self.pret.set()
        async with srv:
            await srv.serve_forever()

    async def relier(self, lire_c, ecrire_c):
        lire_s, ecrire_s = await asyncio.open_connection("127.0.0.1", self.vers)
        for e in (ecrire_c, ecrire_s):
            e.get_extra_info("socket").setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        await asyncio.gather(self.sens(lire_c, ecrire_s), self.sens(lire_s, ecrire_c), return_exceptions=True)

    async def sens(self, lire, ecrire):
        file = asyncio.Queue()

        async def vider():
            while True:
                quand, d = await file.get()
                reste = quand - time.monotonic()
                if reste > 0:
                    await asyncio.sleep(reste)
                if d is None:
                    ecrire.close()
                    return
                ecrire.write(d)
                await ecrire.drain()

        envoi = asyncio.create_task(vider())
        dernier = 0.0
        while True:
            try:
                d = await lire.read(65536)
            except OSError:
                d = b""
            dernier = max(dernier, time.monotonic() + self.ping / 2000 + random.random() * self.gigue / 1000)
            file.put_nowait((dernier, d or None))
            if not d:
                break
        await envoi


class Suivi(threading.Thread):
    """Lit au fur et à mesure le journal de la capture : « console> commande » est tapée dans la console du serveur."""

    def __init__(self, fichier, serveur, relais=None, passe=""):
        super().__init__(daemon=True)
        self.fichier, self.serveur, self.relais, self.nom = fichier, serveur, relais, "client " + passe + (" " if passe else "")
        self.fini = threading.Event()
        self.dehors = ""
        self.arret = False
        self.lignes = []

    def run(self):
        pos = 0
        while not self.arret:
            try:
                with open(self.fichier, "rb") as f:
                    f.seek(pos)
                    brut = f.read()
            except OSError:
                brut = b""
            fin = brut.rfind(b"\n") + 1
            pos += fin
            for l in brut[:fin].decode("utf-8", "replace").splitlines():
                self.lignes.append(l)
                dire(self.nom + "|", l[:3000] if "BILAN" in l else l[:400])
                if l == "console> !tuer":
                    self.serveur.tuer_et_relancer(Path(self.fichier).with_name("serveur_pret.txt"))
                elif l.startswith("console> !preuve"):
                    self.serveur.preuve(l[16:].strip() or "en cours")
                elif l.startswith("console> "):
                    self.serveur.commande(l[9:].replace("@j", PSEUDO))
                elif l.startswith("reseau> ") and self.relais:
                    self.relais.ping, self.relais.gigue = (int(x) for x in l.split()[1:3])
                elif l == "fin du script":
                    self.fini.set()
                elif l.startswith("deconnecte> "):
                    self.dehors = l[12:]
                    self.fini.set()
            time.sleep(0.1)


def fermer_client(client):
    if client and client.poll() is None:
        try:
            client.wait(40)   # le script finit par « fin » : le jeu se ferme tout seul
        except subprocess.TimeoutExpired:
            client.terminate()
            try:
                client.wait(20)
            except subprocess.TimeoutExpired:
                client.kill()


def comparer(avant, apres):
    """« avant_apres » : durée des images aux mêmes endroits, sans puis avec les images proposées, sur la même machine."""
    motif = re.compile(r"mesure (.+?) : [\d.]+ images/s, moyenne ([\d.]+) ms, .*1 sur 100 au-dessus de ([\d.]+) ms")

    def lire(lignes):
        return {m[1]: (float(m[2]), float(m[3])) for m in map(motif.search, lignes) if m}
    x, y = lire(avant), lire(apres)
    if not x or not y:
        return
    sortie = ["| endroit | avant (ms par image) | après | écart | images lentes avant | après |", "|---|---|---|---|---|---|"]
    sortie += ["| %s | %.1f | %.1f | %+.0f %% | %.0f | %.0f |" % (n, x[n][0], y[n][0], 100 * (y[n][0] / x[n][0] - 1), x[n][1], y[n][1]) for n in x if n in y]
    print("\n".join(["===== avant / après, même machine"] + sortie), flush=True)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        with open(s, "a", encoding="utf-8") as f:
            f.write("### Fluidité avant / après, même machine\n\n" + "\n".join(sortie) + "\n")


def memoire_video(jeu):
    """Grande image des blocs du vrai jeu (journal du joueur) : taille, petites versions, mémoire ; et ce que le noyau dit de ses versions légères."""
    f = jeu / "logs" / "latest.log"
    lignes = f.read_text(encoding="utf-8", errors="replace").splitlines() if f.exists() else []
    a = [m for m in (re.search(r"Created: (\d+)x(\d+)x(\d+) minecraft:textures/atlas/blocks\.png-atlas", l) for l in lignes) if m]
    if a:
        l, h, n = map(int, a[-1].groups())
        dire("grande image des blocs : %d x %d, %d petites versions, %.0f Mo de mémoire vidéo" % (l, h, n, sum((l >> k) * (h >> k) * 4 for k in range(n + 1)) / 2 ** 20))
    for l in lignes:
        if "Versions légères" in l or "Meubles à fouiller" in l:
            dire(re.sub(r"^\[[^\]]*\] ", "", l))


def alterner(lignes):
    """Mesures « endroit__réglage_n » : plusieurs réglages alternés au même endroit, dans la même partie. Un tableau : durée d'une image (médiane des
    passages) par réglage, et son écart avec « sans », ou avec « tout » ; puis, si la carte graphique les compte, les pixels calculés et les triangles."""
    motif = re.compile(r"mesure (\w+?)__(\w+?)_\d+ : [\d.]+ images/s, moyenne ([\d.]+) ms, .*1 sur 100 au-dessus de ([\d.]+) ms(?:.*; (\d+) triangles, ([\d.]+) ecrans)?")
    t, pixels, refaits = {}, {}, {}
    for ligne in lignes:
        m = motif.search(ligne)
        if m:
            q = re.search(r"([\d.]+) morceaux refaits par seconde", ligne)
            if q:
                refaits.setdefault(m[1], {}).setdefault(m[2], []).append(float(q[1]))
            t.setdefault(m[1], {}).setdefault(m[2], []).append((float(m[3]), float(m[4])))
            if m[6]:
                pixels.setdefault(m[1], {})[m[2]] = (float(m[6]), int(m[5]))
    if not t:
        return
    milieu = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else sum(sorted(v)[len(v) // 2 - 1:len(v) // 2 + 1]) / 2  # noqa: E731
    tous = {m for e in t.values() for m in e}
    ref = next((m for m in ("sans", "tout", "vue6") if m in tous), None) or sorted(tous)[-1]
    modes = [m for m in ("tout", "legers", "entiers", "blocs") if m in tous and m != ref]
    modes += sorted(tous - set(modes) - {ref}) + [ref]
    sortie = ["| endroit (ms par image, médiane des passages) | " + " | ".join(modes) + " | images lentes : " + " / ".join(modes) + " |", "|---" * (len(modes) + 2) + "|"]
    for nom, e in t.items():
        base = milieu([x for x, _ in e[ref]]) if ref in e else None
        cases = ["%.1f%s (%s)" % (milieu([x for x, _ in e[m]]), " %+.1f %%" % (100 * (milieu([x for x, _ in e[m]]) / base - 1)) if base and m != ref else "",
                                  " ".join("%.1f" % x for x, _ in e[m])) if m in e else "" for m in modes]
        sortie.append("| %s | %s | %s |" % (nom, " | ".join(cases), " / ".join("%.0f" % milieu([y for _, y in e[m]]) if m in e else "-" for m in modes)))
    if pixels:
        sortie += ["", "| endroit (pixels calculés, en écrans ; triangles) | " + " | ".join(modes) + " |", "|---" * (len(modes) + 1) + "|"]
        sortie += ["| %s | %s |" % (nom, " | ".join("%.2f ; %d" % e[m] if m in e else "" for m in modes)) for nom, e in pixels.items()]
    if any(v > 0 for e in refaits.values() for l in e.values() for v in l):
        sortie += ["", "| endroit (morceaux de carte refaits par seconde) | " + " | ".join(modes) + " |", "|---" * (len(modes) + 1) + "|"]
        sortie += ["| %s | %s |" % (nom, " | ".join(" ".join("%.1f" % v for v in e[m]) if m in e else "" for m in modes)) for nom, e in refaits.items()]
    print("\n".join(["===== même endroit, même partie (écart avec « %s »)" % ref] + sortie), flush=True)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        with open(s, "a", encoding="utf-8") as f:
            f.write("### Même endroit, même partie (écart avec « %s »)\n\n" % ref + "\n".join(sortie) + "\n")


def jouer_lot(serveur, fichier):
    """Lot de commandes de la carte (option « lot »), une par une, chacune après la réponse de la précédente ; les refus sont dits. Le contrôle complet du
    lot est fait ailleurs (outils/ile/jouer_lot.py, à chaque fabrication de l'île)."""
    refus = re.compile(r"Unknown or incomplete command|Incorrect argument|<--\[HERE\]|Impossible|introuvable|n'existe pas", re.I)
    cmds = [l.strip().lstrip("/") for l in fichier.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
    debut, faux = time.time(), []
    for c in cmds:
        i = serveur.nb()
        serveur.commande(c)
        serveur.attendre(r"INFO|WARN|ERROR", i, 6)
        time.sleep(0.05)
        faux += ["%s -> %s" % (c, l[:200]) for l in serveur.depuis(i) if refus.search(l)][:1]
    dire("lot %s : %d commandes jouées en %d s, %d refusée(s)%s" % (fichier.stem, len(cmds), time.time() - debut, len(faux), "".join("\n    " + f for f in faux)))


def jouer(a):
    import banc_charge
    import client_essai
    import demarrage_essai
    d, lanceur = Path(a.serveur).resolve(), Path(a.lanceur).resolve()
    rapport = Path(a.rapport).resolve() if a.rapport else d.parent / "jeu_rapport"
    rapport.mkdir(parents=True, exist_ok=True)
    jeu = d.parent / "jeu_client"
    d.mkdir(parents=True, exist_ok=True)
    jar = sorted(d.glob("mohist-*.jar"))
    if not jar:
        raise SystemExit("[jeu] jar de Mohist absent de %s" % d)
    script = lire_script(a.script)
    options = script.get("options", {})
    taille = options.get("taille") or a.taille
    if options.get("largeur"):
        (rapport / "largeur.txt").write_text(str(int(options["largeur"])), encoding="utf-8")   # images de l'étape « montrer »
    carte = Path(a.carte) if a.carte else None
    monde, port = preparer_serveur(d, carte.with_name("carte_avant.zip") if options.get("carte_avant") else carte, options)
    relais = None
    if options.get("reseau"):
        relais = Relais(port + 1, port)
        relais.start()
        relais.pret.wait(10)
    adresse = "127.0.0.1:%d" % (relais.port if relais else port)
    passes, mdp, passe = [("", script)], secrets.token_urlsafe(18), ""
    if options.get("avant_apres"):      # le même script deux fois sur la même machine : sans les images proposées, puis avec
        sans = dict(script, options={k: v for k, v in options.items() if k not in ("textures", "textures_bases", "modeles", "avant_apres")})
        passes = [("avant", sans), ("apres", sans if options["avant_apres"] == "temoin" else script)]
        if options["avant_apres"] == "inverse":
            passes.reverse()
    if options.get("carte_avant"):      # deux cartes sur la même machine : « etapes_avant » sur l'ancienne, puis « etapes » sur la nouvelle
        passes = [("avant", dict(script, etapes=script["etapes_avant"])), ("apres", script)]
    dossier_de_jeu(jeu, passes[0][1], adresse, options.get("vue"), mdp)

    env = banc_charge.environnement("java")
    env["JDK_JAVA_OPTIONS"] = "-Xmx%dM -Dheraliz.essai.sansAuthme=true -Dfile.encoding=UTF-8" % a.memoire_serveur
    relance = banc_charge.installation_prevue(d, jar[-1])
    class ServeurJeu(demarrage_essai.ServeurEssai):
        """Aussi dans le journal de la tâche : tout ce qui touche le joueur d'essai (tirs refusés, poses jugées, alertes)."""
        IMPORTANT = re.compile(demarrage_essai.ServeurEssai.IMPORTANT.pattern + "|" + PSEUDO + r"|\[armes\]|\[Spartan\]|\[CRac\]|\[tournoi\]|\[clashwar\]|\[matchs\]|\[zombies\] [A-ZÉ]{4}")

        en_relance = False
        preuves = []
        preuve_impossible = False                  # l'outil n'a pas pu lire : rien ne sera prouvé, la partie s'arrête là

        def preuve(self, nom):
            """Option « preuve » : les fichiers du monde, tels qu'ils sont sur le disque à cet instant, comparés à la carte livrée."""
            if not options.get("preuve"):
                return
            import preuve_carte
            for essai in range(3):                 # serveur en marche : un fichier peut être en pleine écriture, on relit
                try:
                    a, b, c, detail = preuve_carte.comparer(d / monde, carte, dire=dire)
                    break
                except Exception as e:             # noqa: BLE001
                    a, b, c, detail = -1, 0, 0, ["relecture impossible : %r" % e]
                    dire("[preuve] %s : %s" % (nom, detail[0]))
                    time.sleep(3)
            self.preuves.append((nom, a, b, c))
            if a < 0:
                ServeurJeu.preuve_impossible = True
            dire("[preuve] %s : %s · %d case(s) du navire différente(s), %d ailleurs, %d tronçon(s) absent(s)" % (nom, "RÉUSSI" if a == 0 else "RATÉ", a, b, c))

        def vivant(self):
            return self.en_relance or super().vivant()

        def tuer_et_relancer(self, temoin):
            """Arrêt brutal (étape « reconnecter » avec « tuer ») : rien n'est enregistré de plus, comme une panne du Ptero ; puis le serveur repart."""
            self.en_relance = True
            tout = [self.proc.pid]
            for pid in tout:                    # Mohist a pu se relancer lui-même après son installation : ses enfants aussi
                for f in Path("/proc/%d/task" % pid).glob("*/children"):
                    tout += [int(x) for x in f.read_text().split()]
            dire("serveur tué net (%d programme(s))" % len(tout))
            for pid in tout:
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            self.proc.wait(60)
            while not self.fini:
                time.sleep(0.1)
            self.preuve("coupure brutale")
            (self.dossier / monde / "session.lock").unlink(missing_ok=True)
            self.fini, n = False, self.nb()
            self.demarrer()
            if not self.attendre(demarrage_essai.DONE, n, a.attente * 60):
                dire("ÉCHEC : le serveur n'a pas redémarré après l'arrêt brutal")
            else:
                for c in a.avant.split(";"):
                    if c.strip():
                        self.commande(c.strip())
                time.sleep(10)   # « Done » s'écrit une à deux secondes avant que Forge n'accepte les joueurs
                temoin.write_text("prêt", encoding="utf-8")
            self.en_relance = False

    def lancer(journal):
        s = ServeurJeu(["java"] + (banc_charge.PARENT_LEGER if relance else []) + ["-jar", jar[-1].name, "nogui"], d, rapport / journal, env)
        s.demarrer()
        return s

    def pret(s):
        if not s.attendre(demarrage_essai.DONE, 0, a.attente * 60):
            dire("ÉCHEC : le serveur n'a pas fini de démarrer")
            return False
        dire("serveur prêt en %d s" % (time.time() - s.debut))
        for c in a.avant.split(";"):
            if c.strip():
                s.commande(c.strip())
        if options.get("lot"):
            jouer_lot(s, RACINE / "serveur" / "commandes" / (Path(options["lot"]).stem + ".txt"))
        return True

    if options.get("preuve"):                       # l'outil d'abord, sur la carte intacte : s'il ne marche pas, on le sait en une minute, pas après toute la partie
        try:
            import preuve_carte
            a_, b_, c_, _ = preuve_carte.comparer(d / monde, carte, dire=dire)
        except Exception as e:                      # noqa: BLE001 (numpy absent, carte illisible...)
            dire("ÉCHEC : l'outil de preuve ne marche pas ici (%r) : partie pas lancée" % e)
            return 1
        if a_ or b_ or c_:
            dire("ÉCHEC : la carte n'est déjà plus celle livrée avant le premier démarrage (%d case(s) au navire, %d ailleurs, %d tronçon(s) absent(s)) : partie pas lancée" % (a_, b_, c_))
            return 1
        dire("[preuve] outil essayé sur la carte intacte : RÉUSSI")
    serveur = lancer("serveur.log")
    client = suivi = None
    code, lignes = 1, []
    try:
        if not pret(serveur):
            return 1
        os.environ["HERALIZ_LANCEUR"] = str(lanceur)
        import chemins
        chemins.LANCEUR = lanceur
        ce = dict(os.environ, LIBGL_ALWAYS_SOFTWARE="1", GALLIUM_DRIVER="llvmpipe", ALSOFT_DRIVERS="null", vblank_mode="0")
        for n, (passe, sc) in enumerate(passes):
            if n:                           # passe suivante : le jeu se ferme, ses photos sont rangées, puis il repart
                fermer_client(client)
                time.sleep(2)
                suivi.arret = True
                ranger(jeu, rapport, passes[n - 1][0])
                lignes += suivi.lignes
                if options.get("carte_avant"):
                    serveur.arreter(120)
                    banc_charge.poser_carte(d, monde, carte)
                    serveur = lancer("serveur_apres.log")
                    if not pret(serveur):
                        return 1
                dossier_de_jeu(jeu, sc, adresse, options.get("vue"), mdp, retour=True)
            code = 1
            cmd = client_essai.commande(jeu, VERSION, PSEUDO, "%dM" % a.memoire_client, taille, adresse)
            suivi = Suivi(jeu / "capture" / "journal.txt", serveur, relais, passe)
            suivi.start()
            debut = time.time()
            depuis = serveur.nb()
            entre = False
            for lancement in range(3):
                with open(rapport / "client.log", "wb") as log:
                    client = subprocess.Popen(cmd, cwd=jeu, stdout=log, stderr=subprocess.STDOUT, env=ce)
                dire("client lancé (%s)%s" % (taille, " : passe « %s »" % passe if passe else ""))
                limite, plante = time.time() + a.attente_client * 60, False
                while time.time() < limite and not entre and not plante:
                    entre = serveur.attendre(re.escape(PSEUDO) + r".*(logged in with entity|joined the game|a rejoint)", depuis, 10)
                    plante = not entre and (client.poll() is not None or re.search(
                        PLANTAGE_FORGE, (rapport / "client.log").read_text(encoding="utf-8", errors="replace")[:60000]) is not None)
                if not plante:
                    break
                # bug rare de Forge (24/12, 1 lancement sur une soixantaine) : sa fenêtre de chargement plante au départ, puis le jeu ; un
                # joueur relance, l'essai aussi
                dire("la fenêtre de chargement de Forge a planté (bug connu, rare) : on relance le jeu")
                client.kill()
                client.wait(20)
            if entre:
                dire("%s est entré sur le serveur %d s après le lancement du client" % (PSEUDO, time.time() - debut))
            else:
                dire("ÉCHEC : le client n'est jamais entré (client encore ouvert : %s)" % (client.poll() is None))
                return 1
            limite = time.time() + a.duree * 60
            while time.time() < limite and client.poll() is None and not suivi.fini.is_set() and serveur.vivant() and not serveur.preuve_impossible:
                time.sleep(1)
            if serveur.preuve_impossible:
                dire("ÉCHEC : la preuve ne peut pas être faite (voir plus haut) : partie arrêtée")
            elif suivi.dehors:
                dire("ÉCHEC : joueur mis dehors par le serveur : %s" % suivi.dehors)
            elif suivi.fini.is_set():
                dire("script fini en %d s" % (time.time() - debut))
                code = 0
            else:
                dire("ÉCHEC : script pas fini (client ouvert : %s, serveur vivant : %s)" % (client.poll() is None, serveur.vivant()))
            if code:
                break
        rates = [] if code else ratees(lignes + suivi.lignes) + bilan(options.get("bilan"), serveur.depuis(0))
        if options.get("controles"):                    # aussi quand la partie s'arrête en route : on voit jusqu'où elle est allée
            rates += controles(options["controles"], lignes + suivi.lignes, serveur.depuis(0), rapport)
        if options.get("preuve") and not code:
            serveur.arreter(120)                   # arrêt normal, navire encore à l'ancre
            serveur.preuve("arrêt normal")
            rates += ["preuve %s : %d case(s) du navire sur le disque" % (n, x) for n, x, _, _ in serveur.preuves if x]
        if rates:
            dire("ÉCHEC : %d étape(s) ratée(s)\n  " % len(rates) + "\n  ".join(rates))
            code = 2
        return code
    finally:
        fermer_client(client)
        if suivi:
            time.sleep(1)
            suivi.arret = True
        if serveur.vivant():
            serveur.arreter(120)
        if (d / "diag" / "essai_zombies").is_dir():        # /bots zombies jouer : trajets de chaque zombie, un fichier par lieu
            shutil.copytree(d / "diag" / "essai_zombies", rapport / "essai_zombies", dirs_exist_ok=True)
        for f in sorted((d / "diag").glob("profil-*.txt")):         # /diag profil : où passe le temps du serveur (celui du joueur s'appelle pareil)
            shutil.copy2(f, rapport / ("serveur_" + f.name))
        ranger(jeu, rapport, passe)
        memoire_video(jeu)
        if suivi:
            resumer(suivi.lignes)
            gestes(suivi.lignes)
            conduite(suivi.lignes)
            alterner(suivi.lignes)
            comparer(*((suivi.lignes, lignes) if passe == "avant" else (lignes, suivi.lignes)))
        if code == 1:
            for nom, n in (("client.log", 120), ("serveur.log", 60)):
                f = rapport / nom
                if f.exists():
                    utiles = [l[:300] for l in f.read_text(encoding="utf-8", errors="replace").splitlines()
                              if re.search(r"refusé|Disconnect|lost connection|[Kk]icked|crash|FATAL|Exception in", l)]
                    print("===== lignes utiles de %s (%d)" % (nom, len(utiles)))
                    print("\n".join(utiles[:40]))
                    print("===== fin de %s" % nom)
                    print("\n".join(f.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]))


def resumer(lignes):
    """Essais de tir du script : un tableau dans le journal et dans le résumé de la tâche GitHub."""
    t = []
    for l in lignes:
        m = re.match(r"tirs (.+?) : TOTAL (\d+)/(\d+) ; (.*)$", l)
        if m:
            t.append((m[1], int(m[2]), int(m[3]), m[4].strip()))
    if not t:
        return
    sortie = ["| essai | touchées / tirées | par décalage de visée (blocs, + = devant) |", "|---|---|---|"]
    sortie += ["| %s | %d / %d (%d %%) | %s |" % (n, x, y, round(100 * x / max(1, y)), d) for n, x, y, d in t]
    print("\n".join(["===== tirs sur une cible"] + sortie), flush=True)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        with open(s, "a", encoding="utf-8") as f:
            f.write("### Tirs sur une cible\n\n" + "\n".join(sortie) + "\n")


GESTE = re.compile(r"(plein|monter|descendre) (\S+) : (RÉUSSI|RATÉ) : (.*)$")


def gestes(lignes):
    """Étapes « plein », « monter » et « descendre » (ABord.java) : ce que le joueur a fait avec son véhicule."""
    g = [m.groups() for m in (GESTE.match(l) for l in lignes) if m]
    if not g:
        return
    sortie = ["| geste | véhicule | résultat | détail |", "|---|---|---|---|"] + ["| %s | %s | %s | %s |" % q for q in g]
    print("\n".join(["===== à bord"] + sortie), flush=True)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        with open(s, "a", encoding="utf-8") as f:
            f.write("### À bord\n\n" + "\n".join(sortie) + "\n")


def ratees(lignes):
    """Ce qui a raté avec un véhicule (« plein », « monter », « descendre », « conduire ») : la partie est alors comptée en échec."""
    r = []
    for l in lignes:
        g, c = GESTE.match(l), re.match(r"conduite (\S+) BILAN (\{.*\})\s*$", l)
        if g and g[3] == "RATÉ":
            r.append(l[:300])
        elif c and json.loads(c[2])["resultat"].startswith("RATÉ"):
            r.append("conduite %s : %s" % (c[1], json.loads(c[2])["resultat"][:300]))
    return r


def controles(liste, joueur, serveur, rapport):
    """Option « controles » : une ligne RÉUSSI ou RATÉ par point à prouver ; rend les ratés."""
    rates, sortie = [], []
    for c in liste:
        l = joueur if c.get("dans") == "joueur" else serveur
        debut = next((i + 1 for i, x in enumerate(l) if re.search(c["apres"], x)), None) if c.get("apres") else 0
        a, b = c.get("fois", [1, None])
        if debut is None:
            ok, vu = False, "repère « %s » jamais atteint" % c["apres"]
        else:
            fin = next((i for i in range(debut, len(l)) if re.search(c["avant"], l[i])), len(l)) if c.get("avant") else len(l)
            trouve = [x for x in l[debut:fin] if re.search(c["motif"], x)]
            ok = len(trouve) >= a and (b is None or len(trouve) <= b)
            vu = "%d fois" % len(trouve) + (" : " + trouve[0].strip()[:220] if trouve else "")
        sortie.append("%s : %s · %s" % ("RÉUSSI" if ok else "RATÉ", c["nom"], vu))
        dire("[controle] " + sortie[-1])
        if not ok:
            rates.append(sortie[-1])
    Path(rapport, "controles.txt").write_text("\n".join(sortie) + "\n", encoding="utf-8")
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        with open(s, "a", encoding="utf-8") as f:
            f.write("### Contrôles\n\n" + "\n".join("- " + x for x in sortie) + "\n")
    return rates


def bilan(essai, lignes):
    """Option « bilan » : ce que les bots du banc ont raté, d'après le journal du serveur ; tableau dans le résumé de la tâche GitHub."""
    if not essai:
        return []
    vus = [(m[1], m[2]) for m in (re.search(r"\[%s\] (RÉUSSI|A_REVOIR|RATÉ|BILAN) ?:? ?(.*)$" % re.escape(essai), l) for l in lignes) if m]
    print("\n".join(["===== %s" % essai] + ["%s : %s" % v for v in vus]), flush=True)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s and vus:
        with open(s, "a", encoding="utf-8") as f:
            f.write("### %s\n\n| résultat | essai |\n|---|---|\n" % essai + "\n".join("| %s | %s |" % (r, t.replace("|", "/")[:400]) for r, t in vus) + "\n")
    r = ["%s : %s" % (essai, t[:400]) for etat, t in vus if etat == "RATÉ"]
    return r if any(etat == "BILAN" for etat, _ in vus) else r + ["%s : aucun bilan, l'essai ne s'est pas terminé" % essai]


def conduite(lignes):
    """Étape « conduire » : un tronçon de route par ligne, dans le journal et dans le résumé de la tâche GitHub."""
    b = [json.loads(m[1]) for m in (re.match(r"conduite \S+ BILAN (\{.*\})\s*$", l) for l in lignes) if m]
    if not b:
        return
    sortie = ["| tronçon | résultat | parcouru | vitesse moyenne (max) | plus long arrêt | écart à la ligne, moyen (max) | roues au-dessus de la route : moyenne (de ... à ...) "
              "| plus grosse secousse | plus grosse bascule | à l'image : tremblement moyen (max), images à reculons, saut de caméra | marche arrière |", "|" + "---|" * 11]
    for q in b:
        sortie.append("| %s | %s | %d blocs en %d s (%d %% de la ligne)%s | %d km/h (%d) | %.1f s | %.1f bloc (%.1f) | %+.2f bloc (%+.2f à %+.2f) | %.2f bloc | %.1f° | %s | %s |" % (
            q["titre"], q["resultat"], q["blocs"], q["secondes"], q["ligne"], ", réservoir de %.1f à %.1f %%" % (q["essence"], q["essence_fin"]) if "essence" in q else "", q["moyenne"], q["max"], q["arret"], q["ecart"], q["ecart_max"], q["roues"],
            q["roues_min"], q["roues_max"], q["saut_max"], q["bascule"], "%.3f (%.3f), %d, %.2f bloc ; %d images/s" % (
                q["tremblement"], q["tremblement_max"], q["images_en_arriere"], q["camera"], q["images"]) if "tremblement" in q else "",
            "%.1f blocs" % q["recul"] if "recul" in q else ""))
    print("\n".join(["===== conduite"] + sortie), flush=True)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        with open(s, "a", encoding="utf-8") as f:
            f.write("### Conduite\n\n" + "\n".join(sortie) + "\n")


def montrer(rapport, largeur):
    """Captures en petit (JPEG) dans le journal : « IMG <nom> <partie>/<parties> <base64> » (texte seulement, 8 000 par ligne)."""
    from io import BytesIO

    from PIL import Image
    voulue = rapport / "largeur.txt"
    if voulue.exists():
        largeur = int(voulue.read_text(encoding="utf-8"))
    for p in sorted((rapport / "captures").glob("*.jpg")):
        im = Image.open(p)
        if im.width > largeur:
            im = im.resize((largeur, round(im.height * largeur / im.width)), Image.LANCZOS)
        b = BytesIO()
        im.save(b, "JPEG", quality=62 if largeur <= 960 else 78, optimize=True)
        x = base64.b64encode(b.getvalue()).decode()
        parts = [x[i:i + 8000] for i in range(0, len(x), 8000)]
        for i, m in enumerate(parts):
            print("IMG %s %d/%d %s" % (p.stem, i + 1, len(parts), m))
    for p in sorted(rapport.glob("profil-*.txt")):
        print("===== %s" % p.name)
        print(p.read_text(encoding="utf-8", errors="replace")[:60000])


# images JPEG (601, toutes les valeurs) -> couleurs d'une vidéo HD (709), sans rien changer à l'œil
COULEURS_VIDEO = ["-vf", "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv444p",
                  "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def films(jeu, rapport, ips=25):
    """Étape « travelling » : les images d'un plan (capture/film/<plan>/00001.jpg...) deviennent une vidéo presque sans perte, et cinq d'entre elles des
    captures. Un plan de quelques images seulement (repérage) : toutes en captures."""
    for d in sorted((jeu / "capture" / "film").glob("*")):
        im = sorted(d.glob("*.jpg"))
        court = len(im) < ips
        for n, k in enumerate(range(len(im)) if court else sorted({round(i * (len(im) - 1) / 4) for i in range(5)})):
            shutil.copy2(im[k], rapport / "captures" / ("%s_%d.jpg" % (d.name, n + 1)))
        if court:
            continue
        sortie = rapport / "film" / (d.name + ".mp4")
        sortie.parent.mkdir(exist_ok=True)
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(ips), "-i", str(d / "%05d.jpg")] + COULEURS_VIDEO
                           + ["-c:v", "libx264", "-preset", "fast", "-crf", "14", str(sortie)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) \
            if shutil.which("ffmpeg") else None
        if r is None or r.returncode:                       # rien de perdu : les images elles-mêmes
            shutil.copytree(d, rapport / "film" / d.name, dirs_exist_ok=True)
        dire("film %s : %d images, %s" % (d.name, len(im), "%.1f Mo" % (sortie.stat().st_size / 1e6) if r and not r.returncode
                                          else "pas de vidéo (%s), images gardées" % (r.stdout.decode("utf-8", "replace")[-300:] if r else "ffmpeg absent")))


def ranger(jeu, rapport, passe=""):
    """Captures (PNG et petites images JPEG), journaux du client, rapports de plantage dans le rapport."""
    sortie = rapport / "captures"
    sortie.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    n, devant = 0, passe + "_" if passe else ""
    for p in sorted((jeu / "screenshots").glob("*.png")):
        n += 1
        if Image:
            Image.open(p).convert("RGB").save(sortie / (devant + p.stem + ".jpg"), quality=88)
        else:
            shutil.copy2(p, sortie / (devant + p.name))
    for src in [jeu / "capture" / "journal.txt", jeu / "logs" / "latest.log", jeu / "logs" / "debug.log"] \
            + sorted((jeu / "crash-reports").glob("*.txt")):
        if src.exists():
            shutil.copy2(src, rapport / ("client_" + devant + src.name))
    for p in sorted((jeu / "capture").glob("profil-*.txt")):
        shutil.copy2(p, rapport / (p.name if not passe else "profil-" + devant + p.name[7:]))
    films(jeu, rapport)
    dire("%d captures dans %s" % (n, sortie))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="quoi", required=True)
    c = sp.add_parser("client")
    c.add_argument("lanceur")
    j = sp.add_parser("jouer")
    j.add_argument("serveur")
    j.add_argument("lanceur")
    j.add_argument("script")
    j.add_argument("--carte", default="", help="archive .zip de la carte (Release « carte-loot »)")
    j.add_argument("--rapport", default="")
    j.add_argument("--avant", default="cycle pause;weather clear;brume leger 0",
                   help="commandes de console avant le client, séparées par ; (la brume est tirée au sort par le serveur : la fixer, sinon deux essais ne se comparent pas)")
    j.add_argument("--memoire-serveur", type=int, default=5120)
    j.add_argument("--memoire-client", type=int, default=4096)
    j.add_argument("--taille", default="1920x1080")
    j.add_argument("--attente", type=float, default=12, help="minutes pour le démarrage du serveur")
    j.add_argument("--attente-client", type=float, default=15, help="minutes pour l'entrée du client")
    j.add_argument("--duree", type=float, default=40, help="minutes pour le script")
    m = sp.add_parser("montrer")
    m.add_argument("rapport")
    m.add_argument("--largeur", type=int, default=960)
    a = ap.parse_args()
    if a.quoi == "montrer":
        montrer(Path(a.rapport), a.largeur)
        return 0
    if a.quoi == "client":
        installer_client(Path(a.lanceur).resolve())
        return 0
    return jouer(a)


if __name__ == "__main__":
    sys.exit(main())
