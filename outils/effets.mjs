// Fabrique site/src/effets.json : effets extraits + traduction en mots simples (à relire par un pharmacien)
import fs from 'fs';
const ici=p=>new URL(p,import.meta.url).pathname.split('/').map(decodeURIComponent).join('/');
const res=JSON.parse(fs.readFileSync(ici('../extraction/resultats.json')));
const N=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/’/g,"'").trim();
const L=`leucocytopenie|Baisse des globules blancs
leucopenie|Baisse des globules blancs
thrombocytopenie|Baisse des plaquettes, qui aident le sang à coaguler
agranulocytose|Chute grave de certains globules blancs
pancytopenie|Baisse de toutes les cellules du sang
reaction allergique|Réaction allergique
reactions allergiques|Réactions allergiques
anaphylaxie|Réaction allergique grave
angio-oedeme et reaction/choc anaphylactique|Gonflement du visage et réaction allergique grave
reactions d'hypersensibilite telles que fievre|Réaction de type allergique, avec fièvre
hyperglycemie|Trop de sucre dans le sang
hypoglycemie|Pas assez de sucre dans le sang
hyponatremie|Manque de sodium dans le sang
anorexie|Perte d’appétit
prise de poids|Prise de poids
depression|Dépression
changement de l'humeur (y compris anxiete)|Changement d’humeur, anxiété
insomnie|Difficulté à dormir
confusion|Confusion
agitation|Agitation
agressivite|Agressivité
hallucinations|Hallucinations
cauchemars|Cauchemars
somnolence|Envie de dormir
sensation vertigineuse|Tête qui tourne
cephalee (en particulier au debut du traitement)|Mal de tête, surtout au début du traitement
cephalees|Maux de tête
etourdissements|Étourdissements
paresthesie|Fourmillements
paresthesies|Fourmillements
hypoesthesie|Sens du toucher diminué
troubles du gout|Goût modifié
dysgueusie|Goût modifié
tremblement|Tremblements
syncope|Évanouissement
hypertonie|Muscles trop tendus
neuropathie peripherique|Atteinte des nerfs des bras ou des jambes
trouble extrapyramidal|Mouvements anormaux, raideur
amnesie|Trous de mémoire
vertiges|Vertiges
myasthenie|Muscles qui se fatiguent anormalement vite
myasthenie oculaire|Faiblesse des muscles des yeux
trouble visuel (y compris, diplopie)|Vue troublée, vision double
vision trouble|Vue trouble
vision floue|Vue floue
troubles visuels|Troubles de la vue
acouphene|Bourdonnements d’oreille
acouphenes|Bourdonnements d’oreille
perte d'audition|Perte d’audition
palpitations|Cœur qui bat fort ou vite
arythmie (y compris bradycardie, tachycardie ventriculaire et fibrillation auriculaire)|Cœur qui bat trop lentement, trop vite ou irrégulièrement
infarctus du myocarde|Crise cardiaque
bouffee vasomotrice|Bouffées de chaleur, rougeur
hypotension|Tension trop basse
vascularite|Inflammation des vaisseaux
dyspnee|Essoufflement
toux|Toux
rhinite|Nez qui coule ou bouché
bronchospasme|Bronches qui se resserrent
nasopharyngite|Rhume, gorge irritée
douleur pharyngolaryngee|Mal de gorge
epistaxis|Saignement de nez
douleur abdominale|Mal au ventre
douleurs abdominales|Mal au ventre
douleurs abdominales hautes et basses|Mal au ventre
nausee|Envie de vomir
nausees|Envie de vomir
nausees/vomissements|Envie de vomir, vomissements
vomissement|Vomissements
vomissements|Vomissements
dyspepsie|Digestion difficile
troubles du transit (y compris diarrhee et constipation)|Diarrhée ou constipation
constipation|Constipation
diarrhee|Diarrhée
flatulence|Gaz
flatulences|Gaz
eructation|Rots
polypes des glandes fundiques (benins)|Petites excroissances bénignes dans l’estomac
secheresse buccale|Bouche sèche
stomatite|Inflammation de la bouche
candidose gastro-intestinale|Infection digestive par un champignon
colite microscopique|Inflammation du gros intestin
pancreatite|Inflammation du pancréas
gastrite|Inflammation de l’estomac
hyperplasie gingivale|Gencives qui gonflent
hepatite|Inflammation du foie
hepatite avec ou sans ictere|Inflammation du foie, avec ou sans jaunisse
ictere|Jaunisse
cholestase|Bile qui s’écoule mal
insuffisance hepatique|Foie qui ne fonctionne plus assez
elevation de l'enzyme hepatique|Analyses du foie perturbées
augmentation des enzymes hepatiques|Analyses du foie perturbées
anomalies des tests de la fonction hepatique|Analyses du foie anormales
alopecie|Chute de cheveux
purpura|Taches rouges ou violettes sur la peau
changement de coloration cutanee|Couleur de peau modifiée
hyperhidrose|Transpiration excessive
augmentation de la sudation|Transpiration plus forte
prurit|Démangeaisons
eruption cutanee|Boutons ou plaques
rash|Boutons ou plaques
dermatite|Peau irritée
exantheme|Rougeurs étendues
urticaire|Urticaire
photosensibilite|Peau plus sensible au soleil
angio-oedeme|Gonflement du visage ou de la gorge
oedeme de quincke|Gonflement brutal du visage ou de la gorge
oedeme angioneurotique|Gonflement brutal du visage ou de la gorge
erytheme polymorphe|Plaques rouges en forme de cible
dermite exfoliante|Peau qui pèle sur une grande surface
dermatose bulleuse dont erytheme polymorphe|Bulles ou plaques rouges sur la peau
syndrome de stevens-johnson|Réaction grave de la peau, avec bulles
syndrome de stevens-johnson (ssj)|Réaction grave de la peau, avec bulles
necrolyse epidermique toxique|Décollement grave de la peau
necrolyse epidermique toxique (net)|Décollement grave de la peau
syndrome de lyell et reaction lichenoide d'origine medicamenteuse|Décollement grave de la peau, plaques violacées
pustulose exanthematique aigue generalisee (peag)|Éruption soudaine de petits boutons à pus
reaction medicamenteuse avec eosinophilie et symptomes systemiques (dress)|Réaction grave au médicament : éruption, fièvre, organes touchés
lupus erythemateux cutane subaigu|Plaques rouges liées à une réaction immunitaire
oedeme des chevilles|Chevilles gonflées
crampes musculaires|Crampes
spasmes musculaires|Contractions des muscles
arthralgie|Douleurs des articulations
arthralgies|Douleurs des articulations
myalgie|Douleurs des muscles
myalgies|Douleurs des muscles
douleur dorsale|Mal de dos
douleur cervicale|Mal au cou
douleur des extremites|Douleur des mains ou des pieds
gonflement des articulations|Articulations gonflées
fatigue musculaire|Muscles fatigués
faiblesses musculaires|Muscles affaiblis
fracture de la hanche, du poignet ou des vertebres|Fracture de la hanche, du poignet ou d’une vertèbre
myopathie|Maladie des muscles
myosite|Inflammation des muscles
rhabdomyolyse|Destruction grave du muscle
rupture musculaire|Déchirure d’un muscle
tendinopathie, parfois compliquee d'une rupture|Tendon abîmé, parfois rompu
syndrome lupoide|Réaction qui ressemble à un lupus
myopathie necrosante a mediation auto-immune|Atteinte grave des muscles, d’origine immunitaire
trouble de la miction|Difficulté à uriner
nycturie|Se lever la nuit pour uriner
augmentation de la frequence urinaire|Uriner plus souvent
nephrite tubulo-interstitielle (avec evolution possible vers une insuffisance renale)|Inflammation des reins
impuissance|Troubles de l’érection
gynecomastie|Seins qui gonflent chez l’homme
oedeme|Gonflement dû à l’eau retenue
oedeme peripherique|Bras ou jambes gonflés
fatigue|Fatigue
asthenie|Manque de force
douleur thoracique|Douleur dans la poitrine
douleur|Douleur
malaise|Malaise
pyrexie|Fièvre
augmentation du poids|Prise de poids
diminution du poids|Perte de poids
augmentation du taux sanguin de la creatine phosphokinase|Signe de souffrance des muscles dans le sang
leucocyturie|Globules blancs dans les urines`;
const g=Object.fromEntries(L.split('\n').map(l=>l.split('|')));
const F=['tres frequent','frequent','peu frequent','rare','tres rare','indeterminee'];
const propre=s=>s.replace(/\s*\(voir (?:la )?rubrique[^)]*\)/g,'').trim();
const M={'63458349':'amlor','64103828':'mopral','69902323':'tahor'},out={};
for(const m of res){const k=M[m.cis];if(!k)continue;
 out[k]={cis:m.cis,effets:m.effets.map(e=>{const t=propre(e.effet),p=g[N(t)];if(!p)console.log('??',k,t);return[e.organe,F.indexOf(e.frequence),p||t,t[0].toUpperCase()+t.slice(1)]}).sort((a,b)=>a[1]-b[1]),
 cote:m.cote.filter(c=>c[0]).map(c=>[c[0],propre(c[1])])};console.log(k,out[k].effets.length,'effets')}
fs.writeFileSync(ici('../site/src/effets.json'),JSON.stringify(out));
