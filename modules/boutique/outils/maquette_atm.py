"""Aperçu hors du jeu de l'écran du distributeur de capsules (« ATM », client/screen/AtmScreen.java), dans les trois langues,
et contrôle « aucun texte ne dépasse » (demande du propriétaire, 27/10 ; maquette validée le 27/10).

    python modules/boutique/outils/maquette_atm.py [DOSSIER]      (par défaut : maquettes/atm_capsules/ecran)

Même moteur que les aperçus de la boutique (apercu_boutique.py : canevas 640 x 360 unités, verre, polices DM Sans à leur
vraie taille, Onest pour le cyrillique), enregistré en 1920 x 1080. Les textes sont ceux du jeu (lang/*.json du casino) ;
les mesures sont celles de AtmScreen.java : changer l'un, c'est changer l'autre. Refuse (code de sortie 1) tout texte qui
dépasse sa place, en français, anglais et russe, avec de grands nombres.
  1_compte[_en|_ru].png         : l'écran du compte (capsules sur soi et déposer, compte et retirer, derniers mouvements)
  2_retrait_refuse[_en|_ru].png : même écran, retrait refusé faute de place dans l'inventaire
23/12 : un seul panneau (voir AtmScreen). Les images 1_compte.png et 2_retrait_refuse.png de maquettes/atm_capsules sont la
maquette d'origine, validée le 27/10 (ne pas les refaire).
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apercu_boutique as ab  # noqa: E402

RACINE = Path(__file__).resolve().parents[3]
FOND_JEU = RACINE / "modules/interface/src/main/resources/assets/heraliz_interface/textures/gui/fond_titre.png"
ASSETS = RACINE / "modules/boutique/src/client/resources/assets"
JETONS = ASSETS / "heralizcasino/textures/item"
GW, GH = ab.GW, ab.GH
# mesures et couleurs de AtmScreen.java
PX, PY, PW, PH, LC = 40, 24, 560, 312, 258
X0, X1 = PX + 16, PX + PW - 16
YC, HC, YL, YM, RANG, VISIBLES = PY + 52, 122, PY + 182, PY + 207, 14.6, 5
BLANC, TEXTE, GRIS, PALE, LIGNE, BORD, OR, VERT, ROUGE = 0xFFFFFF, 0xECEEF2, 0xA3A9B5, 0x7E8591, 0x2C313B, 0x3E4450, 0xE7C15A, 0x5FD08A, 0xFF6B6B
# polices (gras, taille de l'em, espacement)
TITRE, SOUS, LABEL, COURANT, GRAS = (True, 10.75, 0), (False, 6.5, 1), (True, 6, 0.9), (False, 7.5, 0), (True, 7.5, 0)
PETIT, GRAND, CHIFFRE = (False, 6.5, 0), (True, 9, 0), (True, 13, 0)
LIBELLE = [(True, 6.5, 1.4), (True, 6.5, 0.8), (True, 6.5, 0.3), (True, 6, 0.2)]  # Boutons.LIBELLE : le plus espacé qui tient
TXT = {}


def t(cle, *args):
    s = TXT.get("screen.heralizcasino.atm." + cle, TXT.get(cle, cle))
    if args:
        s = re.sub(r"%(\d+\$)?s", lambda m, it=iter(args): str(next(it)), s)
    return s.replace("%%", "%")


def nombre(v):
    """Comme Chips.format : 12500 -> « 12 500 », dans toutes les langues."""
    return "{:,}".format(int(v)).replace(",", " ")


def fond_jeu():
    im = Image.open(FOND_JEU).convert("RGB").resize((GW * ab.K, int(GW * ab.K * 1058 / 1600)), Image.LANCZOS)
    im = im.crop((0, 0, GW * ab.K, GH * ab.K)).filter(ImageFilter.GaussianBlur(ab.K * 3))
    e = ab.Ecran(im.convert("RGBA"))
    e.rect(0, 0, GW, GH, 0x07080B, 170)
    return e


def jeton(v):
    return Image.open(JETONS / ("jeton_%d.png" % v)).convert("RGBA")


def cadre(e, x, y, w, h):
    e.rect(x, y, x + w, y + h, BLANC, 7)
    e.border(x, y, w, h, LIGNE, 255)


def filet(e, x0, x1, y):
    e.rect(x0, y, x1, y + 1 / 3, LIGNE, 255)


def panneau(e):
    e.rect(PX, PY, PX + PW, PY + PH, 0x0D0F14, 222)
    e.border(PX, PY, PW, PH, BLANC, 40)
    e.texte(t("titre"), X0, PY + 11.15, TITRE, TEXTE, maxw=400, quoi="titre")
    e.m(t("sous_titre"), X0, PY + 31, SOUS, GRIS, maxw=400, quoi="sous-titre")
    cx, cy = PX + PW - 22, PY + 8
    e.rect(cx, cy, cx + 14, cy + 14, BLANC, 10)
    e.border(cx + 1, cy + 1, 12, 12, BLANC, 40)
    e.c("×", cx + 7, cy + 7, TITRE, GRIS)
    filet(e, PX + 8, PX + PW - 8, PY + 44)


def bouton(e, x, y, w, h, texte, actif=True, plein=False):
    e.rect(x, y, x + w, y + h, OR if plein and actif else BLANC, 50 if plein and actif else 9 if actif else 6)
    e.border(x, y, w, h, (OR if plein else ab.mix(BORD, OR, 0.55)) if actif else BORD, 200 if actif else 255, 2 / 3 if actif else 1 / 3)
    p = LIBELLE[-1]
    for essai in LIBELLE[2 if texte[:1].isdigit() else 0:]:
        if e.largeur(texte.upper(), essai) <= w - 8:
            p = essai
            break
    e.c(texte, x + w / 2, y + h / 2, p, (BLANC if plein else TEXTE) if actif else GRIS, maxw=w - 6, quoi="bouton")


def montant(e, x, nom, valeur):
    cadre(e, x, YC, LC, HC)
    e.m(t(nom), x + 12, YC + 11, LABEL, GRIS, maxw=LC - 24, quoi=nom)
    unite = t("capsules")
    w = e.m(valeur, x + 44, YC + 27, CHIFFRE, BLANC, maxw=LC - 56 - e.largeur(unite, GRAND) - 4, quoi="nombre")
    e.texte(unite, x + 48 + w, YC + 27 + e.hcap(CHIFFRE) / 2 - e.hcap(GRAND), GRAND, OR)
    filet(e, x + 12, x + LC - 12, YC + 52)


def saisie(e, carte, saisi=""):
    x, y, w, h = carte + 12, YC + 92, LC - 24 - 38, 18
    e.rect(x, y, x + w, y + h, 0, 100)
    e.border(x, y, w, h, OR if saisi else BORD, 255, 2 / 3 if saisi else 1 / 3)
    if saisi:
        tw = e.m(saisi, x + 7, y + h / 2, GRAS, TEXTE, maxw=w - 26, quoi="champ")
        e.rect(x + 8 + tw, y + 4, x + 8.67 + tw, y + h - 4, OR, 255)
    else:
        e.m(t("autre_nombre"), x + 7, y + h / 2, COURANT, PALE, maxw=w - 26, quoi="champ vide")
    e.image(jeton(10), x + w - 16, y + 4, 10, 10)
    bouton(e, x + w + 4, y, 34, h, t("ok"), actif=bool(saisi))


def sur_soi(e, x, capsules):
    montant(e, x, "sur_toi", nombre(sum(v * n for v, n in capsules)))
    e.image(jeton(10), x + 14, YC + 20, 21, 21)
    cx = x + 44
    for v, n in capsules:
        e.image(jeton(v), cx, YC + 37, 8, 8)
        cx += 10.5
        cx += e.m("× " + nombre(n), cx, YC + 41, PETIT, TEXTE) + 9
    if cx - 9 > x + LC - 12:
        e.defauts.append("[%s] capsules sur soi : %.1f > %.1f" % (ab.LANGUE, cx - 9, x + LC - 12))
    e.m(t("deposer"), x + 12, YC + 62, LABEL, GRIS, maxw=LC - 24, quoi="déposer")
    bx = x + 12
    for v in (100, 500, 1000):
        bouton(e, bx, YC + 70, 45, 18, nombre(v))
        bx += 49
    bouton(e, bx, YC + 70, x + LC - 12 - bx, 18, t("tout_deposer"), plein=True)
    saisie(e, x)


def compte(e, x, solde, saisi):
    montant(e, x, "sur_ton_compte", nombre(solde))
    e.rect(x + 14, YC + 24, x + 34, YC + 40, OR, 255)  # pictogramme du coffre (dessiné par le jeu)
    e.disc(x + 48.5, YC + 41, 3.5, VERT, 255)  # et du bouclier
    e.m(t("garde"), x + 56, YC + 41, PETIT, GRIS, maxw=LC - 68, quoi="gardées")
    e.m(t("retirer"), x + 12, YC + 62, LABEL, GRIS, maxw=LC - 24, quoi="retirer")
    bw = (LC - 24 - 2 * 4) / 3
    for i, v in enumerate((100, 1000, 5000)):
        bouton(e, x + 12 + i * (bw + 4), YC + 70, bw, 18, nombre(v))
    saisie(e, x, saisi)


def ligne(e, refus):
    """Sous les cartes : le résultat d'une opération, sinon à quoi servent le compte et les capsules sur soi."""
    cy = YL + 8.5
    for cle in ("usage", "caisse_non", "compte_ferme", "attente"):
        if e.largeur(t(cle), PETIT) > X1 - X0 - 24 + 0.05:
            e.defauts.append("[%s] ligne %s : « %s »" % (ab.LANGUE, cle, t(cle)))
    if refus:
        e.rect(X0, YL, X1, YL + 17, ROUGE, 34)
        e.border(X0, YL, X1 - X0, 17, ROUGE, 150)
        e.c("!", X0 + 16, cy, GRAS, ROUGE)
        e.m(refus, X0 + 26, cy, GRAS, TEXTE, maxw=X1 - X0 - 38, quoi="résultat")
    else:
        e.m(t("usage"), X0 + 12, cy, PETIT, GRIS)


