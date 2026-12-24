#!/bin/bash
# essai.sh <identifiant> [-p correctif.patch]... modules... : copie le dépôt (java, gradle, libs) dans un dossier à toi, y pose tes
# correctifs, compile ces modules et ne montre que les erreurs NOUVELLES. Ne touche jamais au dépôt. Un seul à la fois par identifiant.
ID="$1"; shift; P=()
while [ "$1" = "-p" ]; do P+=("$(realpath "$2")"); shift 2; done
S=@ATELIER@/compil; R=/home/user/HeraliZ-ServeurMain; C=$S/essais/$ID/src; O=$S/essais/$ID/sortie
mkdir -p $C/modules $C/libs; [ -d $O ] || cp -r $S/sortie_cand $O   # classes des autres modules déjà faites
cd $R || exit 1
( git ls-files -co --exclude-standard modules libs | grep -E '\.java$|build\.gradle$|\.jar$' ) | sort > $S/essais/$ID/liste.txt
python3 - "$R" "$C" "$S/essais/$ID/liste.txt" <<'Q'
import os,shutil,sys
r,c,l=sys.argv[1:]
for f in open(l).read().split('\n'):
    a=os.path.join(r,f)
    if f and os.path.exists(a):
        b=os.path.join(c,f); os.makedirs(os.path.dirname(b),exist_ok=True); shutil.copy2(a,b)
Q
for p in "${P[@]}"; do ( cd $C && patch -p1 -N -s --no-backup-if-mismatch < "$p" ) && echo "posé : $(basename $p)" || echo "REFUSÉ (ou en partie : fichiers non java ignorés) : $(basename $p)"; done
FILS=2 bash $S/tout.sh $C $O "$@" | grep -v ', 0 erreurs'
python3 - "$S/sortie_tete/err" "$O/err" <<'Q'
import os,re,sys,collections
a,b=sys.argv[1:]
def lire(d):
    r=collections.Counter()
    for f in os.listdir(d):
        for l in open(os.path.join(d,f)):
            m=re.match(r'(.*?):\d+: error: (.*)',l)
            if m: r[(f,re.sub(r'^.*?/(modules/)',r'\1',m.group(1)),m.group(2))]+=1
    return r
x,y=lire(a),lire(b)
neuf=[(k,n-x.get(k,0)) for k,n in y.items() if n>x.get(k,0)]
print('ERREURS NOUVELLES :',sum(n for _,n in neuf))
for (f,s,t),n in neuf[:60]: print(n,s,':',t[:300])
Q
