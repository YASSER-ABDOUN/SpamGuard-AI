import json
import logging
import os
import secrets
from contextlib import asynccontextmanager
from datetime import date, timedelta
from typing import Annotated

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, Query, Header, HTTPException, Request, Body, APIRouter
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session
from ml.dataset import ROOT, REPORT, read
from ml.inference import secret

load_dotenv(ROOT / ".env")
from . import registry, service, schemas
from .database import (
    session,
    migrate,
    settings,
    Feedback,
    Prediction,
    Model,
    Experiment,
    now,
    engine,
)
from .schemas import Preferences, Message, Result, Entry, History, Label, Vote, Batch, ModelInfo

DB = Annotated[Session, Depends(session)]
origins = os.getenv(
    "TRUSTED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000",
).split(",")
logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app):
    migrate()
    registry.register()
    secret("admin.key")
    with Session(engine) as db:
        service.purge(db)
    yield


app = FastAPI(title="SpamGuard AI", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-Admin-Key"],
)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=os.getenv("TRUSTED_HOSTS", "localhost,127.0.0.1").split(","),
)
api = APIRouter(prefix="/api")


def error(code, message):
    return JSONResponse({"detail": message}, status_code=code)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return error(422, "Invalid input. Check field values, format and length.")


@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    return error(exc.status_code, exc.detail)


@app.middleware("http")
async def guard(request: Request, call_next):
    if request.headers.get("origin") not in [None, *origins]:
        return error(403, "Untrusted origin")
    if request.method in {"PUT", "POST"}:
        size = request.headers.get("content-length", "")
        if not size.isdigit() or "transfer-encoding" in request.headers:
            return error(411, "Content-Length required")
        if int(size) > (service.MAX_BYTES if request.url.path == "/api/predict/batch" else 65536):
            return error(413, "Request too large")
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.error(json.dumps(dict(event="request_failed", kind=type(exc).__name__)))
        return error(500, "Internal error. Check local database and model files.")
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith("/api/"):
        logger.info(
            json.dumps(
                dict(
                    method=request.method,
                    status=response.status_code,
                    endpoint=getattr(request.scope.get("route"), "name", "unknown"),
                )
            )
        )
    return response


def admin(x_admin_key: Annotated[str | None, Header()] = None):
    if not secrets.compare_digest((x_admin_key or "").encode(), secret("admin.key").encode()):
        raise HTTPException(403, "Local administrator key required")


def get(db, kind, key):
    obj = db.get(kind, key)
    if obj is None:
        raise HTTPException(404, "Record not found")
    return obj


@api.get("/health", response_model=schemas.Health)
def health(db: DB) -> dict:
    try:
        registry.require_model(db)
        ready = True
    except HTTPException:
        ready = False
    return dict(status="ok", ready=ready, max_bytes=service.MAX_BYTES, max_rows=service.MAX_ROWS)


@api.post("/predict")
def predict(body: Message, db: DB) -> Result:
    return service.analyze(db, [body.text])[0]


@api.post("/predict/batch")
def batch(
    db: DB,
    body: Annotated[bytes, Body(media_type="text/csv")],
    column: str | None = Query(None, max_length=128),
) -> Batch:
    return service.batch(db, body, column)


@api.get("/models")
def models(db: DB) -> list[ModelInfo]:
    return [
        registry.describe(db, r) for r in db.scalars(select(Model).order_by(Model.created.desc()))
    ]


@api.get("/models/active")
def active(db: DB) -> ModelInfo:
    key, _ = registry.require_model(db)
    return registry.describe(db, get(db, Model, key))


@api.get("/models/{key}/metrics", response_model=schemas.ModelDetails)
def metrics(key: str, db: DB) -> dict:
    record = get(db, Model, key)
    return dict(
        **registry.describe(db, record),
        rows=db.scalars(
            select(Experiment.details).where(Experiment.model == key).order_by(Experiment.id)
        ).all(),
    )


@api.get("/models/{key}/figures/{name}")
def figure(db: DB, key: str, name: str):
    get(db, Model, key)
    if name not in {"confusion", "learning", "importance", "calibration", "roc", "pr"}:
        raise HTTPException(404, "Unknown chart")
    path = REPORT / "metrics" / key / f"{name}.png"
    if not path.is_file():
        raise HTTPException(404, "Missing chart")
    return FileResponse(path)


@api.post("/models/{key}/activate", dependencies=[Depends(admin)])
def activate(db: DB, key: str) -> dict:
    get(db, Model, key)
    registry.verified.cache_clear()
    registry.require_model(db, key)
    settings(db).active = key
    db.commit()
    return {"active": key}


@api.post(
    "/training/start",
    status_code=202,
    dependencies=[Depends(admin)],
    response_model=schemas.TrainingStatus,
)
def start() -> dict:
    return registry.launch()


@api.get("/training/status", response_model=schemas.TrainingStatus)
def status() -> dict:
    return registry.status


