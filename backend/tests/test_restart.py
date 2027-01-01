"""Cold-start check with two separate interpreter processes and a private database."""

import json
import os
import subprocess
import sys


def test_two_independent_starts(tmp_path):
    code = """
import json
from fastapi.testclient import TestClient
from backend.app.main import app
with TestClient(app,base_url="http://localhost") as client:
    response=client.post("/api/predict",json={"text":"Can we meet before lunch tomorrow?"})
    response.raise_for_status()
    result=response.json()
    print(json.dumps({k:result[k] for k in ["model","label","probability","terms"]}))
"""

    def cold_start():
        env = {**os.environ, "DATABASE_URL": "sqlite:///" + str(tmp_path / "restart.db")}
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            check=True,
            text=True,
            env=env,
            timeout=120,
        )
        return json.loads(result.stdout)

    assert cold_start() == cold_start()
