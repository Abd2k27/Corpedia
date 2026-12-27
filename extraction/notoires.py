# Les excipients à effet notoire qu'un document déclare lui-même, et ceux de la composition qu'ils désignent.
# On ne lit que le document de la boîte (retrouvé par son code CIS). Une même substance peut y être écrite de deux façons : « lactose » en rubrique 2, « lactose monohydraté » en 6.1.
# Ce qui n'est pas compris est mis de côté et rendu avec sa raison, jamais deviné.
import re
from functools import lru_cache
import mots
N=lambda t:re.sub(r'\s*[‑–−]\s*','-',mots.N(t).replace('µ','u').replace('‘',"'").replace('\xa0',' '))
# Deux noms officiels de la même substance (numéro E, pharmacopée européenne). Jamais une famille ni une substance voisine.
MEMES={
 'aspartam':r'aspartames?|e ?951','saccharose':r'sucrose|sucre(?: (?:blanc|glace|cristallise|liquide|a confiserie|pour confiserie))*(?: amylace| officinal)?',
 'ethanol':r'alcool(?: ethylique| deshydrate| absolu| anhydre)*|ethanol (?:absolu|deshydrate)','propyleneglycol':r'propylene[ -]glycol|e ?1520','glycerol':r'glycerine|e ?422',
 'glucose':r'dextrose','fructose':r'levulose','sorbitol':r'd-sorbitol|e ?420','mannitol':r'd-mannitol|e ?421','maltitol':r'e ?965','isomalt':r'e ?953','xylitol':r'e ?967',
 'jaune orange s':r'(?:colorant )?jaune[ -]orange(?: s| fcf)*|(?:jaune soleil|sunset yellow)(?: fcf)?|(?:fd ?& ?c )?jaune fd ?& ?c n?[°o]? ?6|e ?110',
 'rouge cochenille a':r'(?:rouge )?ponceau[ -]*4 ?r|rouge (?:de )?cochenille(?: a)?(?:[ /-]*ponceau 4 ?r)?|rouge ponceau(?:[ -]*4 ?r)?|(?:nouvelle )?(?:rouge )?coccine(?: nouvelle)?|e ?124',
 'azorubine':r'carmoisine|e ?122','rouge allura ac':r'rouge allura|e ?129','tartrazine':r'e ?102','noir brillant bn':r'noir brillant|e ?151','amarante':r'e ?123',
 'butylhydroxytoluene':r'(?:di)?butylhydroxytoluene|hydroxytoluene butyle|bht|e ?321','butylhydroxyanisole':r'butylhydroxyanisol|butyl hydroxyanisole?|hydroxyanisole? butyle|bha|e ?320',
 'parahydroxybenzoate de methyle':r'(?:para)?-?hydroxybenzoate de methyl|methyl-?parabene?|parahydroxybenzoate methylique|methyl-?parahydroxybenzoate|methyle de parahydroxybenzoate|e ?218','parahydroxybenzoate de propyle':r'parahydroxybenzoate de propyl|propyl-?parabene?|parahydroxybenzoate propylique|propyl-?parahydroxybenzoate|propyle de parahydroxybenzoate|e ?216',
 "parahydroxybenzoate d'ethyle":r"ethyl-?parabene?|e ?214",
 'metabisulfite de sodium':r'(?:disulfite|pyrosulfite) de sodium|metabisulfite sodique|e ?223','metabisulfite de potassium':r'(?:disulfite|pyrosulfite) de potassium|e ?224','sulfite de sodium':r'e ?221','bisulfite de sodium':r'e ?222','anhydride sulfureux':r'dioxyde de soufre|anh?ydr(?:id)?e sulfureux|e ?220',
 'benzoate de sodium':r'e ?211','acide benzoique':r'e ?210','acide sorbique':r'e ?200','sorbate de potassium':r'e ?202',
 'laurilsulfate de sodium':r'lauryl ?sulfate de sodium|laurilsulfate sodique|laurylsulfate sodique|e ?487','graisse de laine':r'lanoline|graisse de laine \(lanoline\)',
 'alcool cetostearylique':r'alcool (?:cetylstearylique|cetearylique|cetylique et stearylique)','polysorbate 20':r'tween 20|e ?432','polysorbate 80':r'tween 80|e ?433','polysorbate 60':r'tween 60|e ?435',
 'ricinoleate de macrogolglycerol':r'ricinoleate de macrogolglycerol 35|huile de ricin polyoxyethylenee(?: 35)?|macrogolglycerol ricinoleate|cremophor el','hydroxystearate de macrogolglycerol':r'hydroxystearate de macrogolglycerol 40|huile de ricin hydrogenee polyoxyethylenee(?: 40)?|macrogolglycerol hydroxystearate',
 'chlorure de benzalkonium':r'benzalkonium(?: chlorure| \(chlorure de\))?','hydroxypropylbetadex':r'hydroxypropyl-?(?:beta|β)-?cyclodextrine|hydroxypropyl betadex','lecithine':r'e ?322'}
