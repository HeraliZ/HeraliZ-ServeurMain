#version 150

// Fumée éclairée de trois côtés par l'image (rouge : du haut, vert : de la gauche, bleu : de la droite), creux qui rougeoient tant qu'elle est
// chaude, bords qui s'effilochent. Couleur déjà multipliée par l'opacité : une lueur s'ajoute (opacité 0), la fumée couvre, en un seul dessin.
// Même calcul que l'aperçu modules/monde/outils/aeronefs/effets_apercu.py. Très peu d'opérations ici : une fumée épaisse couvre plusieurs fois l'écran.

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform vec4 FogColor;

in vec2 texCoord0;
flat in vec3 ton;
flat in vec4 poids;
flat in vec4 genre;
in vec4 feu;
in float opaque;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, texCoord0);
    float moy = (t.r + t.g + t.b) * 0.3333;
    float a = t.a * opaque * clamp(t.a * (0.88 + 3.38 * moy) + genre.z, 0.0, 1.0);
    if (a < 0.004) discard;
    vec3 c = ton * dot(vec4(t.rgb, 1.0), poids) + feu.rgb * (1.05 - 0.75 * t.r);
    if (genre.x > 0.02) {
        vec3 e = clamp((genre.x * (0.80 + 0.42 * t.a) - moy * genre.y) * vec3(2.2222, 1.6667, 2.0) - vec3(0.2222, 0.5, 1.36), 0.0, 1.0);
        e *= e * (3.0 - 2.0 * e);
        e = vec3(0.86, 0.20, 0.03) * e.x + vec3(0.36, 0.50, 0.09) * e.y + vec3(0.0, 0.30, 0.60) * e.z;
        c = c * (1.0 - 0.85 * min(e.r, 1.0)) + e;
    }
    c = mix(c * ColorModulator.rgb, FogColor.rgb, feu.w);
    fragColor = vec4(c * a, a * genre.w);
}
