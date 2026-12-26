#version 150

// Une image de matière, l'éclairage calculé du navire (lampes, ciel, contact, chaleur) et la carte de lumière de Minecraft : le jour, la nuit et l'orage suivent.
// Rien d'autre : aucun point rejeté (les images trouées, les inscriptions et les vitres passent par cargo_voile), relief et brillance déjà dans la couleur.

uniform sampler2D Sampler0;   // couleur
uniform sampler2D Sampler2;   // carte de lumière de Minecraft
uniform sampler2D Sampler3;   // éclairage du navire
uniform vec4 FogColor;

in vec4 teinte;
in vec2 uv;
in vec2 uvLumiere;

out vec4 fragColor;

void main() {
    vec4 e = texture(Sampler3, uvLumiere);
    vec3 l = texture(Sampler2, e.rg * 0.9375 + 0.03125).rgb * vec3(1.0, 1.0 - 0.13 * e.a, 1.0 - 0.34 * e.a);
    fragColor = vec4(mix(texture(Sampler0, uv).rgb * teinte.rgb * l * e.b, FogColor.rgb, teinte.a), 1.0);
}
