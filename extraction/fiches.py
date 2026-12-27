# Fabrique une fiche par médicament de lot.json : site/med/<cis>.json, et la liste site/med/index.json.
# Usage : python extraction/fiches.py <dossier Excipedia> [dossier de sortie] : avec un dossier, lit son lot.json et écrit dans son med/
# Une fiche qui ne passe pas les contrôles n'est pas écrite : on essaie le document suivant de la même substance.
import json,re,shutil,sys,duckdb
from pathlib import Path
from html import unescape
from collections import Counter,defaultdict
import ema,lot as L,extraire as X,mots,pdf
from excipedia.parsing import html_en_lignes,extraire_61,decouper_61
F=['tres frequent','frequent','peu frequent','rare','tres rare','indeterminee']
FORMULE=re.compile(r"^(?:ce medicament est indique|.{0,60}indique[es]* (?:dans|chez|pour|en)\b.{0,40}|indications?)\s*:?$")
def page(c): return X.page(c,L.docs)
def section(p,a,b):
    i=p.find(f'name="{a}"');j=p.find(f'name="{b}"',i)
    if i<0 or j<0: return []
    i=p.find('</p>',i)+4;j=p.rfind('<p',i,j)
    return [X.c1(l).strip() for l in html_en_lignes(p[i:j]) if re.search('[a-zA-Z]{3}',l)]
def usages(c):
    r=[]
    for l in section(page(c),'RcpIndicTherap','RcpPosoAdmin') if c in L.docs else [y for g,x,*_ in ema.blocs(c,'4.1') for y in (re.split(r'\s*\(cid:\d+\)\s*',x) if g=='l' else re.split(r'\s+(?=[•·▪\uf0b7])|(?<=[a-zé)]\.)\s+(?=[A-ZÉ])',re.sub(r'\(cid:\d+\)','•',' '.join(l for r in x for q in r for l in q['l']))))]: # un paragraphe du PDF pris pour un tableau
        l=re.sub(r'\s*(?:&lt;|<)\s*(?=\d)',' moins de ',l)
        if re.search(r'(?:&lt;|<)|^Sans objet',l) or re.match(r'(?:elles? (?:procede|tien)|il convient de tenir compte|une attention particuliere)',X.norm(l)): continue
        l=re.sub(r'^\s*[·•oº\-–−*\uf0b7]\s+','',l)
        if re.search('[A-Za-zÀ-ÿ]{4}',l) and len(re.findall(r'\d',l))<.3*len(l): r.append(l[0].upper()+l[1:]) # un tableau d'âges et de poids n'est pas une indication
    return depuis_4_1(r)
def depuis_4_1(r):
    """un PDF qui range le début du document sous 4.1 : ce qui précède le titre « 4.1 Indications thérapeutiques » s'en va"""
    for i in range(len(r)-1,-1,-1):
        if m:=re.search(r'4\.1\s+Indications?\s+th[ée]rapeutique ?s?\s*',r[i]): r=[r[i][m.end():]]*(m.end()<len(r[i]))+r[i+1:];break
    return r
def meme(substance,act):
    """la substance annoncée par le code ATC est bien celle, et la seule, de la composition officielle"""
    t=[mots.N(a) for a,_ in act];r=[mots.N(w)[:6] for w in re.findall(r"[\w-]{6,}",substance)]
    return all(any(w in x for x in t) for w in r) and len(set(t))==len(re.split(', | et ',substance))
def roles(a,f):
    """les couples (substance, fraction active) d'une même ligne de la composition"""
    if len(f)>1 and not any(x[1] for x in a) and all(x[1] for x in f): return [(None,x) for x in f] # ENTRESTO : un seul complexe, deux substances dosées
    if len(a)>1 and len(f)==1: return [(None,f[0])] # l'acide gadotérique, décrit par ses deux constituants
    return [(a[0] if a else None,f[0] if f else None)] if a or f else [] # la dose du nom (75 mg) est celle de la substance ou celle de sa fraction active : voir dose()
