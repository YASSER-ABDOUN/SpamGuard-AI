#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
export MPLBACKEND=Agg
python -m pip install -r requirements.txt
npm --prefix frontend ci --no-audit
python -m ml.dataset
python -m ml.explore
python -m ml.train
npm --prefix frontend run build
