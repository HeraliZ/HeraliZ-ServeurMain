#!/usr/bin/env python3
"""Écrit les clés du corps vu des autres dans PoseCorps.java, entre les repères <clés>. On donne pour chaque instant l'outil (sens du manche
et côté qui frappe, vus du joueur : à droite, en haut, devant), le buste et le bras droit voulus ; le calcul ajuste bras et buste au plus
près pour que la main gauche soit SUR le manche (il affiche l'écart restant, en px).

usage : python gestes_corps.py [--vers PoseCorps.java]        (numpy, scipy)"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

JAVA = Path(__file__).resolve().parents[2] / "src/client/java/fr/heraliz/recolte/client/enmain/PoseCorps.java"
J = sys.argv[sys.argv.index("--vers") + 1] if "--vers" in sys.argv else JAVA
PX=16/0.9375*1.18          # TenueOutil.PX
P=np.array([-1.0,9.0,0.0])
GLISSE=[(0,.38),(.17,.49),(.30,.33),(.43,.33),(.58,.35),(.82,.38),(1.02,.38)]
def h(t): return float(np.interp(t,*zip(*GLISSE)))
GAUCHE,BOUT,ECART=.17,.07,.145
def rot(x,y,z):
    cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def juge(ax,ay,az,b,U,t,mince=False):
    U=-np.asarray(U,float); U/=np.linalg.norm(U); cb,sb=np.cos(b),np.sin(b); H=h(t)
    main=rot(ax,ay+b,az)@P+np.array([-5*cb+(.5 if mince else 0),2,5*sb]); ep=np.array([5*cb,2,-5*sb]); ml=np.hypot(.5 if mince else 1.0,9.0)
    q=main-ep; bq=q@U; disc=bq*bq-(q@q-ml*ml); v=(GAUCHE-H)*PX
    if disc<=0: d=-bq
    else: r=np.sqrt(disc); d=min((-bq-r,-bq+r),key=lambda x:abs(x-v))
    d2=np.clip(d,(BOUT-H)*PX,-ECART*PX); g=q+U*d2
    return abs(np.linalg.norm(g)-ml),H+d2/PX,main,g+ep
K={}
RE=[0,(-.95,-.38,0),(.38,.90,.22),(-.80,-.02,.60),.04,0]
K["DROITE"]=[[.17,(-2.25,-.25,0),(.50,.76,-.42),(-.22,.60,.77),.46,-.05,.2],[.24,(-2.0,-.55,0),(.18,.95,.25),(-.45,-.14,.88),.16,0,1.1],["I",(-1.35,-.60,0),(-.24,.32,.92),(-.62,-.77,.10),-.26,.05,1.2,0]]
K["DROITE_T"]=[[.43,(-1.34,-.60,0),(-.24,.33,.91),(-.62,-.77,.10),-.26,.05,.3],[.58,(-1.2,-.50,0),(.10,.62,.78),(-.58,-.42,.70),-.06,.02],[.82,(-1.0,-.42,0),(.37,.90,.25),(-.78,-.04,.62),.05,0,.6]]
K["DROITE_V"]=[[.40,(-.95,-.75,0),(-.55,-.34,.76),(-.30,-.90,-.30),-.50,.08,.7],[.52,(-.85,-.80,0),(-.62,-.52,.59),(-.18,-.86,-.48),-.56,.08,.2],[.74,(-.90,-.55,0),(.02,.48,.88),(-.60,-.62,.50),-.12,.02]]
K["REVERS"]=[[.17,(-1.75,-1.0,0),(-.42,.80,-.42),(.25,.45,.86),-.50,-.05,.2],[.24,(-1.75,-.85,0),(-.20,.95,.24),(.45,-.12,.88),-.18,0,1.1],["I",(-1.30,-.62,0),(.18,.32,.93),(.64,-.76,.10),.24,.05,1.2,0]]
K["REVERS_T"]=[[.43,(-1.29,-.62,0),(.18,.33,.93),(.64,-.76,.10),.24,.05,.3],[.58,(-1.2,-.55,0),(.26,.62,.74),(.30,-.62,.72),.16,.02],[.82,(-1.0,-.42,0),(.37,.90,.25),(-.76,-.05,.64),.06,0,.6]]
K["REVERS_V"]=[[.40,(-1.0,-.40,0),(.58,-.24,.78),(.22,-.92,-.32),.46,.08,.7],[.52,(-.85,-.30,0),(.66,-.42,.62),(.08,-.86,-.50),.52,.08,.2],[.74,(-.95,-.40,0),(.50,.46,.73),(-.10,-.80,.58),.26,.02]]
K["PIOCHE"]=[[.18,(-2.35,-.40,0),(.24,.80,-.55),(-.02,.57,.82),.16,-.16,.2],[.245,(-2.1,-.55,0),(.06,.98,.18),(-.05,-.18,.98),.08,-.05,1.1],["I",(-1.25,-.62,0),(-.10,.32,.94),(0,-.95,.32),0,.14,1.3,0]]
K["PIOCHE_T"]=[[.345,(-1.33,-.62,0),(-.10,.42,.90),(0,-.90,.43),0,.11,0],[.41,(-1.28,-.62,0),(-.10,.35,.93),(0,-.93,.35),0,.12,.2],[.56,(-1.2,-.52,0),(.05,.60,.80),(-.05,-.80,.60),.04,.05],[.80,(-1.0,-.42,0),(.37,.90,.25),(-.76,-.05,.64),.05,0,.6]]
K["PIOCHE_V"]=[[.40,(-.90,-.70,0),(-.06,-.40,.91),(0,-.91,-.40),-.02,.22,.7],[.52,(-.75,-.72,0),(-.06,-.58,.81),(0,-.81,-.58),-.02,.24,.2],[.76,(-.90,-.55,0),(.18,.42,.89),(-.10,-.88,.44),.05,.06]]
def regle(k):
    t=.30 if k[0]=="I" else k[0]; (ax,ay,az),U,b=k[1],k[2],k[4]
    def cout(v):
        e,p,m,g=juge(*v,U,t); e2=juge(*v,U,t,True)[0]
        # main gauche devant le corps, jamais dans le buste
        dedans=max(0,-g[2]*-1+4.2) if abs(g[0])<5 and g[1]>0 else 0
        return 6*(max(0,e-.12)**2+max(0,e2-.12)**2)+3*(v[0]-ax)**2+2*(v[1]-ay)**2+4*(v[2]-az)**2+2.5*(v[3]-b)**2+20*(p-GAUCHE)**2+.4*dedans**2
    r=min((minimize(cout,[ax+dx,ay+dy,az,b],method="Nelder-Mead",options=dict(maxiter=4000,xatol=1e-4,fatol=1e-7)) for dx in(0,.3,-.3) for dy in(0,-.4,.4)),key=lambda r:r.fun).x
    e,p,m,g=juge(*r,U,t); print("%5s  écart %.2f  main gauche à %.0f cm  bras (%.2f %.2f %.2f) buste %.2f -> %.2f"%(k[0],e,p*100,*r[:3],b,r[3])); return r
def nb(x):
    if abs(x)<5e-4: return "0"
    s=("%.3f"%x).rstrip("0").rstrip("."); return s if s in("1","-1") else s+"F"
def ligne(k):
    r=regle(k); return "{"+", ".join([("I" if k[0]=="I" else nb(k[0])),*(nb(x) for x in (*r[:3],*k[2],*k[3],r[3],k[5],*k[6:]))])+"}"
if __name__=="__main__":
    s=["    private static final float[] REPOS = %s;"%ligne(RE)]
    for n,l in K.items():
        c=[ligne(k) for k in l]
        if not n.endswith(("_T","_V")): c=["a(0)"]+c
        else: c+=["a(%s)"%nb(1.02)]
        s.append("    private static final float[][] %s = {\n            %s};"%(n,",\n            ".join(c)))
    s.append("    /** Main droite le long du manche (m depuis le bas) : elle glisse vers la tête à l'armé, vers l'autre main à la frappe. */\n    private static final float[][] GLISSE = {%s};"%", ".join("{%s, %s, 0, 0, 0, 0, 0, %s}"%(nb(t),nb(v),"0" if t in(0,1.02) else "0.4F") for t,v in GLISSE))
    t=open(J,encoding="utf-8").read(); a,b="    // <clés>\n","    // </clés>\n"; i,j=t.index(a)+len(a),t.index(b)
    Path(J).write_bytes((t[:i]+"\n".join(s)+"\n"+t[j:]).encode("utf-8"))
