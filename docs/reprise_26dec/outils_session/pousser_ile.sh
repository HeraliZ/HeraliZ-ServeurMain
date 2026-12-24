#!/bin/bash
# pousser_ile.sh "<résumé>" : range $S/ile dans outils/ile, enregistre et envoie (relance la fabrication de l'île sur GitHub)
S=@ATELIER@; cd /home/user/HeraliZ-ServeurMain
python3 $S/ranger_ile.py || exit 1
for f in $(find outils/ile -name "*.py"); do python3 -c "import ast,sys; ast.parse(open('$f',encoding='utf-8').read())" 2>/dev/null || echo "PYTHON CASSÉ : $f"; done
python3 outils/sans_secrets.py true >/dev/null 2>&1
git add -A outils/ile && git diff --cached --quiet && { echo "rien de neuf"; exit 0; }
git -c user.name=HeraliZ -c user.email=heraliz@users.noreply.github.com commit -q -m "Nouvelle carte : ${1:-avancée des équipes}

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_017zTciF6jhowAQMTd62LAuP"
git push -q origin HEAD:claude/gifted-thompson-n29t1o 2>&1 | grep -v "^remote" | tail -1; git log --oneline -1 | cat
