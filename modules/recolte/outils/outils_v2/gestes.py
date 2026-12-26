#!/usr/bin/env python3
"""Écrit les clés des gestes des trois outils à la première personne dans GestesOutils.java, entre les repères <clés>. C'est ici qu'on règle
un geste.

La prise : main gauche au bout du manche, main droite sous la tête (elle glisse vers la tête à l'armé, contre la gauche à la frappe).
Une clé se pose avec des places À L'ÉCRAN, plus parlantes que des mètres : g(x, y, d) est le point vu en (x, y), de -1 à 1 depuis le centre
de l'image (16/9), à d mètres de l'œil. Deux façons de l'écrire :
    k(temps, main gauche, sens du manche, côté qui frappe, main droite, élan[, élan après])
    q(temps, main gauche, main droite, élan[, élan après]) : le bout qui frappe est posé pile sur le viseur
« main droite » : 0, contre la gauche ; 1, comme au repos ; 2, au plus près de la tête (armé). « élan » : 1, on passe sans s'arrêter ; 0, la
pose est tenue ; un « élan après » différent est un choc. Les coudes ont leurs propres clés (droit x, y, z, gauche x, y, z, en mètres) : ils
restent hors de l'image et orientent les avant-bras.

usage : python gestes.py [--vers GestesOutils.java]
Contrôler ensuite : l'impact reste à 6 ticks (0,3 s), règle du jeu."""
import sys
from pathlib import Path

import numpy as np

JAVA = Path(__file__).resolve().parents[2] / "src/client/java/fr/heraliz/recolte/client/enmain/GestesOutils.java"
T35, ASP = np.tan(np.radians(35)), 16 / 9
TAILLE = 1.25          # GestesOutils.TAILLE
# bout qui frappe : hauteur sur le manche, écart du manche (m) ; lame de la hache, pointe de la pioche, lame et pic de la hache-pioche
BOUT = {"hache": (0.667, 0.143), "pioche": (0.767, 0.280), "hache_pioche": (0.740, 0.118), "pic": (0.669, 0.235)}


