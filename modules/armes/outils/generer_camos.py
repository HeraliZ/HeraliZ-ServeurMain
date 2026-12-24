#!/usr/bin/env python3
"""Fabrique les programmes des skins (un par camo) depuis les gabarits.

    python modules/armes/outils/generer_camos.py

Tout le code des camos est dans outils/camo_gabarit.fsh (pixels) et outils/camo_gabarit.vsh (sommets). Ce script en tire, pour
chaque programme de PROGRAMMES (camos de Camo.java, finitions de KnifeFinish.java) :
  - camo_<id>.fsh : le gabarit avec « #define CAMO_ID <id> », réduit à ce que CE camo utilise : branches #if des autres camos,
    fonctions jamais appelées et commentaires retirés (24/12 : 5 à 15 Ko par programme au lieu de 318 Ko lus à chaque fois par la
    carte graphique : la connexion ne se fige plus) ;
  - camo_<id>.json : la liste exacte des textures et des réglages (uniformes) que le programme lit ;
  - camo.vsh (sommets de tous ces programmes) et camo_120.vsh à camo_124.vsh (skins de couteaux par paliers, avec leur table
    de couleurs).
21/11 (étape 2 des skins protégés, docs/SKINS_PROTEGES.md) : ces fichiers sont dans modules/armes/dessins/<espace>/<chemin>,
hors des assets du jeu : jamais dans le jar des joueurs, seulement dans les jars -serveur et -complet (le serveur en envoie
une copie aux joueurs, qui fabriquent leurs programmes depuis elle).
Pour un nouveau camo : son dessin dans le gabarit (« #if CAMO_ID == <id> » puis « vec3 camo(vec3 p) »), son numéro dans
Camo.java, puis ce script. Les fichiers produits vont dans Git avec le reste des sources.

On modifie donc toujours les gabarits, jamais les fichiers de dessins/ (ils seraient écrasés au prochain passage).

Les effets 3D des skins (CamoFx : fx_<id>.fsh, un par fx_<id>.json) sortent de même de outils/fx_gabarit.fsh, réduits eux aussi à
ce qu'ils utilisent. Pour un nouvel effet : sa recette dans le gabarit, un fx_<id>.json copié d'un autre en changeant son
« fragment », puis ce script.
"""
import json
import re
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent
OUTILS = MOD / "outils"
GABARIT = OUTILS / "camo_gabarit.fsh"
GABARIT_SOMMETS = OUTILS / "camo_gabarit.vsh"
GABARIT_FX = OUTILS / "fx_gabarit.fsh"
# dessins des skins (étape 2, 21/11) : hors des assets du jeu, envoyés par le serveur (docs/SKINS_PROTEGES.md)
DESSINS = MOD / "dessins"
CORE = DESSINS / "heralisz_camo" / "shaders" / "core"
# ancien fichier commun (avant le 24/12) : chaque programme est maintenant entier
ANCIEN_INCLUS = DESSINS / "minecraft"
JAVA = MOD / "src" / "commun" / "java" / "fr" / "heralisz" / "camo"
AVIS = "// fichier généré par outils/generer_camos.py depuis outils/%s (dossier du mod) : ne pas modifier ici\n"
# programmes des skins de couteaux par paliers, un par famille de styles (outils/skins_couteaux.py, FAMILLES)
PALIERS = range(120, 125)

# réglages posés par Minecraft ou par CamoRenderType : type, nombre, valeurs de départ
UNIFORMES = {
    "ModelViewMat": ("matrix4x4", 16, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]),
    "ProjMat": ("matrix4x4", 16, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]),
    "IViewRotMat": ("matrix3x3", 9, [1, 0, 0, 0, 1, 0, 0, 0, 1]),
    "ColorModulator": ("float", 4, [1, 1, 1, 1]),
    "Light0_Direction": ("float", 3, [0, 0, 0]),
    "Light1_Direction": ("float", 3, [0, 0, 0]),
    "FogStart": ("float", 1, [0]),
    "FogEnd": ("float", 1, [1]),
    "FogColor": ("float", 4, [0, 0, 0, 0]),
    "FogShape": ("int", 1, [0]),
    "CamoId": ("int", 1, [0]),
    "CamoParts": ("int", 1, [7]),
    "CamoTime": ("float", 1, [0]),
    "CamoUvRect": ("float", 4, [0, 0, 1, 1]),
    "CamoEtat": ("float", 2, [0, 1]),
    "CamoRepos": ("int", 1, [0]),
}


