"""Matières des voies (codes 40 et plus de `mat`), au même format que terrain/matieres.py : (nom, [(bloc du dessus, part)], [sous-couches], épaisseur, couche fine).
Une matière = UN seul bloc du dessus : l'usure se fait par grandes plaques, jamais bloc par bloc."""
ASPHALTE,ASPHALTE_USE,PAVE,TROTTOIR,BORDURE,BETON,GRAVIER_R,TERRE_R,PISTE,PISTE_ORNIERE,NEIGE_R,NEIGE_ORNIERE,LITIERE_R,SABLE_R,PLATE_RAIL,ENROCHEMENT,DALLE_MEDINA=range(40,57)
_G=["minecraft:gravel","minecraft:dirt"]
def _fine():
    """Couche fine de neige : celle de nos décors si elle existe (côtés sans ombre), sinon celle de Minecraft."""
    try:
        import blocs; return "d:couche_neige" if "heraliz_decors:couche_neige" in blocs.DEFS else "minecraft:snow"
    except ImportError: return "minecraft:snow"
def _c(n,sous=_G,ep=3): return ("route : "+n,[("d:couche_%s[niveau=8]"%n,1.0)],sous,ep,"d:couche_"+n)
MATIERES={
    ASPHALTE:_c("asphalte"), ASPHALTE_USE:_c("asphalte_use"), PAVE:_c("pave"), TROTTOIR:_c("trottoir"), BORDURE:_c("bordure"), BETON:_c("beton"),
    GRAVIER_R:_c("gravier",["minecraft:dirt"]), TERRE_R:_c("terre",["minecraft:dirt"]), PISTE:_c("sable_tasse",["minecraft:sandstone"]), PISTE_ORNIERE:_c("sable",["minecraft:sandstone"]),
    NEIGE_R:("route : neige tassée",[("minecraft:snow_block",1.0)],["minecraft:snow_block","minecraft:dirt"],3,_fine()), NEIGE_ORNIERE:_c("gravier",["minecraft:snow_block","minecraft:dirt"]),
    LITIERE_R:_c("terre",["minecraft:dirt"]), SABLE_R:_c("sable",["minecraft:sandstone"]), PLATE_RAIL:_c("gravier",["minecraft:gravel","minecraft:dirt"]),
    ENROCHEMENT:("route : enrochement",[("minecraft:andesite",0.6),("minecraft:stone",0.4)],["minecraft:stone"],4,"d:couche_roche"),
    DALLE_MEDINA:_c("pave",["minecraft:sandstone"]),
}
