from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

Label = Literal["ham", "spam"]


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True, allow_inf_nan=False)


class Preferences(Schema):
    theme: Literal["light", "dark"] = "light"
    language: Literal["en", "fr"] = "en"
    history: bool = True
    raw: bool = False
    days: int = Field(default=30, ge=1, le=3650)


class Message(Schema):
    text: str = Field(min_length=1, max_length=5000)
    mode: Literal["sms"] = "sms"

    @field_validator("text")
    @classmethod
    def meaningful(cls, value):
        if not value.strip() or "\x00" in value or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
            raise ValueError("Enter a valid message")
        return value


class Term(Schema):
    feature: str
    value: float


class Result(Schema):
    model_label: Label
    phishing: bool = False
    id: int | None
    label: Label
    probability: float = Field(ge=0, le=1)
    model: str
    ms: float
    indicators: dict[str, float]
    terms: list[Term]


class Entry(Schema):
    phishing: bool = False
    id: int
    label: Label
    model: str
    probability: float
    ms: float
    length: int
    message: str | None
    created: datetime


class History(Schema):
    total: int
    items: list[Entry]


class Vote(Schema):
    prediction: int = Field(gt=0)
    suggested: Label


class BatchRow(Schema):
    phishing: bool = False
    row: int
    text: str
    label: Label | None
    probability: float | None
    error: str | None


class Batch(Schema):
    columns: list[str]
    total: int
    rows: list[BatchRow]
    model: str | None


class ModelInfo(Schema):
    id: str
    created: datetime
    name: str
    config: dict
    metrics: dict
    active: bool
    available: bool


class Health(Schema):
    status: Literal["ok"]
    ready: bool
    max_bytes: int
    max_rows: int


class TrainingStatus(Schema):
    state: Literal["idle", "running", "complete", "failed"]
    detail: str


class Counts(Schema):
    ham: int
    spam: int


class DailyCount(Counts):
    date: str


class Dashboard(Counts):
    activity: list[DailyCount]
    recent: list[Entry]


class Suggestion(Vote):
    id: int
    label: Label
    reviewed: bool
    created: datetime
    message: str | None


class Suggestions(Schema):
    total: int
    items: list[Suggestion]


class PreviewItem(Schema):
    label: Label
    text: str


class Preview(Schema):
    total: int
    items: list[PreviewItem]


class ModelDetails(ModelInfo):
    rows: list[dict]
