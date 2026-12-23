# Corpedia (nom provisoire)

Un corps humain en 3D qui montre ce qu'un médicament soigne, les organes qu'il peut toucher et à quelle fréquence, puis ce qu'il contient.

**État : maquette.** Trois médicaments : AMLOR, MOPRAL et TAHOR. Ce n'est pas un avis médical, et aucun pharmacien n'a encore relu les textes.

## Lancer le site

```bash
npm install
npm run dev
```

Puis ouvrir http://localhost:4192

## Ce que contient le dépôt

| Dossier | Rôle |
|---|---|
| `site/` | la page, la scène 3D (`src/scene.js`), l'interface (`src/app.js`) et les effets affichés (`src/effets.json`) |
| `corps/` | les corps allégés (`homme.bin`, `muscles.bin`, `femme.bin`) et la liste des modèles d'origine (`modeles-*.txt`) |
| `outils/` | allègement des modèles, traduction des effets en mots simples, construction du site |
| `extraction/` | lecture des effets indésirables dans les documents officiels |

Refaire le corps : `npm run modeles` (télécharge environ 400 Mo), puis `npm run corps`. Le rangement de chaque pièce dans un organe est dans `outils/pieces.mjs`. Les noms français des pièces sont dans `outils/noms.mjs` : ils sont traduits de l'anglais et pas encore relus.

Chaque groupe existe en deux versions : une légère, chargée avec le corps (`corps/*.bin`), et une détaillée (`corps/fins/`), chargée seulement quand on regarde le groupe de près. `npm run verifier` compare les deux. Le grain fin visible de près est un rendu, pas une donnée anatomique.

## Les deux corps

- **Homme** : peau, muscles, os, vaisseaux et tube digestif de BodyParts3D. Le cerveau, le cœur, les poumons, les reins, le foie, la rate, la vessie, la prostate et les yeux viennent de HuBMAP, plus détaillé, et sont étirés à la taille de leurs équivalents. Les poumons sont ajustés à la cage thoracique et la moelle épinière est modelée le long des vertèbres.
- **Femme** : modèles féminins de HuBMAP. Pas de muscles, et seulement le sternum, le bassin et les os des jambes. L'estomac vient de BodyParts3D ; l'œsophage et les vaisseaux des membres sont modelés.
- Absents de BodyParts3D : le grand droit de l'abdomen, le grand dorsal, l'oblique interne, le transverse et les muscles du visage et de la mâchoire.

## Extraction des effets

Les scripts lisent la rubrique 4.8 des documents téléchargés par [Excipedia](https://github.com/Abd2k27/Excipedia), avec son environnement Python :

```bash
../Excipedia/.venv/bin/python extraction/extraire.py ../Excipedia
npm run effets
```

Règle : ce qui n'est pas compris est mis « de côté », jamais deviné.

Résultats au 23 décembre 2026 : 19 médicaments sur 20 lisibles ; sur 8 685 documents, 80,6 % passent les critères automatiques (au moins 3 organes, et une fréquence pour au moins 80 % des effets).

## Reste à faire

- Faire relire les mots simples et les résumés « Ce qu'il soigne » par un pharmacien. Ces résumés, écrits à la main d'après les rubriques 4.1 et 5.1, sont dans `site/src/app.js`.
- Vérifier les conditions d'usage des termes MedDRA.
- Trier les phrases mises de côté, avec validation humaine.
- Élargir au-delà des groupes de génériques (DOLIPRANE et KARDEGIC manquent).
- Corps de la femme : trouver des muscles et un squelette complet sous licence libre.
- Faire relire le nom et la place des pièces 3D par un anatomiste.
- Tester sur un vrai téléphone, Safari et Firefox.

## Sources

- Médicaments : résumés des caractéristiques du produit, ANSM.
- Corps de l'homme : BodyParts3D, © The Database Center for Life Science licensed under [CC Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/deed.fr).
- Organes détaillés et corps de la femme : [Human Reference Atlas](https://humanatlas.io), HuBMAP, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr).

Les modèles ont été allégés, recolorés et ajustés entre eux : ils illustrent, sans exactitude anatomique.

Ni l'ANSM, ni HuBMAP, ni le Database Center for Life Science n'ont validé ce projet.
