# Questions de soutenance avec réponses proposées

Ces formulations servent à s’entraîner. Vérifier les valeurs du rapport de la version montrée le jour de la soutenance.

## Objectifs et corpus

1. **Quel problème avez-vous formalisé ?** Une classification supervisée binaire du contenu d’un SMS anglais. L’étiquette positive est SPAM.
2. **Pourquoi un modèle local ?** Le traitement peut continuer hors ligne et le contenu n’a pas à être transmis à un prestataire. La machine et les exports restent à protéger.
3. **Que signifie HAM ?** C’est l’étiquette d’un message jugé légitime dans le corpus. Elle ne garantit pas l’innocuité d’un lien.
4. **Pourquoi UCI ?** La collection est publique, annotée, de taille adaptée aux ordinateurs étudiants et accompagnée d’une référence et d’une licence.
5. **Comment prouver que vous avez utilisé le même fichier ?** Comparer l’empreinte SHA-256 du brut à celle enregistrée et vérifier les CSV produits. Une empreinte seule ne remplace pas la confiance dans la source.
6. **Comment gérez-vous les doublons ?** Comparer des clés NFKC avec casse et blancs normalisés avant toute séparation, puis conserver une seule ligne par clé non ambiguë.
7. **Que devient un texte étiqueté des deux façons ?** Toutes ses occurrences sont exclues et le groupe est compté pour ne pas introduire une décision arbitraire.
8. **Avez-vous éliminé toute ressemblance entre ensembles ?** Non. Deux variantes d’une même campagne peuvent contenir des numéros distincts. Il faudrait grouper les campagnes pour tester un scénario plus exigeant.
9. **Pourquoi une séparation stratifiée ?** Pour limiter les variations de proportion de la classe minoritaire entre sous-ensembles.
10. **Pourquoi explorer uniquement l’apprentissage ?** Une observation sur le test pourrait guider le choix des variables et biaiser l’estimation finale.

## Représentation

11. **Est-ce que mettre en minuscules détruit un indice ?** Oui. La branche numérique mesure aussi la proportion de majuscules sur le texte brut.
12. **Pourquoi conserver les chiffres ?** Certains indiquent des tarifs ou des appels. D’autres appartiennent à des horaires légitimes. L’association s’apprend dans le contexte.
13. **Quelle différence entre racinisation et lemmatisation ?** La première applique des réductions morphologiques. La seconde cherche une entrée lexicale et dépend de ressources linguistiques.
14. **Pourquoi ne pas supprimer tous les mots fréquents ?** Une négation ou une expression courte peut changer le sens. Il faut mesurer la variation sur les mêmes plis.
15. **Que vaut l’IDF lissé d’un terme présent partout ?** ln((N+1)/(N+1))+1 = 1. Le terme n’est donc pas annulé.
16. **À quoi sert la normalisation L2 ?** Elle divise le vecteur non nul par sa longueur euclidienne et réduit l’influence de la taille du document.
17. **Que faire d’un terme inconnu ?** Le vocabulaire ajusté l’ignore. Des fragments de caractères ou des indicateurs numériques peuvent rester informatifs.
18. **Quelle différence entre unigramme et bigramme ?** Un unigramme est une unité isolée. Un bigramme représente deux unités consécutives.
19. **Pourquoi une matrice creuse ?** Chaque SMS n’active qu’une petite fraction du vocabulaire. Stocker les entrées non nulles limite le coût mémoire.
20. **Qu’est-ce qu’une fuite par le vocabulaire ?** Apprendre les termes, leur fréquence ou leur IDF avant la validation permettrait aux exemples de validation d’influencer les caractéristiques.

## Modélisation