@api.get("/dataset/statistics")
def statistics() -> dict:
    try:
        return {
            **json.loads((REPORT / "dataset.json").read_text()),
            **json.loads((REPORT / "eda.json").read_text()),
        }
    except FileNotFoundError:
        raise HTTPException(503, "Run ml.dataset and ml.explore") from None


@api.get("/dataset/preview", response_model=schemas.Preview)
def preview(
    q: str = Query("", max_length=100), label: Label | None = None, page: int = Query(1, ge=1)
) -> dict:
    try:
        df = read()
    except (FileNotFoundError, ValueError):
        raise HTTPException(503, "Training data unavailable") from None
    if label:
        df = df[df.label == label]
    df = df[df.text.str.contains(q, case=False, regex=False)]
    return dict(total=len(df), items=df.iloc[(page - 1) * 10 : page * 10].to_dict("records"))


@api.get("/dashboard/statistics", response_model=schemas.Dashboard)
def dashboard(db: DB, days: int = Query(7, ge=1, le=90)) -> dict:
    service.purge(db)
    counts = dict(
        db.execute(select(Prediction.label, func.count()).group_by(Prediction.label)).all()
    )
    first = now().date() - timedelta(days=days - 1)
    day = func.date(Prediction.created)
    values = {
        (str(d), label): n
        for d, label, n in db.execute(
            select(day, Prediction.label, func.count())
            .where(Prediction.created >= first)
            .group_by(day, Prediction.label)
        )
    }
    activity = []
    for offset in range(days):
        d = str(first + timedelta(days=offset))
        activity.append(
            dict(date=d, ham=values.get((d, "ham"), 0), spam=values.get((d, "spam"), 0))
        )
    return dict(
        ham=counts.get("ham", 0),
        spam=counts.get("spam", 0),
        activity=activity,
        recent=service.page(db, select(Prediction), 1, 5)["items"],
    )


@api.get("/history")
def history(
    db: DB,
    number: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=500),
    q: str = Query("", max_length=100),
    label: Label | None = None,
    start: date | None = None,
    end: date | None = None,
) -> History:
    service.purge(db)
    query = select(Prediction)
    if q:
        query = query.where(Prediction.message.icontains(q, autoescape=True))
    if label:
        query = query.where(Prediction.label == label)
    if start:
        query = query.where(Prediction.created >= start)
    if end:
        query = query.where(func.date(Prediction.created) <= end)
    return History(**service.page(db, query, number, size))


@api.get("/history/{key}")
def details(db: DB, key: int) -> Entry:
    service.purge(db)
    return get(db, Prediction, key)


@api.delete("/history/{key}")
def remove(db: DB, key: int) -> dict:
    db.delete(get(db, Prediction, key))
    db.commit()
    return {"deleted": key}


@api.delete("/history", dependencies=[Depends(admin)])
def clear(db: DB) -> dict:
    db.execute(delete(Prediction))
    db.commit()
    return {"deleted": True}


@api.post("/feedback")
def feedback(body: Vote, db: DB) -> dict:
    service.purge(db)
    get(db, Prediction, body.prediction)
    item = db.scalar(select(Feedback).filter_by(prediction=body.prediction))
    if item is None:
        item = Feedback(prediction=body.prediction)
        db.add(item)
    item.suggested = body.suggested
    item.reviewed = False
    db.commit()
    return {"id": item.id}


@api.get("/feedback", response_model=schemas.Suggestions)
def votes(
    db: DB,
    number: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=500),
    reviewed: bool = False,
) -> dict:
    service.purge(db)
    query = select(Feedback, Prediction).join(Prediction)
    if reviewed:
        query = query.where(Feedback.reviewed)
    count = db.scalar(select(func.count()).select_from(query.subquery()))
    return dict(
        total=count,
        items=[
            dict(
                id=f.id,
                prediction=p.id,
                label=p.label,
                suggested=f.suggested,
                reviewed=f.reviewed,
                created=f.created,
                message=p.message,
            )
            for f, p in db.execute(
                query.order_by(Feedback.id.desc()).offset((number - 1) * size).limit(size)
            )
        ],
    )


@api.put("/feedback/{key}", dependencies=[Depends(admin)])
def review(db: DB, key: int) -> dict:
    item = get(db, Feedback, key)
    item.reviewed = True
    db.commit()
    return {"reviewed": True}


@api.get("/settings")
def prefs(db: DB) -> Preferences:
    return settings(db).prefs


@api.put("/settings")
def save(
    db: DB, body: Preferences, x_admin_key: Annotated[str | None, Header()] = None
) -> Preferences:
    current = settings(db)
    if (
        body.raw != current.prefs["raw"]
        or body.days != current.prefs["days"]
        or body.history != current.prefs["history"]
    ):
        admin(x_admin_key)
    if not body.history:
        body.raw = False
    current.prefs = body.model_dump()
    db.commit()
    service.purge(db)
    return body


app.include_router(api)
dist = ROOT / "frontend/dist"
if dist.is_dir():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "Unknown endpoint")
        return FileResponse(dist / "index.html")
