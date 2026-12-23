import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/examples/jsm/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
import {MeshoptDecoder} from 'meshoptimizer/decoder';
const C=h=>new T.Color(h),V=(x,y,z)=>new T.Vector3(x,y,z);
// couleur, rugosité, grain ; dedans = visible seulement quand on ouvre l'organe
const MAT={cerveau:['#d9a596',.42,.10],moelle:['#e6cfa6',.5,.05],coeur:['#a8322c',.34,.16],poumons:['#c46a68',.55,.22],foie:['#7c2f25',.3,.12],rate:['#6b2536',.38,.14],digestif:['#c2705f',.38,.14],reins:['#8e3a30',.34,.12],reproduction:['#c98a7a',.45,.1],os:['#e4d6b8',.62,.1],yeux:['#f3eee6',.12,0],vaisseaux:['#b8322c',.36,.04],coronaires:['#c8382f',.34,.04],muscles:['#9c2f27',.42,.05],crane:['#e8dabd',.6,.1],thorax:['#e8dabd',.6,.1],seins:['#e3b48f',.45,.12],hormones:['#a8483c',.4,.12]};
const PIECE={'cerveau/blanche':['#efe2cf',1],'cerveau/calleux':['#f5ecd9',1],'cerveau/noyaux':['#a9776f',1],'cerveau/hippocampe':['#c26a55',1],'cerveau/ventricules':['#6f93b0',1],'cerveau/insula':['#cf9384',1],'cerveau/cervelet':['#c98f80'],'cerveau/tronc':['#e2c3a4'],'cerveau/bulbe':['#e2c3a4'],'cerveau/frontal':['#dda898'],'cerveau/parietal':['#d8a08f'],'cerveau/temporal':['#d29a8b'],'cerveau/occipital':['#dcaa9c'],
'coeur/left_cardiac_atrium':['#b5483d'],'coeur/right_cardiac_atrium':['#a64a4a'],'coeur/heart_left_ventricle':['#a32b26'],'coeur/heart_right_ventricle':['#b03a31'],'coeur/interventricular_septum':['#8f2823',1],'coeur/piliers':['#c96a58',1],'coeur/mitral_valve':['#f0dcc0',1],'coeur/tricuspid_valve':['#f0dcc0',1],'coeur/aortic_valve':['#f0dcc0',1],'coeur/pulmonary_valve':['#f0dcc0',1],
'poumons/bronches':['#e9d3bd',1],'poumons/trachee':['#dcb7a3'],'poumons/anneaux':['#efe5d4'],'poumons/larynx':['#ead9bf'],'foie/ligament':['#d9b9a0'],'digestif/pancreas':['#dcae74'],'digestif/estomac':['#b95f55'],'digestif/oesophage':['#c27a6c'],'digestif/colon':['#b56a58'],'digestif/ileon':['#cd7f6e'],'digestif/jejunum':['#d38876'],'digestif/duodenum':['#d4917c'],
'reins/capsule':['#8e3a30'],'reins/cortex':['#b5604d',1],'reins/colonnes':['#c57a62',1],'reins/pyramides':['#7a2a2c',1],'reins/papilles':['#e2a892',1],'reins/hile':['#e6c79a',1],'reins/ureteres':['#e3c08d'],'reins/vessie':['#cf9a80'],
'yeux/iris':['#2b7480'],'yeux/pupille':['#0a0a0a'],'yeux/cornee':['#ffffff'],'yeux/cristallin':['#dfe9ea',1],'yeux/retine':['#c8593f',1],
'vaisseaux/veines':['#4a5f92'],'coronaires/cave':['#46598c'],'vaisseaux/porte':['#5a5a8e'],'coronaires/art_pulmonaire':['#4f659c'],'coronaires/veine_pulmonaire':['#c04a3c'],'coronaires/aorte':['#c8382f'],'coronaires/coronaires':['#e05a3c'],'vaisseaux/membres_v':['#46598c'],'os/cartilage':['#d9e4e0'],'os/disques':['#c9d3cb'],'thorax/cartilages':['#cfd8cf'],'crane/dents':['#f7f2e6'],'yeux/muscles':['#a63a30'],'foie/vesicule':['#6f8a4a'],'reins/surrenales':['#d8b070'],'reproduction/uterus':['#b9584f'],'reproduction/ovaires':['#ecd9c4'],'reproduction/trompes':['#cf7f70'],'digestif/langue':['#c26a64'],'seins/canaux':['#f0d9b8'],'seins/mamelon':['#b06a58'],'muscles/achille':['#e9dcc3'],'muscles/diaphragme':['#a8443a'],'muscles/peaucier':['#b4564a'],'muscles/quadriceps':['#a4332a'],'muscles/deltoide':['#a5352b'],'muscles/pectoraux':['#a8382e'],'muscles/oblique':['#a03a30'],'muscles/linea':['#e2d6c0']};
const RANGE={crane:'crane',machoire:'crane',dents:'crane',cotes:'thorax',sternum:'thorax',cartilages:'thorax',clavicule:'thorax',scapula:'thorax'};
const BRUIT=`vec3 h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx)*2.-1.;}
float gn(vec3 p){vec3 i=floor(p),f=fract(p),u=f*f*(3.-2.*f);return mix(mix(mix(dot(h3(i),f),dot(h3(i+vec3(1,0,0)),f-vec3(1,0,0)),u.x),mix(dot(h3(i+vec3(0,1,0)),f-vec3(0,1,0)),dot(h3(i+vec3(1,1,0)),f-vec3(1,1,0)),u.x),u.y),mix(mix(dot(h3(i+vec3(0,0,1)),f-vec3(0,0,1)),dot(h3(i+vec3(1,0,1)),f-vec3(1,0,1)),u.x),mix(dot(h3(i+vec3(0,1,1)),f-vec3(0,1,1)),dot(h3(i+1.),f-1.),u.x),u.y),u.z);}`;
export async function creer(toile,{progres,calme,petit}){
 // un morceau perdu en route est redemandé, jusqu'à 4 essais
 const charger=(l,i,essai=1)=>new Promise((ok,ko)=>{const e=document.createElement('script');e.src='corps/'+l+'-'+i+'.js';e.onload=ok;e.onerror=()=>{e.remove();essai<4?setTimeout(()=>charger(l,i,essai+1).then(ok,ko),400*essai):ko(Error(l+' '+i))};document.head.append(e)});
 const lire=async(l,avance)=>{const N=__MORCEAUX__[l],mor=[];let fait=0;await Promise.all(Array.from({length:N},(_,i)=>charger(l,i).then(()=>avance?.(++fait,N))));for(let i=0;i<N;i++){const t=atob(window.CORPS[l][i]),u=new Uint8Array(t.length);for(let j=0;j<t.length;j++)u[j]=t.charCodeAt(j);mor.push(u)}window.CORPS[l]=null;const buf=new Uint8Array(mor.reduce((a,m)=>a+m.length,0));let o=0;for(const m of mor){buf.set(m,o);o+=m.length}return buf};
 await MeshoptDecoder.ready;
 const R=new T.WebGLRenderer({canvas:toile,antialias:true,powerPreference:'high-performance'});
 let dpr=Math.min(devicePixelRatio||1,petit?1.5:1.6);R.setPixelRatio(dpr);R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.0;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.localClippingEnabled=true;
 const S=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.02,20);
 {const c=document.createElement('canvas');c.width=512;c.height=512;const x=c.getContext('2d');let g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,'#0b3f41');g.addColorStop(.6,'#072c30');g.addColorStop(1,'#041b1f');x.fillStyle=g;x.fillRect(0,0,512,512);g=x.createRadialGradient(256,210,10,256,230,300);g.addColorStop(0,'rgba(86,152,142,.42)');g.addColorStop(1,'rgba(86,152,142,0)');x.fillStyle=g;x.fillRect(0,0,512,512);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;S.background=t}
 const pm=new T.PMREMGenerator(R);S.environment=pm.fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.3;
 const cle=new T.DirectionalLight('#fff0dc',2.9);cle.position.set(-1.3,1.9,2.2);cle.target.position.set(0,.3,0);cle.castShadow=true;cle.shadow.mapSize.set(2048,2048);Object.assign(cle.shadow.camera,{left:-.36,right:.36,top:.72,bottom:-.5,near:.5,far:5});cle.shadow.bias=-.0004;cle.shadow.normalBias=.002;cle.shadow.radius=5;S.add(cle,cle.target);
 const dos=new T.DirectionalLight('#8fe0d2',2.4);dos.position.set(1.6,.9,-2);S.add(dos);const app=new T.DirectionalLight('#ffb48f',.7);app.position.set(2,-.4,1.4);S.add(app);
 const temps={value:0},corps={},plan=new T.Plane(V(0,0,-1),9),moitie=new T.Plane(V(1,0,0),0);let organes={},peau,racine,nom;
 const matiere=(k,o)=>{const[b,r,g]=MAT[o],m=new T.MeshPhysicalMaterial({color:PIECE[k]?.[0]||b,roughness:r,clearcoat:o=='os'?.05:.55,clearcoatRoughness:.32,sheen:.35,sheenColor:C('#ff9d86'),sheenRoughness:.6,side:T.FrontSide});
  if(k=='yeux/cornee'){m.transparent=true;m.opacity=.05;m.roughness=.02}if(k=='yeux/pupille'){m.clearcoat=m.sheen=0;m.roughness=1}
  if(k=='cerveau/blanche'){m.polygonOffset=true;m.polygonOffsetFactor=0;m.polygonOffsetUnits=-1800;m.clearcoat=.1}
  const u=m.userData.u={uTeinte:{value:C('#ffb060')},uForce:{value:0},uFade:{value:0},uFlux:{value:0},uSurvol:{value:0},uCoupe:{value:0},uTemps:temps,uGrain:{value:g},uFibre:{value:o=='muscles'&&k!='muscles/achille'?1:0}};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
   s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float cav;attribute float ten;varying float vCav;varying float vTen;varying vec3 vM;').replace('#include <begin_vertex>','#include <begin_vertex>\nvCav=cav;vTen=ten;vM=position;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vCav;varying float vTen;varying vec3 vM;uniform vec3 uTeinte;uniform float uFibre,uForce,uFade,uFlux,uSurvol,uCoupe,uTemps,uGrain;'+BRUIT)
   .replace('#include <color_fragment>',`#include <color_fragment>
    float cr=smoothstep(.22,.62,vCav);diffuseColor.rgb*=mix(.22,1.12,cr);float bt=gn(vM*55.)*.5+gn(vM*160.)*.3;diffuseColor.rgb*=1.+bt*.32;
    if(uFibre>.5){float fi=gn(vM*vec3(330.,26.,330.))+.5*gn(vM*vec3(720.,40.,720.));diffuseColor.rgb*=1.+fi*.42;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.70,.56)*(.8+.2*cr)*(1.+fi*.12),clamp(vTen*.92+smoothstep(.55,1.,fi)*.25,0.,1.));}
    float lu=dot(diffuseColor.rgb,vec3(.3,.6,.1));diffuseColor.rgb=mix(diffuseColor.rgb,uTeinte*(.35+lu*1.7),uForce*.14);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(lu)*vec3(.62,.86,.86),min(uFade*1.6,.82));`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    if(uGrain>0.){vec3 q=vM*(uFibre>.5?vec3(330.,26.,330.):vec3(420.));float e=.35,n0=gn(q)+.6*gn(q*.35);vec3 gr=vec3(gn(q+vec3(e,0,0))+.6*gn((q+vec3(e,0,0))*.35),gn(q+vec3(0,e,0))+.6*gn((q+vec3(0,e,0))*.35),gn(q+vec3(0,0,e))+.6*gn((q+vec3(0,0,e))*.35))-n0;normal=normalize(normal-uGrain*1.5*(viewMatrix*vec4(gr,0.)).xyz);}`)
   .replace('#include <opaque_fragment>',`float fr=1.-saturate(dot(normalize(vViewPosition),normal));float dd=distance(vM,vec3(.02,.48,.03));
    float on=uFlux*pow(.5+.5*sin(dd*62.-uTemps*4.2),6.);
    outgoingLight+=uTeinte*(uForce*(.012+.8*pow(fr,2.8))+on*.85+uSurvol*(.1+.6*pow(fr,1.6)));
    if(uCoupe>.5&&!gl_FrontFacing){outgoingLight=${o=='cerveau'&&!PIECE[k]?.[1]?'vec3(.62,.52,.42)':'diffuseColor.rgb'}*(.62+.1*bt);}
    diffuseColor.a*=mix(1.,.025+.4*pow(fr,2.6),uFade);
    if(isnan(outgoingLight.r+outgoingLight.g+outgoingLight.b)||isinf(outgoingLight.r+outgoingLight.g+outgoingLight.b))outgoingLight=diffuseColor.rgb*.5;outgoingLight=clamp(outgoingLight,0.,40.);diffuseColor.a=isnan(diffuseColor.a)?0.:clamp(diffuseColor.a,0.,1.);
    #include <opaque_fragment>`)};
  return m};
 const poser=(k,geo)=>{let[o,p]=k.split('/');if(o=='os'&&RANGE[p])o=RANGE[p];k=o+'/'+p;const O=organes[o]??={g:new T.Group(),m:[],b:new T.Box3(),fade:0,force:0,flux:0,but:{fade:0,force:0,flux:0}};if(!O.g.parent)racine.add(O.g);
  const me=new T.Mesh(geo,matiere(k,o));me.userData={k,o,p,dedans:!!PIECE[k]?.[1]};me.castShadow=!/vaiss|coron/.test(o)&&!me.userData.dedans;me.receiveShadow=true;me.visible=!me.userData.dedans;O.g.add(me);O.m.push(me);geo.computeBoundingBox();if(!me.userData.dedans)O.b.union(geo.boundingBox)};
 const monter=(buf)=>{const lh=new DataView(buf.buffer).getUint32(0,true),meta=JSON.parse(new TextDecoder().decode(buf.subarray(4,4+lh))),base=4+lh;
 for(const m of meta){const vb=new Uint8Array(m.n*12),ib=new Uint8Array(m.i*4);MeshoptDecoder.decodeVertexBuffer(vb,m.n,12,buf.subarray(base+m.v[0],base+m.v[0]+m.v[1]));MeshoptDecoder.decodeIndexBuffer(ib,m.i,4,buf.subarray(base+m.x[0],base+m.x[0]+m.x[1]));
  const dv=new DataView(vb.buffer),P=new Float32Array(m.n*3),N=new Int8Array(m.n*3),A=new Uint8Array(m.n),Q=new Uint8Array(m.n);for(let i=0;i<m.n;i++){for(let j=0;j<3;j++){P[3*i+j]=m.mn[j]+dv.getUint16(i*12+2*j,true)/65535*(m.mx[j]-m.mn[j]);N[3*i+j]=dv.getInt8(i*12+8+j)}A[i]=vb[i*12+6];Q[i]=vb[i*12+7]}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3,true));g.setAttribute('cav',new T.BufferAttribute(A,1,true));g.setAttribute('ten',new T.BufferAttribute(Q,1,true));g.setIndex(new T.BufferAttribute(new Uint32Array(ib.buffer),1));g.computeBoundingBox();
  if(m.k=='peau/peau')peau=g;else poser(m.k,g)}};
 // peau de verre
 const pu={uT:{value:C('#ffb060')},uF:{value:0},uA:{value:1},uE:{value:0},uSexe:{value:1},uAis:{value:V(.168,.43,0)}};
 const mp=new T.ShaderMaterial({uniforms:pu,transparent:true,depthWrite:false,vertexShader:`varying vec3 n,v,w;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=-p.xyz;w=position;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`varying vec3 n,v,w;uniform vec3 uT;uniform float uF,uA,uE,uSexe;uniform vec3 uAis;void main(){vec3 N=normalize(n),E=normalize(v);float f=clamp(1.-abs(dot(N,E)),0.,1.);vec3 L=normalize(vec3(-.5,.75,.75));float sp=pow(max(dot(reflect(-L,N),E),0.),26.);float b=max(dot(N,normalize(vec3(.75,.25,-.6))),0.);
  vec3 c=mix(vec3(.36,.66,.66),vec3(.93,.95,.88),pow(f,1.6));c+=b*vec3(.2,.5,.45);c=mix(c,uT*1.25,uF*.75);c=mix(c,vec3(.80,.50,.38)*(.5+.75*max(dot(N,L),0.))+pow(f,2.)*vec3(.5,.42,.36),uE*.8);
  float a=.03+.85*pow(f,2.3)+sp*.2+b*f*.35;a+=uE*(.3+.25*max(dot(N,L),0.));
  float q=length((w-vec3(0.,-.045,.085))/vec3(.07,.085,.085));a*=mix(1.,mix(.12,1.,smoothstep(.75,1.25,q)),uSexe);float ai=length((vec3(abs(w.x),w.yz)-uAis)/vec3(.05,.085,.12));a*=mix(.1+.35*uE,1.,smoothstep(.55,1.2,ai));
  gl_FragColor=vec4(c,clamp(a*uA,0.,1.));}`});
 const vetir=c=>{c.mPeau=new T.Mesh(c.peau,mp);c.mPeau.renderOrder=5;c.racine.add(c.mPeau)};
 // repères lumineux
 const halo=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,255,255,.75)');g.addColorStop(.4,'rgba(255,255,255,.18)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new T.CanvasTexture(c)})();
 let reperes={};const baliser=c=>{const y=c.organes.yeux.b,mi=(y.mn??y.min).clone().add(y.max).multiplyScalar(.5),t=(c.organes.os.m.find(m=>/^(tibia|jambes)$/.test(m.userData.p))).geometry.boundingBox,L={oreilles:[[.082,mi.y+.004,mi.z-.085],[-.082,mi.y+.004,mi.z-.085]],chevilles:[[t.max.x-.025,t.min.y+.05,(t.min.z)+.02],[t.min.x+.025,t.min.y+.05,(t.min.z)+.02]]};c.reperes={};for(const k in L)c.reperes[k]=L[k].map(p=>{const s=new T.Sprite(new T.SpriteMaterial({map:halo,transparent:true,depthTest:false,opacity:0,blending:T.AdditiveBlending}));s.position.set(...p);s.scale.setScalar(k=='oreilles'?.06:.13);s.renderOrder=9;c.racine.add(s);return s})};
 const installer=async(l,avance)=>{const buf=await lire(l,avance),c={organes:{},racine:new T.Group()};const avant=[organes,racine];organes=c.organes;racine=c.racine;peau=null;monter(buf);[organes,racine]=avant;c.peau=peau;vetir(c);baliser(c);c.racine.visible=false;S.add(c.racine);corps[l]=c};
 const choisir=l=>{for(const k in corps)corps[k].racine.visible=k==l;const c=corps[l];organes=c.organes;racine=c.racine;reperes=c.reperes;nom=l;foyer=null;pu.uSexe.value=l=='homme'?1:0;pu.uAis.value.set(...(l=='homme'?[.19,.42,-.02]:[.15,.29,-.01]));sale=true};
 const sol=new T.Mesh(new T.CircleGeometry(.62,96),new T.MeshBasicMaterial({map:halo,transparent:true,opacity:.3,color:'#7fc9bc',depthWrite:false}));sol.rotation.x=-Math.PI/2;sol.position.y=-.915;S.add(sol);
 const an=new T.Mesh(new T.RingGeometry(.5,.502,160),new T.MeshBasicMaterial({color:'#bfe3da',transparent:true,opacity:.4,side:T.DoubleSide}));an.rotation.x=-Math.PI/2;an.position.y=-.914;S.add(an);
 const ctl=new OrbitControls(cam,toile);ctl.enableDamping=true;ctl.dampingFactor=.07;ctl.enablePan=false;ctl.minDistance=.16;ctl.maxDistance=5.5;ctl.rotateSpeed=.75;ctl.enableZoom=!petit;toile.style.touchAction='pan-y';
 const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:2}));comp.addPass(new RenderPass(S,cam));comp.addPass(new ShaderPass({uniforms:{tDiffuse:{value:null}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D tDiffuse;varying vec2 u;void main(){vec4 c=texture2D(tDiffuse,u);float s=c.r+c.g+c.b;gl_FragColor=(isnan(s)||isinf(s))?vec4(.05,.12,.12,1.):vec4(clamp(c.rgb,0.,40.),1.);}'}));const bl=new UnrealBloomPass(new T.Vector2(4,4),.26,.7,.82);{const t=bl.setSize.bind(bl);bl.setSize=(w,h)=>t(w/2,h/2)}comp.addPass(bl);comp.addPass(new OutputPass());
 let W=1,H=1,dec=0,decB=0,decY=0,vol=null,touche=false,foyer=null,ouvre=0,ouvB=0,sale=true;
 const taille=(w,h,d,dy)=>{W=w;H=h;decB=d;decY=dy||0;R.setPixelRatio(dpr);R.setSize(w,h,false);comp.setPixelRatio(dpr);comp.setSize(w,h);cam.aspect=w/h;sale=true};
 const vers=(c,dist,az,el,ms)=>{const G=dist>3?[.62,1,-1.35]:[.42,.75,-.55],K=cle.shadow.camera;if(K.top!=G[1]){K.left=-G[0];K.right=G[0];K.top=G[1];K.bottom=G[2];K.updateProjectionMatrix()}const d=cam.position.clone().sub(ctl.target),s=new T.Spherical().setFromVector3(d);let a=az??s.theta;while(a-s.theta>Math.PI)a-=2*Math.PI;while(a-s.theta<-Math.PI)a+=2*Math.PI;vol={t:0,ms:calme?1:ms??1300,c0:ctl.target.clone(),c1:c,s0:s,s1:new T.Spherical(dist,el??Math.PI/2-.06,a)};touche=false};
 const cadre=(h,larg)=>{const t=Math.tan(cam.fov*Math.PI/360),util=Math.max(W-Math.abs(decB)*2,W*.35);return Math.max(h/2/t,larg/2/t/(util/H))};
 const vue=(q,ms)=>q=='pied'?vers(V(0,corps[nom].peau.boundingBox.max.y/2-.46,0),cadre(corps[nom].peau.boundingBox.max.y+1.06,nom=='femme'?1.05:.85),0,Math.PI/2-.03,ms):vers(V(0,corps[nom].peau.boundingBox.max.y-.56,.01),cadre(W<640?1.34:1.24,.7),0,Math.PI/2-.03,ms);
 cam.position.set(1.4,.6,3.6);ctl.target.set(0,.3,0);
 const bute=(o,x)=>Object.assign(organes[o].but,x),OSSEUX=/^(os|thorax|crane)$/;let couche='organes';
 let dernier=null;
 function etat(e){dernier=e;couche=e.couche||'organes';// e : {organes:{id:{c,f,flux}}, reperes:{id:c}, peau:{c,f}, foyer, fond}
  for(const o in organes){const a=e.organes[o];let fade=e.foyer?(e.foyer.includes(o)?0:(/vaiss|coron/.test(o)?.985:.978)):a?0:e.fond;const O=organes[o];O.cache=!!e.cache?.includes(o);
   if(o=='muscles'){if(!e.foyer||!e.foyer.includes(o)){fade=couche=='muscles'&&!e.foyer?0:1;O.cache=O.cache||fade==1}}
   else if(o=='seins'&&!a&&!e.foyer?.includes(o)){fade=1;O.cache=true}
   else if(o=='thorax'||o=='crane'){if(!(e.foyer?.includes(o)))fade=!e.foyer&&/^(os|muscles)$/.test(couche)?0:1;O.cache=O.cache||fade==1}
   else if(!e.foyer){if(couche=='os')fade=o=='os'?0:Math.max(fade,.965);else if(couche=='muscles')fade=OSSEUX.test(o)?0:fade;else if(couche=='peau'){fade=1;O.cache=true}}
   bute(o,{force:a&&(couche=='organes'||e.foyer||couche==o)?a.f??1:0,flux:a?.flux||0,fade});if(a)for(const m of organes[o].m)m.material.userData.u.uTeinte.value.set(a.c)}
  for(const r in reperes)for(const s of reperes[r]){s.userData.but=e.reperes?.[r]?(e.foyer&&e.foyerId!=r?0:.95):0;if(e.reperes?.[r])s.material.color.set(e.reperes[r])}
  pu.uF.but=e.peau?e.peau.f:0;if(e.peau)pu.uT.value.set(e.peau.c);pu.uE.but=e.peauSeule||(couche=='peau'&&!e.foyer)?1:0;pu.uA.but=e.foyer&&!e.peauSeule?.5:couche=='muscles'?.12:couche=='os'?.7:1;
  const ch=JSON.stringify(foyer)!=JSON.stringify(e.foyer||null);foyer=e.foyer||null;if(ch){ouvB=0;ouvre=0;coupe()}sale=true}
 function coupe(){for(const o in organes){const ici=foyer?.includes(o),act=ici&&ouvre>.002;for(const m of organes[o].m){const mt=m.material;if(m.userData.dedans)m.visible=!!act;const mi=foyer?.includes('muscles')&&(o=='muscles'),n=act?1:mi?2:0;if((mt.userData.n||0)!=n){mt.userData.n=n;mt.clippingPlanes=n?[n==2?moitie:plan]:null;mt.clipShadows=n==2;mt.side=n?T.DoubleSide:T.FrontSide;mt.needsUpdate=true}mt.userData.u.uCoupe.value=n==1?1:0}}
  if(foyer&&ouvre>.002){const b=boite(foyer.slice(0,1));plan.constant=b.max.z-(b.max.z-b.min.z)*.62*ouvre}sale=true}
 const boite=l=>{const b=new T.Box3();for(const o of l)if(organes[o])b.union(organes[o].b);return b};
 const cadres=rx=>{const b=new T.Box3();for(const o in organes)for(const m of organes[o].m)if(rx.test(m.userData.k))b.union(m.geometry.boundingBox);if(rx.test('peau/peau'))b.union(corps[nom].peau.boundingBox);return b};
 const zone=z=>{const y=organes.yeux.b.getCenter(V(0,0,0)),p=corps[nom].peau.boundingBox;if(z=='tete')return new T.Box3(V(-.13,y.y-.11,y.z-.19),V(.13,y.y+.13,y.z+.04));if(z=='buste')return new T.Box3(V(p.min.x,-.06,-.1),V(p.max.x,p.max.y-.17,.1));if(z=='haut')return new T.Box3(V(-.3,.02,-.1),V(.3,p.max.y+.02,.12));if(z=='tout')return new T.Box3(V(p.min.x*.8,p.min.y,-.1),V(p.max.x*.8,p.max.y,.1));return cadres(z)};
 function viser(l,opt={}){const b=opt.boite?zone(opt.boite):boite(l),c=b.getCenter(V(0,0,0)),s=b.getSize(V(0,0,0));vers(c,cadre(s.y*(opt.m||1.5),s.x*(opt.m||1.5))+s.z/2,opt.az??.32,opt.el??Math.PI/2-.12)}
 const ray=new T.Raycaster(),pt=new T.Vector2();
 function pointer(x,y){pt.set(x/W*2-1,1-y/H*2);ray.setFromCamera(pt,cam);const l=[];for(const o in organes)if(!organes[o].cache&&(foyer?foyer.includes(o):organes[o].but.fade<.7))for(const m of organes[o].m)if(m.visible)l.push(m);const r=ray.intersectObjects(l,false).find(h=>{const c=h.object.material.clippingPlanes;return !c||c[0].distanceToPoint(h.point)>0});return r?r.object.userData:null}
 function survol(k){for(const o in organes)for(const m of organes[o].m)m.material.userData.u.uSurvol.but=k&&(m.userData.k==k||m.userData.o==k)?1:0}
 const proj=V(0,0,0);const ecran=p=>{proj.set(...p).project(cam);return[(proj.x+1)/2*W,(1-proj.y)/2*H]};
 const h=new T.Clock(),lisse=(a,b,d,v=6)=>Math.abs(b-a)<.002?b:a+(b-a)*(1-Math.exp(-d*v));let apres=()=>{},vis=true,lent=0,nb=0;
 new IntersectionObserver(e=>{vis=e[0].isIntersecting}).observe(toile);ctl.addEventListener('start',()=>{touche=true;vol=null});
 function pas(){requestAnimationFrame(pas);const vrai=Math.min(h.getDelta(),.6),d=Math.min(vrai,.1);if(!vis||document.hidden)return;temps.value+=calme?0:d;const t=temps.value;
  if(vol){vol.t+=vrai*1000;const k=Math.min(1,vol.t/vol.ms),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;ctl.target.lerpVectors(vol.c0,vol.c1,e);const s=new T.Spherical(vol.s0.radius*Math.pow(vol.s1.radius/vol.s0.radius,e),vol.s0.phi+(vol.s1.phi-vol.s0.phi)*e,vol.s0.theta+(vol.s1.theta-vol.s0.theta)*e);cam.position.setFromSpherical(s).add(ctl.target);if(k==1){vol=null;h.t0=t}}
  else if(!touche&&!calme){const a=Math.cos((t-(h.t0||0))*.35)*.05*d;const p=cam.position.sub(ctl.target);p.applyAxisAngle(V(0,1,0),a);cam.position.add(ctl.target)}
  ctl.update();dec=calme?decB:lisse(dec,decB,d,8);cam.setViewOffset(W,H,dec,decY,W,H);
  if(Math.abs(ouvre-ouvB)>.001){ouvre=calme?ouvB:lisse(ouvre,ouvB,d,9);if(Math.abs(ouvre-ouvB)<.004)ouvre=ouvB;coupe()}
  for(const o in organes){const O=organes[o];O.g.visible=!(O.cache&&O.fade>.9);const v=calme?1e3:5.5;for(const k of['fade','force','flux'])O[k]=lisse(O[k],O.but[k],d,v);for(const m of O.m){const u=m.material.userData.u;u.uFade.value=O.fade;u.uForce.value=O.force;u.uFlux.value=O.flux;u.uSurvol.value=lisse(u.uSurvol.value,u.uSurvol.but||0,d,12);const tr=O.fade>.02||m.userData.p=='cornee';if(m.material.transparent!=tr){m.material.transparent=tr;m.material.needsUpdate=true}m.material.depthWrite=O.fade<.6&&m.userData.p!='cornee';const om=!/vaiss|coron/.test(m.userData.o)&&!m.userData.dedans&&O.fade<.5;if(m.castShadow!=om){m.castShadow=om}}}
  for(const r in reperes)for(const s of reperes[r])s.material.opacity=lisse(s.material.opacity,(s.userData.but||0)*(calme?.9:.75+.25*Math.sin(t*2.6)),d,6);
  for(const k of['uF','uA','uE'])pu[k].value=lisse(pu[k].value,pu[k].but??pu[k].value,d,calme?1e3:5);
  if(!calme){const c=(t*1.05)%1,bt=Math.exp(-Math.pow((c-.12)/.06,2))*.028+Math.exp(-Math.pow((c-.34)/.07,2))*.018;for(const[o,s,py]of[['coeur',1-bt,0],['coronaires',1-bt*.55,0],['poumons',1+.012*Math.sin(t*1.5),.05]]){const O=organes[o];if(!O)continue;const p=O.p??=organes[o=='poumons'?o:'coeur'].b.getCenter(V(0,0,0));O.g.scale.setScalar(s);O.g.position.set(p.x*(1-s),(p.y+py)*(1-s),p.z*(1-s))}}
  comp.render();apres();
  nb++;if(nb>20){lent=lent*.95+d*.05;if(nb>40&&lent>.034&&dpr>1){dpr=Math.max(1,dpr-.35);nb=0;lent=0;taille(W,H,decB,decY)}}}
 await installer('homme',progres);choisir('homme');
 const ancre=a=>{const b=cadres(a[0]);return b.isEmpty()?null:[1,2,3].map((q,i)=>{const x='xyz'[i];return b.min[x]+(b.max[x]-b.min[x])*a[q]})};
 const plus=async(l,avance)=>{if(l=='muscles'){if(corps.homme.organes.muscles)return;const buf=await lire(l,avance),av=[organes,racine];organes=corps.homme.organes;racine=corps.homme.racine;monter(buf);const M=organes.muscles;M.fade=M.but.fade=1;M.cache=true;[organes,racine]=av;if(dernier)etat(dernier)}else if(!corps[l])await installer(l,avance);sale=true};
 return{plus,choisir,ancre,a:o=>!!organes[o],taille,vue,etat,viser,ouvrir:v=>{ouvB=v},pointer,survol,ecran,lancer:f=>{apres=f;pas()},bouge:()=>touche||!!vol,mesurer:(n=8)=>{const g=R.getContext(),x=new Uint8Array(4),t=performance.now();for(let i=0;i<n;i++){comp.render();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,x)}return Math.round((performance.now()-t)/n)},info:()=>({tri:R.info.render.triangles,dpr,ms:lent*1000}),toile}}
