// Giraffe, heart and neck-vein blocks, drawn entirely in code in the manner of the kit's
// turtle: lofted tubes from cross-sections, per-vertex colour, a cellular coat (the same
// nearest-cell trick as the turtle's scutes), layered eyes and stacked contact shadows.
// Units are metres. +z is forward, y up. Coat colours are fixed at the rest pose, so the
// pattern stays on the skin while the rig bends.
export const blocks={
  giraffe:{views:['free','portrait','profile','low','face'],defaults:{
    patch:'#d8812f',deep:'#a24c17',line:'#f6ead0',muzzle:'#e3c49a',hoof:'#2b211c',cell:.26}},
  heart:{views:['cut','wall'],defaults:{}},
  vein:{views:['section','valve'],defaults:{}}
};

export function createBlock(T,root,config){
const {type,id=type,options={}}=config;
if(!Object.hasOwn(blocks,type))throw Error('Unknown savanna type '+type);
const o={...blocks[type].defaults,...options};
const world=new T.Group();world.name=String(id);root.add(world);

const {sin,cos,sqrt,abs,exp,max,min,PI,floor,round,hypot,atan2}=Math, TAU=2*PI;
const V=(...v)=>new T.Vector3(...v), clamp=x=>max(0,min(1,x)), mix=(a,b,t)=>a+(b-a)*t;
const ease=t=>(t=clamp(t),t*t*(3-2*t)), step=(a,b,x)=>ease((x-a)/(b-a));
const bell=x=>exp(-x*x), seed=i=>{const x=sin(i*21.764+5.312)*428.319;return x-floor(x)};
const C=c=>new T.Color(c);
const lit=(c,s=18,k=0x343434,opt={})=>new T.MeshPhongMaterial({color:C(c),shininess:s,specular:C(k),...opt});
const flat=(c,opacity=1)=>new T.MeshBasicMaterial({color:C(c),opacity,transparent:opacity<1,depthWrite:opacity===1});
const glow=(c)=>new T.MeshBasicMaterial({color:C(c),toneMapped:false});
function place(p,obj,x=0,y=0,z=0){p.add(obj);obj.position.set(x,y,z);return obj}
const group=(p,...v)=>place(p,new T.Group(),...v);
const mesh=(p,g,m,...v)=>place(p,new T.Mesh(g,m),...v);
const sphere=new T.SphereGeometry(1,28,18), bead=new T.SphereGeometry(1,12,8);
function oval(p,m,x,y,z,w,h=w,d=w,g=sphere){const s=mesh(p,g,m,x,y,z);s.scale.set(w,h,d);return s}
function cyl(p,m,x,y,z,r,h,bot=r){return mesh(p,new T.CylinderGeometry(r,bot,h,40),m,x,y,z)}
// Values in a shot's state are a number or [start,end] eased over the shot.
const val=(x,u,d=0)=>x==null?d:Array.isArray(x)?mix(x[0],x[1],ease(u)):x;

// Indexed grid with per-vertex position and colour (the kit's `sheet`), redrawable.
function sheet(p,m,n,h,sample){
  const g=new T.BufferGeometry(),N=(n+1)*(h+1),ind=[];
  const pos=new T.BufferAttribute(new Float32Array(N*3),3),rgb=new T.BufferAttribute(new Float32Array(N*3),3);
  for(let j=0;j<h;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i,b=a+n+1;ind.push(a,b,a+1,b,b+1,a+1)}
  g.setAttribute('position',pos);g.setAttribute('color',rgb);g.setIndex(ind);
  m.vertexColors=true;const s=mesh(p,g,m);
  s.redraw=(f,colours=false)=>{
    for(let j=0,a=0;j<=h;j++)for(let i=0;i<=n;i++,a++){
      const v=f(i/n,j/h,i,j);pos.setXYZ(a,v[0],v[1],v[2]);if(colours)rgb.setXYZ(a,v[3],v[4],v[5]);
    }
    pos.needsUpdate=true;if(colours)rgb.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();
  };
  s.redraw(sample,true);return s;
}
// Catmull-Rom through sections (the kit's `spline`).
function spline(P,v){
  const t=clamp(v)*(P.length-1),i=min(P.length-2,floor(t)),u=t-i;
  const A=P[max(0,i-1)],B=P[i],D=P[i+1],E=P[min(P.length-1,i+2)];
  return B.map((b,k)=>b+.5*u*(D[k]-A[k]+u*(2*A[k]-5*b+4*D[k]-E[k]+u*(3*b-A[k]-3*D[k]+E[k]))));
}
// A closed tube through sections [x,y,z,rSide,rUp]. `paint` colours the rest pose once;
// `tube.set(P)` moves the same skin onto new sections.
function frames(P,h,ref){
  const F=[];
  for(let j=0;j<=h;j++){
    const v=j/h,c=spline(P,v),e=1e-3,c2=spline(P,min(1,v+e)),c1=spline(P,max(0,v-e));
    const tan=V(c2[0]-c1[0],c2[1]-c1[1],c2[2]-c1[2]).normalize();
    let side=V().crossVectors(tan,ref);if(side.lengthSq()<1e-6)side=V(0,0,-1);side.normalize();
    const up=V().crossVectors(side,tan).normalize();
    F.push({c,side,up,end:sqrt(clamp(min(v,1-v)*14))});
  }
  return F;
}
function tube(p,m,P,paint,n=56,h=P.length*8,ref=V(0,1,0),bulge=null){
  const point=(F,u,j)=>{
    const {c,side,up,end}=F[j],a=TAU*u,f=bulge?bulge(a,j/h):1;
    return V(c[0],c[1],c[2]).addScaledVector(side,c[3]*sin(a)*f*end).addScaledVector(up,c[4]*cos(a)*f*end);
  };
  let F=frames(P,h,ref);
  const s=sheet(p,m,n,h,(u,v,i,j)=>{const Q=point(F,u,j),k=paint(Q,TAU*u,v);return [Q.x,Q.y,Q.z,k.r,k.g,k.b]});
  s.set=Q=>{F=frames(Q,h,ref);s.redraw((u,v,i,j)=>{const R=point(F,u,j);return [R.x,R.y,R.z]})};
  s.frames=()=>F;
  return s;
}
function lens(cam,aim,width,yaw,pitch,fov,span,extra={}){
  const target=V(...aim),d=width/(2*cam.aspect*Math.tan(fov*PI/360));
  cam.near=max(.01,d*.02);cam.far=400;cam.fov=fov;
  cam.position.copy(target).addScaledVector(V(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)),d);
  cam.lookAt(target);cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
  return {focus:d,span,keyTarget:target.toArray(),...extra};
}
// A seamless cyan sweep with a bright patch behind the subject, for the sections.
function sweep(){
  const c=document.createElement('canvas');c.width=540;c.height=960;const g=c.getContext('2d');
  const r=g.createRadialGradient(270,400,20,270,430,760);
  for(const [s,k] of [[0,'#d9f3ef'],[.35,'#7fc4c6'],[.75,'#2f7f8c'],[1,'#1c5560']])r.addColorStop(s,k);
  g.fillStyle=r;g.fillRect(0,0,540,960);
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t;
}

