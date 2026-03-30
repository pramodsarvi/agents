#!/bin/bash
set -euo pipefail

# Start all core services for Warehouse AI:
# - PostgreSQL (Docker by default)
# - FastAPI (required)
# - Streamlit (optional via flag)

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_ROOT"

WITH_STREAMLIT=false
USE_LOCAL_DB=false

for arg in "$@"; do
  case "$arg" in
    --with-streamlit)
      WITH_STREAMLIT=true
      ;;
    --local-db)
      USE_LOCAL_DB=true
      ;;
    *)
      echo "Unknown argument: $arg"
      echo "Usage: $0 [--with-streamlit] [--local-db]"
      exit 1
      ;;
  esac
done

if [ ! -f ".env" ]; then
  echo "Error: .env not found in project root."
  echo "Create .env with OPENAI_API_KEY and DB_* values."
  exit 1
fi

if [ -d "venv" ]; then
  # shellcheck disable=SC1091
  source venv/bin/activate
fi

if ! python3 -c "import uvicorn" >/dev/null 2>&1; then
  echo "Error: dependencies missing. Run: pip install -r requirements.txt"
  exit 1
fi

if [ "$USE_LOCAL_DB" = false ]; then
  if command -v docker-compose >/dev/null 2>&1; then
    COMPOSE_CMD="docker-compose"
  elif command -v docker >/dev/null 2>&1; then
    COMPOSE_CMD="docker compose"
  else
    echo "Error: Docker/Compose not found. Use --local-db or install Docker."
    exit 1
  fi

  echo "Starting PostgreSQL container..."
  $COMPOSE_CMD up -d

  echo "Waiting for PostgreSQL to accept connections..."
  for _ in {1..30}; do
    if docker exec warehouse_db pg_isready -U warehouse_user -d warehouse_management >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done

  # Seed only if schema is missing
  if ! docker exec warehouse_db psql -U warehouse_user -d warehouse_management -tAc \
    "SELECT 1 FROM information_schema.tables WHERE table_schema='public' AND table_name='employees'" | grep -q 1; then
    echo "Schema not detected. Running Docker DB setup scripts..."
    ./scripts/setup_docker_db.sh
  else
    echo "Schema detected. Skipping DB seed."
  fi
else
  echo "Using local PostgreSQL (no Docker startup)."
fi

echo "Starting FastAPI on http://localhost:8000 ..."
python3 -m uvicorn src.api.app_flow:app --reload --host 0.0.0.0 --port 8000 &
API_PID=$!

STREAMLIT_PID=""
if [ "$WITH_STREAMLIT" = true ]; then
  echo "Starting Streamlit on http://localhost:8501 ..."
  streamlit run src/ui/streamlit_app.py --server.port 8501 &
  STREAMLIT_PID=$!
fi

cleanup() {
  echo ""
  echo "Stopping services..."
  if [ -n "${STREAMLIT_PID}" ] && kill -0 "${STREAMLIT_PID}" >/dev/null 2>&1; then
    kill "${STREAMLIT_PID}" || true
  fi
  if kill -0 "${API_PID}" >/dev/null 2>&1; then
    kill "${API_PID}" || true
  fi
}

trap cleanup INT TERM EXIT

echo ""
echo "Services running:"
echo "- API: http://localhost:8000"
echo "- FastAPI UI: http://localhost:8000/ui/index.html"
if [ "$WITH_STREAMLIT" = true ]; then
  echo "- Streamlit: http://localhost:8501"
fi
echo ""
echo "Press Ctrl+C to stop."

wait "${API_PID}"
