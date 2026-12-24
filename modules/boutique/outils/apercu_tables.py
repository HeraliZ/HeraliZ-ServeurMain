"""Aperçus des tables et jeux du casino hors du jeu : vue de jeu (la caméra du joueur) et vue de la salle (à 3 mètres).

    python modules/boutique/outils/apercu_tables.py DOSSIER [machines...]      écrit <machine>_jeu.png, <machine>_salle.png...
    python modules/boutique/outils/apercu_tables.py --compter [machines...]    nombre de faces de chaque machine
    python modules/boutique/outils/apercu_tables.py --controler [machines...]  faces posées l'une sur l'autre (scintillement)

Options : --assets DOSSIER (autres textures que celles du mod), --sources DOSSIER (autre copie de modules/boutique/src),
--net (textes des machines en Oswald gras, au lieu de la police en pixels du jeu), --petit (images deux fois plus petites, pour aller vite), --vue NOM.

Le vrai modèle (MachineDesign), ses vraies textures et la vraie caméra passent par outils/ApercuTables.java, qui refait
la lumière du jeu (deux lumières des entités, plein éclat) et le lissage de ses textures. Besoin : un JDK 17 (javac) et
JOML (cache de Gradle, ou JOML_JAR) ; ASCII_PNG : la police du jeu (facultative), SOL_JPG : une image pour le sol.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE / "outils"))
import formes_caisses as fc  # noqa: E402

SRC = ICI.parent / "src"
ASSETS = SRC / "client/resources/assets/heralizcasino"
NOYAU = RACINE / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"

# machine : (classe, [(nom, temps, caméra, options)])
SALLE = "sol mur"
MACHINES = {
    "blackjack": ("BlackjackDesign", [
        ("jeu", 95, "jeu:0", "sol"), ("separe", 230, "jeu:0", "sol separe"), ("salle", -1, "vue:40,30,54,8,10,0,36", SALLE), ("salle_jeu", 95, "vue:-26,29,50,8,9,0,36", SALLE)]),
    "roulette": ("RouletteDesign", [
        ("jeu", 10, "jeu:0", "sol"), ("roue", 290, "jeu:1", "sol"), ("salle", -1, "vue:40,34,58,-1,10,0,42", SALLE)]),
    "course": ("RaceDesign", [
        ("jeu", 5, "jeu:0", "sol"), ("salle", -1, "vue:40,34,62,8,12,2,42", SALLE), ("course", 120, "jeu:1", "sol")]),
    "bataille_navale": ("NavalDesign", [
        ("jeu", -1, "jeu:0", "sol"), ("salle", -1, "vue:44,34,62,8,12,4,42", SALLE), ("partie", 200, "jeu:1", "sol")]),
    "pierre_feuille_ciseaux": ("RpsDesign", [
        ("jeu", -1, "jeu:0", "sol"), ("salle", -1, "vue:36,30,56,8,16,8,42", SALLE), ("table", -1, "vue:14,28,30,8,15,8,40", "sol")]),
    "mines": ("MinesDesign", [
        ("jeu", -1, "jeu:0", "sol"), ("salle", -1, "vue:44,32,58,8,9,2,42", SALLE), ("partie", 90, "jeu:0", "sol")]),
    "caisse": ("CashierDesign", [
        ("jeu", -1, "jeu:0", "sol"), ("salle", -1, "vue:38,30,74,8,18,4,42", SALLE)]),
    "atm": ("AtmDesign", [
        ("jeu", -1, "jeu:0", "sol"), ("salle", -1, "vue:34,24,56,8,16,8,38", SALLE)]),
}

I18N = """package net.minecraft.client.resources.language;
/** Doublure de la traduction du jeu : lit fr_fr.json (fichier cle<TAB>texte prepare par apercu_tables.py). */
public final class I18n {
    private static final java.util.Map<String, String> T = new java.util.HashMap<>();
    static {
        try {
            for (String l : java.nio.file.Files.readAllLines(java.nio.file.Path.of(System.getProperty("textes")))) {
                int i = l.indexOf('\\t');
                if (i > 0) T.put(l.substring(0, i), l.substring(i + 1));
            }
        } catch (java.io.IOException e) {
            throw new RuntimeException(e);
        }
    }
    public static String get(String k, Object... a) {
        String s = T.getOrDefault(k, k);
        try {
            return a.length == 0 ? s : String.format(s, a);
        } catch (RuntimeException e) {
            return s;
        }
    }
    public static boolean exists(String k) {
        return T.containsKey(k);
    }
}
"""


def option(args, nom, defaut=None):
    if nom in args:
        i = args.index(nom)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return defaut


def compiler(tmp, src):
    """Compile le moteur, les modèles demandés et leurs dépendances (chemin des sources) ; rend le chemin des classes."""
    stub = tmp / "stub/net/minecraft/client/resources/language"
    stub.mkdir(parents=True)
    (stub / "I18n.java").write_text(I18N, encoding="utf-8")
    classes = tmp / "classes"
    machines = src / "client/java/fr/heraliz/casino/client/render/scene/machines"
    # l'outil peut etre plus recent que les sources (comparaison avec une ancienne copie) : on ne compile que ce qui existe
    sources = [str(machines / (c + ".java")) for c, _ in MACHINES.values() if (machines / (c + ".java")).exists()]
    chemin = os.pathsep.join([str(src / "client/java"), str(src / "commun/java"), str(tmp / "stub")])
    subprocess.run([fc.outil("javac"), "-nowarn", "-proc:none", "-encoding", "UTF-8", "-d", str(classes), "-cp", fc.joml(), "-sourcepath", chemin]
                   + sources + [str(ICI / "ApercuTables.java")], check=True, env=propre())
    return classes


def propre():
    env = dict(os.environ)
    env.pop("JAVA_TOOL_OPTIONS", None)
    return env


def lancer(vues, assets, src, extra=()):
    with tempfile.TemporaryDirectory(dir=os.environ.get("APERCU_TMP")) as t:
        tmp = Path(t)
        classes = os.environ.get("APERCU_CLASSES")
        if classes and Path(classes).exists():
            classes = Path(classes)
        else:
            c = compiler(tmp, src)
            if classes:
                shutil.copytree(c, classes)
            classes = c
        langue = json.loads((assets / "lang/fr_fr.json").read_text(encoding="utf-8"))
        # noms d'objets du jeu montres par l'ardoise du guichet (ils viennent de Minecraft, pas de nos fichiers)
        langue.update({"item.minecraft.emerald": "Émeraude", "item.minecraft.gold_ingot": "Lingot d'or", "item.minecraft.diamond": "Diamant"})
        (tmp / "textes.tsv").write_text("\n".join("%s\t%s" % (k, str(v).replace("\n", " ")) for k, v in langue.items()), encoding="utf-8")
        (tmp / "vues.txt").write_text("\n".join(vues), encoding="utf-8")
        cmd = [fc.outil("java"), "-Xmx1500m", "-Djava.awt.headless=true", "-Dtextes=" + str(tmp / "textes.tsv"), "-Dpolice=" + str(NOYAU / "oswald_bold.ttf"),
               "-Dascii=" + os.environ.get("ASCII_PNG", ""), "-Dsol=" + os.environ.get("SOL_JPG", ""), *extra,
               "-cp", os.pathsep.join([str(classes), fc.joml()]), "ApercuTables", str(assets), str(tmp / "vues.txt")]
        subprocess.run(cmd, check=True, env=propre())


def main():
    args = sys.argv[1:]
    assets = Path(option(args, "--assets", str(ASSETS)))
    src = Path(option(args, "--sources", str(SRC)))
    seule = option(args, "--vue")
    drapeaux = {a for a in args if a.startswith("--")}
    args = [a for a in args if not a.startswith("--")]
    if "--compter" in drapeaux:
        lancer(["compter;" + MACHINES[m][0] for m in (args or MACHINES)], assets, src)
        return
    if "--controler" in drapeaux:
        lancer(["controler;" + MACHINES[m][0] for m in (args or MACHINES)], assets, src)
        return
    sortie = Path(args.pop(0))
    k = 2 if "--petit" in drapeaux else 1
    police = " net" if "--net" in drapeaux else " pixel"
    vues = []
    for m in args or MACHINES:
        classe, liste = MACHINES[m]
        for nom, t, cam, opts in liste:
            if seule and nom not in seule.split(","):
                continue
            vues.append("%s;%s;%s;%s;%d;%d;%s" % (sortie / (m + "_" + nom + ".png"), classe, t, cam, 1920 // k, 1080 // k, opts + police))
    lancer(vues, assets, src)


if __name__ == "__main__":
    main()
