#!/usr/bin/env python3
"""
Images, modèles et sons que rien ne peut montrer dans deux jars d'autres auteurs (meubles cfm, contenu ArkaniaZ de
geckolib222) : liste explicite et contrôlée, lue par construire.py (ALLEGES) pour livrer une copie allégée. Les jars du
dépôt (serveur/mods-tiers) ne changent jamais.

Pourquoi (24/12, demande du propriétaire : « des props qui servent à rien, qui prennent de la place ») : sur 1 160 meubles
cfm, 82 sont posés dans nos mondes et 122 restent dans le menu créatif ; les autres étaient quand même téléchargés, rangés
dans la grande texture des blocs (13,9 millions de points sur 61,8) et cuits en mémoire à chaque lancement. Même chose pour les
anciennes tenues de geckolib222, sorties du jeu depuis longtemps.

Un bloc ou un objet est GARDÉ s'il est posé dans un monde, rangé dans un coffre, montré par le menu créatif, cité par nos réglages, nos
structures ou notre code (tables qui listent tout, raretés et recycleur, à part), ou fabriqué par une recette du jar. Pour les
autres (« vides ») : l'état du bloc et le modèle d'objet deviennent le cube manquant de Minecraft (violet et noir : un membre du staff qui
en poserait un par commande le voit tout de suite), et les modèles et images qu'eux seuls lisaient ne sont plus livrés. Le bloc existe
toujours (même identifiant, même code, même butin). Pour en remettre un : l'ajouter à l'onglet créatif
(modules/monde/src/commun/resources/heralisz_utils_onglet_heraliz.json, « garder »), puis relancer --ecrire.

    python outils/jars_inutiles.py                      rapport
    python outils/jars_inutiles.py --verifier           code 1 si la liste écarte quelque chose dont le dépôt se sert (verifier.py)
    python outils/jars_inutiles.py --ecrire CARTE.json  refait la liste ; CARTE.json : relevé des mondes, {monde : {"blocs" : {id : n},
                                                        "objets" : {id : n}}} ; sans relevé récent, ne pas l'écrire

Sans dépendance (tourne aussi sur GitHub), quelques secondes.
"""
import argparse
import gzip
import hashlib
import json
import os
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chemins  # noqa: E402

D = chemins.DEPOT
LISTE = D / "outils" / "donnees" / "jars_inutiles.json"
ONGLET = D / "modules/monde/src/commun/resources/heralisz_utils_onglet_heraliz.json"
JARS = {"cfm": "cfm-forge-1.20.1-7.0.0-pre36PATCH.jar", "geckolib": "geckolib222-forge-1.20.1-4.4.7.jar"}
# geckolib222 : objets encore montrés par ses onglets « nourriture » et « mêlée » (les onglets « armures » et « utilitaires », la
# boîte de nourriture et l'attelle sont cachés : HeraliszUtils.HIDDEN, HeralizArmory.OLD_ARMOR_TAB)
GECKO_MENU = (
    "food_bekon food_box_of_cereals food_canned_peaches food_cannedcrab food_cannedpork food_chips_2 food_chips_3 "
    "food_chocolate food_cola food_coldcuts food_day food_deez food_emptyjar food_milk food_milk_packet food_mre "
    "food_mysteriouscannedfood food_redbullys food_rice food_sardines food_schipsy food_soup food_spaggety "
    "food_spas food_sugar food_tuna item_banana item_bat item_canned_baked_beans item_canned_beacon "
    "item_canned_mackerel item_canned_peaches item_canned_sardines item_canned_spaghetti item_canned_suspicious "
    "item_canned_tuna item_chips_barbecue item_chips_natural item_chips_onion item_chips_vinegar item_drink_cola "
    "item_drink_pepsi item_drink_redbull item_fire_axe item_hotdog item_juice_apple item_juice_grape "
    "item_juice_lemon item_juice_orange item_lead_pipe item_machete item_rice item_sledge_hammer "
    "item_telescopic_baton item_water_bottle").split()
# événements de son qu'aucune classe ne joue (relevé javap du 24/12) : retirés de sounds.json avec leur fichier
SONS = {"cfm": {"assets/cfm/sounds.json": ["music.lobby"]},
        "geckolib": {"assets/geckolib/sounds.json": ["bike_sound", "bike_stop", "bandage_use", "bandage_use2", "combat_stim_use",
                                                     "first_aid_kit_use", "combattagfinish", "combattagstart"]}}