if(type==='heart')return heartBlock();
if(type==='vein')return veinBlock();

// ================================ GIRAFFE ================================
const patchC=C(o.patch),deepC=C(o.deep),lineC=C(o.line),muzzleC=C(o.muzzle);
function cells(P,size){
  const x=P.x/size,y=P.y/size,z=P.z/size;let d1=9,d2=9,id=0;
  for(let i=round(x)-1;i<=round(x)+1;i++)for(let j=round(y)-1;j<=round(y)+1;j++)for(let k=round(z)-1;k<=round(z)+1;k++){
    const key=i*73.13+j*157.31+k*311.71;
    const d=hypot(i+.8*(seed(key)-.5)-x,j+.8*(seed(key+9.1)-.5)-y,k+.8*(seed(key+17.3)-.5)-z);
    if(d<d1){d2=d1;d1=d;id=key}else if(d<d2)d2=d;
  }
  return {gap:d2-d1,d1,id};
}
function coat(P,size=o.cell,pale=0){
  const {gap,id}=cells(P,size);
  const wobble=.012*sin(P.x*23+P.y*19)+.008*sin(P.z*31-P.y*17);
  const line=1-step(.05,.085,gap+wobble);
  const c=patchC.clone().lerp(deepC,.15+.4*seed(id+3));
  c.lerp(deepC,.35*(1-step(.08,.22,gap)));
  c.multiplyScalar(1.02+.1*seed(id+11));
  return c.lerp(lineC,max(line,pale));
}
const coatMat=lit(0xffffff,10,0x2a1f16), neckMat=lit(0xffffff,10,0x2a1f16,{side:T.DoubleSide});
const anim=group(world);anim.name='giraffe';

