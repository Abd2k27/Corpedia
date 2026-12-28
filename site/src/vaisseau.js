// Petit schéma animé d'un vaisseau, pour la drépanocytose. Formes et tailles simplifiées, d'après ce qu'en dit ameli :
// 0 : des globules ronds et d'autres en faucille passent ; 1 : un caillot bouche le vaisseau ; 2 : les deux formes, côte à côte.
export const LEGENDES=['Dans un vaisseau : des globules rouges ronds, et d’autres en forme de faucille.','Un caillot bouche le vaisseau. Après lui, l’oxygène arrive mal.','À gauche, un globule rond. À droite, un globule en faucille.'];
const ROUGE='#c9453c',SOMBRE='#9d2f2b';
function rond(c,r){c.beginPath();c.arc(0,0,r,0,7);c.fillStyle=ROUGE;c.fill();c.beginPath();c.arc(0,0,r*.48,0,7);c.fillStyle='#b23a33';c.fill()}
function faucille(c,r){c.beginPath();c.moveTo(-r*1.25,r*.35);c.quadraticCurveTo(0,-r*1.35,r*1.25,r*.35);c.quadraticCurveTo(0,-r*.3,-r*1.25,r*.35);c.closePath();c.fillStyle=SOMBRE;c.strokeStyle=SOMBRE;c.lineJoin='round';c.lineWidth=r*.22;c.fill();c.stroke()}
// place des globules pris dans le caillot : [décalage, hauteur, angle], en rayons
const BOUCHON=[[0,-2.1,.5],[.3,-.7,-.7],[-.1,.7,1.1],[.3,2.1,-.3],[1.8,-1.5,1.9],[1.9,0,.2],[1.7,1.5,-1.2],[-1.7,-1.4,-.4],[-1.8,.1,.9],[-1.6,1.6,.1]];
export function vaisseau(toile,phase,calme){
 const c=toile.getContext('2d'),G=Array.from({length:26},(_,i)=>({x:(i+.5)/26,y:[-.85,.3,-.25,.9,0,-.6,.6][i%7],s:i%5<2,a:i*2.1,v:.94+(i*.37%1)*.12,k:null,p:0}));
 // les dix premiers globules en faucille vont dans le caillot
 G.filter(g=>g.s).forEach((g,i)=>{if(i<BOUCHON.length)g.k=BOUCHON[i]});
 let avant=0,pris=0,parti=false;
 function image(t){if(toile.isConnected)parti=true;else if(parti)return;
  const d=Math.min(.05,(t-avant)/1000||0);avant=t;const W=toile.clientWidth,H=toile.clientHeight,q=Math.min(2,devicePixelRatio||1);
  if(W&&H){if(toile.width!=Math.round(W*q)||toile.height!=Math.round(H*q)){toile.width=Math.round(W*q);toile.height=Math.round(H*q)}
   const f=phase(),but=f==1?1:0;pris=calme?but:pris+(but-pris)*(1-Math.exp(-d*1.6));c.setTransform(q,0,0,q,0,0);c.clearRect(0,0,W,H);
   if(f==2){const r=H*.27;c.save();c.translate(W*.33,H/2);rond(c,r);c.restore();c.save();c.translate(W*.67,H/2+r*.2);c.rotate(calme?-.4:-.4+Math.sin(t/1400)*.12);faucille(c,r);c.restore()}
   else{const m=H*.14,r=(H-2*m)/7.2,cx=W*.6,g=c.createLinearGradient(0,0,W,0);
    // au-delà du caillot, le vaisseau pâlit
    g.addColorStop(0,'#f6cfca');g.addColorStop(.6,'#f6cfca');g.addColorStop(.72,pris>.02?`rgb(${246-14*pris},${207+13*pris},${202+28*pris})`:'#f6cfca');g.addColorStop(1,pris>.02?`rgb(${246-14*pris},${207+13*pris},${202+28*pris})`:'#f6cfca');
    c.fillStyle=g;c.fillRect(0,m,W,H-2*m);c.fillStyle='#dd8f88';c.fillRect(0,m-4,W,4);c.fillRect(0,H-m,W,4);
    for(const e of G){let x,y,a;const L=W+r*4;
     // avant le caillot les globules ralentissent et s'arrêtent ; après lui, ils s'éloignent et ne sont pas remplacés
     if(!calme){let v=e.v*W*.16/L;const px=e.x*L-r*2;if(!e.k&&pris>.3){if(px<cx)v*=Math.max(0,Math.min(1,(cx-r*(4+((e.a*3)%6))-px)/(r*4)));else if(e.x+v*d>=1)v=0}e.x+=v*d;if(e.x>=1)e.x-=1;e.a+=d*(e.k||pris>.3?.2:.6)}
     x=e.x*L-r*2;y=H/2+e.y*(H/2-m-r*1.1);a=e.a;
     if(e.k){const k=pris;x+=(cx+e.k[0]*r-x)*k;y+=(H/2+e.k[1]*r*1.25-y)*k;a+=(e.k[2]-a)*k}
     else if(calme&&pris&&x>cx-r*3.4)continue;
     c.save();c.translate(x,y);c.rotate(a);e.s?faucille(c,r):rond(c,r);c.restore()}}}
  if(!calme||!parti)requestAnimationFrame(image)}
 requestAnimationFrame(image);return()=>calme&&requestAnimationFrame(image)}
