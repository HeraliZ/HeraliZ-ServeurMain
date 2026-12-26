#version 150

#moj_import <heralisz_utils:cine.glsl>

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform vec4 Eclat;                      // part de la lumière cuite, part de l'ambiance, part des lampes, lumière propre (ampoules, ciel)
uniform vec2 Regle;                      // lampes à compter, part de la brume

in vec3 place;
in vec4 couleur;
in vec2 image;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, image) * couleur * ColorModulator;
    if (t.a < 0.05) {
        discard;
    }
    vec3 a = pow(t.rgb, vec3(2.2));
    vec3 v = -normalize(place);
    vec3 n = normalize(cross(dFdx(place), dFdy(place)));
    if (dot(n, v) < 0.0) {
        n = -n;
    }
    vec3 reflet;
    vec3 l = cine_lampes(place, n, v, 0.0, Regle.x, reflet) * Eclat.z + cine_ambiance(n, v) * Eclat.y;
    fragColor = vec4(cine_fin(a * (vec3(Eclat.x) + l + vec3(Eclat.w)), place, Regle.y), t.a);
}
