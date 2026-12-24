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
vec4 fxAbysses(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    if (kind == 1) {
        float x = (uv.y - 0.5) * 2.0;
        float y = uv.x;
        float core = exp(-x * x * 26.0);
        float glow = exp(-x * x * 3.5);
        float puls = pow(0.5 + 0.5 * sin((y * 3.2 - t * 0.9 + prm.g) * TAU), 6.0);
        vec3 tq = mix(hexc(0x12f2d0), hexc(0x3fb8ff), 0.5 + 0.5 * sin(y * 4.0 + prm.b * 6.0));
        vec3 col = tq * (glow * 0.45 + core * 0.9) + vec3(0.75, 1.0, 1.0) * core * puls * 0.9 + tq * glow * puls * 0.6;
        return fxAjout(col, smoothstep(0.0, 0.08, y) * pow(1.0 - y, 0.7) * prm.a);
    }
    if (kind == 2) {
        vec2 d = uv * 2.0 - 1.0;
        float r2 = dot(d, d);
        vec3 c = mix(hexc(0x6ff6ff), hexc(0x9d7bff), step(0.82, prm.b));
        return fxAjout(c * (exp(-r2 * 10.0) * 1.3 + exp(-r2 * 2.5) * 0.3), prm.g * prm.a);
    }
    return vec4(0.0);
}
vec4 fxShade(int kind, vec4 prm, vec2 uv, vec3 n, vec3 v, vec2 sd, float t) {
    return fxAbysses(kind, prm, uv, n, v, sd, t);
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
