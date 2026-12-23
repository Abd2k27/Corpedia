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
| `corps/` | le corps allégé (`corps.bin`) et la liste des modèles d'origine (`modeles.txt`) |
| `outils/` | allègement des modèles, traduction des effets en mots simples, construction du site |
| `extraction/` | lecture des effets indésirables dans les documents officiels |

Refaire le corps : `npm run modeles` (télécharge 100 Mo), puis `npm run corps`.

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
- Corps : ajouter les muscles, les côtes, le crâne et un corps féminin.
- Tester sur un vrai téléphone, Safari et Firefox.

## Sources

- Médicaments : résumés des caractéristiques du produit, ANSM.
- Organes : [Human Reference Atlas](https://humanatlas.io), HuBMAP, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr), modèles allégés et recolorés. L'estomac, l'œsophage, le bulbe et les vaisseaux des membres ont été modelés pour ce projet : ils illustrent, sans exactitude anatomique.

Ni l'ANSM ni HuBMAP n'ont validé ce projet.
