# SteelWorks · Tests de la démonstration web

Aissatou Diallo / SteelWorks

## Résultat

La configuration vidéo et les liens décrits ici correspondent à l’édition signée. Les contrôles métier ci-dessous ont été exécutés sur la version V2 ouverte directement depuis le système de fichiers dans Chromium. Le navigateur a été piloté par Playwright. Les fichiers sources restent en lecture seule.

| Contrôle | Résultat |
|---|---|
| Sources | Les 576 lignes mensuelles et les métriques de validation et de test correspondent aux CSV. |
| Données de classement | 1 classement de 2 592 observations, recalcul par score décroissant puis identifiant croissant. |
| Filtres et commandes | Exercice 2022, sélection sur Usinage et Roulements, changement d’indicateur, modification au clavier des deux curseurs et restauration des réglages. |
| Simulation | 400 valeurs conformes au calcul indépendant effectué sur les CSV. |
| Classements | Totaux annuels et mensuels vérifiés, cinq premières lignes de chacun des douze mois comparées au classement source. |
| Exports | Les fichiers téléchargés de 12 et de 144 lignes correspondent aux données filtrées, colonne par colonne. |
| Vidéo | Une simulation Power BI en 1 920 × 1 080, de 54 secondes. |
| Affichage | Cinq pages sur dix largeurs de 320 à 1 440 pixels. Aucun débordement horizontal de la page. Les tableaux longs défilent dans leur propre zone. |
| Fonctionnement local | Aucun appel HTTP ni erreur JavaScript pendant le parcours. |

Les cinq essais par périmètre couvrent les quatre combinaisons de bornes des deux curseurs et la position initiale. Les 20 périmètres sont testés sur chacun des quatre exercices de 2022 à 2025. La tolérance absolue du résultat numérique est de 0,00001 avant mise en forme.

## Rejouer les contrôles

Lancez les commandes depuis le dossier principal du projet dans un environnement de test avec Node.js et Playwright. La page n’a besoin de ces logiciels que pour le test automatisé.

```sh
npm install --no-save playwright
npx playwright install chromium
node 17_Tests/Verifier_web.cjs --liens
```

Le mode standard vérifie les 10 références locales de la page Ressources. L’option `--liens` ajoute la vérification de la présence et de la signature de chaque fichier dans le dossier complet. Pour utiliser une installation existante de Chromium, définissez la variable `CHROMIUM_PATH`.

## Journal du test standard

```text
SteelWorks · Chromium 141.0.7390.0
Export SteelWorks-2024-Usinage-Roulements.csv 12 lignes validées
Export SteelWorks-2025.csv 144 lignes validées
Scénario initial 101,6 k€
400 configurations de simulation concordantes
Cible · annuel 219 · mensuel 208 · cas 466

50 affichages validés, aucun appel HTTP, aucune erreur JavaScript.
```

## Portée

Le rendu et les interactions ont été testés dans Chromium avec des tailles de fenêtres simulées. Les autres navigateurs et les téléphones physiques restent à vérifier. Ces résultats concernent la démonstration HTML. La validation de Power BI Desktop et la production du PBIX relèvent du protocole Power BI.
