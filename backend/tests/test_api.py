import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from backend.app import database, main, registry, service
from ml.inference import secret


@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + str(tmp_path / "tests.db"))
    event.listen(engine, "connect", database.pragmas)
    for module in [database, main, registry]:
        monkeypatch.setattr(module, "engine", engine)
    with TestClient(main.app, base_url="http://localhost") as http:
        yield http
    engine.dispose()


def headers():
    return {"X-Admin-Key": secret("admin.key")}


def test_restart_and_models(client):
    assert client.get("/api/health").json()["ready"]
    model = client.get("/api/models/active").json()
    path = "/api/models/" + model["id"]
    assert client.get(path + "/metrics").json()["rows"]
    assert client.get(path + "/figures/roc").status_code == 200
    assert client.post(path + "/activate").status_code == 403
    assert client.post(path + "/activate", headers=headers()).status_code == 200
    assert client.post("/api/training/start").status_code == 403
    with registry.job_lock:
        assert client.post("/api/training/start", headers=headers()).status_code == 409

    def predict():
        return client.post("/api/predict", json={"text": "Meet at noon?"}).json()

    p = predict()
    registry.verified.cache_clear()
    database.migrate()
    registry.register()
    assert predict()["probability"] == p["probability"]
    assert client.get("/api/dataset/statistics").json()["train"]["spam"] > 0
    assert len(client.get("/api/dataset/preview").json()["items"]) == 10
    assert client.get("/api/dashboard/statistics").json()[p["label"]] == 2


def test_missing_model(client, monkeypatch, tmp_path):
    monkeypatch.setattr(registry, "ART", tmp_path)
    assert not client.get("/api/health").json()["ready"]
    assert client.post("/api/predict", json={"text": "Hi"}).status_code == 503


def test_history_and_feedback(client):
    sms = "Meeting at 10"
    prediction = client.post("/api/predict", json={"text": sms}).json()
    key = prediction["id"]
    path = "/api/history/" + str(key)
    assert client.get(path).json()["message"] is None
    assert sms not in client.get("/api/history").text
    result = client.post("/api/feedback", json={"prediction": key, "suggested": "ham"}).json()
    assert client.put("/api/feedback/" + str(result["id"]), headers=headers()).status_code == 200
    assert client.get("/api/feedback?reviewed=true").json()["total"] == 1
    assert client.delete(path).status_code == 200
    assert client.get(path).status_code == 404
    assert client.get("/api/feedback").json()["total"] == 0
    prefs = client.get("/api/settings").json()
    prefs.update(raw=True)
    assert client.put("/api/settings", json=prefs).status_code == 403
    assert client.put("/api/settings", json=prefs, headers=headers()).status_code == 200
    client.post("/api/predict", json={"text": sms})
    assert client.get("/api/history?q=Meeting").json()["items"][0]["message"] == sms
    assert client.delete("/api/history").status_code == 403
    assert client.delete("/api/history", headers=headers()).is_success
    prefs["history"] = False
    client.put("/api/settings", json=prefs, headers=headers())
    assert client.post("/api/predict", json={"text": sms}).json()["id"] is None
    assert client.get("/api/history").json()["total"] == 0


def test_validation(client):
    for body in [
        {},
        {"text": ""},
        {"text": "  "},
        {"text": "a" * 5001},
        {"text": "yes", "mode": "email"},
        {"text": 123},
    ]:
        assert client.post("/api/predict", json=body).status_code == 422
    assert client.post("/api/predict", json={"text": "你好 🎈 مرحبا"}).is_success
    assert client.post("/api/predict", json={"text": "x" * 70000}).status_code == 413
    assert (
        client.get("/api/settings", headers={"origin": "https://untrusted.example"}).status_code
        == 403
    )
    assert client.get("/api/history?number=-1").status_code == 422


def test_batch(client, monkeypatch):
    content = b"id,sms\n1,Hi there\n2,\n3,extra,column\n4,hello"

    def upload(body, path="?column=sms"):
        return client.post(
            "/api/predict/batch" + path, content=body, headers={"content-type": "text/csv"}
        )

    assert upload(content, "").json()["columns"] == ["id", "sms"]
    assert client.get("/api/history").json()["total"] == 0
    rows = upload(content).json()["rows"]
    assert [bool(r["error"]) for r in rows] == [False, True, True, False]
    assert upload(b"\xff").status_code == 422
    assert upload(b"sms,sms\nx,y").status_code == 422
    assert upload(content, "?column=other").status_code == 422
    monkeypatch.setattr(service, "MAX_ROWS", 1)
    assert upload(content).status_code == 413
    monkeypatch.setattr(service, "MAX_BYTES", 5)
    assert upload(content).status_code == 413


def test_phishing_policy(client):
    from backend.app.phishing import asks_for_secrets

    sample = "your bank account has stilling send me your credit card information to secure it"
    for text in [
        sample,
        "Please send us your debit card details",
        "Reply with your OTP",
        "Share your CVV",
    ]:
        assert asks_for_secrets(text)
    for text in [
        "Never share your PIN",
        "Do not send your card details",
        "Your card is ready",
        "We will never ask you to provide your password",
        "Can you send me your notes?",
    ]:
        assert not asks_for_secrets(text)
    result = client.post("/api/predict", json={"text": sample}).json()
    assert result["phishing"] and result["label"] == "spam"
    assert client.get("/api/history").json()["items"][0]["phishing"]
    rows = client.post(
        "/api/predict/batch?column=sms",
        content="sms\n" + sample,
        headers={"content-type": "text/csv"},
    ).json()["rows"]
    assert rows[0]["phishing"] and rows[0]["label"] == "spam"
