# Les excipients à effet notoire qu'un document déclare lui-même, et ceux de la composition qu'ils désignent.
# On ne lit que le document de la boîte (retrouvé par son code CIS). Une même substance peut y être écrite de deux façons : « lactose » en rubrique 2, « lactose monohydraté » en 6.1.
# Ce qui n'est pas compris est mis de côté et rendu avec sa raison, jamais deviné.
import re
from functools import lru_cache
import mots
# fautes de frappe relevées dans des documents officiels
COQUILLES={'alccol':'alcool','lacotse':'lactose','hydoxypropyl':'hydroxypropyl','macroglycerol':'macrogolglycerol','parcomprime':'par comprime'}
@lru_cache(maxsize=None)
def N(t):
    t=re.sub(r'\s*[‑–−]\s*','-',mots.N(t).replace('µ','u').replace('‘',"'").replace('\xa0',' '))
    for a,b in COQUILLES.items(): t=t.replace(a,b)
    return t
# Deux noms officiels de la même substance (numéro E, pharmacopée européenne). Jamais une famille ni une substance voisine.
MEMES={
 'aspartam':r'aspartames?|e ?951','saccharose':r'sucrose|sucre(?: (?:blanc|glace|cristallise|liquide|a confiserie|pour confiserie))*(?: amylace| officinal| caramelise)?|(?:granules?|microgranules?) (?:sucres?|neutres?)|caramel de sucre',
 'ethanol':r'alcool(?: ethylique| deshydrate| absolu| anhydre)*|ethanol (?:absolu|deshydrate)','propyleneglycol':r'propylene[ -]glycol|e ?1520','dipropyleneglycol':r'dipropylene[ -]glycol','huile de soja':r'huile de soja (?:partiellement |totalement )?hydrogenee','phosphatidylcholine de soja':r'phosphatidylcholine (?:hydrogenee de soja|de soja hydrogenee)','glycerol':r'glycerine|e ?422',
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
AVANT=re.compile(r"(?:(?:noyau du comprime |pigments? |quantites? |(?:ml|l|g|v|oms) (?=d[e'])|\d[\d.]* (?=d[e'])|de la |de l'|de |du |des |d'|le |la |les |l'|un |une |et |ou |au |en |a |dont |avec |notamment |egalement |aussi |uniquement |environ |approximativement |maximum |maximale? |au maximum |jusqu'a |moins de |traces? |petites? quantites? |solution |sirop |(?:micro)?granules neutres |spheres? |microspheres? |microgranules? |poudre |(?:substrat |pigment )?(?:laque )?d'aluminium |laque (?:aluminique |aluminium )?|colorants? (?:azoiques? )?|nebulisat |comme excipients? |excipients? |conservateurs? |c'est-a-dire ))+")
APRES=re.compile(r"\s*(?:liquide|(?:hautement |tres )?raffinee?|vierge|purifiee?|officinale?|en poudre|en solution|poudre|granulee?|pulverisee?|micronisee?|atomisee?|compressible|cristallin|cristallisee?|(?:non )?cristallis(?:able|ant)|partiellement deshydratee?|absolu|denaturee?|laque aluminique|(?:laque )?aluminium|pour compression(?: directe)?|\(?a? ?\d[\d.]* ?(?:%|pour cent|°|p\. ?100)(?: ?\(?(?:v/v|m/m|m/v|p/p)\)?)?|a une concentration de \d[\d.]* ?%|\d+ mesh|\d+m| a| maximum| au maximum| environ| jusqu'a|[*¹²³]+)$")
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
COUPE=re.compile(r"[,;:/=•·+«»]|\s-\s|\(|\)|\b(?:et|ou|contenant|contenir|contien(?:t|nent)|comprenant|comporte|renferme|contenue?s?|ainsi que|appelee?s?|peut|peuvent|soit|dont|dans|avec|par|pour(?! cent)|equivalant|equivalente?s?|equivaut|correspondant|correspond|sous (?:la )?forme|en tant que|composee?s? de|a base de|melange (?:de|d')|source de|issue?s? de|provenant de|apporte|presence de|n'excedant|delivrent?|libere(?:nt)?|est de|sont)\b")
QUANTITE=re.compile(r"[<≤≥>~]? ?\b\d[\d.]*(?: ?(?:a|-) ?\d[\d.]*)? ?(?:mg|g|kg|ug|mcg|microgrammes?|milligrammes?|grammes?|nanogrammes?|ng|mmol|ml|ul|l|ppm|meq|mm|micromoles?)\b(?: ?/ ?(?:\d[\d.]* ?)?[a-z]+)?|\b\d[\d.]* ?%(?: ?\(?[mvp]/[mvp]\)?)?(?= +d[e'u])")
@lru_cache(maxsize=None)
def morceaux(t):
    """les substances nommées dans une phrase ou un nom d'ingrédient, une par une"""
    t=re.sub(r'(?<=\d) ?,(?=\d)','.',N(t));t=re.sub(r'(?<=\d) (?=\d{3}\b)','',t)
    t=re.sub(r"parahydroxybenzoates? (?:de |d')?(methyle|propyle|ethyle)(?: \(e ?\d+\))?(?: et |, )(?:de |d')?(methyle|propyle|ethyle)\b",r'parahydroxybenzoate de \1, parahydroxybenzoate de \2',t).replace('parahydroxybenzoate de ethyle',"parahydroxybenzoate d'ethyle")
    t=re.sub(r'\(?\b[vmp]/[vmp]\b\)?','',t);t=re.sub(r'(?<=[a-z]{4})(?=\d)',' ',t);t=re.sub(r'\bp(?:ara)?-?hydroxy-? ?benzoate','parahydroxybenzoate',t);t=re.sub(r'\(((?:partiellement )?hydrogenee?)\)',r'\1',t)
    t=re.sub(r"\((?:sous (?:la )?formes? )?anhydre et monohydratee?\)",'',t)
    t=re.sub(r"\(?\s*\b(?:sous (?:la )?forme (?:de |d'|du )?|en tant que )(?:sel (?:de |d')|lactose )?(monohydrat\w*|dihydrat\w*|anhydre|sodium|sodique)\b\)?",lambda m:' sodique ' if m[1].startswith('sod') else f' {m[1]} ',t)
    t=re.sub(r"\((monohydrat\w*|dihydrat\w*|anhydre|sodique|(?:derivee? de l.huile de |derivee? du |de )?soja)\)",r' \1 ',t)
    t=re.sub(r"\b(lecithine) \((huile de soja)\)",r'\1 \2',t);t=re.sub(r'\bethanol e(?=\d\d ?%)','ethanol ',t);t=re.sub(r'\b(sulfites)-',r'\1, ',t)
    t=re.sub(r'\b(potassium|sodium|sodique|sodee?|methyle|propyle) (?=parahydroxybenzoate)',r'\1, ',t) # une virgule oubliée
    t=re.sub(r"(?<=[a-z\d]) ?\( ?e ?-?\d{3,4}\w? ?\)",lambda m:m[0] if re.search(r'(?:colorants?|conservateurs?|azoiques?)$',t[:m.start()]) else ' , ',t) # le nom écrit devant suffit
    r=[' '.join(x.split()) for x in COUPE.split(QUANTITE.sub(' , ',t))]
    return [x for x in r if re.search('[a-z]{3}|e ?\\d{3}',x)]
# ce que le nom d'un ingrédient dit qu'il contient : un mélange de marque dont le lactose est un constituant déclaré par le fabricant (mêmes noms que dans Excipedia), un alcoolat, un mélange au sorbitol
CONTIENT={re.compile(k):v for k,v in {r'(?:cellactose|microcelac|ludipress)\b':('lactose','monohydrat'),r'.*\balcool(?:ats?|atures?|iques?)\b(?! (?:stearique|cetylique))|(?:extraits? naturels? de )?rhum\b':('ethanol',''),
 r'solution de sorbitol ?- ?sorbitane?|melange special (?:sorbitol ?- ?glycerine|glycerine ?- ?sorbitol)':('sorbitol',''),r'(?:sodium octenyl ?succinate d.amidon|octenyl ?succinate d.amidon sodique)':('amidon modifie',''),r'aspartam arome':('aspartam','')}.items()}
# les ingrédients qu'une famille désigne à coup sûr, parce que leur nom le dit (les colorants azoïques : liste officielle)
MEMBRES={re.compile(k):re.compile(v) for k,v in {r'sulfites?':r'(?:metabi|bi|di|pyro)?sulfite\b.*|anhydride sulfureux',r'phosphates?':r'(?:(?:mono|di)?hydrogeno|dihydrogeno)?phosphate\b.*',r'parahydroxybenzoates?|parabenes?':r'parahydroxybenzoate d.*',
 r'polysorbates?':r'polysorbate \d+',r'(?:sel de )?benzoates?':r'benzoate de (?:sodium|potassium)',r'(?:agents? |colorants? )*azoiques?':r'jaune orange s|rouge cochenille a|azorubine|rouge allura ac|tartrazine|noir brillant bn|amarante'}.items()}
@lru_cache(maxsize=None)
def composants(nom,contenu=''):
    """les substances d'un ingrédient, et de ce que la rubrique 6.1 écrit entre parenthèses après lui ; un nom interminable est une phrase mal découpée, pas un ingrédient, sauf la composition d'un arôme"""
    n=N(nom);l=[noyau(x) for x in [n,*(morceaux(nom) if len(nom)<250 or n.startswith("composition de l'arome") else []),*morceaux(contenu)]]
    return frozenset(l+[v for x in [n,*morceaux(nom),*morceaux(contenu)] for k,v in CONTIENT.items() if k.match(x)]+[('soja','')]*bool(re.search(r'\bsoja\b',n+' '+N(contenu))))
def contenus(r61,noms):
    """{ingrédient: ce que la rubrique 6.1 écrit entre parenthèses juste après son nom} : « microgranules neutres (saccharose et amidon de maïs) »"""
    t=N(' ; '.join(recoller(r61 or [])));r={}
    for x in noms:
        for m in re.finditer(r'(?:^|[;,:.(*·•]|\bet) ?'+re.escape(N(x))+r'\*? ?\(',t):
            i=m.end();p=1
            while i<len(t) and p and i-m.end()<400: p+={'(':1,')':-1}.get(t[i],0);i+=1
            if not p: r[x]=r.get(x,'')+' ; '+t[m.end():i-1]
    return r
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
SUJET=re.compile(r"\b(?:ce|cette|chaque|l'arome de ce) (?:medicament|produit|specialite|solution|vaccin|arome|comprime|gelule|capsule|flacon|sachet|ampoule|seringue|dose|creme|gel|sirop|collyre|suspension|pommade|emulsion|pastille|gomme|preparation|patch|dispositif|formulation|poudre|ml)\b|^un arome$")
def presence(p,marque,doses):
    """ce que cette phrase de la rubrique 4.4 dit du contenu du médicament : « ce médicament contient du lactose et peut … » → « du lactose »"""
    if m:=re.match(r"(.{3,120}?), un des (?:constituants|composants|excipients) de "+re.escape(marque),p): return m[1]
    if m:=re.search(r"en raison de la presence (d[eu'].{3,80}?)(?:,| ce medicament| \w+ est\b|$)",p): return m[1]
    if m:=re.search(r"quantites? (d[eu'][^,]{3,60}?) contenue?s? dans ce medicament",p): return m[1]
    if not (m:=re.match(r'(.{0,160}?)\b(?:contien(?:t|nent)|contenant)\b(.*)',p)) or m[1].endswith('ne ') or re.match(r' (?:pas|ni|aucun|moins de 1 mmol)\b',m[2]): return
    s=m[1].strip()
    if not SUJET.search(s) and not re.search(r'(?<![a-z])'+re.escape(marque)+r'(?![a-z])',s) or re.search(r'\b(?:si|autres?|aliments?|association|avec|medicaments|produits|specialites|nombreu(?:x|ses))\b',s): return
    d={zero(x) for x in re.findall(r'(\d[\d.]*) ?(?:mg|microgrammes?|ug)\b',s.replace(',','.'))}
    if d and doses and not d&doses: return
    return re.split(r"\b(?:qui|que|(?:et |pouvant |peut |peuvent )?(?:provoque|entraine|cause)\w*|et peut|peut|peuvent|pouvant|susceptibles?|dont|donc|car|ce qui|il|elle|ne|sans|chez|en cas|equivalent|equivalant|pour (?:les|des))\b",m[2])[0]
def declaration(r2,r44=(),nom=''):
    """(ce que le document déclare à effet notoire, ce qu'il déclare pour un autre dosage) : rubrique 2, puis rubrique 4.4 si elle a ce titre"""
    l=[N(x) for x in recoller(r2 or [])];garde=[];autres=[];doses=nombres(nom);dans=hors=False
    marque=(re.findall(r"[^\s,;]+",N(nom)) or ['?'])[0];seule=sum(bool(ANNONCE.search(x)) for x in l)<2
    for x in l:
        if m:=ANNONCE.search(x):
            dans=not NEANT.search(x[:m.start()]);x=x[m.end():]
            if seule: hors=False # une seule annonce, après la liste des dosages : elle vaut pour tous
        elif x.startswith(marque) and len(x)<120 and '..' not in x and not re.search(r'contien|:',x) and re.search(FORMES,x) and (n:=re.findall(r'(?<![\d.])(\d[\d.]*) ?'+UNITE,re.sub(r'(?<=\d) (?=\d{3}\b)','',x.replace(',','.')))):
            hors=bool(doses) and not {zero(i) for i in n}&doses;continue # « ZYPREXA 5 mg comprimés » : ce qui suit concerne ce dosage
        if not dans:
            if re.match(r"allergenes? contenus? dans [^:]{0,40}:",x): garde.append(x) # écrit après « liste complète des excipients »
            continue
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
        r+=[q for p in phrases([x]) if (q:=presence(p,marque,doses))]
        if dans: r+=[p for p in phrases([x]) if not avis(p) and (m or len(p.split())<5 or re.search(r'\b(?:ce medicament|chaque [a-z -]+|'+re.escape(marque)+r'[^.]{0,60}) contien',p))]
    return r,autres
# un élément ou une famille, pas un ingrédient : la composition ne dit pas lequel est visé
FAMILLE=re.compile(r"(?:essentiellement )?(?:sans )?(?:sodium|potassium|calcium|magnesium|aluminium)|sulfites?|phosphates?|phenylalanine|parfums?|aromes?|parahydroxybenzoates?|parabenes?|benzoates?|sucres?|amidons?|gluten|huiles? essentielles?|colorants?(?: azoiques?)?|(?:agents? )?azoiques?|alcools?")
# des mots de tous les documents, pas des substances : « 20 mg gélules » ou « Eau pour injection » dans une composition mal découpée
BANAL=re.compile(r"(?:\W|\d|\b(?:comprimes?|pellicules?|gelules?|capsules?|molles?|sachets?|flacons?|solutions?|suspensions?|poudres?|gels?|nettoyant|cremes?|sirop|injections?|injectable|perfusion|preparations?|doses?|dosage|composants?|composition|excipients?|voir|rubriques?|ui|fix|ml|mg|g|l|cent|pour|eau|noyau|pelliculage|enrobage|enveloppe|encre|total|ce|medicament|adulte|orale?|buvable|de|du|la|le|et|a|environ|contenu|corps|tete|traces?|reconstituee?|solvant|rincage|ph|qsp|actif|active|lyophilisat|proteines|colle|mais)\b|croscarmellose|glycolate d'amidon)+")
def signaler(phrases,noms,actifs=(),contenu={}):
    """(ingrédients de la composition que ces phrases déclarent, [(raison, texte)] de ce qui reste)"""
    act=[N(a) for a in actifs];actif=lambda b:any(a==b or a.startswith(b+' ') for a in act) # la substance qui soigne, citée au passage, n'est pas un excipient
    C={x:frozenset(y for y in composants(x,contenu.get(x,'')) if not BANAL.fullmatch(y[0]) and not actif(y[0]) and (not FAMILLE.fullmatch(y[0]) or y==noyau(N(x)))) for x in noms};note=set();reste=[];connus={b for c in C.values() for b,_ in c}
    eau=lambda f:'' if re.match('(?:mono|di|tri|tetra|penta|hexa|hepta|dodeca)?hydrat|anhydr',f) else f # avec ou sans eau, c'est la même substance
    for p in phrases:
        vus=set();familles=[]
        for x in morceaux(p)+['soja']*bool(re.search(r'\bsoja\b',N(p))): # le soja déclaré vaut pour tout ingrédient au soja
            b,f=noyau(x);f=eau(f)
            if b.startswith('arome') and b not in connus: # « arôme de menthe verte » : le seul arôme menthe de la composition
                l=[k for k in connus if k.startswith('arome ') and k.replace(' de ',' ').split()[1:2]==b.replace(' de ',' ').split()[1:2]]
                if len(l)==1: b=l[0]
            if m:=next((v for k,v in MEMBRES.items() if k.fullmatch(b)),None): familles.append((b,m))
            if b not in connus:
                if not m and b!='soja': reste.append(('famille' if FAMILLE.fullmatch(b) else 'pas dans la composition',b))
                continue
            q=[(n,{eau(g) for a,g in c if a==b}) for n,c in C.items() if any(a==b for a,_ in c)]
            l=[n for n,g in q if f in g] if f else [n for n,_ in q]
            l=l or [n for n,g in q if '' in g] or [n for n,_ in q]*(len(q)==1)
            if l: note|=set(l);vus.add(b)
            else: reste.append(('autre forme',f'{b} {f}'))
        for b,m in familles: # « sulfites » : ceux de la composition, sauf si la phrase les a déjà nommés
            l={n for n,c in C.items() if any(m.fullmatch(a) for a,_ in c)}
            if any(m.fullmatch(v) for v in vus): continue
            if l: note|=l
            elif b not in connus: reste.append(('famille',b))
    ricin=[n for n,c in C.items() if any(re.fullmatch('huile de ricin(?: hydrogenee)?',a) for a,_ in c)]
    if len(ricin)==1 and any(b.startswith('huile de ricin') and re.fullmatch('huile de ricin(?: hydrogenee)?',b) for _,b in reste): note|=set(ricin) # hydrogénée d'un côté et pas de l'autre : la seule huile de ricin de la composition, c'est elle
    return sorted(note),reste
# ce que la fiche écrit quand le document signale une substance qu'on ne retrouve pas dans la composition affichée : liste fermée, le reste n'est pas montré.
# Laissés de côté exprès : sodium, potassium, calcium, magnésium, phosphates (un élément, pas un ingrédient, et presque toutes les boîtes en ont) ; maltodextrine (citée pour expliquer le glucose).
AUSSI={re.compile(k):v for k,v in {r'glucose(?: liquide)?|glucose hydrogene':'glucose','glucose derive du mais':'glucose dérivé du maïs','lactose':'lactose','saccharose':'saccharose','fructose':'fructose','galactose':'galactose','sorbitol':'sorbitol','isomalt':'isomalt','maltitol':'maltitol','mannitol':'mannitol','xylitol':'xylitol',r'sucre inverti':'sucre inverti',
 'aspartam':'aspartam',r'(?:l-)?phenylalanine':'phénylalanine',r'(?:gluten|.*\bteneur en gluten)':'gluten','amidon de ble':'amidon de blé',r'(?:huile |proteines? |lecithine )(?:de )?soja|soja':'soja',r"huile d.arachide":"huile d’arachide",r'huile de ricin(?: hydrogenee)?':'huile de ricin','lecithine':'lécithine',r'proteines? (?:de|du) lait(?: de vache)?':'protéines de lait',
 r'(?:\w+ )?sulfites?':'sulfites','anhydride sulfureux':'anhydride sulfureux (un sulfite)',r'(?:meta)?bisulfite de (?:sodium|potassium)|sulfite (?:de sodium|d.ammonium)':'sulfites','ethanol':'alcool (éthanol)','alcool benzylique':'alcool benzylique','propyleneglycol':'propylène glycol',
 'chlorure de benzalkonium':'chlorure de benzalkonium','acide benzoique':'acide benzoïque','benzoate de sodium':'benzoate de sodium',r'benzoates?|sel de benzoate':'benzoates',r'parahydroxybenzoates?|parahydroxybenzoate d.*':'parahydroxybenzoates (parabènes)','butylhydroxytoluene':'butylhydroxytoluène','butylhydroxyanisole':'butylhydroxyanisole',
 'tartrazine':'tartrazine','jaune orange s':'jaune orangé S','rouge allura ac':'rouge allura AC','rouge cochenille a':'rouge cochenille A','azorubine':'azorubine',r'(?:agents? |colorants? )*azoiques?':'un colorant azoïque','derives terpeniques':'dérivés terpéniques',r'(?:hydroxypropylbeta|.*cyclo)dextrine|hydroxypropylbetadex':'cyclodextrine','alcool cetostearylique':'alcool cétostéarylique','laurilsulfate de sodium':'laurilsulfate de sodium',
 r'(?:d-)?limonene':'limonène',r'linalo+l':'linalol','eugenol':'eugénol','isoeugenol':'isoeugénol','geraniol':'géraniol','citral':'citral','coumarine':'coumarine','citronellol':'citronellol','farnesol':'farnésol','cinnamal':'cinnamal','hydroxycitronellal':'hydroxycitronellal','benzoate de benzyle':'benzoate de benzyle',r'alcool cinnami?(?:que|ylique)':'alcool cinnamique'}.items()}
# la suite d'une mise en garde parle des patients, pas du contenu : « du lactose : les patients présentant une intolérance au galactose… »
PATIENTS=re.compile(r"\b(?:(?:les |des |chez les )?(?:patient|malade|personne|sujet|nourrisson|enfant)\w*|intoleran\w+|malabsorption|syndrome|deficit|maladies? (?:hereditaire|coeliaque)\w*|allergi\w+|autres medicaments|en cas d)")
# ce mot dans un ingrédient déjà surligné dit la même chose que nous
DEJA={'glucose dérivé du maïs':'glucose derive du mais','huile de ricin':'ricin','huile d’arachide':'arachide','cyclodextrine':'cyclodextrine|betadex','alcool (éthanol)':'ethanol|alcoola','un colorant azoïque':'jaune orange|tartrazine|allura|cochenille|azorubine','lécithine':'lecithine'}
def aussi(phrases,reste,note=(),actifs=()):
    """ce que le document signale sans qu'on puisse le montrer du doigt dans la composition affichée, dans l'ordre du document"""
    oublies={b.split(' sod')[0] if r=='autre forme' else b for r,b in reste};act=[N(a) for a in actifs];l=[]
    for p in phrases:
        p=PATIENTS.split(N(p))[0]
        if re.search(r"\b(?:ne contient (?:pas|ni|aucun)|exempte?|depourvue?|sans (?:gluten|sucre|lactose))\b",p): continue
        for x in morceaux(p):
            b=noyau(x)[0]
            if b not in oublies or any(a==b or a.startswith(b+' ') for a in act): continue
            for k,v in AUSSI.items():
                if k.fullmatch(b):
                    if v=='gluten' and re.search(r'(?:tres faible|faible|traces?|au plus|moins de|jusqu.a)\b[^,;]*\bgluten|gluten\b.{0,30}\btraces?\b',p): v='gluten en très faible quantité'
                    if v not in l: l.append(v)
                    break
    if 'gluten en très faible quantité' in l and 'gluten' in l: l.remove('gluten')
    vus=' ; '.join(x for x in map(N,note) if not x.startswith('stearate'));azo=[v for v in l if re.search(DEJA['un colorant azoïque'],N(v))]
    return [v for v in l if not re.search(r'\b(?:'+DEJA.get(v,re.escape(N(v.split(' (')[0])))+')',vus) and not (v=='un colorant azoïque' and azo) and not (v=='lécithine' and ('soja' in l or 'soja' in vus))]
def couper(l):
    """(rubrique 2, au besoin jusqu'à la 4 si le titre de la 3 manque ; rubriques 4.4 et 6.1) parmi les lignes d'un document ; None si on ne trouve pas ses titres"""
    n=[N(x) for x in l];ou=lambda r,a=-1:next((i for i,x in enumerate(n) if i>a and re.match(r,x)),None)
    def entre(d,f): return l[a:b] if (a:=ou(d)) is not None and (b:=ou(f,a)) is not None else None
    r2=r'2\s*[.,]?\s*composition qual'
    return entre(r2,r'3\s*[.,]?\s*forme pharm') or entre(r2,r'4\s*[.,]?\s*(?:donnees|informations) clin'),entre(r'4\.4',r'4\.5'),entre(r'6\.1',r'6\.2')
def rubriques(c,docs):
    """les rubriques 2, 4.4 et 6.1 du document de cette boîte ; celles d'un PDF sont gardées dans donnees/blocs/"""
    import extraire as X
    if c in docs:
        from excipedia.parsing import html_en_lignes
        return couper([X.c1(x).strip() for x in html_en_lignes(X.page(c,docs))])
    import ema,pdf,json,os
    if c not in ema.index(): return None,None,None
    f=ema.index()[c][2];q=ema.T.D/'blocs'/f'{f.parent.name}-{f.stem}-{c}-notoires2-v{ema.version(f)}.json'
    if q.exists(): return json.load(open(q))
    n=ema.numero(c)
    if n is None: return None,None,None
    r=couper([x for x in pdf.DEBUT_RCP.split(pdf.texte(f))[n+1].split('\n') if x.strip()])
    q.parent.mkdir(parents=True,exist_ok=True);t=q.with_suffix(f'.{os.getpid()}.tmp');json.dump(r,open(t,'w'),ensure_ascii=False);t.rename(q);return r
def note(c,docs,nom,noms,actifs=()):
    """(ingrédients à signaler, ce qui est mis de côté, phrases lues) pour une boîte"""
    r2,r44,r61=rubriques(c,docs);p,autres=declaration(r2,r44,nom);n,reste=signaler(p,noms,actifs,contenus(r61,noms))
    return n,reste+[('autre dosage',x) for x in autres if not p],p
