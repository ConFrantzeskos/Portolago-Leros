#include <metal_stdlib>
using namespace metal;
struct Mesh {packed_float3 p;packed_float3 n;float material;};
struct Pose {float4 eye,right,up,front;};
struct Out { float4 pos [[position]]; float3 p; half3 n; uint id [[flat]];};
constant float aspect=16.0/9.0;
constant float3 centre=float3(-4,0,9);
constant float3 origin=float3(-28,-20,-2);
constant float3 extent=float3(48,40,24);
constant float3 sun=float3(0.4302675245115779,-0.601727515482357,0.6728995872060767);
float3 view(float3 pos,constant Pose& c){
 float3 p=pos-c.eye.xyz;return float3(dot(p,c.right.xyz),dot(p,c.up.xyz),dot(p,c.front.xyz));
}
vertex Out geom(uint i [[vertex_id]],device const Mesh* vertices [[buffer(0)]],constant Pose& c [[buffer(1)]]){
 Mesh v=vertices[i];float3 p=v.p,u=view(p,c);
 float f=c.eye.w/18.f;
 return {float4(u.x*f,u.y*f*aspect,u.z*1.0001f-.041f,u.z),p,half3(float3(v.n)),uint(v.material)};
}
float3 lp(float3 pos,constant Pose& c){
 float3 p=pos-centre;return float3(dot(p,c.right.xyz),dot(p,c.up.xyz),dot(p,c.front.xyz));
}
vertex float4 depthmap(uint i [[vertex_id]],device const Mesh* v [[buffer(0)]],constant Pose& c [[buffer(1)]]){
 float3 p=lp(v[i].p,c);
 return float4(p.xy/34,p.z/110+.5,1);
}
constant sampler shad(coord::normalized,filter::linear,address::clamp_to_edge,compare_func::less_equal);
constant sampler samp(coord::normalized,filter::linear,address::clamp_to_edge);
constant sampler grain(coord::normalized,filter::linear,mip_filter::linear,address::repeat);
kernel void bake(texture3d<half,access::read_write> volume [[texture(0)]],depth2d<float> z [[texture(1)]],constant Pose& c [[buffer(0)]],uint3 u [[thread_position_in_grid]]){
 float3 size=float3(volume.get_width(),volume.get_height(),volume.get_depth());
 float3 pt=origin+extent*((float3(u)+.5)/size);
 float3 p=lp(pt,c);
 float a=z.sample_compare(shad,p.xy*float2(.5,-.5)/34+.5,p.z/110+.5-.00009);
 half4 prev=(c.eye.w<.5)?half4(0):volume.read(u);
 volume.write(prev+half4(float4(-c.front.xyz,1.)*a),u);
}
float3 sky(float3 ray){
 float a=saturate(ray.z),mu=saturate(dot(ray,sun));
 float3 horizon=float3(.456,.669,.915);
 float3 zenith=float3(.006,.06,.242);
 float3 c=mix(horizon,zenith,pow(saturate(a*1.155),.348));
 c+=float3(.19,.17,.13)*pow(mu,10.)+float3(1.65,1.48,1.15)*pow(mu,72.);
 return c*1.16;
}
float3 tone(float3 x){
 x=max(0.f,x);x*=.84;
 float3 a=x*(2.01*x+.09), b=x*(1.94*x+.57)+.19;
 float3 u=a/b;u=mix(float3(dot(u,float3(.23,.69,.08))),u,1.035f);
 return clamp(u,float3(.001),float3(1.0));
}
struct Back {float4 pos [[position]]; float2 nd;};
vertex Back background(uint i [[vertex_id]]){
 float2 pp=i==0?float2(-1,-1):i==1?float2(3,-1):float2(-1,3);
 return {float4(pp,1.,1.),pp*float2(1.,1./aspect)};
}
fragment half4 skycover(Back i [[stage_in]],constant Pose& c [[buffer(0)]]){
 float3 dir=c.front.xyz+(c.right.xyz*i.nd.x+c.up.xyz*i.nd.y)*(18./c.eye.w);
 return half4(half3(tone(sky(normalize(dir))*c.right.w)),half(500.));
}
float hash(float2 p){return fract(52.982f*fract(dot(float2(.06711056,.00583715),p)));}
fragment half4 paint(Out i [[stage_in]],constant Pose& c [[buffer(0)]],constant Pose& sol [[buffer(1)]],constant float4* palette [[buffer(2)]],depth2d<float> z [[texture(0)]],texture3d<half> env [[texture(1)]],texture2d<half> noise [[texture(2)]]){
 float3 p=i.p,eye=c.eye.xyz,v=eye-p; float dist=length(v);v/=dist;
 float3 n=normalize(float3(i.n)); if(dot(n,v)<0)n=-n;
 uint id=i.id;
 float3 coords=(p+(.12+.04*abs(n.z))*n-origin)/extent;
 float4 amb=float4(env.sample(samp,coords))*sol.eye.y;
 if(id>=59 && any(abs(coords-.5)>.47f))amb=float4(0,0,.5,.88);
 float skyvis=clamp(amb.w+.94*dot(amb.xyz,n)-.48*n.z,0.,1.);
 float daylight=mix(saturate(amb.w),skyvis,.54);
 float nl=dot(n,sun);
 float3 light=lp(p,sol);
 float2 uv=light.xy*float2(.5,-.5)/34+.5;
 float lit=0.;
 if(nl>0. || id>=40){
  float2 slope=float2(dot(n,sol.right.xyz),dot(n,sol.up.xyz))/max(abs(nl),.12f);
  float bias=.0027+.0045*length(slope);

  for(int k=0;k<12;k++){
   float t=2.3999632*k;float2 delta=float2(cos(t),sin(t))*(.014*sqrt((float(k)+.5)/12.));
   float d=(light.z+dot(slope,delta)-bias)/110.+.5;
   lit+=z.sample_compare(shad,uv+delta*float2(1.,-1.)/68,d);
  }
  lit=lit*(1./12.);
 }
 float3 color=palette[id].xyz;
 float3 an=abs(n);
 float2 tx=(an.z>max(an.x,an.y))?p.xy:(an.x>=an.y?p.yz:p.xz);
 float4 tex=float4(noise.sample(grain,tx*.653f+.171f));
 float4 fine=float4(noise.sample(grain,tx*3.72f-.5f));
 float4 big=float4(noise.sample(grain,tx*.159f));
 float detail=(tex.r-.5)*.51+(fine.r-.5)*.56+(big.r-.5)*.26+(fine.b-.5)*.23;
 bool clay=id>=3&&id<=16;
 bool vegetation=id>=70||id==63||id==64||(id>=40&&id<=53)||(id>=55&&id<=57);
 bool pane=id==2;
 bool metal=id==20||id==21||id==24||id==36;
 if(clay){
  color*=float3(1.015,.98,.965)*(1.+.93*detail);
  color+=float3(.057,.047,.034)*smoothstep(.58,.74,tex.r);
 }else if(id==39){
  float2 q=tx*.97;float2 w=max(float2(.0001),fwidth(q));
  float2 seam=1.-smoothstep(w*.04,w*.99+.0016,abs(fract(q)-.5));
  float t=1.-.26*max(seam.x*min(1.f,.005/w.x),seam.y*min(1.f,.005/w.y));
  color=float3(.49,.426,.351)*t*(1.+detail+(.5-big.r)*.25);
 }else if(id==1){
  color*=1.+.46*detail+(.5-float(noise.sample(grain,tx*float2(5.4,.63)).g))*.22;
 }else if(!metal&&!pane)color*=1.+detail*(vegetation?.82:.66);
 // Worn limewash and polished aggregate in fixed local coordinates.
 float radius=length(p.xy);
 bool counter=id==29 && p.z>.80 && p.z<.94 && radius>12.15 && radius<13.92;
 bool terrazzo=(id>=30 && id<=35)||counter;
 if(terrazzo){
   float2 grainUV=tx*.135f;
   float2 chips=float2(noise.sample(grain,grainUV).gb);
   float aggregate=(chips.x-.5)*.18+(.5-chips.y)*.11;
   color*=1.+aggregate;
   if(counter)color=mix(color,float3(.79,.747,.697),.25);
 }
 if(id==58)color=mix(color,float3(.958,.85,.714),.55f);
 if((id==19||id==58||id==25)&&p.z<8.26){
    float settle=.093*(1.-smoothstep(.03,.62,p.z));
    float ageing=smoothstep(.4,.77,big.r)*.044*(1.+fine.g);
    color*=float3(1.,.997,.984)*(1.-settle-ageing);
 }
 float3 h=normalize(sun+v);
 float glint=pow(saturate(dot(n,h)),metal?135.f:42.f)*lit;
 float3 warm=float3(1,.912,.79);
 float3 fill=(float3(.208,.20,.189)+float3(.073,.077,.094)*amb.w)*(1.-n.z*.37);
 fill+=mix(float3(.32,.39,.55),float3(.39,.47,.61),daylight)*daylight*(.63+.39*n.z);
 fill*=mix(.70,1.03,smoothstep(0.,.53,amb.w));
 if(id==22||id==23)color=mix(color,float3(.36,.237,.15),.54f);
 if(id==25)color=mix(color,float3(.76,.635,.406),.39);
 if(id==59||id==61){
  // Pavement, gutters, and asphalt around the market, in local metres.
  float band=min(min(p.x+26.27,16.5-p.x),min(p.y+17.,16.4-p.y));
  float lane=(1.-smoothstep(.01,.09,band))*smoothstep(-9.,-8.85,band);
  float foot=1.-smoothstep(.01,.055,abs(band));
  float square=smoothstep(-35.,-34.9,p.x)*(1.-smoothstep(-29.1,-29.,p.x))*smoothstep(-13.4,-13.32,p.y);
  float joint=1.-smoothstep(0.,.010+fwidth(p.x),min(abs(fract(p.x*1.16)-.5),abs(fract(p.y*1.16)-.5)));
  float grid=1.-.145*joint*min(1.,.012/max(.0001,fwidth(p.y)+fwidth(p.x)));
  float3 stone=float3(.418,.384,.335)*grid;
  float3 asphalt=float3(.143,.145,.15)*(1.+.47*detail+.12*(big.b-.5));
  color=mix(mix(stone,asphalt,lane),stone,square);
  color=mix(color,float3(.66,.617,.504),foot*.85);
  color*=.966+.22*detail+.19*(big.r-.5);
 }
 if(id==63) color*=float3(.79,.96,1.16);
 if(clay)color=mix(color,float3(.49,.321,.192),.14);
 if(id>=59)lit=mix(lit,.59,smoothstep(.415,.51,max(abs(uv.x-.5),abs(uv.y-.5))));
 // Reflected light in the covered walk and on the curved bank of stalls.
 if(id<59 && !vegetation){
   float court=(1.-smoothstep(12.4,14.1,radius))*(1.-smoothstep(4.96,7.2,p.z));
   fill+=float3(.045,.044,.043)*court*(.7+.3*max(n.z,0.));
 }
 float3 rgb=color*(fill+warm*lit*max(nl,0.)*1.55);
 if(vegetation)rgb+=color*lit*max(-nl,0.f)*float3(.94,1.02,.65);
 float3 ref=reflect(-v,n);
 float f=pow(1.-saturate(dot(n,v)),4.);
 if(pane){
   float3 image=mix(float3(.155,.13,.105),sky(ref),smoothstep(-.22,.16,ref.z));
   float3 refl=image*float3(.51,.677,.87)*(.14+.86*daylight);
   rgb=rgb*.45+refl*(.095+.38*f)+glint*.25;
 }else if(metal){
   rgb+=color*(.15+.55*f)*mix(float3(.34,.27,.19),sky(ref),smoothstep(-.3,.3,ref.z));
   rgb+=warm*glint*.84;
 }else if(!vegetation){
   rgb+=warm*glint*(id==28?.13:.022);
   rgb+=f*color*daylight*.08;
 }
 if(terrazzo){
   float sheen=(1.-smoothstep(.25,.64,abs(ref.z-.67)))*daylight;
   rgb+=float3(.052,.064,.075)*(sheen+.29)*saturate(n.z)*f;
 }
 if(id==37)rgb+=float3(.5,.31,.133);
 float haze=1.-exp(-.00125*max(0.,dist-12.)-.000048*pow(max(dist-48.,0.),2.));
 if(id>=59 && !vegetation) haze=max(haze,smoothstep(29.,115.,dist)*.42);
 rgb=mix(rgb,sky(-v),haze);
 return half4(half3(tone(rgb*c.right.w)),half(clamp(1./i.pos.w,.01f,600.f)));
}