def N(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def g(x, y, d):
    """Point vu en (x, y) à l'écran, à d mètres (champ de la main de Minecraft : 70 degrés)."""
    return np.array([x * T35 * ASP * d, y * T35 * d, -d])


def vers(G, T, bas, bout, roulis=0.0, haut=(0, 1, 0)):
    """Sens du manche et côté qui frappe pour que, main gauche en G, le bout soit sur la ligne G-T ; roulis (degrés) autour de cette ligne."""
    a, b = (bout[0] - bas) * TAILLE, bout[1] * TAILLE
    L = np.hypot(a, b)
    e = N(np.asarray(T, float) - G)
    h = np.asarray(haut, float)
    n = N(h - (h @ e) * e)
    c, s = np.cos(np.radians(roulis)), np.sin(np.radians(roulis))
    n = n * c + np.cross(e, n) * s
    return (a * e + b * n) / L, (b * e - a * n) / L


def nb(x):
    if abs(x) < 5e-4:
        return "0"
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return s if s in ("1", "-1") else s + "F"


def mir(l):
    """Les mêmes clés, de l'autre côté."""
    return [[c[0], -c[1], c[2], c[3], -c[4], c[5], c[6], -c[7], c[8], c[9], *c[10:]] for c in l]


class O:
    """Un outil : prises (m depuis le bas du manche : main gauche, main droite au repos, à l'armé, mains serrées) et bout qui frappe."""

    def __init__(s, bas, haut, arme, serre, bout):
        s.bas, s.haut, s.arme, s.serre, s.bout = bas, haut, arme, serre, bout

    def h(s, x):
        return s.serre + (s.haut - s.serre) * x if x <= 1 else s.haut + (s.arme - s.haut) * (x - 1)

    def v(s, G, x=0.0, y=0.0):
        """Point de l'écran (x, y) à portée du bout qui frappe quand la main gauche est en G."""
        G = np.asarray(G, float)
        L = np.hypot((s.bout[0] - s.bas) * TAILLE, s.bout[1] * TAILLE)
        u = np.array([x * T35 * ASP, y * T35, -1.0])
        a, b, c = u @ u, -2 * u @ G, G @ G - L * L
        return u * ((-b + np.sqrt(b * b - 4 * a * c)) / (2 * a))

    def k(s, t, G, d, f, x, *e):
        G, d, f = np.asarray(G, float), N(d), np.asarray(f, float)
        f = N(f - (f @ d) * d)
        return [t, *G, *d, *f, s.bas, s.h(x), *e]

    def p(s, t, G, T, x, *e, r=0.0):
        d, f = vers(np.asarray(G, float), np.asarray(T, float), s.bas, s.bout, r)
        return [t, *np.asarray(G, float), *d, *f, s.bas, s.h(x), *e]


def inspecter(o,R,z,fin,D,F,x0):
    """L'outil est présenté de près, penché vers la lumière, retourné entre les paumes (l'autre joue), puis revient."""
    d=N((.88,.47,-.06)); f0=N(np.array((-.46,.88,0))-(np.array((-.46,.88,0))@d)*d); f1=np.cross(d,f0)
    def q(t,phi,x,y,h,*e):
        a=np.radians(phi); return o.k(t,g(x,y,z),d,np.cos(a)*f0+np.sin(a)*f1,h,*e)
    s=fin/4.1
    return [R(0),q(.42*s,-12,-.17,-.60,1,.35),q(1.0*s,14,-.165,-.585,1,.5),q(1.55*s,-10,-.17,-.60,1.1,.3),q(1.72*s,-20,-.172,-.61,1.2,.1),q(1.90*s,60,-.165,-.585,1.25,1),q(2.06*s,140,-.165,-.585,1.2,1),
     q(2.22*s,188,-.17,-.60,1.05,.4),q(2.45*s,178,-.17,-.605,1,.3),q(2.95*s,200,-.165,-.59,1,.4),q(3.22*s,190,-.165,-.61,1,.6),o.k(3.66*s,g(x0-.006,-.685,R(0)[3]/-1.0),D,F,1,.5),o.k(3.86*s,g(x0,-.65,R(0)[3]/-1.0),D,F,1,.3),R(fin)]
C={}
CR=(.70,-.86,-.02, .02,-1.05,-.05)
# ------------------------------------------------------------------ pioche
CF=(.94,-.62,-.12, -.56,-.70,-.10)
def pioche(o,R,pre,f1=None):
    k,p,v=o.k,o.p,o.v; Y=-.019
    def q(t,G,x,*e,r=0,X=0,Y=Y): return p(t,G,v(G,X,Y),x,*e,r=r)
    def choc(x,r=0):
        return [q(.318,g(x+.003,-.888,.66),0,0,1,r=r),q(.346,g(x-.002,-.842,.66),0,.1,r=r),q(.374,g(x,-.866,.66),0,.1,r=r),q(.402,g(x,-.86,.66),0,0,r=r),
         q(.465,g(x+.015,-.80,.62),.1,.7,r=r,X=.02,Y=.17),k(.60,g(.12,-.71,.71),(.36,.90,-.26),(-.33,-.12,-.94),.55,1)]
    vide=[k(.345,g(.16,-1.0,.68),(-.16,.30,-.94),(-.02,-.95,-.30),0,1),k(.42,g(.10,-1.14,.70),(-.22,-.34,-.91),(.02,-.93,.36),0,.6),k(.53,g(.06,-1.18,.72),(-.20,-.46,-.865),(0,-.88,.47),.03,.15),
     k(.74,g(.02,-.96,.80),(.36,.72,-.60),(-.38,-.40,-.83),.55,1)]
    C[pre+"1"]=[R(0),k(.07,g(.10,-.63,.80),(.64,.76,.04),f1 or (-.32,.24,-.92),1.5,1),k(.155,g(.22,-.62,.79),(.48,.85,.21),(-.06,.20,-.98),2,.25),
     k(.225,g(.25,-.62,.73),(.28,.94,-.12),(-.05,-.12,-.99),1.25,1),k(.268,g(.235,-.72,.68),(.05,.90,-.43),(-.05,-.42,-.90),.55,1.1),q(.30,g(.20,-.86,.66),0,1.25,0)]
    C[pre+"1_TOUCHE"]=choc(.20); C[pre+"_VIDE"]=vide
    C[pre+"2"]=[R(0),k(.07,g(.06,-.63,.80),(.60,.80,.05),f1 or (-.36,.20,-.92),1.5,1),k(.16,g(.12,-.62,.79),(.34,.92,.22),(-.04,.22,-.98),2,.25),
     k(.228,g(.14,-.62,.74),(.19,.975,-.12),(0,-.12,-.99),1.25,1),k(.27,g(.145,-.73,.68),(.02,.90,-.43),(.02,-.43,-.90),.55,1.1),q(.30,g(.12,-.86,.66),0,1.25,0,r=-6)]
    C[pre+"2_TOUCHE"]=choc(.12,-6)
o=O(.18,.49,.62,.335,BOUT["pioche"]); k=o.k
# au repos, le fer reste sous le panneau de quête (en haut à droite de l'écran)
D,F=(.835,.55,-.02),(-.40,.50,-.77)
R=lambda t:k(t,g(-.10,-.665,.82),D,F,1,0)
pioche(o,R,"P")
fin=[k(.80,g(-.094,-.69,.82),(.848,.53,0),(-.40,.52,-.75),1,.35),R(1.02),R(1.2)]; finv=[k(.93,g(-.096,-.685,.82),(.843,.54,-.01),(-.40,.51,-.76),1,.4),R(1.10),R(1.2)]
for n in("P1_TOUCHE","P2_TOUCHE"): C[n]+=fin
C["P_VIDE"]+=finv
C["P_REPOS"]=[R(0)[:-1]]; C["P_COURSE"]=[k(0,g(-.06,-1.02,.80),(.88,.46,.10),(-.20,.60,-.77),1)]
C["P_SORTIE"]=[k(0,g(.05,-1.60,.74),(.90,.30,.30),(-.2,.7,-.68),1,0),k(.20,g(-.06,-.92,.80),(.83,.53,.10),(-.38,.60,-.70),1,1),k(.36,g(-.10,-.63,.82),(.822,.57,-.03),(-.40,.48,-.78),1,.2),R(.60)]
C["P_RANGE"]=[R(0),k(.15,g(.08,-1.65,.76),(.92,.28,.25),(-.2,.7,-.68),1,.8)]
C["P_INSPECTE"]=inspecter(o,R,.74,4.4,D,F,-.10)
def coudes(n,a,f,fv):
    C[n]=[[0,*CR,0],[.07,*a[0],1],[.155,*a[1],.6],[.225,*a[2],.8],[.30,*f,.2],[.47,*f,.2],[.72,*a[3],1],[.98,*CR,0]]
    C[n+"_VIDE"]=[[0,*CR,0],[.07,*a[0],1],[.155,*a[1],.6],[.225,*a[2],.8],[.30,*f,.6],[.45,*fv,.2],[.60,*fv,.3],[.82,.73,-.86,-.03,-.10,-1.02,-.05,.8],[1.02,*CR,0]]
coudes("P_COUDES",[(.88,-.72,-.05,-.15,-.98,-.05),(1.10,-.52,.02,-.36,-.80,-.05),(1.06,-.56,-.02,-.50,-.70,-.08),(.78,-.80,-.05,-.20,-.95,-.06)],CF,(.80,-.91,-.05,-.46,-.97,-.06))
C["COUDES_REPOS"]=[[0,*CR]]
# ------------------------------------------------------------------ hache
def hache(o,R,pre,D,F,x0,z0=.72):
    k,p,v=o.k,o.p,o.v; r1=40
    ga=lambda dx=0,dy=0,z=.60:g(.32+dx,-.80+dy,z)
    def q(t,G,x,*e,X=-.01,Y=-.01): return p(t,G,v(G,X,Y),x,*e,r=r1)
    C[pre+"1"]=[R(0),k(.07,g(.12,-.62,.73),(.67,.73,.16),(-.52,.36,-.77),1.5,1),k(.155,g(.26,-.58,.74),(.58,.76,.30),(-.35,.10,-.93),2,.25),
     k(.225,g(.31,-.56,.69),(.34,.90,-.16),(-.60,.06,-.80),1.3,1),k(.268,g(.33,-.68,.64),(.05,.86,-.50),(-.62,-.30,-.70),.6,1.1),q(.30,ga(),0,1.25,0)]
    C[pre+"1_TOUCHE"]=[q(.318,ga(.004,-.025),0,0,1,Y=-.022),q(.35,ga(-.002,.012),0,.1),q(.42,ga(),0,0),q(.475,ga(.02,-.10,.58),.05,.6,X=.0,Y=-.015),
     q(.535,ga(.03,.03,.56),.15,1,X=.11,Y=.06),k(.67,g(.18,-.70,.68),(.52,.84,-.12),(-.72,.36,-.60),.6,1),k(.83,g(x0+.005,-.69,z0),(D[0]+.02,D[1]-.02,D[2]+.02),F,1,.35),R(1.04),R(1.2)]
    C[pre+"1_VIDE"]=[k(.345,g(.22,-.90,.63),(-.45,.42,-.79),(-.48,-.84,-.20),0,1),k(.42,g(.04,-1.04,.66),(-.80,-.10,-.59),(-.12,-.97,.20),0,.6),k(.53,g(-.06,-1.08,.68),(-.86,-.26,-.44),(.05,-.93,.36),.03,.15),
     k(.75,g(-.02,-.92,.71),(.12,.86,-.50),(-.74,-.26,-.62),.5,1),k(.94,g(x0,-.68,z0),(D[0]-.01,D[1]+.01,D[2]-.02),F,1,.4),R(1.12),R(1.2)]
    m=lambda c:mir([c])[0]
    C[pre+"2"]=[R(0),k(.075,g(-.12,-.76,.74),(.34,.93,.12),(-.34,.10,-.93),1.4,1),k(.16,g(-.32,-.84,.74),(-.42,.86,.28),(.30,.16,-.94),1.7,.25),
     m(k(.228,g(.35,-.78,.69),(.36,.91,-.16),(-.62,.06,-.78),1.2,1)),m(k(.27,g(.34,-.78,.64),(.07,.86,-.50),(-.62,-.30,-.70),.6,1.1)),m(q(.30,ga(),0,1.25,0))]
    C[pre+"2_TOUCHE"]=mir(C[pre+"1_TOUCHE"][:5])+[k(.68,g(-.08,-.90,.70),(.18,.96,-.20),(-.42,.02,-.90),.6,1),k(.85,g(x0-.005,-.68,z0),(D[0]+.02,D[1]-.02,D[2]+.02),F,1,.35),R(1.06),R(1.2)]
    C[pre+"2_VIDE"]=mir(C[pre+"1_VIDE"][:3])+[k(.76,g(.10,-.92,.71),(.62,.62,-.48),(-.20,-.52,-.83),.5,1),k(.95,g(x0,-.68,z0),(D[0]+.02,D[1]-.02,D[2]+.02),F,1,.4),R(1.12),R(1.2)]
    C[pre+"_REPOS"]=[R(0)[:-1]]; C[pre+"_COURSE"]=[k(0,g(-.04,-1.0,z0),(.86,.50,.10),(-.45,.70,-.55),1)]
    C[pre+"_SORTIE"]=[k(0,g(.06,-1.62,.70),(.90,.30,.30),(-.35,.8,-.45),1,0),k(.19,g(.03,-.92,.71),(.76,.62,.14),(-.60,.68,-.42),1,1),k(.34,g(x0,-.62,z0),(D[0]-.02,D[1]+.02,D[2]),F,1,.2),R(.56)]
    C[pre+"_RANGE"]=[R(0),k(.15,g(.08,-1.65,.70),(.92,.28,.25),(-.35,.8,-.45),1,.8)]
    C[pre+"_INSPECTE"]=inspecter(o,R,.66,4.1,D,F,x0)
o=O(.17,.42,.51,.31,BOUT["hache"]); DH,FH=(.80,.595,.08),(-.56,.70,-.44)
RH=lambda t:o.k(t,g(-.07,-.665,.72),DH,FH,1,0)
hache(o,RH,"H",DH,FH,-.07)
coudes("H1_COUDES",[(.88,-.72,-.05,-.15,-.98,-.05),(1.10,-.50,-.12,-.36,-.80,-.05),(1.06,-.54,-.12,-.48,-.70,-.08),(.80,-.80,-.05,-.18,-.95,-.06)],(.96,-.58,-.12,-.46,-.76,-.08),(.80,-.90,-.05,-.60,-.95,-.05))
coudes("H2_COUDES",[(.52,-1.0,-.08,-.24,-1.0,-.05),(.28,-1.08,-.15,-.70,-.95,-.06),(.28,-1.05,-.15,-.86,-.80,-.08),(.56,-.98,-.06,-.26,-.98,-.06)],(.34,-1.02,-.15,-.92,-.62,-.10),(.60,-.98,-.06,-.40,-1.0,-.05))
# ------------------------------------------------------------------ hache-pioche : lame comme la hache ; côté pic, elle se retourne entre les mains
o=O(.18,.46,.565,.335,BOUT["hache_pioche"]); zl=.77
RL=lambda t:o.k(t,g(-.09,-.67,zl),DH,FH,1,0)
hache(o,RL,"L",DH,FH,-.09,zl)
o2=O(.18,.46,.565,.335,BOUT["pic"]); FP=tuple(-x for x in FH)
RP=lambda t:o2.k(t,g(-.09,-.67,zl),DH,FP,1,0)
pioche(o2,RP,"LP",(.45,-.45,-.77))
for n in("LP1_TOUCHE","LP2_TOUCHE"): C[n]+=[o2.k(.80,g(-.084,-.695,zl),(.815,.575,.10),FP,1,.35),RP(1.02),RP(1.2)]
C["LP_VIDE"]+=[o2.k(.93,g(-.086,-.69,zl),(.81,.58,.09),FP,1,.4),RP(1.10),RP(1.2)]
def ecrire(java):
    s = []
    for n, l in C.items():
        s.append("    private static final float[][] %s = {\n%s};" % (n, ",\n".join("            {" + ", ".join(nb(x) for x in c) + "}" for c in l)))
    t = Path(java).read_text(encoding="utf-8")
    a, b = "    // <clés>\n", "    // </clés>\n"
    i, j = t.index(a) + len(a), t.index(b)
    Path(java).write_bytes((t[:i] + "\n".join(s) + "\n" + t[j:]).encode("utf-8"))


if __name__ == "__main__":
    ecrire(sys.argv[sys.argv.index("--vers") + 1] if "--vers" in sys.argv else JAVA)
