# Tient à jour les seuls documents dont la pipeline a besoin : ceux des substances suivies, dans leur version annoncée.
# Usage : python extraction/utiles.py <dossier Excipedia> [compter] [menage]   → donnees/utiles.json ; lancer jeu.py avant
# Demande d'abord à l'EMA son index (30 Mo), seul moyen de savoir si un de ses PDF a changé.
# menage : efface de donnees/ ce qui ne sert plus. Réservé au passage sur GitHub, dont la réserve est limitée.
import sys,os,json,shutil,hashlib
import telecharger as T,croiser
from pathlib import Path
from excipedia.assets.ema import URL_DOCUMENTS_EMA,nom_version_ema,problemes_documents
S=Path(__file__).parent;I=T.D/'index-ema'
def medicaments():
    """les médicaments vendus des substances suivies, tous ceux qui ont déjà une fiche, et toutes les marques du site"""
    suivies={l.split('#')[0].split()[0] for l in open(S/'substances.txt') if l.split('#')[0].strip()}|set(croiser.SUBSTANCES)|{m['atc'] for m in json.load(open(S.parent/'site/marques/index.json'))};sp=T.vendus()
    return {l['cis'] for l in T.lire('specialite_atc') if l['cis'] in sp and croiser.code.get(l['code_atc']) in suivies}|set(json.load(open(S/'empreintes.json')))
def listes():
    """(ANSM, EMA) : [(nom, url, chemin, sha256 ou None)] de la version annoncée, déjà là ou pas"""
    c=medicaments();rcp={d['cis']:d for d in T.lire('document') if d['type']=='rcp'};noms={s['cis']:s for s in T.lire('specialite')};a=[];e={}
    fr=T.rcp_fr_par_code(json.load(open(T.index_ema())))
    def ou(brut,ici): return brut if brut.exists() else ici
    for x in sorted(c):
        s=noms.get(x)
        if x in rcp: f=x+'/'+rcp[x]['sha256'][:16]+'.html';a.append((s['denomination'] if s else x,rcp[x]['url'],ou(T.R/'data/brut/rcp'/f,T.D/'rcp'/f),rcp[x]['sha256']))
        elif s and s['code_ema'] in fr:
            k=s['code_ema'];d=fr[k]['date_maj'];e[k]=(s['denomination'],fr[k]['url'],ou(T.chemin_pdf(T.R/'data/brut/ema/rcp',k,d),T.chemin_pdf(T.D/'ema',k,d)),None)
    return a,[e[k] for k in sorted(e)]
def index():
    t=T.Telechargeur(delai_max_secondes=90);t._obtenir_session().headers['User-Agent']='rcp-fetcher/0.1'
    b=t.telecharger(URL_DOCUMENTS_EMA);d=json.loads(b);pb=problemes_documents(d)
    if pb: raise SystemExit("index de l'EMA : "+' ; '.join(pb))
    I.mkdir(parents=True,exist_ok=True);q=I/'tmp';q.write_bytes(b);q.rename(I/(nom_version_ema(d)+'.json'))
def menage(l):
    """une ancienne version n'est effacée que si la nouvelle est arrivée"""
    if os.environ.get('GITHUB_ACTIONS')!='true': raise SystemExit('menage : seulement sur GitHub')
    garder={x[2] for x in l};n=0
    for d in(T.D/'rcp',T.D/'ema'):
        for p in d.glob('*'):
            voulus={g for g in garder if g.parent==p}
            if not voulus: shutil.rmtree(p);n+=1;continue
            if all(g.exists() for g in voulus):
                for f in p.iterdir():
                    if f not in voulus: f.unlink();n+=1
    for f in sorted(I.glob('*.json'))[:-1]: f.unlink();n+=1
    for p in(T.D/'ansm').glob('*'):
        if p!=T.E.parent: shutil.rmtree(p);n+=1
    print('ménage :',n,'éléments effacés')
if __name__=='__main__':
    if 'compter' not in sys.argv: index()
    a,e=listes();manque=[[x for x in l if not x[2].exists()] for l in(a,e)]
    print(len(a),'documents ANSM dont',len(manque[0]),'à prendre ;',len(e),'PDF EMA dont',len(manque[1]),'à prendre',flush=True)
    if 'compter' in sys.argv: sys.exit()
    echecs=T.prendre(manque[0],1)+T.prendre(manque[1],3)
    if 'menage' in sys.argv: menage(a+e)
    # la composition des fiches vient de la publication d'Excipedia
    excipients=[hashlib.sha256((T.R/'data/publication'/f).read_bytes()).hexdigest() for f in('excipients.parquet','presences.parquet')]
    versions=[T.E.parent.name]+excipients+sorted(f'{x[2].parent.name}/{x[2].name}' for x in a+e)+sorted('manque '+x[2].name for x in a+e if not x[2].exists()) # un document encore introuvable au passage suivant n'est pas du nouveau
    json.dump({'signature':hashlib.sha256('\n'.join(versions).encode()).hexdigest(),'documents':len(a+e),'echecs':echecs},open(T.D/'utiles.json','w'),ensure_ascii=False,indent=1)
