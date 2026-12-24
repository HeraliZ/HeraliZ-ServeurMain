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
float h1(float p) { return fract(sin(p * 91.3458) * 47453.5453); }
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
float featherMask(vec2 uv, float seed) {
    float v = uv.y;
    float w = 0.5 * sin(3.14159 * pow(clamp(v, 0.0, 1.0), 0.55)) * (0.5 + 0.5 * smoothstep(0.0, 0.2, v));
    float x = abs(uv.x - 0.5);
    float body = smoothstep(w, w - 0.08, x);
    float barbs = 0.85 + 0.15 * sin((v * 40.0 + x * 18.0) + seed);
    float gap = step(0.93, h1(floor(v * 14.0) + seed * 3.0)) * step(0.18, x);
    return body * barbs * (1.0 - gap);
}
vec4 fxSeraph(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    vec3 white = hexc(0xfffbf0), cream = hexc(0xf2e2bd), gold = hexc(0xf5c451), sky = hexc(0xcfe6ff);
    if (kind == 1 || kind == 2) {
        float m = featherMask(uv, sd.x * 0.1);
        float rachis = smoothstep(0.03, 0.0, abs(uv.x - 0.5)) * (1.0 - uv.y);
        if (kind == 1) {
            vec3 col = mix(white, mix(cream, sky, 0.5), 0.25 * prm.g + 0.15 * (1.0 - uv.y));
            col = mix(col, gold, rachis * 0.5 + smoothstep(0.8, 1.0, uv.y) * 0.5);
            return vec4(col * 1.05 * mix(0.6, 1.0, FxLight), m * 0.95 * prm.a);
        }
        float edge = m * smoothstep(0.2, 0.5, abs(uv.x - 0.5) * 2.0 + uv.y * 0.4);
        float shimmer = 0.6 + 0.4 * sin(t * 2.0 + uv.y * 6.0 + sd.x);
        return vec4(mix(gold, sky, 0.3), edge * 0.28 * shimmer * prm.a);
    }
    if (kind == 3) return vec4(litSolid(gold, n, v, 1.0, 1.3) + gold * 0.25, 1.0);
    if (kind == 4) return vec4(mix(gold, white, 0.3), pow(1.0 - fres(n, v, 1.0), 3.0) * 0.35);
    if (kind == 5) return vec4(mix(gold, white, 0.6), softGlow(uv, 6.0) * prm.g * 0.8);
    if (kind == 6) {
        float m = featherMask(uv, sd.x * 0.1);
        if (m < 0.42) return vec4(0.0);
        float rachis = smoothstep(0.035, 0.0, abs(uv.x - 0.5)) * (1.0 - uv.y * 0.6);
        vec3 col = mix(cream, white, smoothstep(0.0, 0.65, uv.y));
        col = mix(col, mix(cream, sky, 0.45), 0.2 * (0.5 + 0.5 * sin(sd.x * 1.7)));
        col = mix(col, gold, rachis * 0.55 + smoothstep(0.86, 1.0, uv.y) * 0.3 + 0.18 * prm.g);
        vec3 lit = litSolid(col, n, v, 0.1, 0.35);
        return vec4(mix(lit, col * mix(0.55, 1.0, FxLight), 0.4) + col * 0.1, 1.0);
    }
    return vec4(0.0);
}
vec4 fxShade(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    return fxSeraph(kind, prm, uv, n, v, sd, t);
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
