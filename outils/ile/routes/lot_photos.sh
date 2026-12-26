#!/bin/bash
# lot_photos.sh fenetre sortie photos : applique une fenêtre puis prend des photos
. /tmp/claude-0/s/673933148454/scratchpad/ville/env.sh; cd /tmp/claude-0/s/673933148454/scratchpad/ile/routes
$PY essai_applique.py $1 > cache/essai.log 2>&1; head -2 cache/essai.log | cut -c1-200; $PY photos.py "$2" "$3"
