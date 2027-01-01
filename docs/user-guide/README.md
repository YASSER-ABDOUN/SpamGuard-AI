# Guide de démonstration

Captures du scénario Playwright dans une base isolée avec les exemples de démonstration.

[Tableau de bord vide](dashboard.png) · [Résultat avec explication](Detector.png) · [Interface mobile en français](mobile.png)

## Démarrage

Dans le dossier de travail déjà installé, exécuter start.ps1 avec PowerShell ou sh start.sh avec un terminal Unix. Laisser le processus tourner et ouvrir http://127.0.0.1:8000. En cas de port occupé, arrêter la précédente instance avec Ctrl+C. Garder une seule instance de démonstration.

## Parcours conseillé

1. **Tableau de bord** — le total inclut les prédictions individuelles et les lignes valides des lots conservées. La période filtre le graphique d’activité. La répartition et les quatre compteurs portent sur l’historique conservé. Le bandeau de performance provient du test final du modèle actif.
2. **Détecteur** — choisir un exemple anglais ou saisir un SMS. Comparer la classe et P(spam). Ouvrir les indicateurs et lire les termes. Les préfixes word, char et numeric indiquent respectivement les séquences de mots, les fragments de caractères et les mesures numériques. La couleur indique le sens de la contribution. Exporter uniquement un exemple non sensible.
3. **Analyse par lot** — préparer un fichier CSV UTF-8 sur le modèle suivant. Ces lignes de démonstration ne servent ni à l’entraînement ni à l’évaluation.

```csv
id,sms
1,"See you at the library, after class"
2,
3,"Free prize! Call now to claim"
```

Faire glisser le fichier, choisir sms, lancer l’analyse. La ligne vide est signalée. Le téléchargement porte sur toutes les lignes, y compris les erreurs. La recherche et la pagination restent locales au navigateur.

4. **Historique** — les dates de filtrage sont en UTC. La recherche ne retrouve que les textes explicitement conservés. Ouvrir une analyse pour revoir la classe et sa version. Le fichier CSV porte sur tous les résultats répondant aux filtres. Une suppression individuelle demande confirmation. La purge totale requiert aussi la clé.
5. **Avis** — le bouton Incorrect propose l’autre classe dans le cas binaire. Une nouvelle correction réinitialise le statut de vérification. Vérifier uniquement les avis justifiables. Un identifiant sans texte ne suffit pas à rendre un jugement indépendant. Le téléchargement porte uniquement sur les avis vérifiés.
6. **Laboratoire** — déplier le nom d’un classifieur pour lire les cinq scores. Choisir une figure, une version et examiner ses paramètres. Lancer un nouveau travail uniquement quand une nouvelle campagne est justifiée. Son état est consultable même après changement de page. Une version terminée peut être activée par l’administrateur.
7. **Jeu de données** — contrôler les exclusions et lire la distribution des valeurs par borne supérieure. Les exemples appartiennent au train. Ne pas recopier de données personnelles dans les diapositives.
8. **Paramètres** — choisir langue et thème. Les changements sensibles exigent la clé du fichier local .runtime/admin.key. Utiliser Valeurs par défaut puis Enregistrer pour réinitialiser. La réduction de la durée peut supprimer immédiatement les anciennes analyses.
9. **À propos** — reprendre les limites avant de conclure. Le modèle n’évalue ni la véracité de l’expéditeur ni la sécurité des liens.

## Après la soutenance

Supprimer les exemples de démonstration depuis l’historique si souhaité. Protéger les fichiers exportés séparément. Fermer le serveur avec Ctrl+C. Ne jamais joindre le dossier .runtime à une remise publique. La reconstruction se fait avec les scripts et le corpus autorisé.
