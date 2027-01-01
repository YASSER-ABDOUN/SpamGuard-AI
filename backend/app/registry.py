import json
import subprocess
import sys
from functools import lru_cache
from threading import Lock, Thread
from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from ml.dataset import ROOT
from ml.inference import ART, STATE, VERSION, load
from .database import Model, Experiment, Evaluation, Settings, engine, settings
from .schemas import Preferences

job_lock = Lock()
status = {"state": "idle", "detail": ""}


@lru_cache(maxsize=2)
def verified(version, signature, modified):
    return load(version, signature)


def register():
    with Session(engine) as db:
        pref = settings(db)
        if pref is None:
            pref = Settings(id=1, prefs=Preferences().model_dump())
            db.add(pref)
            db.flush()
        for path in sorted(ART.glob("*/manifest.json"), reverse=True):
            key = path.parent.name
            if not VERSION.fullmatch(key) or db.get(Model, key):
                continue
            try:
                run = json.loads(path.read_text())
                verified(key, run["signature"], (ART / key / "sms.joblib").stat().st_mtime_ns)
                record = Model(
                    id=key,
                    created=datetime.fromisoformat(run["created"]).replace(tzinfo=None),
                    name=run["best"]["name"],
                    signature=run["signature"],
                    config={k: run[k] for k in ["dataset", "seed", "sklearn", "best"]},
                )
                rows = [Experiment(model=key, details=row) for row in run["rows"]]
                metrics = Evaluation(model=key, metrics=run["metrics"])
            except (OSError, KeyError, ValueError, TypeError, ImportError):
                import logging

                logging.getLogger("spamguard").warning("Skipped invalid model manifest %s", key)
                continue
            db.add(record)
            db.flush()
            db.add_all([*rows, metrics])
            if pref.active is None:
                pref.active = key
        db.commit()


def require_model(db, key=None):
    key = key or settings(db).active
    record = db.get(Model, key) if key else None
    if record is None:
        raise HTTPException(503, "No active SMS model. Run training in Model Laboratory.")
    try:
        if not (ART / key / "sms.joblib").is_file():
            raise FileNotFoundError
        return key, verified(key, record.signature, (ART / key / "sms.joblib").stat().st_mtime_ns)
    except (OSError, ValueError, ImportError):
        raise HTTPException(503, "Model unavailable. Train again locally.") from None


def describe(db, record):
    available = True
    try:
        require_model(db, record.id)
    except HTTPException:
        available = False
    return dict(
        id=record.id,
        name=record.name,
        created=record.created,
        config=record.config,
        metrics=db.scalar(select(Evaluation.metrics).where(Evaluation.model == record.id)),
        active=settings(db).active == record.id,
        available=available,
    )


def worker():
    try:
        with (STATE / "training.log").open("w") as log:
            subprocess.run(
                [sys.executable, "-u", "-m", "ml.train"],
                cwd=ROOT,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )
        register()
        status.update(state="complete", detail="")
    except Exception:
        status.update(state="failed", detail="Check .runtime/training.log and dataset files.")
    finally:
        job_lock.release()


def launch():
    if not job_lock.acquire(False):
        raise HTTPException(409, "Training already in progress")
    status.update(state="running", detail="")
    Thread(target=worker, daemon=True).start()
    return status
