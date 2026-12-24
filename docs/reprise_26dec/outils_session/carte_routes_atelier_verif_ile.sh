#!/bin/bash
# verif_ile.sh <dossier> : la carte de la Release « carte-ile », relevée : lignes de conduite refaites dessus, comparées à celles du dépôt, et tracés du mod comparés
S=@ATELIER@; A=$S/carte_routes/atelier; I=$A/$1; R=repos/HeraliZ/HeraliZ-ServeurMain; DEP=/home/user/HeraliZ-ServeurMain
mkdir -p $I/zip $I/region $I/mod $I/scripts
gh api "$R/releases/tags/carte-ile" --jq '.assets[] | [.id,.name,.updated_at] | @tsv' > $I/versions.txt; cat $I/versions.txt
for n in carte_ile.zip pour_le_mod.tar.gz; do id=$(awk -v n=$n '$2==n{print $1}' $I/versions.txt); [ -s $I/zip/$id.$n ] || gh api -H "Accept: application/octet-stream" "$R/releases/assets/$id" > $I/zip/$id.$n; ln -sf $id.$n $I/zip/$n; done
python3 -I $A/sortir_regions.py $I/zip/carte_ile.zip $I/region "r.-1.0.mca r.-1.1.mca r.-1.2.mca r.-2.-1.mca r.-2.-2.mca r.-2.-3.mca r.-2.1.mca r.-3.-1.mca r.-3.-2.mca r.-3.-3.mca r.0.0.mca r.0.1.mca r.1.-1.mca r.1.0.mca r.1.1.mca r.2.-2.mca r.2.0.mca" | grep -c mca
python3 -I - $I <<'P'
import sys,tarfile,hashlib
from pathlib import Path
d=Path(sys.argv[1]); t=tarfile.open(d/'zip/pour_le_mod.tar.gz')
for m in t.getmembers():
    n=m.name.rsplit('/',1)[-1]
    if m.isfile() and n.endswith('.json'): (d/'mod'/n).write_bytes(t.extractfile(m).read())
P
for f in $I/mod/*.json; do n=$(basename $f); for g in $(find $DEP/modules/monde/src -name $n -path "*routes*" -o -name $n -path "*rails*" -o -name $n -path "*villes*" -o -name $n -path "*train*" | sort -u); do cmp -s $f $g && echo "tracés du mod à jour : $n" || echo "TRACÉS DU MOD DIFFÉRENTS : $g"; done; done
. $S/ville/env.sh; S=@ATELIER@; A=$S/carte_routes/atelier; I=$A/$1; export HERALIZ_DEPOT=/home/user/HeraliZ-ServeurMain; cd $S/ile
PRIORITE=1 bash $S/lourd.sh $PY routes/faire_conduite.py $I --sortie $I/scripts/ci_conduite.json --manoeuvres $I/scripts/ci_conduite_manoeuvres.json --traces $I/scripts/traces.json
$PY - $I $HERALIZ_DEPOT <<'P'
import json,sys
I,D=sys.argv[1:]
for f in('ci_conduite','ci_conduite_manoeuvres'):
    a,b=[json.load(open(p+f+'.json'))['etapes'] for p in(D+'/outils/capture/scripts/',I+'/scripts/')]
    A,B=[{x['conduire']:x['points'] for x in e if 'conduire' in x} for e in(a,b)]
    for k in B:
        if A.get(k)==B[k]: print(f,k,': ligne identique')
        else:
            n=min(len(A.get(k,[])),len(B[k])); e=max((abs(p[j]-q[j]) for p,q in zip(A.get(k,[]),B[k]) for j in(0,1,2)),default=99); print(f,k,': LIGNE CHANGÉE (%d et %d points, au plus %.1f bloc)'%(len(A.get(k,[])),len(B[k]),e))
P
