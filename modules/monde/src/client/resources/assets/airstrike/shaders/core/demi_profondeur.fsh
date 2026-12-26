#version 150

// Profondeur de l'écran en deux fois plus petit : un point garde le plus lointain des quatre qu'il remplace, son voisin le plus proche, en damier. Un
// grillage ou le canon d'une arme, plus fins qu'un point de la petite image, y restent donc toujours quelque part.

uniform sampler2D Profondeur;
uniform vec2 Taille;     // écran
uniform vec2 Petite;     // petite image
uniform vec2 Vue;        // distances du plan proche et du plan lointain

out vec4 fragColor;

void main() {
    ivec2 p = ivec2(floor(gl_FragCoord.xy / Petite * Taille - 0.5)), m = ivec2(Taille) - 1;
    float a = texelFetch(Profondeur, clamp(p, ivec2(0), m), 0).r, b = texelFetch(Profondeur, clamp(p + ivec2(1, 0), ivec2(0), m), 0).r;
    float c = texelFetch(Profondeur, clamp(p + ivec2(0, 1), ivec2(0), m), 0).r, d = texelFetch(Profondeur, clamp(p + ivec2(1, 1), ivec2(0), m), 0).r;
    ivec2 q = ivec2(gl_FragCoord.xy);
    float z = ((q.x + q.y) & 1) == 1 ? min(min(a, b), min(c, d)) : max(max(a, b), max(c, d));
    gl_FragDepth = z;
    // distance en échelle logarithmique, et son carré : lus d'un coup et mélangés, ils disent si les voisins sont à la même distance (demi_pose)
    float l = log2(2.0 * Vue.x * Vue.y / (Vue.x + Vue.y - (2.0 * z - 1.0) * (Vue.y - Vue.x)));
    fragColor = vec4(l, l * l, 0.0, 1.0);
}
