#!/bin/bash
# essais_bases.sh : compile les essais automatiques (src/essais) du module bases avec les classes déjà compilées par cand.sh
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
S=@ATELIER@; RAC=$S/compil/cand; D=$S/b6_clans_evenements/libs; M=$S/p2_fluidite_combat/mc
CLS=$(find $S/compil/sortie_cand/cls -maxdepth 2 -mindepth 2 -type d | tr '\n' ':')
SRV=$S/p5_bases_regles/stubs_cls:$S/p5_bases_regles/mc/mohist_pub.jar:$S/p5_bases_regles/mc/forge_moj.jar
T=$(ls $D/*.jar $M/*.jar $RAC/libs/*.jar $RAC/modules/bases/libs/*.jar 2>/dev/null | tr '\n' ':')
rm -rf $S/compil/essais_cls; mkdir -p $S/compil/essais_cls
javac -proc:none -nowarn -encoding UTF-8 -d $S/compil/essais_cls -cp "$CLS:$SRV:$T" $(find $RAC/modules/bases/src/essais/java -name '*.java') 2>&1 | grep -E "error|erreur" | head -20
echo "essais compilés : $(find $S/compil/essais_cls -name '*.class' | wc -l) classes"
