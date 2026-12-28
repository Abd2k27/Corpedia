<p align="center">
  <a href="https://abd2k27.github.io/Corpedia/"><img src="docs/images/corpedia.jpg" alt="Corpedia : comprendre son corps, et ce que les médicaments y font" width="100%"></a>
</p>

<h1 align="center">Corpedia</h1>

<p align="center">
  Un corps humain en 3D qui montre où agit un médicament, ce qu'il peut provoquer et ce qu'il contient.<br>
  Fait par un curieux, pour les curieux.
</p>

<p align="center"><b><a href="https://abd2k27.github.io/Corpedia/">Ouvrir Corpedia</a></b></p>

> [!IMPORTANT]
> **Site d'essai : aucun pharmacien ni médecin n'a encore relu les textes.** Corpedia aide à comprendre. Il ne donne pas d'avis médical et ne sert ni à choisir, ni à modifier, ni à arrêter un traitement.

## Ce qu'on peut y faire

| | |
|---|---|
| ![Recherche de Ventoline et choix de la boîte](docs/images/chercher.jpg) | ![Effets possibles montrés en couleur sur le corps](docs/images/effets.jpg) |
| **Chercher sa boîte.** Chaque boîte a sa page, tirée de son propre document officiel. | **Voir les effets possibles**, organe par organe, du plus courant au plus rare. |
| ![Cœur ouvert, vu de près](docs/images/organe.jpg) | ![L'asthme expliqué en trois étapes](docs/images/maladie.jpg) |
| **Explorer le corps.** Tourner, zoomer, isoler une pièce, regarder dedans. | **Comprendre une maladie**, pas à pas, en mots simples. |

## En chiffres

| | |
|---:|---|
| **12 276** | boîtes de médicaments vendues en France, sous 7 032 marques |
| **11 424** | boîtes dont les effets sont rangés par organe ; pour les autres, la page cite le document ou y renvoie |
| **122** | maladies expliquées |
| **1 580** | pièces 3D à explorer chez l'homme, 1 196 chez la femme |

Base officielle du 14 décembre 2026. Les chiffres à jour sont sur la page [Corpedia en chiffres](https://abd2k27.github.io/Corpedia/#chiffres), recomptés à chaque construction du site.

## Du document officiel à la page

```mermaid
flowchart TD
  A["Documents officiels<br>ANSM et EMA"] --> B["Lecture<br>effets, usages, composition"]
  B --> C{"Contrôles"}
  C -->|"un contrôle bloquant échoue"| D["Tout s'arrête"]
  C -->|"tout est bon"| E["Proposition<br>avec compte rendu"]
  E --> F{"Accord humain"}
  F -->|"oui"| G["Mise en ligne"]
```

- **Rien n'est deviné.** Une phrase mal comprise est mise de côté au lieu d'être rangée au hasard.
- **Deux lecteurs.** Un second programme, écrit à part, relit les fréquences et signale les désaccords.
- **Rien n'est publié seul.** Deux fois par semaine, la pipeline cherche les documents qui ont changé et prépare une proposition. C'est une personne qui l'accepte.
- **Aucun classement.** Le site ne dit jamais qu'un médicament est meilleur qu'un autre.

## Construit avec

- **Site** : HTML, CSS et JavaScript, [three.js](https://threejs.org) pour la 3D, esbuild, GitHub Pages
- **Données** : Python, [Dagster](https://dagster.io), DuckDB, GitHub Actions
- **Composition des médicaments** : [Excipedia](https://github.com/Abd2k27/Excipedia), mon autre projet

## L'essayer sur son ordinateur

```bash
npm install
npm run dev
```

Puis ouvrir http://localhost:4192. Le fonctionnement complet (modèles 3D, lecture des documents, pipeline, contrôles) est dans le [document technique](docs/technique.md).

## Participer

- **Une erreur sur une page ?** Le lien « Signaler une erreur sur cette page » est en bas de chaque médicament.
- **Vous êtes pharmacien, médecin ou anatomiste ?** Une relecture serait précieuse : [ouvrez un ticket](https://github.com/Abd2k27/Corpedia/issues).

## Sources

- Médicaments : résumés des caractéristiques du produit, ANSM et Agence européenne des médicaments (EMA).
- Maladies et organes : résumés, en d'autres mots, des pages de l'Assurance maladie (ameli.fr) citées sur le site.
- Corps de l'homme : BodyParts3D, © The Database Center for Life Science licensed under [CC Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/deed.fr).
- Jambes de la femme : Andreassen, Hume, Hamilton, Walker, Higinbotham et Shelburne, [Three-dimensional lower extremity musculoskeletal geometry of the Visible Human Female and Male](https://doi.org/10.1038/s41597-022-01905-2), Scientific Data, 2022 ([prépublication](https://arxiv.org/abs/2209.06948), [données](https://doi.org/10.56902/COB.vh.2022.1)), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Pose modifiée, modèles allégés et recolorés.
- Intérieur des oreilles : Sieber et al., [The OpenEar library of 3D models of the human temporal bone](https://doi.org/10.1038/sdata.2018.297), Scientific Data, 2019 ([données](https://zenodo.org/records/1473724), oreille ZETA), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Allégé, recoloré, reflété pour l'oreille gauche, placé à l'œil. Les fichiers `.ply` vont dans `corps/openear/ZETA/`, hors de GitHub.
- Organes détaillés et corps de la femme : [Human Reference Atlas](https://humanatlas.io), HuBMAP, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Peau de la femme amincie.

Les modèles ont été allégés, recolorés et ajustés entre eux : ils illustrent, sans exactitude anatomique.

Ni l'ANSM, ni l'EMA, ni l'Assurance maladie, ni HuBMAP, ni l'université de Denver, ni le Database Center for Life Science n'ont validé ce projet.