MEMES={re.compile(v):k for k,v in MEMES.items()}
# écrits autour du nom sans changer la substance : état physique, pureté, concentration
AVANT=re.compile(r"(?:(?:noyau du comprime |pigments? |quantites? |(?:ml|l|g|v|oms) (?=d[e'])|\d[\d.]* (?=d[e'])|de la |de l'|de |du |des |d'|le |la |les |l'|un |une |et |ou |au |en |a |dont |avec |notamment |egalement |aussi |uniquement |environ |approximativement |maximum |maximale? |au maximum |jusqu'a |moins de |traces? |petites? quantites? |solution |sirop |spheres? |microspheres? |microgranules? |poudre |(?:substrat |pigment )?(?:laque )?d'aluminium |laque (?:aluminique |aluminium )?|colorants? (?:azoiques? )?|nebulisat |comme excipients? |excipients? |conservateurs? |c'est-a-dire ))+")
APRES=re.compile(r"\s*(?:liquide|raffinee?|vierge|purifiee?|officinale?|en poudre|en solution|poudre|granulee?|pulverisee?|micronisee?|atomisee?|compressible|cristallin|cristallisee?|(?:non )?cristallis(?:able|ant)|partiellement deshydratee?|absolu|denaturee?|laque aluminique|(?:laque )?aluminium|pour compression(?: directe)?|\(?a? ?\d[\d.]* ?(?:%|pour cent|°|p\. ?100)(?: ?\(?(?:v/v|m/m|m/v|p/p)\)?)?|a une concentration de \d[\d.]* ?%|\d+ mesh|\d+m| a| maximum| au maximum| environ| jusqu'a|[*¹²³]+)$")
FORME=re.compile(r"\s*\(?\b((?:mono|di|tri|tetra|penta|hexa|hepta|dodeca)?-?hydrat|anhydr|sod(?:ique|ee?)\b|sel de sodium\b)\w*\)?$")
LECITHINE=re.compile(r"(?:de|la|l'|d'|derivee?|issue|huile|\(|\)|\s)*\b(soja|oeuf|tournesol)\b(?:de|la|l'|d'|derivee?|issue|huile|soja|\(|\)|\s)*")
@lru_cache(maxsize=None)
def noyau(t):
    """« sorbitol liquide à 70 % » → (« sorbitol », ''), « monohydrate de lactose » → (« lactose », « monohydrat »)"""
    t=t.strip(" .:;,*-·•");forme=''
    if m:=re.fullmatch(r'\(?e ?(21[79])\)?',t): return {'219':'parahydroxybenzoate de methyle','217':'parahydroxybenzoate de propyle'}[m[1]],'sod'
    while 1:
        if m:=re.match(r"((?:mono|di)hydrat)e d[e'] ?(.+)$",t): forme,t=m.groups()
        for k,v in MEMES.items():
            if k.fullmatch(t): return v,forme
        a=AVANT.sub('',t,count=1) if AVANT.match(t) else t;a=APRES.sub('',a);a=re.sub(r' \(?e ?\d{3,4}\w?\)?$','',a);a=a.strip(' .:;,*-'+'()'*(a.count('(')!=a.count(')')))
        if m:=FORME.search(a):
            if m.start(): forme='sod' if m[1].startswith(('sod','sel')) else m[1].replace('-','');a=a[:m.start()].strip()
        if a==t or not a: break
        t=a
    if t.startswith('lecithine') and (m:=LECITHINE.fullmatch(t[9:])): return 'lecithine',m[1]
    return t,forme
