"""Relecture automatique de tout le code Java (23/12, audit avant l'ouverture) : SpotBugs (analyseur libre, LGPL) sur nos
jars fabriqués, sans le code des autres auteurs. Donne une liste « gravité, sorte, fichier:ligne, message », rangée par
module, à relire à la main (un signalement n'est pas toujours un défaut).

    python outils/analyse_statique.py <dossier de SpotBugs> <sortie> [--libs <lanceur>] [module ...]

<dossier de SpotBugs> : archive spotbugs-x.y.z.tgz dépliée (github.com/spotbugs/spotbugs, Releases). --libs : dossier de jeu
fait par « outils/jeu_essai.py client » (Minecraft et Forge en noms SRG, comme nos jars) : l'analyse connaît alors leurs
classes. Workflow : .github/workflows/analyse_statique.yml. Rien n'est livré.
"""
import argparse
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "outils"))

# code des autres auteurs dans nos jars (licences : voir CLAUDE.md, règle 4) : jamais relu ici
TIERS = r"~(com\.hbm|fr\.heralisz\.tactical|dev\.kosmx|io\.github\.kosmx|org\.concentus|com\.mrcrayfish|com\.tacz|software\.bernie)\..*"
# sortes sans intérêt ici : tableaux et objets rendus tels quels (choix voulu dans un jeu), noms, sérialisation Java,
# champs publics, exceptions déclarées par constructeur, etc.
IGNOREES = ("EI_EXPOSE_REP", "EI_EXPOSE_REP2", "MS_EXPOSE_REP", "MS_MUTABLE_ARRAY", "MS_MUTABLE_COLLECTION", "MS_PKGPROTECT",
            "MS_FINAL_PKGPROTECT", "MS_SHOULD_BE_FINAL", "MS_CANNOT_BE_FINAL", "MS_MUTABLE_COLLECTION_PKGPROTECT",
            "NM_CONFUSING", "NM_METHOD_NAMING_CONVENTION", "NM_FIELD_NAMING_CONVENTION", "NM_CLASS_NAMING_CONVENTION",
            "NM_SAME_SIMPLE_NAME_AS_SUPERCLASS", "NM_SAME_SIMPLE_NAME_AS_INTERFACE", "SE_BAD_FIELD", "SE_NO_SERIALVERSIONID",
            "SE_TRANSIENT_FIELD_NOT_RESTORED", "SE_COMPARATOR_SHOULD_BE_SERIALIZABLE", "CT_CONSTRUCTOR_THROW", "PA_PUBLIC_PRIMITIVE_ATTRIBUTE",
            "PA_PUBLIC_MUTABLE_OBJECT_ATTRIBUTE", "PA_PUBLIC_ARRAY_ATTRIBUTE", "ST_WRITE_TO_STATIC_FROM_INSTANCE_METHOD",
            "DM_DEFAULT_ENCODING_IGNORE", "THROWS_METHOD_THROWS_CLAUSE_THROWABLE", "THROWS_METHOD_THROWS_CLAUSE_BASIC_EXCEPTION",
            "THROWS_METHOD_THROWS_RUNTIMEEXCEPTION", "REC_CATCH_EXCEPTION", "USBR_UNNECESSARY_STORE_BEFORE_RETURN", "AT_NONATOMIC_64BIT_PRIMITIVE")


def filtre(f):
    f.write_text("<FindBugsFilter>\n<Match><Class name=\"%s\"/></Match>\n" % TIERS
                 + "".join("<Match><Bug pattern=\"%s\"/></Match>\n" % x for x in IGNOREES) + "</FindBugsFilter>\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spotbugs")
    ap.add_argument("sortie")
    ap.add_argument("modules", nargs="*")
    ap.add_argument("--libs", default="")
    ap.add_argument("--memoire", default="6g")
    a = ap.parse_args()
    import construire
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    exclu = sortie / "exclure.xml"
    filtre(exclu)
    aux = []
    if a.libs:
        aux = [str(p) for p in Path(a.libs).rglob("*.jar") if not re.search(r"installer|natives|-slim\.jar", p.name)]
    projets = [p for p in construire.projets() if not a.modules or p.name in a.modules]
    tous = {p.name: next((j for c, j in construire.jars(p).items() if c in ("complet", "seul") and j.exists()), None) for p in projets}
    autres = [str(j) for p in construire.projets() for c, j in construire.jars(p).items() if c in ("complet", "seul") and j.exists()]
    tiers = [str(p) for p in (RACINE / "serveur" / "mods-tiers").glob("*.jar")] + [str(p) for p in (RACINE / "libs").rglob("*.jar")]
    sb = sorted(Path(a.spotbugs).rglob("spotbugs.jar"))
    if not sb:
        sys.exit("spotbugs.jar introuvable dans %s" % a.spotbugs)
    total = Counter()
    lignes = []
    for nom, jar in tous.items():
        if jar is None:
            print("[analyse] %s : pas de jar fabriqué" % nom)
            continue
        xml = sortie / (nom + ".xml")
        classes = sortie / (nom + ".aux")
        classes.write_text("\n".join(x for x in autres + tiers + aux if x != str(jar)), encoding="utf-8")
        r = subprocess.run(["java", "-Xmx" + a.memoire, "-jar", str(sb[0]), "-textui", "-effort:default", "-medium", "-exclude", str(exclu),
                            "-auxclasspathFromFile", str(classes), "-xml:withMessages", "-output", str(xml), str(jar)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if not xml.exists() or not xml.stat().st_size:
            print("[analyse] %s : SpotBugs a échoué\n%s" % (nom, r.stdout.decode("utf-8", "replace")[-1500:]))
            continue
        n = 0
        for b in ET.parse(xml).getroot().iter("BugInstance"):
            s = b.find("SourceLine[@primary='true']")
            s = s if s is not None else b.find("SourceLine")
            if s is None:
                s = b.find("Class/SourceLine")
            ou = "%s:%s" % (s.get("sourcepath", "?"), s.get("start", "?")) if s is not None else "?"
            msg = (b.findtext("LongMessage") or "").replace("\n", " ")
            lignes.append((int(b.get("priority", 3)), b.get("category", ""), b.get("type", ""), nom, ou, msg))
            total[(b.get("category"), b.get("type"))] += 1
            n += 1
        print("[analyse] %s : %d signalements" % (nom, n), flush=True)
    lignes.sort(key=lambda t: (t[1] not in ("CORRECTNESS", "MT_CORRECTNESS"), t[0], t[1], t[2], t[3], t[4]))
    with open(sortie / "signalements.tsv", "w", encoding="utf-8") as f:
        for l in lignes:
            f.write("\t".join(str(x) for x in l) + "\n")
    print("\n[analyse] par sorte :")
    for (c, t), n in sorted(total.items(), key=lambda kv: (kv[0][0], -kv[1])):
        print("  %-16s %-55s %d" % (c, t, n))
    print("[analyse] %d signalements ; liste : signalements.tsv" % len(lignes))
    # la liste dans le journal aussi (seulement des noms de classes et de méthodes) : lisible sans télécharger l'artefact
    print("::group::Liste complète")
    for l in lignes:
        print("SB\t" + "\t".join(str(x) for x in l)[:420])
    print("::endgroup::")


if __name__ == "__main__":
    main()
