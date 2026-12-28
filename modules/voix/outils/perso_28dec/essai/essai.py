"""Essai du nouveau personnage hors du jeu : compile le peintre (il ne dépend pas de Minecraft), fabrique quelques personnages et écrit leurs images.

    python modules/voix/outils/perso_28dec/essai/essai.py <dossier de sortie> [taille 1024|512] [nombre] [TRAIT valeur,valeur ...]

Il faut un JDK 17 ou plus (javac, java) et le gson de Gradle (cherché dans ~/.gradle). Les aperçus en 3D : apercu.py sur le même dossier.
"""
import glob
import os
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
VOIX = ICI.parents[2]


def main():
    sortie = Path(sys.argv[1]).resolve()
    classes = sortie / "classes"
    classes.mkdir(parents=True, exist_ok=True)
    gson = sorted(glob.glob(os.path.expanduser("~/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar")))
    gson = [g for g in gson if "sources" not in g][-1]
    sources = [str(p) for p in (VOIX / "src/commun/java/com/caracrea/character").glob("*.java") if p.name != "AppearanceCodec.java"]     # le seul qui parle à Minecraft
    sources += [str(p) for p in (VOIX / "src/client/java/com/caracrea/perso2").glob("*.java")] + [str(ICI / "Essai.java")]
    subprocess.run(["javac", "-nowarn", "-d", str(classes), "-cp", gson, *sources], check=True)
    cp = os.pathsep.join([str(classes), gson, str(VOIX / "src/client/resources")])
    propre = ["-Dpropre=1"] if os.environ.get("PERSO_PROPRE") else []      # PERSO_PROPRE=1 : sans le vécu, pour la planche avant / après
    if os.environ.get("PERSO_PNJ"):                                         # PERSO_PNJ=varga,mila,guide : les PNJ du générateur
        propre.append("-Dpnj=" + os.environ["PERSO_PNJ"])
    subprocess.run(["java", "-Djava.awt.headless=true", *propre, "-cp", cp, "Essai", str(sortie), *sys.argv[2:]], check=True)


if __name__ == "__main__":
    main()