// Small-scale screen contact shading and temporal accumulation with disocclusion rejection.
kernel void finish(texture2d<half,access::sample> scene [[texture(0)]],texture2d<half,access::sample> history [[texture(1)]],texture2d<half,access::write> output [[texture(2)]],texture2d<float,access::write> frame [[texture(3)]],constant Pose& c [[buffer(0)]], constant Pose& before [[buffer(1)]],uint2 ij [[thread_position_in_grid]]){
 if(ij.x>=frame.get_width()||ij.y>=frame.get_height())return;
 float2 size=float2(frame.get_width(),frame.get_height()),uv=(float2(ij)+.5)/size;
 float2 nd=(uv-.5)*float2(2.,-2./aspect);
 float3 dir=c.front.xyz+(c.right.xyz*nd.x+c.up.xyz*nd.y)*(18./c.eye.w);
 float4 col=float4(scene.read(ij));bool bg=col.w<=0;
 if(bg)col=float4(tone(sky(normalize(dir))*c.right.w),500.);
 float ao=0;
 if(!bg){
  float d=col.w;
  float2 scale=1./size;
  float rad=clamp(size.x*c.eye.w*.0072/d,4.f,96.f);
  float phi=hash(float2(ij))*3.14159;
  for(int k=0;k<8;k++){
   float a=2.4*k+phi; float t=(k+.85)*.125;
   float2 stepDir=float2(cos(a),sin(a))*(1.+rad*t*t)*scale;
   float r=length(stepDir)*d*36./c.eye.w;
   float l=float(scene.sample(samp,uv+stepDir,level(0.)).a);
   float m=float(scene.sample(samp,uv-stepDir,level(0.)).a);
   float2 dz=float2(d-l,d-m);
   float2 value=dz*rsqrt(dz*dz+r*r+.000001f)*(1.-smoothstep(.08,.63,abs(dz)));
   ao+=max(value.x+value.y-.092,0.);
  }
  col.xyz*=clamp(1.-.105*ao,.44,1.);
 }
 float3 old=view(c.eye.xyz+dir*col.w,before);
 float2 uv0=.5+old.xy/old.z*(before.eye.w/36.f)*float2(1.,-aspect);
 float4 last=float4(history.sample(samp,uv0,level(0.)));
 float delta=abs(last.w-old.z);
 float blend=.623*(1.-smoothstep(.0017f,.013f,delta/max(old.z,.01f)));
 if(any(uv0<=0.)||any(uv0>=1.)||old.z<=0.||c.front.w<.5)blend=0.;
 float3 film=mix(col.xyz,clamp(last.xyz,col.xyz-.21f,col.xyz+.21f),blend);
 output.write(half4(half3(film),half(col.a)),ij);
 // Wide lens roll-off and fine, neutral dither
 float2 q=uv-.5f;
 film*=1.-.37*dot(q,q);
 float3 result=1.055*pow(max(.0004,film),float3(1./2.4))-.055;
 float g=(hash(float2(ij))-.5)*.006;
 frame.write(float4(saturate(result+g),1.),ij);
}
