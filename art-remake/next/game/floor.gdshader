shader_type spatial;
#include "res://noise.gdshaderinc"
varying vec3 wp;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment(){
	vec2 p=wp.xz;
	float r=length(p);
	float sq=max(abs(p.x),abs(p.y));
	float px=max(fwidth(p.x),fwidth(p.y));
	vec2 q=vec2(p.x/1.48,p.y/0.92);
	q.x+=mod(floor(q.y),2.)*0.5;
	vec2 e=0.5-abs(fract(q)-0.5);
	float gap=1.0-smoothstep(0.004,0.014+px,min(e.x*1.48,e.y*0.92));
	float v=h2(floor(q));
	vec3 c=mix(vec3(0.51,0.36,0.24),vec3(0.61,0.46,0.318),v);
	c*=0.925+0.15*vn(vec3(p*0.77,0.1));
	c*=1.0-0.24*gap*(1.0-smoothstep(0.0,0.07,px));
	float rough=0.86;
	float edge=min(abs(sq-16.34),abs(r-4.55));
	c=mix(c,vec3(0.31,0.26,0.205),0.63*(1.0-smoothstep(0.09,0.105+px,edge)));
	c=mix(c,vec3(0.69,0.55,0.37),1.0-smoothstep(0.022,0.033+px,abs(edge-0.16)));
	if(sq>16.5) c*=vec3(0.86,0.88,0.92);
	if(r<3.16){
		float fade;
		float z=zellige(p*1.82,fade);
		vec3 tile=z<0.5?vec3(0.35,0.3,0.21):(z<1.5?vec3(0.03,0.28,0.32):(z<2.5?vec3(0.88,0.755,0.53):(z<3.5?vec3(0.035,0.14,0.22):vec3(0.72,0.28,0.045))));
		c=mix(vec3(0.45,0.29,0.14),mix(vec3(.2,.42,.43),tile,fade),smoothstep(0.08,0.115+px,3.16-r));
		rough=0.44;
	}
	ALBEDO=c;
	SPECULAR=0.21;
	ROUGHNESS=rough;
}
