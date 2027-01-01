# SpamGuard AI

**Université Hassiba Benbouali de Chlef · Département d’informatique**  
Licence Informatique · Année universitaire 2026/2027  
[Étudiant 1], [Étudiant 2], [Étudiant 3], [Étudiant 4]  
Encadrement à renseigner par l’équipe.

Document de travail. Les noms, les consignes de mise en page, la bibliographie complémentaire et les interprétations personnelles doivent être validés par les étudiants et l’encadrant. Le [rapport expérimental](resultats.md) fait partie des chapitres 15 à 17.

## 1. Introduction générale

Un message bref peut annoncer un rendez-vous, une livraison ou un gain fictif. Son destinataire doit décider rapidement s’il mérite une attention particulière. Le caractère court et informel des SMS réduit le contexte linguistique disponible. Les mêmes signes, par exemple une heure ou un numéro, figurent dans les deux classes. Cette ambiguïté motive une approche statistique supervisée.

Le projet relie la construction d’un corpus reproductible à une application locale. L’objectif pédagogique consiste à pouvoir suivre une décision depuis le fichier source jusqu’à l’affichage, puis à retrouver la version du modèle qui l’a produite.

## 2. Problématique

Comment détecter les SMS indésirables anglais sur un ordinateur ordinaire, tout en limitant les alertes injustifiées et en donnant une explication contrôlable ? Un filtre trop permissif laisse passer le spam. Un filtre trop sévère peut masquer un message important. Le problème impose une mesure par classe et une distinction entre le résultat expérimental et le taux d’alertes observé dans l’interface.

La question expérimentale porte sur l’effet conjoint du classifieur et de la représentation. Une comparaison additionnelle conserve le même estimateur et les mêmes paramètres tout en faisant varier le masquage des entités. L’équipe doit préciser, avant une nouvelle collecte, le coût acceptable d’un faux positif dans le contexte local.

## 3. Objectifs du projet

- Produire des partitions traçables sans recouvrement de messages normalisés.
- Comparer sept familles, documenter la variabilité entre plis et quantifier les erreurs de la version retenue.
- Exécuter la prédiction sans service de classification distant, fournir des explications vérifiables et limiter la conservation des données.
- Proposer un mode de démonstration, une analyse par lot et une base pour de futures validations linguistiques.

## 4. Généralités sur le spam

Le spam désigne ici un message indésirable tel qu’annoté par les producteurs du corpus. Cette définition opérationnelle diffère d’une décision juridique ou d’un diagnostic de fraude. Un message commercial sollicité peut être légitime. À l’inverse, un SMS imitant une conversation banale peut être nuisible. Le jeu d’étiquettes binaire réduit ces ambiguïtés à deux catégories.

## 5. Types de spam

Les messages publicitaires non sollicités, les annonces de gain, les invitations à rappeler un numéro surtaxé et l’hameçonnage par SMS illustrent différents objectifs. Le modèle ne prédit aucune de ces sous-catégories. Le courriel ajoute des pièces jointes, des en-têtes de transport, des fils de discussion et des corps HTML. Cette hétérogénéité justifie une expérience séparée.

**Recherche étudiante à mener** — documenter les catégories effectivement présentes dans un échantillon du train, avec une grille d’annotation et accord entre deux lecteurs. Ne pas diffuser de numéros ou d’adresses identifiantes.

## 6. Techniques de détection du spam

Une liste de blocage peut reconnaître une origine déjà connue. Une règle explicite peut repérer un motif ciblé. Ces approches demandent une mise à jour lorsque l’origine ou le vocabulaire change. Un classifieur supervisé combine de nombreux indices faibles mais dépend des exemples annotés. Une approche hybride pourrait intégrer des métadonnées de provenance correctement autorisées. Le système étudié se limite au texte disponible dans la collection.

## 7. Introduction à l’apprentissage automatique

Soit un ensemble de couples (xᵢ, yᵢ) où yᵢ vaut 1 pour SPAM et 0 pour HAM. L’apprentissage détermine des paramètres à partir des observations. La validation compare des hypothèses, notamment la représentation et la régularisation. La généralisation décrit la capacité à classer des exemples distincts issus d’une population pertinente. Une forte performance sur les exemples mémorisés ne garantit donc pas l’utilité sur des campagnes futures.

## 8. Traitement automatique du langage naturel

Un SMS contient des unités lexicales, des abréviations et des caractères expressifs. La segmentation isole mots et symboles. Une représentation à base de mots peut reconnaître une expression stable. Une représentation à base de fragments de caractères peut conserver une partie du signal après une variation orthographique. Le sens, l’ironie et la relation entre expéditeur et destinataire restent largement hors de portée de ces représentations.

## 9. Prétraitement des données

