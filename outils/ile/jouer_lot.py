"""Joue le lot de commandes de la nouvelle île sur un vrai serveur (Mohist, nos mods, la vraie carte), comme la bascule le fera, et lit les réponses.

    python outils/ile/jouer_lot.py <dossier du serveur d'essai> <carte_ile.zip> [--lot ile_24dec] [--rapport rapport.txt] [--memoire 6144]

Lancé par le workflow « Nouvelle carte » après outils/ile/eclairer.py, dans le même dossier (serveur et monde déjà prêts) ; un dossier vide est préparé
pareil (127.0.0.1, aucun secret). Les réglages de la carte (dossier depot/ de l'archive) remplacent ceux du dépôt dans ce serveur d'essai seulement.
Avant le lot, deux régions WorldGuard d'une « ancienne carte » sont retirées comme le fait outils/carte_loot.py ; après lui, seule la protection de toute la
carte doit rester. Contrôles : chaque commande acceptée ; autant de salles, d'extractions, d'arrivées, de points T7 et de territoires dans les listes que dans le lot ; une
porte et des conteneurs pleins dans chaque salle à carte ; 60 arrivées de joueurs tirées au hasard. Code 1 si quelque chose ne va pas ; l'archive et le
monde éclairé ne sont jamais modifiés (le monde d'essai, si : drapeaux posés, salles déclarées)."""
import argparse
import re
import sys
import time
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "outils"))
import banc_charge  # noqa: E402
import carte_loot  # noqa: E402
import demarrage_essai  # noqa: E402

REFUS = re.compile(r"Unknown or incomplete command|Incorrect argument|<--\[HERE\]|Expected |Invalid |not loaded|Impossible|[Rr]efus|[Ii]nconnu|introuvable|"
                   r"[Aa]ucune? (?:porte|conteneur|zone|point|place)|trop (?:grand|loin|près|petit)|n'existe pas|déjà pris|An unexpected error|"
                   r"zone\.cmd\.drapeau_[a-z_]+", re.I)                  # refus des territoires : la console n'a que la clé du texte
# ce qu'un serveur pourrait avoir gardé de l'ancienne carte : un carré sans combat, et une région fille
VIEILLES_REGIONS = """regions:
    __global__:
        flags: {passthrough: deny}
        type: global
        priority: 0
    zone-calme:
        min: {x: -760.0, y: -64.0, z: 760.0}
        max: {x: -560.0, y: 319.0, z: 960.0}
        flags: {pvp: deny, chest-access: deny, interact: deny}
        type: cuboid
        priority: 5
    vieux_bunker:
        min: {x: 100.0, y: -64.0, z: 100.0}
        max: {x: 200.0, y: 319.0, z: 200.0}
        flags: {entry: deny}
        parent: zone-calme
        type: cuboid
        priority: 6
"""
TETE = re.compile(r"^\[[^\]]*\]\s*(?:\[[^\]]*\]\s*)*:?\s*")


