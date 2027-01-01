"""Offline benchmark only. Never deliver mail or render its contents."""

import json
import tarfile
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
import re
import pandas as pd
from sklearn.model_selection import StratifiedKFold, GridSearchCV, train_test_split
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report, confusion_matrix

from ml.dataset import DATA, REPORT, SEED, digest, canonical
from ml.features import features
from ml.inference import STATE, store


def messages(path):
    with tarfile.open(path, mode="r|bz2") as archive:
        for i, member in enumerate(archive):
            if i > 5000:
                raise ValueError("Unexpected archive size")
            if not member.isfile() or not re.fullmatch(r"\d+\.[a-f0-9]+", Path(member.name).name):
                continue
            if not 0 < member.size <= 2_000_000:
                raise ValueError("Unexpected message size")
            msg = BytesParser(policy=default).parsebytes(archive.extractfile(member).read())
            part = msg.get_body(preferencelist=("plain", "html"))
            if not part:
                yield ""
                continue
            raw = part.get_payload(decode=True) or b""
            try:
                text = raw.decode(part.get_content_charset() or "utf8", "replace")
            except LookupError:
                text = raw.decode("utf8", "replace")
            # Ignore all headers including SpamAssassin annotations, filenames and labels.
            yield canonical(
                re.sub(r"<[^<>]{1,1024}>", " ", text)
                if part.get_content_subtype() == "html"
                else text
            )[:10000]


def main():
    rows = []
    report = {"archives": {}}
    for name in ("spam", "easy_ham", "hard_ham"):
        path = DATA / "mail" / f"20030228_{name}.tar.bz2"
        items = list(messages(path))
        report["archives"][name] = dict(sha256=digest(path), parsed=len(items))
        rows.extend((s, int(name == "spam")) for s in items if s)
    df = pd.DataFrame(rows, columns=["text", "spam"])
    conflicts = df.groupby("text").spam.transform("nunique") > 1
    df = df[~conflicts].drop_duplicates("text")
    tr, te = train_test_split(df, random_state=SEED, test_size=0.2, stratify=df.spam)
    assert set(tr.text).isdisjoint(te.text)
    search = GridSearchCV(
        make_pipeline(features("word"), ComplementNB()),
        {"complementnb__alpha": [0.1, 0.5, 1.0]},
        cv=StratifiedKFold(5, shuffle=True, random_state=SEED),
        scoring="f1",
        error_score="raise",
    )
    search.fit(tr.text, tr.spam)
    labels = search.predict(te.text)
    report.update(
        clean=len(df),
        training=len(tr),
        params=search.best_params_,
        cv_f1=search.best_score_,
        matrix=confusion_matrix(te.spam, labels).tolist(),
        test=classification_report(te.spam, labels, output_dict=True, zero_division=0),
    )
    STATE.mkdir(exist_ok=True)
    target = STATE / "mail.joblib"
    (STATE / "mail.signature").write_text(store(target, search.best_estimator_))
    REPORT.mkdir(exist_ok=True)
    (REPORT / "mail.json").write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == "__main__":
    main()
