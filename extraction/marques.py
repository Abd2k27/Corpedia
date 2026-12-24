# Une fiche par produit vendu d'une substance, rangées par marque : chaque marque garde les informations de son propre document.
# Usage : python extraction/marques.py <dossier Excipedia> <code ATC>...   → site/marques/<cis>.json et site/marques/index.json
# Un document mal lu ne donne pas d'effets : la page dit pourquoi et mène au document. On n'affiche jamais les effets d'une autre marque.
import json,re,shutil,sys
from collections import defaultdict,Counter
from multiprocessing import Pool
import extraire as X,lot as L,fiches as F,empreintes as E,telecharger as T,mots,ema
LU=json.load(open(X.S/'lectures.json'));S=X.S.parent/'site/marques'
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
    p=PUBLIC.search(marque);return ' '.join(PUBLIC.sub('',marque).split()),dose.replace('POUR CENT','%'),forme,'enfants' if p and 'PED' in p[0] else p[0].strip().lower() if p else ''
COURTES=[(r'suppositoire','Suppositoire'),(r'orodispersible',lambda f:'Granulés à fondre' if 'granul' in f else 'Comprimé à fondre'),(r'lyophilisat','Comprimé à fondre'),(r'comprime (?:effervescent|dispersible)','Comprimé à dissoudre'),(r'comprime','Comprimé'),(r'gelule','Gélule'),(r'perfusion','Perfusion'),(r'granules','Granulés'),(r'poudre','Poudre à dissoudre'),(r'(?:suspension|solution|sirop)','Liquide à boire')]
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
def lu(c):
    try: h=re.search(r'effets (\w+)',E.rubriques(c))
    except Exception: h=None
    return c,bool(L.bon(L.note(c))) if c in L.docs or c in ema.index() else None,h and h[1]
if __name__=='__main__':
    atc=set(sys.argv[2:]);v=T.vendus();code={l['code']:l['libelle_abr'] for l in T.lire('atc')};noms={l['libelle_abr']:l['libelle_court'].lower() for l in T.lire('atc')}
    A={l['cis']:code[l['code_atc']] for l in T.lire('specialite_atc') if l['cis'] in v and code.get(l['code_atc']) in atc}
    lab={}
    for l in sorted(T.lire('specialite_titulaire'),key=lambda l:l['date_debut']):
        if l['cis'] in A: lab[l['cis']]=l['raison_sociale_longue'] or l['raison_sociale']
    with Pool() as p: etat={c:(b,h) for c,b,h in p.map(lu,sorted(A),chunksize=4)}
    prep=F.preparer(set(A));shutil.rmtree(S,ignore_errors=True);S.mkdir(parents=True);G=defaultdict(list);bilan=Counter();refus=[]
    for c in sorted(A,key=lambda c:v[c]['denomination']):
        nom=v[c]['denomination'];marque,dose,forme,public=decouper(nom);bon,h=etat[c];main=None if bon else lecture(h);err=[]
        if main:
            doc=set(re.findall('[a-z]{4,}',mots.N(' '.join(x for g,x in X.lire(c,L.docs)[1] if g=='l'))));faux=[e for *_,e in main[0] if set(re.findall('[a-z]{4,}',mots.N(e)))-doc]
            if faux: raise SystemExit(f'{nom} : mots absents du document {faux}')
            F.COR[c]={'effets':main[0]}
        if bon or main:
            err,f=F.fiche({'cis':c,'atc':A[c],'nom':nom,'substance':noms[A[c]]},*prep)
            if main: f['cote']+=[list(x) for x in main[1]]
        k='main' if main and not err else 'lu' if bon and not err else 'lien';bilan[k]+=1
        if k=='lien':
            refus.append((nom,err or 'lecture automatique pas assez sûre'));U=F.usage_atc(A[c],prep[1])
            f={'cis':c,'zones':[],'pour':U[1],'vide':1,'usages':F.usages(c) if c in L.docs or c in ema.index() else [],'actif':[],'ex':[],'note':[],'effets':[],'cote':[],'sans':0,**({'src':ema.index()[c][1]} if c in ema.index() and c not in L.docs else {})}
        f.pop('simples',None);json.dump(f,open(S/f'{c}.json','w'),ensure_ascii=False,separators=(',',':'))
        G[A[c],marque].append({'cis':c,'f':courte(forme)+(f' ({public})' if public and len({decouper(v[x]["denomination"])[3] for x in A if decouper(v[x]["denomination"])[0]==marque and courte(decouper(v[x]["denomination"])[2])==courte(forme)})>1 else ''),'dose':re.sub(r'\b1000 mg','1 g',dose.replace('1 000','1000')),'forme':forme,**({'vide':1} if k=='lien' else {})})
    index=[]
    ordre=['Comprimé','Gélule','Comprimé à dissoudre','Comprimé à fondre','Poudre à dissoudre','Granulés','Granulés à fondre','Liquide à boire','Suppositoire','Perfusion']
    mg=lambda d:float(re.match(r'[\d,.]*',d)[0].replace(',','.') or 0)*(1000 if re.match(r'[\d,.]+ g\b',d) else 1) if re.match(r'\d',d) else 0
    for (a,m),l in G.items():
        l.sort(key=lambda x:(next((i for i,o in enumerate(ordre) if x['f'].split(' (')[0]==o),99),mg(x['dose'])))
        index.append({'n':m,'s':noms[a],'atc':a,'pour':F.usage_atc(a,prep[1])[1],'labo':labo(Counter(lab.get(x['cis'],'') for x in l).most_common(1)[0][0]),'p':l})
    index.sort(key=lambda x:x['n']);json.dump(index,open(S/'index.json','w'),ensure_ascii=False,separators=(',',':'))
    print(len(index),'marques,',len(A),'produits',dict(bilan));[print('  sans effets affichés :',*r) for r in refus]
