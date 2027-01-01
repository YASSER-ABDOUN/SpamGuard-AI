FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim
ENV MPLBACKEND=Agg PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd -m guard
COPY --chown=guard:guard ml/ ml/
COPY --chown=guard:guard backend/ backend/
COPY --from=ui /ui/dist frontend/dist
RUN mkdir -p .runtime ml/artifacts reports && chown -R guard:guard .runtime ml/artifacts reports
USER guard
RUN python -m ml.dataset && python -m ml.explore
CMD ["sh","-c","if [ ! -f .runtime/installed ]; then python -m ml.train && touch .runtime/installed || exit 1; fi; exec python -m uvicorn backend.app.main:app --host 0.0.0.0 --no-access-log"]
