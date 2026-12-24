# Une fiche par produit vendu d'une substance, rangées par marque : chaque marque garde les informations de son propre document.
# Usage : python extraction/marques.py <dossier Excipedia> [dossier de sortie, avec un /] [code ATC]...   (sans code : toutes les substances du site)   → site/marques/<cis>.json et site/marques/index.json
# Un document mal lu ne donne pas d'effets : la page dit pourquoi et mène au document. On n'affiche jamais les effets d'une autre marque.
import json,os,re,shutil,sys
from collections import defaultdict,Counter
from multiprocessing import Pool
from pathlib import Path
import extraire as X,lot as L,fiches as F,empreintes as E,telecharger as T,mots,ema
from excipedia.parsing import extraire_61 # après extraire.py, qui indique où est Excipedia
LU=json.load(open(X.S/'lectures.json'));S=X.S.parent/'site/marques'
# Un peu moins strict que lot.py, qui choisit le meilleur document parmi plusieurs : ici il n'y en a qu'un. Ce qui n'a pas de fréquence sûre reste affiché à part, en toutes lettres.
assez=lambda x:x[0] in L.MAIN or x[1]>=5 and x[2]>=3 and x[3]>=.85 and x[4]<=3
def lecture(h):
    for q in LU.values():
        if isinstance(q,dict) and h in q['textes']: b=LU[q['comme']] if 'comme' in q else {'effets':[]};return q['effets']+b['effets'],q.get('phrases',b.get('phrases',[]))
PUBLIC=re.compile(r' (?:ADULTES?|ENFANTS?|NOURRISSONS?|PEDIATRIQUE)\b.*')
def decouper(nom):
    """« DOLIPRANE ADULTES 1000 mg, suppositoire » → marque, dose, forme"""
    t,_,forme=nom.partition(', ');m=re.match(r'(.*?) (\d.*)$',t);marque,dose=m.groups() if m else (t,'')
    if not forme: # virgule oubliée : « 500 mg poudre pour solution buvable »
        x=re.match(r'([\d ,.]+(?:mg/ml|mg|g|ml|%))\s+(.+)$',dose,re.I)
        if x: dose,forme=x.groups()
    x=re.match(r'(\d.*?), (.+)$',forme) if not dose else None # « GIBITER EASYHALER, 160 microgrammes/…, poudre »
    if x: dose,forme=x.groups()
    p=PUBLIC.search(marque);return ' '.join(PUBLIC.sub('',marque).split()),dose.replace('POUR CENT','%'),forme,'enfants' if p and 'PED' in p[0] else p[0].strip().lower() if p else ''
COURTES=[(r'inhal','À inhaler'),(r'suppositoire','Suppositoire'),(r'film','Film à fondre'),(r'dispersible (?:ou|/) a croquer','Comprimé à dissoudre ou à croquer'),(r'orodispersible',lambda f:'Granulés à fondre' if 'granul' in f else 'Comprimé à fondre'),(r'lyophilisat','Comprimé à fondre'),(r'a croquer','Comprimé à croquer'),(r'a sucer','Comprimé à sucer'),(r'comprimes? (?:effervescent|dispersible)','Comprimé à dissoudre'),(r'comprime','Comprimé'),(r'gelule','Gélule'),(r'capsule','Capsule'),(r'stylo','Stylo à injecter'),(r'seringue','Seringue à injecter'),(r'injectable|preparation injectable|cartouche','Injection'),(r'perfusion','Perfusion'),(r'goutte','Gouttes à boire'),(r'granules','Granulés'),(r'poudre','Poudre à dissoudre'),(r'(?:suspension|solution|sirop)','Liquide à boire')]
def courte(f):
    n=X.norm(f)
    for r,c in COURTES:
        if re.search(r,n): return c(n) if callable(c) else c
    return f[:1].upper()+f[1:]
def labo(t):
    """« OPELLA HEALTHCARE FRANCE SAS » → « Opella Healthcare France » : sans la forme juridique, les sigles courts restent en capitales"""
    t=re.sub(r"\s*\(.*?\)",'',' '.join(t.split()));t=re.sub(r",? ?\b(?:S\.?A\.?S\.?U?|S\.?A\.?|SARL|AG|GMBH|LTD|LIMITED|dd)\b\.?,?",'',t,flags=re.I).strip(' ,-')
    t=re.sub(r'^laboratoires? ','',t,flags=re.I) # la page écrit déjà « laboratoire »
    return ' '.join({'SANTE':'Santé','GENERIQUES':'Génériques','TEVA':'Teva','KABI':'Kabi','EG LABO':'EG Labo'}.get(w,w.capitalize() if w.isupper() and len(w)>4 else w) for w in t.split())
