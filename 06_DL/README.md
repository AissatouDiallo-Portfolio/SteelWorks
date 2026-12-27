# Réseau de neurones | SteelWorks

Aissatou Diallo / SteelWorks

Reseau.py réentraîne un perceptron multicouche à trois couches cachées de 32, 16 et 8 unités. La standardisation est ajustée sur l’entraînement. Un jeu interne de 16 % permet l’arrêt anticipé. L’apprentissage externe s’arrête en septembre 2023, la validation comparative en septembre 2024 et le test couvre l’année 2025. Les deux derniers trimestres des années 2023 et 2024 sont exclus pour laisser les observations arriver à maturité.

Le réseau utilise les signaux Alertes, Anciennete, Complexite, PrixIndice et les modalités du référentiel. Le résultat observé et les montants modifiés par cet événement ne sont pas des entrées. La méthode retenue par précision moyenne sur la validation est Logistique. Se reporter à [Evaluation.csv](../07_Data/Evaluation.csv) pour comparer Brier, AP, AUC, rappel et précision.

Exécuter le script avec les dépendances du dossier 05. Chaque probabilité du réseau est rapprochée des observations archivées à une tolérance absolue de 0,0000001. Une différence de version ou de calcul numérique peut modifier le classement de scores voisins.

Le coût matière récupérable est une hypothèse. Suivre aussi les rebuts et la cadence avant de généraliser le réglage.
