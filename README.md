<p><a href="https://aissatoudiallo-portfolio.github.io/Horizon-Group/"><img src="visuels/projets.png" width="129" alt="Mes projets"></a> &nbsp; <a href="https://aissatoudiallo-portfolio.github.io/Horizon-Group/#SW/video"><img src="visuels/lecture.png" width="154" alt="Vidéo Power BI"></a> <a href="09_Note/Synthese.pdf"><img src="visuels/fiche.png" width="147" alt="Synthèse PDF"></a> <a href="#fichiers-et-code"><img src="visuels/sources.png" width="162" alt="Fichiers et code"></a></p>

<img src="visuels/entete.jpg" width="100%" alt="SteelWorks · D’où vient le surcoût de fabrication ?">

<table><tr><td width="43%"><a href="https://aissatoudiallo-portfolio.github.io/Horizon-Group/#SW/video"><img src="visuels/demo.jpg" width="100%" alt="Voir la vidéo Power BI · SteelWorks"></a></td><td valign="middle"><strong>En 2025, la consommation de matière explique 79 % du surcoût. L’usinage concentre à lui seul 240 498 € d’écart de rendement matière.</strong><br><br>Je testerais les réglages en début de série dans l’atelier d’usinage. Pour une même famille de pièces, je comparerais les rebuts et le coût unitaire avant et après chaque réglage.</td></tr></table>

| Coût réel | Écart au standard | Écart matière |
| :--- | :--- | :--- |
| **19,02 M€** | **+619 105 €** | **490 048 €** |

Aissatou Diallo · Données simulées · [Télécharger la vidéo MP4](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/14_Videos/SW_PowerBI_Aissatou_Diallo.mp4) · [Rapport détaillé](08_Analyse/Analyse.pdf)

## Ma démarche

Je décompose l’écart entre coût réel et coût standard en trois effets, le prix d’achat, la quantité de matière utilisée et la main-d’œuvre. Je simule ensuite une réduction de 20 % des écarts matière défavorables, en conservant les gains des lots déjà performants.

**Point de vigilance**

Le gain estimé suppose que les réglages préservent la cadence et la qualité des pièces.

## Fichiers et code

<a href="https://github.com/AissatouDiallo-Portfolio/SteelWorks/archive/refs/heads/main.zip"><img src="visuels/zip.png" width="152" alt="Télécharger le projet complet en ZIP"></a>

Pour consulter les résultats sans logiciel supplémentaire, ouvrez la synthèse ou la vidéo. Pour explorer les mesures dans Power BI Desktop, décompressez le ZIP Power BI dans un dossier court et ouvrez **Aissatou_Diallo_SW.pbip** en conservant les dossiers associés. La vidéo illustre le fonctionnement attendu du rapport. Les contrôles locaux sont détaillés dans la [fiche de validation](17_Tests/Validation.pdf).

| Ressource | Contenu | Accès |
| --- | --- | --- |
| Synthèse | Décision proposée et principaux chiffres | [PDF](09_Note/Synthese.pdf) |
| Analyse détaillée | Hypothèses, résultats et limites | [PDF](08_Analyse/Analyse.pdf) |
| Power BI | Projet PBIP, modèle et fichiers associés | [ZIP](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/01_BI/SW_BI_Aissatou_Diallo.zip) |
| Guide Power BI | Ouverture du rapport et navigation | [PDF](01_BI/Guide/Guide.pdf) |
| Excel | Classeur de pilotage | [XLSX](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/03_Excel/Pilotage.xlsx) |
| Données Excel | Classeur source | [XLSX](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/03_Excel/Sources.xlsx) |
| SQL | Scenario.sql | [SQL](04_SQL/Scenario.sql) |
| Base SQLite | Données et vues à interroger | [SQLite](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/07_Data/Etude.sqlite) |
| Mesures DAX | Définition et calcul des indicateurs | [DAX](01_BI/DAX/Catalogue.dax) |
| Python | Préparation et analyse | [PY](05_Python/Analyse.py) |
| Notebook | Étapes de calcul et interprétation | [IPYNB](05_Python/Etude.ipynb) |
| Modélisation | Comparaison de modèles et réseau de neurones | [PY](06_DL/Reseau.py) |
| Données | Dictionnaire.csv | [CSV](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/07_Data/Dictionnaire.csv) |
| Présentation | Support de restitution | [PPTX](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/10_Slides/Comite.pptx) |
| Contrôles | Vérifications effectuées et limites | [PDF](17_Tests/Validation.pdf) |
| Vidéo | Aperçu simulé du rapport Power BI | [MP4](https://github.com/AissatouDiallo-Portfolio/SteelWorks/raw/refs/heads/main/14_Videos/SW_PowerBI_Aissatou_Diallo.mp4) |

## Vérifier le résultat

Dans Etude.sqlite, Scenario.sql applique 20 % aux 557 842 € d’écarts matière défavorables. Après 10 000 € de frais, le gain potentiel atteint 101 568,40 €.

[Requêtes SQL](04_SQL) · [Scripts Python](05_Python) · [Données](07_Data) · [Documentation Power BI](01_BI) · [Tests](17_Tests)

---

© Aissatou Diallo · [Conditions de réutilisation](NOTICE.md) · [Mes projets](https://aissatoudiallo-portfolio.github.io/Horizon-Group/)