def dose(l,nom):
    """entre substance et fraction active, celle dont la dose est écrite dans le nom ; sinon la substance, si elle a une dose"""
    val=lambda x:re.sub(r',0+$|(?<=,\d)0+$','',re.sub(r'\s','',re.match(r'[\d\s,]*',x[1])[0])) if x else '';noms={re.sub(r',0+$|(?<=,\d)0+$','',re.sub(r'\s','',q)) for q in re.findall(r'\d[\d\s]*(?:,\d+)?',nom)}
    r=[];l=[[x and [re.sub(r'\s*\(\(.*\)\)','',x[0]),x[1]] for x in y] for y in l]
    for a,f in l:
        x=next((x for x in(a,f) if x and val(x) and val(x) in noms),None) or (a if a and a[1] else f or a);r.append([x[0],re.sub(r'(\d),0+(?= )',r'\1',x[1])])
    return r
COR=json.load(open(X.S/'corrections.json'))
def tronque(t):
    import pdf
    m=re.search(r'([a-zà-ÿœ]{4,})$',t.strip());l=pdf.lexique()
    return bool(m) and m[1] not in l and any(m[1]+x in l for x in('e','é','s','es','ée','ie','ue','que','me','ne'))
def corriger(c,k):
    """corrections faites à la main, document sous les yeux"""
    q=COR.get(c)
    if not q: return k.e
    if 'effets' in q: # document en phrases, lu à la main : le reste du texte ne contient que des explications
        k.cote=[(None,x) for _,x in k.cote];return [{'organe':o,'frequence':f,'effet':x,'sur':1} for o,f,x in q['effets']] # déjà vérifiés mot à mot : les filtres de la lecture automatique (« côte » pris pour un mot coupé) ne s'appliquent pas
    r={mots.N(a):b for a,b in q.get('remplace',{}).items()};l=[]
    for e in k.e: l+=[{**e,'effet':x} for x in r.get(mots.N(e['effet']),[e['effet']])] # le même terme peut revenir, d'un tableau à l'autre
    if r:=[x for x in r if x not in {mots.N(e['effet']) for e in k.e}]: print('correction sans objet :',c,r)
    # « deplace » : effets rangés sous le titre voisin par la lecture automatique → {bonne zone : [effets]}
    d={mots.N(x):o for o,v in q.get('deplace',{}).items() for x in v}
    for e in l: e['organe']=d.pop(mots.N(e['effet']),e['organe'])
    if d: print('déplacement sans objet :',c,list(d))
    k.cote=[x for x in k.cote if not any(x[1].startswith(d) for d in q.get('retire_cote',[]))]
    return l+[{'organe':o,'frequence':f,'effet':x,'sur':1} for o,f,x in q.get('ajoute',[])]
def usage_atc(a,t):
    if a+'$' in t: return t[a+'$'] # « N06BX$ » : ce code exactement, pas ses sous-familles
    k=max((k for k in t if a.startswith(k)),key=len);return t[k]
PENDANT=re.compile(r"(?:idées|syndrome|.*\s(?:de|du|des|la|le|les|à|et|ou|par|au|aux)|.*\s[dl][’'])$",re.I) # la suite est à la ligne d'après
def raccorder(f,brut,D=None):
    """« Syndrome de » puis « Stevens-Johnson » : un seul effet, si le document l'écrit ainsi d'un trait, dans la même case (¦ sépare les cases) ou d'une rangée à la suivante (§), en minuscule. Sinon le morceau est compté parmi les phrases non rangées."""
    motif=lambda t:r'[^\w¦§]*'.join(map(re.escape,re.findall(r'[^\W_]',t)));l=[];reste=list(f['effets'])
    while reste:
        e=reste.pop(0)
        while PENDANT.match(e[3].strip()):
            if re.search(r'\s(?:et|ou)\s*$',e[3]): e=[*e[:2],*(re.sub(r'\s+(?:et|ou)\s*$','',x) for x in e[2:4]),*e[4:]];continue
            b=reste[0] if reste else None
            m=b and b[:2]==e[:2] and b[4:]==e[4:] and re.search('('+motif(e[3])+r')([^\w¦§]*|[^\w§]*§[^\w]*)('+motif(b[3])+r')(?!\w)',brut,re.I)
            # une majuscule ouvre un autre effet, sauf un nom propre ou un sigle ; « à type de : – urticaire » est un titre et sa liste
            if not m or ':' in m[2] or '§' in m[2] and not m[3][0].islower() or 'src' in f and m[3][0].isupper() and re.match(r'\w+',m[3])[0].lower() in pdf.lexique(): e=None;break
            t=e[3].strip()+(m[2].strip(' ¦§')+' ' if '/' not in m[2] else '/').replace('- ',' ')+(m[3][0]+b[3][1:]);t=re.sub(r"(?<=[ ’'][dl][’']) ",'',' '.join(t.split()));reste.pop(0);e=[*e[:2],D and D.simple(t) or t,t,*e[4:]]
        if e: l.append(e)
        else: f['sans']=f.get('sans',0)+1
    f['effets']=l
