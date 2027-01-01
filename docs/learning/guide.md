# Comprendre puis modifier SpamGuard AI

## Du clic à la décision

1. React Router associe /detector au composant Detector. Son état contient le brouillon. Au clic, services.ts sérialise un objet contenant text. La requête POST vise /api/predict sur le même hôte.
2. FastAPI contrôle l’origine et la taille. Le schéma Message impose du texte non vide, un mode SMS et au plus 5 000 caractères. Un corps invalide reçoit 422. L’API retourne 503 si aucune version utilisable n’est chargée.
3. Le service lit l’identifiant actif dans SQLite. Le registre vérifie la signature du fichier avant sa désérialisation puis le garde en mémoire. Le modèle inclut le vocabulaire, le classifieur et la calibration.
4. Une seule transformation produit la matrice. Le classifieur fournit la décision. Une régression logistique transforme séparément son score en estimation. Les termes affichés sont calculés sur les colonnes réellement présentes dans la matrice.
5. Le service insère éventuellement les métadonnées et valide la transaction. La réponse contient la classe, une durée, une estimation, les contributions et les indicateurs. React les rend comme texte. L’utilisateur peut corriger la classe si la prédiction a un identifiant.

Pour observer ce trajet, ouvrir les outils réseau du navigateur, soumettre un exemple non privé, puis comparer la réponse avec GET /api/history. L’explication peut contenir des fragments du texte. Les réponses JSON téléchargées doivent rester privées.

## Lire et préparer le corpus

Le fichier brut se lit ligne par ligne. Seule la première tabulation sépare classe et contenu. Un séparateur absent sur une ligne non vide ou une classe inconnue interrompt la préparation. Un champ vide est compté puis écarté. Chaque message possède une clé calculée par normalisation Unicode NFKC, pliage de casse et réduction des espaces. Ainsi « BONJOUR  Ali » et « bonjour ali » partagent une clé. Si une clé a deux classes, supprimer toutes ses occurrences évite de décider arbitrairement laquelle est vraie. Sinon garder une occurrence. Les variantes de campagne avec un autre numéro peuvent subsister.

La séparation est stratifiée afin de rapprocher les proportions. Une graine fixe rend le tirage reproductible pour un même environnement. On exporte les empreintes des deux CSV. Toute altération est détectée à la lecture. Les statistiques susceptibles de guider une décision sont calculées sur train.csv. Les fréquences documentaires des vecteurs sont réapprises dans chaque pli.

## Représenter le texte

- Le sac de mots compte les occurrences. Pour le vocabulaire [bus, libre, soir], « bus libre libre » devient [1,2,0].
- Un bigramme comme « call now » conserve un ordre local que les comptes de mots isolés perdent. Les fragments de caractères de taille 3 à 5 aident à rapprocher des variantes orthographiques.
- Un symbole monétaire devient moneytoken dans la configuration masquée. Le montant et la ponctuation restent des signaux. Tester normalize avec mask=False puis avec stop=True et morph="stem". La lemmatisation facultative nécessite le corpus WordNet installé séparément via python -m nltk.downloader wordnet. Le pipeline livré n’en dépend pas.
- Les huit mesures numériques sont calculées avant la mise en minuscules. La branche numérique applique ln(1+x)/4, transformation fixe qui limite l’échelle des comptes. Les deux blocs textuels TF-IDF sont normalisés séparément. Il n’y a pas de normalisation globale après concaténation.

### TF-IDF avec lissage

Pour N documents et df(t) documents contenant t, idf(t) = ln((1+N)/(1+df(t))) + 1. Le poids brut vaut tf(t,d) × idf(t). Diviser ensuite par la norme euclidienne du vecteur. Avec trois messages contenant tous « call » et un seul « prize », les idf valent 1 et 1,693. Pour « call prize », la norme vaut environ 1,966 et les coordonnées 0,509 et 0,861. Exemple pédagogique sans seuil de fréquence. En production min_df éliminerait ce terme unique. La branche caractères emploie 1 + ln(tf) pour les fréquences positives. Seuls les éléments non nuls occupent une entrée dans la matrice creuse.

## Les sept approches

|Approche|Calcul ou intuition|Point à surveiller|
|---|---|---|
|Majorité|Retourner la classe la plus fréquente|Peut ignorer tout le spam|
|Bayes multinomial|Additionner log P(c) et les comptes pondérés par log P(t sachant c)|Indépendance conditionnelle approximative, lissage nécessaire|
|Bayes complémentaire|Apprendre les poids d’une classe à partir des exemples des autres classes|Les poids changent de sens par rapport aux probabilités de mots brutes|
|Régression logistique|Minimiser la perte logarithmique pénalisée, p = 1/(1+exp(−z))|La pondération des classes déplace la frontière|
|SVM linéaire|Agrandir la marge avec pénalité pour erreurs et points trop proches, perte charnière quadratique ici|La distance signée brute ne représente pas un pourcentage|
|Arbre|Choisir des tests réduisant l’impureté des sous-groupes|Surapprentissage sur mots rares|
|Forêt|Agréger les probabilités des arbres ajustés sur des rééchantillonnages avec sous-ensembles de variables|Coût et explication locale plus délicate|

