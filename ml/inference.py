"""Bundle authentication and score explanations shared by training and the API."""

import hmac
import io
import os
import re
import secrets
from time import perf_counter

import joblib
from ml.dataset import ROOT
from ml.features import NAMES, indicators

STATE = ROOT / ".runtime"
ART = ROOT / "ml/artifacts"
VERSION = re.compile(r"\d{8}T\d{12}Z")


def secret(name):
    STATE.mkdir(exist_ok=True)
    path = STATE / name
    if not path.exists():
        try:
            with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as f:
                f.write(secrets.token_hex(32))
        except FileExistsError:
            pass
    value = path.read_text().strip()
    if not re.fullmatch("[a-f0-9]{64}", value):
        raise ValueError("Invalid local key")
    return value


def store(path, bundle):
    joblib.dump(bundle, path, compress=3)
    return hmac.digest(secret("signing.key").encode(), path.read_bytes(), "sha256").hex()


def load(version, signature):
    if not VERSION.fullmatch(version):
        raise ValueError("Invalid model version")
    data = (ART / version / "sms.joblib").read_bytes()
    expected = hmac.digest(secret("signing.key").encode(), data, "sha256").hex()
    if not hmac.compare_digest(expected, signature):
        raise ValueError("Model authentication failed. Train locally.")
    return joblib.load(io.BytesIO(data))


def scores(model, matrix):
    if hasattr(model, "decision_function"):
        return model.decision_function(matrix)
    return model.predict_proba(matrix)[:, 1]


def contributions(model, row, names):
    if hasattr(model, "coef_"):
        weights = model.coef_[0]
    elif hasattr(model, "feature_log_prob_"):
        weights = model.feature_log_prob_[1] - model.feature_log_prob_[0]
    else:
        return []
    row = row.tocsr()
    values = row.data * weights[row.indices]
    order = values.argsort()
    top = [i for i in order[::-1] if values[i] > 0][:6] + [i for i in order if values[i] < 0][:6]
    return [dict(feature=str(names[row.indices[i]]), value=float(values[i])) for i in top]


def predict(bundle, texts):
    start = perf_counter()
    pipe = bundle["pipe"]
    matrix = pipe[0].transform(texts)
    model = pipe[1]
    labels = model.predict(matrix)
    prob = bundle["calibrator"].predict_proba(scores(model, matrix).reshape(-1, 1))[:, 1]
    rows = [
        dict(
            label="spam" if label else "ham",
            probability=float(p),
            terms=contributions(model, matrix[i], bundle["names"]),
            indicators=dict(zip(NAMES, indicators(text))),
        )
        for i, (text, label, p) in enumerate(zip(texts, labels, prob))
    ]
    ms = (perf_counter() - start) * 1000 / len(rows)
    for row in rows:
        row["ms"] = ms
    return rows
