#version 150
// fichier généré par outils/generer_camos.py depuis outils/fx_gabarit.fsh (dossier du mod) : ne pas modifier ici
uniform float FxTime;
uniform float FxFade;
uniform float FxGui;
uniform float FxLight;
uniform float FxFp;
uniform float FxScale;
in vec4 vColor;
in vec2 vUv;
in vec3 vNormal;
in vec3 vView;
in vec2 vSeed;
out vec4 fragColor;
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
float fres(vec3 n, vec3 v, float p) {
    return pow(1.0 - clamp(abs(dot(n, v)), 0.0, 1.0), p);
}
vec3 studio(vec3 n, vec3 v) {
    vec3 r = reflect(-v, n);
    float y = r.y;
    vec3 sky = mix(vec3(0.42, 0.47, 0.56), vec3(0.97, 0.98, 1.0), smoothstep(0.15, 0.85, y));
    vec3 col = mix(vec3(0.04, 0.04, 0.05), sky, smoothstep(-0.2, 0.08, y));
    col += 1.1 * exp(-pow((y - 0.04) / 0.05, 2.0));
    col += 1.0 * exp(-pow((r.x - 0.45) / 0.14, 2.0)) * smoothstep(0.1, 0.5, y);
    col += 0.6 * exp(-pow((r.x + 0.6) / 0.1, 2.0)) * smoothstep(-0.1, 0.4, y);
    return col;
}
vec3 litSolid(vec3 base, vec3 n, vec3 v, float metal, float gloss) {
    vec3 L = normalize(vec3(0.35, 0.85, 0.45));
    float dif = 0.3 + 0.7 * max(dot(n, L), 0.0);
    vec3 env = studio(n, v);
    vec3 spec = env * mix(vec3(1.0), clamp(base * 1.6, 0.0, 1.5), metal);
    vec3 col = base * dif * (1.0 - 0.55 * metal) + spec * gloss * (0.2 + 0.8 * fres(n, v, 3.0)) * mix(0.3, 1.0, metal);
    return col * mix(0.3, 1.0, FxLight);
}
float dist01(vec2 uv) { return length(uv * 2.0 - 1.0); }
float softGlow(vec2 uv, float k) { float d = dist01(uv); return exp(-d * d * k); }
float flame(vec2 uv, float t, float seed) {
    float y = uv.y;
    float x = uv.x - 0.5;
    float nz = fbm3(vec2(x * 3.0 + seed * 7.13, y * 2.4 - t * 3.2));
    x += (nz - 0.5) * 0.45 * y;
    float w = 0.5 * (1.0 - y) * (0.7 + 0.6 * nz);
    float body = smoothstep(w, w * 0.2, abs(x));
    return body * smoothstep(0.0, 0.1, y) * smoothstep(1.0, 0.5 + 0.35 * nz, y);
}
vec3 fireRamp(float x) {
    return mix(mix(hexc(0x3a0200), hexc(0xff3a00), smoothstep(0.0, 0.45, x)), mix(hexc(0xffb020), hexc(0xfff4c0), smoothstep(0.7, 1.0, x)), smoothstep(0.4, 0.8, x));
}
vec4 fxInferno(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    if (kind == 1) {
        float heat = prm.g;
        float rust = fbm3(vec2(uv.x * 9.0 + sd.x, uv.y * 5.0));
        vec3 iron = mix(hexc(0x1b1512), hexc(0x3a2b22), rust);
        vec3 col = litSolid(iron, n, v, 0.6, 0.8);
        float glowPat = smoothstep(0.35, 0.8, heat) * (0.55 + 0.45 * rust);
        col += fireRamp(0.35 + 0.45 * glowPat) * glowPat * 1.2;
        return vec4(col, 1.0);
    }
    if (kind == 2) {
        float fl = flame(uv, t * 1.3, sd.x * 0.17);
        float core = flame(vec2(0.5 + (uv.x - 0.5) * 1.7, uv.y * 1.3), t * 1.3, sd.x * 0.17);
        vec3 col = fireRamp(0.3 + 0.7 * core);
        return vec4(col, fl * 0.95);
    }
    if (kind == 3) return vec4(fireRamp(0.6 + 0.4 * prm.g), softGlow(uv, 7.0) * prm.g);
    return vec4(0.0);
}
vec4 fxShade(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    return fxInferno(kind, prm, uv, n, v, sd, t);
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
