import sys
from voir import *
import catalogue, monter
def vues(nom, sortie, etat="arret", taille=(790, 560), brouillon=False):
    ob = catalogue.faire(nom)
    mm = monter.Monte(ob)
    els = mm.elements(etat)
    n, f = monter.controler(els, nom)
    print(nom, "densité", mm.D, f"rempli {mm.remplissage:.0%}", "faces", f, "confondues", n)
    ap = maille_elements(els, mm.tex)
    av = L.modele("heraliz_quetes:block/" + nom)
    print("faces avant", len(av), "après", len(ap))
    pv = [((-14, 34, -44), (16.5, 10.5, 7), 34), ((42, 34, -44), (16, 10.5, 7), 34), ((16, 20, -46), (16, 11.5, 7), 33), ((50, 34, 52), (16, 10, 8), 33)]
    fond = decor(-96, 128, -96, 128, teinte=HERBE)
    cases = []
    for o, c, ch in pv:
        for t, m in (("AVANT", av), ("APRÈS", ap)):
            cases.append((t, vue([fond, m], o, c, taille, ch, 3)))
    im = planche(cases, 2, taille, None, nom, texte=18)
    im.save(sortie)
if __name__ == "__main__":
    vues(sys.argv[1], sys.argv[2], *(sys.argv[3:4]))
