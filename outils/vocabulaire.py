# Les noms d'effets déjà lus dans les documents, et le ou les organes sous lesquels ces documents les rangent → extraction/vocabulaire.json
# Usage : python outils/vocabulaire.py. Un nom compte s'il est écrit par 5 marques au moins ; un organe, s'il a au moins un quart de ces marques.
import json,sys,re
from pathlib import Path
from collections import defaultdict,Counter
R=Path(__file__).parent.parent;M=R/'site/marques';V=defaultdict(lambda:defaultdict(set))
import unicodedata
def cle(t):
    t=''.join(c for c in unicodedata.normalize('NFKD',t.lower().replace('œ','oe')) if not unicodedata.combining(c));return ' '.join(re.findall('[a-z0-9]+',re.sub(r'\([^()]*\)',' ',t)))
if __name__=='__main__':
    for f in M.glob('[0-9]*.json'):
        d=json.loads(f.read_text())
        if 'main' in d: continue
        for e in d['effets']: V[cle(e[3])][e[0]].add(d['n'])
    r={}
    for k,o in V.items():
        n=len(set().union(*o.values()))
        if n>=5 and len(k)>3: r[k]=sorted(z for z,m in o.items() if len(m)>=max(3,n/4))
    (R/'extraction/vocabulaire.json').write_text(json.dumps({k:v for k,v in sorted(r.items()) if v},ensure_ascii=False,indent=0));print(len(r))
