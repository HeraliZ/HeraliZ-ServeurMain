#!/bin/bash
# prendre_traces.sh : tracés de la dernière île fabriquée (Release « carte-ile ») recopiés dans le mod (lignes de route, voie ferrée)
S=@ATELIER@; R=repos/HeraliZ/HeraliZ-ServeurMain; M=/home/user/HeraliZ-ServeurMain/modules/monde/src; mkdir -p $S/pour_le_mod
ID=$(gh api $R/releases/tags/carte-ile --jq '.assets[] | select(.name=="pour_le_mod.tar.gz") | .id'); gh api -H "Accept: application/octet-stream" $R/releases/assets/$ID > $S/pour_le_mod/p.tar.gz && tar -xzf $S/pour_le_mod/p.tar.gz -C $S/pour_le_mod || exit 1
cp $S/pour_le_mod/ile.json $M/client/resources/assets/heralisz_utils/routes/ile.json; cp $S/pour_le_mod/reseau_v4.json $M/commun/resources/assets/heralisz_utils/train/reseau_v4.json
python3 -c "
import json; d=json.load(open('$S/pour_le_mod/ile.json')); print('bandes :', len(d['bandes']))"
