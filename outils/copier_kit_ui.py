"""Copie le kit d'interface « style clan » (celui du noyau, modules/noyau) dans un autre mod,
sans dépendance de compilation : polices DM Sans (assets/<modid>/font), Ui, Echelle, HzButton, HzField, HzScroll, SonsUi.
Les polices (.json) du module citent les fichiers .ttf du noyau (heraliz_noyau:…, une seule copie pour tous les mods,
audit du 02/11 : outils/polices_partagees.py) : aucun .ttf n'est recopié.

    python outils/copier_kit_ui.py <dossier projet> <paquet java cible> <modid>
    ex. python outils/copier_kit_ui.py modules/emotes fr.heraliz.emote.client.gui.kit heraliz_emote

    python outils/copier_kit_ui.py --cadres [--sauf <mot> ...]
    Les copies ont chacune leurs ajouts (écrans du clan, casino...) : ce mode ne recopie que le dessin des cadres (bloc
    « <cadres> » du Ui.java du noyau : soft, softOutline, lisere, hairline) dans toutes les copies, sans toucher au reste ;
    « --sauf voix » laisse de côté les chemins qui contiennent ce mot. À relancer après chaque changement de ce bloc.

Projet coupé (src/commun, src/client, src/serveur) : le kit va dans src/client (c'est de l'affichage) ; sinon src/main.

- Accent : celui du clan du joueur lu par réflexion (fr.heralisz.clans.client.ClientClans.accent()) si le mod clans est
  présent, sinon l'accent neutre ; un écran peut l'imposer (Ui.forcerAccent).
- Sons : heralisz_clans:ui_clic / ui_ouvrir / ui_fermer résolus par identifiant ; sans le mod clans, clic vanilla discret.
- Les fichiers déjà présents sont écrasés (le kit de référence est celui du noyau).
- Un nouveau module peut aussi dépendre du noyau et utiliser fr.heraliz.noyau.client.kit directement.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_KIT = ROOT / "modules/noyau/src/client/java/fr/heraliz/noyau/client/kit"
SRC_FONT = ROOT / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
FICHIERS = ["Ui.java", "Echelle.java", "HzButton.java", "HzField.java", "HzScroll.java", "SonsUi.java"]

ACCENT_REFLEXION = '''    /** Accent impose par un ecran ou un mode, -1 = aucun. */
    private static int accentForce = -1;
    /** Lecture de l'accent du clan par reflexion (pas de dependance au mod clans) ; null = pas encore cherche. */
    private static java.lang.reflect.Method accentClan;
    private static boolean accentClanAbsent;

    /**
     * Couleur d'accent courante : l'accent force s'il y en a un ({@link #forcerAccent}), sinon celle du clan du joueur
     * (mod heralisz_clans, lu par reflexion), neutre sinon.
     */
    public static int accent() {
        if (accentForce >= 0) return accentForce;
        if (!accentClanAbsent) {
            try {
                if (accentClan == null) accentClan = Class.forName("fr.heralisz.clans.client.ClientClans").getMethod("accent");
                return ((Number) accentClan.invoke(null)).intValue() & 0xFFFFFF;
            } catch (ReflectiveOperationException | LinkageError | RuntimeException ex) {
                accentClanAbsent = true;
            }
        }
        return ACCENT_NEUTRE;
    }
'''


METHODE = r"(?:    /\*\*(?:(?!\*/).)*?\*/\n)?    (?:public|private) static \w+ %s\(%s\) \{\n.*?\n    \}\n\n?"
DEBUT, FIN = "    // <cadres>", "    // </cadres>\n"


def bloc_cadres():
    t = (SRC_KIT / "Ui.java").read_text(encoding="utf-8")
    return t[t.index(DEBUT):t.index(FIN) + len(FIN)]


def poser_cadres(t, bloc):
    """Ui.java avec le bloc des cadres du noyau (les anciennes versions des mêmes méthodes sont retirées)."""
    if DEBUT in t:
        return t[:t.index(DEBUT)] + bloc + t[t.index(FIN) + len(FIN):]
    ici = None
    for nom in ("soft", "softOutline", "hairline", "trait"):
        args = r"[^)]*boolean fadeRight" if nom == "hairline" else r"com\.mojang[^)]*" if nom == "trait" else r"[^)]*"
        m = re.search(METHODE % (nom, args), t, re.S)
        if m:
            t = t[:m.start()] + ("" if ici is not None else "@@CADRES@@\n") + t[m.end():]
            ici = m.start() if ici is None else ici
    # filet à six arguments (économie) : effacé aux deux bouts
    t = re.sub(r"(    public static void hairline\(GuiGraphics g, int x0, int x1, int y, int rgb, int alpha\) \{\n).*?(\n    \}\n)",
               r"\1        hairline(g, x0, x1, y, rgb, alpha, true, true);\2", t, flags=re.S)
    return t.replace("@@CADRES@@\n", bloc + "\n", 1)


def poser_lisere(t, ui):
    """Le deuxième trait sous le bord haut (panneaux, boutons principaux) devient l'éclat du trait du haut."""
    return re.sub(r"g\.fill\(x \+ 2, y \+ 1, x \+ w - 2, y \+ 2, ", ui + "lisere(g, x, y, w, ", t)


