# Télécharge les documents officiels qui manquent à Excipedia, dans donnees/ (hors de GitHub). Reprend là où il s'est arrêté.
# Usage : python extraction/telecharger.py <dossier Excipedia> ansm|ema
# ANSM : donnees/rcp/<cis>/<sha256 abrégé>.html, vérifié par l'empreinte annoncée. EMA : donnees/ema/<code>/<date>.pdf.
import csv,sys,json,hashlib,time
from pathlib import Path
import requests
R=Path(sys.argv[1]);sys.path.insert(0,str(R))
from excipedia.ressources import Telechargeur
from excipedia.assets.ema import rcp_fr_par_code,chemin_pdf
D=Path(__file__).parent.parent/'donnees'
E=max((R/'data/brut/ansm').glob('*/extrait'),key=lambda p:p.parent.name)
lire=lambda n:csv.DictReader(open(E/n/'data.csv'))
PREMIERS=('DOLIPRANE','KARDEGIC')
def vendus():
    v={l['cis'] for l in lire('presentation') if l['statut_commercialisation']=='COMMERCIALISEE' and l['statut']=='ACTIVE'}
    return {l['cis']:l for l in lire('specialite') if l['statut_amm']=='ACTIVE' and l['cis'] in v}
def liste(source):
    """[(nom, url, chemin, sha256 attendu ou None)], les plus attendus d'abord"""
    sp=vendus();rcp={d['cis']:d for d in lire('document') if d['type']=='rcp'}
    if source=='ansm':
        l=[(sp[c]['denomination'],d['url'],D/'rcp'/c/(d['sha256'][:16]+'.html'),d['sha256']) for c,d in rcp.items() if c in sp and not (R/'data/brut/rcp'/c).is_dir()]
    else:
        fr=rcp_fr_par_code(json.load(open(max((R/'data/brut/ema/documents').glob('*.json')))));l=[]
        for c in {s['code_ema']:s for x,s in sp.items() if x not in rcp and s['code_ema'] in fr}.items():
            k,s=c;p=chemin_pdf(D/'ema',k,fr[k]['date_maj'])
            if not (R/'data/brut/ema/rcp'/p.parent.name).is_dir(): l.append((s['denomination'],fr[k]['url'],p,None))
    return sorted(l,key=lambda x:(not x[0].startswith(PREMIERS),x[0]))
if __name__=='__main__' and len(sys.argv)>2:
    source=sys.argv[2];l=liste(source);t=Telechargeur(pause_secondes=1 if source=='ansm' else 3)
    t._obtenir_session().headers['User-Agent']='rcp-fetcher/0.1';n=o=0;suite=0;echecs=[];t0=time.time();print(len(l),'documents',flush=True)
    for i,(nom,url,p,sha) in enumerate(l,1):
        if p.exists(): continue
        try:
            b=t.telecharger(url)
            if sha is None and not b.startswith(b'%PDF'): raise ValueError('pas un PDF')
            if sha and hashlib.sha256(b).hexdigest()!=sha: raise ValueError('empreinte différente')
            p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix('.tmp');q.write_bytes(b);q.rename(p);n+=1;o+=len(b);suite=0
        except (requests.RequestException,ValueError) as e:
            echecs.append([nom,url,str(e)[:120]]);suite+=isinstance(e,requests.RequestException)
            if suite>=10: print('ARRÊT : 10 erreurs réseau de suite');break
        if i%100==0: print(i,'/',len(l),o//10**6,'Mo',len(echecs),'échecs',round(time.time()-t0),'s',flush=True)
    D.mkdir(exist_ok=True);json.dump(echecs,open(D/f'echecs-{source}.json','w'),ensure_ascii=False,indent=1);print('FINI',n,'téléchargés',o//10**6,'Mo',len(echecs),'échecs')