Le corpus de référence est la [SMS Spam Collection d’Almeida et Hidalgo](https://doi.org/10.24432/C5CC84). Les auteurs décrivent plusieurs sources de collecte, dont des messages de volontaires et des signalements de spam. Les différences de provenance risquent de créer des indices artificiellement discriminants. La licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) exige une attribution et l’indication des transformations.

Le projet préserve l’original, vérifie son empreinte, valide les classes et écarte les champs manquants. Les clés Unicode normalisées permettent de compter les répétitions et de rejeter les conflits. Après séparation, les chaînes conservent les originaux pour les indicateurs. Selon la configuration, la représentation lexicale masque les URL, courriels, suites téléphoniques et symboles monétaires. Les nombres courts et la ponctuation restent disponibles. Les règles sont heuristiques et peuvent confondre un identifiant avec un téléphone.

## 10. Extraction des caractéristiques

Le sac de mots produit des fréquences entières. TF-IDF combine fréquence locale et rareté documentaire. Le calcul lissé et un exemple chiffré figurent dans le [guide pédagogique](learning/guide.md). Les unigrammes et bigrammes utilisent une fréquence documentaire minimale de deux. La représentation hybride ajoute des fragments de trois à cinq caractères, un seuil de trois documents et huit mesures numériques. Les vocabulaires lexical et de caractères sont limités respectivement à 14 000 et 22 000 éléments. Ces bornes constituent des choix de ressources. Elles ne prétendent pas être optimales.

Chaque chaîne scikit-learn apprend son vocabulaire et ses poids sur la partie ajustement du pli. Les données de validation reçoivent uniquement la transformation apprise. Le calcul creux évite de réserver une case mémoire pour chaque terme absent.

## 11. Algorithmes de classification

Le prédicteur majoritaire donne une référence minimale. Bayes multinomial exploite les fréquences conditionnelles lissées. Bayes complémentaire utilise les statistiques des classes opposées. La régression logistique apprend un score affine avec perte logarithmique. Le SVM linéaire pénalise les violations de marge. L’arbre de décision partitionne récursivement l’espace selon la réduction d’impureté. La forêt agrège plusieurs arbres dont les données et les variables candidates varient.

Dans les modèles linéaires binaires, la contribution de la composante j au score est xⱼwⱼ. Pour les modèles bayésiens supportés, elle est xⱼ multiplié par la différence des deux poids de classe. L’interface limite l’affichage aux contributions extrêmes. Les poids globaux d’un arbre ne suffisent pas à expliquer une observation individuelle.

## 12. Analyse et conception

Les acteurs sont l’utilisateur de l’ordinateur et l’administrateur local qui possède une clé. Le premier soumet un SMS, charge un lot, inspecte des résultats et signale une erreur. Le second peut modifier la conservation, purger la base, vérifier les avis, lancer un entraînement et choisir une version. Les [sept diagrammes](diagrams/README.md) décrivent les relations, le déroulement d’une requête et le déploiement.

Les cas dégradés font partie des besoins. Un modèle absent doit être signalé. Une ligne de largeur incorrecte ne doit pas invalider les autres lignes lisibles. Un fichier dont la syntaxe ne permet pas de retrouver les limites des lignes est rejeté en entier.

## 13. Architecture du système

Le navigateur sert de client. Uvicorn exécute FastAPI et distribue les fichiers compilés par Vite. L’API délègue le calcul au paquet ml, commun à l’entraînement et à l’inférence. SQLite conserve l’état de l’application. Les artefacts volumineux restent sur disque. La table des modèles relie chaque identifiant horodaté à ses paramètres et à une signature. Les expériences correspondent aux configurations comparées. L’évaluation finale est associée à la version gagnante.

Une migration vers PostgreSQL exigerait le pilote approprié, des tests de dates, une stratégie de verrouillage partagée et une gestion des comptes. Le déploiement étudié comporte un seul service local.

## 14. Implémentation

Les schémas Pydantic contrôlent les entrées. Les requêtes ORM sont paramétrées. L’API de lot reçoit des octets CSV, sans utiliser de nom fourni par le client comme chemin. Les exports neutralisent les amorces de formules. L’interface s’appuie sur l’échappement de React. Les journaux du serveur livré ne reproduisent ni le corps du SMS ni la chaîne de recherche.

La conservation du texte est désactivée initialement. Les statistiques d’utilisation dépendent des lignes conservées. La suppression entraîne celle des avis liés. Les journaux, captures et fichiers exportés par un utilisateur restent à sa charge. La clé de signature doit rester séparée des artefacts partagés. Une personne qui contrôle le système de fichiers local peut aussi contrôler l’application.

## 15. Protocole expérimental

Le tirage stratifié réserve environ 20 % des textes distincts. Les autres exemples alimentent cinq plis stratifiés communs aux candidats. La graine est 42. GridSearchCV examine α pour les deux variantes bayésiennes, C pour les deux modèles linéaires, la taille minimale des feuilles pour la forêt et la profondeur pour l’arbre. Les modèles linéaires et les arbres emploient des poids de classes équilibrés. La comparaison des masquages utilise Bayes complémentaire, à α constant.

La sélection maximise le F1 moyen de SPAM puis la précision en cas d’égalité. Une sigmoïde est ajustée sur les scores hors pli du gagnant. Le classifieur est réajusté sur tout l’apprentissage. Le fichier est ensuite signé, rechargé et comparé avant l’évaluation finale. Le temps rapporté pour la formation inclut recherche, diagnostics, calibration et persistance. La latence est la médiane de cent appels individuels hors HTTP et base.

## 16. Résultats et comparaison

Consulter le [tableau chiffré de la campagne](resultats.md), les exports CSV et JSON dans reports/metrics et les figures dans reports/figures. Les colonnes de validation concernent toutes les configurations. Les métriques du test concernent uniquement le gagnant. Le taux de spam du tableau de bord varie avec les messages soumis par l’utilisateur.

## 17. Discussion des résultats

La [discussion quantitative](resultats.md) examine les écarts entre plis, le masquage et les erreurs. Les familles ne reçoivent pas toutes les mêmes variables. Leurs différences mesurent donc des chaînes complètes. Une expérience factorielle à représentation identique serait nécessaire pour isoler l’effet du seul algorithme. La calibration est évaluée par le score de Brier et une courbe de fiabilité.

**Travail de l’équipe** — relire les lignes de test indexées par errors.csv dans un environnement privé. Regrouper les faux positifs et faux négatifs selon une grille définie à l’avance. Présenter les désaccords de codage sans modifier les choix grâce à ce test.

## 18. Limites du système

Après la campagne, une règle complémentaire a été ajoutée au service pour signaler des demandes explicites de données bancaires, de mots de passe ou de codes en anglais. La décision finale peut ainsi devenir SPAM malgré une prédiction HAM. La probabilité et les contributions restent celles du classifieur. Les scores publiés ne mesurent pas ce système hybride. Les cas de régression servent à vérifier le fonctionnement et une nouvelle évaluation indépendante reste nécessaire pour mesurer les faux positifs de la règle.

La collecte historique, la langue anglaise, les différences de sources et le caractère aléatoire de la séparation limitent la portée externe des résultats. Une même campagne peut subsister sous plusieurs formes. Les exemples très courts ou hors vocabulaire sont particulièrement difficiles à interpréter. Les probabilités sont conditionnées par la population de calibration. Le partage d’un appareil révèle les données accessibles au compte local. Le prototype ne justifie pas une suppression automatique de messages.

## 19. Perspectives

Évaluer une cohorte temporelle plus récente et séparer les campagnes apparentées. Fixer un budget de faux positifs avec les utilisateurs, puis choisir un seuil uniquement sur validation. Pour le français, l’arabe et les messages mêlant plusieurs langues, construire des corpus autorisés et des chaînes distinctes, vérifier les variantes orthographiques et mesurer chaque population séparément. Pour le courriel, compléter l’expérience hors ligne avec un protocole par fil et par période avant toute intégration.

## 20. Conclusion générale

Le projet associe un protocole contrôlé, une implémentation locale et une lecture critique des erreurs. Sa contribution pédagogique réside dans la possibilité de reproduire une comparaison et de retracer une décision jusque dans le vecteur d’entrée. Le passage vers un filtre opérationnel demanderait une validation sur la population de destination, un suivi de dérive et des procédures de recours adaptées.

## Bibliographie vérifiable et ressources

- T. Almeida et J. M. G. Hidalgo, 2011. [SMS Spam Collection, UCI Machine Learning Repository](https://doi.org/10.24432/C5CC84). Source des données SMS, version nettoyée et divisée par le projet.
- T. A. Almeida, J. M. G. Hidalgo et A. Yamakami, 2011. [Contributions to the study of SMS spam filtering: new collection and results](https://doi.org/10.1145/2034691.2034742). Article de présentation, ACM DocEng.
- Apache SpamAssassin. [Description et conditions du corpus public](https://spamassassin.apache.org/old/publiccorpus/readme.html). Étude distincte, aucune remise des courriels dans un système réel.
- Scikit-learn. [Extraction de variables textuelles](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction), [validation croisée](https://scikit-learn.org/stable/modules/cross_validation.html), [calibration](https://scikit-learn.org/stable/modules/calibration.html), [mesures de classification](https://scikit-learn.org/stable/modules/model_evaluation.html).

À compléter par les étudiants après lecture des travaux primaires, avec dates de consultation et style bibliographique de l’université.
