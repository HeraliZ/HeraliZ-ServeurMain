#version 150

// Lumière du ciel et du soleil, reflet selon la brillance (alpha des pièces pleines), verre, disque flou des pales, feux.
// Mode : 0 pièce pleine, 1 verre, 2 disque flou, 3 feux (ajoutés). Même calcul que l'aperçu modules/monde/outils/aeronefs/rendu.py.

#moj_import <fog.glsl>

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform vec3 Haut;
uniform vec4 Soleil;
uniform float Mode;
uniform vec4 Chaleur;

in vec3 vue;
in vec3 normale;
in vec2 texCoord0;
in vec4 teinte;
in float distanceVue;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, texCoord0);
    if (Mode > 2.5) {
        vec4 c = t * ColorModulator;
        float f = clamp((FogEnd - distanceVue) / max(FogEnd - FogStart, 0.001), 0.0, 1.0);
        fragColor = vec4(c.rgb * c.a * f, 1.0);
        return;
    }
    if (Mode > 1.5) {
        vec4 c = vec4(t.rgb * teinte.rgb, t.a) * ColorModulator;
        if (c.a < 0.004) discard;
        fragColor = linear_fog(c, distanceVue, FogStart, FogEnd, FogColor);
        return;
    }
    vec3 n = normalize(normale), v = normalize(-vue);
    float haut = dot(n, Haut), d = dot(n, Soleil.xyz), nv = dot(n, v);
    float lum = 0.62 + 0.20 * haut + 0.16 * (1.0 - Soleil.w) + Soleil.w * (0.52 * max(d, 0.0) + 0.07 * max(-d, 0.0));
    float s = d > 0.0 ? max(dot(n, normalize(v + Soleil.xyz)), 0.0) * Soleil.w : 0.0;
    float bord = 1.0 - clamp(nv, 0.0, 1.0);
    bord = bord * bord * bord * bord;
    vec3 ciel = mix(vec3(0.34, 0.33, 0.30), FogColor.rgb * 0.9 + 0.06, smoothstep(-0.25, 0.35, 2.0 * nv * haut - dot(v, Haut)));
    vec4 c;
    if (Mode > 0.5) {
        float verre = step(t.a, 0.97);
        float reflet = pow(s, 90.0) * verre;
        float env = clamp(0.18 + 0.7 * bord, 0.0, 1.0) * verre;
        c.rgb = mix(t.rgb * lum, ciel, env) * teinte.rgb + reflet;
        c.a = min(1.0, t.a + bord * 0.35 * t.a + reflet) * ColorModulator.a;
        c.rgb *= ColorModulator.rgb;
    } else {
        float g = t.a, env = g * g * (0.10 + 0.75 * bord);
        c.rgb = (mix(t.rgb * lum, ciel, env) + vec3(1.0, 0.96, 0.88) * (pow(s, 6.0 + 60.0 * g) * g * g * 0.9)) * teinte.rgb * ColorModulator.rgb;
        // lueur d'un feu tout proche (épave qui brûle, explosion) : couleur, force dans w, venue d'en bas
        c.rgb += t.rgb * Chaleur.rgb * (Chaleur.w * (0.55 - 0.45 * haut));
        c.a = 1.0;
    }
    fragColor = linear_fog(c, distanceVue, FogStart, FogEnd, FogColor);
}
