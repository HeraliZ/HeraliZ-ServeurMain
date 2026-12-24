"""donnees_24_0640.js + la nouvelle île (ile24.js) -> donnees.js, puis la page site/index.html. python donnees25.py "<phrase des chiffres de l'île>"
Avant : ile24.py <dossier de photos> <carte.jpg>"""
import re, sys
from pathlib import Path
P = Path("@ATELIER@/page2"); t = (P / "donnees_24_0640.js").read_text(encoding="utf-8")
def bloc(nom):
    i = t.index("const %s=[" % nom); return i, t.index("];\n", i) + 3
def retirer(nom, titre):
    global t
    i, j = bloc(nom); a = t.index("\n ['%s'," % titre, i); assert a < j; b = t.index("\n", a + 1); t = t[:a] + t[b:]
def devant(nom, lignes):
    global t
    a = "const %s=[\n" % nom; assert t.count(a) == 1; t = t.replace(a, a + "".join(" %s,\n" % l for l in lignes))
def refaire(nom, lignes):
    global t
    i, j = bloc(nom); t = t[:i] + "const %s=[\n" % nom + "".join(" %s,\n" % l for l in lignes) + "];\n" + t[j:]
retirer("CHOIX", "Forêt : vraies feuilles et vraies branches"); retirer("CHOIX", "Villes, dedans et dehors")
devant("CHOIX", ["['La nouvelle île','À vous de dire','Elle remplace toute la carte de loot : les bases et le loot repartent de zéro, le spawn ne bouge pas. L’ancienne carte est mise de côté, on peut revenir en arrière. Tout est écrit par des programmes : un bâtiment, une route ou une forêt se change encore après.']",
                 "['Arbres de l’île','Conseil : oui','95 formes d’arbres modelés au lieu des cubes de feuilles. Mesuré : la même forêt se dessine 40 à 44 % plus vite qu’en cubes. Tous se coupent et repoussent.']",
                 "['Icône « micro coupé »','Conseil : la cacher aux ennemis','Un joueur qui coupe son micro porte une petite icône rouge au-dessus de la tête, visible par tous jusqu’à 48 blocs. Elle trahit quelqu’un qui se cache. Le réglage est prêt, il ne change rien tant que vous ne dites rien.']",
                 "['Vie et nourriture au volant','À vous de dire','Prêt, mais éteint : en conduisant, on ne voit pas sa vie, comme aujourd’hui. L’afficher coûte environ 1 ms par image sur ma machine d’essai, sans carte graphique. Je n’ai pas pu mesurer sur un vrai PC.']",
                 "['Essence','À vous de dire','Un véhicule trouvé roule 2 minutes 30, un jerrican donne 10 minutes. On en trouve très rarement, et aucun marchand n’en vend. Je peux en mettre plus dans les garages et stations-service, ou en vendre chez un marchand.']",
                 "['Voir plus loin','À vous de dire','Vous aviez choisi une vue de 8. En vérité, tout le monde voit à 6, soit 96 blocs : un autre réglage la bloquait. À 8, on voit à 128 blocs, mais chaque image demande environ 16 % de travail en plus. Tout est prêt, je laisse à 6 tant que vous ne dites rien.']"])
refaire("OUVRIR", ["['Vous dites oui','Je mets en ligne le serveur et le site, puis je remplace la carte : environ une heure, avec deux redémarrages. Je relis ensuite les journaux. Le serveur reste fermé.']",
 "['Vous visitez l’île','Promenez-vous, notez ce qui ne vous plaît pas, avec l’endroit (touche M). Je corrige et je refabrique l’île.']",
 "['20 minutes d’essai, avec un compte neuf et sans droits','Arriver, trouver du loot, ouvrir une salle à carte, créer un clan, poser l’armoire et quelques pièces, tirer, mourir une fois, revenir, s’extraire.']",
 "['La caisse de Noël','Elle n’est posée nulle part : sans elle, les clés de Noël ne servent à rien. Tapez /heraliz givecrate votre_pseudo noel, puis posez-la au spawn.']",
 "['Le Bâtisseur','S’il n’a pas d’apparence, mettez-vous devant lui et tapez /pnj apparence batisseur moi : il prend la vôtre.']",
 "['Un vote sur chaque site de vote','Les hérals et les PB doivent arriver en jeu.']",
 "['Une sauvegarde sur le panneau de l’hébergeur','Juste avant la remise à zéro.']",
 "['La remise à zéro','/wipe reouverture, puis les deux codes affichés. Les PB, les grades, les clés de vote et les clés achetées sont gardés.']",
 "['L’ouverture','/whitelist off. Après ça, je ne touche plus à rien sans votre accord.']"])
