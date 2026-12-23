# Nettoie un effet extrait et cherche son équivalent en mots simples dans mots.txt. Rien n'est deviné :
# un terme absent du dictionnaire garde son nom officiel, une phrase qui n'est pas un effet est mise de côté.
import re,unicodedata
from pathlib import Path
def N(t):
    t=unicodedata.normalize('NFD',t.lower().replace('œ','oe').replace('’',"'"));return ' '.join(''.join(c for c in t if not unicodedata.combining(c)).split())
def lire():
    d={}
    for i,l in enumerate(open(Path(__file__).parent/'mots.txt'),1):
        if not l.strip() or l[0]=='#': continue
        ks,v=l.rstrip('\n').split('|')
        for k in ks.split(' ; '):
            k=k.strip();assert k==N(k),(i,k);assert k not in d,('en double',i,k);d[k]=v.strip()
    return d
VOIR=r"\s*[,;]?\s*[(\[]?\s*(?:voir|cf\.?)\s+(?:aussi\s+|également\s+)?(?:les?\s+|la\s+)?(?:rubriques?|sections?|paragraphes?|ci-dessous|ci-dessus|«)[^()\]]*[)\]]?"
def propre(t):
    t=re.sub(VOIR,'',t,flags=re.I);t=re.sub(r'(?<=\w) ?/ ?(?=[A-Za-zÀ-ÿ]{4})','/',t);t=re.sub(r'^\s*/\s*','',t);t=re.sub(r' \)',')',t);t=re.sub(r'\s*[*§†‡║#¹²³]+(?:\s?\d)?','',t);t=re.sub(r'(?<=[A-Z]{2})\d{1,2}$','',t.replace('ϯ',''));t=re.sub(r'(?<=[a-zé)])\s?\d{1,2}(?:,\s?\d{1,2})*$','',t)
    t=re.sub(r'^\s*(?:fréquence )?(?:inconnue?|indéterminée?)\s*:\s*|^(?:cas exceptionnels? de|cas de|cas d’|cas d\')\s*','',t,flags=re.I);t=re.sub(r"\s+",' ',t).strip(' .:;,-–·•');t=re.sub(r'\(\s*\)','',t).strip()
    if t.count('(')>t.count(')'): t+=')'
    return t
# titres, consignes et phrases rédigées qui ne sont pas des effets
REJET=re.compile(r"^(?:\d|(?:tres |peu )?frequente?s?$|(?:tres )?rares?$|indeterminee?$|generalement|qu'il |lors d'une exposition|mais |meme |voire |un traitement|s'imposent|prurigineuse|anaphylactique ou|abus$|procedure|en particulier|pouvant|eventuellement|reversibles?\b|possibilite|depuis|evenements? presentant|muscles? squelettiques?$|tension$|pathologies?|actes?\b|empoisonnement|interrompre|voir\b|arret du traitement|dans |chez |les? (?:patients|cas|effets|frequence|plus)|en cas|si |une? surveillance|il |ce |cet|ces |rares? notifications|cas (?:isoles|rares)|tres rares? cas|par exemple|etc|autres?$|n=|frequence(?! (?:cardiaque|respiratoire|urinaire|des (?:mictions|selles)))|classe|remarque)|effets? (?:indesirables?|secondaires?) (?:au cours|observes|rapportes)|essais? cliniques?|etudes? |plus amples|\brapportee?s?\b|\bobservee?s?\b|\bnotifi|traitement (?:doit|par)|posologie|devra |doit etre|verification|occurrences|\bmg\b|commercialisation")
def rejeter(t): n=N(t);return len(n)<4 or len(n)>150 or bool(REJET.search(n)) or (t.isupper() and len(t)>12) or t.count('(')!=t.count(')')
def decoller(t,brut,simple):
    """sépare les effets que le document colle, soit par une majuscule (« DiabèteExacerbation »), soit autour d'un appel de note (« somnolence4maux de tête »).
    Renvoie la liste des effets, ou None si la coupe n'est pas sûre."""
    l=[x.strip(' ϯ*,') for x in re.split(r'(?<=[a-zéèϯ*])\s?(?<![a-z] )(?=[A-ZÉ][a-zéè]{3})',t)] if re.search(r'[a-zéè][A-ZÉ][a-zéè]{3}|[ϯ*]\s?[A-Z]',t) else [t]
    if len(l)>1: return l
    c=re.sub(r'[^a-z0-9]','',N(t))
    if len(c)<6 or c in brut: return l
    m=re.search(r'(\d*)'.join(c),brut)
    if not m: return l
    pos=[i+1 for i,g in enumerate(m.groups()) if g];r=[];d=n=0
    for i,x in enumerate(t):
        if re.match('[a-z0-9]',N(x) or ' '): n+=len(re.sub(r'[^a-z0-9]','',N(x)))
        if n in pos: r.append(t[d:i+1].strip(' ,'));d=i+1;pos.remove(n)
    r=[x for x in r+[t[d:].strip(' ,')] if x]
    return r if all(simple(x) for x in r) else None
TETE=re.compile(r"\s*(?:,\s*)?\b(?:tels? que|telles? que|y compris|incluant|notamment|comprenant|dont|par exemple|comme|de type|a type de|avec ou sans)\b.*$")
def variantes(t):
    n=N(t);yield n
    s=N(re.sub(r'\s*\([^()]*(?:\([^()]*\)[^()]*)*\)','',t)).strip(' ,:');yield s
    for m in re.finditer(r'\(([^()]*)\)',n):
        if n.endswith(m.group()): yield m.group(1)
    h=TETE.sub('',s).strip(' ,:');yield h
    for x in(s,h):
        yield re.sub(r'^(?:une?|des|de la|du|les?|la|l\')\s*','',x)
        yield re.sub(r'\s+(?:transitoires?|reversibles?|asymptomatiques?|legeres?|legers?|moderee?s?|severes?|graves?)$','',x)
def sing(x): return ' '.join(re.sub(r'(?<=[a-z]{3})(?:s|x)$','',w) for w in x.split())
GRAVE1=re.compile(r'\b(?:severes?|graves?|mortelles?|mortels?|fatale?s?|fulminante?s?|pronostic vital)\b')
GRAVE2=re.compile(r'stevens|lyell|necrolyse|necros|choc|anaphyla|aplasi|agranulocyt|insuffisance (?:renale|hepat)|infarctus|perforation|hemorragi|tachycardie ventric|torsade|etats? de mal|angio-?oedeme|oedeme (?:de quincke|pulmonaire)')
class Dico:
    def __init__(s): s.d=lire();s.s={sing(k):v for k,v in s.d.items()}
    def simple(s,t):
        n=N(t)
        for v in variantes(t):
            r=s.d.get(v) or (s.s.get(sing(v)) if len(v)>3 else None)
            # la traduction ne doit jamais adoucir : ce que le terme officiel dit de grave, et que le terme de base ne dit pas, est gardé
            if r:
                if v==n or sing(v)==sing(n): return r
                if 'suicid' in n and 'suicid' not in v: return r+', parfois avec idées de suicide'
                if re.search('grave|urgence',r): return r
                tete=N(TETE.sub('',re.sub(r'\s*\(.*','',n)))
                if GRAVE1.search(tete) and not GRAVE1.search(v): return r+', forme grave'
                if (GRAVE1.search(n) and not GRAVE1.search(v)) or (GRAVE2.search(n) and not GRAVE2.search(v)): return r+', parfois grave'
                return r
