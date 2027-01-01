import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests",
  testMatch: "**/*.spec.ts",
  workers: 1,
  timeout: 90000,
  use: {
    baseURL: "http://127.0.0.1:8000",
    channel: process.env.BROWSER_CHANNEL || "chrome",
    contextOptions: { reducedMotion: "reduce" },
  },
  webServer: {
    command:
      process.platform === "win32"
        ? "..\\.venv\\Scripts\\python.exe -m uvicorn backend.app.main:app --app-dir .. --no-access-log"
        : "../.venv/bin/python -m uvicorn backend.app.main:app --app-dir .. --no-access-log",
    url: "http://127.0.0.1:8000/api/health",
    timeout: 120000,
    reuseExistingServer: false,
    env: { DATABASE_URL: "sqlite:///../.runtime/e2e-" + Date.now() + ".db" },
  },
});
