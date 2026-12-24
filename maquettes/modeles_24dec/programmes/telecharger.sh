#!/bin/bash
# telecharger.sh <Matiere>… : matières CC0 d'ambientCG (1K JPG), chacune dans son dossier
D=TRAVAIL/modeles/atelier/telecharge
un(){ [ -d $D/$1 ] && return; mkdir -p $D/$1; curl -sL -m 90 -o $D/$1.zip "https://ambientcg.com/get?file=$1_1K-JPG.zip" && python3 -I -c "
import zipfile,sys
z=zipfile.ZipFile(sys.argv[1])
for n in z.namelist():
    if n.lower().endswith('.jpg') and '/' not in n and '..' not in n: open(sys.argv[2]+'/'+n,'wb').write(z.read(n))
" $D/$1.zip $D/$1 && rm -f $D/$1.zip; echo "$1 $(ls $D/$1 | wc -l)"; }
export -f un; export D; printf '%s\n' "$@" | xargs -P 8 -I{} bash -c 'un {}'