def sans_commentaires(t):
    t = re.sub(r"/\*.*?\*/", " ", t, flags=re.S)
    return re.sub(r"//[^\n]*", "", t)


def condition(expr, macros):
    """Valeur d'une condition de préprocesseur (CAMO_ID, FX_ID, defined, comparaisons, && || !)."""
    e = re.sub(r"defined\s*\(?\s*(\w+)\s*\)?", lambda m: "1" if m.group(1) in macros else "0", expr)
    e = re.sub(r"\b[A-Za-z_]\w*\b", lambda m: str(macros.get(m.group(0), 0) or 0), e)
    e = e.replace("&&", " and ").replace("||", " or ")
    e = re.sub(r"!(?!=)", " not ", e)
    if not re.fullmatch(r"[\d\s()<>=!+\-*/%andort]*", e):
        sys.exit("[camos] condition illisible : #if " + expr)
    return bool(eval(e, {"__builtins__": {}}))      # seulement des nombres et des opérateurs (vérifié juste au-dessus)


def choisir_branches(t, macros):
    """Résout les #if / #ifdef : ne garde que les branches de ce programme ; les #define utiles restent."""
    macros = dict(macros)
    pile, out = [], []                     # pile : [active, déjà prise, le parent est actif]
    for ligne in t.split("\n"):
        m = re.match(r"\s*#\s*(ifdef|ifndef|if|elif|else|endif|define|undef|version)\b\s*(.*)", ligne)
        actif = all(p[0] for p in pile)
        if not m or m.group(1) == "version":
            if actif:
                out.append(ligne)
            continue
        mot, reste = m.group(1), m.group(2).strip()
        if mot in ("if", "ifdef", "ifndef"):
            v = actif and (condition(reste, macros) if mot == "if" else (reste in macros) == (mot == "ifdef"))
            pile.append([v, v, actif])
        elif mot == "elif":
            p = pile[-1]
            v = p[2] and not p[1] and condition(reste, macros)
            p[0], p[1] = v, p[1] or v
        elif mot == "else":
            p = pile[-1]
            p[0], p[1] = p[2] and not p[1], True
        elif mot == "endif":
            pile.pop()
        elif actif and mot == "define":
            d = re.match(r"(\w+)(\([^)]*\))?\s*(.*)", reste)
            macros[d.group(1)] = int(d.group(3)) if re.fullmatch(r"\d+", d.group(3)) else 1
            if d.group(3):
                out.append(ligne)
        elif actif:
            macros.pop(reste, None)
    if pile:
        sys.exit("[camos] #if sans #endif")
    return "\n".join(out)


MOTS = re.compile(r"[A-Za-z_]\w*")


def morceaux(t):
    """Découpe le code en déclarations de premier niveau : [(noms déclarés, texte, est une fonction)]."""
    out, i, n = [], 0, len(t)
    while i < n:
        if t[i].isspace():
            i += 1
            continue
        if t[i] == "#":
            j = t.find("\n", i)
            j = n if j < 0 else j
            l = t[i:j]
            m = re.match(r"#\s*define\s+(\w+)", l)
            out.append(({m.group(1)} if m else set(), l.rstrip(), False))
            i = j
            continue
        j, prof = i, 0
        while j < n:                       # jusqu'au « ; » ou à la fin du corps d'une fonction
            c = t[j]
            if c in "({[":
                prof += 1
            elif c in ")}]":
                prof -= 1
                if c == "}" and prof == 0:
                    k = j + 1
                    while k < n and t[k].isspace():
                        k += 1
                    j = k if k < n and t[k] == ";" else j
                    break
            elif c == ";" and prof == 0:
                break
            j += 1
        s = t[i:j + 1]
        i = j + 1
        m = re.match(r"(?:(?:flat|const|highp|mediump|lowp)\s+)*[\w]+\s+(\w+)\s*\(([^;{}]*)\)\s*(\{|;)", s)
        if m:
            out.append(({m.group(1)}, s, True))
            continue
        # variables : « type a = ..., b = ..., c[5]; » (uniform, in, out, const, flat compris)
        corps = re.sub(r"^\s*(?:(?:uniform|in|out|flat|const|highp|mediump|lowp)\s+)*\w+\s+", "", s)
        noms, prof, debut = set(), 0, True
        for c in re.finditer(r"[(\[{]|[)\]}]|,|[A-Za-z_]\w*", corps):
            x = c.group(0)
            if x in "([{":
                prof += 1
            elif x in ")]}":
                prof -= 1
            elif x == ",":
                debut = debut or prof == 0
            elif debut and prof == 0:
                noms.add(x)
                debut = False
        out.append((noms, s, False))
    return out


