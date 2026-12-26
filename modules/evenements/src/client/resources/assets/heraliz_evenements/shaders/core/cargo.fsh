#version 150

// Couleur cuite x lumière du bord (lampes, ciel, un rebond) passée par la carte de lumière de Minecraft : le jour, la nuit et l'orage suivent. Relief et brillance par point.
// Même calcul que outils/cargo/apercu2.py : les changer ensemble.

uniform sampler2D Sampler0;   // couleur, transparence
uniform sampler2D Sampler1;   // rugosité, relief y, métal, relief x (dans la transparence)
uniform sampler2D Sampler2;   // carte de lumière de Minecraft
uniform sampler2D Sampler3;   // éclairage du navire : lampes, ciel, contact, chaleur

uniform vec4 ColorModulator;
uniform vec4 FogColor;
uniform vec3 Brume;           // début, fin, force
uniform vec2 Genre;           // 0 matière, 1 décalcomanie, 2 verre, 3 lumière ; coupe sous l'eau (1 : oui)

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
    if (Genre.x < 0.5 ? c.a < 0.5 : c.a < 0.01) {
        discard;
    }
    vec4 e = texture(Sampler3, uvLumiere);
    vec3 l = texture(Sampler2, e.rg * (15.0 / 16.0) + 0.5 / 16.0).rgb;
    float chaud = e.a * min(1.0, e.r * 1.6);
    l *= vec3(1.0, 1.0 - 0.13 * chaud, 1.0 - 0.34 * chaud);
    float contact = 0.40 + 0.60 * e.b;
    if (Genre.x > 2.5) {
        l = vec3(1.0);
        contact = 1.0;
    }
    vec3 base = c.rgb * teinte.rgb * 1.35;      // teinte des sommets : 0 à 1,35
    float a = Genre.x < 0.5 || Genre.x > 2.5 ? 1.0 : c.a * teinte.a;

    // relief : repère tangent tiré des dérivées (rien de plus dans les sommets)
    // les transparences ont leur propre image, sans relief : verre lisse, inscriptions mates
    vec4 m = Genre.x > 0.5 && Genre.x < 2.5 ? vec4(Genre.x > 1.5 ? 0.05 : 0.8, 0.5, 0.0, 0.5) : texture(Sampler1, uv);
    vec3 n = normalize(normale);
    vec3 px = dFdx(depuisOeil), py = dFdy(depuisOeil);
    vec2 ux = dFdx(uv), uy = dFdy(uv);
    vec3 q1 = cross(py, n), q2 = cross(n, px);
    vec3 t = q1 * ux.x + q2 * uy.x, b = -(q1 * ux.y + q2 * uy.y);
    float k = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-20));
    vec2 r = vec2(m.a, m.g) * 2.0 - 1.0;
    n = normalize(n + (t * r.x + b * r.y) * k);

    float d = length(depuisOeil);
    vec3 v = depuisOeil / d;
    float nv = -dot(v, n);
    float ry = v.y + 2.0 * nv * n.y;
    float gl = 1.0 - m.r, metal = m.b;
    float fr = pow(1.0 - clamp(nv, 0.0, 1.0), 5.0);
    float f = 0.04 + (max(gl, 0.04) - 0.04) * fr;
    float h = clamp(ry * (0.55 + 0.9 * gl) + 0.42 - 0.12 * gl, 0.0, 1.0);
    h = h * h * (3.0 - 2.0 * h);
    float s = f * h * (0.55 + 0.85 * gl) * (1.0 - metal);
    if (Genre.x > 1.5 && Genre.x < 2.5) {
        s = (0.10 + 0.75 * fr) * h;
        a = min(0.92, a + s * 0.55);
    }
    vec3 o = base * l * contact * (1.0 - 0.55 * metal + metal * (0.25 + 1.55 * h)) + s * l;
    float br = clamp((d - Brume.x) / max(Brume.y - Brume.x, 0.001), 0.0, 1.0) * Brume.z;
    fragColor = vec4(mix(o, FogColor.rgb, br), a) * ColorModulator;
}
