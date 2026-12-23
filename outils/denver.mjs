// Jambes de la femme : muscles, os, cartilages et ligaments de l'université de Denver (Andreassen et al., CC BY 4.0).
// Même femme que le modèle HuBMAP (Visible Human Female), mais couchée, jambes serrées et pieds pointés : on ouvre les jambes et on redresse les pieds.
import fs from 'fs';import {ici,nettoyer} from './emballer.mjs';import {bp3d} from './pieces.mjs';
const DOS=ici('../corps/denver/stl/');
function stl(f){const b=fs.readFileSync(f),c=b.readUInt32LE(80),P=[];if(b.length==84+50*c)for(let i=0;i<c;i++)for(let j=3;j<12;j++)P.push(b.readFloatLE(84+50*i+4*j));else for(const m of b.toString('latin1').matchAll(/vertex\s+(\S+)\s+(\S+)\s+(\S+)/g))P.push(+m[1],+m[2],+m[3]);
 // repère de HuBMAP : gauche = +x, haut = +y, avant = +z, en mètres (bassins superposés à 2 mm près)
 const Q=new Array(P.length);for(let i=0;i<P.length;i+=3){Q[i]=.5302-P[i]/1000;Q[i+1]=P[i+2]/1000-.8655;Q[i+2]=P[i+1]/1000-.515}return Q}
// décalages mesurés entre les deux modèles, puis affinés pour que muscles et pieds restent sous la peau : [hauteur, dx, dy, dz] à la hanche, au genou, à la cheville ; cheville = centre de rotation du pied ; angles en degrés
export const POSE={Left:{l:[[-.02,.0014,-.0001,-.0009],[-.377,.062,-.0045,-.0005],[-.706,.1055,0,.0065]],c:[.022,-.716,-.092],pique:31,ouvre:13},Right:{l:[[-.02,-.0016,-.0004,-.0002],[-.377,-.050,-.0035,.023],[-.710,-.0885,.009,.031]],c:[-.0595,-.722,-.106],pique:31,ouvre:-5}};
const doux=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const droite=(l,y)=>{if(y>=l[0][0])return l[0].slice(1);for(let i=1;i<l.length;i++)if(y>=l[i][0]){const u=(l[i-1][0]-y)/(l[i-1][0]-l[i][0]);return[1,2,3].map(j=>l[i-1][j]*(1-u)+l[i][j]*u)}return l.at(-1).slice(1)};
// coins adoucis : moyenne des décalages sur 6 cm
const decal=(l,y)=>{const s=[0,0,0];let w=0;for(let k=-3;k<=3;k++){const p=4-Math.abs(k),d=droite(l,y+k*.01);for(let j=0;j<3;j++)s[j]+=p*d[j];w+=p}return s.map(v=>v/w)};
export function poser(P,cote,pied){const{l,c,pique,ouvre}=POSE[cote],a=pique*Math.PI/180,b=ouvre*Math.PI/180;
 for(let i=0;i<P.length;i+=3){let x=P[i],y=P[i+1],z=P[i+2];const d=decal(l,Math.max(y,l[2][0])),w=pied??doux((c[1]+.05-y)/.055);if(w){const u=a*w,v=b*w,X=x-c[0],Y=y-c[1],Z=z-c[2],z1=Z*Math.cos(u)-Y*Math.sin(u),y1=Y*Math.cos(u)+Z*Math.sin(u);x=c[0]+X*Math.cos(v)+z1*Math.sin(v);z=c[2]+z1*Math.cos(v)-X*Math.sin(v);y=c[1]+y1}
  P[i]=x+d[0];P[i+1]=y+d[1];P[i+2]=z+d[2]}return P}
const NOM={BicepsFemorisLong:'long head of biceps femoris',BicepsFemorisLongHead:'long head of biceps femoris',BicepsFemorisShort:'short head of biceps femoris',BicepsFemorisShortHead:'short head of biceps femoris',GastrocnemiusLateral:'lateral head of gastrocnemius',GastrocnemiusMedial:'medial head of gastrocnemius',Illiacus:'iliacus',InferiorGemellus:'gemellus inferior',SuperiorGemellus:'gemellus superior',PeroneusLongus:'fibularis longus',QuadratisFemoris:'quadratus femoris',Semitendonosus:'semitendinosus',
 Calcaneous:'calcaneus',Cuboid:'cuboid bone',IntermediateCuneiform:'intermediate cuneiform bone',LateralCuneiform:'lateral cuneiform bone',MedialCuneiform:'medial cuneiform bone',Navicular:'navicular bone of foot',Phalanges:'metatarsals and phalanges of foot',
 FemurDistal:'cartilage of distal femur',FemurHead:'cartilage of femoral head',PelvisAcetabulum:'cartilage of acetabulum',TibiaDistal:'cartilage of distal tibia',TibiaLateral:'cartilage of lateral tibial plateau',TibiaMedial:'cartilage of medial tibial plateau',ACL:'anterior cruciate ligament',PCL:'posterior cruciate ligament',LCL:'fibular collateral ligament',MCL:'tibial collateral ligament'};
export function denver(){const out=[];for(const f of fs.readdirSync(DOS).filter(x=>x.endsWith('.stl')).sort()){const[,cote,genre,n]=f.match(/^VHF_(Left|Right)_(\w+?)_(\w+)_smooth/);if(/Pelvis$|Sacrum|Coccyx/.test(n)&&genre=='Bone')continue;
  let en=NOM[n]||n.replace(/([a-z])([A-Z])/g,'$1 $2').toLowerCase();if(genre=='Cartilage'&&/^(Patella|Talus)$/.test(n))en='cartilage of '+n.toLowerCase();
  const k=genre=='Muscle'?bp3d(en,new Set(['muscle organ'])):genre=='Bone'?({Femur:'os/femur',Patella:'os/rotule',Tibia:'os/tibia',Fibula:'os/tibia'})[n]||'os/pied':genre=='Ligament'?'os/ligaments':'os/cartilage';
  if(!k){console.log('sans groupe :',f);continue}const{P,I}=nettoyer(stl(DOS+f),null);
  const pied=k=='os/pied'||n=='Talus'?1:genre=='Muscle'?undefined:0;poser(P,cote,pied);out.push({k,P,I,en:cote+' '+en})}return out}