COUPE=re.compile(r"[,;:/=•·+«»]|\s-\s|\(|\)|\b(?:et|ou|contenant|contenir|contien(?:t|nent)|comprenant|comporte|renferme|contenue?s?|soit|dont|dans|avec|par|pour(?! cent)|equivalant|equivalente?s?|equivaut|correspondant|correspond|sous (?:la )?forme|en tant que|composee?s? de|a base de|melange (?:de|d')|source de|issue?s? de|provenant de|apporte|presence de|n'excedant|delivrent?|libere(?:nt)?|est de|sont)\b")
QUANTITE=re.compile(r"[<≤≥>~]? ?\b\d[\d.]*(?: ?(?:a|-) ?\d[\d.]*)? ?(?:mg|g|kg|ug|mcg|microgrammes?|milligrammes?|grammes?|nanogrammes?|ng|mmol|ml|ul|l|ppm|meq|mm|micromoles?)\b(?: ?/ ?(?:\d[\d.]* ?)?[a-z]+)?|\b\d[\d.]* ?%(?: ?\(?[mvp]/[mvp]\)?)?(?= d[e'u])")
@lru_cache(maxsize=None)
def morceaux(t):
    """les substances nommées dans une phrase ou un nom d'ingrédient, une par une"""
    t=re.sub(r'(?<=\d) ?,(?=\d)','.',N(t));t=re.sub(r'(?<=\d) (?=\d{3}\b)','',t)
    t=re.sub(r"parahydroxybenzoates? (?:de |d')?(methyle|propyle|ethyle)(?: \(e ?\d+\))?(?: et |, )(?:de |d')?(methyle|propyle|ethyle)\b",r'parahydroxybenzoate de \1, parahydroxybenzoate de \2',t).replace('parahydroxybenzoate de ethyle',"parahydroxybenzoate d'ethyle")
    t=re.sub(r'\(?\b[vmp]/[vmp]\b\)?','',t);t=re.sub(r'(?<=[a-z]{4})(?=\d)',' ',t);t=re.sub(r'\bp(?:ara)?-?hydroxy-? ?benzoate','parahydroxybenzoate',t);t=re.sub(r'\(((?:partiellement )?hydrogenee?)\)',r'\1',t)
    t=re.sub(r"\((?:sous (?:la )?formes? )?anhydre et monohydratee?\)",'',t)
    t=re.sub(r"\(?\s*\b(?:sous (?:la )?forme (?:de |d'|du )?|en tant que )(?:sel (?:de |d')|lactose )?(monohydrat\w*|dihydrat\w*|anhydre|sodium|sodique)\b\)?",lambda m:' sodique ' if m[1].startswith('sod') else f' {m[1]} ',t)
    t=re.sub(r"\((monohydrat\w*|dihydrat\w*|anhydre|sodique|(?:derivee? de l.huile de |derivee? du |de |huile de )?soja)\)",r' \1 ',t)
    t=re.sub(r"(?<=[a-z\d]) ?\( ?e ?-?\d{3,4}\w? ?\)",lambda m:m[0] if re.search(r'(?:colorants?|conservateurs?|azoiques?)$',t[:m.start()]) else ' , ',t) # le nom écrit devant suffit
    r=[' '.join(x.split()) for x in COUPE.split(QUANTITE.sub(' , ',t))]
    return [x for x in r if re.search('[a-z]{3}|e ?\\d{3}',x)]
CONTIENT={'cellactose':('lactose','monohydrat'),'microcelac':('lactose','monohydrat'),'ludipress':('lactose','monohydrat')} # mélanges de marque dont le lactose est un constituant déclaré par le fabricant (mêmes noms que dans Excipedia)
@lru_cache(maxsize=None)
def composants(nom):
    """les substances d'un ingrédient ; un nom interminable est une phrase mal découpée, pas un ingrédient"""
    return frozenset([noyau(x) for x in [N(nom),*(morceaux(nom) if len(nom)<250 else [])]]+[v for k,v in CONTIENT.items() if re.match(k+r'\b',N(nom))])
