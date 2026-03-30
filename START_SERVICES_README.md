# Start All Services

This file gives one place to start the full stack:
- PostgreSQL database
- CrewAI API server
- Interactive UI

## 1. Prerequisites

- Python 3.10+
- `pip`
- OpenAI API key
- One of:
  - Docker + Docker Compose (recommended), or
  - Local PostgreSQL

## 2. Environment Setup

From project root:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create `.env` in project root:

```env
OPENAI_API_KEY=sk-...
DB_HOST=localhost
DB_PORT=5432
DB_NAME=warehouse_management
DB_USER=warehouse_user
DB_PASSWORD=warehouse_pass123
```

## 3. Start Database

### Option A: Docker (recommended)

```bash
./scripts/setup_docker_db.sh
```

This starts `postgres:16` and loads:
- `database/schema.sql`
- `database/seed_data.sql`
- `database/seed_data_extended.sql`
- `database/generate_punch_records.sql`

### Option B: Local PostgreSQL

```bash
./scripts/setup_database.sh
```

## 4. Start API Service

In a new terminal:

```bash
cd /home/pramod/Videos/db-agent
source venv/bin/activate
./scripts/start_api_flow.sh
```

API endpoints:
- `http://localhost:8000/health`
- `http://localhost:8000/docs`
- `http://localhost:8000/api/query`
- `http://localhost:8000/api/query/stream`

## 5. Open Interactive UI

Primary UI (served by FastAPI):
- `http://localhost:8000/ui/index.html`

Optional Streamlit UI (separate terminal):

```bash
cd /home/pramod/Videos/db-agent
source venv/bin/activate
./scripts/start_streamlit.sh
```

Streamlit URL:
- `http://localhost:8501`

## 6. Quick Service Check

```bash
curl http://localhost:8000/health
```

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question":"How many employees work in California?","session_id":"smoke-test"}'
```

## 7. Stop Services

- API/Streamlit: `Ctrl+C`
- Docker DB:

```bash
docker compose down
```

or (older CLI):

```bash
docker-compose down
```

