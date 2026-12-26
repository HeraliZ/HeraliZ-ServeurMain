"""Fabrique le correctif des pièces manquantes (dix tenues à huit pièces) : catalogue, équilibrage, raretés, noms, étiquettes, et le dossier d'assets. Rien n'est écrit dans le dépôt."""
import json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image
from detacher import teindre
D = Path("DEPOT"); C = Path("TRAVAIL/armures/code/3"); SORT = Path("TRAVAIL/armures/dix/assets/heraliz_armory"); EQ = "modules/equipement/"
ORDRE = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet")
# (tenue, pièce, durabilité = même pièce d'une tenue de même niveau, noms fr / en / ru, source de l'icône, teinte)
N = [("citadin", "vest", 160, "Gilet matelassé bleu nuit", "Midnight blue quilted vest", "Тёмно-синий стёганый жилет", "sentinelle_vest", "#323b49"),
     ("citadin", "hands", 100, "Mitaines brunes effilochées", "Frayed brown fingerless gloves", "Потрёпанные коричневые митенки", "rescape_hands", "#4a3a2c"),
     ("citadin", "knees", 110, "Genouillères de toile de jean", "Denim kneepads", "Джинсовые наколенники", "nomade_knees", "#2f3d52"),
     ("ranger", "hands", 150, "Gants de cuir du garde", "Ranger's leather gloves", "Кожаные перчатки егеря", "woodland_hands", "#4c3422"),
     ("ranger", "knees", 160, "Genouillères de cuir du garde", "Ranger's leather kneepads", "Кожаные наколенники егеря", "nomade_knees", "#3f2d1e"),
     ("gardien", "face", 150, "Cagoule de service bleu nuit", "Midnight blue duty balaclava", "Тёмно-синяя служебная балаклава", "titan_face", "#1c212b"),
     ("siberie", "face", 200, "Bandana du Trappeur", "Trapper's bandana", "Бандана зверолова", "woodland_face", None),
     ("vipere", "face", 200, "Chèche Dune", "Dune shemagh", "Шемаг «Дюна»", "scorpion_face", "#75684f"),
     ("belier", "knees", 300, "Genouillères d'intervention", "Assault kneepads", "Штурмовые наколенники", "contrat_knees", None),
     ("blizzard", "knees", 300, "Genouillères Verglas", "Black-ice kneepads", "Наколенники «Гололёд»", "contrat_knees", "#b9bec2"),
     ("mastodonte", "face", 360, "Cagoule ignifugée de brèche", "Breaching flame-retardant balaclava", "Огнеупорная балаклава подрывника", "titan_face", "#3d4530")]
