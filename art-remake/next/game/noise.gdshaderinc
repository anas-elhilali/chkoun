float h3(vec3 p){p=fract(p*0.3183+0.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float h2(vec2 p){return h3(vec3(p,1.7));}
float vn(vec3 x){vec3 i=floor(x);vec3 f=fract(x);f=f*f*(3.0-2.0*f);
	return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return vn(p)*0.55+vn(p*2.1+3.1)*0.28+vn(p*4.3+7.7)*0.17;}
// Eight-point zellige star. Returns 0 grout, 1 cross, 2 star, 3 inner star, 4 heart
float zellige(vec2 uv,out float fade){
	vec2 q=abs(fract(uv)-0.5);
	float s=min(max(q.x,q.y),(q.x+q.y)*0.7071);
	float w=max(fwidth(uv.x),fwidth(uv.y));
	fade=1.0-smoothstep(0.12,0.4,w);
	float g=0.016;
	if(abs(s-0.345)<g||abs(s-0.225)<g||abs(s-0.10)<g*0.8)return 0.0;
	if(s>0.345)return min(q.x,q.y)<g*0.5?0.0:1.0;
	return s>0.225?2.0:(s>0.10?3.0:4.0);
}
