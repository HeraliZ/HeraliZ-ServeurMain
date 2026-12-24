#version 150

// Vue à travers les lunettes de vision nocturne : une lecture d'image, un grain calculé, rien d'autre.
// Image du modèle : R = lumière du tube (sur 0,8), V = noir du bord, B = défauts du verre, A = 1 - reflet de la bague.
// Centre.w = 0 : intérieur du tube, ajouté à l'image du jeu (que la carte graphique multiplie par la part gardée) ;
// Centre.w = 1 : bord noir et reflet de la bague.

uniform sampler2D Sampler0;
uniform vec4 Voile;     // lumière du phosphore, force du grain
uniform vec4 Etat;      // allumage, éblouissement, tirage du grain (0 à 1), 1 / taille du grain (points d'écran)
uniform vec4 Centre;    // centre de l'éblouissement (dans l'image), largeur / hauteur de l'image, 0 tube ou 1 bord

in vec2 uv;

out vec4 fragColor;

// hasard entre -0,5 et 0,5, sans fonction lourde
float hasard(vec2 p) {
    vec2 q = fract(p * vec2(0.1031, 0.1130) + Etat.z);
    q += dot(q, q.yx + 33.33);
    return fract((q.x + q.y) * q.x) - 0.5;
}

void main() {
    vec4 t = texture(Sampler0, uv);
    if (Centre.w > 0.5) {
        fragColor = vec4(Voile.rgb * ((1.0 - t.a) * 2.0 * Etat.x), t.g);
        return;
    }
    float force = 1.25;
    if (Voile.a > 0.0) force += Voile.a * hasard(floor(gl_FragCoord.xy * Etat.w));
    vec3 lumiere = Voile.rgb * (t.r * Etat.x * force * (1.0 - 0.55 * t.b));
    if (Etat.y > 0.004) {       // lampe ou tir tout près : calculé seulement à ce moment-là
        vec2 d = (uv - Centre.xy) * vec2(Centre.z, 1.0);
        lumiere += (Voile.rgb * 1.1 + 0.12) * (Etat.y * exp(-dot(d, d) * 9.0) * step(0.02, t.r));
    }
    fragColor = vec4(lumiere, 1.0);
}
