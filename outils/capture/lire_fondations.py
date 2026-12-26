"""Résultat de ci_vie_9_fondations.json : à chaque zone d'arrivée, combien d'essais pour la première fondation et combien posées sur quatre.

    python outils/capture/lire_fondations.py <journal de la tâche ou client_journal.txt> [autres parties…]"""
import re
import sys

vu, ordre, essais, refus = {}, [], {}, {}
for l in (l for f in sys.argv[1:] for l in open(f, encoding="utf-8", errors="replace")):
    m = re.search(r"pieces (\w+) (avant|essai|voisine|BILAN) ?(\d?)(?: avant)? : (\{.*?\}) ; plan : (.*?) ; fant", l)
    if not m:
        continue
    nom, quoi, k, pieces, plan = m.groups()
    n = sum(int(x) for x in re.findall(r"FOUNDATION[^=]*=(\d+)", pieces))
    if nom not in ordre:
        ordre.append(nom)
    if quoi == "essai" and n and nom not in essais:
        essais[nom] = int(k)
    if (quoi == "voisine" or quoi == "avant" and nom not in essais) and "OK" not in plan and "VALID" not in plan:   # une fois la première posée, les autres essais ne comptent plus
        refus.setdefault(nom, []).append("%s %s : %s" % (quoi, k, plan))
    if quoi == "BILAN":
        vu[nom] = n
print("| arrivée | première fondation | posées sur 4 | refus dits au joueur |\n|---|---|---|---|")
for n in ordre:
    print("| %s | %s | %d | %s |" % (n, "essai %d" % essais[n] if n in essais else "aucune", vu.get(n, 0), " ; ".join(refus.get(n, []))[:200]))
f = [n for n in ordre if n in vu]
if f:
    print("\n%d arrivées : première du premier coup %d %%, quatre de suite %d %%, %d fondations sur %d" % (
        len(f), round(100 * sum(essais.get(n) == 1 for n in f) / len(f)), round(100 * sum(vu[n] >= 4 for n in f) / len(f)), sum(min(4, vu[n]) for n in f), 4 * len(f)))
