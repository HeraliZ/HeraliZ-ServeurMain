#version 150
// Acier d'origine (Kukri, Katana) : la texture éclairée comme d'habitude, plus le ciel et les environs qui se mirent dans le
// métal. L'éclat de chaque point est écrit dans la transparence de la texture : 1,0 = mat (bois, tresse), 0,5 = poli.
// Aucune lecture de texture en plus ; de nuit le reflet s'éteint avec la lumière du lieu.
#moj_import <fog.glsl>
uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
in float distanceBrume;
in vec4 ombrage;
flat in vec3 lumiere;
flat in vec4 voile;
in vec2 texCoord0;
in vec3 oeil;
flat in vec3 normale;
out vec4 fragColor;

// ciel, sol et masses claires de l'horizon (trouées entre les arbres, nuages) : r = direction regardée
vec3 environs(vec3 r) {
    vec2 h = r.xz / max(1e-3, length(r.xz));
    vec4 a = max(vec4(0.0), h.x * vec4(0.940, 0.259, -0.866, -0.500) + h.y * vec4(0.342, 0.966, 0.500, -0.866));
    vec4 b = max(vec4(0.0), h.x * vec4(0.574, -0.174, -0.998, 0.174) + h.y * vec4(-0.819, 0.985, -0.070, -0.985));
    a *= a; a *= a; a *= a; a *= a; a *= a;
    b *= b; b *= b; b *= b; b *= b; b *= b; b *= b;
    float trouees = dot(a, vec4(1.0, 0.8, 1.0, 0.9)) + 0.7 * dot(b, vec4(1.0));
    float haut = smoothstep(-0.10, 0.12, r.y);
    vec3 ciel = mix(vec3(0.50, 0.55, 0.62), vec3(0.27, 0.36, 0.50), smoothstep(0.0, 0.85, r.y));
    ciel += vec3(1.02, 0.99, 0.93) * trouees * (1.0 - 0.65 * smoothstep(0.35, 0.95, r.y));
    vec3 sol = vec3(0.15, 0.16, 0.12) + vec3(0.42, 0.41, 0.36) * trouees * smoothstep(-0.55, 0.0, r.y);
    return mix(sol, ciel, haut);
}

void main() {
    vec4 c = texture(Sampler0, texCoord0);
    if (c.a < 0.1) discard;
    float poli = clamp((1.0 - c.a) * 2.0, 0.0, 1.0);
    vec3 teinte = c.rgb;
    c.rgb *= ombrage.rgb * ColorModulator.rgb;
    if (poli > 0.02) {
        vec3 v = normalize(oeil);
        vec3 n = gl_FrontFacing ? normale : -normale;
        // grain du brossage (clair et foncé de la texture) : il dévie un peu le reflet, dont les bords suivent les fibres
        float clair = dot(teinte, vec3(0.299, 0.587, 0.114));
        float grain = clamp((clair - 0.58) * 0.9, -0.09, 0.09);
        vec3 r = reflect(v, n);
        r = normalize(r + vec3(grain, 0.35 * grain, -grain));
        float f = 0.52 + 0.48 * pow(1.0 - abs(dot(v, n)), 3.0);
        vec3 metal = mix(vec3(1.0), teinte / max(clair, 0.08), 0.75);
        c.rgb = c.rgb * (1.0 - 0.50 * poli) + environs(r) * metal * (f * poli * ColorModulator.rgb);
    }
    c.rgb = mix(voile.rgb, c.rgb, voile.a) * lumiere;
    fragColor = linear_fog(vec4(c.rgb, ombrage.a * ColorModulator.a), distanceBrume, FogStart, FogEnd, FogColor);
}
