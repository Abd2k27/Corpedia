# Une fiche par produit vendu d'une substance, rangées par marque : chaque marque garde les informations de son propre document.
# Usage : python extraction/marques.py <dossier Excipedia> [dossier de sortie, avec un /] [code ATC]...   (sans code : tous les médicaments vendus)   → site/marques/<cis>.json et site/marques/index.json
# Un document mal lu ne donne pas d'effets : la page dit pourquoi et mène au document. On n'affiche jamais les effets d'une autre marque.
import copy,json,os,re,shutil,sys
from collections import defaultdict,Counter
from multiprocessing import Pool
from pathlib import Path
import extraire as X,lot as L,fiches as F,empreintes as E,telecharger as T,mots,ema
from excipedia.parsing import extraire_61 # après extraire.py, qui indique où est Excipedia
LU=json.load(open(X.S/'lectures.json'));S=X.S.parent/'site/marques'
# Un peu moins strict que lot.py, qui choisit le meilleur document parmi plusieurs : ici il n'y en a qu'un. Ce qui n'a pas de fréquence sûre reste affiché à part, en toutes lettres.
# Une liste courte est acceptée si pas un mot du document ne manque : tout ce qui n'est pas rangé est montré tel quel.
# Le document officiel se contredit : on renvoie vers lui sans rien ranger. Latanoprost EG : deux colonnes « Très fréquents » de suite.
ERREUR_DOCUMENT={'64431910'}
# Lorviqua et Kapruvia : le lecteur automatique ne garde que les notes sous le tableau. On prend la lecture à la main (lectures.json), ou le lien si le document a changé.
ERREUR_DOCUMENT|={'63776483','66586838','60144119'}
# Loqtorzi : noms d'effets coupés en deux par le tableau (« Trouble | acidobasique ») ; le lien en attendant une lecture propre.
ERREUR_DOCUMENT|={'63262400'}
# Clopidogrel Krka : tableau coupé au milieu des mots (« hémophilie | A acquise »), des effets immunitaires se perdent.
ERREUR_DOCUMENT|={'61767507'}
court=lambda x:0<x[1] and x[3]>=.85 and x[4]==0
assez=lambda x:x[0] in L.MAIN or x[1]>=5 and x[2]>=3 and x[3]>=.85 and x[4]<=3 or court(x)
def lecture(h):
    for q in LU.values():
        if isinstance(q,dict) and h in q['textes']: b=LU[q['comme']] if 'comme' in q else {'effets':[]};return q['effets']+b['effets'],q.get('phrases',b.get('phrases',[]))
PUBLIC=re.compile(r' (?:ADULTES?|ENFANTS?|NOURRISSONS?|PEDIATRIQUE)\b.*')
def decouper(nom):
    """« DOLIPRANE ADULTES 1000 mg, suppositoire » → marque, dose, forme"""
    nom=re.sub(r'^(\S.*?) ((?:suspension|solution|poudre|dispersion) (?:injectable|pour|à diluer|et solvant)\b.*)$',lambda m:m[0] if re.search(r'[\d,]',m[1]) else m[1]+', '+m[2],nom) # « FLUAD suspension injectable en seringue »
    t,_,forme=nom.partition(', ');m=re.match(r'(.*?) (\d.*)$',t);marque,dose=m.groups() if m else (t,'')
    if not forme: # virgule oubliée : « 500 mg poudre pour solution buvable »
        x=re.match(r'([\d ,.]+(?:mg/ml|mg|g|ml|%))\s+(.+)$',dose,re.I)
        if x: dose,forme=x.groups()
    x=re.match(r'(\d.*?), (.+)$',forme) if not dose else None # « GIBITER EASYHALER, 160 microgrammes/…, poudre »
    if x: dose,forme=x.groups()
    if not forme: # autres oublis : « 5 mg/dose KwikPen solution injectable », « 50 mg,comprimé »
        x=re.match(r'(.*?\d.*?)[ ,]+((?:solution|poudre|comprimé|suspension|gélule|capsule|crème|collyre|sirop)\b.*)$',dose,re.I)
        if x: dose,forme=x[1].strip(' ,'),x[2]
    p=PUBLIC.search(marque);return ' '.join(PUBLIC.sub('',marque).split()),dose.replace('POUR CENT','%'),forme,'enfants' if p and 'PED' in p[0] else p[0].strip().lower() if p else ''
