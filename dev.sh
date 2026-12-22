#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Ctrl+C o l'uscita dello script chiudono entrambi i processi
trap 'trap - INT TERM EXIT; kill 0' INT TERM EXIT

echo "==> Backend (FastAPI)"
(cd "$ROOT/backend" && uv run fastapi dev) &

echo "==> Frontend (React)"
(cd "$ROOT/frontend" && npm start) &

wait