def libelle(genre, detail=""):
    if genre == "caisse":
        return t("genre.caisse", detail) if detail else t("genre.caisse_seul")
    if genre == "rendu":
        return t("genre.rendu", detail) if detail else t("genre.rendu_seul")
    return t("genre." + genre)


def quand(s):
    if s < 60:
        return t("quand.instant")
    if s < 3600:
        return t("quand.minutes", s // 60)
    if s < 86400:
        return t("quand.heures", s // 3600)
    if s < 2 * 86400:
        return t("quand.hier")
    return t("quand.jours", s // 86400)


def mouvements(e, cle):
    cadre(e, X0, YM, X1 - X0, 93)
    e.m(t("mouvements"), X0 + 12, YM + 10.5, LABEL, GRIS, maxw=X1 - X0 - 24, quoi="mouvements")
    # les plus longs possibles : grands nombres, libellés longs, « il y a 59 min »
    lignes = [(1_250_000, "depot", "", 59 * 60), (-80_000, "caisse", t("item.heralizcrates." + cle), 86400 + 5),
              (8_400, "rendu", "Rescapé (1 jour)", 3 * 86400), (-500, "retrait", "", 14 * 86400), (-12_000, "staff", "", 30),
              (99_999, "autre", "", 300), (-25, "entree", "", 23 * 3600), (-300, "wipe", "", 60), (1_250, "gain", "", 60), (-300, "mise", "", 60),
              (300, "plein", "", 60)]
    for i, (n, genre, detail, age) in enumerate(lignes):
        c = VERT if n > 0 else OR if genre == "retrait" else ROUGE
        cy = YM + 18 + i * RANG + RANG / 2
        if i >= VISIBLES:  # pas dessiné (molette), mais mesuré
            if e.largeur(libelle(genre, detail), COURANT) > X1 - X0 - 184 + 0.05 or e.largeur(quand(age), PETIT) > 84.05:
                e.defauts.append("[%s] mouvement : « %s »" % (ab.LANGUE, libelle(genre, detail)))
            continue
        filet(e, X0 + 12, X1 - 12, cy - RANG / 2)
        e.m(("+" if n > 0 else "−") + nombre(abs(n)), X0 + 12, cy, GRAS, c, maxw=66, quoi="montant")
        e.m(libelle(genre, detail), X0 + 84, cy, COURANT, TEXTE, maxw=X1 - X0 - 184, quoi="mouvement")
        e.d(quand(age), X1 - 12, cy, PETIT, GRIS, maxw=84, quoi="quand")
    if e.largeur(t("aucun_mouvement"), COURANT) > X1 - X0 - 24:
        e.defauts.append("[%s] aucun mouvement : « %s »" % (ab.LANGUE, t("aucun_mouvement")))


def messages(e):
    """Chaque résultat possible d'une opération tient sur sa ligne (avec de grands nombres)."""
    g, w = "999 999 999", X1 - X0 - 38
    for cle, args in (("ferme_partout", ()), ("bloque", ()), ("rien", ()), ("pas_monnaie_borne", (g,)), ("plein", ("1 000 000 000",)),
                      ("erreur", ()), ("depose", (g, g)), ("depose_arrondi", (g, g, g)), ("pas_assez", (g,)), ("place", (g,)),
                      ("retire", (g, g))):
        s = t("message.heralizcasino.compte." + cle, *args)
        if e.largeur(s, GRAS) > w + 0.05:
            e.defauts.append("[%s] résultat %s : « %s » %.1f > %.1f" % (ab.LANGUE, cle, s, e.largeur(s, GRAS), w))


def ecran(sortie, retrait_saisi="", refus=""):
    e = fond_jeu()
    panneau(e)
    sur_soi(e, X0, [(10, 23_040), (5, 640), (1, 999)])
    compte(e, X1 - LC, 1_234_567_890, retrait_saisi)
    ligne(e, refus)
    mouvements(e, "porteur_de_peste_key")
    messages(e)
    e.sauver(sortie)


def main():
    dossier = Path(sys.argv[1]) if len(sys.argv) > 1 else RACINE / "maquettes" / "atm_capsules" / "ecran"
    dossier.mkdir(parents=True, exist_ok=True)
    ab.POL = ab.Polices()
    global TXT
    for lang in ("fr_fr", "en_us", "ru_ru"):
        ab.LANGUE = lang
        TXT = json.loads((ASSETS / "heralizcrates/lang" / (lang + ".json")).read_text(encoding="utf-8"))
        TXT.update(json.loads((ASSETS / "heralizcasino/lang" / (lang + ".json")).read_text(encoding="utf-8")))
        suffixe = "" if lang == "fr_fr" else "_" + lang[:2]
        ecran(dossier / ("1_compte%s.png" % suffixe))
        ecran(dossier / ("2_retrait_refuse%s.png" % suffixe), nombre(12_000),
              t("message.heralizcasino.compte.place", nombre(12_000)))
        print("écrit", dossier, lang)
    print("aucun texte ne dépasse (fr, en, ru)")


if __name__ == "__main__":
    main()
