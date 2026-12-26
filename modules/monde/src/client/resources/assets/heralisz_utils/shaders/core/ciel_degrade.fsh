#version 150

uniform sampler2D Sampler0;  // nuages_ciel.png : rouge = épaisseur, vert = lumière
uniform vec3 NuageClair;
uniform vec3 NuageOmbre;
uniform vec2 Seuil;          // épaisseurs où un nuage commence et où il est plein

in vec3 ciel;
in vec2 lieu;
in float force;

out vec4 fragColor;

void main() {
    vec3 c = ciel;
    if (force > 0.002) {     // la nuit et au ras de l'horizon : rien à lire
        vec2 n = textureLod(Sampler0, lieu, 0.0).rg;
        c = mix(c, mix(NuageOmbre, NuageClair, n.g), smoothstep(Seuil.x, Seuil.y, n.r) * force);
    }
    // tramage d'un demi-ton : pas de marches dans les dégradés du soir et de la nuit
    c += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5) / 255.0;
    fragColor = vec4(c, 1.0);
}
