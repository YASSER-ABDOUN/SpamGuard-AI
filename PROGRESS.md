# SpamGuard AI · plan et journal

## État de livraison

Phases 1 à 10 réalisées localement. Le journal chronologique ci-dessous conserve les étapes intermédiaires. La version de référence est 20270101T215418499291Z. Consulter [les résultats](docs/resultats.md), le [mémoire](docs/memoire.md) et le [guide utilisateur](docs/user-guide/README.md).

### Vérifications finales

- Installation dans un venv Python 3.13.9 et Node 24.15.0. Dépendances contrôlées par pip check. Empreintes source et partitions dans reports/dataset.json.
- Notebook exécuté et figures exportées. Comparaison de sept familles et quinze configurations sur cinq plis. Calibration hors pli et évaluation du gagnant.
- Ruff, ESLint, vérification TypeScript et compilation Vite réussis.
- Pytest 15/15, dont intégrité des partitions, sérialisation, API et deux démarrages dans des processus indépendants. Une dépréciation interne au client de test Starlette/AnyIO reste visible.
- Vitest 5/5 et scénario Playwright Chrome 1/1. Navigation des neuf pages, interface française sur mobile, thèmes, prédiction, avis, lot CSV et téléchargement. Défauts de retour à la ligne sur mobile et contour du graphique corrigés. Captures dans docs/user-guide.
- Vérification complète de l’administration par python scripts/verify_job.py dans une copie jetable. Refus du second travail concurrent, entraînement, enregistrement, activation et prédiction réussis. Même prédicteur et mêmes scores que le premier essai. Ce contrôle ne constitue pas une seconde population de test.

### Limites et reprise

Docker indisponible sur cette machine. Scripts Unix, déploiement Compose et CI distante non exécutés. Les commandes Windows ont été exécutées par étapes. Une réinstallation propre sur une autre machine reste à vérifier. PostgreSQL, courriel intégré, SMS français et arabes hors périmètre validé. Confirmer les noms des quatre étudiants et de l’encadrant, les références complémentaires et les règles du mémoire. Revoir les erreurs selon le protocole du chapitre 17.

Depuis la racine Windows, lancer `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1` puis ouvrir http://127.0.0.1:8000. Sur une nouvelle copie exécuter setup.ps1 avant start.ps1. Les commandes de vérification et l’arborescence sont dans README.md. La commande `python scripts/package_source.py` reconstitue la distribution source sans clés, base ou modèles.

## Journal chronologique

Travail dans le dossier courant. Aucune publication. Cible locale, SMS anglais uniquement.

1. Initialiser les dépendances et la structure.
2. Télécharger, contrôler, dédupliquer et séparer UCI puis explorer le train.
3. Vérifier le prétraitement et les représentations creuses.
4. Comparer sept familles par validation croisée, choisir sur F1 spam.
5. Évaluer le gagnant sur le test, exporter et vérifier le rechargement.
6. Construire le service FastAPI, les migrations et la gestion locale.
7. Réaliser les neuf écrans bilingues.
8. Intégrer client, API et modèle réel.
9. Tester confidentialité, erreurs, navigateur et builds.
10. Livrer mémoire, guide, scripts et déploiement optionnel.

En cours · phase 1. Dossier initial vide. Reste · étapes 2 à 10.
Premier contrôle · versions locales de Python, Node et Git.

Phase 1 · Git local, Python 3.13 et Node 24. npm installé. Pip en cours. Archive UCI reçue et hachée. Phases 2 à 6 · code écrit, validation en attente des dépendances. Commandes de reprise dans le venv · python -m ml.dataset, python -m ml.explore, python -m ml.train. Phase 7 · interface en cours.
Phase 7 · neuf pages React, tests Vitest 5/5. Correction de compatibilité motion-dom. TypeScript, ESLint et Vite réussis. Phases 8 et 9 · tests rédigés, intégration en attente de pip. Archives Apache séparées téléchargées. Phase 10 · scripts locaux et Docker rédigés. Docker absent.
Phases 2 et 3 · 5574 lignes, 415 doublons, 0 conflit. 4127 apprentissage et 1032 test. 6 tests de préparation et variables réussis. Pip check valide. Notebook et expériences lancés. Mémoire, glossaire, 50 questions, sept diagrammes et guides écrits.
Notebook exécuté et cinq figures exportées. Ruff réussi. Test de service sans modèle réussi. Étude courriel Apache terminée hors application, 3150 corps uniques, 630 en test, 18 FP et 1 FN. Validation des sept familles SMS en cours.
Phases 4 et 5 terminées. 15 configurations, SVM linéaire C=2 gagnant avec F1 CV 96,69 %. Test de 1032 SMS, TN 903 FP 1 FN 6 TP 122. Latence médiane de 5,04 ms. Version signée, graphiques et rapports exportés. Phase 9 · vérifications finales en cours.
