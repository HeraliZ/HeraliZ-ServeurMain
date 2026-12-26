#version 330 core
// Terrain HeraliZ, par point de l'écran : l'image du bloc, sa lumière, une courbe de couleur douce, la brume. Voir terrain.vsh.

in vec4 v_Lumiere;
in vec2 v_TexCoord;
#ifdef USE_FRAGMENT_DISCARD
in vec2 v_Matiere;
#endif
#ifdef PASSE_TRANSPARENTE
in float v_Opacite;
in vec3 v_Vue;
in vec4 v_Eau;
#endif

uniform sampler2D u_BlockTex;
uniform vec4 u_FogColor;
// courbe de couleur, la même que celle des entités (ProgrammesEntites) : contraste, saturation ; 0 : l'image d'avant (la nuit)
uniform vec2 u_Courbe;

#ifdef PASSE_TRANSPARENTE
// eau (EauVivante) : ciel à refléter (haut, milieu, bas dos au soleil, bas face à lui), soleil (direction, éclat) et sa couleur, où en sont les vagues
uniform vec3 u_CielHaut;
uniform vec3 u_CielMilieu;
uniform vec3 u_CielBas;
uniform vec3 u_CielBasSoleil;
uniform vec4 u_Soleil;
uniform vec3 u_SoleilCouleur;
uniform vec4 u_Vagues;

/** Le dessus de l'eau. lumiere : carte de lumière à cet endroit ; grain : l'image de l'eau, dont on garde le frémissement. */
vec4 eau(vec3 lumiere, float grain) {
    float loin = length(v_Vue);
    vec3 v = v_Vue / loin;
    // quatre trains de vagues, chacun d'un nombre entier de tours en 256 blocs ; les plus courts s'effacent au loin, sinon ils scintillent
    vec2 q = v_Eau.xy * (6.2831853 / 256.0);
    q += 0.055 * sin(q.yx * vec2(9.0, 11.0) + u_Vagues.xy * 0.25);                   // les crêtes ondulent : pas de lignes droites jusqu'à l'horizon
    vec4 onde = sin(vec4(dot(q, vec2(31.0, 22.0)), dot(q, vec2(-57.0, 71.0)), dot(q, vec2(151.0, 98.0)), dot(q, vec2(-203.0, 171.0))) + u_Vagues);
    vec4 force = vec4(0.024, 0.036, 0.034, 0.030) * clamp(vec4(42.0, 55.0, 36.0, 28.0) / loin, 0.0, 1.0);
    vec2 pente = vec2(dot(onde * force, vec4(0.81, -0.62, 0.84, -0.76)), dot(onde * force, vec4(0.58, 0.78, 0.54, 0.64))) + (grain - 0.86) * 0.35 * clamp(20.0 / loin, 0.0, 1.0);
    vec3 n = normalize(vec3(pente.x, 1.0, pente.y));
    float face = max(-dot(v, n), 0.02), rase = 1.0 - face;
    float reflet = 0.04 + 0.30 * rase * rase * rase;                                 // 0,30 et pas plus : au ras de l'eau, un joueur ressortirait sur le reflet

    // ciel dans la direction du reflet : mêmes couleurs que le vrai (ciel_degrade)
    vec3 r = reflect(v, n);
    r.y = abs(r.y);
    float cote = max(r.x * sign(u_Soleil.x) * inversesqrt(max(dot(r.xz, r.xz), 1e-6)) + 0.26, 0.0) * 0.794;
    vec3 ciel = mix(mix(u_CielBas, u_CielBasSoleil, cote * cote), u_CielMilieu, smoothstep(0.02, 0.30, r.y));
    ciel = mix(ciel, u_CielHaut, smoothstep(0.25, 0.85, r.y));

    // fond : vert clair et transparent au bord, bleu nuit et plus couvert au large
    float p = v_Eau.z;
    vec3 fond = mix(vec3(0.20, 0.50, 0.51), vec3(0.03, 0.18, 0.34), sqrt(p)) * lumiere * (0.55 + 0.52 * grain);
    float couvre = mix(0.68, 0.90, p);                                               // 0,70 avant : un nageur sous l'eau ne se voit pas mieux
    float jour = dot(lumiere, vec3(0.333));
    vec3 c = mix(fond, ciel * min(jour * 1.15, 1.0), reflet);

    // éclats du soleil
    float s = max(dot(r, u_Soleil.xyz), 0.0);
    s *= s; s *= s; s *= s; s *= s;
    c += u_SoleilCouleur * (0.10 * s + 1.1 * pow(s, 14.0)) * u_Soleil.w * jour;

    // écume : une frange claire et irrégulière le long du bord, qui avance et recule
    float bord = v_Eau.w + 0.13 * onde.y + 0.10 * onde.z + 0.07 * onde.x + (grain - 0.86) * 0.9;
    float ecume = smoothstep(0.72, 0.92, bord) * 0.62 + smoothstep(0.44, 0.48, bord) * (1.0 - smoothstep(0.48, 0.56, bord)) * 0.22;
    c = mix(c, vec3(0.88, 0.92, 0.92) * lumiere, ecume);
    return vec4(c, max(mix(couvre, 1.0, reflet), ecume * 0.9));
}
#endif

out vec4 fragColor;

void main() {
#ifdef USE_FRAGMENT_DISCARD
    vec4 c = texture(u_BlockTex, v_TexCoord, v_Matiere.x);
    if (c.a < v_Matiere.y) {
        discard;
    }
#else
    vec4 c = texture(u_BlockTex, v_TexCoord);
#endif
#ifdef PASSE_TRANSPARENTE
    c.a *= v_Opacite;
    if (v_Eau.z >= 0.0) {
        c = eau(v_Lumiere.rgb, c.g);
    } else {
        c.rgb *= v_Lumiere.rgb;
    }
#else
    c.rgb *= v_Lumiere.rgb;
#endif
    float clarte = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));                          // la courbe : les clairs montent, les noirs restent, jamais plus sombre
    c.rgb = c.rgb * (1.0 + u_Courbe.y + u_Courbe.x * clarte * (1.0 - clarte)) - u_Courbe.y * clarte;
    fragColor = vec4(mix(c.rgb, u_FogColor.rgb, v_Lumiere.a), c.a);
}
