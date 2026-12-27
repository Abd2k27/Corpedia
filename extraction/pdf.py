# Lit une rubrique d'un RCP de l'EMA (PDF) et la rend sous la même forme que le HTML de l'ANSM :
# [('l', paragraphe) | ('t', lignes de cases {'l':[textes],'r':fusion verticale,'c':fusion horizontale})]
import io,re,statistics,json,pathlib
from functools import lru_cache
import pdfplumber,pypdfium2
from excipedia.parsing_ema import pdf_en_texte,rcps_du_pdf,choisir_rcp,texte_pour,DEBUT_RCP
from pdfminer import pdffont,cmapdb
from pdfminer.pdftypes import PDFStream,resolve1
def _texte(f):
    """certains PDF détachent la lettre accentuée : « RÉ SUMÉ », « DÉ NOMINATION » ; aucun titre n'y était reconnu"""
    t=pdf_en_texte(f);t=re.sub(r'(?<=[ÉÈÊ]) (?=[A-ZÉÈÊ])','',t) if 'DÉ NOMINATION' in t else t
    # « 1 DÉNOMINATION » sans point (Hemangiol), « DÉNOMIMATION » (Orphacol) : le médicament restait introuvable
    if not DEBUT_RCP.search(t.split('\nANNEXE II',1)[0]): # titres en minuscules (Increlex)
        t=re.sub(r'(?m)^(1\. Dénomination du médicament|2\. Composition qualitative et quantitative)\s*$',lambda m:m[0].upper(),t)
    return re.sub(r'(?m)^(\s*[12])\.?(\s+)(D[ÉE]NOMI)[NM](ATION DU M|)|^(\s*2)(\s+COMPOSITION)',lambda m:f'{m[1]}.{m[2]}{m[3]}N{m[4]}' if m[1] else f'{m[5]}.{m[6]}',t)