# Même substance, autre usage : cela se lit dans les indications de la boîte, pas dans le code ATC. zones, en deux mots, corps concerné. À relire par un pharmacien.
AUTRES=[('G04BE',r'arterielle pulmonaire',r'erectile',('poumons,vaisseaux','Tension dans les artères des poumons','')),
 ('A10BJ',r'(?:gestion|controle|perte) (?:du|de) poids|obesite',r'traitement (?:du|de) diabete|diabete de type 2 insuffisamment',('metabolisme','Surpoids, obésité','')),
 ('M05BA07',r'\bpaget',r'osteopor',('muscles','Maladie osseuse de Paget','')),
 ('M05B',r'complications osseuses|metasta',r'osteopor',('muscles','Os fragilisés par un cancer',''))]
def usage(a,u,t):
    n=X.norm(' '.join(u))
    for k,oui,non,q in AUTRES:
        if a.startswith(k) and re.search(oui,n) and not re.search(non,n): return q
    return F.usage_atc(a,t)
PRODUITS=PREP=None
def debut(prep,produits,excipedia):
    """chaque processus reçoit une fois ce qui ne vient pas des documents"""
    global PREP,PRODUITS;PREP,PRODUITS,F.DANS_EXCIPEDIA=prep,produits,excipedia
def une(c):
    """(cis, fiche, état, raison d'une page sans effets)"""
    nom,atc,substance=PRODUITS[c];doc=c in L.docs or c in ema.index();bon=doc and assez(L.note(c));main=None;err=[]
    if doc and not bon: # mal lu : l'empreinte de sa rubrique 4.8 dit s'il a été lu à la main
        try: h=re.search(r'effets (\w+)',E.rubriques(c))
        except Exception: h=None
        main=lecture(h[1]) if h else None
    if main:
        dit=set()
        for g,x in X.lire(c,L.docs)[1]: dit|=set(re.findall('[a-z]{4,}',mots.N(x if g=='l' else ' '.join(l for r in x for q in r for l in q['l']))))
        faux=[e for *_,e in main[0] if set(re.findall('[a-z]{4,}',mots.N(e)))-dit]
        if faux: raise ValueError(f'{nom} : mots absents du document {faux}')
        F.COR[c]={'effets':main[0]}
    try: u=F.usages(c) if doc else []
    except Exception: u=[] # PDF illisible, ou produit introuvable dans le PDF
    z,pour,corps=usage(atc,u,PREP[1])
    if bon or main:
        try: err,f=F.fiche({'cis':c,'atc':atc,'nom':nom,'substance':substance},*PREP,part=.6) # les phrases non rangées sont montrées en toutes lettres sur la page
        except (IndexError,ValueError,KeyError) as e: err,f=[f'erreur de lecture : {type(e).__name__} {e}'],{}
        err=[e for e in err if e!='excipients introuvables'] # les effets restent lisibles ; la page dit que la composition manque
        if f: f.update(zones=[x for x in z.split(',') if x],pour=pour)
        f.pop('corps',None)
        if corps and f: f['corps']=corps
        if f and not f['ex'] and c in L.docs and re.match(r'(?:sans objet|aucun(?: excipient)?)\W*$',X.norm(extraire_61(X.page(c,L.docs))[1]).strip()): f['pur']=1 # poudre à injecter : rien d'autre que la substance
        if main and f: f['cote']+=[list(x) for x in main[1]]
    k='main' if main and not err else 'lu' if bon and not err else 'lien'
    if k=='lien': f={'cis':c,'zones':[],'pour':pour,'vide':1,'usages':u,'actif':[],'ex':[],'note':[],'effets':[],'cote':[],'sans':0,**({} if doc else {'nu':1}),**({'src':ema.index()[c][1]} if c in ema.index() and c not in L.docs else {})}
    f.pop('simples',None);return c,f,k,err or 'lecture automatique pas assez sûre'
