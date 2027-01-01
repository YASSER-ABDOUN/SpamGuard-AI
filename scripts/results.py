"""Créer le chapitre quantitatif à partir d'une campagne terminée."""

import csv
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[1]
file = sorted((root / "reports/metrics").glob("*/results.json"))[-1]
run = json.loads(file.read_text())
m = run["metrics"]
data = run["dataset"]
best = run["best"]
rows = run["rows"]


def pct(x):
    return f"{100 * x:.2f} %".replace(".", ",")


def total(part):
    return sum(data[part].values())


text = f"""# Résultats de la campagne {run["version"]}

Les chiffres proviennent de [results.json](../reports/metrics/{run["version"]}/results.json). Version scikit-learn {run["sklearn"]}, graine {run["seed"]}. Ces mesures portent sur cette exécution.

## Population

|Étape|HAM|SPAM|Total|
|---|---:|---:|---:|
|Source|{data["original"]["ham"]}|{data["original"]["spam"]}|{data["raw"]}|
|Apprentissage|{data["train"]["ham"]}|{data["train"]["spam"]}|{total("train")}|
|Test|{data["test"]["ham"]}|{data["test"]["spam"]}|{total("test")}|

Valeurs manquantes {data["missing"]}, répétitions au-delà de la première occurrence {data["duplicates"]}, groupes contradictoires {data["conflicts"]} ({data["conflicting_rows"]} lignes). Après nettoyage, {data["clean"]} SMS distincts. Les groupes contradictoires incluent déjà leurs répétitions.

## Comparaison sur cinq plis du train

Chaque ligne indique la meilleure configuration de sa famille. Voir [toutes les configurations](../reports/metrics/{run["version"]}/comparison.csv) pour les hyperparamètres et les cinq scores individuels.

|Méthode|Variables|F1 spam|Écart-type|Précision|Rappel|Exactitude|
|---|---|---:|---:|---:|---:|---:|
"""
seen = set()
for row in rows:
    if row["name"] in seen:
        continue
    seen.add(row["name"])
    text += f"|{row['name']}|{row['kind']}|{pct(row['f1'])}|{pct(row['std'])}|{pct(row['precision'])}|{pct(row['recall'])}|{pct(row['accuracy'])}|\n"
text += f"""
La chaîne **{best["name"]}** obtient le premier rang selon le critère annoncé. Paramètres optimisés {best["params"]}. Le deuxième classifieur distinct atteint un F1 de {pct(next(r["f1"] for r in rows if r["name"] != best["name"]))}. Les plis partagent une partie de leurs données d’ajustement. Ce classement ne constitue pas un test de significativité.

### Effet du masquage avec Complement NB

"""
for alpha in [0.1, 0.5]:
    pair = {
        r["mask"]: r
        for r in rows
        if r["name"] == "Complement NB" and r["params"]["model__alpha"] == alpha
    }
    diff = [a - b for a, b in zip(pair[True]["folds"], pair[False]["folds"])]
    text += f"- α = {alpha} · F1 avec masquage {pct(pair[True]['f1'])}, sans masquage {pct(pair[False]['f1'])}. Écart apparié moyen {100 * mean(diff):+.2f} points. Amélioration sur {sum(d > 0 for d in diff)} plis sur cinq.\n"
text += f"""
## Test du gagnant figé

|Référence / Prédiction|HAM|SPAM|
|---|---:|---:|
|HAM|{m["tn"]}|{m["fp"]}|
|SPAM|{m["fn"]}|{m["tp"]}|

Exactitude **{pct(m["accuracy"])}** · Précision spam **{pct(m["precision"])}** · Rappel **{pct(m["recall"])}** · F1 spam **{pct(m["f1"])}** · Macro F1 {pct(m["macro_f1"])}.

ROC-AUC {m["roc_auc"]:.4f}, aire PR trapézoïdale {m["pr_auc"]:.4f}, précision moyenne {m["ap"]:.4f}, score de Brier {m["brier"]:.5f}. Le taux de base du train comme prévision constante donnerait sur ce test un Brier de {(data["test"]["spam"] * (1 - data["train"]["spam"] / total("train")) ** 2 + data["test"]["ham"] * (data["train"]["spam"] / total("train")) ** 2) / total("test"):.5f}. Une valeur plus basse est préférable. Ce score combine discrimination et calibration. Examiner aussi la courbe de fiabilité.

L’entraînement avec comparaison et diagnostics a duré {m["training_s"]:.2f} s. La latence médiane d’une prédiction est de {m["latency_ms"]:.3f} ms. Le fichier signé occupe {m["size_bytes"]} octets. Ces mesures dépendent de la machine et de la charge.

## Discussion

Le nombre de fausses alertes atteint {m["fp"]} sur {data["test"]["ham"]} messages légitimes, soit {pct(m["fp"] / data["test"]["ham"])}. Le filtre laisse passer {m["fn"]} spams sur {data["test"]["spam"]}, soit {pct(m["fn"] / data["test"]["spam"])}. Les dénominateurs diffèrent. Les [indices et indicateurs des erreurs](../reports/metrics/{run["version"]}/errors.csv) permettent d’étudier ces cas localement. Le projet ne permet pas de chiffrer le coût social relatif de chaque erreur.

Écart F1 test moins validation {100 * (m["f1"] - best["f1"]):+.2f} points. Le tirage, le réajustement sur plus d’exemples et la sélection parmi plusieurs configurations peuvent contribuer à cet écart. Une seule partition ne permet pas d’attribuer une cause.

"""
with (file.parent / "errors.csv").open(encoding="utf8") as stream:
    missed = [row for row in csv.DictReader(stream) if row["expected"] == "1"]
if missed:
    no_digits = sum(int(r["digits"]) == 0 for r in missed)
    high_probability = sum(float(r["probability"]) >= 0.5 for r in missed)
    text += f"""Parmi les {len(missed)} spams manqués, {no_digits} ne contiennent aucun chiffre. L’absence de chiffres pourrait fragiliser certaines décisions. Cette observation sur quelques erreurs ne démontre aucune causalité. Pour la vérifier, il faudrait préparer une ablation de la branche numérique sur de nouvelles données.

Pour {high_probability} de ces erreurs, la probabilité calibrée atteint au moins 50 %. Le classifieur prend sa décision sur son score brut. Le calibrateur estime séparément une fréquence conditionnelle. Modifier le seuil après inspection de ces exemples introduirait un biais. Le rapport conserve donc la règle définie avant le test.

"""
for name, title in [
    ("confusion", "Matrice de confusion"),
    ("roc", "Courbe ROC"),
    ("pr", "Précision et rappel"),
    ("calibration", "Calibration"),
    ("learning", "Apprentissage"),
    ("importance", "Poids des variables"),
]:
    path = file.parent / f"{name}.png"
    if path.exists():
        text += f"![{title}](../reports/metrics/{run['version']}/{name}.png)\n\n"
mail = root / "reports/mail.json"
if mail.exists():
    study = json.loads(mail.read_text())
    text += f"""## Étude courriel indépendante

Le [rapport Apache](../reports/mail.json) contient {study["clean"]} corps distincts après nettoyage, dont {study["training"]} pour l’apprentissage. ComplementNB obtient un F1 spam moyen de {pct(study["cv_f1"])} sur cinq plis et {pct(study["test"]["1"]["f1-score"])} sur son propre test. Le domaine, le corpus et les transformations diffèrent du SMS. Les fils de discussion proches peuvent subsister. Cette étude historique ne valide pas l’usage sur une boîte actuelle. La fonction courriel reste désactivée.
"""
(root / "docs/resultats.md").write_text(text, encoding="utf8")
print(file)