texte=lru_cache(maxsize=8)(_texte)
def table_interne(b):
    """certains PDF (Humira) portent leur propre table « code → caractère », que pdfminer ignore : tout le texte était perdu"""
    o=cmapdb.CMap();t=b.decode('latin1')
    def poser(code,n,cid):
        d=o.code2cid;k=code.to_bytes(n,'big')
        for x in k[:-1]: d=d.setdefault(x,{})
        d[k[-1]]=cid
    for bloc in re.findall(r'begincidrange(.*?)endcidrange',t,re.S):
        for a,z,c in re.findall(r'<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*(\d+)',bloc):
            for i in range(int(z,16)-int(a,16)+1): poser(int(a,16)+i,len(a)//2,int(c)+i)
    for bloc in re.findall(r'begincidchar(.*?)endcidchar',t,re.S):
        for a,c in re.findall(r'<([0-9a-fA-F]+)>\s*(\d+)',bloc): poser(int(a,16),len(a)//2,int(c))
    return o
_table=pdffont.PDFCIDFont.get_cmap_from_spec
def _avec_table_interne(self,spec,strict):
    o=_table(self,spec,strict);e=resolve1(spec.get('Encoding'))
    if isinstance(e,PDFStream) and type(o) is cmapdb.CMap and not o.code2cid: return table_interne(e.get_data())
    return o
pdffont.PDFCIDFont.get_cmap_from_spec=_avec_table_interne
def quel_rcp(f,nom):
    """numéro du RCP de ce médicament dans l'annexe I, ou None en cas de doute"""
    r=rcps_du_pdf(texte(f));return choisir_rcp(nom,r)[1] if r else None
def excipients(f,nom): return texte_pour(nom,rcps_du_pdf(texte(f)))[1]
def mots_de(zone):
    """lignes de texte d'une zone, sans les appels de note (petits et surélevés)"""
    ch=[c for c in zone.chars if c['text'].strip()]
    if not ch: return []
    t=statistics.mode(round(c['size'],1) for c in ch)
    z=zone.filter(lambda o:o['object_type']!='char' or o['size']>.8*t)
    return z.extract_text_lines(layout=False,strip=True,return_chars=False,x_tolerance=2) if z.chars else []
def etages(r):
    """plusieurs fréquences empilées dans une case : une rangée par fréquence, d'après la hauteur des lignes.
    Si un effet ne commence pas à la hauteur de sa fréquence, la rangée est déclarée ambiguë."""
    texte=lambda c,l:{'l':cesure([t for _,t in l]),'r':c['r'],'c':c['c']}
    entier=[texte(c,c['y']) for c in r]
    for k,c in enumerate(r):
        L=[]
        for y,t in c['y']:
            if L and re.fullmatch('(?:très|peu|fréquence)',L[-1][1],re.I) and re.match('(?:fréquent|rare|indéterminé|inconnu)',t,re.I): L[-1]=(L[-1][0],L[-1][1]+' '+t)
            else: L.append((y,t))
        q=[i for i,(y,t) in enumerate(L) if re.fullmatch(FREQ+r'\s*(?:\([^)]*\))?\s*:?',t,re.I)]
        if len(q)<2 or len(r)<2: continue
        if any(re.search('[a-zé]{3}',t) for i,(y,t) in enumerate(L) if i>q[0] and i not in q): continue # effets écrits sous chaque fréquence
        autres=[x for j,x in enumerate(r) if j!=k];Y=[L[i][0] for i in q];tete=[]
        for j,x in enumerate(r):
            if j<k and x['y'] and j==0: tete.append(j) # colonne de l'organe
        corps=[j for j in range(len(r)) if j!=k and r[j]['y'] and not(j in tete and len([m for m in range(len(r)) if m!=k and r[m]['y']])>1)]
        net=bool(corps) and all(r[j]['r']==1 or r[j]['r']==c['r'] for j in corps) and all(any(abs(y-l[0])<3 for l in r[j]['y']) for j in corps for y in Y) and not any(l[0]<Y[0]-3 for j in corps for l in r[j]['y'])
        if not net:
            for x in entier: x['amb']=1
            return [entier]
        o=[];n=sum(x['c'] for x in r)
        for j in tete: 
            if j not in corps: o.append([{'l':cesure([t for _,t in r[j]['y']]),'r':1,'c':n}])
        if q[0]: o.append([{'l':cesure([t for _,t in L[:q[0]]]),'r':1,'c':n}])
        for i,y in enumerate(Y):
            fin=Y[i+1]-3 if i+1<len(Y) else 1e9
            o.append([{'l':[L[q[i]][1]],'r':1,'c':x['c']} if j==k else {'l':cesure([t for h,t in x['y'] if y-3<=h<fin]) if j in corps else [],'r':1,'c':x['c']} for j,x in enumerate(r)])
        return o
    return [entier]
def tableau(page,tb):
    xs=sorted({round(v) for c in tb.cells for v in(c[0],c[2])});ys=sorted({round(v) for c in tb.cells for v in(c[1],c[3])})
    def serre(l):
        r=[]
        for v in l:
            if not r or v-r[-1]>3: r.append(v)
        return r
    xs,ys=serre(xs),serre(ys);pr=lambda l,v:min(range(len(l)),key=lambda i:abs(l[i]-v));R=[[] for _ in ys[:-1]];pris=set()
    for c in sorted(tb.cells,key=lambda c:(c[1],c[0])):
        a,b,i,j=pr(xs,c[0]),pr(xs,c[2]),pr(ys,c[1]),pr(ys,c[3])
        if b<=a or j<=i: continue
        L=[(l['top'],' '.join(l['text'].split())) for l in mots_de(page.filter(lambda o:o['object_type']=='char' and xs[a]<=(o['x0']+o['x1'])/2<xs[b] and ys[i]<=(o['top']+o['bottom'])/2<ys[j]))]
        R[i].append({'y':L,'r':j-i,'c':b-a,'x':a});pris|={(k,l) for k in range(i,j) for l in range(a,b)}
    # une bordure manque (souvent à un changement de page) : le texte de ces endroits sans case était perdu, titre d'organe compris
    for a in range(len(xs)-1):
        i=0
        while i<len(ys)-1:
            if (i,a) in pris: i+=1;continue
            j=i+1
            while j<len(ys)-1 and (j,a) not in pris: j+=1
            L=[(l['top'],' '.join(l['text'].split())) for l in mots_de(page.filter(lambda o:o['object_type']=='char' and xs[a]<=(o['x0']+o['x1'])/2<xs[a+1] and ys[i]<=(o['top']+o['bottom'])/2<ys[j]))]
            if L: R[i].append({'y':L,'r':j-i,'c':1,'x':a})
            i=j
    for l in R: l.sort(key=lambda q:q['x'])
    o=[]
    for r in R:
        if len(r)==1 and len(r[0]['y'])>1:
            from extraire import organe
            y=r[0]['y'];k=next((k for k in range(1,len(y)) if organe(' '.join(t for _,t in y[k:]))),0)
            if k and not organe(' '.join(t for _,t in y)): o+=etages([{**r[0],'y':y[:k]}])+etages([{**r[0],'y':y[k:]}]);continue
        if r: o+=etages(r)
    return o
COURTS='a à au aux ce ces d de des du en et la le les ne ni ou où par pas sa ses si son sur un une vus'.split()
@lru_cache
def lexique():
    """mots courants des documents de l'ANSM (en minuscules, vus dans au moins 4 documents) : sert à recoller un mot coupé"""
    f=pathlib.Path(__file__).parent/'lexique.json'
    if not f.exists():
        import telecharger as T,html;from collections import Counter;n=Counter()
        for d in sorted((T.R/'data/brut/rcp').iterdir())[::3][:600]:
            for h in list(d.glob('*.html'))[:1]:
                b=h.read_bytes()
                try: t=b.decode()
                except UnicodeDecodeError: t=b.decode('cp1252','replace')
                n.update(set(re.findall(r'(?<![A-Za-zÀ-ÿœŒ])[a-zà-ÿœ]+(?![A-Za-zÀ-ÿœŒ])',html.unescape(re.sub(r'<[^>]+>',' ',t)).replace('\x9c','œ').replace('\x92','’'))))
        json.dump(sorted(w for w,k in n.items() if k>=4),open(f,'w'),ensure_ascii=False)
    return frozenset(json.load(open(f)))
MOT='[A-Za-zÀ-ÿœŒ]+'
def coller(a,b):
    """a et b recollés s'ils sont les deux moitiés d'un mot connu, sinon None"""
    x=re.search('('+MOT+')(-?)$',a);y=re.match('[a-zà-ÿœ]+',b)
    if not x or not y or re.match(r"(?:[cdjlmnst]|qu)['’]",b): return None # « de | l’appétit »
    l=lexique();u,v=x[1].lower(),y[0]
    if len(v)==1 and v not in 'aày': l=l-{v} # une lettre seule n'est pas un mot : « Vomissement | s »
    if u+v in l and (x[2] or u not in l or v not in l): return a[:len(a)-len(x[2])]+b
    return a+b if x[2] else None
def decoupler(m):
    """« metformineou » -> « metformine ou », si une seule coupure est possible"""
    w=m[0];l=lexique()
    if w in l: return w
    c=[(w[:i],w[i:]) for i in range(2,len(w)-1) if w[:i] in l and w[i:] in l and (w[i:] in LIENS and i>4 or w[:i] in LIENS and len(w)-i>4)]
    return ' '.join(c[0]) if len(c)==1 else w
LIENS={'ou','et','de','des','du','la','le','les','avec','chez','une','par','sur'}
def cesure(L):
    o=[]
    for l in L:
        l=re.sub('[\u2010\u2011\xad]','-',l);l=re.sub(r'(?<=[a-zà-ÿ]{3})\((?=[a-zà-ÿ]{2,} )',' (',l)
        l=re.sub(r'(?<![A-Za-zÀ-ÿœŒ-])[a-zà-ÿœ]{6,}(?![A-Za-zÀ-ÿœŒ-])',decoupler,l)
        # deux effets écrits sur la même ligne : « Nervosité Trouble » ; un nom propre (Quincke) n'est pas dans le lexique
        for l in re.sub(r'(?<=[a-zà-ÿ)]) (?=([A-ZÀ-Þ][a-zà-ÿœ]{3,}))',lambda m:'\n' if m[1].lower() in lexique() else ' ',' '.join(l.split())).split('\n'):
            c=coller(o[-1],l) if o else None
            if c: o[-1]=c
            elif o and (re.search('[a-zà-ÿ]-$',o[-1]) or l[0] in ',;/).' or o[-1][-1]=='/'): o[-1]+=l if l[0] not in '/' and o[-1][-1]!='/' else ' '+l
            elif o and o[-1]=='Syndrome': o[-1]+=' '+l
            elif debut_de_ligne(l): o.append(l)
            # suite certaine d'une ligne : parenthèse ouverte, ou petit mot en fin de ligne
            elif o and (o[-1].count('(')>o[-1].count(')') or o[-1].split()[-1] in COURTS): o[-1]+=' '+l
            else: o.append(l)
    return o
FREQ=r'(?:très fréquente?s?|peu fréquente?s?|fréquente?s?|très rares?|rares?|fréquence indéterminée|indéterminée?|inconnue?)'
def debut_de_ligne(t,seul=False):
    """une ligne qui ouvre forcément un paragraphe : un titre d'organe, ou une fréquence suivie de « : » ou seule"""
    from extraire import organe
    return bool(re.fullmatch(FREQ+r'\s*(?:\([^)]*\))?\s*:?',t,re.I) or organe(t) or not seul and re.match(FREQ+r'\s*(?:\([^)]*\))?\s*:',t,re.I))
def ouvrir(f,pages):
    """certains PDF (Pfizer) ont une table des matières interne abîmée : pdfium les lit et les réécrit proprement, en mémoire"""
    try: return pdfplumber.open(f,pages=pages)
    except Exception as e:
        if 'No /Root' not in str(e): raise
        b=io.BytesIO();d=pypdfium2.PdfDocument(str(f));d.save(b);d.close();b.seek(0);return pdfplumber.open(b,pages=pages)
# Tableaux sans traits, ou aux traits illisibles : deux rangées s'y collaient, et la seconde fréquence se perdait (« Fréquent … Peu fréquent … »).
# On les lit d'après la position des mots : organe | fréquence | effets. Comme pour FONDS, un document n'entre ici qu'après comparaison.
COLONNES={'EMEA-H-C-'+x for x in '000125 000169 000305 000390 000435 000701 000715 001106 004271 004904 006132 006444 006544 006794 000171 000595 006221 006183 002576 002846 002661 000958 004674 005918'.split()}
def en_colonnes(pg,etat):
    """[(haut, bas, lignes)] du tableau d'une page : le titre de l'organe, puis « fréquence : effets ». etat : l'organe et la fréquence en cours, d'une page à l'autre"""
    ch=[c['size'] for c in pg.chars if c['text'].strip()]
    if not ch: return None
    g=statistics.mode(round(x,1) for x in ch);L=[]
    for w in sorted(pg.filter(lambda o:o['object_type']!='char' or o['size']>.8*g).extract_words(x_tolerance=2),key=lambda w:(w['top'],w['x0'])):
        if L and abs(w['top']-L[-1][0]['top'])<3: L[-1].append(w)
        else: L.append([w])
    L=[sorted(l,key=lambda w:w['x0']) for l in L if not(len(l)==1 and l[0]['text'].isdigit() and l[0]['top']>pg.height*.88)]
    # une étiquette : un mot de fréquence avec sa majuscule, en début de ligne ou après un blanc
    def etiquette(l,xf=None):
        for i,w in enumerate(l):
            if xf and abs(w['x0']-xf)>4 or not xf and i and w['x0']-l[i-1]['x1']<6: continue
            for n in (2,1):
                s=' '.join(x['text'] for x in l[i:i+n])
                if len(l)>=i+n and s[0].isupper() and re.fullmatch(FREQ+r'\s*:?',s,re.I):
                    j=i+n
                    if j<len(l) and l[j]['text']==':': j+=1;s+=' :'
                    if j==len(l) or ':' in s or l[j]['x0']-l[j-1]['x1']>6: return i,j,s
            if re.fullmatch('Très|Peu|Fréquence',w['text']) and not re.search('Effets ind|Classe|Système',' '.join(x['text'] for x in l)) and (i+1==len(l) or l[i+1]['x0']-w['x1']>6): return i,i+1,w['text'] # la suite est à la ligne d'après
    E=[(k,*e) for k,l in enumerate(L) if (e:=etiquette(l))]
    if len(E)<2: return None
    xf=statistics.mode(round(L[k][i]['x0']) for k,i,_,_ in E);E=[e for e in E if abs(L[e[0]][e[1]]['x0']-xf)<5];vus={e[0] for e in E}
    E=sorted(E+[(k,*e) for k,l in enumerate(L) if k not in vus and (e:=etiquette(l,xf)) and ':' in e[2]],key=lambda e:e[0]) # « … et Fréquent : dorsalgie », sans blanc entre les deux colonnes
    d=[round(L[k][j]['x0']) for k,_,j,s in E if j<len(L[k]) and ':' not in s];xe=statistics.mode(d) if d else xf
    if len(E)<2: return None
    from extraire import organe
    T=lambda l:' '.join(w['text'] for w in l);E={k:(i,j,s) for k,i,j,s in E};k0=min(E);kn=max(E);o=[]
    # le titre de l'organe est à gauche de la fréquence, ou sur sa propre ligne
    titre=lambda l:organe(T(l)) or re.match(r'(?:Affections?|Troubles|Infections|Tumeurs|Lésions|Investigations|Examens|Actes|Néoplasmes)\b',T(l))
    deb=k0
    while deb and (L[deb-1][0]['x0']>=xe-3 and xe>xf+5 or xe>xf+5 and titre(L[deb-1]) and L[deb-1][-1]['x1']<xe+120 and not re.search('fréquen',T(L[deb-1]))): deb-=1
    fin=kn+1
    while fin<len(L) and L[fin][0]['top']-L[fin-1][0]['top']<2.2*g:
        l=L[fin];gauche=[w for w in l if w['x0']<xf-3];r=[w for w in l if w['x0']>=(xe if xe>xf+5 else xf)-3]
        if xe>xf+5 and not gauche and not r and re.match('fréquent|indéterminée?|inconnue?|rare',T(l)): fin+=1;continue
        if gauche and gauche[-1]['x1']>xf-2 or not gauche and l[0]['x0']<(xe if xe>xf+5 else xf)-3 or not gauche and not r: break
        if gauche and r and r[0]['x0']-gauche[-1]['x1']<6: break
        if re.match(r'[*†‡§]|Description|Déclaration|Population',T(l)): break
        fin+=1
    # rangées : une par étiquette ; l'organe vaut pour les fréquences écrites à partir de sa première ligne
    R=[];org=etat.get('o','')
    if L[deb][0]['x0']>=xe-3 and xe>xf+5 and etat.get('f'): R.append([None,etat['f'],[]])
    for k in range(deb,fin):
        l=L[k];e=E.get(k)
        if e: i,j,s=e;g1,r=l[:i],l[j:]
        else:
            lim=(xe if xe>xf+5 else xf)-3;g1=[w for w in l if w['x0']<(xf-3 if xe>xf+5 and L[k0][E[k0][0]]['x0']>min(w['x0'] for q in L[deb:fin] for w in q)+20 else lim)];r=[w for w in l if w['x0']>=lim]
            if g1 and len(g1)<len(l) and l[len(g1)]['x0']-g1[-1]['x1']<6: g1,r=l,[] # le titre de l'organe déborde sur la colonne voisine
            m=[w for w in l if w not in g1 and w not in r]
            if m and R and re.match('fréquent|indéterminée?|inconnue?|rare',T(m)): R[-1][1]+=' '+T(m)
        if g1:
            if titre(g1) and not re.match('[a-zé]',T(g1)): R.append(['o',T(g1),[]]) if not e else R.append(['o',T(g1),[]])
            elif (q:=next((x for x in reversed(R) if x[0]=='o'),None)): q[1]+=' '+T(g1)
        if e: R.append([None,s,[T(r)] if r else []])
        elif r:
            q=next((x for x in reversed(R) if x[0] is None),None)
            if q: q[2].append(T(r))
    out=[]
    for x in R:
        if x[0]=='o': out.append(re.sub('(?<=[a-z])- (?=[a-zé])','-',x[1]))
        else:
            etat['f']=x[1];b=' '.join(x[1].split()).rstrip(' :');b='Fréquence indéterminée' if re.match('(?i)fréquence|inconnu|indéterm',b) else b
            v=cesure(x[2]);s=''
            for q in v: s+=(', ' if s and q[0].isupper() and s[-1] not in ',;(' and s.split()[-1].lower() not in COURTS+['syndrome'] else ' ' if s else '')+q
            if s: out+=re.split(r'\s+(?=(?:Très fréquent|Peu fréquent|Fréquent|Très rare|Rare)s?\s*:)',f'{b} : {s}') # « Fréquent : céphalée Peu fréquent : paralysie faciale » sur une même ligne
    return L[deb][0]['top']-1,L[fin-1][-1]['bottom']+1,out
# Documents relus sans leurs fonds blancs. Un document n'entre ici qu'après comparaison : Reblozyl y perdrait ses effets, Sifrol en aurait de collés.
FONDS={'EMEA-H-C-'+x for x in('000539 000739 000795 002213 002434 003791 003960 003984 003985 004050 004163 004215 004232 004463 004782 004919 004929 005061 005336 005368 005481 005520 005703 005763 005934 005973 006138 006198').split()}
def fond_blanc(o):
    """un rectangle blanc posé sous une ligne de texte (Opdivo, Yervoy) n'est pas le bord d'une case"""
    if o['object_type']!='rect' or not o.get('fill') or o.get('stroke'): return False
    c=o.get('non_stroking_color');c=tuple(c) if isinstance(c,(list,tuple)) else (c,)
    return c in((1,),(1,1,1),(0,0,0,0))
def tables(pg,fonds=False):
    """les tableaux d'une page ; fonds : sans compter les fonds blancs comme des bords de case"""
    l=[t for t in pg.find_tables() if len(t.cells)>1]
    if not fonds or not l or not any(fond_blanc(o) for o in pg.rects): return l
    h=pg.filter(lambda o:not fond_blanc(o));q=[t for t in h.find_tables() if len(t.cells)>1];v=[e for e in h.edges if e['orientation']=='v'];Y=set()
    # en bas de page, la dernière rangée n'a pas toujours de trait dessous : elle était perdue (Trazimera). On ferme là où s'arrêtent les traits verticaux.
    for t in q:
        fin=[e['bottom'] for e in v if t.bbox[0]-3<e['x0']<t.bbox[2]+3 and e['top']<=t.bbox[3]+3<e['bottom']-4]
        if len(fin)>2 and max(fin)-min(fin)<3: Y.add(max(fin))
    if Y: q=[t for t in h.find_tables({'explicit_horizontal_lines':sorted(Y)}) if len(t.cells)>1]
    return q or l
def rubrique(f,n,debut,fin):
    """la rubrique du n-ième RCP, entre deux titres (motifs)"""
    d=pypdfium2.PdfDocument(str(f));P=[d[i].get_textpage().get_text_range() for i in range(len(d))];d.close()
    deb=[(i,m.start()) for i,t in enumerate(P) for m in re.finditer(r'(?m)^\s*'+debut,t)]
    if len(deb)<=n: return []
    i0=deb[n][0];i1=next((i for i in range(i0,len(P)) for m in re.finditer(r'(?m)^\s*'+fin,P[i]) if i>i0 or m.start()>deb[n][1]),None)
    if i1 is None or i1-i0>25: return []
    out=[];avant=sum(x[0]==i0 for x in deb[:n]);code=pathlib.Path(f).parent.name;etat={}
    with ouvrir(f,list(range(i0+1,i1+2))) as pdf:
        for k,pg in enumerate(pdf.pages):
            tbs=tables(pg,code in FONDS);tb=[t.bbox for t in tbs];col=en_colonnes(pg,etat) if code in COLONNES and '4\\.8' in debut else None
            if col: # le tableau est lu par la position des mots : ni ses traits, ni ses lignes ne comptent plus
                tbs=[t for t in tbs if not(t.bbox[1]<col[1] and t.bbox[3]>col[0])];tb=[t.bbox for t in tbs]+[(0,col[0],pg.width,col[1])]
            reste=pg.filter(lambda o:o['object_type']!='char' or not any(b[0]-1<=(o['x0']+o['x1'])/2<=b[2]+1 and b[1]-1<=(o['top']+o['bottom'])/2<=b[3]+1 for b in tb))
            ev=[(l['top'],'l',l) for l in mots_de(reste) if not(re.fullmatch(r'\d{1,3}',l['text']) and l['top']>pg.height*.88)]+[(b[1],'t',t) for b,t in zip(tb,tbs)]+([(col[0],'c',col[2])] if col else [])
            bas=None;droite=0
            for y,g,x in sorted(ev,key=lambda e:e[0]):
                if g=='c': out+=[('l',t,k) for t in x];bas=None;continue
                if g=='t': out.append(('t',tableau(pg,x),k));bas=None;continue
                t=' '.join(x['text'].split());h=x['bottom']-x['top']
                if re.match(debut,t):
                    if k==0 and avant: avant-=1;out=[];continue
                    out=[];bas=None;continue
                if re.match(fin,t) and (k>0 or out) and k==len(pdf.pages)-1: return joindre(out)
                neuf=bas is None or (droite<.62*pg.width and re.match('[A-ZÉÈŒL]',t)) or y-bas>.6*h or re.match(r'[·•\-–o]\s',t) or debut_de_ligne(t) or (out and out[-1][0]=='l' and debut_de_ligne(out[-1][1],seul=True))
                if neuf or not out or out[-1][0]!='l': out.append(('l',t,k))
                else: out[-1]=('l',(out[-1][1][:-1] if re.search('[a-zé]-$',out[-1][1]) else out[-1][1]+' ')+t,k)
                bas=x['bottom'];droite=x['x1']
    return joindre(out)
def suite(p,x):
    """une case continue sur la page suivante (« idées | suicidaires, pleurs ») : la première rangée de x complète la dernière de p au lieu d'en ouvrir une autre"""
    a,b=p[-1],x[0]
    if len(b)==len(a)+1 and not b[0]['l']: a=[{**b[0]}]+a # le nom de l'organe, fusionné sur plusieurs rangées, n'est écrit qu'à la première
    if len(a)!=len(b) or [c['c'] for c in a]!=[c['c'] for c in b]: return
    k=[i for i,c in enumerate(b) if c['l']]
    if len(k)!=1 or len(b)<2 or not a[k[0]]['l'] or not re.match("[a-zà-ÿœ]",b[k[0]]['l'][0]) or ',' not in ' '.join(a[k[0]]['l']+b[k[0]]['l']) or debut_de_ligne(b[k[0]]['l'][0]): return
    if b[k[0]]['r']>1 or any(c['r']>1 for c in b) and len(x)<2: return
    a[k[0]]['l']+=b[k[0]]['l'];col=0;bas=[]
    for c in b: # une case fusionnée sur plusieurs rangées reste pour les suivantes
        if c['r']>1: bas.append((col,{**c,'r':c['r']-1}))
        col+=c['c']
    if bas:
        pris={i for d,c in bas for i in range(d,d+c['c'])};l=[];libre=iter([i for i in range(col) if i not in pris])
        for c in x[1]: l.append((next(libre,col),c));[next(libre,None) for _ in range(c['c']-1)]
        x[1]=[c for _,c in sorted(l+bas,key=lambda q:q[0])]
    del x[0]
def joindre(out):
    """recolle un tableau coupé par un changement de page : même largeur, et rien entre les deux"""
    r=[];larg=lambda t:max(sum(c['c'] for c in l) for l in t) if t else 0
    for g,x,k in out:
        if g=='t' and not x: continue
        if g=='t' and r and r[-1][0]=='t' and larg(r[-1][1])==larg(x):
            p=r[-1][1];e=[c['l'] for c in p[0]]
            x=[l for i,l in enumerate(x) if not(i==0 and [c['l'] for c in l]==e)]  # en-tête répété
            if x and len(x[0])==len(p[-1]): # mot coupé par le changement de page : « gastro- | œsophagien »
                for a,b in zip(p[-1],x[0]):
                    if a['l'] and b['l']:
                        m=re.search('('+MOT+')$',a['l'][-1]);c=coller(a['l'][-1],b['l'][0])
                        if c and (a['l'][-1][-1]=='-' or m and m[1].lower() not in lexique()): a['l'][-1]=c;b['l']=b['l'][1:]
            if x: suite(p,x)
            r[-1]=('t',p+x)
        else: r.append((g,x))
    return r
