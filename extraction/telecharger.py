# Télécharge les documents officiels qui manquent à Excipedia, dans donnees/ (hors de GitHub). Reprend là où il s'est arrêté.
# Usage : python extraction/telecharger.py <dossier Excipedia> ansm|modifies|ema [compter]
# ansm : médicaments sans aucun document. modifies : ceux dont l'ANSM annonce une autre version que la nôtre (l'ancienne est gardée).
# ANSM : donnees/rcp/<cis>/<sha256 abrégé>.html, vérifié par l'empreinte annoncée. EMA : donnees/ema/<code>/<date>.pdf.
import csv,sys,json,hashlib,time
from pathlib import Path
import requests
R=Path(sys.argv[1]);sys.path.insert(0,str(R))
from excipedia.ressources import Telechargeur
from excipedia.assets.ema import rcp_fr_par_code,chemin_pdf
D=Path(__file__).parent.parent/'donnees'
import jeu
E=jeu.dernier(R)
lire=lambda n:csv.DictReader(open(E/n/'data.csv'))
PREMIERS=('DOLIPRANE','KARDEGIC')
def index_ema(): return max([f for d in(R/'data/brut/ema/documents',D/'index-ema') for f in d.glob('[0-9]*.json')],key=lambda f:f.name)
def vendus():
    v={l['cis'] for l in lire('presentation') if l['statut_commercialisation']=='COMMERCIALISEE' and l['statut']=='ACTIVE'}
    return {l['cis']:l for l in lire('specialite') if l['statut_amm']=='ACTIVE' and l['cis'] in v}
def liste(source):
    """[(nom, url, chemin, sha256 attendu ou None)], les plus attendus d'abord"""
    sp=vendus();rcp={d['cis']:d for d in lire('document') if d['type']=='rcp'}
    if source=='ansm':
        l=[(sp[c]['denomination'],d['url'],D/'rcp'/c/(d['sha256'][:16]+'.html'),d['sha256']) for c,d in rcp.items() if c in sp and not (R/'data/brut/rcp'/c).is_dir()]
    elif source=='modifies':
        a=lambda c:{f.stem for d in(R/'data/brut/rcp'/c,D/'rcp'/c) for f in d.glob('*.html')};l=[]
        for c,d in rcp.items():
            if c in sp and (v:=a(c)) and d['sha256'][:16] not in v: l.append((sp[c]['denomination'],d['url'],D/'rcp'/c/(d['sha256'][:16]+'.html'),d['sha256']))
    else:
        fr=rcp_fr_par_code(json.load(open(index_ema())));l=[]
        for c in {s['code_ema']:s for x,s in sp.items() if x not in rcp and s['code_ema'] in fr}.items():
            k,s=c;p=chemin_pdf(D/'ema',k,fr[k]['date_maj'])
            if not (R/'data/brut/ema/rcp'/p.parent.name).is_dir(): l.append((s['denomination'],fr[k]['url'],p,None))
    return sorted(l,key=lambda x:(not x[0].startswith(PREMIERS),x[0]))
def prendre(l,pause):
    """télécharge les documents d'une liste() qui ne sont pas déjà là, et rend les échecs"""
    t=Telechargeur(pause_secondes=pause);t._obtenir_session().headers['User-Agent']='rcp-fetcher/0.1';n=o=0;suite=0;echecs=[];t0=time.time()
    for i,(nom,url,p,sha) in enumerate(l,1):
        if p.exists(): continue
        try:
            b=t.telecharger(url)
            if sha is None and not b.startswith(b'%PDF'): raise ValueError('pas un PDF')
            if sha and hashlib.sha256(b).hexdigest()!=sha: raise ValueError('empreinte différente')
            p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix('.tmp');q.write_bytes(b);q.rename(p);n+=1;o+=len(b);suite=0
        except (requests.RequestException,ValueError) as e:
            echecs.append([nom,url,str(e)[:120]]);suite+=isinstance(e,requests.RequestException)
            if suite>=10: print('ARRÊT : 10 erreurs réseau de suite');echecs+=[[x[0],x[1],'pas tenté'] for x in l[i:] if not x[2].exists()];break
        if i%100==0: print(i,'/',len(l),o//10**6,'Mo',len(echecs),'échecs',round(time.time()-t0),'s',flush=True)
    print('FINI',n,'téléchargés',o//10**6,'Mo',len(echecs),'échecs',flush=True);return echecs
if __name__=='__main__' and len(sys.argv)>2:
    source=sys.argv[2];l=liste(source);print(len(l),'documents',flush=True)
    if 'compter' in sys.argv: sys.exit()
    D.mkdir(exist_ok=True);json.dump(prendre(l,1 if source!='ema' else 3),open(D/f'echecs-{source}.json','w'),ensure_ascii=False,indent=1)
