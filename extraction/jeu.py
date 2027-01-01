# Le jeu officiel de l'ANSM (data.gouv.fr) : trouver le plus récent sur l'ordinateur, ou télécharger le dernier paru.
# Usage : python extraction/jeu.py <dossier Excipedia>   → donnees/ansm/<version>/ et donnees/jeu.json ; ne touche pas au dossier Excipedia
# Si le jeu n'est plus publié (404 ou 410), on garde le dernier connu et donnees/jeu.json le dit. Toute autre erreur arrête tout.
import sys,json,shutil,zipfile,requests
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'donnees'
def presents(R): return sorted([p for d in(Path(R)/'data/brut/ansm',D/'ansm') for p in d.glob('[0-9]*/extrait')],key=lambda p:p.parent.name)
def dernier(R):
    l=presents(R)
    if not l: raise SystemExit(f"Aucun jeu de l'ANSM dans {R} ni dans {D}")
    return l[-1]
def annonce(t,url):
    """ce que data.gouv.fr dit du jeu, ou None s'il n'y est plus"""
    try: return json.loads(t.telecharger(url))
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code in(404,410): return None
        raise
def noter(R,absent): (D/'jeu.json').write_text(json.dumps({'version':dernier(R).parent.name,'absent':absent}))
if __name__=='__main__':
    R=Path(sys.argv[1]);sys.path.insert(0,str(R))
    from excipedia.ressources import Telechargeur
    from excipedia.assets.extraction import URL_API_JEU_ANSM,choisir_zip,nom_version,sha1_de,problemes_de_format
    t=Telechargeur(delai_max_secondes=60);t._obtenir_session().headers['User-Agent']='rcp-fetcher/0.1'
    a=annonce(t,URL_API_JEU_ANSM)
    if a is None: noter(R,True);print("le jeu n'est plus sur data.gouv.fr, on garde :",dernier(R).parent.name);sys.exit()
    z=choisir_zip(a);v=nom_version(z)
    if v in [p.parent.name for p in presents(R)]: noter(R,False);print('déjà là :',v);sys.exit()
    b=t.telecharger(z['url'])
    if sha1_de(b)!=z['checksum']['value']: raise SystemExit("empreinte différente de celle annoncée : rien n'est gardé")
    tmp=D/'ansm'/('tmp-'+v);shutil.rmtree(tmp,ignore_errors=True);tmp.mkdir(parents=True)
    (tmp/'datapackage.zip').write_bytes(b)
    with zipfile.ZipFile(tmp/'datapackage.zip') as a: a.extractall(tmp/'extrait')
    pb=problemes_de_format(tmp/'extrait')
    if pb: raise SystemExit("format changé, jeu laissé de côté dans "+str(tmp)+" : "+' ; '.join(pb))
    tmp.rename(D/'ansm'/v);noter(R,False);print('téléchargé :',v,len(b)//10**6,'Mo')