FIN=re.compile(r"(?:pour (?:la|une) )?liste complete des|3\s*[.,]\s*forme pharm|voir rubrique 6\.1")
AVIS=re.compile(r"\b(?:patients?|peu(?:t|vent)|intoleran\w+|allergi\w+|doi(?:t|vent)|risque|deconseill\w+|syndrome|deficit|prendre|regime|toxicite|susceptibles?|nourrissons?|enfants?|precaution|contre-indiq\w+|mises? en garde|ne contient (?:pas|ni)|ne contiennent pas|exempts?|depourvue?s?|sans)\b")
UNITE=r"(?:mg|g|microgrammes?|ug|ml|ui)\b"
FORMES=r"comprime|gelule|capsule|solution|poudre|suspension|granul|sirop|patch|dispositif|creme|film|lyophilisat|stylo|seringue"
zero=lambda x:re.sub(r'(\.\d*?)0+$',r'\1',x).rstrip('.') if '.' in x else x
def nombres(t): return {zero(x) for x in re.findall(r'\d+(?:\.\d+)?',re.sub(r'(?<=\d)[ \u202f\xa0](?=\d{3}\b)','',t.replace(',','.')))}
ANNONCE=re.compile(r"effets? notoires?\b(?: connus?)?(?: et [^:]{0,40})?\s*(?:\(e?s?\))?\s*:?")
NEANT=re.compile(r"(?:\baucun|\bsans|ne contient pas|pas d.excipient)[^.]*$")
def recoller(lignes):
    """les lignes d'un PDF coupées par le bord de la page, sans les numéros de page"""
    r=[]
    for x in lignes:
        x=x.strip()
        if re.fullmatch(r'\d{0,3}',x): continue
        if r and x[0].islower() and not re.search(r'[.:;]$',r[-1]) and not re.match(r'o\s',x): r[-1]+=' '+x
        else: r.append(x)
    return r
def phrases(l): return [p.strip(' ·•*-') for x in l for p in re.split(r'(?<!\d)\.(?=\s|$)|(?<=\d)\.(?=\s+[a-z]|$)',x) if re.search('[a-z]{3}|e ?\\d{3}',p)]
avis=lambda p:AVIS.search(re.sub(r'\bpeu(?:t|vent) contenir\b|\bpouvant contenir\b|sans (?:sodium|potassium|sucre)|ne contient pas plus de','',p))
def declaration(r2,r44=(),nom=''):
    """(ce que le document déclare à effet notoire, ce qu'il déclare pour un autre dosage) : rubrique 2, puis rubrique 4.4 si elle a ce titre"""
    l=[N(x) for x in recoller(r2 or [])];garde=[];autres=[];doses=nombres(nom);dans=hors=False
    marque=(N(nom).split() or ['?'])[0];seule=sum(bool(ANNONCE.search(x)) for x in l)<2
    for x in l:
        if m:=ANNONCE.search(x):
            dans=not NEANT.search(x[:m.start()]);x=x[m.end():]
            if seule: hors=False # une seule annonce, après la liste des dosages : elle vaut pour tous
        elif x.startswith(marque) and len(x)<120 and '..' not in x and not re.search(r'contien|:',x) and re.search(FORMES,x) and (n:=re.findall(r'\b(\d[\d.]*) ?'+UNITE,re.sub(r'(?<=\d) (?=\d{3}\b)','',x.replace(',','.')))):
            hors=bool(doses) and not {zero(i) for i in n}&doses;continue # « ZYPREXA 5 mg comprimés » : ce qui suit concerne ce dosage
        if not dans: continue
        if f:=FIN.search(x): x=x[:f.start()]
        (autres if hors else garde).append(x)
        if f: dans=False
    r=[p for p in phrases(garde) if not avis(p)];autres=phrases(autres)
    # « chaque comprimé de 80 mg contient … » : si une phrase parle du dosage de la boîte, celles des autres dosages s'en vont
    dose=lambda p:{zero(i) for i in re.findall(r"\b(?:comprime|gelule|capsule|dosage|patch|dispositif)s?(?: [a-z-]+){0,4} (?:de |a |dosee? a )(\d[\d.]*) ?(?:mg|microgrammes?|ug|g)\b(?=.*contien)",p.replace(',','.'))}
    if any(dose(p)&doses for p in r): autres+=[p for p in r if dose(p) and not dose(p)&doses];r=[p for p in r if not dose(p) or dose(p)&doses]
    dans=False
    for x in map(N,recoller(r44 or [])):
        if m:=ANNONCE.search(x): dans=not NEANT.search(x[:m.start()]);x=x[m.end():]
        if dans: r+=[p for p in phrases([x]) if not avis(p) and (m or len(p.split())<5 or re.search(r'\b(?:ce medicament|chaque [a-z -]+|'+re.escape(marque)+r'[^.]{0,60}) contien',p))]
    return r,autres