# morceau de phrase resté seul (« Dose-dépendante », « En général réversibles… ») : une précision sur l'effet d'avant, pas un effet
RESTE=re.compile(r"^\W*(?:dose-dependante?s?$|informations? concernant|quel que soit le protocole|aucun|son risque d'apparition|parmi les\b|ont souvent ete retrouves|conseiller au|par extrapolation|(?:plus rarement )?(?:mixtes?|cholestatiques) ou|en general\b(?!.*:)|a (?:faibles doses|doses (?:plus elevees|superieures a [^:]*))$|habituellement (?:reversibles?|associee)|survenant|du[se]? a l'accumulation|avec risque (?:suicidaire|de compression)|lors des? (?:biopsies|traitements?|tests)|elle permet|tres frequent dans|plus frequents? (?:chez|durant|pendant)|de frequence|tres frequence$|tres frequent n\b|rarement severes?$|notamment chez|confondus/|tableau \d|evenements indesirables issus|potentiellement imputable|pouvoir vesicant)|\binclut\b|^aux doses suprath")
def sans_renvoi(t):
    """« Constipationf » : la lettre du renvoi, collée au nom. On l'ôte si le nom n'est connu que sans elle (vocabulaire.json)"""
    if not re.search(r'[a-zéè)][a-k]$',t) or re.search(r'[ae]nte$',t): return t
    v=X.vocabulaire();return t[:-1] if X.un(t) not in v and X.un(t[:-1]) in v else t