CURIO = dict(face="mask", vest="belt", hands="hands", knees="knees")
FICH = [EQ + "src/commun/java/fr/heraliz/armory/armor/" + f for f in ("ArmorCatalog.java", "SuitCatalog.java", "GearCatalog.java")] + [EQ + f"src/client/resources/assets/heraliz_armory/lang/{l}.json" for l in ("fr_fr", "en_us", "ru_ru")] + [EQ + f"src/serveur/resources/data/curios/tags/items/{c}.json" for c in ("mask", "belt", "hands", "knees")] + ["serveur/config/heraliz_loot/raretes.json", "modules/pnj/src/serveur/resources/data/heraliz_quetes/tags/items/rachat_armures.json", EQ + "outils/equilibrage_armures.py"]
def lire(p): return p.read_bytes().decode("utf-8")
def ecrire(p, t): p.write_bytes(t.encode("utf-8"))
def main():
    for s in ("a", "b"):
        shutil.rmtree(C / s, ignore_errors=True)
        for f in FICH: (C / s / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(D / f, C / s / f)
    B = C / "b"; cat = B / FICH[0]; L = lire(cat).split("\n"); rang = lambda l: ORDRE.index(re.search(r'", "([a-z]+)"', l).group(1))
    for t, p, dur, *_ in N:
        ix = [i for i, l in enumerate(L) if f'PieceDef("{t}", ' in l]; pal = re.search(r'", (\d+), ', L[ix[0]]).group(1); k = max([i for i in ix if rang(L[i]) < ORDRE.index(p)], default=ix[0] - 1); L.insert(k + 1, f'            new PieceDef("{t}", "{p}", {pal}, {dur}, 0, 0, 0, 0, 0.0f, 0, false, false),')
    ecrire(cat, "\n".join(L)); print(subprocess.run([sys.executable, "-B", str(B / FICH[-1])], capture_output=True, text=True).stdout.strip())
    for i, l in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = B / FICH[3 + i]; L = lire(f).split("\n")
        for t, p, _, *noms in N:
            ix = {re.search(rf'{t}_([a-z]+)"', x).group(1): j for j, x in enumerate(L) if re.search(rf'"item\.heraliz_armory\.{t}_[a-z]+"', x)}; k = max(j for q, j in ix.items() if ORDRE.index(q) < ORDRE.index(p)); ind = re.match(r"\s*", L[k]).group(0); assert L[k].rstrip().endswith(","); L.insert(k + 1, f'{ind}"item.heraliz_armory.{t}_{p}": {json.dumps(noms[i], ensure_ascii=False)},')
        ecrire(f, "\n".join(L)); json.loads(lire(f))
    ens = re.findall(r'SetDef\("([a-z_]+)"', lire(D / EQ / "src/commun/java/fr/heraliz/armory/armor/SetCatalog.java"))
    for c in ("mask", "belt", "hands", "knees"):
        f = B / (EQ + f"src/serveur/resources/data/curios/tags/items/{c}.json"); L = lire(f).split("\n")
        for t, p, *_ in N:
            if CURIO[p] != c: continue
            av = [j for j, x in enumerate(L) if (m := re.search(r'"heraliz_armory:([a-z_]+)_' + p + '"', x)) and m.group(1) in ens and ens.index(m.group(1)) < ens.index(t)]; k = max(av) if av else next(j for j, x in enumerate(L) if '"values"' in x); L.insert(k + 1, f'    "heraliz_armory:{t}_{p}",')
        ecrire(f, "\n".join(L)); json.loads(lire(f))
    f = B / FICH[-2]; T = lire(f); nl = "\r\n" if "\r\n" in T else "\n"; ids = [x["id"] for x in json.loads(T)["values"]]; tri = ids == sorted(ids)
    for i_ in sorted(f"heraliz_armory:{t}_{p}" for t, p, *_ in N):          # même écriture que le fichier, à sa place alphabétique
        L = T.split(nl); k = next(j for j, x in enumerate(L) if (m := re.search(r'"id": "([^"]+)"', x)) and m.group(1) > i_) - 1; ouvre = re.match(r"\s*", L[k]).group(0); mod = L[k:k + 4]; L[k:k] = [mod[0], re.sub(r'"id": "[^"]+"', f'"id": "{i_}"', mod[1]), mod[2], mod[3] if mod[3].rstrip().endswith(",") else mod[3] + ","]; T = nl.join(L)
    ecrire(f, T); assert sorted(ids + [f"heraliz_armory:{t}_{p}" for t, p, *_ in N]) == [x["id"] for x in json.loads(T)["values"]]; print("rachat trié :", tri)
    # icônes 32 x 32 : celles de la pièce d'origine, recolorées ; modèles d'objet
    ic, mo_ = SORT / "textures/item", SORT / "models/item"; ic.mkdir(parents=True, exist_ok=True); mo_.mkdir(parents=True, exist_ok=True); A = D / EQ / "src/client/resources/assets/heraliz_armory"
    for t, p, _, _, _, _, src, c in N:
        im = Image.open(A / f"textures/item/{src}.png").convert("RGBA"); (teindre(im, c, contraste=.75 if t == "blizzard" else .9) if c else im).save(ic / f"{t}_{p}.png", optimize=True); ecrire(mo_ / f"{t}_{p}.json", lire(A / f"models/item/{src}.json").replace(src, f"{t}_{p}"))
    r = subprocess.run(["diff", "-ruN", "a", "b"], cwd=C, capture_output=True).stdout; (C.parents[1] / "03_pieces_manquantes.patch").write_bytes(r); print(r.count(b"\n"), "lignes")
if __name__ == "__main__": main()
