"""Petits raccourcis pour écrire les scripts ci_*.json (une étape par ligne)."""
import json
D='/home/user/HeraliZ-ServeurMain/outils/capture/scripts/'
class S:
    def __init__(s): s.E=[]
    def e(s,**k): s.E.append(k)
    def att(s,n): s.e(attendre=n)
    def con(s,*l):
        for c in l: s.e(console=c)
    def cmd(s,c,n=50): s.e(commande=c); s.att(n)
    def cap(s,n): s.e(capture=n)
    def fermer(s,n=15): s.e(fermer=True); s.att(n)
    def tp(s,x,y,z,n=25,ry=0,rx=0,dim='minecraft:overworld'): s.con(f'execute in {dim} run tp @j {x} {y} {z} {ry} {rx}'); s.att(n)
    def viser(s,x,y,z,n=14): s.E.append({"viser":[x,y+0.03,z]}); s.att(3); s.E.append({"viser":[x,y,z]}); s.att(n)
    def gauche(s,n=30,t=2): s.e(appui="key.attack",ticks=t); s.att(n)
    def droit(s,n=30,t=2): s.e(appui="key.use",ticks=t); s.att(n)
    def touche(s,t,n=50): s.e(touche=t); s.att(n)
    def case(s,n): s.e(case=n); s.att(8)
    def plan(s,p,r=0): s.E.append({"case":0}); s.E.append({"plan":p,"rotation":r}); s.att(8)
    def ecrire(s,nom,texte,options=None,depart=120):
        s.e(fin=True)
        L=['{','  "_lisez_moi": [','    '+json.dumps(texte,ensure_ascii=False),'  ],']
        if options: L+=['  "options": '+json.dumps(options,ensure_ascii=False)+',']
        L+=['  "depart": %d,'%depart,'  "etapes": [']
        L+=['    '+json.dumps(x,ensure_ascii=False)+(',' if i<len(s.E)-1 else '') for i,x in enumerate(s.E)]+['  ]','}']
        open(D+nom,'w',encoding='utf-8').write("\n".join(L)+"\n")
        print(nom,len(s.E),'étapes,',sum('capture' in x for x in s.E),'captures, attente',round(sum(x.get('attendre',0) for x in s.E)/20),'s')
