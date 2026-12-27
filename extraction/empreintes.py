# Empreinte du document officiel de chaque médicament, et des trois rubriques que l'on y lit : usages (4.1), effets (4.8), composition (6.1).
# Usage : python extraction/empreintes.py <dossier Excipedia> <fichier de sortie> <fichier json : liste de cis>
# ANSM : l'empreinte annoncée par le jeu officiel, si ce document est bien celui que l'on lit. EMA : date et empreinte du PDF sur le disque. Rien si le document n'existe plus.
# Une rubrique introuvable : aucune n'est notée, et c'est alors tout le document qui compte (pipeline/comparer.py).
# Pour l'EMA, les rubriques passent par pdf.py : s'il change, refaire extraction/empreintes.json avec les mêmes documents.
import sys,json,hashlib,re
from html import unescape
from multiprocessing import Pool
import extraire as X,lot as L,ema
from excipedia.parsing import extraire_61
def net(t): return re.sub(r'[^a-z0-9<>≥≤=/|,.%]','',X.norm(t)) # ni accents, ni puces, ni espaces : seuls les mots, les chiffres et les cases comptent
def morceau(p,a,b):
    """texte d'une rubrique de l'ANSM ; les cases des tableaux sont marquées, car un effet peut changer de colonne sans changer de mots"""
    i=p.find(f'name="{a}"');j=p.find(f'name="{b}"',i)
    if i<0 or j<0: return ''
    p=re.sub(r'<(td|th|tr)\b([^>]*)>',lambda m:' | '+' '.join(re.findall(r'(?:row|col)span\W*\d+',m[2],re.I))+' ',p[i:j],flags=re.I)
    return net(unescape(re.sub(r'<[^>]*>',' ',p[p.find('>')+1:])))
def cases(o): return net(' '.join(x if g=='l' else ' '.join(f"| {q['r']},{q['c']} "+' '.join(q['l']) for r in x for q in r) for g,x in o))
def rubriques(c):
    try:
        if c in L.docs: p=X.page(c,L.docs);r=morceau(p,'RcpIndicTherap','RcpPosoAdmin'),morceau(p,'RcpEffetsIndesirables','RcpSurdosage'),net(extraire_61(p)[1])
        else: r=cases(ema.blocs(c,'4.1')),cases(ema.blocs(c,'4.8')),net(ema.excipients(c))
    except (ValueError,TypeError): return ''
    if min(map(len,r))<20: return ''
    return ''.join(f' ; {n} '+hashlib.sha256(t.encode()).hexdigest()[:12] for n,t in zip(('usages','effets','composition'),r))
def effets(c):
    """l'empreinte de la seule rubrique 4.8, qui désigne une lecture à la main : elle vaut même si la composition tient en deux mots (« Sans objet », CEFAZOLINE PANPHARMA)"""
    try: t=morceau(X.page(c,L.docs),'RcpEffetsIndesirables','RcpSurdosage') if c in L.docs else cases(ema.blocs(c,'4.8'))
    except (ValueError,TypeError): return ''
    return hashlib.sha256(t.encode()).hexdigest()[:12] if len(t)>=20 else ''
def empreinte(c):
    if c in L.docs:
        if not X.dispo(c): return None
        s=L.docs[c]['sha256'][:16];return 'ansm '+s+rubriques(c) if X.fichier(c,L.docs).stem==s else 'ansm, version annoncée pas encore téléchargée '+s
    if c in ema.index(): f=ema.index()[c][2];return f'ema {f.stem} '+hashlib.sha256(f.read_bytes()).hexdigest()[:16]+rubriques(c)
if __name__=='__main__':
    l=sorted(json.load(open(sys.argv[3])))
    with Pool() as p: json.dump(dict(zip(l,p.map(empreinte,l,chunksize=2))),open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