// Torso tips forward about the hips as the front legs splay.
const HIP=[2.0,-1.0];
const tilt=(p,th)=>{const y=p[1]-HIP[0],z=p[2]-HIP[1];
  return [p[0],HIP[0]+y*cos(th)-z*sin(th),HIP[1]+y*sin(th)+z*cos(th),...p.slice(3)]};
const torso0=[[0,2.02,-1.02,.05,.05],[0,2.06,-.92,.36,.40],[0,2.10,-.55,.44,.50],[0,2.17,-.05,.47,.55],
             [0,2.30,.42,.46,.58],[0,2.36,.78,.40,.52],[0,2.33,1.00,.10,.12]];
const torso=tube(anim,coatMat,torso0,(P,a)=>coat(P,o.cell,.6*step(-.35,-.8,cos(a))),
  240,220,V(0,1,0),(a,v)=>1+.06*bell((v-.55)/.15)*max(0,cos(a)));

// Neck as a chain of segments. Each segment keeps its length; the pose blends angles.
const NECK=[[2.30,.80],[2.75,.97],[3.35,1.15],[3.95,1.29],[4.40,1.40],[4.60,1.47],[4.67,1.51]];
const segs=[];for(let i=1;i<NECK.length;i++){const dy=NECK[i][0]-NECK[i-1][0],dz=NECK[i][1]-NECK[i-1][1];
  segs.push({len:hypot(dy,dz),rest:atan2(dz,dy)})}
const DRINK=[95,122,138,146,156,162].map(x=>x*PI/180);
const NR=[[.05,.05],[.30,.36],[.24,.30],[.19,.22],[.15,.17],[.125,.14],[.12,.13]];
function neckPts(base,d,sway){
  const out=[[0,base[0]-.1,base[1]-.1,.05,.05]];let y=base[0],z=base[1];
  out.push([0,y,z,...NR[1]]);
  segs.forEach((s,i)=>{const a=mix(s.rest,DRINK[i],d)+sway*(i/5);y+=s.len*cos(a);z+=s.len*sin(a);
    out.push([0,y,z,...NR[min(i+2,6)]])});
  out.push([0,y+.07*cos(mix(segs[5].rest,DRINK[5],d)),z+.07*sin(mix(segs[5].rest,DRINK[5],d)),.04,.04]);
  return out;
}
const neck0=neckPts(NECK[0],0,0);
const neck=tube(anim,neckMat,neck0,(P,a)=>coat(P,o.cell*.92,.35*step(.7,.98,-cos(a))),150,260,V(1,0,0));
// Mane along the back of the neck: offset from the neck's own frames.
const maneMat=lit(0x6b3414,6,0x111111);
function manePts(){const F=neck.frames(),h=F.length-1,out=[];
  for(let i=0;i<=8;i++){const f=F[round(h*(.12+.76*i/8))],c=f.c,b=f.side.clone().multiplyScalar(c[3]*.93);
    out.push([c[0]+b.x,c[1]+b.y,c[2]+b.z,.022,.05*(1-.4*i/8)])}
  return out}
const mane=tube(anim,maneMat,manePts(),()=>C(0x6b3414),20,80,V(1,0,0));

// Head on the neck's end, pitched from the neck tangent.
const head=group(anim);
function placeHead(P,d){
  const a=P[P.length-2],b=P[P.length-3],tan=atan2(a[2]-b[2],a[1]-b[1]);
  head.position.set(0,a[1],a[2]);
  head.rotation.set(.18+(tan-segs[5].rest)-1.0*d,0,0);
  head.updateMatrixWorld(true);
}
placeHead(neck0,0);
const skull=[[0,.05,-.17,.04,.04],[0,.07,-.11,.13,.15],[0,.05,.04,.145,.165],[0,.0,.2,.115,.14],
             [0,-.05,.36,.09,.11],[0,-.08,.47,.1,.105],[0,-.1,.56,.105,.095],[0,-.11,.62,.04,.04]];
