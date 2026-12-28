#version 150

#moj_import <heralisz_utils:cine.glsl>

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;

in vec3 place;
in vec4 couleur;
in vec2 image;
in vec3 sens;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, image) * couleur * ColorModulator;
    if (t.a < 0.5) {
        discard;
    }
    // le sang des vêtements et des visages (rouge franc ou gencives, vert et bleu voisins) : sombre et sec, comme celui des vitres ; peau intacte, et
    // l'orange (cheveux roux, tenue du prisonnier : presque pas de bleu) aussi, qui était assombri à tort avant le 28/12
    float vr = t.g / (t.r + 0.01);
    float orange = smoothstep(0.30, 0.36, vr) * (1.0 - smoothstep(0.35, 0.60, t.b / (t.g + 0.01)));
    float sang = (1.0 - smoothstep(0.40, 0.52, vr)) * smoothstep(0.12, 0.30, t.r) * (1.0 - orange);
    t.rgb = mix(t.rgb, t.rgb * 0.42 + vec3(0.030, 0.018, 0.016), sang);
    vec3 n = normalize(sens);
    vec3 v = -normalize(place);
    vec3 l = cine_lampes(place, n, 8.0) + cine_ambiance(n, v);
    vec3 c = pow(t.rgb, vec3(2.2)) * l;
    // sous la lampe de secours rouge de la cabine, le sang sortait rouge vif (essai du 28/12) : il prend moins la lampe et reste presque brun
    float r = min(c.r, 0.09);
    c = mix(c, vec3(r, r * 0.30, r * 0.20), sang);
    fragColor = vec4(cine_fin(c, place, 1.0), 1.0);
}
