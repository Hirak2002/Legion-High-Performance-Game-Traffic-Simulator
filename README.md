# Dummy Game Lobby (FastAPI + Redis)

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-009688.svg)
![Redis](https://img.shields.io/badge/redis-7.0-DC382D.svg)
![Docker](https://img.shields.io/badge/docker-ready-2496ED.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

Lightweight prototype intended to simulate a stateful game lobby that can be stress-tested. Includes a small CPU "bottleneck" to emulate physics work.

## Quick Start

**Docker Compose (recommended, Windows PowerShell):**

```powershell
docker compose up --build
```

App runs at `http://localhost:8000`, Redis at `localhost:6379`.

**Local Python (requires Redis running separately):**

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Start Redis: docker run -p 6379:6379 -d redis:7-alpine
uvicorn app.main:app --reload
```

## API

- `POST /login` — `{ "user_id": "alice" }`
- `POST /update_position` — `{ "user_id": "alice", "x": 1.0, "y": 2.0 }`
- `GET /user/{user_id}`

**Example requests (PowerShell):**

```powershell
curl -X POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"user_id":"alice"}'
curl -X POST http://localhost:8000/update_position -H "Content-Type: application/json" -d '{"user_id":"alice","x":10.0,"y":5.0}'
curl http://localhost:8000/user/alice
```

## Load Testing

Simulate 50 concurrent users with 5 cycles each:

```powershell
pip install -r requirements-dev.txt
python load_test.py
```

Tune concurrent users and cycles by editing `load_test.py` at the bottom.

## Configuration

Environment variables:
- `REDIS_HOST` (default: `redis`)
- `REDIS_PORT` (default: `6379`)
- `CPU_ITERATIONS` (default: `10000`) — reduce for lighter load during testing

Example with Docker Compose:

Edit `docker-compose.yml` and add to the `app` service:
```yaml
environment:
  - CPU_ITERATIONS=5000
```

## Testing

Run unit tests:

```powershell
pip install -r requirements-dev.txt
pytest tests/ -v
```

Lint and type check:

```powershell
flake8 app tests load_test.py
mypy app --ignore-missing-imports
```

## CI/CD

GitHub Actions workflow (`.github/workflows/ci.yml`) runs on push/PR:
- Lint (flake8)
- Type check (mypy)
- Unit tests (pytest)
- Docker build

## Architecture

- **FastAPI** — async HTTP API with automatic OpenAPI docs at `/docs`
- **Redis** — in-memory store for user sessions and position data (24h TTL)
- **CPU bottleneck** — `heavy_compute()` simulates physics calculations (configurable iterations)
- **Docker** — containerized app + Redis via compose for local dev and CI testing