PIQ=r'^(?!.*(?:injectable|perfusion|injection|parenteral))' # une piqûre reste une piqûre
ORAL=r'buvable|\boral|sirop|enteral' # on n'écrit « à boire » ou « à dissoudre » que si le nom officiel le dit
COURTES=[(r'radiopharm|marquage','Produit radioactif'),(r'prick','Test sur la peau'),(r'\bcolle\b','Colle chirurgicale'),(r'cardioplegie|conservation d.?.?organe|fraction sanguine','Usage à l’hôpital'),(r'endotrach','À verser dans la trachée'),(r'sublinguale.*pulveris','Spray sous la langue'),
 (r'(?:injectable|perfusion|parenteral).*(?:inhal|aerosol)|aerosol.*parenteral','Injection ou à inhaler'),(r'(?:injectable|perfusion).*intra-?vesical|intra-?vesical.*(?:injectable|perfusion)','Injection ou voie vésicale'),(r'injectable ou rectale','Injection ou voie rectale'),
 (r'(?:buvable|orale?) ?(?:ou|et|/) ?rectale','À boire ou en lavement'),(r'buvable ou.*nasal','À boire ou pour le nez'),(r'capsule.*orale ou vaginale|capsule molle ou capsule molle vaginale','Capsule à avaler ou vaginale'),
 (r'^gel.*intestinal','Gel par sonde'),(r'^gel.*uretral','Gel pour l’urètre'),(r'moussante|suspension et gel pour gel',lambda f:'Gel' if 'gel' in f else 'Liquide pour la peau'),(r'lyophilisat.*parenteral','Injection'),
 (r'intra-?uterin','Stérilet'),(r'implant','Implant'),(r'radiopharm|generateur','Produit radioactif'),(r'dialys|hemofiltr|hemodiafiltr','Dialyse'),
 (PIQ+r'.*(?:ophtalmique|opthalmique|oculaire)',lambda f:'Pommade pour les yeux' if 'pommade' in f else 'Gel pour les yeux' if 'gel' in f else 'Liquide pour les yeux'),(r'collyre','Collyre'),
 (PIQ+r'.*(?:auriculaire)','Gouttes pour les oreilles'),(PIQ+r'.*(?:nasal|par voie nasale)',lambda f:'Pommade pour le nez' if re.search('pommade|gel',f) else 'Spray pour le nez' if 'pulveris' in f else 'Liquide pour le nez'),
 (PIQ+r'.*\bovule','Ovule'),(PIQ+r'.*vagina',lambda f:next((n for k,n in(('comprime','Comprimé vaginal'),('capsule','Capsule vaginale'),('creme','Crème vaginale'),('gel','Gel vaginal')) if k in f),'Voie vaginale')),
 (PIQ+r'.*(?:rectal|lavement)',lambda f:next((n for k,n in(('suppositoire','Suppositoire'),('creme','Crème rectale'),('pommade','Pommade rectale'),('gel','Gel rectal'),('mousse','Mousse rectale')) if k in f),'Lavement')),
 (r'transdermique|\bpatch|emplatre',lambda f:'Gel' if 'gel ' in f else 'Patch'),(r'vernis','Vernis à ongles'),(r'shamp','Shampooing'),(r'dentifrice','Dentifrice'),(r'gomme','Gomme à mâcher'),(r'^pastille','Pastille'),(r'tisane|plantes? en vrac','Tisane'),
 (r'bain de bouche','Bain de bouche'),(r'collutoire|pulverisation bucc','Spray pour la bouche'),(PIQ+r'(?:gel|creme|pate|solution|suspension).*(?:buccal|gingival|dentaire|dental|periodontal)','Pour la bouche'),
 (r'pansement|compresse','Pansement'),(r'^gaz|gaz medicinal','Gaz à respirer'),(r'irrigation|lavage','Solution de lavage'),(r'intra-?vesical','Voie vésicale'),
 (PIQ+r'.*(?:cutane|application|usage externe|dermique|topique|\blotion|pour bain)',lambda f:next((n for k,n in(('creme','Crème'),('pommade','Pommade'),('gel','Gel'),('mousse','Mousse pour la peau'),('emulsion','Émulsion pour la peau'),('pate','Pâte pour la peau'),('poudre','Poudre pour la peau')) if k in f),'Liquide pour la peau')),
 (r'^creme','Crème'),(r'^pommade','Pommade'),(r'^gel(?!ule)\b(?!.*(?:oral|buvable|sachet))','Gel'),(r'^gele?e? ?.*(?:oral|buvable|sachet)','Gel à avaler'),
 (r'inhal','À inhaler'),(r'suppositoire','Suppositoire'),(r'film','Film à fondre'),(r'dispersible (?:ou|/) a croquer','Comprimé à dissoudre ou à croquer'),(r'orodispersible',lambda f:'Granulés à fondre' if 'granul' in f else 'Comprimé à fondre'),(r'lyophilisat','Comprimé à fondre'),(r'a croquer','Comprimé à croquer'),(r'a sucer','Comprimé à sucer'),(r'comprimes? (?:effervescent|dispersible)','Comprimé à dissoudre'),(r'comprime','Comprimé'),(r'gelule','Gélule'),(r'capsule','Capsule'),(r'stylo','Stylo à injecter'),(r'seringue','Seringue à injecter'),(r'injectable|cartouche|injection|parenteral','Injection'),(r'perfusion','Perfusion'),(r'goutte.*buvable|buvable.*goutte','Gouttes à boire'),(r'granules','Granulés'),
 (r'poudre',lambda f:'Poudre à dissoudre' if re.search(ORAL,f) else 'Poudre'),(r'suspension|solution|sirop',lambda f:'Liquide à boire' if re.search(ORAL,f) else 'Suspension' if 'suspension' in f else 'Solution')]