# fichiers qui listent tout (ni preuve d'usage, ni don)
LISTES = re.compile(r"ile/donnees/|raretes\.json$|recyclage\.json$|interact_key|objets_retires\.json$|jars_inutiles|curios/tags|raretes_objets\.py$")
SAUTES = {".git", ".claude", ".github", "build", "__pycache__", "node_modules", "livraison", "dist", "maquettes", "docs", "libs",
          "mods-tiers", "_serveur_local", "_banc", ".gradle"}
MODULES_JAMAIS = ("_gabarit", "banc", "capture")
RESSOURCE = re.compile(r"^assets/([^/]+)/(.+)$")


def separer(s):
    return tuple(s.split(":", 1)) if ":" in s else ("minecraft", s)


# ------------------------------------------------------------------------------------------------ preuves d'usage
def citations():
    """Identifiants « espace:nom » de nos deux jars cités par le dépôt (code, réglages, données, structures compressées), sauf dans les
    ressources d'affichage et les fichiers qui listent tout : {identifiant : premier fichier}."""
    motif = re.compile(rb"(%s):([a-z0-9_/]+)" % b"|".join(e.encode() for e in JARS))
    # new ResourceLocation("geckolib", "x")
    couple = re.compile(rb'ResourceLocation\(\s*"(%s)"\s*,\s*"([a-z0-9_/]+)"' % b"|".join(e.encode() for e in JARS))
    out = {}
    for r, dossiers, noms in os.walk(D, followlinks=True):
        dossiers[:] = sorted(d for d in dossiers if d not in SAUTES)
        for n in sorted(noms):
            p = os.path.join(r, n)
            rel = os.path.relpath(p, D).replace(os.sep, "/")
            if n.endswith((".png", ".ogg", ".obj", ".jar", ".ttf", ".mp4", ".webp", ".jpg")) or LISTES.search(rel) \
                    or re.search(r"/assets/[^/]+/(models|blockstates|lang|textures|atlases|geo|animations|sounds)/", rel) \
                    or rel == "outils/jars_inutiles.py" or os.path.getsize(p) > 30_000_000:
                continue
            with open(p, "rb") as f:
                b = f.read()
            if b[:2] == b"\x1f\x8b":
                try:
                    b = gzip.decompress(b)
                except OSError:
                    pass
            for ns, i in set(motif.findall(b)) | set(couple.findall(b)):
                out.setdefault((ns + b":" + i).decode(), rel)
    return out


def menu():
    """Objets de ces jars montrés par le menu créatif."""
    m = {"cfm:" + g for g in json.loads(ONGLET.read_text(encoding="utf-8"))["garder"]}
    return m | {"geckolib:" + g for g in GECKO_MENU}


def recettes(z, ns):
    out = set()
    for n in z.namelist():
        if n.startswith("data/") and "/recipes/" in n and n.endswith(".json"):
            for i in re.findall(r'"(%s:[a-z0-9_/]+)"' % ns, z.read(n).decode("utf-8", "replace")):
                out.add(i)
    return out


# ------------------------------------------------------------------------------------------------ ressources
class Ressources:
    """Modèles et états de blocs de Minecraft exclu, de tous les jars et de tous nos modules et packs : qui lit quoi."""

    def __init__(self):
        self.lire = defaultdict(list)              # (espace, chemin) -> fonctions de lecture
        self.zips = {}
        for d in (chemins.MODS_TIERS, chemins.MODS_TIERS_CLIENT):
            for j in sorted(Path(d).glob("*.jar")):
                self._jar(zipfile.ZipFile(j), j.name)
        for m in sorted(chemins.MODS.iterdir()):
            if m.name in MODULES_JAMAIS:
                continue
            for sous in ("src/client/resources", "src/commun/resources", "src/main/resources"):
                b = m / sous
                if b.is_dir():
                    for f in b.rglob("*"):
                        r = re.search(r"(?:^|/)assets/([^/]+)/(.+)$", f.relative_to(b).as_posix())
                        if r and f.suffix in (".json", ".obj", ".mtl") and f.is_file():
                            self.lire[(r.group(1), r.group(2))].append(lambda f=f: f.read_text(encoding="utf-8-sig", errors="replace"))

    def _jar(self, z, nom):
        self.zips[nom] = z
        for n in z.namelist():
            r = RESSOURCE.match(n)
            if r and n.endswith((".json", ".obj", ".mtl")):
                self.lire[(r.group(1), r.group(2))].append(lambda z=z, n=n: z.read(n).decode("utf-8-sig", "replace"))
            elif n.startswith("META-INF/jarjar/") and n.endswith(".jar"):
                import io
                self._jar(zipfile.ZipFile(io.BytesIO(z.read(n))), nom + ">" + n)

    def cites(self, k):
        """(modèles et fichiers, images) cités directement par une ressource."""
        fichiers, images = set(), set()

        def ref(s):
            ns, p = separer(s)
            if p.startswith("models/"):
                fichiers.add((ns, p))
                return
            p = p[:-4] if p.endswith(".png") else p
            if (ns, "models/" + p + ".json") in self.lire:
                fichiers.add((ns, "models/" + p + ".json"))
            images.add(ns + ":" + p)

        def valeurs(o):
            if isinstance(o, dict):
                for a, v in o.items():
                    if a not in ("elements", "display", "groups", "credit", "loader", "render_type"):
                        valeurs(v)
            elif isinstance(o, list):
                for v in o:
                    valeurs(v)
            elif isinstance(o, str) and re.match(r"^[a-z0-9_.:/\-]+$", o) and ("/" in o or ":" in o):
                ref(o)
        for lire in self.lire.get(k, ()):
            t = lire()
            if k[1].endswith(".json"):
                try:
                    valeurs(json.loads(t))
                except ValueError:
                    pass
            elif k[1].endswith(".obj"):
                for m in re.finditer(r"^mtllib\s+(\S+)", t, re.M):
                    s = m.group(1)
                    fichiers.add(separer(s) if ":" in s else (k[0], k[1].rsplit("/", 1)[0] + "/" + s))
            elif k[1].endswith(".mtl"):
                images.update(":".join(separer(m.group(1))) for m in re.finditer(r"^\s*map_\w+\s+(\S+)", t, re.M))
        return fichiers, images

    def atteints(self, racines):
        vus, images, pile = set(), set(), list(racines)
        while pile:
            k = pile.pop()
            if k in vus:
                continue
            vus.add(k)
            f, i = self.cites(k)
            images |= i
            pile.extend(f)
        return vus, images


