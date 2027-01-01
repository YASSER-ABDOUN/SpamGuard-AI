import os
from datetime import datetime, timezone
from sqlalchemy import inspect
from sqlalchemy import (
    create_engine,
    event,
    ForeignKey,
    JSON,
    String,
    DateTime,
    Boolean,
    Integer,
    Text,
    text,
    select,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from ml.inference import STATE


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class Record(Base):
    __abstract__ = True
    id: Mapped[int] = mapped_column(primary_key=True)
    created: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)


class Model(Base):
    __tablename__ = "models"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    created: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    name: Mapped[str] = mapped_column(String(80))
    signature: Mapped[str] = mapped_column(String(64))
    config: Mapped[dict] = mapped_column(JSON)


class Experiment(Record):
    __tablename__ = "experiments"
    model: Mapped[str] = mapped_column(ForeignKey("models.id"), index=True)
    details: Mapped[dict] = mapped_column(JSON)


class Evaluation(Record):
    __tablename__ = "evaluations"
    model: Mapped[str] = mapped_column(ForeignKey("models.id"), unique=True)
    metrics: Mapped[dict] = mapped_column(JSON)


class Prediction(Record):
    __tablename__ = "predictions"
    model: Mapped[str] = mapped_column(ForeignKey("models.id"), index=True)
    label: Mapped[str] = mapped_column(String(4), index=True)
    message: Mapped[str | None] = mapped_column(Text)
    phishing: Mapped[bool] = mapped_column(Boolean, default=False)
    probability: Mapped[float]
    ms: Mapped[float]
    length: Mapped[int] = mapped_column(Integer)


class Feedback(Record):
    __tablename__ = "feedback"
    prediction: Mapped[int] = mapped_column(
        ForeignKey("predictions.id", ondelete="CASCADE"), unique=True
    )
    suggested: Mapped[str] = mapped_column(String(4))
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)


class Settings(Record):
    __tablename__ = "settings"
    active: Mapped[str | None] = mapped_column(ForeignKey("models.id"))
    prefs: Mapped[dict] = mapped_column(JSON)


STATE.mkdir(exist_ok=True)
engine = create_engine(os.getenv("DATABASE_URL", f"sqlite:///{STATE / 'guard.db'}"))

if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def pragmas(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA secure_delete=ON")
        conn.execute("PRAGMA busy_timeout=10000")


def add_phishing_flag(conn):
    if "phishing" not in {c["name"] for c in inspect(conn).get_columns("predictions")}:
        conn.execute(
            text("ALTER TABLE predictions ADD COLUMN phishing BOOLEAN NOT NULL DEFAULT FALSE")
        )


def migrate():
    # Each migration runs once, in order. Add new steps without editing an applied step.
    with engine.begin() as conn:
        conn.execute(
            text("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)")
        )
        applied = set(conn.scalars(text("SELECT version FROM schema_version")))
        migrations = [
            Base.metadata.create_all,
            lambda c: c.execute(
                text(
                    "CREATE INDEX IF NOT EXISTS ix_predictions_label_date ON predictions(label,created)"
                )
            ),
            add_phishing_flag,
        ]
        for number, step in enumerate(migrations, 1):
            if number not in applied:
                step(conn)
                conn.execute(
                    text("INSERT INTO schema_version(version) VALUES (:n)"), dict(n=number)
                )


def session():
    with Session(engine, expire_on_commit=False) as db:
        yield db


def settings(db):
    return db.scalar(select(Settings).where(Settings.id == 1))
