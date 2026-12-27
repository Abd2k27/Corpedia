# Corpedia (nom provisoire)

Un corps humain en 3D qui montre ce qu'un médicament soigne, les organes qu'il peut toucher et à quelle fréquence, puis ce qu'il contient.

**État : maquette.** 7 032 marques, 12 276 boîtes : tous les médicaments vendus en France, chacun avec son propre document. 11 424 boîtes ont leurs effets rangés par organe ; pour les autres, la page cite le document ou y renvoie. Dont 126 médicaments suivis de plus près : 113 fiches lues automatiquement, 5 dont les effets ont été relevés à la main dans un document rédigé en phrases (NAPROSYNE, CORDARONE, VALIUM, COLCHICINE OPOCALCIUM, CYNOMEL) et 8 entièrement écrites à la main (AMLOR, AMOXICILLINE VIATRIS, BISOPROLOL CRISTERS, LASILIX, METFORMINE EG, MOPRAL, TAHOR et VENTOLINE, solution pour nébuliseur). Ce n'est pas un avis médical, et aucun pharmacien n'a encore relu les textes.

## Lancer le site

```bash
npm install
npm run dev
```

Puis ouvrir http://localhost:4192

## Mise en ligne

À chaque envoi sur `main`, `.github/workflows/deploy-site.yml` fabrique le site et le met sur GitHub Pages. Tant que les textes ne sont pas relus, la page porte un bandeau (`#essai` dans `site/index.html`) et demande aux moteurs de recherche de ne pas l'afficher (`noindex`). Retirer les deux après la relecture.

## Ce que contient le dépôt

| Dossier | Rôle |
|---|---|
| `site/` | la page et son style (`index.html`), la navigation et les pages (`src/app.js`), la scène 3D (`src/scene.js`), les zones et les noms des pièces (`src/donnees.js`), les textes sur les organes, les maladies et l'aide (`src/textes.js`), les effets affichés (`src/effets.json`) |
| `corps/` | les corps allégés (`homme.bin`, `muscles.bin`, `femme.bin`, `musclesf.bin`) et la liste des modèles d'origine (`modeles-*.txt`) |
| `outils/` | allègement des modèles, traduction des effets en mots simples, construction du site |
| `extraction/` | lecture des effets indésirables dans les documents officiels |
| `pipeline/` | la même lecture enchaînée par Dagster, avec ses contrôles |