tube(head,coatMat,skull,(P,a,v)=>{
  const W=head.localToWorld(P.clone()),top=step(-.1,.6,cos(a))*step(.55,.15,v);
  const c=coat(W,o.cell*.45,.15).lerp(muzzleC,1-.85*top);
  c.lerp(C(0x7a4a2a),.55*step(.84,.97,v)*step(-.1,-.6,cos(a)));
  return c.multiplyScalar(.95+.06*sin(a*9+v*30));
},140,120,V(0,1,0),(a,v)=>1+.12*bell((v-.25)/.12)*abs(sin(a)));
const dark=lit(0x3a2418,8,0x111111);
for(const k of [-1,1]){const n=oval(head,dark,k*.05,-.05,.6,.02,.011,.022,bead);n.rotation.y=k*.5}
oval(head,dark,0,-.17,.55,.055,.004,.035,bead);
const tuft=lit(0x2c1a10,5,0x111111),ossiMat=lit(0xc79a62,10,0x222222);
for(const k of [-1,1]){const os=cyl(head,ossiMat,k*.06,.2,-.09,.028,.2,.035);os.rotation.z=-k*.18;os.rotation.x=-.25;
  oval(os,tuft,0,.105,0,.034,.03,.034)}
const earOut=lit(0xb77a42,10,0x222222),earIn=lit(0xf0dcc0,6,0x111111);
const ears=[-1,1].map(k=>{const e=group(head,k*.12,.1,-.13);e.rotation.set(.35,k*.35,-k*1.25);
  oval(e,earOut,0,.09,0,.036,.105,.018);oval(e,earIn,0,.09,.01,.025,.082,.01);return e});
const socket=lit(0x24150d,4,0x111111),iris=lit(0x5a3216,30,0x996644),cornea=lit(0x0d0a08,90,0xffffff),spark=flat(0xfff6e4);
const lashMat=lit(0x1a0f0a,4,0x111111);
for(const k of [-1,1]){
  const e=group(head,k*.122,.07,.08);e.rotation.y=k*1.25;
  oval(e,socket,0,0,0,.042,.034,.018);oval(e,iris,0,0,.008,.034,.029,.018);
  oval(e,cornea,0,0,.015,.024,.022,.014);oval(e,spark,-.009,.009,.027,.006,.0045,.003,bead);
  for(let i=0;i<7;i++){const l=oval(e,lashMat,-.03+i*.01,.038,.012,.003,.016,.003,bead);l.rotation.z=(i-3)*.12;l.rotation.x=-.5}
}

// Legs. Front legs keep their length and slide their hooves outwards as the chest drops.
const hoofMat=lit(o.hoof,30,0x444444);
function legPts(top,hoof,front){
  const k=V(...top).lerp(V(...hoof),.5);k.z+=front?.06:-.1;
  return [[top[0],top[1]+.25,top[2],.05,.05],[top[0],top[1],top[2],front?.17:.2,front?.2:.24],
    [mix(top[0],k.x,.5),mix(top[1],k.y,.5),mix(top[2],k.z,.5),.11,.12],[k.x,k.y,k.z,.075,.08],
    [mix(k.x,hoof[0],.6),mix(k.y,hoof[1],.6)+.05,mix(k.z,hoof[2],.6),.055,.058],
    [hoof[0],hoof[1]+.11,hoof[2],.06,.06],[hoof[0],hoof[1]+.04,hoof[2],.055,.055]];
}
const legs=[],FRONT_LEN=2.2;
for(const [x,z,front] of [[.22,.72,1],[-.22,.72,1],[.2,-.78,0],[-.2,-.78,0]]){
  const top=[x,front?2.05:1.95,z],hoof=[x,.05,z+(front?.05:-.05)];
  const t=tube(anim,coatMat,legPts(top,hoof,front),(Q)=>coat(Q,o.cell*.8,.85*step(1.2,.5,Q.y)),90,170,V(0,0,1));
  const h=cyl(anim,hoofMat,hoof[0],.05,hoof[2],.06,.1,.075);
  legs.push({x,z,front,t,h});
}
function poseLegs(th){
  for(const L of legs){if(!L.front)continue;
    const top=tilt([L.x,2.05,L.z],th),hgt=top[1]-.05,run=sqrt(max(0,FRONT_LEN*FRONT_LEN-hgt*hgt));
    const hx=L.x+Math.sign(L.x)*max(0,run-.02);
    const hoof=[hx,.05,L.z+.05];
    L.t.set(legPts(top,hoof,1));L.h.position.set(hx,.05,hoof[2]);L.h.rotation.z=-Math.sign(L.x)*atan2(hx-L.x,hgt)*.5;
  }
}
// Tail with a black tuft.
tube(anim,coatMat,[[0,2.0,-1.0,.03,.03],[0,1.75,-1.1,.028,.028],[0,1.3,-1.12,.022,.022],[0,1.05,-1.1,.02,.02]],(P)=>coat(P,o.cell*.6,.4),16,30,V(0,0,1));
for(let i=0;i<14;i++)oval(anim,tuft,.025*sin(i*2.1),.98-.02*i+.01*seed(i),-1.1+.025*cos(i*1.7),.03,.07,.03,bead);
for(let i=0;i<10;i++)oval(world,flat(0x2b1d12,.01+i*.006),0,.005+i*.0005,-.05,1.0*(1-.07*i),.001,1.7*(1-.07*i),bead);

