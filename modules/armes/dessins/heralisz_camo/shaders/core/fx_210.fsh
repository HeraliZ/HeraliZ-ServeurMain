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
const float PI = 3.14159265;
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), u.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm3(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int k = 0; k < 3; k++) {
        v += a * vn(p);
        p = p * 2.07 + vec2(3.1, 1.3);
        a *= 0.5;
    }
    return v;
}
vec3 hexc(int h) {
    return vec3(float((h >> 16) & 255), float((h >> 8) & 255), float(h & 255)) / 255.0;
}
vec4 fxAjout(vec3 col, float a) {
    return vec4(col * a, a > 0.002 ? 1.0 : 0.0);
}
vec3 phxFeu(float x) {
    return mix(mix(hexc(0x3a0500), hexc(0xff4a00), smoothstep(0.0, 0.45, x)), mix(hexc(0xffb52a), hexc(0xfff3c8), smoothstep(0.72, 1.0, x)), smoothstep(0.4, 0.78, x));
}
vec4 fxPhenix(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    if (kind == 1) {
        float y = uv.y;
        float x = uv.x - 0.5;
        float s = sd.x * 0.37;
        float nz = fbm3(vec2(x * 5.0 + s * 7.1, y * 3.4 - t * 2.8 + s));
        float nz2 = fbm3(vec2(x * 11.0 - s, y * 7.0 - t * 4.1));
        float w = 0.5 * sin(PI * pow(clamp(y, 0.0, 1.0), 0.62)) * (0.62 + 0.55 * nz);
        float xx = x + (nz - 0.5) * 0.3 * y;
        float body = smoothstep(w, w * 0.25, abs(xx));
        float tip = smoothstep(1.0, 0.55 + 0.3 * nz2, y);
        float root = smoothstep(0.0, 0.07, y);
        float rachis = exp(-pow(xx / 0.05, 2.0)) * (1.0 - y) * root;
        float heat = clamp(0.95 - 0.75 * y + 0.35 * (nz2 - 0.5) + 0.25 * rachis - 0.35 * abs(xx) / max(w, 0.05), 0.0, 1.0);
        return fxAjout(phxFeu(heat) * (1.0 + 0.6 * rachis), body * tip * root * (0.55 + 0.45 * heat) * (0.75 + 0.25 * prm.g) * prm.a);
    }
    vec2 d = uv * 2.0 - 1.0;
    float r2 = dot(d, d);
    if (kind == 2) {
        float fl = 0.65 + 0.35 * sin(t * 13.0 + sd.x * 3.7);
        return fxAjout(phxFeu(0.72 + 0.28 * prm.g) * (exp(-r2 * 9.0) * 1.4 + exp(-r2 * 2.2) * 0.35), prm.g * fl * prm.a);
    }
    if (kind == 3) return fxAjout(phxFeu(0.55) * exp(-r2 * 2.5), prm.g * prm.a);
    return vec4(0.0);
}
vec4 fxShade(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    return fxPhenix(kind, prm, uv, n, v, sd, t);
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