for l in ("Arbres de la carte, même endroit et même partie",):
    try: retirer("FPS", l)
    except Exception as e: print("pas trouvé :", l)
for l in ("Conteneurs de loot, vus de loin",):
    try: retirer("FPS", l)
    except Exception as e: print("pas trouvé :", l)
devant("FPS", ["['Toute la carte : onze endroits, même machine, même trajet','Carte en ligne aujourd’hui : 57 ms par image en moyenne','Nouvelle île : 40 ms. Plus fluide aux onze endroits, de 9 % au bord d’une rivière à 45 % en grande ville. Refait avec la même brume des deux côtés : même résultat.']",
 "['Meubles, conteneurs et véhicules vus de loin','Toujours dessinés en entier','Version allégée au-delà de 40 blocs, invisible à l’œil : en ville, 47 000 faces au lieu de 300 000.']",
 "['Calques invisibles, chez tout le monde','Quatre écrans entiers repeints pour rien à chaque image','Plus aucun. Environ un quart de temps en moins par image, et la même image au point près.']",
 "['Conteneurs de loot','246 objets, 184 599 faces','Tous refaits : 15 559 faces.']"])
devant("FPS", ["['Foule au spawn, 60 joueurs en tenue complète','66 ms par image','51 ms par image. À 100 joueurs : 57 ms au lieu de 86.']"])
devant("ECRANS", ["['Au volant','tableau','Vitesse, essence, état du véhicule et places, dans le style des autres écrans. Lisible la nuit et dans la neige.']"])
OKS = [l for l in (P / "ok25.txt").read_text(encoding="utf-8").splitlines() if l.strip()] if (P / "ok25.txt").exists() else []
devant("OK", ["'%s'" % l.replace("'", "’") for l in OKS])
devant("NON", ["'Aucun humain n’a encore marché sur la nouvelle île. Tout ce que je sais vient d’un joueur automatique, de photos et de mesures.'"])
t += (P / "ile24.js").read_text(encoding="utf-8")
import json, zipfile
LOT = Path("/home/user/HeraliZ-ServeurMain/serveur/commandes/ile_24dec.txt")
if LOT.exists(): lot = LOT.read_text(encoding="utf-8")
else:
    z = zipfile.ZipFile("@ATELIER@/casino_tables/ile_lue/carte_ile_1316.zip"); lot = z.read([n for n in z.namelist() if n.endswith("ile_24dec.txt")][0]).decode("utf-8")
W = re.findall(r"(?m)^warp nom (\S+) (.+)$", lot); print(len(W), "téléportations")
t += "const WARPS=%s;\n" % json.dumps([[b.strip(), a] for a, b in W], ensure_ascii=False)
(P / "donnees.js").write_text(t, encoding="utf-8")
m = (P / "modele25.html").read_text(encoding="utf-8").replace("__FAITS__", sys.argv[1])
m = m.replace("__NOTEFPS__", "Relevés dans le vrai jeu, sur une machine de test lente et sans carte graphique : c’est l’écart qui compte, il sera plus petit sur un bon PC. À 144 images par seconde, le plafond du serveur, une image dure 6,9 ms.")
m = m.replace("__BIAIS__", (P / "biais.svg").read_text(encoding="utf-8"))
h = m.replace("__DONNEES__", t); (P / "site/index.html").write_text(h, encoding="utf-8")
v = {"ile_carte.jpg"}
for k in re.findall(r"^ \['[^']*(?:’[^']*)*','([^']+)'", t, re.M):
    if k[0] == ">": v |= {k[1:] + ".jpg", k[1:] + ".mp4"}; continue
    if re.fullmatch(r"=?[a-z_0-9]+", k): v |= {k[1:] + ".jpg"} if k[0] == "=" else {k + "_avant.jpg", k + "_apres.jpg"}
print(len(h.encode()), "octets ; restes :", re.findall(r"__[A-Z]+__", h), "; images qui manquent :", sorted(x for x in v if not (P / "site/img" / x).exists()))