21. **Quel est le rôle de DummyClassifier ?** Mesurer la performance d’une règle triviale. Si la majorité est HAM, le rappel spam de cette règle est nul.
22. **Pourquoi « naïf » dans Naive Bayes ?** Le modèle suppose l’indépendance conditionnelle des variables sachant la classe, approximation souvent fausse pour des mots voisins.
23. **Pourquoi lisser les comptes ?** Pour éviter qu’un terme absent d’une classe ne ramène toute sa vraisemblance estimée à zéro.
24. **Que fait ComplementNB ?** Il calcule les poids d’une classe à partir des statistiques de son complément, ce qui peut être utile sur données déséquilibrées.
25. **Que minimise la régression logistique ?** Une perte logarithmique pénalisée. La sigmoïde relie le score linéaire à une probabilité conditionnelle modélisée.
26. **Qu’est-ce qu’une marge SVM ?** Une séparation géométrique autour de l’hyperplan. Un paramètre C élevé pénalise davantage les violations de marge.
27. **Comment un arbre choisit-il un test ?** Il recherche une réduction pondérée de l’impureté des groupes enfants, ici selon Gini.
28. **Pourquoi agréger plusieurs arbres ?** Des arbres différents peuvent réduire la variance de l’estimation agrégée. Des arbres très corrélés limitent ce gain.
29. **Comment traitez-vous le déséquilibre ?** Plis stratifiés, scores centrés sur SPAM et poids équilibrés sur plusieurs classifieurs. Aucun suréchantillonnage du test.
30. **Comment le gagnant est-il choisi ?** Par F1 spam moyen en validation croisée, avec la précision comme second critère. Les autres indicateurs servent à discuter le compromis.
31. **Le meilleur score de validation est-il sans biais ?** Il peut être optimiste après comparaison de plusieurs configurations. Le test réservé mesure la chaîne figée.
32. **Pourquoi conserver une graine ?** Pour reproduire les partitions et l’aléa des algorithmes. Les versions logicielles et le matériel peuvent encore modifier certains calculs et durées.

## Évaluation et explication

33. **Quel est le risque d’un faux positif ?** Un message légitime peut être écarté. Le prototype fournit une recommandation et ne supprime aucun SMS réel.
34. **Dix vrais positifs et deux fausses alertes donnent quelle précision ?** 10/12, soit environ 83,33 %. Le rappel nécessite aussi le nombre de spams manqués.
35. **Pourquoi la moyenne harmonique ?** Elle pénalise une forte dissymétrie. Avec précision 1 et rappel 0,5, F1 vaut environ 0,667.
36. **F1 macro et F1 spam sont-ils identiques ?** Non. Le premier donne le même poids aux F1 de chaque classe. Le second s’intéresse à la classe positive.
37. **Pourquoi afficher une courbe précision-rappel ?** Quand les négatifs sont nombreux, un faible taux de faux positifs peut encore représenter beaucoup de fausses alertes.
38. **Une estimation de 90 % garantit-elle un spam ?** Non. Sur de nombreuses observations comparables bien calibrées, environ neuf sur dix devraient être positives.
39. **Comment calibrer sans utiliser le test ?** Ajuster une sigmoïde sur les scores produits pour chaque exemple par un modèle qui ne l’a pas vu dans son pli d’ajustement.
40. **Pourquoi la décision et le seuil de 50 % peuvent-ils différer ?** La frontière du classifieur et la sigmoïde calibrée sont ajustées séparément. La classe affichée suit predict.
41. **Comment expliquer une variable linéaire ?** Multiplier son poids par sa valeur transformée. La somme de toutes les contributions et de la constante redonne le score, contrairement à la seule liste des termes principaux.
42. **Une contribution démontre-t-elle une cause ?** Non. Elle décrit une association dans le calcul du modèle et peut être partagée entre variables corrélées.
43. **Comment lire une courbe d’apprentissage ?** Comparer entraînement et validation à plusieurs tailles. Un écart persistant peut signaler un surapprentissage.

## Implémentation et perspectives

44. **Pourquoi SQLite ?** La démonstration mono-utilisateur tient dans un fichier transactionnel. Une forte concurrence en écriture justifierait de revoir cette décision.
45. **Quels risques présentent les fichiers Joblib ?** Ils peuvent déclencher du code lors du chargement. Le service refuse les versions sans authentification locale valide. La clé doit rester protégée.
46. **Comment éviter qu’un CSV déclenche une formule ?** Échapper les guillemets, entourer chaque champ et neutraliser les préfixes de formule, même après des blancs.
47. **Pourquoi ne pas réentraîner avec chaque avis ?** Une correction peut être fausse ou malveillante. Elle nécessite validation, provenance et nouveau protocole indépendant.
48. **Le français de l’interface signifie-t-il que le modèle reconnaît le français ?** Non. Chaque langue exige un corpus autorisé, une analyse linguistique et des essais séparés.
49. **Pourquoi isoler le courriel ?** Structure MIME, longueur, en-têtes et biais de collecte diffèrent. Un indice d’annotation dans les en-têtes pourrait révéler directement la classe.
50. **Quelle expérience réaliser ensuite ?** Constituer un corpus récent autorisé, grouper les campagnes et mesurer sur une période future le rappel, les fausses alertes et la dérive de calibration.
