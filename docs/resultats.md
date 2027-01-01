# Résultats de la campagne 20270101T215418499291Z

Les chiffres proviennent de [results.json](../reports/metrics/20270101T215418499291Z/results.json). Version scikit-learn 1.7.2, graine 42. Ces mesures portent sur cette exécution.

## Population

|Étape|HAM|SPAM|Total|
|---|---:|---:|---:|
|Source|4827|747|5574|
|Apprentissage|3613|514|4127|
|Test|904|128|1032|

Valeurs manquantes 0, répétitions au-delà de la première occurrence 415, groupes contradictoires 0 (0 lignes). Après nettoyage, 5159 SMS distincts. Les groupes contradictoires incluent déjà leurs répétitions.

## Comparaison sur cinq plis du train

Chaque ligne indique la meilleure configuration de sa famille. Voir [toutes les configurations](../reports/metrics/20270101T215418499291Z/comparison.csv) pour les hyperparamètres et les cinq scores individuels.

|Méthode|Variables|F1 spam|Écart-type|Précision|Rappel|Exactitude|
|---|---|---:|---:|---:|---:|---:|
|Linear SVM|hybrid|96,69 %|1,45 %|99,18 %|94,35 %|99,20 %|
|Logistic Regression|hybrid|95,66 %|1,93 %|96,63 %|94,74 %|98,93 %|
|Multinomial NB|bow|95,65 %|1,06 %|97,23 %|94,16 %|98,93 %|
|Complement NB|word|94,78 %|1,65 %|96,30 %|93,38 %|98,72 %|
|Random Forest|bow|94,55 %|2,30 %|99,16 %|90,45 %|98,72 %|
|Decision Tree|bow|87,52 %|2,24 %|87,95 %|87,35 %|96,90 %|
|Dummy|bow|0,00 %|0,00 %|0,00 %|0,00 %|87,55 %|

La chaîne **Linear SVM** obtient le premier rang selon le critère annoncé. Paramètres optimisés {'model__C': 2.0}. Le deuxième classifieur distinct atteint un F1 de 95,66 %. Les plis partagent une partie de leurs données d’ajustement. Ce classement ne constitue pas un test de significativité.

### Effet du masquage avec Complement NB

- α = 0.1 · F1 avec masquage 93,83 %, sans masquage 94,01 %. Écart apparié moyen -0.18 points. Amélioration sur 2 plis sur cinq.
- α = 0.5 · F1 avec masquage 94,78 %, sans masquage 94,67 %. Écart apparié moyen +0.11 points. Amélioration sur 2 plis sur cinq.

## Test du gagnant figé

|Référence / Prédiction|HAM|SPAM|
|---|---:|---:|
|HAM|903|1|
|SPAM|6|122|

Exactitude **99,32 %** · Précision spam **99,19 %** · Rappel **95,31 %** · F1 spam **97,21 %** · Macro F1 98,41 %.

ROC-AUC 0.9965, aire PR trapézoïdale 0.9889, précision moyenne 0.9890, score de Brier 0.00565. Le taux de base du train comme prévision constante donnerait sur ce test un Brier de 0.10865. Une valeur plus basse est préférable. Ce score combine discrimination et calibration. Examiner aussi la courbe de fiabilité.

L’entraînement avec comparaison et diagnostics a duré 234.98 s. La latence médiane d’une prédiction est de 5.043 ms. Le fichier signé occupe 518402 octets. Ces mesures dépendent de la machine et de la charge.

## Discussion

Le nombre de fausses alertes atteint 1 sur 904 messages légitimes, soit 0,11 %. Le filtre laisse passer 6 spams sur 128, soit 4,69 %. Les dénominateurs diffèrent. Les [indices et indicateurs des erreurs](../reports/metrics/20270101T215418499291Z/errors.csv) permettent d’étudier ces cas localement. Le projet ne permet pas de chiffrer le coût social relatif de chaque erreur.

Écart F1 test moins validation +0.52 points. Le tirage, le réajustement sur plus d’exemples et la sélection parmi plusieurs configurations peuvent contribuer à cet écart. Une seule partition ne permet pas d’attribuer une cause.

Parmi les 6 spams manqués, 4 ne contiennent aucun chiffre. L’absence de chiffres pourrait fragiliser certaines décisions. Cette observation sur quelques erreurs ne démontre aucune causalité. Pour la vérifier, il faudrait préparer une ablation de la branche numérique sur de nouvelles données.

Pour 2 de ces erreurs, la probabilité calibrée atteint au moins 50 %. Le classifieur prend sa décision sur son score brut. Le calibrateur estime séparément une fréquence conditionnelle. Modifier le seuil après inspection de ces exemples introduirait un biais. Le rapport conserve donc la règle définie avant le test.

![Matrice de confusion](../reports/metrics/20270101T215418499291Z/confusion.png)

![Courbe ROC](../reports/metrics/20270101T215418499291Z/roc.png)

![Précision et rappel](../reports/metrics/20270101T215418499291Z/pr.png)

![Calibration](../reports/metrics/20270101T215418499291Z/calibration.png)

![Apprentissage](../reports/metrics/20270101T215418499291Z/learning.png)

![Poids des variables](../reports/metrics/20270101T215418499291Z/importance.png)

## Étude courriel indépendante

Le [rapport Apache](../reports/mail.json) contient 3150 corps distincts après nettoyage, dont 2520 pour l’apprentissage. ComplementNB obtient un F1 spam moyen de 87,39 % sur cinq plis et 90,16 % sur son propre test. Le domaine, le corpus et les transformations diffèrent du SMS. Les fils de discussion proches peuvent subsister. Cette étude historique ne valide pas l’usage sur une boîte actuelle. La fonction courriel reste désactivée.
