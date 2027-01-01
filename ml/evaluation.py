import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn import metrics as m
from sklearn.calibration import calibration_curve
from sklearn.model_selection import learning_curve
from sklearn.metrics import make_scorer
from ml.dataset import SEED


def evaluate(y, labels, p, folder):
    cm = m.confusion_matrix(y, labels, labels=[0, 1])
    tn, fp, fn, tp = map(int, cm.ravel())
    precision, recall, _ = m.precision_recall_curve(y, p)
    metrics = dict(
        accuracy=m.accuracy_score(y, labels),
        precision=m.precision_score(y, labels, zero_division=0),
        recall=m.recall_score(y, labels, zero_division=0),
        f1=m.f1_score(y, labels, zero_division=0),
        macro_f1=m.f1_score(y, labels, average="macro"),
        roc_auc=m.roc_auc_score(y, p),
        pr_auc=m.auc(recall, precision),
        ap=m.average_precision_score(y, p),
        brier=m.brier_score_loss(y, p),
        tn=tn,
        fp=fp,
        fn=fn,
        tp=tp,
    )
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["HAM", "SPAM"],
        yticklabels=["HAM", "SPAM"],
    )
    plt.xlabel("Prediction")
    plt.ylabel("Reference")
    save(folder, "confusion")
    m.RocCurveDisplay.from_predictions(y, p)
    save(folder, "roc")
    m.PrecisionRecallDisplay.from_predictions(y, p)
    save(folder, "pr")
    observed, forecast = calibration_curve(y, p, n_bins=10)
    plt.plot(forecast, observed, "o-")
    plt.plot([0, 1], [0, 1], "--")
    plt.xlabel("Mean predicted spam probability")
    plt.ylabel("Observed spam frequency")
    save(folder, "calibration")
    metrics["calibration"] = [dict(predicted=a, observed=b) for a, b in zip(forecast, observed)]
    return metrics


def save(folder, name):
    plt.tight_layout()
    plt.savefig(folder / f"{name}.png", dpi=150)
    plt.close()


def diagnostics(pipe, x, y, folds, folder):
    sizes, train, val = learning_curve(
        pipe,
        x,
        y,
        train_sizes=[0.25, 0.55, 1.0],
        cv=folds,
        shuffle=True,
        random_state=SEED,
        scoring=make_scorer(m.f1_score, zero_division=0),
        error_score="raise",
    )
    plt.plot(sizes, train.mean(axis=1), "o-", label="Train")
    plt.plot(sizes, val.mean(axis=1), "o-", label="Validation")
    plt.xlabel("Training examples")
    plt.ylabel("Spam F1")
    plt.legend()
    save(folder, "learning")
    model = pipe[1]
    if hasattr(model, "coef_"):
        weights = model.coef_[0]
    elif hasattr(model, "feature_log_prob_"):
        weights = model.feature_log_prob_[1] - model.feature_log_prob_[0]
    elif hasattr(model, "feature_importances_"):
        weights = model.feature_importances_
    else:
        return
    series = pd.Series(weights, index=pipe[0].get_feature_names_out())
    series.loc[series.abs().nlargest(20).index].sort_values().plot.barh(figsize=(9, 6))
    plt.xlabel("Feature weight / tree importance")
    save(folder, "importance")