def ecrire(f, t):
    """Écrit en gardant les fins de ligne du fichier."""
    fin = "\r\n" if b"\r\n" in f.read_bytes() else "\n"
    f.write_text(t, encoding="utf-8", newline=fin)


def cadres(sauf):
    bloc = bloc_cadres()
    for f in sorted((ROOT / "modules").glob("*/src/**/Ui.java")):
        chemin = f.relative_to(ROOT).as_posix()
        t = f.read_text(encoding="utf-8")
        if f.parent == SRC_KIT or "void softOutline(" not in t:
            continue
        if any(s in chemin for s in sauf):
            print(f"[cadres] laissé : {chemin}")
            continue
        n = poser_lisere(poser_cadres(t, bloc), "")
        ecrire(f, n)
        print(f"[cadres] {'posé' if n != t else 'déjà à jour'} : {chemin}")
        b = f.with_name("HzButton.java")
        if b.is_file():
            ecrire(b, poser_lisere(b.read_text(encoding="utf-8"), "Ui."))


def main():
    if sys.argv[1:2] == ["--cadres"]:
        cadres(sys.argv[3:] if sys.argv[2:3] == ["--sauf"] else [])
        return
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    projet, paquet, modid = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    if not projet.is_absolute():
        projet = ROOT / projet
    # projet coupé (src/commun, src/client, src/serveur) : le kit est de l'affichage -> src/client ; sinon src/main
    cote = "src/client" if (projet / "src/client/java").is_dir() else "src/main"
    dest = projet / cote / "java" / paquet.replace(".", "/")
    dest.mkdir(parents=True, exist_ok=True)
    for nom in FICHIERS:
        t = (SRC_KIT / nom).read_text(encoding="utf-8")
        t = t.replace("package fr.heraliz.noyau.client.kit;", f"package {paquet};")
        t = t.replace("import fr.heraliz.noyau.HeralizNoyau;\n", "")
        t = re.sub(r'HeralizNoyau\.id\("(\w+)"\)', lambda m: f'new ResourceLocation("{modid}", "{m.group(1)}")', t)
        t = t.replace("assets/heraliz_noyau/font", f"assets/{modid}/font")
        if nom == "Ui.java":
            debut = t.index("    /** Accent impose par un ecran")
            fin = t.index("    /** Impose l'accent (RGB)")
            t = t[:debut] + ACCENT_REFLEXION + "\n" + t[fin:]
        if nom == "SonsUi.java":
            t = t.replace("Les sons propres aux matchs sont dans le registre du mod.",
                          "Sans le mod clans : clic vanilla discret.")
            t = t.replace("    public static void clic(float volume) {\n        resoudre();\n        jouer(clic, volume);\n    }",
                          "    public static void clic(float volume) {\n        resoudre();\n"
                          "        if (clic == null) jouer(net.minecraft.sounds.SoundEvents.UI_BUTTON_CLICK.value(), volume * 0.35F);\n"
                          "        else jouer(clic, volume);\n    }")
        if "noyau" in t.lower():
            print(f"[kit] attention : '{nom}' mentionne encore le noyau")
        (dest / nom).write_text(t, encoding="utf-8", newline="\n")
        print(f"[kit] {dest / nom}")
    fdest = projet / cote / "resources/assets" / modid / "font"
    fdest.mkdir(parents=True, exist_ok=True)
    for f in SRC_FONT.iterdir():
        if f.suffix == ".json":
            # fichiers .ttf pris dans le noyau (heraliz_noyau:…) : les polices du mod ne changent que de nom
            shutil.copy2(f, fdest / f.name)
            print(f"[kit] {fdest / f.name}")


if __name__ == "__main__":
    main()
