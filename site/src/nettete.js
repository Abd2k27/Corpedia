// Règle la netteté de l'image selon la vitesse de l'appareil : elle baisse par petits pas quand le mouvement ralentit, et remonte quand il est fluide.
// Si baisser ne change rien (iPhone en économie d'énergie, bloqué à 30 images par seconde), on rend toute la netteté.
// Entre 45 et 56 images par seconde, on ne touche à rien : c'est déjà fluide, autant garder une image fine.
const LENT=1/45,FLUIDE=1/56,IMAGES=45,PAS=.2,DEBUT=3;
export function nettete(max,min=1){
 const crans=[max];while(crans.at(-1)-PAS>=min-.01)crans.push(+(crans.at(-1)-PAS).toFixed(2));if(crans.at(-1)>min)crans.push(min);
 let c=0,mes=[],passe=0,depart=0,calme=0,attente=6,montee=-1e9,repos=0;
 const vider=()=>{mes=[]},aller=n=>{c=n;vider();calme=0;return crans[c]};
 return{get valeur(){return crans[c]},vider,
  // à chaque image, avec sa durée en secondes ; rend la nouvelle netteté, ou null si rien ne change
  image(s){if(crans.length<2)return null;if(s>.25){vider();return null}passe+=s;if(passe<DEBUT)return null;mes.push(s);if(mes.length<IMAGES)return null;
   // moyenne sans les images les plus longues : un chargement ne compte pas
   const l=mes.sort((a,b)=>a-b).slice(0,Math.floor(IMAGES*.9)),m=l.reduce((a,b)=>a+b)/l.length,duree=mes.reduce((a,b)=>a+b);vider();
   if(m>LENT){calme=0;if(passe<repos)return null;
    if(passe-montee<10){attente=Math.min(120,attente*2);montee=-1e9}
    if(!c)depart=m;if(c<crans.length-1)return aller(c+1);
    if(m>depart*.9){repos=passe+120;return aller(0)}return null}
   if(m<FLUIDE&&c){calme+=duree;if(calme>=attente){montee=passe;return aller(c-1)}}else calme=0;return null}}}
