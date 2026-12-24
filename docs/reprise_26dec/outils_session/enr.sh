#!/bin/bash
# enr.sh "<titre>" "<corps>" chemins... : enregistre ces chemins seulement
cd /home/user/HeraliZ-ServeurMain || exit 1
titre="$1"; corps="$2"; shift 2
git add -A -- "$@" || exit 1
printf '%s\n\n%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_017zTciF6jhowAQMTd62LAuP\n' "$titre" "$corps" > @ATELIER@/msg.txt
git -c user.name=HeraliZ -c user.email=heraliz@users.noreply.github.com commit -q -F @ATELIER@/msg.txt && git log --oneline -1 && git show --stat --format= HEAD | tail -1