def courte(f):
    n=X.norm(f)
    for r,c in COURTES:
        if re.search(r,n): return c(n) if callable(c) else c
    return f[:1].upper()+f[1:] if f else 'Boîte'
def labo(t):
    """« OPELLA HEALTHCARE FRANCE SAS » → « Opella Healthcare France » : sans la forme juridique, les sigles courts restent en capitales"""
    t=re.sub(r"\s*\(.*?\)",'',' '.join(t.split()));t=re.sub(r",? ?\b(?:S\.?A\.?S\.?U?|S\.?A\.?|SARL|AG|GMBH|LTD|LIMITED|dd)\b\.?,?",'',t,flags=re.I).strip(' ,-')
    t=re.sub(r'^laboratoires? ','',t,flags=re.I) # la page écrit déjà « laboratoire »
    return ' '.join({'SANTE':'Santé','GENERIQUES':'Génériques','TEVA':'Teva','KABI':'Kabi','EG LABO':'EG Labo'}.get(w,w.capitalize() if w.isupper() and len(w)>4 else w) for w in t.split())
# Même substance, autre usage : cela se lit dans les indications de la boîte, pas dans le code ATC. zones, en deux mots, corps concerné. À relire par un pharmacien.
AUTRES=[('G04BE',r'arterielle pulmonaire',r'erectile',('poumons,vaisseaux','Tension dans les artères des poumons','')),
 ('A10BJ',r'(?:gestion|controle|perte) (?:du|de) poids|obesite',r'traitement (?:du|de) diabete|diabete de type 2 insuffisamment',('metabolisme','Surpoids, obésité','')),
 ('M05BA07',r'\bpaget',r'osteopor',('muscles','Maladie osseuse de Paget','')),
 ('M05B',r'complications osseuses|metasta',r'osteopor',('muscles','Os fragilisés par un cancer','')),
 # sans « non » : l'indication suffit
 ('A06A',r'coloscop|lavage intestinal|preparation colique|vidange',r'constipation',('digestif','Vider l’intestin avant un examen','')),
 ('A16AA06',r'dyspep',r'homocystinurie',('digestif','Troubles de la digestion','')),
 ('D11AX',r'hemangiome',r'(?!)',('peau','Hémangiome du bébé','')),
 ('G04BX',r'calcul|lithiase|uric|uraturie',r'priapisme',('reins','Calculs des reins','')),
 ('J06BB',r'ricine',r'(?!)',('immunite','Intoxication à la ricine','')),
 ('L04AX03',r'leucemie|carcinome|adenocarcinome',r'polyarthrite',('','Certains cancers','')),
 ('N02BA51',r'migraine',r'(?!)',('nerfs','Migraine','')),
 ('N02BE51',r'\brhume|rhinit|rhinopharyng|etats? grippa',r'(?!)',('poumons','Rhume, état grippal','')),
 ('N07XX',r'jambes sans repos',r'(?!)',('nerfs','Jambes sans repos','')),
 ('N07XX',r'leber',r'(?!)',('yeux,nerfs','Maladie rare du nerf de l’œil','')),
 ('R07AX',r'rales',r'(?!)',('poumons','Encombrement en fin de vie','')),
 ('S01XA20',r'heméralopie|hemeralopie|myopie',r'secheresse|oeil sec',('yeux','Vue dans la pénombre',''))]
