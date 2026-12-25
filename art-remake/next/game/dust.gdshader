shader_type spatial;
render_mode unshaded,cull_disabled,shadows_disabled;
#include "res://noise.gdshaderinc"
// Opaque on purpose: what stops a bullet has to stop the eye at every graphics level
varying vec3 wp;
varying vec3 wn;
void vertex(){
	wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	float lump=fbm(wp*2.1+vec3(0.0,-TIME*0.7,TIME*0.3));
	VERTEX+=NORMAL*(lump-0.5)*0.2;
}
void fragment(){
	vec3 drift=wp+vec3(TIME*0.25,-TIME*0.5,0.0);
	float big=fbm(drift*1.3);
	float fine=fbm(drift*4.5+7.0);
	vec3 n=normalize(FRONT_FACING?wn:-wn);
	float sun=dot(n,normalize(vec3(-0.6,0.65,0.47)))*0.5+0.5;
	float t=clamp((big-0.5)*1.9+(fine-0.5)*0.9+sun*0.35+wp.y*0.12,0.0,1.0);
	vec3 c=mix(vec3(0.27,0.065,0.02),vec3(0.66,0.24,0.045),smoothstep(0.0,0.6,t));
	c=mix(c,vec3(0.93,0.55,0.19),smoothstep(0.55,1.0,t));
	ALBEDO=c;
}
