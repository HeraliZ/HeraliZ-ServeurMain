#version 150

// Reflet selon la brillance (alpha des pièces pleines), verre, disque flou des pales, feux. La lumière vient du sommet.
// Mode : 0 pièce pleine, 1 verre, 2 disque flou, 3 feux (ajoutés).

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform vec4 FogColor;
uniform float Mode;

in vec2 texCoord0;
in vec4 teinte;
in vec4 eclairage;
in vec3 ciel;
in vec3 lueur;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, texCoord0);
    vec4 c;
    if (Mode < 0.5) {
        float g = t.a, g2 = g * g;
        c.rgb = (mix(t.rgb * eclairage.x, ciel, g2 * (0.10 + 0.75 * eclairage.z)) + vec3(1.0, 0.96, 0.88) * (pow(eclairage.y, 6.0 + 60.0 * g) * g2 * 0.9)) * teinte.rgb * ColorModulator.rgb + t.rgb * lueur;
        c.a = 1.0;
    } else if (Mode < 1.5) {
        float verre = step(t.a, 0.97), reflet = pow(eclairage.y, 90.0) * verre;
        c.rgb = (mix(t.rgb * eclairage.x, ciel, clamp(0.18 + 0.7 * eclairage.z, 0.0, 1.0) * verre) * teinte.rgb + reflet) * ColorModulator.rgb;
        c.a = min(1.0, t.a + eclairage.z * 0.35 * t.a + reflet) * ColorModulator.a;
    } else if (Mode < 2.5) {
        c = vec4(t.rgb * teinte.rgb, t.a) * ColorModulator;
        if (c.a < 0.004) discard;
    } else {
        c = t * ColorModulator;
        fragColor = vec4(c.rgb * c.a * (1.0 - eclairage.w), 1.0);
        return;
    }
    fragColor = vec4(mix(c.rgb, FogColor.rgb, eclairage.w * FogColor.a), c.a);
}
