#version 330 core
// Terrain HeraliZ : prend la place du programme du terrain d'Embeddium 0.3.31 (fr.heralisz.utils.ambiance.Terrain). Tout est calculé par sommet, brume
// comprise. Interrupteur : /lumiere, heraliz_affichage-server.toml.

// sommets d'Embeddium : 20 octets (position, morceau et matière, couleur, image, lumière), ou le format large de Minecraft
#ifdef USE_VERTEX_COMPRESSION
in uvec4 a_PosId;
in vec4 a_Color;
in vec2 a_TexCoord;
in ivec2 a_LightCoord;
#else
in vec3 a_PosId;
in vec4 a_Color;
in vec2 a_TexCoord;
in uint a_LightCoord;
#endif

uniform mat4 u_ProjectionMatrix;
uniform mat4 u_ModelViewMatrix;
uniform vec3 u_RegionOffset;
uniform sampler2D u_LightTex;
uniform int u_FogShape;
uniform float u_FogStart;
uniform float u_FogEnd;
uniform vec4 u_FogColor;

// facteur de lumière des 32 sortes de faces selon l'heure (TableFaces) ; 1 partout : l'image d'avant
uniform vec4 u_Faces[32];
#ifndef PASSE_PLEINE
// place de la caméra dans une boucle de 256 blocs
uniform vec3 u_Camera;
#endif
#ifdef USE_FRAGMENT_DISCARD
// vent : poussée est-ouest et nord-sud, puis où en sont les deux vagues (0 à 1)
uniform vec4 u_Vent;
#endif

out vec4 v_Lumiere;    // ce qui multiplie l'image du bloc, et part de la brume
out vec2 v_TexCoord;
#ifdef USE_FRAGMENT_DISCARD
out vec2 v_Matiere;    // finesse de l'image (0 ou -4), opacité sous laquelle un point n'est pas dessiné
const float COUPURE[4] = float[4](0.0, 0.1, 0.5, 1.0);
#endif
#ifdef PASSE_TRANSPARENTE
out vec2 v_Opacite;    // opacité, clarté de l'écume
out vec4 v_Ajout;      // couleur ajoutée à l'image (ciel et soleil reflétés par l'eau), écume (négatif : aucune)

// dessus de l'eau (EauTerrain) : tout est calculé ici, un sommet par bloc ; par point de l'écran, il ne reste que l'image de l'eau, une addition et l'écume
uniform float u_Eau;             // 0 : eau d'avant (interrupteur, nuit) ; 1 : eau vivante
uniform vec3 u_CielMilieu;       // ciel à refléter : au-dessus de l'horizon, à l'horizon dos au soleil, à l'horizon côté soleil
uniform vec3 u_CielBas;
uniform vec3 u_CielBasSoleil;
uniform vec4 u_Soleil;           // direction, éclat
uniform vec3 u_SoleilCouleur;
uniform vec3 u_Vagues;           // où en sont les trois trains de vagues
// profondeur écrite dans les trois derniers bits de la hauteur (moins de 4 mm) : 0 au bord, puis 1, 2, 3, 5, 8, 13, 14 blocs et plus ; part du bleu du large
const float LARGE[8] = float[8](0.0, 0.32, 0.45, 0.57, 0.69, 0.81, 0.92, 1.0);
const vec3 IMAGE = vec3(0.800, 0.893, 0.714);         // couleur moyenne de l'image de l'eau
const float OPACITE = 0.706;                          // et son opacité

/** p : du regard vers ce point ; n : cran de profondeur ; lumiere : carte de lumière ; c : couleur d'avant, remplacée. */
void eau(vec3 p, uint n, vec3 lumiere, inout vec3 c) {
    float loin = length(p), large = LARGE[n], jour = dot(lumiere, vec3(0.2126, 0.7152, 0.0722));
    vec3 v = p / loin;
    // vagues : nombres entiers de tours en 256 blocs ; la première tord les deux autres, sinon leurs crêtes seraient des lignes droites
    vec2 q = (p.xz + u_Camera.xz) * (6.2831853 / 256.0);
    float houle = sin(dot(q, vec2(23.0, 16.0)) + u_Vagues.x);
    vec2 onde = sin(vec2(dot(q, vec2(-41.0, 52.0)), dot(q, vec2(74.0, 37.0))) + u_Vagues.yz + houle * vec2(0.9, -0.7));
    vec2 pente = (houle * vec2(0.022, 0.016) + onde.x * vec2(-0.026, 0.032) + onde.y * vec2(0.034, 0.018)) * min(48.0 / loin, 1.0);
    float face = max(-v.y - dot(v.xz, pente), 0.02), rase = 1.0 - face;
    float reflet = 0.04 + 0.30 * rase * rase * rase;                                 // 0,30 et pas plus : au ras de l'eau, un joueur ressortirait sur le reflet

    vec3 r = vec3(v.x + 2.0 * face * pente.x, abs(v.y + 2.0 * face), v.z + 2.0 * face * pente.y);
    float cote = max(v.x * sign(u_Soleil.x) + 0.26, 0.0) * 0.794;
    vec3 ciel = mix(mix(u_CielBas, u_CielBasSoleil, cote * cote), u_CielMilieu, clamp(r.y * 3.2, 0.0, 1.0)) * min(jour * 1.15, 1.0);
    // fond : vert clair au bord, bleu profond au large ; l'or du soir ne le verdit qu'à moitié
    vec3 fond = mix(vec3(0.20, 0.53, 0.59), vec3(0.03, 0.185, 0.385), large) * mix(lumiere, vec3(jour), 0.6);
    float s = max(dot(r, u_Soleil.xyz), 0.0);
    s *= s; s *= s; s *= s; s *= s;
    vec3 eclat = u_SoleilCouleur * (u_Soleil.w * jour * s * (0.10 + 0.55 * s * s * s));

    vec3 grain = fond * 0.62 + (ciel * reflet + eclat * 2.0) * (2.2 * min(24.0 / loin, 1.0));      // ce que le frémissement de l'image fait varier
    c = mix(c, grain, u_Eau);
    v_Ajout.rgb = (mix(fond, ciel, reflet) + eclat - grain * IMAGE) * u_Eau;
    v_Ajout.a = n == 0u ? 5.0 + 0.7 * onde.x + 0.6 * houle : 0.7 * onde.x + 0.6 * houle;           // le bord vaut 5 : seuil et finesse dans terrain.fsh
    v_Ajout.a = mix(-9.0, v_Ajout.a, u_Eau);
    v_Opacite = vec2(mix(v_Opacite.x, mix(mix(0.68, 0.90, large * large), 1.0, reflet) / OPACITE, u_Eau), jour);
}
#endif

