// Tendons de la coiffe des rotateurs : dans BodyParts3D, les quatre muscles vont jusqu'à l'humérus sans distinguer leur tendon.
// Le bout qui s'attache à l'os est séparé du muscle, sur la longueur habituelle d'un tendon. La limite est à montrer à un professionnel.
const COIFFE=[[/supraspinatus/,'supra-épineux',.028],[/infraspinatus/,'l’infra-épineux',.03],[/subscapularis/,'subscapulaire',.027],[/teres minor/,'petit rond',.021]];
export function coiffe(P,I,reel){
 const c=COIFFE.find(x=>x[0].test(reel.toLowerCase()));if(!c)return null;
 // attache : la moyenne des points les plus en dehors
 const n=P.length/3,t=Array.from({length:n},(_,i)=>i).sort((a,b)=>Math.abs(P[3*b])-Math.abs(P[3*a])).slice(0,Math.ceil(n*.05)),A=[0,1,2].map(j=>t.reduce((s,i)=>s+P[3*i+j],0)/t.length),d=v=>Math.hypot(v[0]-A[0],v[1]-A[1],v[2]-A[2])-c[2];
 const part=signe=>{const Q=[],J=[],ids=new Map(),bord=new Map(),pt=v=>{const k=v.map(x=>Math.round(x*1e6)).join();let q=ids.get(k);if(q===undefined){ids.set(k,q=Q.length/3);Q.push(...v)}return q};
  for(let i=0;i<I.length;i+=3){const T=[0,1,2].map(e=>[0,1,2].map(j=>P[3*I[i+e]+j])),D=T.map(v=>d(v)*signe),l=[];let coupe=[];
   for(let e=0;e<3;e++){const f=(e+1)%3;if(D[e]<=0)l.push(pt(T[e]));if(D[e]<=0!=D[f]<=0){// même point des deux côtés de l'arête
     const[a,b,u,w]=D[e]<=0?[T[e],T[f],D[e],D[f]]:[T[f],T[e],D[f],D[e]],k=u/(u-w),q=pt(a.map((x,j)=>x+k*(b[j]-x)));l.push(q);coupe.push([q,D[e]<=0])}}
   for(let e=2;e<l.length;e++)J.push(l[0],l[e-1],l[e]);if(coupe.length==2){const s=coupe.find(x=>x[1])[0],r=coupe.find(x=>!x[1])[0];if(s!=r)bord.set(r,s)}}
  // la coupe est refermée, pour que chaque pièce soit pleine quand on la regarde seule
  while(bord.size){const L=[];let k=bord.keys().next().value;while(bord.has(k)){L.push(k);const s=bord.get(k);bord.delete(k);k=s}if(L.length<3)continue;const m=[0,1,2].map(j=>L.reduce((s,v)=>s+Q[3*v+j],0)/L.length),o=Q.length/3;Q.push(...m);for(let e=0;e<L.length;e++)J.push(o,L[e],L[(e+1)%L.length])}
  return{P:Q,I:J}};
 const cote=/left/i.test(reel)?'gauche':'droit',en=reel.replace(/_/g,' ');return{muscle:part(-1),tendon:part(1),nom:{fr:`Tendon ${c[1].startsWith('l’')?'de ':'du '}${c[1]}, côté ${cote}`,en:'tendon of '+en}}}