def fiche(m,D,U,ex,act,notoires,part=.35):
    act={m['cis']:dose(act[m['cis']],m['nom'])};c=m['cis'];k,src=X.lire(c,L.docs);err=[]
    vus={};nus={};eff=[];restes=0;sans=sum(o is None for o,_ in k.cote);simples=0
    if c in L.docs: p=X.c1(page(c));a=p.find('name="RcpEffetsIndesirables"');brut=unescape(re.sub(r'<[^>]+>','',p[a:p.find('name="RcpSurdosage"',a)]))
    else: brut=' '.join(x if g=='l' else ' '.join(l for r in x for q in r for l in q['l']) for g,x in src)
    brut=re.sub(r'[^a-z0-9]','',mots.N(brut));k.e=corriger(c,k)
    cote=[[o,mots.propre(x)] for o,x in k.cote if o];lus=[];repris=[]
    for e in k.e:
        if e.get('sur'): lus.append(e);continue
        l=mots.decoller(e['effet'],brut,lambda x:D.simple(mots.propre(x)))
        if l is None: cote.append([e['organe'],mots.propre(e['effet'])]);continue
        if len(l)>1: print('décollé',m['nom'][:22],l)
        if c not in L.docs and tronque(e['effet']): cote.append([e['organe'],mots.propre(e['effet'])+'…']);continue # mot coupé par un changement de page
        if len(l)>1 and any(X.freq(x) for x in l): cote.append([e['organe'],mots.propre(e['effet'])]);continue # deux fréquences collées : pas sûr
        lus+=[{**e,'effet':x} for x in l]
    for e in lus:
        t=mots.propre(e['effet'])
        if not t: continue
        if not e.get('sur') and RESTE.search(X.norm(t)): cote.append([e['organe'],t]);restes+=1;continue
        t=re.sub(r"(?<=[a-zéè)]{4}) [a-c]$",'',t) # lettre d'un renvoi : « Thrombocytopénie a »
        t=sans_renvoi(t)
        t=re.sub(r"^Pour l['’]administration IM\s*:\s*(.+)$",r'\1 (injection dans un muscle)',t)
        if mots.rejeter(t) and not e.get('sur'):
            if t: cote.append([e['organe'],t])
            continue
        if e['frequence'] is None: cote.append([e['organe'],t]);continue
        # « Arythmie (G3/4 : 2,0 %) » dans un tableau, « (G3/4 : 0,2 %) » dans un autre : un seul effet, sans ce pourcentage
        nu=re.sub(r'\s*\([^()]*(?:G\s?\d|grade|sévère)[^()]*(?:%|non déterminé)[^()]*\)','',t,flags=re.I).strip()
        if nu!=t and len(nu)>3:
            y=nus.setdefault((e['organe'],mots.N(nu)),None)
            if y is not None:
                q=F.index(e['frequence']);y[3]=nu[0].upper()+nu[1:];y[2]=D.simple(nu) or y[3]
                if q!=y[1] or len(y)>4: l=sorted({q,y[1],*(y[4] if len(y)>4 else [])});y[1]=l[0];y[4:]=[l] if len(l)>1 else []
                continue
        cle=(e['organe'],mots.N(t))
        if cle in vus: # deux tableaux (adultes, enfants, autre usage) : la fréquence la plus haute, en le disant
            x=vus[cle];q=F.index(e['frequence'])
            if q!=x[1]: l=sorted({q,x[1],*(x[4] if len(x)>4 else [])});x[1]=l[0];x[4:]=[l]
            continue
        if e.get('cas') and any(x[0]==e['organe'] and X.un(x[3])==X.un(t) for x in eff): continue # déjà là, au singulier ou au pluriel
        s=D.simple(t);simples+=bool(s);T=t[0].upper()+t[1:]
        (repris if e.get('cas') else []).append((e['organe'],T));eff.append([e['organe'],F.index(e['frequence']),s or T,T]+([[F.index(q) for q in e['selon']]] if e.get('selon') else []));vus[cle]=nus[e['organe'],mots.N(nu)]=eff[-1]
    eff.sort(key=lambda x:x[1]);u=usages(c)
    liste=[e for e in eff if (e[0],e[3]) not in repris] # les effets repris dans les phrases ne rendent pas la liste plus sûre
    if len(liste)<5 or len({e[0] for e in liste})<3: err.append('trop peu d’effets lus')
    cote=[x for x in cote if not any(mots.N(x[1]).startswith(mots.N(d)) for d in COR.get(c,{}).get('retire_cote',[]))]
    # une consigne (« Leur survenue impose l'arrêt… ») une note de tableau (« Le terme X inclut… ») ou l'explication d'un effet déjà rangé n'est pas un effet perdu
    perdues=[x for x in cote if not X.CONSIGNE.search(X.norm(x[1])) and not X.NOTE.search(X.norm(x[1])) and not RESTE.search(X.norm(x[1])) and not any(x[0]==e[0] and mots.N(x[1]).startswith(mots.N(e[3])+' (') for e in eff)]
    # une liste longue, puis des paragraphes sur les études : la page montre la liste et cite les phrases. De vrais effets courts laissés de côté, eux, font refuser
    courtes=[x for x in perdues if len(x[1])<70 and not X.VERBE.search(X.norm(x[1]))]
    if len(perdues)>part*(len(liste)+restes) and not (part>.35 and len(liste)>=20 and len(courtes)<=.1*len(liste)): err.append(f'{len(perdues)} phrases non rangées pour {len(eff)} effets')
    if not u: err.append('indications introuvables')
    if not act[c]: err.append('substance active introuvable')
    elif not meme(m['substance'],act[c]): err.append('autre substance : '+', '.join(a for a,_ in act[c]))
    if not ex[c]: err.append('excipients introuvables')
    d=re.match(r'(.+?)[ ,]+(\d[\d\s,./]*(?:mg|g|microgrammes?|ml|%|UI)?\b.*)$',m['nom']);z,pour,corps=usage_atc(m['atc'],U)
    parts=defaultdict(list)
    for partie,lib,trace in ex[c]:
        if not lib: continue
        lib=lib[0].upper()+lib[1:]
        if lib not in parts[partie or 'Composition']: parts[partie or 'Composition'].append(lib)
    # composition mal découpée, réécrite document sous les yeux
    if 'ex' in COR.get(c,{}): parts=dict(COR[c]['ex'])
    # excipients à effet notoire déclarés par l'ANSM
    note=sorted({l for v in parts.values() for l in v if mots.N(l) in map(mots.N,notoires[c])})
    f={'cis':c,'atc':m['atc'],'n':(d[1] if d else m['nom']).strip(' ,'),'d':d[2] if d else '','s':m['substance'],'pour':pour,'zones':[x for x in z.split(',') if x],**({'corps':corps} if corps else {}),
      'usages':u,**({'main':1} if 'effets' in COR.get(c,{}) else {}),**({} if c in DANS_EXCIPEDIA else {'horsex':1}),**({} if c in L.docs else {'src':ema.index()[c][1]}),'actif':act[c],'ex':[[k,v] for k,v in parts.items()],'note':note,'effets':eff,'cote':cote,'sans':sans,'simples':simples}
    raccorder(f,' '.join(x if g=='l' else ' § '.join(' ¦ '.join(' '.join(q['l']) for q in w) for w in x)+' §' for g,x in src),D)
    return err,f
