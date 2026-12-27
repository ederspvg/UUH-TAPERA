shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_toon, specular_toon;

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap;
uniform sampler2D roughness_texture : hint_roughness_r, filter_linear_mipmap;
uniform sampler2D normal_texture : hint_normal, filter_linear_mipmap;

uniform vec4 albedo_tint : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform vec4 shadow_color : source_color = vec4(0.16, 0.18, 0.34, 1.0);
uniform float shadow_threshold : hint_range(0.0, 1.0) = 0.45;
uniform float shadow_smoothness : hint_range(0.01, 0.5) = 0.12;
// UPD-240 (estudo WAU/Trollhunters): piso da sombra quase preto absoluto —
// a sombra le pelo matiz frio escuro, nao por cinza medio lavado.
uniform float shadow_floor : hint_range(0.0, 0.6) = 0.18;

uniform vec4 rim_color : source_color = vec4(0.25, 0.85, 0.95, 1.0);
uniform float rim_intensity : hint_range(0.0, 5.0) = 1.2;
uniform float rim_threshold : hint_range(0.0, 1.0) = 0.65;
uniform float rim_smoothness : hint_range(0.01, 0.5) = 0.15;

uniform float roughness_multiplier : hint_range(0.0, 1.0) = 0.9;
uniform float specular_intensity : hint_range(0.0, 1.0) = 0.15;

uniform float hatch_strength : hint_range(0.0, 1.0) = 0.80;
uniform float hatch_scale : hint_range(0.5, 4.0) = 1.0;
uniform float hatch_width : hint_range(0.02, 0.4) = 0.20;
// Segunda diagonal (hachura cruzada) so no nucleo da sombra profunda (WAU).
uniform float hatch_cross_strength : hint_range(0.0, 1.0) = 0.45;
uniform float eye_readability : hint_range(0.0, 1.0) = 1.0;
// Linha de nanquim estilo graphic novel (WAU): faixa preta fina no terminador
// luz/sombra + hachura fina so no nucleo da sombra; desligavel por malha.
uniform float ink_strength : hint_range(0.0, 1.5) = 0.70;
uniform float ink_band_width : hint_range(0.02, 0.4) = 0.09;
uniform float ink_exempt : hint_range(0.0, 1.0) = 0.0;
// UPD-195 (dia/noite): o mesmo shader serve p/ sol forte e p/ neon noturno sem
// estourar o dia nem apagar a noite — compressao suave so acima do joelho.
uniform float highlight_rolloff : hint_range(0.0, 1.5) = 0.55;
// UPD-240: cores mais vivas (referencias WAU/Trollhunters) sem lavar o dia.
// 1.16 estourou o telhado de barro no por-do-sol; 1.12 e o compromisso medido.
uniform float saturation_boost : hint_range(0.5, 1.6) = 1.12;
uniform float shadow_tint_gain : hint_range(0.0, 2.0) = 1.15;

varying vec2 hatch_fc;
varying float hatch_depth;
varying float eye_mask_v;

void vertex() {
    vec4 clip_pos = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
    hatch_fc = (clip_pos.xy / clip_pos.w * 0.5 + 0.5) * VIEWPORT_SIZE;
    hatch_depth = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
    // Mascara dos olhos calculada no vertex (garante o valor no light()):
    // ilhas dos globos no atlas do corpo (u .008-.153, v Godot .359-.460).
    float eye_u = smoothstep(0.004, 0.010, UV.x) * (1.0 - smoothstep(0.151, 0.157, UV.x));
    float eye_v = smoothstep(0.359, 0.365, UV.y) * (1.0 - smoothstep(0.454, 0.460, UV.y));
    eye_mask_v = eye_u * eye_v * eye_readability;
}

void fragment() {
    vec4 tex_color = texture(albedo_texture, UV) * albedo_tint;
    // Saturacao leve: o dia lavava as cores (sol+neblina); a noite mal percebe.
    float lum0 = dot(tex_color.rgb, vec3(0.299, 0.587, 0.114));
    tex_color.rgb = clamp(mix(vec3(lum0), tex_color.rgb, saturation_boost), 0.0, 1.0);
    ALBEDO = tex_color.rgb;

    // Mascara dos olhos vem do vertex (eye_mask_v); aqui so o levantamento do
    // albedo (iris escura x sombra = preto no toon; pow sobe a luminancia da ilha).
    ALBEDO = mix(ALBEDO, ALBEDO * (1.0 + 2.0 * (1.0 - ALBEDO)), eye_mask_v);



    float rough = texture(roughness_texture, UV).r * roughness_multiplier;
    ROUGHNESS = clamp(rough, 0.05, 1.0);

    ivec2 normal_size = textureSize(normal_texture, 0);
    if (normal_size.x > 0) {
        NORMAL_MAP = texture(normal_texture, UV).rgb;
    }
}

