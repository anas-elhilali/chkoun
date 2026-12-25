shader_type spatial;
#include "res://noise.gdshaderinc"
// Instance alpha: 1 painted, .9 plaster, .8 stone, .7 wood, .6 cloth, .5 leaf, .4 zellige, .3 metal, .2 glow, .1 water
varying flat vec4 tint;
varying vec3 wp;
varying vec3 wn;
varying vec3 lp;
void vertex(){
	tint=vec4(pow(COLOR.rgb,vec3(2.2)),COLOR.a);
	lp=VERTEX;
	wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	if(tint.a>0.45&&tint.a<0.55){
		vec3 sway=vec3(sin(TIME*1.1+wp.x*0.7+wp.z),0.0,cos(TIME*0.9+wp.z*0.8))*0.014*max(0.0,wp.y-1.0);
		VERTEX+=(inverse(MODEL_MATRIX)*vec4(sway,0.0)).xyz;
	}
}
void fragment(){
	vec3 c=tint.rgb;
	int k=int(round(tint.a*10.0));
	vec3 an=abs(wn);
	vec2 uv=an.y>0.7?wp.xz:(an.x>an.z?wp.zy:wp.xy);
	float dist=length(VERTEX);
	float near=1.0-smoothstep(9.0,24.0,dist);
	ROUGHNESS=0.88;
	SPECULAR=0.25;
	float bump=0.0;
	if(k==1 && wp.y < -0.75){
		float ripple=vn(vec3(wp.xz*vec2(.55,3.4)+TIME*vec2(.19,.53),0.6));
		float patch=vn(vec3(wp.xz*.074,1.4));
		c=mix(vec3(.016,.335,.405),vec3(.017,.15,.315),smoothstep(20.,89.,-wp.z));
		c*=0.8+0.36*patch;
		c+=vec3(.11,.17,.16)*smoothstep(.68,.78,ripple)*(1.-smoothstep(21.,68.,dist));
		c=mix(c,vec3(.29,.63,.69),smoothstep(52.,170.,dist));
		ROUGHNESS=0.61;
		SPECULAR=0.12;
	}else if(k==9){
		float big=fbm(wp*0.55);
		float mid=fbm(wp*vec3(2.6,1.7,2.6)+4.0);
		float drip=vn(vec3(uv.x*3.6,uv.y*0.35,2.0));
		c*=0.78+0.44*big;
		c=mix(c,c*vec3(1.16,1.05,0.92),smoothstep(0.45,0.75,mid));
		c*=1.0-0.2*smoothstep(0.55,0.95,drip)*smoothstep(0.0,3.0,wp.y);
		c*=mix(0.66,1.0,smoothstep(0.0,1.5,wp.y+big*0.7));
		// Patches where the render has fallen off the brick
		float hole=smoothstep(0.74,0.8,fbm(wp*0.9+vec3(11.0,3.0,5.0)));
		vec2 b=uv*vec2(3.4,9.0);b.x+=0.5*mod(floor(b.y),2.0);
		vec2 f=abs(fract(b)-0.5);
		float mortar=max(smoothstep(0.43,0.48,f.x),smoothstep(0.36,0.46,f.y));
		vec3 brick=mix(vec3(0.42,0.16,0.085)*(0.7+0.6*h2(floor(b))),vec3(0.5,0.34,0.22),mortar);
		c=mix(c,brick,hole*step(an.y,0.7));
		bump=mid*0.5+vn(wp*17.0)*0.16-hole*(0.5+0.4*mortar);
	}else if(k==8){
		float n=fbm(wp*3.0);c*=0.76+0.48*n;bump=n*0.7+vn(wp*22.0)*0.15;
	}else if(k==7){
		vec3 g=an.y>0.7?wp*vec3(2.0,1.0,26.0):(an.x>an.z?wp*vec3(1.0,24.0,2.0):wp*vec3(2.0,24.0,1.0));
		float n=fbm(g);c*=0.62+0.72*n;ROUGHNESS=0.7;bump=n*0.6;
	}else if(k==6){
		float n=fbm(wp*1.7);c*=0.88+0.24*n;
		float fr=length(fwidth(uv));
		c*=1.0+0.09*sin(uv.x*230.0)*sin(uv.y*230.0)*(1.0-smoothstep(0.004,0.011,fr));
		ROUGHNESS=0.96;
		if(!FRONT_FACING)NORMAL=-NORMAL;
		BACKLIGHT=c*0.45;
	}else if(k==5){
		c*=0.66+0.7*vn(wp*2.3);ROUGHNESS=0.6;
		BACKLIGHT=c*vec3(0.7,0.9,0.25);
	}else if(k==4){
		float fade;float z=zellige(uv*3.2,fade);
		vec3 cream=vec3(0.86,0.76,0.56);
		vec3 t=z<0.5?vec3(0.55,0.46,0.34):(z<1.5?c:(z<2.5?cream:(z<3.5?c*0.45+vec3(0.0,0.015,0.04):vec3(0.72,0.33,0.06))));
		t*=0.82+0.36*h2(floor(uv*9.6));
		c=mix(mix(c,cream,0.35)*0.85,t,fade);ROUGHNESS=z<0.5?0.9:0.22;SPECULAR=0.5;
		bump=z<0.5?-0.25*fade:0.0;
	}else if(k==3){
		METALLIC=0.75;ROUGHNESS=0.34;c*=0.8+0.4*vn(wp*9.0);
	}else if(k==2){
		EMISSION=c*2.4;
	}else if(k==1){
		float a=vn(vec3(wp.xz*6.0,TIME*0.9))+vn(vec3(wp.xz*11.0-TIME*0.5,TIME*1.3))*0.5;
		c=mix(c*0.55,c*1.5,smoothstep(0.35,1.25,a));ROUGHNESS=0.35;SPECULAR=0.21;bump=a*0.12;
		c+=smoothstep(1.13,1.3,a)*0.16;
	}else{
		c*=0.88+0.24*vn(wp*3.1);ROUGHNESS=0.72;
	}
	if(bump!=0.0){
		vec3 dx=dFdx(VERTEX);vec3 dy=dFdy(VERTEX);
		float hx=dFdx(bump)*0.045;float hy=dFdy(bump)*0.045;
		vec3 r1=cross(dy,NORMAL);vec3 r2=cross(NORMAL,dx);float det=dot(dx,r1);
		vec3 g=sign(det)*(hx*r1+hy*r2);
		NORMAL=normalize(mix(NORMAL,normalize(abs(det)*NORMAL-g),near));
	}
	ALBEDO=c;
}
