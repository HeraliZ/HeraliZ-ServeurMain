#!/bin/bash
# apres_ile.sh : dès que l'île est rangée dans la Release « carte-ile » (même pas éclairée) : tracés et fond de carte dans le mod, places finales, points de vue recalculés, scripts des photos refaits.
# Rien n'est enregistré ni envoyé : à relire puis enr.sh + envoi.sh + push.
S=@ATELIER@; R=repos/HeraliZ/HeraliZ-ServeurMain; D=$S/ile_finie; F=$D/fond_$(date +%H%M%S); mkdir -p $F; cd /home/user/HeraliZ-ServeurMain || exit 1
bash $S/prendre_traces.sh || exit 1
prendre() { gh api -H "Accept: application/octet-stream" $R/releases/assets/$(gh api $R/releases/tags/carte-ile --jq ".assets[] | select(.name==\"$1\") | .id") > $D/$1; }
prendre fond_carte.tar.gz && tar -xzf $D/fond_carte.tar.gz -C $F && find $F -type f | wc -l
M=modules/monde/src/client/resources/assets/heraliz_carte/carte; for f in $(find $F -type f -not -name "apercu_*"); do cp "$f" $M/; done
prendre carte_ile.zip && python3 -I - "$D" <<'P'
import sys, zipfile
d = sys.argv[1]
with zipfile.ZipFile(d + "/carte_ile.zip") as z:
    for n in ("poses.json", "avis.txt", "controle.txt"):
        l = [i for i in z.namelist() if i.endswith("/" + n)]
        if l: open(d + "/" + n, "wb").write(z.read(l[0])); print(n, len(z.read(l[0])), "octets")
        else: print(n, "absent")
P
rm -f @ATELIER@/ile_finie/carte_ile.zip
cp $D/poses.json $S/ile/sorties/poses.json; . $S/ville/env.sh
(cd $S/ile && timeout 100 $PY planches/petits/_outils/vues_petits.py 2>&1 | tail -2); cp $D/poses.json $S/ile/sorties/poses.json
(cd $S/ile && timeout 100 $PY $S/props/garnir/vues_garnies.py 2>&1 | tail -2)
(cd $S/scripts_ci && timeout 100 $PY ile.py 2>&1 | tail -3)
cd /home/user/HeraliZ-ServeurMain; git status --short | awk '{print $1}' | sort | uniq -c; ls outils/capture/scripts/ci_ile_*.json | wc -l
