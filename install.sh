#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND="$ROOT/frontend"
BACKEND="$ROOT/backend"

echo "==> Frontend (React)"
(cd "$FRONTEND" && npm install)

echo "==> Backend (FastAPI)"
(cd "$BACKEND" && uv sync)

echo "==> Fatto"