void main() {
#ifdef USE_VERTEX_COMPRESSION
    vec3 p = vec3(a_PosId.xyz) * VERT_POS_SCALE + VERT_POS_OFFSET;
    v_TexCoord = a_TexCoord * VERT_TEX_SCALE;
    ivec2 clair = a_LightCoord;
    uint morceau = (a_PosId.w >> 8u) & 0xFFu, matiere = a_PosId.w & 0xFFu;
#else
    vec3 p = a_PosId;
    v_TexCoord = a_TexCoord;
    uint morceau = (a_LightCoord >> 8u) & 0xFFu, matiere = a_LightCoord & 0xFFu;
    ivec2 clair = ivec2((uvec2(a_LightCoord >> 16u) >> uvec2(0u, 8u)) & uvec2(0xFFu));
#endif
    p += u_RegionOffset + vec3((uvec3(morceau) >> uvec3(5u, 0u, 2u)) & uvec3(7u, 3u, 7u)) * 16.0;

#ifdef USE_FRAGMENT_DISCARD
    // feuillages et herbes : la souplesse du sommet est rangée dans son opacité (1 : ne bouge pas), qui ne sert pas dans cette passe
    vec3 lieu = p + u_Camera;
    vec2 vague = abs(fract(vec2(dot(lieu.xz, vec2(30.0, 17.0) / 256.0), dot(lieu, vec3(-52.0, 41.0, 84.0) / 256.0)) + u_Vent.zw) * 2.0 - 1.0);
    vague *= vague * (3.0 - 2.0 * vague);                                            // presque un sinus, pour bien moins cher
    p.xz += u_Vent.xy * ((1.0 - a_Color.a) * (vague.x * 2.0 + vague.y * 1.2 - 1.1));
#endif
    gl_Position = u_ProjectionMatrix * (u_ModelViewMatrix * vec4(p, 1.0));

    // lumière d'avant (carte de lumière x couleur du sommet), puis le côté face au soleil : seulement là où le ciel arrive (tout à partir du niveau 14, rien à 12).
    // Pareil à 14 et à 15 : sinon une bande restée à 15 le long d'un mur sous corniche ressortirait plus qu'avant
    vec3 lumiere = texture(u_LightTex, clamp(vec2(clair) / 256.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0))).rgb, c = a_Color.rgb * lumiere;
#ifdef PASSE_TRANSPARENTE
    v_Opacite = vec2(a_Color.a, 0.0);
    v_Ajout = vec4(0.0, 0.0, 0.0, -9.0);
#ifdef USE_VERTEX_COMPRESSION
    if (matiere >= 128u && u_Eau > 0.0) {
        eau(p, a_PosId.y & 7u, lumiere, c);
    }
#endif
#else
    c += c * (u_Faces[matiere >> 3u].rgb - 1.0) * clamp(float(clair.y) * (1.0 / 32.0) - 6.0, 0.0, 1.0);
#endif

    // brume : même début, même fin et même courbe qu'avant, mais calculée ici
#ifdef USE_FOG
    float loin = u_FogShape == 1 ? max(length(p.xz), abs(p.y)) : length(p);
    v_Lumiere = vec4(c, smoothstep(u_FogStart, u_FogEnd, loin) * u_FogColor.a);
#else
    v_Lumiere = vec4(c, 0.0);
#endif

#ifdef USE_FRAGMENT_DISCARD
    v_Matiere = vec2((matiere & 1u) != 0u ? 0.0 : -4.0, COUPURE[(matiere >> 1u) & 3u]);
#endif
}
