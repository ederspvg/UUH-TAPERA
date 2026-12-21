shader_type spatial;
// Poça com reflexo SSR (screen-space reflection) via raymarch no espaço de vista.
// Adaptado do shader CC0 "Rain puddles with screen space reflection" (shadecore_dev, 2025),
// que inclui a implementação SSR de marcelb (godotshaders.com). Uso comercial livre (CC0).
// Funciona no renderer Compatibility: usa hint_screen_texture + hint_depth_texture.
render_mode blend_mix, depth_draw_opaque, unshaded, fog_disabled, cull_back;

uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D ripple_texture : source_color, repeat_enable, filter_linear_mipmap;

uniform vec3 deep_color : source_color = vec3(0.015, 0.050, 0.075);
uniform float reflectivity : hint_range(0.0, 2.5) = 1.6;
uniform float ripple_strength : hint_range(0.0, 1.0) = 0.35;
uniform float max_travel : hint_range(1.0, 80.0) = 40.0;
uniform int debug_mode : hint_range(0, 2) = 0; // 0 normal, 1 mascara de hit, 2 cor amostrada

varying vec3 view_pos;
varying mat4 proj_mat;
varying mat4 inv_proj_mat;

void vertex() {
	view_pos = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	proj_mat = PROJECTION_MATRIX;
	inv_proj_mat = INV_PROJECTION_MATRIX;
}

vec2 get_uv_from_view(vec3 p, mat4 proj_m) {
	vec4 c = proj_m * vec4(p, 1.0);
	vec2 ndc = c.xy / c.w;
	return ndc * 0.5 + 0.5;
}

vec3 get_view_from_uv(vec2 uv, float depth, mat4 inv_proj_m) {
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(uv * 2.0 - 1.0, depth * 2.0 - 1.0);
	#else
	vec3 ndc = vec3(uv * 2.0 - 1.0, depth);
	#endif
	vec4 v = inv_proj_m * vec4(ndc, 1.0);
	return v.xyz / v.w;
}

void fragment() {
	vec3 n = normalize(NORMAL);
	vec2 ripple_uv = UV * 0.8;
	vec3 ripple = texture(ripple_texture, ripple_uv).rgb;
	n = normalize(n + vec3(ripple.r - 0.5, ripple.g - 0.5, 0.0) * ripple_strength);

	vec3 v_dir = normalize(-view_pos);
	vec3 refl = reflect(-v_dir, n);

	float fresnel = pow(1.0 - clamp(dot(n, v_dir), 0.0, 1.0), 3.0);
	float strength = clamp(0.35 + fresnel * 0.65, 0.0, 1.0) * reflectivity;

	vec3 p = view_pos;
	float step_size = clamp(-view_pos.z * 0.045, 0.10, 0.9);
	vec3 hit_color = vec3(0.0);
	float hit = 0.0;
	for (int i = 0; i < 36; i++) {
		p += refl * step_size;
		if (-p.z > max_travel) {
			break;
		}
		vec2 suv = get_uv_from_view(p, proj_mat);
		if (suv.x < 0.02 || suv.x > 0.98 || suv.y < 0.02 || suv.y > 0.98) {
			break;
		}
		float d = textureLod(depth_texture, suv, 0.0).x;
		vec3 probe = get_view_from_uv(suv, d, inv_proj_mat);
		float diff = probe.z - p.z;
		if (diff >= 0.0 && diff < 6.0) {
			hit_color = textureLod(screen_texture, suv, 1.0).rgb;
			hit = 1.0;
			break;
		}
	}

	ALBEDO = mix(deep_color, hit_color, clamp(strength, 0.0, 1.0) * hit);
	ALPHA = mix(0.82, 0.96, hit);
	if (debug_mode == 1) {
		ALBEDO = vec3(hit, hit * 0.1, 0.0);
		ALPHA = 1.0;
	} else if (debug_mode == 2) {
		ALBEDO = hit_color;
		ALPHA = 1.0;
	}
}
