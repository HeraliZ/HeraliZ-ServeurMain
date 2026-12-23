"""Vrai jeu automatique (23/12, audit avant l'ouverture) : un VRAI serveur HeraliZ (Mohist, nos mods, plugins et réglages du
dépôt, la vraie carte de l'île) et un VRAI client Minecraft (Forge 47.4.0 et exactement les mods du launcher), sur une
machine de GitHub sans écran ni carte graphique (Xvfb et Mesa). Le client joue un script (HeraliZ Capture, module jamais
livré) : captures d'écran, déplacements, clics, comme un joueur SANS droits d'opérateur ; l'outil tape dans la console du
serveur les commandes que le script demande (étape « console »).

    python outils/jeu_essai.py client <lanceur>
        télécharge Minecraft 1.20.1 (site de Mojang), ses bibliothèques et ses fichiers (sans les sons), puis installe Forge
    python outils/jeu_essai.py jouer <serveur> <lanceur> <script.json> --carte <carte.zip> [--rapport <dossier>]
        prépare et démarre le serveur, lance le client, attend la fin du script, range les captures et les journaux

Rien n'est envoyé au Ptero ni au site ; aucun secret ; tout est jeté après. Compte hors ligne « HzCapture », inventé.
Workflow : .github/workflows/jeu_essai.yml. Étapes possibles d'un script : en tête de
modules/capture/src/client/java/fr/heraliz/capture/client/Script.java.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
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
}


def dossier_de_jeu(jeu, script, serveur):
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
    essai = RACINE / "outils" / "capture" / "packs"
    if essai.is_dir():
        shutil.copytree(essai, jeu / "resourcepacks", dirs_exist_ok=True)
    (jeu / "options.txt").write_text("".join("%s:%s\n" % kv for kv in OPTIONS.items()), encoding="utf-8")
    (jeu / "capture").mkdir(exist_ok=True)
    shutil.copy2(script, jeu / "capture" / "script.json")
    (jeu / "capture" / "journal.txt").unlink(missing_ok=True)
    shutil.rmtree(jeu / "screenshots", ignore_errors=True)
    dire("dossier de jeu : %d mods joueurs + capture, serveur %s" % (len(livres), serveur))


def preparer_serveur(d, carte):
    import banc_charge
    import demarrage_essai
    monde = demarrage_essai.preparer(d, demarrage_essai.GRAINE)
    # la vraie carte : mêmes réglages de monde que le Ptero (pas le monde plat du démarrage d'essai)
    banc_charge.proprietes(d / "server.properties", {"level-type": "minecraft\\:normal", "white-list": "false",
                                                     "max-players": "20"})
    if carte:
        n = 0
        with zipfile.ZipFile(carte) as z:
            for i in z.infolist():
                m = re.match(r"^[^/]+/((?:region|entities|poi|data|datapacks)/.+[^/])$", i.filename)
                if not m or ".." in m.group(1):
                    continue
                dst = d / monde / m.group(1)
                dst.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as src, open(dst, "wb") as f:
                    shutil.copyfileobj(src, f)
                n += 1
        dire("carte de l'île : %d fichiers dans %s" % (n, monde))
    # le compte du client entre sans mot de passe dans l'AuthMe de CE serveur d'essai seulement (comme les bots du banc)
    banc_charge.remplacer(d / "plugins" / "AuthMe" / "config.yml",
                          [(r"^([ \t]*)UnrestrictedName:[ \t]*\[\][ \t]*$", r"\1UnrestrictedName:\n\1- '" + PSEUDO.lower() + "'")])
    # contrôle des VPN : interroge un site extérieur pour chaque adresse, inutile pour 127.0.0.1
    for j in (d / "plugins").glob("KauriVPN*.jar"):
        j.unlink()
    return monde, demarrage_essai.PORT


class Suivi(threading.Thread):
    """Lit au fur et à mesure le journal de la capture : « console> commande » est tapée dans la console du serveur."""

    def __init__(self, fichier, serveur):
        super().__init__(daemon=True)
        self.fichier, self.serveur = fichier, serveur
        self.fini = threading.Event()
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
                dire("client |", l[:400])
                if l.startswith("console> "):
                    self.serveur.commande(l[9:].replace("@j", PSEUDO))
                elif l == "fin du script":
                    self.fini.set()
            time.sleep(0.1)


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
    monde, port = preparer_serveur(d, Path(a.carte) if a.carte else None)
    adresse = "127.0.0.1:%d" % port
    dossier_de_jeu(jeu, Path(a.script), adresse)

    env = banc_charge.environnement("java")
    env["JDK_JAVA_OPTIONS"] = "-Xmx%dM -Dheraliz.essai.sansAuthme=true -Dfile.encoding=UTF-8" % a.memoire_serveur
    relance = banc_charge.installation_prevue(d, jar[-1])
    serveur = demarrage_essai.ServeurEssai(["java"] + (banc_charge.PARENT_LEGER if relance else []) + ["-jar", jar[-1].name, "nogui"],
                                           d, rapport / "serveur.log", env)
    client = suivi = None
    code = 1
    try:
        serveur.demarrer()
        if not serveur.attendre(demarrage_essai.DONE, 0, a.attente * 60):
            dire("ÉCHEC : le serveur n'a pas fini de démarrer")
            return 1
        dire("serveur prêt en %d s" % (time.time() - serveur.debut))
        for c in a.avant.split(";"):
            if c.strip():
                serveur.commande(c.strip())
        os.environ["HERALIZ_LANCEUR"] = str(lanceur)
        import chemins
        chemins.LANCEUR = lanceur
        cmd = client_essai.commande(jeu, VERSION, PSEUDO, "%dM" % a.memoire_client, a.taille, adresse)
        ce = dict(os.environ, LIBGL_ALWAYS_SOFTWARE="1", GALLIUM_DRIVER="llvmpipe", ALSOFT_DRIVERS="null", vblank_mode="0")
        suivi = Suivi(jeu / "capture" / "journal.txt", serveur)
        suivi.start()
        debut = time.time()
        depuis = serveur.nb()
        with open(rapport / "client.log", "wb") as log:
            client = subprocess.Popen(cmd, cwd=jeu, stdout=log, stderr=subprocess.STDOUT, env=ce)
        dire("client lancé (%s)" % a.taille)
        if serveur.attendre(re.escape(PSEUDO) + r".*(logged in with entity|joined the game|a rejoint)", depuis, a.attente_client * 60):
            dire("%s est entré sur le serveur %d s après le lancement du client" % (PSEUDO, time.time() - debut))
        else:
            dire("ÉCHEC : le client n'est jamais entré (client encore ouvert : %s)" % (client.poll() is None))
            return 1
        limite = time.time() + a.duree * 60
        while time.time() < limite and client.poll() is None and not suivi.fini.is_set() and serveur.vivant():
            time.sleep(1)
        if suivi.fini.is_set():
            dire("script fini en %d s" % (time.time() - debut))
            code = 0
        else:
            dire("ÉCHEC : script pas fini (client ouvert : %s, serveur vivant : %s)" % (client.poll() is None, serveur.vivant()))
        return code
    finally:
        if client and client.poll() is None:
            try:
                client.wait(40)   # le script finit par « fin » : le jeu se ferme tout seul
            except subprocess.TimeoutExpired:
                client.terminate()
                try:
                    client.wait(20)
                except subprocess.TimeoutExpired:
                    client.kill()
        if suivi:
            time.sleep(1)
            suivi.arret = True
        if serveur.vivant():
            serveur.arreter(120)
        ranger(jeu, rapport)
        if code:
            for nom, n in (("client.log", 120), ("serveur.log", 60)):
                f = rapport / nom
                if f.exists():
                    print("===== fin de %s" % nom)
                    print("\n".join(f.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]))


def ranger(jeu, rapport):
    """Captures (PNG et petites images JPEG), journaux du client, rapports de plantage dans le rapport."""
    sortie = rapport / "captures"
    sortie.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    n = 0
    for p in sorted((jeu / "screenshots").glob("*.png")):
        n += 1
        if Image:
            Image.open(p).convert("RGB").save(sortie / (p.stem + ".jpg"), quality=88)
        else:
            shutil.copy2(p, sortie / p.name)
    for src in [jeu / "capture" / "journal.txt", jeu / "logs" / "latest.log", jeu / "logs" / "debug.log"] \
            + sorted((jeu / "crash-reports").glob("*.txt")):
        if src.exists():
            shutil.copy2(src, rapport / ("client_" + src.name))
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
    j.add_argument("--avant", default="cycle pause;weather clear", help="commandes de console avant le client, séparées par ;")
    j.add_argument("--memoire-serveur", type=int, default=5120)
    j.add_argument("--memoire-client", type=int, default=4096)
    j.add_argument("--taille", default="1920x1080")
    j.add_argument("--attente", type=float, default=12, help="minutes pour le démarrage du serveur")
    j.add_argument("--attente-client", type=float, default=15, help="minutes pour l'entrée du client")
    j.add_argument("--duree", type=float, default=40, help="minutes pour le script")
    a = ap.parse_args()
    if a.quoi == "client":
        installer_client(Path(a.lanceur).resolve())
        return 0
    return jouer(a)


if __name__ == "__main__":
    sys.exit(main())
