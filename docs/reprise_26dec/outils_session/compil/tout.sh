#!/bin/bash
# tout.sh <racine> <sortie> [modules...] : compile les modules (tous, ou ceux nommés) dans un seul javac chaud (outil/Tout.java)
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
S=@ATELIER@; RAC=$(realpath $1); OUT=$(realpath -m $2); shift 2; D=$S/b6_clans_evenements/libs; M=$S/p2_fluidite_combat/mc
. $S/p2_fluidite_combat/cp.sh 2>/dev/null   # change R, B et CP
CLI=$CP:$S/p5_bases_regles/stubs_cls
SRV=$S/p5_bases_regles/stubs_cls:$S/p5_bases_regles/mc/mohist_pub.jar:$S/p5_bases_regles/mc/forge_moj.jar
for j in $D/*.jar $M/geckolib222-4.4.7-moj.jar $M/tacz-1.20.1-1.1.8-hotfix-moj.jar $M/curios-forge-5.14.1-moj.jar; do
  case "$j" in *brigadier-1.20.1.jar|*adventure*|*maven*|*SpecialSource*|*ForgeAuto*) ;; *) SRV=$SRV:$j;; esac; done
TIERS=""; for j in $RAC/libs/*.jar $RAC/modules/*/libs/*.jar; do case "$j" in *geckolib222*|*tacz-1.20.1*|*curios-forge*|*cloth-config*|*framework-0*|*player-animation*|*simplebedrock*) ;; *) TIERS=$TIERS:$j;; esac; done
CLI=$CLI$TIERS; SRV=$SRV$TIERS:$M/player-animation-lib-forge-1.0.2-moj.jar:$M/simplebedrockmodel-2.2.2-moj.jar:$M/framework-0.7.6-moj.jar:$M/cloth-config-11.1.136-forge-moj.jar
[ -f $S/compil/outil/Tout.class ] || javac -d $S/compil/outil $S/compil/outil/Tout.java
exec java -Xmx3g -Dfils=${FILS:-3} -cp $S/compil/outil Tout $RAC $OUT "$CLI" "$SRV" "$@"