// X-ray: two vessels inside the neck, with travelling pulses of blood.
const artery=lit(0xd2232a,40,0x884444),veinM=lit(0x5a2a7a,40,0x664488);
function vesselPts(F,dx,dz){
  const out=[[dx,1.75,.72+dz,.035,.035],[dx,2.05,.78+dz,.035,.035]];
  for(let i=2;i<F.length-2;i+=18){const c=F[i].c;out.push([c[0]+dx,c[1],c[2]+dz,.035,.035])}
  const hp=head.localToWorld(V(dx,.02,.1));out.push([hp.x,hp.y,hp.z,.03,.03]);
  return out;
}
const art=tube(anim,artery,vesselPts(neck.frames(),.06,.04),()=>C(0xd2232a),12,90,V(1,0,0));
const vn=tube(anim,veinM,vesselPts(neck.frames(),-.06,-.04),()=>C(0x6a2f8a),12,90,V(1,0,0));
art.visible=vn.visible=false;
const pulses=[...Array(16)].map((_,i)=>{const b=oval(anim,glow(i<8?0xff3a30:0xff6a3a),0,0,0,.05,.05,.05,bead);b.visible=false;return b});

// ---- The savanna and the waterhole ----
const HOLE=[0,3.1],HR=1.55,WATER=.02;
const grassMat=lit(0xffffff,4,0x111111);
const ground=sheet(world,grassMat,300,300,(u,v)=>{
  const su=2*u-1,sv=2*v-1,x=80*su*abs(su),z=80*sv*abs(sv);
  const n=.5+.25*sin(x*.31+z*.17)+.15*sin(x*.9-z*.7)+.1*sin(x*2.3+z*1.9);
  const r=hypot(x-HOLE[0],(z-HOLE[1])*1.15)/HR;
  const path=bell((x-2.5-.15*z)/2.2)*step(-60,0,z);
  const y=.25*sin(x*.05)*sin(z*.04)-.02+.04*n-.16*bell(r*1.05)*step(1.4,.6,r);
  const mud=step(1.6,1.0,r);
  const c=C(0xb4924d).lerp(C(0x8e9447),clamp(n-.2)).lerp(C(0xc09a64),.55*path).lerp(C(0x6b5034),mud);
  c.multiplyScalar(.9+.15*seed(x*13.1+z*7.7));
  return [x,y,z,c.r,c.g,c.b];
});
ground.receiveShadow=true;
const waterMat=new T.MeshPhysicalMaterial({color:C(0x4a8a8e),roughness:.05,metalness:0,envMapIntensity:1.2,clearcoat:1,clearcoatRoughness:.03,side:T.DoubleSide});
let ripple={x:0,z:2.9,amp:0,t:0};
const water=sheet(world,waterMat,120,120,(u,v)=>{
  const a=TAU*u,r=v*HR*1.05,x=HOLE[0]+r*cos(a),z=HOLE[1]+r*sin(a)/1.15;
  const c=C(0x3f8288).lerp(C(0x7aa89a),step(.7,1,v));return [x,WATER,z,c.r,c.g,c.b];
});
water.receiveShadow=true;
function poseWater(){
  water.redraw((u,v)=>{const a=TAU*u,r=v*HR*1.05,x=HOLE[0]+r*cos(a),z=HOLE[1]+r*sin(a)/1.15;
    const q=hypot(x-ripple.x,z-ripple.z),w=ripple.amp*.012*sin(28*q-9*ripple.t)*exp(-1.6*q)*step(.05,.25,q)*(1-step(.85,1,v));
    return [x,WATER+w,z]});
}
const blade=new T.ConeGeometry(.008,.38,3);blade.translate(0,.19,0);
const N=26000,tufts=new T.InstancedMesh(blade,lit(0xffffff,6,0x222222),N),M=new T.Matrix4(),q=new T.Quaternion();
for(let i=0;i<N;i++){
  const k=floor(i/12),r=1.2+24*sqrt(seed(k*3.1)),a=TAU*seed(k*7.7);
  let x=r*cos(a)+.12*(seed(i*1.3)-.5),z=r*sin(a)+2+.12*(seed(i*2.9)-.5),h=.45+.9*seed(i*5.3);
  if(hypot(x-HOLE[0],(z-HOLE[1])*1.15)<HR*1.25)h=.001;
  q.setFromEuler(new T.Euler(.7*(seed(i)-.5),TAU*seed(i*4.1),.7*(seed(i+2)-.5)));
  M.compose(V(x,0,z),q,V(1,h,1));tufts.setMatrixAt(i,M);
  tufts.setColorAt(i,C(0xd1ad5e).lerp(C(0x9a9a4a),seed(i*1.9)).multiplyScalar(.8+.3*seed(i*2.3)));
}
world.add(tufts);
const bark=lit(0x4a3526,6,0x111111),leaf=lit(0x5d7a2e,8,0x111111),leaf2=lit(0x4a6826,8,0x111111);
function acacia(x,z,s,spread=2.3,leaves=22){
  const t=group(world,x,0,z);t.scale.setScalar(s);
  tube(t,bark,[[0,0,0,.18,.18],[0,1.4,.1,.13,.13],[0,2.6,.25,.1,.1],[0,3.2,.3,.05,.05]],()=>C(0x6a4b35),14,24,V(1,0,0));
  for(const [bx,bz] of [[-1.2,.4],[1.3,.6],[.2,-1.1]])
    tube(t,bark,[[0,2.4,.22,.06,.06],[bx*.5*spread/2.3,3.0,.22+bz*.5*spread/2.3,.05,.05],[bx*spread/2.3,3.4,.22+bz*spread/2.3,.03,.03]],()=>C(0x5e4230),10,18,V(1,0,0));
  for(let i=0;i<leaves;i++){const a=TAU*seed(i+x),r=spread*sqrt(seed(i*2+z));
    oval(t,i%3?leaf:leaf2,r*cos(a),3.45+.25*seed(i*5),.3+r*sin(a),.55+.35*seed(i),.18,.5+.3*seed(i+1))}
}
acacia(-2.1,-.6,1.33,1.1,30);
acacia(-7.5,-9,1.15);acacia(14,-26,1.3);acacia(-26,-38,1.4);acacia(30,-55,1.2);
const hill=lit(0x8a9a8c,2,0x000000);
for(let i=0;i<6;i++)oval(world,hill,-70+i*28,-6,-110-10*seed(i),26+8*seed(i+4),12+6*seed(i+8),10,sphere);
world.traverse(n=>{if(n.isMesh&&!n.material.transparent){n.castShadow=true;n.receiveShadow=true}});
water.castShadow=false;