Refaire le corps : `npm run modeles` (télécharge environ 400 Mo), puis `npm run corps`. Les jambes de la femme se téléchargent à la main, car le site bloque les scripts : prendre `final-stl.zip` (92 Mo) sur [la page de l'université de Denver](https://digitalcommons.du.edu/visiblehuman/1) et l'extraire dans `corps/denver/stl/`. Le rangement de chaque pièce dans un organe est dans `outils/pieces.mjs`. Les noms français des pièces sont dans `outils/noms.mjs` : ils sont traduits de l'anglais et pas encore relus.

Chaque groupe existe en deux versions : une légère, chargée avec le corps (`corps/*.bin`), et une détaillée (`corps/fins/`), chargée seulement quand on regarde le groupe de près. `npm run verifier` compare les deux. Le grain fin visible de près est un rendu, pas une donnée anatomique.

## Les deux corps

- **Homme** : peau, muscles, os, vaisseaux et tube digestif de BodyParts3D. Le cerveau, le cœur, les poumons, les reins, le foie, la rate, la vessie, la prostate et les yeux viennent de HuBMAP, plus détaillé, et sont étirés à la taille de leurs équivalents. Les poumons sont ajustés à la cage thoracique et la moelle épinière est modelée le long des vertèbres.
- **Femme** : modèles féminins de HuBMAP. La peau est amincie par `outils/silhouette.mjs` pour une silhouette plus sportive : ce n'est plus la forme exacte du corps d'origine. Les organes, les os et les muscles ne changent pas. Les muscles, os, cartilages et ligaments des jambes viennent de l'université de Denver, d'après le même corps (Visible Human Female). Il était couché, jambes serrées et pieds pointés : `outils/denver.mjs` écarte les jambes et redresse les pieds pour les placer sous la peau. Quelques os du pied la dépassent encore légèrement. Au-dessus du bassin, ses muscles sont ceux de l'homme : ils suivent les os ajustés, passent devant ses organes et restent sous sa peau (`outils/muscles-femme.mjs`). Il manque le grand dorsal (absent aussi chez l'homme) et les muscles des pieds ; pour les os, la colonne, les disques, les côtes et leurs cartilages sont ceux de l'homme (BodyParts3D), ajustés par `outils/tronc.mjs` à la moelle, à l'aorte, au sacrum et au sternum de la femme. Le crâne, la mâchoire, les dents, les épaules, les bras et les mains viennent aussi de l'homme, ajustés par `outils/haut.mjs` au cerveau, aux yeux, au nez et à la peau des bras et des doigts. Ce ne sont donc pas des os de femme. La langue, la vésicule biliaire, les surrénales et les muscles des yeux sont adaptés de la même façon. L'estomac vient de BodyParts3D ; l'œsophage et les vaisseaux des membres sont modelés.
- **Nez** : cartilages et cornets de BodyParts3D, légèrement étirés pour rester sous la peau de chaque corps (la femme reçoit donc le nez du modèle masculin).
- **Thyroïde** : aucun des modèles utilisés ne la contient. `outils/thyroide.mjs` la modèle autour de la trachée de chaque corps, aux dimensions habituelles (lobes d'environ 5 cm), sans traverser la trachée, l'œsophage ni les vaisseaux. Forme à montrer à un professionnel.
- **Gencives** : aucun des modèles utilisés ne les contient. `outils/gencives.mjs` les modèle autour des dents et de l'os de chaque corps : une bande d'environ un millimètre d'épaisseur, avec un bord en vague au collet. Le palais n'est pas couvert. Forme à montrer à un dentiste.
- **Tendons de l'épaule** : BodyParts3D ne sépare pas les quatre muscles de la coiffe des rotateurs de leur tendon. `outils/coiffe.mjs` coupe le bout qui s'attache à l'humérus, sur 2 à 3 cm. Limite choisie d'après la longueur habituelle, à montrer à un professionnel. La femme reçoit ceux de l'homme, ajustés.
- Absents de BodyParts3D : le grand droit de l'abdomen, le grand dorsal, l'oblique interne, le transverse et les muscles du visage et de la mâchoire.

## Maladies et marques

`outils/chiffres.mjs` compte ce que montre la page « Corpedia en chiffres » (`#chiffres`) à chaque construction ; `tests/test_chiffres.py` recompte autrement. Seule la date de la base officielle (`BASE`) est à changer à la main quand les marques sont refaites sur une base plus récente.

`outils/maux.mjs` relie chaque marque aux maladies quand le site est construit : un usage de son document officiel (rubrique 4.1) doit citer la maladie (`v` dans `site/src/textes.js`), dans une phrase que `x` n'écarte pas (« à l'exclusion de… », « facteur de risque »…). Les produits d'examen et l'homéopathie ne sont pas reliés. Les listes suivent l'ordre alphabétique des substances : jamais un classement. Après un changement de `v` ou `x` : `npm run verifier:maladies`.

## Substances oubliées par la base officielle

Quelques boîtes n'ont qu'une substance dans la base officielle alors que leur document (rubrique 2) en cite deux. `extraction/compositions.json` donne pour elles la liste recopiée du document.

## Extraction des effets

