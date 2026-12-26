#version 150

// Une seule image lue par point, aucun point rejeté (les images trouées passent avec les vitres).

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform vec4 FogColor;
uniform float HzCouleur;                                             // couleurs franches du terrain (ambiance/ProgrammesEntites)

in vec4 teinte;
in vec2 uv;

out vec4 fragColor;

void main() {
    vec4 image = texture(Sampler0, uv);
    vec3 c = image.rgb * teinte.rgb;
    c += (c - dot(c, vec3(0.2126, 0.7152, 0.0722))) * HzCouleur;
    fragColor = vec4(mix(c, FogColor.rgb, teinte.a), image.a * ColorModulator.a);
}