def preparer(cis):
    """ce qui ne vient pas des documents : mots simples, usages en bref, excipients, substances actives, excipients à signaler"""
    U={a:(z,p,h) for a,z,p,h in(((l.rstrip('\n')+'|').split('|')[:4] for l in open(X.S/'usages.txt') if l[0]!='#'))}
    ex=defaultdict(list);act=defaultdict(list)
    for c,p,l,t in duckdb.execute(f"select cis,partie,libelle,trace from '{X.R}/data/publication/excipients.parquet' order by cis,ordre").fetchall():
        if c in cis: ex[c].append((p,l,t))
    global DANS_EXCIPEDIA;DANS_EXCIPEDIA=set(ex)
    # documents qu'Excipedia n'a pas lus : même découpage, sur le texte de la rubrique 6.1
    for c in cis-set(ex):
        try: t=extraire_61(X.page(c,L.docs))[1] if c in L.docs else ema.excipients(c)
        except Exception: continue # rubrique introuvable ou PDF illisible
        for l in decouper_61(t):
            if not l['aucun_excipient'] and not re.match(r'(?:flacon|cartouche|stylo|seringue|ampoule|poche)s?\b',l['libelle'],re.I): ex[c].append((l['partie'],l['libelle'],l['trace']))
    notoires=defaultdict(list);lib={l['code']:l['libelle'] for l in L.lire('excipient_effet_notoire')}
    for l in L.lire('specialite_excipient_effet_notoire'):
        if l['cis'] in cis: notoires[l['cis']].append(lib[l['code_excipient']])
    for c,l in duckdb.execute(f"select cis,libelles from '{X.R}/data/publication/presences.parquet' where declare_ansm").fetchall():
        if c in cis and l: notoires[c]+=re.split(r'\s*[;|]\s*',l) if isinstance(l,str) else l
    comp=defaultdict(lambda:defaultdict(list))
    for l in L.lire('composant'):
        if l['cis'] in cis:
            q=comp[l['cis'],l['numero_element'],l['ordre']][l['nature']];x=[l['substance'][0].upper()+l['substance'][1:],(l['dosage'] or '').replace('\x1a','’') or l['dosage']]
            if x not in q: q.append(x)
    for (c,*_),d in comp.items(): act[c]+=roles(d.get('Substance active',[]),d.get('Fraction active',[]))
    # la base officielle oublie une substance que la rubrique 2 du document cite : liste recopiée du document
    for c,l in json.load(open(X.S/'compositions.json')).items():
        if c in cis: act[c]=[(x,None) for x in l]
    return mots.Dico(),U,ex,act,notoires
if __name__=='__main__':
    SORTIE=Path(sys.argv[2]) if len(sys.argv)>2 else None;lot=json.load(open((SORTIE or X.S)/'lot.json'));cis={c for m in lot for c,_ in m['candidats']}
    D,U,ex,act,notoires=preparer(cis)
    S=SORTIE/'med' if SORTIE else X.S.parent/'site/med';shutil.rmtree(S,ignore_errors=True);S.mkdir();index=[];ecart=[];refus=[];n=simp=0
    for m in lot:
        for c,nom in m['candidats']:
            err,f=fiche({**m,'cis':c,'nom':nom},D,U,ex,act,notoires)
            if not err: break
            refus.append((nom,err))
        if err: ecart.append((m['substance'],len(m['candidats']),refus[-1]));continue
        n+=len(f['effets']);simp+=f.pop('simples')
        json.dump(f,open(S/(f['cis']+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
        index.append({k:f[k] for k in('cis','n','d','s','pour')})
    index.sort(key=lambda x:x['n']);json.dump(index,open(S/'index.json','w'),ensure_ascii=False,separators=(',',':'))
    print(len(index),'fiches écrites,',n,'effets, dont',f'{simp/n:.0%}','en mots simples');print('écartées :');[print(' ',*e) for e in ecart]
    print(len(refus),'documents refusés par les contrôles :');[print('  ',r[0][:60],r[1]) for r in refus[:40]]
