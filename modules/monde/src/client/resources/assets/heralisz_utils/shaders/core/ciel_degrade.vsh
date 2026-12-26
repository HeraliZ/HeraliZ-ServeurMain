#version 150

// Ciel en dégradé HeraliZ : un dôme de 1 500 carrés autour de la caméra. Toute la couleur est calculée ici, une fois par sommet ;
// chaque point de l'écran ne fait plus qu'une lecture d'image (nuages) et un mélange. Couleurs : PaletteCiel.java.

in vec3 Position;            // direction (longueur 1), y : hauteur au-dessus de l'horizon

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec4 FogColor;       // brume du terrain : le bas du ciel a exactement cette couleur
uniform float FogEnd;
uniform vec3 Haut;
uniform vec3 Milieu;
uniform vec3 Bas;            // bas du ciel, dos au soleil
uniform vec3 BasSoleil;      // bas du ciel, côté soleil
uniform vec3 Halo;
uniform vec4 Soleil;         // direction du soleil, force de sa lueur
uniform vec4 Brume;          // épaisseur, forme, part du ciel d'avant (nuit, zones), brume du matin
uniform vec3 Nuages;         // décalage (vent), force

out vec3 ciel;
out vec2 lieu;
out float force;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position * 100.0, 1.0);
    float h = clamp(Position.y, 0.0, 1.0);
    float plan = max(length(Position.xz), 1e-4);

    // brume claire qui s'épaissit vers l'horizon (vAvant : celle du ciel d'avant, un disque à 16 blocs noyé dans la brume)
    float vAvant = smoothstep(0.0, FogEnd, 16.0 + 15.5 * plan / max(h, 1e-3));
    float v = 1.0 / (1.0 + pow(h / Brume.x, Brume.y));
    v = max(mix(v, vAvant, Brume.z), Brume.w * vAvant);

    float cote = pow(smoothstep(-0.35, 1.0, Position.x * sign(Soleil.x) / plan), 1.5);
    vec3 c = mix(Milieu, Haut, smoothstep(0.12, 0.85, h));
    c = mix(c, mix(Bas, BasSoleil, cote), v);

    // lueur du soleil : une large, une serrée
    float mu = clamp(dot(Position, Soleil.xyz), 0.0, 1.0);
    c += (Halo - 0.55 * c) * clamp(Soleil.w * (0.30 * pow(mu, 5.0) + 0.42 * pow(mu, 40.0)), 0.0, 1.0);

    // au ras de l'horizon : exactement la couleur de la brume, donc aucune ligne avec le terrain
    float ras = smoothstep(0.015, 0.17, h);
    ciel = mix(FogColor.rgb, c, ras);

    // nuages : plan un peu courbe, jusqu'à l'horizon
    lieu = Position.xz * (0.20 / (h + 0.16)) + Nuages.xy + vec2(0.13, 0.41);
    force = Nuages.z * smoothstep(0.13 * Brume.x, 0.9 * Brume.x, h) * ras * (1.0 - Brume.w);
}
