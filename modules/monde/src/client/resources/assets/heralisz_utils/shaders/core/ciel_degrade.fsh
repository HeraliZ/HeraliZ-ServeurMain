#version 150

uniform sampler2D Sampler0;  // nuages_ciel.png : rouge = épaisseur, vert = lumière
uniform vec3 NuageOmbre;
uniform vec2 Seuil;          // épaisseur où un nuage commence, puis 1 / ce qu'il lui faut de plus pour être plein

in vec4 ciel;                // couleur du ciel, force des nuages
in vec2 lieu;
in vec3 nuage;               // couleur d'un nuage au soleil

out vec4 fragColor;

void main() {
    vec3 c = ciel.rgb;
    if (ciel.a > 0.002) {     // la nuit et au ras de l'horizon : rien à lire
        vec2 n = textureLod(Sampler0, lieu, 0.0).rg;
        float a = clamp((n.r - Seuil.x) * Seuil.y, 0.0, 1.0);
        c = mix(c, mix(NuageOmbre, nuage, n.g), a * a * (3.0 - 2.0 * a) * ciel.a);
    }
    // tramage d'un demi-ton : pas de marches dans les dégradés du soir et de la nuit
    c += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5) / 255.0;
    fragColor = vec4(c, 1.0);
}