// ---- Pose ----
function pose(state,u,t){
  const splay=val(state.splay,u),drop=val(state.drop,u),xray=val(state.xray,u);
  const th=.17*splay+.05*drop,sway=.02*sin(TAU*u*.7);
  torso.set(torso0.map(p=>tilt(p,th)));
  const base=tilt([0,NECK[0][0],NECK[0][1]],th);
  const P=neckPts([base[1],base[2]],drop,sway);
  neck.set(P);mane.set(manePts());placeHead(P,drop);
  head.rotation.y=.1*sin(PI*u*.8)*(1-drop);
  ears.forEach((e,i)=>e.rotation.x=.35+.25*bell((u-.5-i*.1)/.07));
  poseLegs(th);
  const m=head.localToWorld(V(0,-.12,.62));
  ripple={x:m.x,z:m.z,amp:(state.sip?1:0)*step(.25,.05,m.y-WATER),t};
  poseWater();
  // X-ray
  neckMat.transparent=xray>0.01;neckMat.opacity=1-.72*xray;neckMat.depthWrite=xray<=0.01;neckMat.needsUpdate=true;
  const show=xray>.05;art.visible=vn.visible=show;
  if(show){const F=neck.frames();const A=vesselPts(F,.06,.04),B=vesselPts(F,-.06,-.04);art.set(A);vn.set(B);
    const mode=state.pulse??'none';
    pulses.forEach((b,i)=>{const onArt=i<8;b.visible=show&&((onArt&&mode==='up')||(!onArt&&mode==='back'));
      if(!b.visible)return;const k=(i%8)/8,s=onArt?((k+.9*t)%1):(1-((k+.7*t)%1));
      const c=spline(onArt?A:B,s);b.position.set(c[0],c[1],c[2]);b.scale.setScalar(.045*xray)});
  }else pulses.forEach(b=>b.visible=false);
  return m;
}
const views={
  portrait:(h)=>[[h.x,h.y-.35,h.z+.05],1.9,.75,-.16,40,3.5],
  face:(h)=>[[h.x,h.y-.02,h.z+.18],.85,.55,-.05,36,2],
  profile:()=>[[0,2.55,.35],6.2,1.25,.06,46,9],
  low:()=>[[.1,2.2,.5],5.4,.85,-.06,58,9]
};
return function(view='profile',u=0,t=0,cam,state={}){
  u=clamp(state.phase??u);
  const m=pose(state,u,t);
  const h=head.getWorldPosition(V());
  if(view==='free'){
    // cam: [tx,ty,tz,width,yaw,pitch,fov] or {from,to}; follow: 'head' | 'muzzle' adds that point.
    const spec=state.cam,k=Array.isArray(spec[0])?spec[0].map((a,i)=>mix(a,spec[1][i],ease(u))):spec;
    const f=state.follow==='head'?h:state.follow==='muzzle'?m:V();
    return lens(cam,[f.x+k[0],f.y+k[1],f.z+k[2]],k[3],k[4],k[5],k[6],state.span??Math.max(3,k[3]*1.6));
  }
  const [aim,w,y,p,fov,span]=views[view](h);
  return lens(cam,aim,w,y,p,fov,span);
};

