"""Exercise the real training API in an isolated copy without changing the demo."""

from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import shutil
import sys
import os

root = Path(__file__).resolve().parents[1]


def run():
    from fastapi.testclient import TestClient
    from backend.app.main import app
    from ml.inference import secret
    import time

    with TestClient(app, base_url="http://localhost") as client:
        headers = {"X-Admin-Key": secret("admin.key")}
        assert not client.get("/api/health").json()["ready"]
        assert client.post("/api/training/start", headers=headers).status_code == 202
        assert client.post("/api/training/start", headers=headers).status_code == 409
        while client.get("/api/training/status").json()["state"] == "running":
            time.sleep(5)
        if client.get("/api/training/status").json()["state"] != "complete":
            raise RuntimeError(Path(".runtime/training.log").read_text(errors="replace")[-1600:])
        model = client.get("/api/models/active").json()
        assert client.post("/api/models/" + model["id"] + "/activate", headers=headers).is_success
        assert client.post("/api/predict", json={"text": "See you at lunch."}).is_success
        print(
            "Background training, lock, registration, activation and prediction passed",
            model["name"],
            model["metrics"]["f1"],
        )


if __name__ == "__main__":
    if "--child" in sys.argv:
        sys.path.insert(0, str(Path.cwd()))
        run()
    else:
        with TemporaryDirectory(dir=root / ".runtime") as folder:
            copy = Path(folder)
            for name in ["backend", "ml"]:
                shutil.copytree(
                    root / name,
                    copy / name,
                    ignore=shutil.ignore_patterns(
                        "artifacts", "__pycache__", "tests", "data", "notebooks"
                    ),
                )
            shutil.copytree(root / "ml/data/processed", copy / "ml/data/processed")
            (copy / "reports/figures").mkdir(parents=True)
            shutil.copyfile(root / "reports/dataset.json", copy / "reports/dataset.json")
            env = {
                **os.environ,
                "DATABASE_URL": "sqlite:///.runtime/job.db",
                "TRUSTED_HOSTS": "localhost,127.0.0.1",
            }
            subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "--child"],
                cwd=copy,
                env=env,
                check=True,
            )
