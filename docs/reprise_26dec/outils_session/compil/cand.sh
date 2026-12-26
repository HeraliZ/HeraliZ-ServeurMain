#!/bin/bash
# cand.sh [modules...] : copie l'arbre de travail (java, build.gradle, libs) puis compile et ne montre que les erreurs NOUVELLES
S=@ATELIER@/compil; R=/home/user/HeraliZ-ServeurMain; C=$S/cand; O=$S/sortie_cand
mkdir -p $C/modules $C/libs
cd $R || exit 1
# copie : seulement ce que git connaît ou voit (pas les build/), java + gradle + libs
( git ls-files -co --exclude-standard modules libs | grep -E '\.java$|build\.gradle$|\.jar$' ) | sort > $S/liste.txt
python3 - "$R" "$C" "$S/liste.txt" <<'P'
import os,shutil,sys
r,c,l=sys.argv[1:]
v=set()
for f in open(l).read().split('\n'):
    if not f: continue
    a,b=os.path.join(r,f),os.path.join(c,f)
    if not os.path.exists(a): continue
    v.add(f)
    if os.path.exists(b) and os.path.getsize(a)==os.path.getsize(b) and os.path.getmtime(a)==os.path.getmtime(b): continue
    os.makedirs(os.path.dirname(b),exist_ok=True); shutil.copy2(a,b)
n=0
for d,_,fs in os.walk(c):
    for f in fs:
        p=os.path.relpath(os.path.join(d,f),c)
        if p not in v: os.remove(os.path.join(d,f)); n+=1
print(len(v),'fichiers copiés,',n,'retirés')
P
FILS=${FILS:-3} bash $S/tout.sh $C $O "$@" | grep -v ', 0 erreurs'
python3 - "$S/sortie_tete/err" "$O/err" <<'P'
import os,re,sys,collections
a,b=sys.argv[1:]
def lire(d):
    r=collections.Counter()
    for f in os.listdir(d):
        for l in open(os.path.join(d,f)):
            m=re.match(r'(.*?):\d+: error: (.*)',l)
            if m: r[(f,m.group(1),m.group(2))]+=1
    return r
x,y=lire(a),lire(b)
neuf=[(k,n-x.get(k,0)) for k,n in y.items() if n>x.get(k,0)]
print('ERREURS NOUVELLES :',sum(n for _,n in neuf))
for (f,s,t),n in neuf[:60]: print(n,s,':',t[:300])
P