if __name__=='__main__':
    sortie=next((Path(x) for x in sys.argv[2:] if '/' in x),S) # la pipeline écrit à part, pas dans le site
    atc={x for x in sys.argv[2:] if '/' not in x} or {json.load(open(f))['atc'] for f in (X.S.parent/'site/med').glob('[0-9]*.json')}|{'A02BC01','J01CA04','C10AA05','A10BA02','C03CA01','C08CA01','R03AC02','C07AB07'} # les substances déjà sur le site
    v=T.vendus();code={l['code']:l['libelle_abr'] for l in T.lire('atc')};noms={l['libelle_abr']:l['libelle_court'].lower() for l in T.lire('atc')}
    # le nom de substance écrit pour les fiches du site (« amoxicilline, acide clavulanique ») passe avant celui, abrégé, de la base
    noms|={f['atc']:f['s'] for f in(json.load(open(x)) for x in sorted((X.S.parent/'site/med').glob('[0-9]*.json')))}
    A={l['cis']:code[l['code_atc']] for l in T.lire('specialite_atc') if l['cis'] in v and code.get(l['code_atc']) in atc}
    lab={}
    for l in sorted(T.lire('specialite_titulaire'),key=lambda l:l['date_debut']):
        if l['cis'] in A: lab[l['cis']]=l['raison_sociale_longue'] or l['raison_sociale']
    prep=F.preparer({c for c in A if c in L.docs or c in ema.index()});G0={c:(v[c]['denomination'],A[c],noms[A[c]]) for c in A}
    # la moitié du processeur au plus : l'ordinateur reste utilisable
    with Pool(os.cpu_count() if os.environ.get('GITHUB_ACTIONS') else max(2,(os.cpu_count() or 4)//2),debut,(prep,G0,F.DANS_EXCIPEDIA)) as p: fiches=p.map(une,sorted(A),chunksize=8)
    N=sortie.with_name('marques-neuves');shutil.rmtree(N,ignore_errors=True);N.mkdir(parents=True);bilan=Counter();refus=[];FI={}
    for c,f,k,err in fiches:
        json.dump(f,open(N/f'{c}.json','w'),ensure_ascii=False,separators=(',',':'));bilan[k]+=1;FI[c]=f
        if k=='lien': refus.append((v[c]['denomination'],err))
    G=defaultdict(list)
    for c in sorted(A,key=lambda c:v[c]['denomination']):
        marque,dose,forme,public=decouper(v[c]['denomination']);G[A[c],marque].append({'cis':c,'f':courte(forme),'public':public,'dose':re.sub(r'\b1000 mg','1 g',dose.replace('1 000','1000')),'forme':forme,'pour':FI[c]['pour'],**({'vide':1} if FI[c].get('vide') else {})})
    index=[];caches=[]
    ordre=['Comprimé','Gélule','Capsule','Comprimé à dissoudre','Comprimé à dissoudre ou à croquer','Comprimé à croquer','Comprimé à sucer','Comprimé à fondre','Film à fondre','Poudre à dissoudre','Granulés','Granulés à fondre','Liquide à boire','Gouttes à boire','Suppositoire','À inhaler','Stylo à injecter','Seringue à injecter','Injection','Perfusion']
    mg=lambda d:float(re.match(r'[\d,.]*',d)[0].replace(',','.') or 0)*(1000 if re.match(r'[\d,.]+ g\b',d) else 1) if re.match(r'\d',d) else 0
    for (a,m),l in G.items():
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
        index.append({'n':m,'s':noms[a],'atc':a,'pour':pour,'labo':labo(Counter(lab.get(x['cis'],'') for x in l).most_common(1)[0][0]),'p':l})
    for c in caches: (N/f'{c}.json').unlink()
    index.sort(key=lambda x:x['n']);json.dump(index,open(N/'index.json','w'),ensure_ascii=False,separators=(',',':'))
    shutil.rmtree(sortie,ignore_errors=True);N.rename(sortie) # tout est prêt : on remplace d'un coup
    print(len(index),'marques,',len(A)-len(caches),'boîtes,',len(caches),'importations sans document',dict(bilan));json.dump(refus,open(X.S.parent/'donnees/marques-refus.json','w'),ensure_ascii=False,indent=0)