def usage(a,u,t):
    n=X.norm(' '.join(u))
    for k,oui,non,q in AUTRES:
        if a.startswith(k) and re.search(oui,n) and not re.search(non,n): return q
    return F.usage_atc(a,t)
PRODUITS=PREP=None
# le même document sert à noter puis à écrire la fiche : on ne le lit qu'une fois
_lire=X.lire;_vu=[None,None]
def lire_une_fois(c,docs):
    if _vu[0]!=c: _vu[:]=[c,_lire(c,docs)]
    return copy.deepcopy(_vu[1])
X.lire=lire_une_fois
# un titre d'organe, « sans objet » ou une fréquence à la place d'un effet : les colonnes du tableau ont été mal suivies, on ne montre rien de cette lecture
DECALE=re.compile(r"(?!affections? du systeme nerveux \W?non classifiee)\W*(?:affections? du )?s[iy]s?[ty]\w*eme (?:nerveux|hemato|lymph|immun|cardio|digestif|respir|repro|de classe|peu|$)|\W*affections du systeme\b|(?:sans objet|non applicable|non rapporte)\W*$|\W*(?:tres |peu )?(?:frequent|rare)e?s?\s*(?::|\)|/|$|\(\s*[≥≤<>/])|\W*frequence (?:indet|incon)|\((?:adultes?|enfants?)(?: et enfants?)?\)$|\W*[<>≥≤˃] ?\d")
VIDE=re.compile(r"\W*(?:sans objet|non applicable|[<>≥≤˃] ?\d[\dx× .,/a-z³⁹]*)\W*$") # case sans effet, ou seuil écrit seul sur sa ligne (« > 5 × LSN »)
PHRASE=re.compile(r"\W*(?:descriptions? d|la plupart des|certains (?:patients|cas)|(?:la|le|les|ces|cette|il|elle|l')\b.*\b(?:avaient|regressent|dependent|apparait|semblent?|est|sont|ont|peuvent|peut)\b)")
NEGATION=re.compile(r"\bn\W?(?:a|ont) pas ete\b|\bimpose(?:nt)? (?:un|une|l|le|la)\b") # « le temps de prothrombine n'a pas été modifié » : ce n'est pas un effet
TITRE=re.compile(r"\W*autres? (?:troubles|effets(?: (?:indesirables|secondaires))?)\W*$|\W*(?:la )?perfusion\W*(?:incluant\W*)?$") # un titre, ou la fin de « réaction liée à la perfusion »
SUITE=re.compile(r"[\s,(:]*\b(?:incluant|tel(?:le)?s? que)\W*$",re.I) # l'énumération qui suivait est déjà dans la liste
FIN=re.compile(r'\s*\((?:[^()]|\([^()]*\))*\)$')
def sans_nom(f):
    """« Vision trouble (dorzolamide/timolol) » : le nom du médicament lui-même, répété derrière chaque effet, s'en va ; « (adultes) » ou « (maléate de timolol) », une seule des deux substances, restent"""
    marque=X.norm(f.get('n') or '?').split()[0];subst=[X.norm(x).split()[0] for x in f.get('s','').split(',') if x.strip()]
    for t,n in Counter(m[0] for e in f['effets'] if (m:=FIN.search(e[3]))).items():
        if n<10 or not (marque in X.norm(t) or len(subst)>1 and all(x in X.norm(t) for x in subst)): continue
        for e in f['effets']:
            if e[3].endswith(t): e[2],e[3]=(re.sub('^Rarement (.)',lambda m:m[1].upper(),FIN.sub('',x) if X.norm(x).endswith(X.norm(t)) else x) for x in e[2:4])
