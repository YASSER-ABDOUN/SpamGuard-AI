# Conception de SpamGuard AI

Les diagrammes Mermaid décrivent l’installation locale mono-utilisateur. Les graphes de cas d’utilisation, d’activité et de déploiement reprennent les conventions UML sous forme de graphes Mermaid.

## Cas d’utilisation

```mermaid
flowchart LR
  U[Utilisateur local]
  A[Administrateur local]
  subgraph Application
    P([Analyser un SMS])
    B([Traiter un lot])
    H([Consulter et effacer une analyse])
    F([Corriger une prédiction])
    E([Explorer les données])
    R([Vérifier un avis])
    T([Entraîner et activer une version])
    C([Gérer la conservation et la purge])
    K([Vérifier la clé locale])
  end
  U --> P & B & H & F & E
  A --> R & T & C
  R & T & C -. include .-> K
```

## Classes du domaine

```mermaid
classDiagram
  class Model {
    +String id
    +String name
    +String signature
    +JSON config
  }
  class Experiment {
    +int id
    +JSON details
  }
  class Evaluation {
    +int id
    +JSON metrics
  }
  class Prediction {
    +int id
    +String label
    +float probability
    +String message
    +float ms
  }
  class Feedback {
    +int id
    +String suggested
    +bool reviewed
  }
  class Settings {
    +JSON prefs
    +String active
  }
  Model "1" --> "*" Experiment
  Model "1" --> "1" Evaluation
  Model "1" --> "*" Prediction
  Prediction "1" --> "0..1" Feedback
  Settings --> "0..1" Model
```

## Séquence de prédiction

```mermaid
sequenceDiagram
  actor U as Étudiant
  participant R as React
  participant A as FastAPI
  participant D as SQLite
  participant M as Pipeline
  U->>R: SMS anglais
  R->>A: POST /api/predict
  alt Texte invalide
    A-->>R: 422
  else Texte valide
    A->>D: Préférences et version
    alt Version indisponible
      A-->>R: 503
    else Version vérifiée
      A->>M: transform, predict et calibration
      M-->>A: Classe, estimation et termes
      opt Historique actif
        A->>D: INSERT avec ou sans texte
      end
      A-->>R: Résultat JSON
      R-->>U: Décision expliquée
    end
  end
```

## Activité d’un lot

```mermaid
flowchart TD
  D([Début]) --> U[Lire les octets CSV en mémoire]
  U --> V{Taille, encodage et en-têtes conformes ?}
  V -- Non --> X[413 ou 422]
  V -- Oui --> C[Choisir une colonne]
  C --> L{Ligne valide ?}
  L -- Non --> E[Marquer la ligne en erreur]
  L -- Oui --> A[Ajouter au lot valide]
  A & E --> S{Autre ligne ?}
  S -- Oui --> L
  S -- Non --> P[Prédire les lignes valides]
  P --> T[Réunir les résultats dans leur ordre initial]
  T --> F[Neutraliser les formules à l’export]
  X & F --> Z([Fin])
```

## Déploiement

```mermaid
flowchart LR
  subgraph PC[Ordinateur local]
    N[Navigateur]
    subgraph Service[Uvicorn sur 127.0.0.1 port 8000]
      UI[Distribution Vite]
      API[FastAPI]
      M[Pipeline scikit-learn en mémoire]
    end
    DB[(SQLite)]
    J[Processus Python de formation]
    FS[(Versions signées et rapports)]
    N -->|HTTP| UI
    N -->|JSON ou CSV| API
    API --> M & DB & J
    J --> FS
    FS --> M
  end
  U[UCI] -->|Acquisition initiale| D[(Corpus local)]
  D --> J
```

## Schéma relationnel

```mermaid
erDiagram
  models ||--o{ predictions : produit
  models ||--o{ experiments : compare
  models ||--|| evaluations : mesure
  models o|--o| settings : actif
  predictions ||--o| feedback : recoit
  models {
    string id PK
    datetime created
    string name
    string signature
    json config
  }
  predictions {
    int id PK
    string model FK
    datetime created
    string label
    float probability
    float ms
    int length
    text message
  }
  feedback {
    int id PK
    int prediction FK,UK
    string suggested
    bool reviewed
    datetime created
  }
  settings {
    int id PK
    string active FK
    json prefs
    datetime created
  }
  experiments {
    int id PK
    string model FK
    json details
    datetime created
  }
  evaluations {
    int id PK
    string model FK,UK
    json metrics
    datetime created
  }
```

## Pipeline scientifique

```mermaid
flowchart TD
  U[Archive UCI] --> Q[SHA-256, schéma, conflits, doublons]
  Q --> T[80 % apprentissage] & X[20 % test réservé]
  T --> E[Exploration et hypothèses]
  E --> V[5 plis stratifiés communs]
  V --> P[Ajuster vecteurs puis classifieur sur 4 plis]
  P --> O[Mesurer sur le pli restant]
  O --> G[Choisir F1 puis précision]
  G --> C[Calibration sur scores hors pli]
  G --> F[Réajuster le gagnant sur tout le train]
  C & F --> B[Version figée]
  B & X --> R[Évaluation finale]
  R --> A[Rapports et registre]
```