# un élément ou une famille, pas un ingrédient : la composition ne dit pas lequel est visé
FAMILLE=re.compile(r"(?:essentiellement )?(?:sans )?(?:sodium|potassium|calcium|magnesium|aluminium)|sulfites?|phosphates?|phenylalanine|parfums?|aromes?|parahydroxybenzoates?|parabenes?|benzoates?|sucres?|amidons?|gluten|huiles? essentielles?|colorants?(?: azoiques?)?|(?:agents? )?azoiques?|alcools?")
# des mots de tous les documents, pas des substances : « 20 mg gélules » ou « Eau pour injection » dans une composition mal découpée
BANAL=re.compile(r"(?:\W|\d|\b(?:comprimes?|pellicules?|gelules?|capsules?|molles?|sachets?|flacons?|solutions?|suspensions?|poudres?|gels?|nettoyant|cremes?|sirop|injections?|injectable|perfusion|preparations?|doses?|dosage|composants?|composition|excipients?|voir|rubriques?|ui|fix|ml|mg|g|l|cent|pour|eau|noyau|pelliculage|enrobage|enveloppe|encre|total|ce|medicament|adulte|orale?|buvable|de|du|la|le|et|a|environ|contenu|corps|tete|traces?|reconstituee?|solvant|ph|qsp|actif|active|lyophilisat|proteines|colle)\b)+")
def signaler(phrases,noms,actifs=()):
    """(ingrédients de la composition que ces phrases déclarent, [(raison, texte)] de ce qui reste)"""
    act=[N(a) for a in actifs];actif=lambda b:any(a==b or a.startswith(b+' ') for a in act) # la substance qui soigne, citée au passage, n'est pas un excipient
    C={x:frozenset(y for y in composants(x) if not BANAL.fullmatch(y[0]) and not actif(y[0]) and (not FAMILLE.fullmatch(y[0]) or y==noyau(N(x)))) for x in noms};note=set();reste=[];connus={b for c in C.values() for b,_ in c}
    for p in phrases:
        for x in morceaux(p):
            b,f=noyau(x)
            if re.fullmatch('polysorbates?',b) and len(seul:={k for k in connus if re.fullmatch(r'polysorbate \d+',k)})==1: b=min(seul) # le seul polysorbate de la composition
            if b not in connus: reste.append(('famille' if FAMILLE.fullmatch(b) else 'pas dans la composition',b));continue
            q=[(n,{g for a,g in c if a==b}) for n,c in C.items() if any(a==b for a,_ in c)]
            l=[n for n,g in q if f in g] if f else [n for n,_ in q]
            l=l or [n for n,g in q if '' in g] or [n for n,_ in q]*(len(q)==1) # « lactose anhydre » calculé pour du lactose monohydraté : un seul lactose dans la composition, c'est lui
            if l: note|=set(l)
            else: reste.append(('autre forme',f'{b} {f}'))
    return sorted(note),reste
def couper(l):
    """(rubrique 2, au besoin jusqu'à la 4 si le titre de la 3 manque ; rubrique 4.4) parmi les lignes d'un document ; None si on ne trouve pas ses titres"""
    n=[N(x) for x in l];ou=lambda r,a=-1:next((i for i,x in enumerate(n) if i>a and re.match(r,x)),None)
    def entre(d,f): return l[a:b] if (a:=ou(d)) is not None and (b:=ou(f,a)) is not None else None
    r2=r'2\s*[.,]?\s*composition qual'
    return entre(r2,r'3\s*[.,]?\s*forme pharm') or entre(r2,r'4\s*[.,]?\s*(?:donnees|informations) clin'),entre(r'4\.4',r'4\.5')
def rubriques(c,docs):
    """les rubriques 2 et 4.4 du document de cette boîte ; celles d'un PDF sont gardées dans donnees/blocs/"""
    import extraire as X
    if c in docs:
        from excipedia.parsing import html_en_lignes
        return couper([X.c1(x).strip() for x in html_en_lignes(X.page(c,docs))])
    import ema,pdf,json,os
    if c not in ema.index(): return None,None
    f=ema.index()[c][2];q=ema.T.D/'blocs'/f'{f.parent.name}-{f.stem}-{c}-notoires-v{ema.version(f)}.json'
    if q.exists(): return json.load(open(q))
    n=ema.numero(c)
    if n is None: return None,None
    r=couper([x for x in pdf.DEBUT_RCP.split(pdf.texte(f))[n+1].split('\n') if x.strip()])
    q.parent.mkdir(parents=True,exist_ok=True);t=q.with_suffix(f'.{os.getpid()}.tmp');json.dump(r,open(t,'w'),ensure_ascii=False);t.rename(q);return r
def note(c,docs,nom,noms,actifs=()):
    """(ingrédients à signaler, ce qui est mis de côté, phrases lues) pour une boîte"""
    r2,r44=rubriques(c,docs);p,autres=declaration(r2,r44,nom);n,reste=signaler(p,noms,actifs)
    return n,reste+[('autre dosage',x) for x in autres if not p],p