def chaines_classes():
    """Chaînes de toutes les classes des jars des autres auteurs et du code de nos modules (images lues par leur nom)."""
    import io
    from atlas_blocs import chaines_classe
    out = set()

    def jar(z):
        for n in z.namelist():
            if n.endswith(".class"):
                out.update(chaines_classe(z.read(n)))
            elif n.startswith("META-INF/jarjar/") and n.endswith(".jar"):
                jar(zipfile.ZipFile(io.BytesIO(z.read(n))))
    for d in (chemins.MODS_TIERS, chemins.MODS_TIERS_CLIENT):
        for j in sorted(Path(d).glob("*.jar")):
            jar(zipfile.ZipFile(j))
    for f in chemins.MODS.rglob("*.java"):
        if "/build/" not in f.as_posix():
            out.update(re.findall(r'"([^"\n]{3,200})"', f.read_text(encoding="utf-8", errors="replace")))
    return out


# ------------------------------------------------------------------------------------------------ la liste
def identifiants(z, ns):
    e, o = "assets/%s/blockstates/" % ns, "assets/%s/models/item/" % ns
    noms = z.namelist()
    return {n[len(e):-5] for n in noms if n.startswith(e) and n.endswith(".json")} \
        | {n[len(o):-5] for n in noms if n.startswith(o) and n.endswith(".json") and "/" not in n[len(o):]}


def calculer(vides):
    """{espace : fichiers que seuls ces blocs et objets vidés faisaient lire}."""
    res = Ressources()
    dits = chaines_classes()
    racines = []
    for (ns, c) in res.lire:
        if ns in vides and (c.startswith("blockstates/") or (c.startswith("models/item/") and c.count("/") == 2)):
            if c.rsplit("/", 1)[-1][:-5] in vides[ns]:
                continue
            racines.append((ns, c))
        elif ns not in vides and (c.startswith("blockstates/") or c.startswith("models/")):
            racines.append((ns, c))
    vus, images = res.atteints(racines)
    out = {}
    for ns, jar in JARS.items():
        z = zipfile.ZipFile(chemins.MODS_TIERS / jar)
        l = []
        for n in z.namelist():
            m = re.match(r"assets/%s/(models|textures)/(.+?)\.(json|png|png\.mcmeta)$" % ns, n)
            if not m:
                continue
            c = m.group(2)
            if m.group(1) == "models":
                if (ns, "models/" + c + ".json") in vus or (c.startswith("item/") and c.count("/") == 1 and c[5:] in vides[ns]):
                    continue
            elif not c.startswith(("block/", "item/")) or ns + ":" + c in images:
                continue
            if {c, ns + ":" + c, "textures/" + c + ".png", "models/" + c, "models/" + c + ".json"} & dits:
                continue
            l.append(n)
        evs = SONS.get(ns, {})
        for f, retires in evs.items():
            tous = json.loads(z.read(f).decode("utf-8-sig"))
            nom = lambda s: s if isinstance(s, str) else s["name"]                                          # noqa: E731
            restent = {nom(s) for e, v in tous.items() if e not in retires for s in v.get("sounds", [])}
            for e in retires:
                for s in tous[e]["sounds"]:
                    if nom(s) not in restent:
                        a, c = separer(nom(s))              # .ogg, ou .mp3 (lobby.mp3 de cfm : Minecraft ne sait même pas le lire)
                        l += [n for n in z.namelist() if n.rsplit(".", 1)[0] == "assets/%s/sounds/%s" % (a, c)]
        out[ns] = sorted(set(l))
    return out