def ouvrir(carte, d, monde):
    """Monde (si absent) et réglages de la carte dans le serveur d'essai ; rend les commandes du lot."""
    lots, neuf = {}, not list((d / monde / "region").glob("r.*.mca"))
    with zipfile.ZipFile(carte) as z:
        for i in z.infolist():
            m = re.match(r"^[^/]+/((?:region|data|datapacks|depot)/.+[^/])$", i.filename)
            if not m or ".." in m[1]:
                continue
            p = m[1]
            if p.startswith("depot/serveur/commandes/"):
                lots[Path(p).stem] = z.read(i).decode("utf-8")
                continue
            if p.startswith("depot/serveur/"):
                p = p[len("depot/serveur/"):]
                cibles = [d / p] + ([d / monde / "serverconfig" / Path(p).name] if p.startswith("defaultconfigs/") else [])
            elif neuf or not p.startswith("region/"):
                cibles = [d / monde / p]
            else:
                continue
            for f in cibles:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(z.read(i))
    return lots


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dossier")
    p.add_argument("carte")
    p.add_argument("--lot", default="ile_24dec")
    p.add_argument("--rapport", default="")
    p.add_argument("--memoire", type=int, default=0)
    a = p.parse_args()
    d, carte = Path(a.dossier).resolve(), Path(a.carte).resolve()
    if (d / "server.properties").is_file():
        monde = banc_charge.lire_proprietes(d / "server.properties").get("level-name") or "dayz_map"
    else:
        monde = demarrage_essai.preparer(d, demarrage_essai.GRAINE)
    for f in (d / monde / "data").glob("*.dat"):                      # restes d'un essai d'avant : salles, extractions, arrivées
        if f.name != "heralisz_train.dat":
            f.unlink()
    lots = ouvrir(carte, d, monde)
    regions = d / "plugins/WorldGuard/worlds" / monde / "regions.yml" if list((d / "plugins").glob("worldguard*.jar")) else None
    if regions:
        regions.parent.mkdir(parents=True, exist_ok=True)
        regions.write_text(VIEILLES_REGIONS, encoding="utf-8")
    if a.lot not in lots:
        sys.exit("[lot] « %s » absent de l'archive (%s)" % (a.lot, ", ".join(lots) or "aucun lot"))
    cmds = [l.strip().lstrip("/") for l in lots[a.lot].splitlines() if l.strip() and not l.strip().startswith("#")]
    jar = sorted(d.glob("mohist-*.jar"))[-1]
    env = banc_charge.environnement("java")
    env["JDK_JAVA_OPTIONS"] = "-Xmx%dM -Dfile.encoding=UTF-8" % (a.memoire or min(6144, banc_charge.memoire_auto()))
    relance = banc_charge.installation_prevue(d, jar)
    s = demarrage_essai.ServeurEssai(["java"] + (banc_charge.PARENT_LEGER if relance else []) + ["-jar", jar.name, "nogui"], d, d / "console_lot.log", env)
    s.demarrer()
    if not s.attendre(demarrage_essai.DONE, 0, 900):
        s.arreter(60)
        sys.exit("[lot] le serveur n'a pas démarré (console_lot.log)")
    time.sleep(8)
    rapport, faux, comptes = [], [], []

    def jouer(c, delai=6.0, pause=0.25):
        """Envoie une commande ; rend les lignes que la console a répondues."""
        i = s.nb()
        s.commande(c)
        s.attendre(r"INFO|WARN|ERROR", i, delai)
        time.sleep(pause)
        # une réponse de plusieurs lignes n'a l'heure que sur la première ; « [mod] … » : le journal d'un mod, pas une réponse
        r = [TETE.sub("", l).rstrip() for l in s.depuis(i) if not re.search(r"\] ?(?:WARN|ERROR)|^\s+at ", l)]
        return [l for l in r if l and not l.startswith("[")]

    def nommees():
        return [n for n, _ in carte_loot.regions_worldguard(regions.read_text(encoding="utf-8")) if n != "__global__"]

    for c in ["rg remove -w %s -u %s" % (monde, n) for n in nommees()] if regions else []:
        rapport += ["> " + c] + ["    " + l[:300] for l in jouer(c, 10, 1.0)]
    for c in cmds:
        r = jouer(c)
        mal = [l for l in r if REFUS.search(l)]
        if mal or not r:
            faux.append("%s -> %s" % (c, " | ".join(mal)[:260] if mal else "aucune réponse"))
        rapport += ["> " + c] + ["    " + l[:300] for l in r[:6]]
    if regions:                                                      # le fichier de WorldGuard après le lot : plus de région nommée, et la protection demandée
        rapport += ["", "== régions WorldGuard"] + ["    " + l[:300] for l in jouer("rg save -w " + monde, 10, 4.0)]
        g = dict(carte_loot.regions_worldguard(regions.read_text(encoding="utf-8"))).get("__global__", "")
        voulus = ["%s: %s" % m for m in (re.findall(r"^rg flag __global__ -w \S+ (\S+) (\S+)$", "\n".join(cmds), re.M))]
        rapport += ["    __global__ " + g]
        faux += ["région de l'ancienne carte encore là : " + n for n in nommees()] + ["protection de la carte incomplète : " + v for v in voulus if v not in g]
        comptes.append("protection de la carte %d règles sur %d, anciennes régions restantes %d" % (sum(v in g for v in voulus), len(voulus), len(nommees())))
    # autant d'éléments dans les listes que dans le lot
    def compte(motif):
        return sum(1 for c in cmds if re.search(motif, c))

    listes = (("salles à carte", compte(r"salle creer "), "salle liste", r" — "), ("extractions", compte(r"extraction create "), "extraction list", r"^\s*- .+ « .+ » : "),
              ("points et zones d'arrivée", compte(r"depart (?:zone|point) ajouter "), "depart liste", r"^\s*[•·] .+ : .*-?\d+ -?\d+$"),
              ("points T7", compte(r"heralizloot point ajouter "), "heralizloot point liste", r"-?\d+ -?\d+ -?\d+|-?\d+, -?\d+, -?\d+"),
              ("territoires", compte(r"territoire drapeau "), "territoire liste", r"."))
    for quoi, voulu, c, motif in listes:
        r = jouer(c, 10, 1.5)
        vu = sum(1 for l in r if re.search(motif, l))
        rapport += ["", "== %s : %d dans le lot, %d dans la liste" % (quoi, voulu, vu)] + ["    " + l[:300] for l in r]
        comptes.append("%s %d sur %d" % (quoi, vu, voulu))
        if vu < voulu:
            faux.append("%s : %d posés, %d dans la liste (%s)" % (quoi, voulu, vu, c))
        if c == "salle liste":
            faux += ["salle sans loot ou sans porte : " + l[:200] for l in r if re.search(r"\b0 (?:porte|conteneur)|aucune? (?:porte|conteneur)", l)]
    # arrivées de joueurs
    ok, ou = 0, {}
    for _ in range(60):
        r = " ".join(jouer("depart essai", 20))
        m = re.search(r"\((zone|point) ([^)]+)\)", r)
        if m:
            ok += 1
            ou[m[2]] = ou.get(m[2], 0) + 1
    rapport += ["", "== arrivées : %d trouvées sur 60, %d zones différentes : %s" % (ok, len(ou), ou)]
    comptes.append("arrivées de joueurs trouvées %d sur 60, dans %d zones" % (ok, len(ou)))
    if ok < 57:
        faux.append("arrivées : %d trouvées sur 60" % ok)
    for c in ("train info", "extraction rotation", "carte recycleurs", "heralizloot zones", "diag etat"):
        rapport += ["", "== " + c] + ["    " + l[:300] for l in jouer(c, 20, 1.5)[:60]]
    s.arreter(300)
    erreurs = [l for l in s.depuis(0) if re.search(r"\b(?:ERROR|FATAL)\]|Exception", l) and not l.lstrip().startswith("at ")]
    tete = ["Lot %s : %d commandes jouées, %d problème(s), %d ligne(s) d'erreur au journal" % (a.lot, len(cmds), len(faux), len(erreurs))] + ["- " + f for f in faux] + ["vu en jeu : " + " ; ".join(comptes)]
    sortes = {}                                                      # lignes d'erreur du journal, une par sorte
    for l in erreurs:
        sortes.setdefault(demarrage_essai.essentiel(l), l)
    texte = "\n".join(tete + ["", "== erreurs au journal (%d sortes)" % len(sortes)] + ["    " + l[:260] for l in list(sortes.values())[:20]] + rapport) + "\n"
    if a.rapport:
        Path(a.rapport).write_text(texte, encoding="utf-8")
    print("\n".join("[lot] " + l for l in tete), flush=True)
    sys.exit(1 if faux else 0)


if __name__ == "__main__":
    main()
