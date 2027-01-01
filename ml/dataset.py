import hashlib
import json
import unicodedata
import urllib.request
import zipfile
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "ml/data"
REPORT = ROOT / "reports"
FIG = REPORT / "figures"
SEED = 42
URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
SHA = "7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def acquire():
    raw = DATA / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    archive = raw / "uci.zip"
    file = raw / "SMSSpamCollection"
    if not file.exists():
        if not archive.exists():
            tmp = archive.with_suffix(".tmp")
            try:
                urllib.request.urlretrieve(URL, tmp)
                if (
                    digest(tmp)
                    != "1587ea43e58e82b14ff1f5425c88e17f8496bfcdb67a583dbff9eefaf9963ce3"
                ):
                    raise ValueError("Unexpected UCI archive")
                tmp.replace(archive)
            except Exception as exc:
                raise RuntimeError(f"Import original {file} manually from {URL}") from exc
        with zipfile.ZipFile(archive) as z:
            with z.open("SMSSpamCollection") as f:
                contents = f.read(1_000_000)
            if hashlib.sha256(contents).hexdigest() != SHA:
                raise ValueError("UCI content checksum mismatch")
            file.write_bytes(contents)
    if digest(file) != SHA:
        raise ValueError("Unexpected raw dataset. Check the original UCI file.")
    return file


def canonical(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def clean(lines):
    rows = []
    missing = 0
    for i, line in enumerate(lines, 1):
        label, sep, text = line.rstrip("\r\n").partition("\t")
        if not sep and label.strip():
            raise ValueError(f"Missing tab at line {i}")
        if not label.strip() or not text.strip():
            missing += 1
            continue
        if label not in ("ham", "spam"):
            raise ValueError(f"Invalid label at line {i}")
        rows.append((label, text, canonical(text)))
    df = pd.DataFrame(rows, columns=["label", "text", "key"])
    conflicts = df.groupby("key").label.transform("nunique") > 1
    quality = dict(
        raw=len(rows) + missing,
        missing=missing,
        duplicates=int(df.key.duplicated().sum()),
        conflicts=int(df.loc[conflicts, "key"].nunique()),
        conflicting_rows=int(conflicts.sum()),
        original=df.label.value_counts().to_dict(),
    )
    return df[~conflicts].drop_duplicates("key").drop(columns="key"), quality


def read(split="train"):
    file = DATA / f"processed/{split}.csv"
    info = json.loads((REPORT / "dataset.json").read_text())
    if digest(file) != info["checksums"][split]:
        raise ValueError("Split checksum mismatch")
    return pd.read_csv(file, keep_default_na=False)


def prepare():
    file = acquire()
    with file.open(encoding="utf8") as f:
        df, info = clean(f)
    train, test = train_test_split(df, test_size=0.2, stratify=df.label, random_state=SEED)
    assert set(train.text.map(canonical)).isdisjoint(test.text.map(canonical))
    (DATA / "processed").mkdir(exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    info.update(seed=SEED, clean=len(df), checksums={"source": digest(file)})
    archive = file.with_name("uci.zip")
    if archive.exists():
        info["checksums"]["archive"] = digest(archive)
    for name, part in [("train", train), ("test", test)]:
        path = DATA / f"processed/{name}.csv"
        part.to_csv(path, index=False, lineterminator="\n")
        info["checksums"][name] = digest(path)
        info[name] = part.label.value_counts().to_dict()
    info["length"] = train.text.str.len().describe().to_dict()
    (REPORT / "dataset.json").write_text(json.dumps(info, indent=2))
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    prepare()