Les scripts lisent la rubrique 4.8 des documents téléchargés par [Excipedia](https://github.com/Abd2k27/Excipedia), avec son environnement Python :

```bash
../Excipedia/.venv/bin/python extraction/extraire.py ../Excipedia
npm run effets
```

Règle : ce qui n'est pas compris est mis « de côté », jamais deviné.

### Pipeline (Dagster)

```sh
npm run pipeline           # refait toutes les fiches, les contrôle, écrit donnees/proposition/rapport.md (environ 3 min)
npm run pipeline:accepter  # après lecture du compte rendu : remplace les fiches sur l'ordinateur
npm run pipeline:voir      # le tableau de bord, sur http://127.0.0.1:3000
```

`jeu_officiel` → `documents_choisis` → `fiches_neuves` → `fiches_protegees` → `fiches_marques` → contrôles → `proposition`

- Elle ne publie rien et ne télécharge rien : elle lit le jeu ANSM le plus récent et les documents déjà présents, dans le dossier Excipedia à côté (ou variable `EXCIPEDIA`) et dans `donnees/`.
- Pour l'alimenter avant de la lancer : `.venv/bin/python extraction/jeu.py ../Excipedia` (dernier jeu paru sur data.gouv.fr, environ 20 Mo), puis `.venv/bin/python extraction/telecharger.py ../Excipedia modifies` (documents dont la version a changé ; ajouter `compter` pour seulement les compter).
- **Fiche corrigée à la main dont le document a changé** : l'ancienne fiche reste, et le compte rendu la signale à chaque passage. Seules comptent les rubriques que la fiche utilise : usages (4.1), effets (4.8), composition (6.1). `extraction/empreintes.json` retient le document et les rubriques sur lesquels repose chaque fiche ; le refaire si `extraction/pdf.py` ou `extraction/empreintes.py` change. Une fois la correction refaite, y écrire la nouvelle empreinte, donnée par le compte rendu.
- **Pages des marques** (`site/marques/`, écrites par `extraction/marques.py`) : une fiche par boîte vendue, tirée de son propre document, pour tous les médicaments vendus. Un document que l'on ne sait pas ranger par organe est cité mot pour mot s'il est court et sans tableau (`dit`), sinon la page y renvoie (`vide`) ; `aucun` : sa rubrique 4.8 ne cite rien. L'usage en deux mots vient de `extraction/usages.txt`, à relire par un pharmacien. Un tableau dont les colonnes ont été mal suivies est refusé (`nettoyer`) ; on n'affiche jamais les effets d'une autre marque. Les raisons sont dans `donnees/marques-refus.json`. Dans le compte rendu, les boîtes qui changent de la même façon sont groupées.
- Quatre contrôles arrêtent tout s'ils échouent : `corrections_appliquees`, `listes_a_la_main`, `pdf_contre_html`, `marques_completes` (plus de 5 % des pages de marques perdues). Trois avertissent : `second_lecteur` (désaccords absents de `extraction/ecarts-connus.json`), `second_lecteur_marques` (seulement les pages qui changent) et `aucune_fiche_perdue`.
- Tests : `.venv/bin/python -m unittest discover tests`.

### Passage automatique (GitHub Actions)

Le mardi et le vendredi, `.github/workflows/fiches.yml` lance `python -m pipeline.passage` :

1. `extraction/jeu.py` prend le dernier jeu de l'ANSM, `extraction/utiles.py` les documents des substances suivies dont la version a changé (ANSM et EMA). La liste des excipients vient de la dernière publication d'Excipedia.
2. Rien de nouveau : il s'arrête. Sinon, il lance la pipeline et ses contrôles.
3. Des fiches changent : elles vont dans la branche `proposition-fiches`, et un ticket « fiches » donne le compte rendu et le lien pour accepter. `main` n'est jamais touché : rien n'est mis en ligne sans accord.

- Un contrôle bloquant échoue, ou plus de 1 % des documents manquent : la tâche s'arrête, GitHub prévient par e-mail et rien n'est proposé.
- Les documents (≈ 450 Mo) restent dans le cache de GitHub Actions. S'il est perdu, ils sont redemandés lentement (≈ 50 min).
- Le code d'Excipedia utilisé est figé dans `fiches.yml` (`ref`) : le changer après une modification de ses lecteurs.
- GitHub suspend les tâches planifiées d'un dépôt public resté 60 jours sans activité : les réactiver dans l'onglet Actions.

### Fiches automatiques, étape par étape

```sh
PY=.venv/bin/python
$PY extraction/telecharger.py ../Excipedia ansm  # documents manquants de l'ANSM (HTML), puis « ema » (PDF)
$PY extraction/lot.py ../Excipedia       # choisit les documents, à partir de substances.txt
$PY extraction/fiches.py ../Excipedia    # écrit site/med/, une fiche par médicament
$PY extraction/marques.py ../Excipedia   # écrit site/marques/, une fiche par boîte vendue
$PY extraction/croiser.py ../Excipedia   # compare les PDF de l'EMA aux documents ANSM de même substance
$PY extraction/verifier.py ../Excipedia  # relit tout avec un second lecteur et compare
$PY extraction/verifier_main.py ../Excipedia  # contrôle les effets relevés à la main
```

Une seule chaîne pour deux sources : le document de l'ANSM (HTML) s'il existe, sinon celui de l'EMA (PDF en français, lu par `extraction/pdf.py`). `extraction/ema.py` rattache chaque médicament à son PDF. Ce chemin demande un environnement à part, car il faut `pdfplumber` : `python3.11 -m venv .venv && .venv/bin/pip install -r extraction/requirements.txt`, puis `PY=.venv/bin/python`. Les téléchargements vont dans `donnees/`, hors de GitHub.

Règles de lecture :
- une fréquence qui n'est pas nettement alignée avec son effet : l'effet va de côté, il n'est pas deviné ;
- plusieurs fréquences selon l'usage ou les patients : la plus élevée est retenue, et toutes sont écrites sur la fiche ;
- « Très rare, fréquence indéterminée » dans une même colonne : classé en fréquence inconnue ;
- plus de trois morceaux de tableau non rangés : le document est refusé ;
- document sans aucun chiffre de fréquence (NAPROSYNE, VALIUM) : tout est en « fréquence inconnue », même quand le texte dit « rarement ».

- `substances.txt` : substances visées, choisies à la main ; `mots.txt` : dictionnaire en mots simples ; `usages.txt` : zone visée selon le code ATC. Les deux derniers sont à relire par un pharmacien.
- `corrections.json` : corrections à la main, document sous les yeux ; « ex » y réécrit une composition mal découpée, « deplace » range un effet dans la bonne zone, « effets » y remplace toute la lecture automatique, et la fiche le dit.
- Un terme absent du dictionnaire garde son nom officiel. Un effet grave n'est jamais adouci (« parfois grave »).
- « Des cas de X ont été rapportés » : l'effet rejoint son organe si `extraction/vocabulaire.json` (noms déjà rangés ainsi par au moins 5 marques, refait par `outils/vocabulaire.py`) le connaît, et si la phrase n'exprime pas de doute. La fréquence n'est reprise que si le document la donne pour cette phrase. Ces effets ne comptent pas pour juger si une fiche est bien lue.
- Une fiche est refusée si la substance n'est pas celle de la composition, si trop peu d'effets ou trop de phrases mal rangées sont lus, ou si les indications, la substance ou les excipients manquent. Le document suivant de la même substance est alors essayé.
- Couverture visée une fois les téléchargements finis : 2 478 des 2 564 compositions vendues en France. Seules celles de `substances.txt` ont une fiche aujourd'hui.

### Fiches écrites à la main

Ajouter un médicament :

1. ajouter son code CIS dans la table `M` de `outils/effets.mjs`, puis lancer `npm run effets` : la commande liste les termes qui n'ont pas encore de mots simples et s'arrête en erreur tant qu'il en reste ;
2. comparer la liste au document officiel (`extraction/source.py`) et noter les phrases mal coupées ou oubliées dans `extraction/corrections.json` ;
3. écrire « Ce qu'il soigne » et la composition dans `site/src/medicaments.js`.

Résultats au 23 décembre 2026 : 19 médicaments sur 20 lisibles ; sur 8 685 documents, 80,6 % passent les critères automatiques (au moins 3 organes, et une fréquence pour au moins 80 % des effets).

## Reste à faire

- Envoyer la fiche de relecture à un pharmacien : `npm run relecture` fabrique `relecture/Corpedia - fiche de relecture.docx` depuis les textes du site.
- Règle des fiches maladies et des textes de la page « Le corps » : ne rien écrire qui ne soit pas clairement écrit dans la page d'ameli citée, surtout les conseils d'urgence. Seule la note sur le corps en 3D (`note`) peut parler du modèle.
- Faire relire `site/src/textes.js` par un professionnel de santé : les maladies et les organes sont résumés à partir des pages de l'Assurance maladie (ameli.fr) citées sur le site.
- Faire relire les mots simples et les résumés « Ce qu'il soigne » par un pharmacien. Ces résumés, écrits à la main d'après les rubriques 4.1 et 5.1, sont dans `site/src/medicaments.js`.
- Vérifier les conditions d'usage des termes MedDRA.
- Trier les phrases mises de côté, avec validation humaine.
- Ajouter une zone pour les hormones, les tumeurs et les blessures (SOLUPRED, XANAX, DEROXAT, MINIDRIL et la sertraline en ont besoin).
- Élargir au-delà des groupes de génériques (DOLIPRANE et KARDEGIC manquent).
- Corps de la femme : trouver un vrai squelette féminin et les muscles du haut du corps sous licence libre.
- Faire relire le nom et la place des pièces 3D par un anatomiste, surtout l'intérieur des oreilles : sa position dans la tête et la limite entre la cochlée et les canaux de l'équilibre ont été choisies à l'œil.
- Tester sur un vrai téléphone, Safari et Firefox.

## Sources

- Médicaments : résumés des caractéristiques du produit, ANSM.
- Corps de l'homme : BodyParts3D, © The Database Center for Life Science licensed under [CC Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/deed.fr).
- Jambes de la femme : Andreassen, Hume, Hamilton, Walker, Higinbotham et Shelburne, [Three-dimensional lower extremity musculoskeletal geometry of the Visible Human Female and Male](https://doi.org/10.1038/s41597-022-01905-2), Scientific Data, 2022 ([prépublication](https://arxiv.org/abs/2209.06948), [données](https://doi.org/10.56902/COB.vh.2022.1)), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Pose modifiée, modèles allégés et recolorés.
- Intérieur des oreilles : Sieber et al., [The OpenEar library of 3D models of the human temporal bone](https://doi.org/10.1038/sdata.2018.297), Scientific Data, 2019 ([données](https://zenodo.org/records/1473724), oreille ZETA), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Allégé, recoloré, reflété pour l'oreille gauche, placé à l'œil. Les fichiers `.ply` vont dans `corps/openear/ZETA/`, hors de GitHub.
- Organes détaillés et corps de la femme : [Human Reference Atlas](https://humanatlas.io), HuBMAP, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Peau de la femme amincie.

Les modèles ont été allégés, recolorés et ajustés entre eux : ils illustrent, sans exactitude anatomique.

Ni l'ANSM, ni HuBMAP, ni l'université de Denver, ni le Database Center for Life Science n'ont validé ce projet.