def reduire(t):
    """Ne garde que ce que main() atteint (fonctions, variables, #define), dans l'ordre du gabarit."""
    ms = morceaux(t)
    par_nom = {}
    for k, (noms, _, _) in enumerate(ms):
        for x in noms:
            par_nom.setdefault(x, []).append(k)
    pris, pile = set(), list(par_nom.get("main", []))
    # sorties et précision : toujours gardées
    pile += [k for k, (_, s, f) in enumerate(ms) if not f and re.match(r"\s*(flat\s+)?out\s|\s*precision\s|\s*#(?!\s*define)", s)]
    while pile:
        k = pile.pop()
        if k in pris:
            continue
        pris.add(k)
        for x in set(MOTS.findall(ms[k][1])) - ms[k][0]:
            pile += par_nom.get(x, [])
    return "\n".join(s for k, (_, s, _) in enumerate(ms) if k in pris)


def propre(t):
    """Texte serré : ni fin de ligne vide, ni espaces en trop."""
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{2,}", "\n", t)
    return t.strip() + "\n"


def programme(gabarit, macros, avis):
    """Source d'un programme : #version, avis, puis le code réduit."""
    t = sans_commentaires(gabarit.replace("\r\n", "\n"))
    if not t.startswith("#version 150\n"):
        sys.exit("[camos] un gabarit doit commencer par « #version 150 »")
    imports = re.findall(r"#moj_import <[a-z_]+\.glsl>", t)
    t = re.sub(r"#moj_import <[a-z_]+\.glsl>", "", t[len("#version 150\n"):])
    t = re.sub(r"#define (CAMO_ID|FX_ID) @\w+@\n", "", t)
    tete = "".join("#define %s %d\n" % (k, v) for k, v in macros.items() if re.search(r"_ID$", k))
    corps = reduire(choisir_branches(t, macros))
    tete = "".join(l + "\n" for l in tete.splitlines() if re.search(r"\b%s\b" % l.split()[1], corps))
    return "#version 150\n" + avis + tete + "".join(i + "\n" for i in imports) + propre(corps)


def reglages(*sources):
    """(textures, uniformes) lus par un programme, dans un ordre fixe."""
    noms = []
    for s in sources:
        noms += re.findall(r"^\s*uniform\s+\w+\s+(\w+)\s*;", s, re.M)
    textures = sorted({n for n in noms if n.startswith("Sampler")})
    return textures, [n for n in UNIFORMES if n in noms]


def fiche(prog, sommets, textures, uniformes):
    """camo_<id>.json tel que Minecraft le lit."""
    d = {"blend": {"func": "add", "srcrgb": "srcalpha", "dstrgb": "1-srcalpha"},
         "vertex": "heralisz_camo:" + sommets, "fragment": "heralisz_camo:" + prog,
         "attributes": ["Position", "Color", "UV0", "UV1", "UV2", "Normal"],
         "samplers": [{"name": t} for t in textures],
         "uniforms": [{"name": u, "type": UNIFORMES[u][0], "count": UNIFORMES[u][1],
                       "values": [v if UNIFORMES[u][0] == "int" else float(v) for v in UNIFORMES[u][2]]} for u in uniformes]}
    lignes = json.dumps({k: v for k, v in d.items() if k not in ("samplers", "uniforms")}, indent=2)[:-2]
    lignes += ',\n  "samplers": [\n    ' + ",\n    ".join(json.dumps(x) for x in d["samplers"]) + "\n  ]"
    lignes += ',\n  "uniforms": [\n    ' + ",\n    ".join(json.dumps(x) for x in d["uniforms"]) + "\n  ]\n}\n"
    return lignes


