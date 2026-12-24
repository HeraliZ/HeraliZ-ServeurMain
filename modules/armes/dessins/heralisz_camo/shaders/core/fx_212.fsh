#version 150
// fichier généré par outils/generer_camos.py depuis outils/fx_gabarit.fsh (dossier du mod) : ne pas modifier ici
uniform float FxTime;
uniform float FxFade;
uniform float FxGui;
uniform float FxFp;
uniform float FxScale;
in vec4 vColor;
in vec2 vUv;
in vec3 vNormal;
in vec3 vView;
in vec2 vSeed;
out vec4 fragColor;
const float TAU = 6.2831853;
vec3 hexc(int h) {
    return vec3(float((h >> 16) & 255), float((h >> 8) & 255), float(h & 255)) / 255.0;
}
vec4 fxAjout(vec3 col, float a) {
    return vec4(col * a, a > 0.002 ? 1.0 : 0.0);
}
vec3 prsJoyau(float h) {
    if (h > 1.0) return mix(hexc(0xff9a1a), hexc(0xffd86a), fract(h));
    float x = clamp(h, 0.0, 1.0) * 5.0;
    vec3 c = mix(hexc(0x1c0c90), hexc(0x5a1ee0), clamp(x, 0.0, 1.0));
    c = mix(c, hexc(0x9a2cf2), clamp(x - 1.0, 0.0, 1.0));
    c = mix(c, hexc(0xd42cc8), clamp(x - 2.0, 0.0, 1.0));
    c = mix(c, hexc(0x2a48ff), clamp(x - 3.0, 0.0, 1.0));
    return mix(c, hexc(0x16c4ff), clamp(x - 4.0, 0.0, 1.0));
}
vec4 fxPrisme(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    vec2 d = uv * 2.0 - 1.0;
    if (kind == 1) {
        float r = abs(d.x) + abs(d.y);
        float sp = prm.b * TAU;
        vec3 nf = normalize(vec3(sign(d.x) * 0.75 * cos(sp), sign(d.y) * 0.5, 0.8 + 0.4 * sin(sp) * sign(d.x)));
        float face = pow(max(dot(nf, normalize(vec3(0.35, 0.6, 0.72))), 0.0), 3.0);
        vec3 c = prsJoyau(prm.g);
        float dedans = 1.0 - smoothstep(0.94, 1.0, r);
        float arete = exp(-abs(d.x) * 30.0) * dedans * 0.6 + exp(-abs(r - 0.97) * 28.0) * 0.8;
        vec3 col = c * (0.25 + 1.6 * face) * dedans + mix(c, vec3(1.0), 0.6) * (arete + face * face * 0.8 * dedans)
                 + c * exp(-r * r * 1.6) * 0.35;
        return fxAjout(col, (dedans * 0.9 + (1.0 - dedans) * exp(-(r - 1.0) * 5.0) * 0.5) * prm.a);
    }
    if (kind == 2) {
        float x = (uv.y - 0.5) * 2.0;
        float y = uv.x;
        vec3 col = mix(prsJoyau(prm.g), vec3(1.0), 0.25) * (exp(-x * x * 18.0) + 0.35 * exp(-x * x * 3.0));
        return fxAjout(col, pow(1.0 - y, 2.2) * smoothstep(0.0, 0.05, y) * 0.55 * prm.a);
    }
    if (kind == 3) {
        float st = exp(-abs(d.x) * 12.0) * exp(-abs(d.y) * 2.2) + exp(-abs(d.y) * 12.0) * exp(-abs(d.x) * 2.2) + exp(-dot(d, d) * 9.0);
        return fxAjout(mix(prsJoyau(prm.b), vec3(1.0), 0.55) * st, prm.g * prm.a);
    }
    if (kind == 4) return fxAjout(mix(prsJoyau(0.3), prsJoyau(0.55), 0.5) * exp(-dot(d, d) * 2.6), prm.g * prm.a);
    return vec4(0.0);
}
vec4 fxShade(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    return fxPrisme(kind, prm, uv, n, v, sd, t);
}
void main() {
    int kind = int(vColor.r * 255.0 + 0.5);
    vec3 v = FxGui > 0.5 ? vec3(0.0, 0.0, 1.0) : normalize(-vView);
    vec3 n = normalize(vNormal);
    if (dot(n, v) < 0.0) {
        n = -n;
    }
    vec4 c = fxShade(kind, vColor, vUv, n, v, vSeed, FxTime);
    float near = FxGui > 0.5 ? 1.0 : smoothstep(0.05, 0.16, length(vView));
    if (FxFp > 0.5) {
        near *= FxFp < 1.5 ? smoothstep(0.24, 0.62, length(vView)) : smoothstep(0.1 * FxScale, 0.26 * FxScale, length(vView));
        if (FxFp < 1.5) {
            float tanA = length(vView.xy) / max(-vView.z, 0.001);
            near *= smoothstep(0.09, 0.32, tanA);
        }
    }
    c.a *= near * FxFade;
    if (c.a <= 0.004) {
        discard;
    }
    fragColor = c;
}