Exemple Bayes. Avec 4 occurrences de « gain », 10 occurrences au total dans une classe, 5 termes et α = 1, la probabilité lissée vaut (4+1)/(10+5) = 1/3. Pour un nœud avec trois HAM et un SPAM, Gini = 1 − (3/4)² − (1/4)² = 0,375. Un découpage en deux nœuds purs le ramène à zéro. Un score linéaire z = −0,4 + 2 × 0,6 − 0,5 × 0,2 = 0,7 comporte deux contributions, +1,2 et −0,1. La sigmoïde ordinaire de 0,7 vaut environ 0,668. Le calibrateur appris utilise sa propre pente et sa propre constante.

## Comment se déroule une expérience

Observer candidates dans ml/train.py. Pour chaque combinaison de paramètres, GridSearchCV ajuste une copie de la chaîne sur quatre plis puis mesure le cinquième. Chacun sert une fois de validation. La mise en cache réutilise seulement les transformations correspondant aux mêmes entrées et paramètres. L’écart-type est descriptif entre plis corrélés. Il ne constitue pas un intervalle de confiance. Le meilleur candidat est réajusté sur tout le train. La calibration sigmoïde utilise des scores hors pli, avec hyperparamètres déjà sélectionnés. Ces scores ne constituent donc pas une évaluation indépendante. Le test réservé fournit l’évaluation externe à la sélection.

Les courbes d’apprentissage font varier le nombre d’exemples. Un F1 d’apprentissage élevé avec un F1 de validation plus faible suggère une variance élevée. Deux scores faibles peuvent indiquer des variables inadaptées. Aucun diagnostic isolé ne permet de prouver une cause.

## Calculer les métriques à la main

Exercice indépendant du corpus. Supposons 80 vrais négatifs, 4 faux positifs, 6 faux négatifs et 10 vrais positifs. SPAM est positif.

- Exactitude = (80+10)/100 = 90 %.
- Précision spam = 10/(10+4) ≈ 71,43 %. Quatre alertes dérangent des destinataires légitimes.
- Rappel spam = 10/(10+6) = 62,5 %. Six spams passent.
- F1 spam = 2×10/(2×10+4+6) ≈ 66,67 %. F1 HAM = 160/170 ≈ 94,12 %. Macro F1 ≈ 80,39 %.
- Taux de faux positifs = 4/84 ≈ 4,76 %. La courbe ROC fait varier le seuil et relie ce taux au rappel. Son aire mesure le classement relatif entre positifs et négatifs.
- La courbe précision-rappel décrit le compromis entre pureté des alertes et couverture. L’aire trapézoïdale utilise l’interpolation linéaire. La précision moyenne AP pondère les précisions par les variations de rappel. Elles peuvent différer.
- Brier = moyenne de (p−y)². Un spam avec p=0,8 contribue 0,04. Un HAM au même score contribue 0,64. Une courbe de calibration proche de la diagonale est souhaitable. Les intervalles avec peu de messages sont instables.

## Base, maintenance et débogage

Dans database.py chaque classe ORM représente une table. Une clé étrangère relie chaque prédiction à une version. La contrainte unique sur prediction limite chaque analyse à un avis révisable. Supprimer l’analyse supprime cet avis par cascade. La table schema_version garde les étapes appliquées. Pour une nouvelle colonne sur une base existante, écrire une migration incrémentale explicite, la tester sur une copie et vérifier aussi une base vide. create_all seul ne met pas à jour une table existante.

|Symptôme|Vérification|Intervention|
|---|---|---|
|Module introuvable|Interpréteur actif et répertoire courant|Utiliser le Python de .venv à la racine|
|Échec d’empreinte|Comparer les SHA-256 du brut et des CSV|Réimporter la source officielle puis recréer les CSV|
|503|Vérifier ml/artifacts, .runtime et la version active|Restaurer le couple modèle et clé d’origine ou entraîner localement|
|403|Origine, hôte et clé locale|Utiliser l’URL prévue et la clé du projet actif|
|422|Champ vide, colonne CSV, date, encodage|Comparer au contrat /openapi.json|
|409|Travail déjà lancé|Attendre le statut final et consulter .runtime/training.log|
|Notebook bloqué|Vérifier le noyau du venv et le répertoire|Activer le venv, utiliser MPLBACKEND=Agg puis relancer ml.explore|
|Changement UI invisible|La version compilée reste servie|Reconstruire avec npm --prefix frontend run build et rafraîchir|

### Exercice de modification

Comparer la suppression des mots outils sur le seul apprentissage. Ajouter une variante de features avec stop=True, conserver les plis, le classifieur et α, tracer l’écart de rappel et examiner les négations perdues. Enregistrer le paramètre dans le rapport. Ne pas réutiliser le test publié pour choisir cette variante. Pour ajouter une préférence d’interface, modifier Preferences, le type Prefs, defaults et le formulaire, puis tester lecture et écriture dans les deux langues.
