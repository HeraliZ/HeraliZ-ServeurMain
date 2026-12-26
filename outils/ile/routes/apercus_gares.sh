#!/bin/bash
. /tmp/claude-0/s/673933148454/scratchpad/ville/env.sh; cd /tmp/claude-0/s/673933148454/scratchpad/ile
for n in "$@"; do f=batiments/gares_petites.py; [ $n = gare_grande ] && f=batiments/gares_grande.py; $PY apercu.py $f $n --sortie planches/gares/$n.jpg 2>&1 | tail -2; done
