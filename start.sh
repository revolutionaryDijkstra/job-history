#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

cleanup() {
  if [[ -n "${BACKEND_PID:-}" ]] && kill -0 "$BACKEND_PID" 2>/dev/null; then
    kill "$BACKEND_PID" 2>/dev/null || true
  fi
}

trap cleanup EXIT INT TERM

if [[ ! -d node_modules ]]; then
  npm install
fi

conda run -n my_agent uvicorn backend:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

echo "后端已启动：http://127.0.0.1:8000"
echo "前端启动中：http://127.0.0.1:5173"

npm run dev -- --port 5173
