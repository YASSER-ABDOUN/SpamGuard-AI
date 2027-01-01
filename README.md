# SpamGuard AI

The API applies an additional English phishing rule after inference for explicit requests to disclose sensitive information. The final label is SPAM when this rule fires. The phishing flag is retained with history and included in batch results. Probability and feature contributions describe only the original classifier. Published benchmark scores cover the classifier alone. The rule can miss paraphrases or flag legitimate requests.

Local English SMS classification for a four-student Licence Informatique project, Université Hassiba Benbouali de Chlef, 2026/2027. The React interface supports English and French. The deployed classifier is limited to English SMS. The email study is independent.

[Progress and checks](PROGRESS.md) · [Experimental report](docs/resultats.md) · [Mémoire](docs/memoire.md) · [Architecture](docs/diagrams/README.md) · [Guide pédagogique](docs/learning/guide.md) · [50 questions](docs/learning/soutenance.md) · [Glossaire](docs/learning/glossaire.md) · [Team plan](TEAM_WORK.md)

## Windows 10/11

Use 64-bit Python 3.11–3.13 (3.13 recommended), Node.js 22.12+ or 24 with npm, Git and a browser. Enable Python on PATH during installation. Run commands from the project root. A CPU suffices. The first installation needs internet for packages and UCI. Allow time for five-fold training and a few GB of working disk space.

On this workspace, after initial setup, run this command in PowerShell.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
```

Visit **http://127.0.0.1:8000**. Stop with Ctrl+C. For a new copy or full rebuild, run setup first. The execution policy option applies only to this PowerShell process. Inspect the scripts before running.

```powershell
Set-Location -LiteralPath 'C:\Users\Admin\Desktop\spam detactor'
python --version
node --version
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
```

Manual steps in PowerShell follow. If Python points to the Store, use py -3.13 instead of python when creating the venv. For a close reproduction on Windows x64 Python 3.13, the full environment snapshot is requirements-win-py313.lock. Substitute it for requirements.txt only on that platform.

```powershell
python -m venv .venv
$env:Path = "$PWD\.venv\Scripts;$env:Path"
$env:MPLBACKEND = "Agg"
python -m pip install -r requirements.txt
npm.cmd --prefix frontend ci
python -m ml.dataset
python -m ml.explore
python -m ml.train
npm.cmd --prefix frontend run build
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

## Linux and macOS

Use a Python installation with venv and pip. On Debian or Ubuntu install the matching python3-venv package. On macOS use a current python.org or Homebrew Python installation in the supported range. Verify that python3 selects it. Install Node.js 24 with npm. From the project root run the two scripts.

```sh
python3 --version
node --version
sh setup.sh
sh start.sh
```

For manual setup use python3 -m venv .venv, then source the environment with `. .venv/bin/activate` and run `export MPLBACKEND=Agg`. Continue with the manual steps above from pip onward, using npm in place of npm.cmd.

## Development and verification

In the activated environment, run the backend with the uvicorn command above. For hot reload in a second terminal run `npm --prefix frontend run dev`. Visit http://127.0.0.1:5173. Vite proxies /api. Rebuild the distribution to update the demo. When building for the first time start the backend after the build. API schema at /openapi.json and interactive docs at /docs. The default FastAPI docs page loads its own UI assets from a CDN, so use the local JSON schema offline.

Run these checks after setup. On Windows use npm.cmd if PowerShell blocks npm.ps1. Stop any server on port 8000 before e2e. The tests use separate databases. Playwright expects Chrome by default. Alternatively run `npx playwright install chromium` in frontend and set BROWSER_CHANNEL to chromium in the shell.

```sh
python -m pip check
python -m ruff check backend ml scripts
python -m pytest -q
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
npm --prefix frontend run e2e
python scripts/results.py
```

The last command regenerates the quantitative chapter from the latest completed report. The interface reads the active database version. A new training run creates a new version and preserves the existing active choice. Activate the desired winner in Model Laboratory. The seven candidates are compared on the training split. Only each run’s winner is published to the local registry and tested.

For the complete background job check run `python scripts/verify_job.py` after setup. It trains again in a disposable directory, checks that a competing request gets HTTP 409 and confirms registration, activation and prediction. Repeating a frozen protocol checks reproducibility. It does not create an independent test population. See the [French demonstration guide](docs/user-guide/README.md) for a small CSV example.

## Data and provenance

