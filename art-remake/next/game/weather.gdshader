shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, depth_test_disabled, cull_disabled;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec4 rooms[6];
uniform bool outage;
uniform bool indoors;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float streaks(vec2 uv, float speed) {
	uv.x += uv.y * 0.14;
	float column = floor(uv.x);
	float seed = fract(sin(column * 43.17) * 4375.3);
	float y = fract(uv.y - TIME * speed * (0.75 + seed * 0.5) + seed * 31.0);
	float x = abs(fract(uv.x) - (0.15 + seed * 0.7));
	return (1.0 - smoothstep(0.0, 0.055, x)) * smoothstep(0.76, 1.0, y);
}

void fragment() {
	float depth = textureLod(depth_texture, SCREEN_UV, 0.0).r;
	vec3 ndc = vec3(SCREEN_UV, depth) * 2.0 - 1.0;
	#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
		ndc.z = depth;
	#endif
	vec4 view = INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	vec3 p = (INV_VIEW_MATRIX * vec4(view.xyz / max(view.w, 0.00001), 1.0)).xyz;
	float interior = 0.0;
	for (int i = 0; i < 6; i++) {
		vec2 edge = min(p.xz - rooms[i].xy, rooms[i].zw - p.xz);
		interior = max(interior, smoothstep(-0.1, 0.4, min(edge.x, edge.y)));
	}
	if (outage) {
		ALBEDO = vec3(0.003, 0.006, 0.018);
		ALPHA = interior * 0.92;
	} else {
		vec2 uv = SCREEN_UV * VIEWPORT_SIZE / 720.0;
		float rain = streaks(uv * vec2(58.0, 5.0), 5.8) + streaks(uv * vec2(97.0, 8.0), 7.5);
		float exposed = indoors ? 1.0 - interior : 1.0;
		ALBEDO = mix(vec3(0.04,0.10,0.18), vec3(0.68,0.84,1.0), rain);
		ALPHA = exposed * (0.26 + rain * 0.26);
	}
}
