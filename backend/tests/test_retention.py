from datetime import timedelta
from sqlalchemy.orm import Session
from backend.app import database
from backend.tests.test_api import client as isolated_client, headers
import pytest

client = isolated_client


def test_retention_and_date_range(client):
    current = database.now()
    first = client.post("/api/predict", json={"text": "Can we meet at noon?"}).json()
    client.post("/api/feedback", json={"prediction": first["id"], "suggested": "ham"})
    with Session(database.engine) as db:
        db.get(database.Prediction, first["id"]).created = current - timedelta(days=10)
        db.commit()
    client.post("/api/predict", json={"text": "The class starts at 2pm."})
    assert client.get("/api/history", params={"start": str(current.date())}).json()["total"] == 1
    assert (
        client.get("/api/history", params={"end": str(current.date() - timedelta(days=2))}).json()[
            "total"
        ]
        == 1
    )
    prefs = client.get("/api/settings").json()
    prefs["days"] = 2
    assert client.put("/api/settings", json=prefs, headers=headers()).status_code == 200
    assert client.get("/api/history").json()["total"] == 1
    assert client.get("/api/feedback").json()["total"] == 0
    assert client.get("/api/history/" + str(first["id"])).status_code == 404


def test_preview_safety_and_contract(client):
    assert client.get("/api/dataset/preview", params={"q": "["}).is_success
    assert client.get("/api/dataset/preview?label=other").status_code == 422
    assert client.get("/api/dashboard/statistics?days=91").status_code == 422
    assert client.get("/api/training/status").json()["state"] == "idle"
    assert "Dashboard" in client.get("/openapi.json").json()["components"]["schemas"]
    assert client.get("/api/health", headers={"Host": "untrusted.example"}).status_code == 400
    message = "a" * 5000
    result = client.post("/api/predict", json={"text": message})
    assert result.is_success
    assert result.json()["indicators"]["length"] == pytest.approx(5000)
