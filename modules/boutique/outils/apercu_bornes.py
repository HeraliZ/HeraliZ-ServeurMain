"""Aperçus fidèles des machines et du décor du casino, hors du jeu (vrai modèle, vraies textures, mêmes règles de lumière).

    python modules/boutique/outils/apercu_bornes.py DOSSIER [identifiant...] [--vue jeu|menu|zoom|salle]

Trois vues par machine : celle du joueur assis (« menu » : avant de lancer ; « jeu » : pendant la partie), et celle de la
salle à 3 mètres. `faces()` donne le nombre de faces de près, de loin (version allégée) et des parties animées.
Le moteur est ApercuBornes.java ; la traduction (I18n de Minecraft) est remplacée ici par une petite classe qui lit
lang/fr_fr.json. Besoin : un JDK 17 et JOML (déjà là quand le mod a été fabriqué une fois).
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE / "outils"))
import formes_caisses as fc  # noqa: E402

SRC = ICI.parent / "src"
JAVA = SRC / "client/java/fr/heraliz/casino/client/render"
ASSETS = SRC / "client/resources/assets/heralizcasino"

I18N = """package net.minecraft.client.resources.language;
public final class I18n {
    private static final java.util.Map<String, String> T = new java.util.HashMap<>();
    static {
        try {
            for (String l : java.nio.file.Files.readAllLines(java.nio.file.Path.of(System.getProperty("langue")))) {
                int k = l.indexOf('\\t');
                if (k > 0) T.put(l.substring(0, k), l.substring(k + 1));
            }
        } catch (Exception e) { throw new RuntimeException(e); }
    }
    public static String get(String k, Object... a) {
        String s = T.getOrDefault(k, k);
        try { return a.length == 0 ? s : String.format(s, a); } catch (RuntimeException e) { return s; }
    }
}
"""


def compiler(cache, src=SRC):
    """Compile le moteur et les modèles (une fois par état des sources) ; renvoie le dossier des classes."""
    jar = fc.joml()
    rendu = src / "client/java/fr/heraliz/casino/client/render"
    sources = sorted(rendu.glob("mesh/*.java")) + sorted(rendu.glob("scene/**/*.java")) + [ICI / "ApercuBornes.java"]
    h = hashlib.sha1()
    for p in sources:
        h.update(p.read_bytes())
    dossier = Path(cache) / h.hexdigest()[:16]
    if (dossier / "ok").exists():
        return dossier, jar
    dossier.mkdir(parents=True, exist_ok=True)
    stub = dossier / "stub/net/minecraft/client/resources/language"
    stub.mkdir(parents=True, exist_ok=True)
    (stub / "I18n.java").write_text(I18N, encoding="utf-8")
    env = dict(os.environ)
    env.pop("JAVA_TOOL_OPTIONS", None)
    subprocess.run([fc.outil("javac"), "-nowarn", "-encoding", "UTF-8", "-d", str(dossier), "-cp", jar,
                    "-sourcepath", os.pathsep.join([str(src / "commun/java"), str(dossier / "stub")]), str(stub / "I18n.java")]
                   + [str(p) for p in sources], check=True, env=env)
    (dossier / "ok").write_text("ok")
    return dossier, jar


def lancer(lignes, assets=ASSETS, src=SRC, cache=None, fils=2):
    """Dessine les vues décrites (une ligne par image, voir ApercuBornes.java)."""
    cache = cache or Path(tempfile.gettempdir()) / "apercu_bornes"
    dossier, jar = compiler(cache, src)
    langue = Path(dossier) / "fr.txt"
    # pas d'espace dans les travaux : chemins absolus
    json_fr = json.loads((ASSETS / "lang/fr_fr.json").read_text(encoding="utf-8"))
    langue.write_text("\n".join("%s\t%s" % (k, v.replace("\n", " ")) for k, v in json_fr.items() if isinstance(v, str)), encoding="utf-8")
    travaux = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
    travaux.write("\n".join(lignes))
    travaux.close()
    env = dict(os.environ)
    env.pop("JAVA_TOOL_OPTIONS", None)
    r = subprocess.run([fc.outil("java"), "-Xmx2g", "-Djava.awt.headless=true", "-Dlangue=%s" % langue,
                        "-Djava.util.concurrent.ForkJoinPool.common.parallelism=%d" % fils, "-cp", os.pathsep.join([str(dossier), jar]),
                        "ApercuBornes", str(assets), str(RACINE / "modules/noyau/src/client/resources/assets/heraliz_noyau/font/oswald_bold.ttf"), travaux.name],
                       env=env, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    os.unlink(travaux.name)
    return r.stdout


# œil du joueur (1,62 bloc) à 3 mètres de la façade, de face puis de trois quarts
SALLE = "8,26,66,8,22,8,60"
SALLE_BIAIS = "-26,26,58,8,20,8,52"


def main():
    sortie = Path(sys.argv[1])
    ids = [a for a in sys.argv[2:] if not a.startswith("-")]
    lignes = []
    for i in ids:
        lignes += ["%s %s 1920 1080 cam=menu" % (i, sortie / (i + "_menu.png")), "%s %s 1920 1080 cam=jeu" % (i, sortie / (i + "_jeu.png")),
                   "%s %s 1200 1000 cam=%s joueur=-14,10" % (i, sortie / (i + "_salle.png"), SALLE_BIAIS), "faces %s" % i]
    print(lancer(lignes))


if __name__ == "__main__":
    main()