def nettoyer(f):
    """les phrases prises pour des effets rejoignent les phrases à part ; rend la raison de ne pas croire cette lecture, ou rien"""
    legende=[e for e in f['effets'] if e[1]==5 and re.fullmatch(r'(?:tres |peu )?(?:frequent|rare)s? ?\( ?[≥≤<>][^a-z]*(?:a|et)?[^a-z]*\)',X.norm(e[3]))]
    if len(legende)>=3: f['effets']=[e for e in f['effets'] if e not in legende] # la légende des fréquences, écrite en dernière ligne du tableau
    f['effets']=[e for e in f['effets'] if not VIDE.match(X.norm(e[3]))]
    for e in f['effets']: e[2],e[3]=(re.sub(r'^Des (.)',lambda m:m[1].upper(),re.sub(r'(?: ont)?(?: également)? été décrits\W*$','',t)) for t in e[2:4]) # « Des troubles… », « Colite et perforation intestinale ont également été décrits »
    sans_nom(f)
    if any(DECALE.match(X.norm(e[3])) for e in f['effets']): return 'tableau mal suivi : '+next(e[3] for e in f['effets'] if DECALE.match(X.norm(e[3])))[:60]
    p=[e for e in f['effets'] if PHRASE.match(X.norm(e[3])) or NEGATION.search(re.sub(r"\([^()]*\)",'',X.norm(e[3])))]
    f['effets']=[e for e in f['effets'] if e not in p];f['cote']+=[[e[0],e[3]] for e in p if not re.match('descriptions? d',X.norm(e[3]))]
    l=[]
    for e in f['effets']:
        if TITRE.match(X.norm(e[3])): continue
        court=[*e[:2],*(SUITE.sub('',x) for x in e[2:4]),*e[4:]]
        if court==e or not any(x[:2]+x[3:4]==court[:2]+court[3:4] for x in f['effets']+l): l.append(court)
    f['effets']=l
VAGUE=re.compile(r'associ|divers|autres|\bdérivé|médicaments?|\bet (?:diur|épargn|inhib|estro|thiaz|psycho|anti|autres)|sauf|préparation|sels')
def nommer(s,c):
    """le nom de la famille ATC s'il désigne bien la substance de la boîte, sinon ce que dit la composition officielle"""
    l=[];act=F.dose([list(x) for x in PREP[3][c]],PRODUITS[c][0])
    for a,_ in act:
        if a and a not in l: l.append(a)
    if s and not VAGUE.search(s) and not s.isupper() and (not l or F.meme(s,act)): return s
    homeo=any('homéopath' in x for x in l);l=[re.sub(r' (?:pour|en) préparations? homéopathiques?.*','',x) for x in l]
    l=[re.sub(r'\((?:feuille|racine|fruit|graine|écorce|fleur|extrait|partie|sommité|rhizome|bulbe|tige|baie|pépin|huile)[^()]*\)','',x).replace('  ',' ').strip() or x for x in l]
    if not l: return s and not s.isupper() and s or 'substance non précisée'
    l=list(dict.fromkeys(re.sub(r"^virus de la grippe.*|^antigènes? de surface d[ue] virus de la grippe.*|^hémagglutinine.*",'virus de la grippe',re.sub(r'^(\w[\w ]*?) \(([^()]*?(?: de| d’| d\'| du))\)$',lambda m:(m[2]+' '+m[1]).lower(),x),flags=re.I) for x in l)) # les souches changent chaque année ; « sodium (alginate de) »
    q=[re.sub(r"^((?:[A-ZÉ]{2,}[\s'’-]*)+)",lambda m:m[1].lower(),x) for x in l];q=[x[0].lower()+x[1:] for x in q]
    return ', '.join(q[:3])+(f' et {len(q)-3} autre'+'s'*(len(q)>4) if len(q)>3 else '')+(' (homéopathie)' if homeo else '')
LONG=8000
def mot_a_mot(c):
    """la rubrique 4.8 telle quelle, si elle est courte et sans tableau : on cite le document au lieu de deviner"""
    try: src=X.lire(c,L.docs)[1]
    except Exception: return []
    r=[]
    for g,x in src:
        if g!='l':
            if any(l.strip() for w in x for q in w for l in q['l']): return []
            continue
        n=X.norm(x)
        if X.STOP.search(n) and len(x)<90 or re.match(r'\W*(?:la )?declaration des effets indesirables suspectes',n): break
        x=' '.join(re.sub(r'^[\s·•§\-–o]+(?=\s)','',x).split())
        if x and not re.match(r'\W*(?:4\.8|effets indesirables\W*$)',n): r.append(x)
    return r if sum(map(len,r))<LONG else []