void light() {
    float NdotL = dot(NORMAL, LIGHT) * 0.5 + 0.5;
    // Rampa so pelo angulo (sem ATTENUATION): multiplicar pela atenuacao empurrava
    // tudo p/ abaixo do limiar a poucos metros e o tom nunca mudava com a direcao.
    float light_ramp = smoothstep(
        shadow_threshold - shadow_smoothness,
        shadow_threshold + shadow_smoothness,
        NdotL
    );
    float eye_boost = eye_mask_v;
    // Cel em 3 tons (WAU): posteriza a rampa em sombra/meio/luz com bordas suaves.
    float tone = smoothstep(0.32, 0.40, light_ramp) * 0.5 + smoothstep(0.68, 0.76, light_ramp) * 0.5;
    tone = mix(tone, max(tone, 0.85), eye_boost);
    light_ramp = tone;

    // Hachura estilo WAU: UMA diagonal fina que MULTIPLICA a contribuicao desta luz
    // (nunca substitui a base): so escurece onde nao ha luz forte por cima, entao o
    // risco aparece no nucleo da sombra e nao como grade sobre a area iluminada.
    float coord_a = (hatch_fc.x + hatch_fc.y) * 0.055 * hatch_scale;
    float diag_a = abs(fract(coord_a) - 0.5);
    float fw_a = max(fwidth(coord_a), 1e-4);
    float hatch_primary = 1.0 - smoothstep(hatch_width, hatch_width + fw_a, diag_a);
    // Fade de distancia maior (arquitetura vista a 10-20 m mantem a hachura;
    // fwidth suaviza a linha quando ela afina demais no pixel).
    float dist_fade = 1.0 - smoothstep(6.0, 20.0, hatch_depth);
    float ink_exempt_m = clamp(ink_exempt, 0.0, 1.0);
    float hatch_amt = hatch_primary * (1.0 - smoothstep(0.55, 0.95, tone)) * dist_fade * (1.0 - eye_boost) * (1.0 - ink_exempt_m);
    // Hachura cruzada: segunda diagonal so no nucleo da sombra (tone baixo).
    float coord_b = (hatch_fc.x - hatch_fc.y) * 0.055 * hatch_scale;
    float diag_b = abs(fract(coord_b) - 0.5);
    float fw_b = max(fwidth(coord_b), 1e-4);
    float hatch_cross_line = 1.0 - smoothstep(hatch_width, hatch_width + fw_b, diag_b);
    float hatch_cross_amt = hatch_cross_line * (1.0 - smoothstep(0.05, 0.35, tone)) * dist_fade * (1.0 - eye_boost) * (1.0 - ink_exempt_m);
    // Faixa de tinta fina no terminador (transicao sombra/meio desta luz).
    float ink_band = (1.0 - smoothstep(0.0, ink_band_width, abs(light_ramp - 0.25))) * (1.0 - eye_boost) * (1.0 - ink_exempt_m);

    vec3 tone_tint = mix(shadow_color.rgb * shadow_tint_gain, vec3(1.0), tone);
    float contour = (1.0 - clamp(hatch_amt * hatch_strength * 1.15, 0.0, 1.0))
        * (1.0 - clamp(hatch_cross_amt * hatch_cross_strength, 0.0, 1.0) * 0.9)
        * (1.0 - clamp(ink_band * ink_strength, 0.0, 1.0) * 0.85);
    vec3 diffuse = ALBEDO * LIGHT_COLOR * ATTENUATION * tone_tint * mix(shadow_floor, 1.0, tone) * contour;
    // Joelho do dia: luz fraca (noite) passa intacta; sol forte comprime suave
    // pela luminancia (preserva o matiz em vez de estourar p/ branco).
    float dlum = dot(diffuse, vec3(0.299, 0.587, 0.114));
    float soft = 1.0 / (1.0 + max(dlum - 0.62, 0.0) * highlight_rolloff * 2.2);
    diffuse = mix(diffuse, diffuse * soft, clamp(highlight_rolloff * 2.2, 0.0, 1.0) * step(0.001, highlight_rolloff));
    DIFFUSE_LIGHT += diffuse;
    if (eye_boost > 0.001) {
        DIFFUSE_LIGHT += ALBEDO * 1.05 * eye_boost * 0.9 * ATTENUATION;
    }

    vec3 H = normalize(VIEW + LIGHT);
    float NdotH = max(dot(NORMAL, H), 0.0);
    float spec_power = mix(64.0, 4.0, ROUGHNESS);
    float spec = pow(NdotH, spec_power) * step(0.5, light_ramp);
    SPECULAR_LIGHT += spec * specular_intensity * LIGHT_COLOR * ATTENUATION * soft;

    float NdotV = 1.0 - max(dot(NORMAL, VIEW), 0.0);
    float rim_factor = smoothstep(
        rim_threshold - rim_smoothness,
        rim_threshold + rim_smoothness,
        NdotV * light_ramp
    );
    DIFFUSE_LIGHT += rim_factor * rim_color.rgb * rim_intensity * ATTENUATION * (1.0 - ink_exempt_m * 0.85) * mix(1.0, soft, 0.5);
}
