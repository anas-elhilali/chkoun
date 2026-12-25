shader_type sky;
#include "res://noise.gdshaderinc"
void sky(){
	float h=max(EYEDIR.y,0.0);
	vec3 c=mix(vec3(0.73,0.74,0.63),vec3(0.09,0.42,0.69),smoothstep(0.0,0.26,h));
	c=mix(c,vec3(0.075,0.27,0.56),smoothstep(0.16,0.85,h));
	float s=max(dot(EYEDIR,LIGHT0_DIRECTION),0.0);
	c+=vec3(1.0,0.62,0.28)*(pow(s,7.0)*0.24+pow(s,700.0)*5.0);
	if(EYEDIR.y>0.02){
		vec2 q=EYEDIR.xz/(EYEDIR.y+0.22);
		float n=fbm(vec3(q*vec2(1.5,3.0)+TIME*0.006,2.0))+0.25*fbm(vec3(q*8.0,5.0));
		float a=smoothstep(0.62,0.95,n)*smoothstep(0.02,0.2,EYEDIR.y);
		c=mix(c,vec3(1.0,0.89,0.76),a*0.75);
	}
	COLOR=c;
}