def debut(prep,produits,excipedia):
    """chaque processus reçoit une fois ce qui ne vient pas des documents"""
    global PREP,PRODUITS;PREP,PRODUITS,F.DANS_EXCIPEDIA=prep,produits,excipedia
def une(c):
    """(cis, fiche, état, raison d'une page sans effets)"""
    nom,atc,substance=PRODUITS[c];doc=c in L.docs or c in ema.index();note=L.note(c) if doc else None;bon=doc and assez(note) and c not in ERREUR_DOCUMENT;main=None;err=[]
    if doc: # l'empreinte de sa rubrique 4.8 dit s'il a été lu à la main ; cette lecture passe avant l'automatique
        try: h=E.effets(c)
        except Exception: h=''
        main=lecture(h) if h else None
    if main:
        dit=set();serre=''
        for g,x in X.lire(c,L.docs)[1]: t=mots.N(x if g=='l' else ' '.join(l for r in x for q in r for l in q['l']));dit|=set(re.findall('[a-z]{4,}',t));serre+=re.sub('[^a-z]','',t)+' '
        faux=[e for *_,e in main[0] if any(len(m)<8 or m not in serre for m in set(re.findall('[a-z]{4,}',mots.N(e)))-dit) and not (len(k:=re.sub('[^a-z]','',mots.N(e)))>9 and k in serre)] # un mot long peut être coupé par une espace dans le PDF : « surré nale » ; ou être collé au voisin : « somnolencemaux de tête »
        if faux: raise ValueError(f'{nom} : mots absents du document {faux}')
        F.COR[c]={'effets':main[0]}
    try: u=F.usages(c) if doc else []
    except Exception: u=[] # PDF illisible, ou produit introuvable dans le PDF
    z,pour,corps=usage(atc,u,PREP[1]);substance=nommer(substance,c)
    if substance.endswith('(homéopathie)') and pour.startswith('Usage à lire'): pour='Homéopathie'
    if bon or main:
        try: err,f=F.fiche({'cis':c,'atc':atc,'nom':nom,'substance':substance},*PREP,part=.6) # les phrases non rangées sont montrées en toutes lettres sur la page
        except (IndexError,ValueError,KeyError) as e: err,f=[f'erreur de lecture : {type(e).__name__} {e}'],{}
        if main or court(note): err=[e for e in err if e!='trop peu d’effets lus' and not re.match('[1-5] phrases? non rang',e)] # une ligne d'effets courte peut être complète
        err=[e for e in err if e!='excipients introuvables' and not e.startswith('autre substance')] # les effets restent lisibles ; la page dit que la composition manque
        if f: f.update(zones=[x for x in z.split(',') if x],pour=pour)
        f.pop('corps',None)
        if corps and f: f['corps']=corps
        if f and not f['ex'] and c in L.docs and re.match(r'(?:sans objet|aucun(?: excipient)?)\W*$',X.norm(extraire_61(X.page(c,L.docs))[1]).strip()): f['pur']=1 # poudre à injecter : rien d'autre que la substance
        if f and (x:=nettoyer(f)): err=err+[x]
        if main and f: f['cote']+=[list(x) for x in main[1]]
    k='main' if main and not err else 'lu' if bon and not err else 'lien'
    if k=='lien': f={'cis':c,'zones':[],'pour':pour,'vide':1,'usages':u,'actif':[],'ex':[],'note':[],'effets':[],'cote':[],'sans':0,**({} if doc else {'nu':1}),**({'src':ema.index()[c][1]} if c in ema.index() and c not in L.docs else {})}
    if k=='lien' and doc:
        if d:=mot_a_mot(c):
            f['dit']=d
            if rien(d): f['aucun']=1
        elif c in L.docs and (g:=[X.norm(x) if y=='l' else 'tableau' for y,x in _vu[1][1]] if _vu[0]==c else []) and re.search(r'4\.8',g[0]) and all(X.STOP.search(x) or re.search(r'4\.8|effets indesirables\W*$',x) for x in g[:2]) and len(g)<=5: f['aucun']=1 # la rubrique existe et ne cite rien
    f.pop('simples',None);return c,f,k,err or 'lecture automatique pas assez sûre',substance