// ================================ HEART ================================
function heartBlock(){
  const bg=sweep();
  const g=group(world,0,1,0);
  // Outline of the heart at height y (apex at -1 .. top at 1), half-width w(y).
  const W=y=>{const s=clamp((y+1)/2);return .03+.97*Math.pow(sin(PI*Math.pow(min(s,.999),.8)),.62)};
  const S=.32;
  const muscle=lit(0xffffff,40,0x775555,{side:T.DoubleSide,emissive:C(0x2a0808)});
  // Back half of the outer wall, seen from inside past the cut.
  const shell=sheet(g,muscle,90,90,(u,v)=>{
    const y=v*2-1,a=PI*u,w=W(y)*S;
    const x=-w*cos(a),z=-w*.75*sin(a);
    const fib=.5+.5*sin(60*v+8*u);
    const c=C(0xe0574f).lerp(C(0xb83a3a),fib*.4).lerp(C(0xf0d6a8),.6*bell((u-.62+.1*v)/.03)*step(.4,.9,v));
    return [x,y*S*1.25,z,c.r,c.g,c.b];
  });
  // Cut face: the thick left ventricle (right of frame) and the thin right ventricle.
  let lvBeat=0;
  function faceSample(u,v){
    const y=v*2-1,w=W(y)*S,x=(2*u-1)*w,Y=y*S*1.25;
    const lv=hypot((x-.05)/(.085*(1-.25*lvBeat)),(Y+.03)/(.2*(1-.12*lvBeat)));
    const rv=hypot((x+.15)/(.045*(1-.2*lvBeat)),(Y-.0)/(.19));
    const rim=step(.92,1,abs(2*u-1));
    const fib=.5+.5*sin(90*hypot(x-.05,Y+.03)+3*atan2(Y,x));
    const c=C(0xe8605a).lerp(C(0xc2403e),.35*fib);
    const inL=step(1.02,.94,lv),inR=step(1.02,.94,rv);
    c.lerp(C(0xe58a86),.7*bell((lv-1)/.07)).lerp(C(0xe58a86),.7*bell((rv-1)/.09));   // pale lining
    c.lerp(C(0x5a1420),inL).lerp(C(0x5a1420),inR).lerp(C(0xa8323a),.5*rim);
    return [x,Y,-.07*inL-.05*inR,c.r,c.g,c.b];
  }
  const face=sheet(g,lit(0xffffff,22,0x442222,{side:T.DoubleSide,emissive:C(0x2a0808)}),160,160,faceSample);
  // Great vessels: the aorta arches up; the pulmonary trunk sits in front of it.
  const ao=tube(g,lit(0xd8433f,50,0x885555),[[.05,.3,-.02,.06,.06],[.05,.48,-.02,.065,.065],[.0,.6,-.06,.065,.065],[-.12,.58,-.1,.06,.06],[-.16,.42,-.12,.055,.055]],()=>C(0xd8433f),30,50,V(0,0,1));
  tube(g,lit(0x7c4fa0,50,0x665588),[[-.08,.28,.0,.05,.05],[-.1,.44,.0,.05,.05],[-.06,.52,-.03,.045,.045]],()=>C(0x7c4fa0),24,30,V(0,0,1));
  world.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true}});
  return function(view='cut',u=0,t=0,cam,state={}){
    const ph=(t*1.4)%1;lvBeat=bell((ph-.2)/.12);
    g.scale.setScalar(1-.035*lvBeat);
    face.redraw(faceSample,true);
    if(view==='wall')return lens(cam,[.08+.02*u,.97,-.02],.42-.05*u,.42-.12*u,.1,34,1.2,{background:bg});
    return lens(cam,[0,1.04,-.03],1.0-.08*u,.4-.15*u,.12,38,1.6,{background:bg});
  };
}