Almeida, T. and Hidalgo, J. (2011), [SMS Spam Collection](https://doi.org/10.24432/C5CC84), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project removes incomplete records, conflicts and normalized duplicates, splits the data, then computes training features. Preserve this attribution when sharing derived results. Historical English SMS from several sources cannot establish performance on today's messages in Algeria.

If acquisition fails, download the [original ZIP](https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip) in a browser. Place it at ml/data/raw/uci.zip or copy the original file SMSSpamCollection without changing encoding or line endings into ml/data/raw/. Run python -m ml.dataset, then ml.explore and ml.train as above. Raw SHA-256 must equal `7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d`. Inspect reports/dataset.json for per-split hashes. Never replace checksums merely to bypass a failed check.

Open ml/notebooks/EDA.ipynb in a Jupyter-compatible editor using this venv, or execute it through ml.explore. For headless execution set MPLBACKEND to Agg. The optional lemma mode requires WordNet. Production requires no NLTK download.

### Independent email experiment

Read the [Apache corpus notice](https://spamassassin.apache.org/old/publiccorpus/readme.html). Use only for offline research. Copyright remains with the original senders. Never forward, open attachments, load remote resources or deliver the samples into a real mail system. Obtain 20030228_spam.tar.bz2, 20030228_easy_ham.tar.bz2 and 20030228_hard_ham.tar.bz2 from the [public archive](https://spamassassin.apache.org/old/publiccorpus/) and place them unopened in ml/data/mail/. Run `python -m ml.email_study`. The parser reads regular entries in memory, extracts a plain body or strips markup, ignores headers and deduplicates normalized bodies before a separate split. It writes reports/mail.json and a separate local research model under .runtime. Compare archive hashes with the supplied report before running. No email model is registered with the SMS service.

## Administration and privacy

- Copy .env.example to .env only to override limits or trusted hosts. Run a single local Uvicorn worker. Network access requires explicit binding and allowlist changes. A shared deployment needs access control, TLS and a separate review.
- The server creates .runtime/admin.key. Read it locally with `Get-Content .runtime/admin.key` or `cat .runtime/admin.key` and enter it only in the local administrator prompt. Do not paste the key into chat, a screenshot or source control. Keep .runtime/signing.key private and paired with the local models. Never accept external Joblib files.
- SQLite stores timestamps in UTC, label, model, score estimate, duration and length by default. Saving the text requires opt-in. Disable history to skip future prediction records altogether. This also disables feedback on those analyses. Expired entries are purged on startup, settings changes and history-related reads. Delete individual rows or confirm Clear all with the local key. Linked feedback is removed by cascade. Manual downloads, screenshots, backups and previously copied content are independent.
- History search sends a query to the local server. Keep access logging off. The deployment is for a trusted local OS account. Anyone with access to the same local service can inspect retained history and delete individual records. SQLite is not encrypted by the app. A prediction can be wrong. Do not auto-delete messages on its basis.
- Upload comma-separated UTF-8 CSV with a unique header row. Default maximums are 1 MiB, 500 rows, 100 columns and 5,000 characters per SMS. Preview validates the structure and returns the column names. Selecting and analyzing a column submits the file again. The file is processed in memory. Exported batch files include original text. Treat them as private.

## Optional Docker

With Docker Engine and Compose v2 available run `docker compose up --build`. The image downloads UCI at build time and trains on first startup. Ports are published on loopback only. Persistent volumes contain the database, keys, artifacts and reports. Use `docker compose exec spamguard cat .runtime/admin.key` locally for the container key. Stop with `docker compose down`. Keep the volumes together. After dependency changes retrain locally in the new environment. Docker is optional.

## Demonstration in five minutes

1. Start the prebuilt app offline, identify the active version and explain why a fresh history is empty.
2. Use two contrasting English examples. Read the label, estimated spam probability and positive and negative contributions. Discuss an ambiguous case.
3. Submit a correction and show the review queue. Show that model selection has not changed.
4. Import a CSV with an empty row, choose its SMS column, filter results and export. Show the stored metadata and deletion.
5. Inspect the training split, comparison rows, final confusion matrix, Brier score and learning curve. Switch the interface to French and explain the English-only boundary.

## Project map

|Location|Contents|
|---|---|
|frontend/src|React shell, shared components, SVG identity, types, services, stylesheet and nine pages|
|frontend/tests|Vitest components, CSV protection and Playwright scenario|
|backend/app|FastAPI routes, validation, ORM and migrations, registry and prediction service|
|backend/tests|HTTP, settings, history, persistence and batch checks|
|ml|Acquisition, NLP, sparse features, comparison, evaluation, inference, separate email study|
|ml/notebooks, ml/tests|Executed exploration and model checks|
|ml/data, ml/artifacts|Local raw and processed inputs, signed SMS versions, excluded from Git|
|reports|Quality report, EDA tables, metrics per run, figures and error indices|
|docs, scripts|French thesis, diagrams, learning materials and quantitative report generator|
|.runtime|Private SQLite state, keys, training logs and email study artifact|
|.github/workflows|CI definition for a future repository|
|Root|Dependency pins, setup and start scripts, environment template, Docker files, team and progress documents|