RIEN=re.compile(r"sans objet|aucun(?: effet)? connu|aucun effet indesirable (?:n.est )?connu|(?:[^.:;]{3,90}, )?aucun effet indesirable(?: notable| associe[^.:;]+| lie[^.:;]+)? n.a ete (?:decrit|rapporte)(?: a ce jour| lors de l.utilisation de [^.:;]+)?|aux doses preconisees, il n.a pas ete rapporte d.effets indesirables a ce jour|aux doses recommandees[^.:;]+, on n.observe aucun effet secondaire indesirable|l.usage diagnostique du gaz medicinal n.engendre aucun effet indesirable connu|l.utilisation diagnostique du gaz medicinal n.est pas connue pour avoir des effets indesirables")
RENVOI=re.compile(r"voir rubrique \d\.\d|en cas (?:de survenue )?d.effets indesirables, [^.;:]*consulter un [^.;:]+")
def rien(d):
    """le document dit lui-même « aucun effet connu », et rien d'autre : ses mots restent affichés"""
    p=[x.strip() for l in d for x in re.split(r'(?<!\d)\.(?:\s+|$)|(?<=\d)\.(?:\s+(?=[^\d])|$)',mots.N(l).replace('’',"'")) if x.strip()]
    return bool(p) and bool(RIEN.fullmatch(p[0])) and all(RIEN.fullmatch(x) or RENVOI.fullmatch(x) for x in p)
def nombre(t):
    """« 1.000.000 » → un million, « 2,5 » → 2.5"""
    t=t.strip('.,');return float(re.sub(r'[.,](?=\d{3}\b)','',t) if len(re.findall('[.,]',t))>1 else t.replace(',','.') or 0)
def ranger(A,v,FI,NOM,lab,noms):
    """la liste des marques avec leurs boîtes, et les boîtes d'importateurs à ne pas montrer"""
    G=defaultdict(list)
    for c in sorted(A,key=lambda c:v[c]['denomination']):
        marque,dose,forme,public=decouper(v[c]['denomination']);G[A[c],marque,NOM[c]].append({'cis':c,'f':courte(forme),'public':public,'dose':re.sub(r'\b1000 mg','1 g',dose.replace('1 000','1000')),'forme':forme,'pour':FI[c]['pour'],**({'vide':1} if FI[c].get('vide') else {})})
    # « phloroglucinol hydraté » et « phloroglucinol dihydraté » : une seule page de marque, sauf si aucune substance n'est commune
    mots_s=lambda s:{w[:9] for w in re.findall('[a-z]{5,}',X.norm(s))}-{'hydrate','dihydrate','anhydre','sodium','potassium','chlorhydr','acide'}
    for (a,m,s),l in list(G.items()):
        for k in list(G):
            if k!=(a,m,s) and k[:2]==(a,m) and (a,m,s) in G and mots_s(k[2])&mots_s(s) and (len(G[k]),k[2])>(len(l),s): G[k]+=G.pop((a,m,s));break
    # comprimé et crème de même nom, même substance et même usage : une seule ligne dans la recherche
    vues={}
    for k,l in list(G.items()):
        q=(k[1],k[2],Counter(x['pour'] for x in l).most_common(1)[0][0])
        if q in vues: G[vues[q]]+=G.pop(k)
        else: vues[q]=k
    index=[];caches=[]
    ordre=['Comprimé','Gélule','Capsule','Comprimé à dissoudre','Comprimé à dissoudre ou à croquer','Comprimé à croquer','Comprimé à sucer','Comprimé à fondre','Film à fondre','Poudre à dissoudre','Granulés','Granulés à fondre','Liquide à boire','Gouttes à boire','Suppositoire','À inhaler','Stylo à injecter','Seringue à injecter','Injection','Perfusion','Gel à avaler','Pastille','Gomme à mâcher','Spray pour la bouche','Pour la bouche','Bain de bouche','Dentifrice','Tisane','Crème','Pommade','Gel','Liquide pour la peau','Patch','Collyre','Ovule']
    mg=lambda d:nombre(re.match(r'[\d,.]*',d)[0])*(1000 if re.match(r'[\d,.]+ g\b',d) else 1) if re.match(r'\d',d) else 0
    for (a,m,s),l in G.items():
        l.sort(key=lambda x:(next((i for i,o in enumerate(ordre) if x['f'].split(' (')[0]==o),99),mg(x['dose'])))
        pour=Counter(x['pour'] for x in l).most_common(1)[0][0]
        for x in l:
            x['nom']=x['f']+(f" ({x['public']})" if x['public'] and len({y['public'] for y in l if y['f']==x['f']})>1 else '')
        # même marque, même boîte, vendue par un importateur sans document à lui : la boîte d'origine suffit
        plein={(x['nom'],x['dose']) for x in l if 'vide' not in x};caches+=[x['cis'] for x in l if FI[x['cis']].get('nu') and (x['nom'],x['dose']) in plein];l=[x for x in l if x['cis'] not in caches]
        double=Counter((x['nom'],x['dose']) for x in l) # deux boîtes au même libellé : la forme exacte les distingue
        for x in l:
            if double[x['nom'],x['dose']]>1: x['nom']=x['forme'][:1].upper()+x['forme'][1:]
        double=Counter((x['nom'],x['dose']) for x in l);vus=Counter() # encore pareil : le laboratoire, puis un numéro
        for x in l:
            if double[x['nom'],x['dose']]>1:
                k=(x['nom'],x['dose']);b=labo(lab.get(x['cis'],''));memes=sum((y['nom'],y['dose'])==k and labo(lab.get(y['cis'],''))==b for y in l);vus[k]+=1
                x['suite']=f", {b}" if memes==1 and b else f', version {vus[k]}'
        for x in l: x['nom']+=x.pop('suite','')
        l=[{'cis':x['cis'],'f':x['nom'],'dose':x['dose'],**({'pour':x['pour']} if x['pour']!=pour else {}),**({'vide':1} if 'vide' in x else {})} for x in l]
        index.append({'n':m,'s':s,'atc':a,**({'g':1} if len(a)<7 or VAGUE.search(noms.get(a,'')) else {}),'pour':pour,'labo':labo(Counter(lab.get(x['cis'],'') for x in l).most_common(1)[0][0]),'p':l})
    return sorted(index,key=lambda x:x['n']),caches
