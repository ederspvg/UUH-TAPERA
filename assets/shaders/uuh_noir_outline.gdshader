shader_type spatial;
render_mode cull_front, unshaded;

uniform vec4 outline_color : source_color = vec4(0.01, 0.01, 0.015, 1.0);
uniform float outline_width : hint_range(0.0, 0.01) = 0.0025;

void vertex() {
    VERTEX += normalize(NORMAL) * outline_width;
}

void fragment() {
    ALBEDO = outline_color.rgb;
}
