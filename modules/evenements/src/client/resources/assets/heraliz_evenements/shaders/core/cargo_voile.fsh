#version 150

uniform sampler2D Sampler0;   // couleur, transparence
uniform sampler2D Sampler2;   // carte de lumière de Minecraft
uniform sampler2D Sampler3;   // éclairage du navire
uniform vec4 ColorModulator;
uniform vec4 FogColor;
uniform vec2 Genre;           // 0 matière, 1 inscription, 2 vitre, 4 image trouée ; coupe sous l'eau (1 : oui)

in vec3 depuisOeil;
in vec4 teinte;
in vec2 uv;
in vec2 uvLumiere;
in vec3 normale;
in float hauteur;

out vec4 fragColor;

void main() {
    if (Genre.y > 0.5 && hauteur < -0.12) {
        discard;
    }
    vec4 c = texture(Sampler0, uv);
    bool voile = Genre.x > 0.5 && Genre.x < 2.5;
    if (c.a < (voile ? 0.01 : 0.5)) {
        discard;
    }
    vec4 e = texture(Sampler3, uvLumiere);
    vec3 l = texture(Sampler2, e.rg * 0.9375 + 0.03125).rgb * vec3(1.0, 1.0 - 0.13 * e.a, 1.0 - 0.34 * e.a);
    vec3 o = c.rgb * teinte.rgb * l * e.b;
    float a = voile ? c.a : 1.0;
    if (Genre.x > 1.5 && Genre.x < 2.5) {                       // vitre : le ciel ou les lampes s'y reflètent, surtout de biais
        vec3 v = normalize(depuisOeil), n = normalize(normale);
        float nv = -dot(v, n), biais = pow(1.0 - clamp(nv, 0.0, 1.0), 5.0);
        float h = clamp((v.y + 2.0 * nv * n.y) * 1.405 + 0.306, 0.0, 1.0);
        float s = (0.10 + 0.75 * biais) * h * h * (3.0 - 2.0 * h);
        o += s * l;
        a = min(0.92, a + s * 0.55);
    }
    fragColor = vec4(mix(o, FogColor.rgb, teinte.a), a) * ColorModulator;
}
