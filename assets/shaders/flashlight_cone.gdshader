shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;

uniform vec4 beam_color : source_color = vec4(1.0, 0.92, 0.78, 0.15);
uniform float fade_power : hint_range(0.5, 4.0) = 1.8;

void fragment() {
    float fresnel = pow(abs(dot(NORMAL, VIEW)), fade_power);
    float dist_fade = clamp(1.0 - UV.y, 0.0, 1.0);
    float dust = 0.85 + 0.15 * sin(UV.y * 18.0 - TIME * 1.4) * cos(UV.x * 12.0 + TIME * 0.7);
    float intensity: float = beam_color.a * fresnel * dist_fade * dust;
    ALBEDO = beam_color.rgb * intensity;
    ALPHA = intensity;
}
