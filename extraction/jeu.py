# Le jeu officiel de l'ANSM (data.gouv.fr) : trouver le plus récent sur l'ordinateur, ou télécharger le dernier paru.
# Usage : python extraction/jeu.py <dossier Excipedia>   → donnees/ansm/<version>/ ; ne touche pas au dossier Excipedia
import sys,json,shutil,zipfile
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'donnees'
def presents(R): return sorted([p for d in(Path(R)/'data/brut/ansm',D/'ansm') for p in d.glob('[0-9]*/extrait')],key=lambda p:p.parent.name)
def dernier(R):
    l=presents(R)
    if not l: raise SystemExit(f"Aucun jeu de l'ANSM dans {R} ni dans {D}")
    return l[-1]
if __name__=='__main__':
    R=Path(sys.argv[1]);sys.path.insert(0,str(R))
    from excipedia.ressources import Telechargeur
    from excipedia.assets.extraction import URL_API_JEU_ANSM,choisir_zip,nom_version,sha1_de,problemes_de_format
    t=Telechargeur(delai_max_secondes=60);t._obtenir_session().headers['User-Agent']='rcp-fetcher/0.1'
    z=choisir_zip(json.loads(t.telecharger(URL_API_JEU_ANSM)));v=nom_version(z)
    if v in [p.parent.name for p in presents(R)]: print('déjà là :',v);sys.exit()
    b=t.telecharger(z['url'])
    if sha1_de(b)!=z['checksum']['value']: raise SystemExit("empreinte différente de celle annoncée : rien n'est gardé")
    tmp=D/'ansm'/('tmp-'+v);shutil.rmtree(tmp,ignore_errors=True);tmp.mkdir(parents=True)
    (tmp/'datapackage.zip').write_bytes(b)
    with zipfile.ZipFile(tmp/'datapackage.zip') as a: a.extractall(tmp/'extrait')
    pb=problemes_de_format(tmp/'extrait')
    if pb: raise SystemExit("format changé, jeu laissé de côté dans "+str(tmp)+" : "+' ; '.join(pb))
    tmp.rename(D/'ansm'/v);print('téléchargé :',v,len(b)//10**6,'Mo')
