"""Run a bounded, reproducible search. No test examples enter model selection."""

import json
import shutil
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
from time import perf_counter
import pandas as pd
import numpy as np
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB, ComplementNB
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import make_scorer, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, GridSearchCV, cross_val_predict
from threadpoolctl import threadpool_limits
from ml.features import features
from ml.dataset import REPORT, SEED, read, FIG
from ml.inference import ART, STATE, store, load, predict
from ml.evaluation import diagnostics, evaluate


def candidates():
    yield "Dummy", "bow", DummyClassifier(strategy="most_frequent"), {}
    yield "Multinomial NB", "bow", MultinomialNB(), {"alpha": [0.1, 1.0]}
    for mask in [False, True]:
        yield "Complement NB", "word", ComplementNB(), {"alpha": [0.1, 0.5], "mask": [mask]}
    yield (
        "Logistic Regression",
        "hybrid",
        LogisticRegression(max_iter=500, class_weight="balanced", random_state=SEED),
        {"C": [1.0, 5.0]},
    )
    yield (
        "Linear SVM",
        "hybrid",
        LinearSVC(class_weight="balanced", random_state=SEED),
        {"C": [0.5, 2.0]},
    )
    yield (
        "Random Forest",
        "bow",
        RandomForestClassifier(n_estimators=70, class_weight="balanced", random_state=SEED),
        {"min_samples_leaf": [1, 2]},
    )
    yield (
        "Decision Tree",
        "bow",
        DecisionTreeClassifier(class_weight="balanced", random_state=SEED),
        {"max_depth": [20, None]},
    )


def choose_index(cv):
    return max(
        range(len(cv["params"])),
        key=lambda i: (cv["mean_test_f1"][i], cv["mean_test_precision"][i]),
    )


def compare(x, y, folds, cache):
    rows = []
    winner = None
    rank = (-1, -1)
    scoring = dict(
        f1="f1",
        precision=make_scorer(precision_score, zero_division=0),
        recall=make_scorer(recall_score, zero_division=0),
        accuracy="accuracy",
        macro_f1="f1_macro",
    )
    for name, kind, model, grid in candidates():
        mask = grid.pop("mask", [True])[0]
        print(name, kind, mask, flush=True)
        pipe = Pipeline(
            [("features", features(kind, mask, kind == "hybrid")), ("model", model)], memory=cache
        )
        search = GridSearchCV(
            pipe,
            {"model__" + k: v for k, v in grid.items()},
            cv=folds,
            scoring=scoring,
            refit=choose_index,
            n_jobs=1,
            error_score="raise",
        ).fit(x, y)
        cv = search.cv_results_
        for i, params in enumerate(cv["params"]):
            stats = {metric: float(cv["mean_test_" + metric][i]) for metric in scoring}
            rows.append(
                dict(
                    name=name,
                    kind=kind,
                    mask=mask,
                    params=params,
                    **stats,
                    std=float(cv["std_test_f1"][i]),
                    fit_s=float(cv["mean_fit_time"][i]),
                    folds=[float(cv[f"split{k}_test_f1"][i]) for k in range(5)],
                )
            )
        row = rows[len(rows) - len(cv["params"]) + search.best_index_]
        if (row["f1"], row["precision"]) > rank:
            rank = (row["f1"], row["precision"])
            winner = (search.best_estimator_, row)
    return *winner, sorted(rows, key=lambda r: (r["f1"], r["precision"]), reverse=True)


def train():
    start = perf_counter()
    version = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    folder = REPORT / "metrics" / version
    folder.mkdir(parents=True)
    target = ART / version
    target.mkdir(parents=True)
    df = read()
    x = df.text.to_numpy()
    y = (df.label == "spam").astype(int).to_numpy()
    folds = StratifiedKFold(5, shuffle=True, random_state=SEED)
    with TemporaryDirectory(dir=STATE) as memory:
        pipe, best, rows = compare(x, y, folds, memory)
        print("Selected", best, flush=True)
        pd.DataFrame(rows).to_csv(folder / "comparison.csv", index=False)
        method = "decision_function" if hasattr(pipe, "decision_function") else "predict_proba"
        oof = cross_val_predict(pipe, x, y, cv=folds, method=method)
        if oof.ndim == 2:
            oof = oof[:, 1]
        calibrator = LogisticRegression(random_state=SEED).fit(oof.reshape(-1, 1), y)
        diagnostics(pipe, x, y, folds, folder)
        pipe.memory = None
    bundle = dict(pipe=pipe, calibrator=calibrator, names=pipe[0].get_feature_names_out())
    path = target / "sms.joblib"
    signature = store(path, bundle)
    restored = load(version, signature)
    assert np.array_equal(pipe.predict(x[:20]), restored["pipe"].predict(x[:20]))
    training = perf_counter() - start
    # Final assessment begins here, after all choices and calibration are frozen.
    test = read("test")
    truth = (test.label == "spam").astype(int).to_numpy()
    results = predict(restored, test.text.tolist())
    labels = np.array([r["label"] == "spam" for r in results], dtype=int)
    prob = np.array([r["probability"] for r in results])
    metrics = evaluate(truth, labels, prob, folder)
    latency = [predict(restored, [t])[0]["ms"] for t in test.text[:100]]
    metrics.update(
        training_s=training, latency_ms=float(np.median(latency)), size_bytes=path.stat().st_size
    )
    mistakes = pd.DataFrame(
        [
            dict(
                index=i,
                expected=int(truth[i]),
                predicted=int(labels[i]),
                probability=prob[i],
                **results[i]["indicators"],
            )
            for i in np.flatnonzero(truth != labels)
        ]
    )
    mistakes.to_csv(folder / "errors.csv", index=False)
    (folder / "errors.md").write_text(
        f"# Error analysis\n\nFalse positives {metrics['fp']}, missed spam {metrics['fn']}. Rows indexed from zero in test.csv. Descriptive only.\n\n"
        + (mistakes.groupby("expected").mean().T.to_string() if len(mistakes) else "No errors")
    )
    pd.DataFrame([{k: v for k, v in metrics.items() if k != "calibration"}]).to_csv(
        folder / "test.csv", index=False
    )
    report = dict(
        version=version,
        created=datetime.now(timezone.utc).isoformat(),
        best=best,
        rows=rows,
        metrics=metrics,
        seed=SEED,
        sklearn=sklearn.__version__,
        dataset=json.loads((REPORT / "dataset.json").read_text()),
    )
    (folder / "results.json").write_text(json.dumps(report, indent=2))
    for chart in folder.glob("*.png"):
        shutil.copyfile(chart, FIG / chart.name)
    manifest = target / "manifest.json"
    temp = manifest.with_suffix(".tmp")
    temp.write_text(json.dumps(dict(signature=signature, **report)))
    temp.replace(manifest)
    print(version, metrics, flush=True)
    return version


if __name__ == "__main__":
    STATE.mkdir(exist_ok=True)
    with closing(sqlite3.connect(STATE / "training-lock.db", timeout=0)) as lock:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            raise RuntimeError("Training already running, or lock unavailable") from exc
        with threadpool_limits(limits=1):
            train()