if __name__=='__main__':
    sortie=next((Path(x) for x in sys.argv[2:] if '/' in x),S) # la pipeline écrit à part, pas dans le site
    atc={x for x in sys.argv[2:] if '/' not in x} # vide : tous les médicaments vendus
    v=T.vendus();code={l['code']:l['libelle_abr'] for l in T.lire('atc')};noms={l['libelle_abr']:l['libelle_court'].lower() for l in T.lire('atc')}
    # le nom de substance écrit pour les fiches du site (« amoxicilline, acide clavulanique ») passe avant celui, abrégé, de la base
    noms|={f['atc']:f['s'] for f in(json.load(open(x)) for x in sorted((X.S.parent/'site/med').glob('[0-9]*.json')))}
    A={l['cis']:code[l['code_atc']] for l in T.lire('specialite_atc') if l['cis'] in v and code.get(l['code_atc']) and (not atc or code[l['code_atc']] in atc)}
    lab={}
    for l in sorted(T.lire('specialite_titulaire'),key=lambda l:l['date_debut']):
        if l['cis'] in A: lab[l['cis']]=l['raison_sociale_longue'] or l['raison_sociale']
    prep=F.preparer(set(A));G0={c:(v[c]['denomination'],A[c],noms.get(A[c],'')) for c in A}
    # la moitié du processeur au plus : l'ordinateur reste utilisable
    with Pool(os.cpu_count() if os.environ.get('GITHUB_ACTIONS') else max(2,(os.cpu_count() or 4)//2),debut,(prep,G0,F.DANS_EXCIPEDIA)) as p: fiches=p.map(une,sorted(A),chunksize=8)
    N=sortie.with_name('marques-neuves');shutil.rmtree(N,ignore_errors=True);N.mkdir(parents=True);bilan=Counter();refus=[];FI={}
    NOM={}
    for c,f,k,err,sub in fiches:
        NOM[c]=sub
        json.dump(f,open(N/f'{c}.json','w'),ensure_ascii=False,separators=(',',':'));bilan[k]+=1;FI[c]=f
        if k=='lien': refus.append((v[c]['denomination'],err))
    index,caches=ranger(A,v,FI,NOM,lab,noms)
    for c in caches: (N/f'{c}.json').unlink()
    json.dump(index,open(N/'index.json','w'),ensure_ascii=False,separators=(',',':'))
    shutil.rmtree(sortie,ignore_errors=True);N.rename(sortie) # tout est prêt : on remplace d'un coup
    print(len(index),'marques,',len(A)-len(caches),'boîtes,',len(caches),'importations sans document',dict(bilan));json.dump(refus,open(X.S.parent/'donnees/marques-refus.json','w'),ensure_ascii=False,indent=0)
