import csv
import io
import os
from datetime import timedelta
from fastapi import HTTPException
from sqlalchemy import delete, select, func
from pydantic import ValidationError
from .database import Prediction, now, settings
from .schemas import Message
from .registry import require_model
from ml.inference import predict
from .phishing import asks_for_secrets

MAX_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", "1048576"))
MAX_ROWS = int(os.getenv("MAX_BATCH_ROWS", "500"))


def purge(db):
    days = settings(db).prefs["days"]
    db.execute(delete(Prediction).where(Prediction.created < now() - timedelta(days=days)))
    db.commit()


def analyze(db, texts):
    key, bundle = require_model(db)
    results = predict(bundle, texts)
    prefs = settings(db).prefs
    records = []
    for row, text in zip(results, texts):
        row.update(id=None, model=key, phishing=asks_for_secrets(text), model_label=row["label"])
        if row["phishing"]:
            row["label"] = "spam"
        if prefs["history"]:
            item = Prediction(
                label=row["label"],
                phishing=row["phishing"],
                model=key,
                ms=row["ms"],
                length=len(text),
                message=text if prefs["raw"] else None,
                probability=row["probability"],
            )
            records.append(item)
            db.add(item)
    db.flush()
    for row, item in zip(results, records):
        row["id"] = item.id
    db.commit()
    return results


def batch(db, body, column):
    if len(body) > MAX_BYTES:
        raise HTTPException(413, "CSV byte limit exceeded")
    try:
        text = body.decode("utf-8-sig")
        if "\x00" in text:
            raise ValueError
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        headers = [h.strip() for h in next(reader)]
        if (
            not headers
            or not all(headers)
            or len(set(headers)) != len(headers)
            or len(headers) > 100
            or max(map(len, headers)) > 128
        ):
            raise ValueError
        rows = []
        for row in reader:
            if len(rows) >= MAX_ROWS:
                raise HTTPException(413, "CSV row limit exceeded")
            rows.append(row)
        if not rows:
            raise ValueError
    except (ValueError, csv.Error, StopIteration):
        raise HTTPException(
            422, "Use comma-separated UTF-8 CSV with unique headers and data rows."
        ) from None
    result = dict(columns=headers, total=len(rows), rows=[], model=None)
    if column is None:
        return result
    if column not in headers:
        raise HTTPException(422, "Unknown column")
    index = headers.index(column)
    valid = []
    for n, row in enumerate(rows, 2):
        value = row[index] if index < len(row) else ""
        item = dict(row=n, text=value, label=None, probability=None, error=None)
        try:
            if len(row) != len(headers):
                raise ValueError
            Message(text=value)
            valid.append(item)
        except (ValueError, ValidationError):
            item["error"] = "Invalid row"
        result["rows"].append(item)
    if valid:
        for item, pred in zip(valid, analyze(db, [v["text"] for v in valid])):
            item.update(
                phishing=pred["phishing"], label=pred["label"], probability=pred["probability"]
            )
            result["model"] = pred["model"]
    return result


def page(db, query, number, size):
    return dict(
        total=db.scalar(select(func.count()).select_from(query.subquery())),
        items=db.scalars(
            query.order_by(Prediction.id.desc()).offset((number - 1) * size).limit(size)
        ).all(),
    )
