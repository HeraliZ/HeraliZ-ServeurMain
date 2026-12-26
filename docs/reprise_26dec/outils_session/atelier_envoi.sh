#!/bin/bash
# envoi.sh : range l'atelier dans le dépôt et l'envoie sans lancer de fabrication (les aperçus de GitHub partent de cette version)
S=@ATELIER@; cd /home/user/HeraliZ-ServeurMain || exit 1
exec 8> "$S/verrous/git"; flock -w 120 8 || exit 1
python3 $S/ranger_ile.py > /dev/null || exit 1
git add -A outils/ile; git diff --cached --quiet -- outils/ile && exit 0
git -c user.name=HeraliZ -c user.email=heraliz@users.noreply.github.com commit -q -m "Nouvelle carte : avancée des équipes [skip ci]

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_017zTciF6jhowAQMTd62LAuP" -- outils/ile
git push -q origin HEAD:claude/gifted-thompson-n29t1o 2>&1 | grep -v "^remote" | tail -1