// ================================ VEIN ================================
function veinBlock(){
  const bg=sweep();
  const g=group(world,0,1,0);
  const R=.14,L=1.3,VALVES=[-.25,.35];
  // Back half of the vein, opened lengthwise. The heart is at the top of frame.
  const wall=lit(0xffffff,26,0x443344,{side:T.DoubleSide});
  sheet(g,wall,80,120,(u,v)=>{
    const a=PI*u,y=(v-.5)*L,b=1+.06*VALVES.reduce((s,q)=>s+bell((y-q-.06)/.05),0);
    const c=C(0x7a4f8a).lerp(C(0xb07a9a),.35+.25*sin(40*v+3*u));
    return [R*b*cos(a),y,-R*b*sin(a),c.r,c.g,c.b];
  });
  // Cut edges show the wall's thickness.
  for(const s of [-1,1])mesh(g,new T.BoxGeometry(.03,L,.02),lit(0x9b5f86,20,0x332233),s*(R+.012),0,0);
  // Two cusps per valve; free edges point toward the heart. `shut` brings them together.
  const cuspMat=lit(0xffffff,40,0x775577,{side:T.DoubleSide,transparent:true,opacity:.92});
  const cusps=[];
  for(const y0 of VALVES)for(const s of [-1,1]){
    const sh=sheet(g,cuspMat,30,20,()=>[0,0,0,1,1,1]);
    cusps.push({sh,y0,s});
  }
  function poseCusps(shut){
    for(const {sh,y0,s} of cusps)sh.redraw((u,v)=>{
      const a=PI/2*u,bx=s*R*cos(a),bz=-R*sin(a);
      const base=[bx,y0-.07*cos(a),bz];
      const open=[s*R*.86*cos(a),y0+.13,bz*.86];
      const closed=[0,y0+.1,bz];
      const e=[0,1,2].map(k=>mix(open[k],closed[k],shut));
      const belly=.035*sin(PI*v)*(1-.4*shut);
      const p=[0,1,2].map(k=>mix(base[k],e[k],v));
      const c=C(0xd9b3cf).lerp(C(0xffe2b0),.5*shut*step(.6,1,v));
      return [p[0]-s*belly*cos(a)*(1-shut)+s*belly*shut*.3,p[1]-belly*shut,p[2],c.r,c.g,c.b];
    },true);
  }
  // Blood cells: red discs flowing up toward the heart, pooling on the cusps when shut.
  const cellMat=lit(0xc8202a,60,0xff8888),cellsArr=[];
  for(let i=0;i<70;i++){const c=oval(g,cellMat,0,0,0,.024,.009,.024,bead);
    cellsArr.push({c,y:seed(i)*L-L/2,r:.1*sqrt(seed(i+5)),a:PI*seed(i+9),tilt:seed(i+3)*3})}
  const glint=oval(g,glow(0xffd27a),0,0,0,.01,.01,.01,bead);
  world.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true}});
  return function(view='section',u=0,t=0,cam,state={}){
    const shut=val(state.shut,u);poseCusps(shut);
    for(const k of cellsArr){
      let flow=((k.y+L/2+.22*t)%L)-L/2;
      const above=VALVES.filter(q=>q<=k.y).pop()??-L/2;
      const pooled=above+.12+(k.y-above)*.25;
      const y=mix(flow,pooled,shut);
      const r=mix(k.r,k.r*.6,shut);
      k.c.position.set(r*cos(k.a),y,-r*sin(k.a)*.9+.02);
      k.c.rotation.set(k.tilt+t*(1-shut),k.tilt*2,0);
    }
    glint.visible=shut>.6;glint.position.set(0,VALVES[1]+.1,-.02);glint.scale.setScalar(.012*step(.6,1,shut));
    if(view==='valve')return lens(cam,[0,1+VALVES[1]+.1,-.04],.5-.04*u,.05+.1*u,.12,36,1,{background:bg});
    return lens(cam,[0,1.04,-.04],1.0-.08*u,-.12+.18*u,.1,40,1.6,{background:bg});
  };
}
}
