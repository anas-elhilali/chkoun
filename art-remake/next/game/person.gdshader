shader_type spatial;
// Vertex data: COLOR.rgb base colour, COLOR.a the material
// (1.0 skin, 0.8 felt, 0.6 hair, 0.4 leather, 0.2 gold, 0.0 glossy)
// UV rest position (x, height) in metres, UV2 (depth, occlusion)
instance uniform float fade = 1.0;
varying vec3 at;
varying float open;

void vertex(){
	at=vec3(UV.x,UV.y,UV2.x);
	open=UV2.y;
}

float hash(vec3 p){
	p=fract(p*0.3183099+0.1);
	p*=17.0;
	return fract(p.x*p.y*p.z*(p.x+p.y+p.z));
}

float noise(vec3 p){
	vec3 i=floor(p);
	vec3 f=fract(p);
	f=f*f*(3.0-2.0*f);
	return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
		mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);
}

void fragment(){
	if(fade<0.99){
		// Fine see-through pattern, only for someone right against the camera
		float grain=fract(52.9829189*fract(dot(floor(FRAGCOORD.xy),vec2(0.06711056,0.00583715))));
		if(grain>fade)discard;
	}
	vec3 c=COLOR.rgb*mix(0.45,1.0,clamp(open,0.0,1.0));
	float kind=COLOR.a;
	float rim=pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),3.0);
	SPECULAR=0.3;
	if(kind>0.9){
		ROUGHNESS=0.5;
		SPECULAR=0.4;
		c+=vec3(0.16,0.035,0.012)*rim*0.55;
	}else if(kind>0.7){
		ROUGHNESS=0.92;
		SPECULAR=0.25;
		// Grain dies away before it can shimmer
		float spread=length(fwidth(at));
		float near=1.0-smoothstep(0.25,0.75,spread*150.0);
		float patchy=1.0-smoothstep(0.25,0.75,spread*28.0);
		if(patchy>0.0)c*=1.0+(noise(at*28.0)-0.5)*0.2*patchy;
		if(near>0.0){
			float h=noise(at*150.0);
			c*=1.0+(h-0.5)*0.14*near;
			vec3 across=dFdx(VERTEX);
			vec3 down=dFdy(VERTEX);
			vec3 a=cross(down,NORMAL);
			vec3 b=cross(NORMAL,across);
			float det=dot(across,a);
			vec3 slope=sign(det)*(a*dFdx(h)+b*dFdy(h))*0.0016*near;
			NORMAL=normalize(abs(det)*NORMAL-slope);
		}
		c+=c*rim*0.7;
	}else if(kind>0.5){
		ROUGHNESS=0.65;
		c+=c*rim*0.3;
	}else if(kind>0.3){
		ROUGHNESS=0.55;
		SPECULAR=0.4;
	}else if(kind>0.1){
		METALLIC=0.7;
		ROUGHNESS=0.32;
		SPECULAR=0.5;
	}else{
		ROUGHNESS=0.15;
		SPECULAR=0.6;
	}
	ALBEDO=c;
}