def lire_liste():
    d = json.loads(LISTE.read_text(encoding="utf-8"))
    for ns in JARS:
        d[ns]["fichiers"] = [a + b for a, l in d[ns]["fichiers"].items() for b in l.split()]
        d[ns]["vides"] = d[ns]["vides"].split()
    return d


def ecrire(carte):
    v = json.loads(Path(carte).read_text(encoding="utf-8"))
    poses = {i.split("{")[0] for m in v.values() for genre in ("blocs", "objets") for i in m.get(genre, {})}
    if not any(i.startswith("cfm:") for i in poses):
        sys.exit("[jars] %s : aucun meuble cfm posé, relevé incomplet ? rien n'est écrit" % carte)
    cit, vu = citations(), menu()
    vides = {}
    for ns, jar in JARS.items():
        z = zipfile.ZipFile(chemins.MODS_TIERS / jar)
        garde = {i.split(":", 1)[1] for i in poses | set(cit) | vu | recettes(z, ns) if i.startswith(ns + ":")}
        vides[ns] = sorted(identifiants(z, ns) - garde)
    fichiers = calculer({ns: set(l) for ns, l in vides.items()})
    d = {"_lire": "Écrit par outils/jars_inutiles.py --ecrire (jamais à la main) ; lu par outils/construire.py (copies allégées)."}
    for ns, jar in JARS.items():
        par = defaultdict(list)
        for f in fichiers[ns]:
            a, b = f.rsplit("/", 1)
            par[a + "/"].append(b)
        d[ns] = {"jar": jar, "sha256": hashlib.sha256((chemins.MODS_TIERS / jar).read_bytes()).hexdigest(),
                 "vides": " ".join(vides[ns]), "fichiers": {a: " ".join(sorted(l)) for a, l in sorted(par.items())}, "sons": SONS.get(ns, {})}
    LISTE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("[jars] %s écrit" % LISTE.relative_to(D).as_posix())


def verifier():
    """Rien de ce que la liste écarte ne sert au dépôt d'aujourd'hui."""
    d, cit, vu, fautes = lire_liste(), citations(), menu(), []
    calc = calculer({ns: set(d[ns]["vides"]) for ns in JARS})
    for ns, jar in JARS.items():
        p = chemins.MODS_TIERS / jar
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != d[ns]["sha256"]:
            fautes.append("%s : jar absent ou changé depuis la liste" % jar)
            continue
        z = zipfile.ZipFile(p)
        rec = recettes(z, ns)
        for i in d[ns]["vides"]:
            k = ns + ":" + i
            if k in cit or k in vu or k in rec:
                fautes.append("%s vidé alors qu'il sert (%s)" % (k, cit.get(k) or ("menu créatif" if k in vu else "recette du jar")))
        for evenements in d[ns]["sons"].values():
            fautes += ["%s:%s retiré alors qu'il est cité (%s)" % (ns, e, cit[ns + ":" + e]) for e in evenements if ns + ":" + e in cit]
        trop = sorted(set(d[ns]["fichiers"]) - set(calc[ns]))
        fautes += ["%s écarté alors qu'il est lu" % f for f in trop[:20]]
    for f in fautes[:40]:
        print("[jars] " + f)
    if fautes:
        print("[jars] liste à refaire : python outils/jars_inutiles.py --ecrire <relevé des mondes>")
        return 1
    return rapport(d)


def rapport(d):
    for ns, jar in JARS.items():
        z = zipfile.ZipFile(chemins.MODS_TIERS / jar)
        n = d[ns]["fichiers"]
        print("[jars] %s : %d blocs et objets jamais montrés, %d fichiers non livrés (%.1f Mo sur %.1f)" % (
            jar, len(d[ns]["vides"]), len(n), sum(z.getinfo(f).compress_size for f in n) / 1048576, (chemins.MODS_TIERS / jar).stat().st_size / 1048576))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--ecrire", metavar="CARTE.json")
    a = ap.parse_args()
    if a.ecrire:
        ecrire(a.ecrire)
    sys.exit(verifier() if a.verifier or a.ecrire else rapport(lire_liste()))