def ecrire(cible, texte):
    """Écrit si le contenu change (LF comme le reste des sources, quel que soit le PC) ; vrai si écrit."""
    ancien = cible.read_bytes() if cible.exists() else None
    if ancien == texte.encode("utf-8"):
        return False
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_bytes(texte.encode("utf-8"))
    return True


def programmes():
    """Numéros des programmes camo_<id> : camos (Camo.java), finitions de couteaux (KnifeFinish.java), familles par paliers."""
    camos = {int(n) for n in re.findall(r'^\s+[A-Z_]+\("[a-z_0-9]+", (\d+), Tier\.', (JAVA / "Camo.java").read_text(encoding="utf-8"), re.M)}
    fins = (JAVA / "knife" / "KnifeFinish.java").read_text(encoding="utf-8")
    seules = {int(n) for n in re.findall(r'^\s+[A-Z_0-9]+\("[a-z_0-9]+", (\d+)\),?;?\s*$', fins, re.M)}
    if not camos or not seules:
        sys.exit("[camos] Camo.java ou KnifeFinish.java illisible")
    return sorted(camos | seules | set(PALIERS))


def main():
    gab = GABARIT.read_text(encoding="utf-8")
    gab_s = GABARIT_SOMMETS.read_text(encoding="utf-8")
    changes, voulus = 0, set()
    sommets = {"camo": programme(gab_s, {}, AVIS % GABARIT_SOMMETS.name)}
    for i in PALIERS:
        sommets["camo_%d" % i] = programme(gab_s, {"PALIERS": i}, AVIS % GABARIT_SOMMETS.name)
    for nom, t in sommets.items():
        changes += ecrire(CORE / (nom + ".vsh"), t)
        voulus.add(nom + ".vsh")
    ids = programmes()
    for i in ids:
        nom = "camo_%d" % i
        vs = nom if i in PALIERS else "camo"
        t = programme(gab, {"CAMO_ID": i}, AVIS % GABARIT.name)
        if not re.search(r"\bvec3 camo\(vec3 p\) \{", t):
            sys.exit("[camos] pas de dessin pour le camo %d dans %s" % (i, GABARIT.name))
        changes += ecrire(CORE / (nom + ".fsh"), t)
        changes += ecrire(CORE / (nom + ".json"), fiche(nom, vs, *reglages(sommets[vs], t)))
        voulus |= {nom + ".fsh", nom + ".json"}
    # effets 3D des skins : un programme par fx_<id>.json
    fx = GABARIT_FX.read_text(encoding="utf-8")
    ids_fx = sorted(int(m.group(1)) for f in CORE.iterdir() if (m := re.fullmatch(r"fx_(\d+)\.json", f.name)))
    for i in ids_fx:
        changes += ecrire(CORE / ("fx_%d.fsh" % i), programme(fx, {"FX_ID": i}, AVIS % GABARIT_FX.name))
    # programmes qui n'existent plus, ancien fichier commun
    for f in list(CORE.iterdir()):
        if re.fullmatch(r"camo\w*\.(vsh|fsh|json)", f.name) and f.name not in voulus:
            f.unlink()
            changes += 1
    if ANCIEN_INCLUS.exists():
        for f in sorted(ANCIEN_INCLUS.rglob("*"), reverse=True):
            f.unlink() if f.is_file() else f.rmdir()
        ANCIEN_INCLUS.rmdir()
        changes += 1
    poids = sum(f.stat().st_size for f in CORE.iterdir())
    print("[camos] %d programmes de camo, %d d'effets 3D, %d Ko, %d fichier(s) mis à jour" % (len(ids), len(ids_fx), poids // 1024, changes))


if __name__ == "__main__":
    main()
