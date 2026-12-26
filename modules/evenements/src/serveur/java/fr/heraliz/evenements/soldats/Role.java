package fr.heraliz.evenements.soldats;

/** Ce que fait un soldat : arme, vie, tenue et butin de chacun dans {@code config/heraliz_evenements/soldats.json}, « roles ». */
public enum Role {
    /** Fusil d'assaut, courtes rafales : il bouge et il contourne. */
    FUSILIER("fusilier"),
    /** Mitrailleuse légère, longues rafales : il tient sa place. */
    APPUI("appui"),
    /** Tir posé, coup par coup, de loin. */
    PRECISION("precision"),
    /** Béret rouge et radio : plus solide, il tient les autres. */
    CHEF("chef"),
    /** Le lourd au minigun : lent, très solide, on l'entend monter en régime avant de tirer. */
    MINIGUN("minigun"),
    /** Tireur caché dans la tourelle d'un blindé : ni vu ni touché, il se tait quand le blindé est détruit ou l'équipe morte. */
    TOURELLE("tourelle");

    public final String id;

    Role(String id) {
        this.id = id;
    }
}
