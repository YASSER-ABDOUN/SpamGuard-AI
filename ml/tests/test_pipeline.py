import json
import numpy as np
import pytest
from scipy.sparse import issparse
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from ml.dataset import clean, read, canonical, REPORT
from ml.features import normalize, features, indicators
from ml.inference import load, predict, ART, contributions


def test_invalid_rows_and_conflicts():
    df, q = clean(["ham\t A", "ham\tａ ", "spam\tA", "ham\t", "spam\tb", "ham\tc"])
    assert list(df.text) == ["b", "c"]
    assert (q["duplicates"], q["conflicts"], q["missing"]) == (2, 1, 1)
    for invalid in ["junk", "unsure\tHi"]:
        with pytest.raises(ValueError):
            clean([invalid])


def test_signal_preservation():
    value = normalize("  ＦＲＥＥ   £99! bob@example.org +123456789 www.test.org ")
    assert value == "free moneytoken 99 ! emailtoken phonetoken urltoken"
    assert normalize("THE cars", stop=True, morph="stem") == "car"
    assert normalize("a  1!", mask=False) == "a 1 !"
    assert indicators("AB9! £")[2:4] == [1, 0]
    assert "مرحبا" in normalize("مرحبا Å")


def test_fold_integrity():
    train, test = read(), read("test")
    keys = train.text.map(canonical)
    assert keys.is_unique and test.text.map(canonical).is_unique
    assert set(keys).isdisjoint(test.text.map(canonical))
    assert 0.19 < len(test) / (len(train) + len(test)) < 0.21
    for a, b in StratifiedKFold(5, shuffle=True, random_state=42).split(keys, train.label):
        assert set(keys.iloc[a]).isdisjoint(keys.iloc[b])


@pytest.mark.parametrize("kind", ["word", "bow", "hybrid"])
def test_sparse_and_fit_scope(kind):
    train = read().head(200)
    pipe = make_pipeline(features(kind, extra=True), LogisticRegression(max_iter=500))
    pipe.fit(train.text, train.label == "spam")
    names = pipe[0].get_feature_names_out()
    row = pipe[0].transform(["uniquetestword"])
    assert issparse(row) and row.shape[1] == len(names)
    assert "word__uniquetestword" not in names
    for term in contributions(pipe[1], row, names):
        idx = list(names).index(term["feature"])
        assert term["value"] == pytest.approx(pipe[1].coef_[0, idx] * row[0, idx])


def test_version_roundtrip():
    folder = sorted(ART.glob("*/manifest.json"))[-1]
    info = json.loads(folder.read_text())
    version = info["version"]
    assert (REPORT / "metrics" / version / "comparison.csv").is_file()
    assert len({r["name"] for r in info["rows"]}) == 7
    assert info["best"]["f1"] == max(r["f1"] for r in info["rows"])

    def once():
        model = load(version, info["signature"])
        result = predict(model, ["See you on Monday!"])[0]
        result.pop("ms")
        return result

    assert once() == once()
    with pytest.raises(ValueError):
        load(version, "invalid")
    with pytest.raises(ValueError):
        load("../invalid", "")
    metrics = info["metrics"]
    assert sum(metrics[k] for k in ("tn", "fp", "fn", "tp")) == len(read("test"))
    assert np.isfinite(metrics["brier"])
