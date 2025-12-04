# Quick Reference Card

## Essential Commands

### Start Everything
```powershell
docker compose up --build
```

### Stop Everything
```powershell
docker compose down
```

### View Logs
```powershell
docker compose logs -f app
```

### Run Tests
```powershell
pytest tests/ -v
```

### Run Load Test
```powershell
python load_test.py
```

## API Endpoints

### Health Check
```bash
GET http://localhost:8000/
```

### Login
```bash
POST http://localhost:8000/login
Body: {"user_id": "alice"}
```

### Update Position
```bash
POST http://localhost:8000/update_position
Body: {"user_id": "alice", "x": 10.5, "y": 20.3}
```

### Get User
```bash
GET http://localhost:8000/user/alice
```

## PowerShell Examples

```powershell
# Login
curl -X POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"user_id":"alice"}'

# Update position
curl -X POST http://localhost:8000/update_position -H "Content-Type: application/json" -d '{"user_id":"alice","x":10.0,"y":20.0}'

# Get user
curl http://localhost:8000/user/alice
```

## Development

### Install Dependencies
```powershell
pip install -r requirements.txt -r requirements-dev.txt
```

### Run Locally (no Docker)
```powershell
# Start Redis
docker run -p 6379:6379 -d redis:7-alpine

# Run app
uvicorn app.main:app --reload
```

### Lint Code
```powershell
flake8 app tests load_test.py
```

### Type Check
```powershell
mypy app --ignore-missing-imports
```

## Docker Commands

### Build Image Only
```powershell
docker build -t dummy-game-lobby:latest .
```

### Run Redis Only
```powershell
docker run -p 6379:6379 -d redis:7-alpine
```

### Access Redis CLI
```powershell
docker exec -it $(docker ps -q -f name=redis) redis-cli
```

### View Container Stats
```powershell
docker stats
```

## Redis Commands (in redis-cli)

### View All User Keys
```redis
KEYS user:*
```

### Get User Data
```redis
HGETALL user:alice
```

### Get Position Data
```redis
HGETALL user:alice:pos
```

### Check TTL
```redis
TTL user:alice
```

### Flush All Data
```redis
FLUSHALL
```

## Environment Variables

```bash
REDIS_HOST=redis          # Redis hostname
REDIS_PORT=6379           # Redis port
CPU_ITERATIONS=10000      # Bottleneck iterations
```

## File Structure

```
├── app/main.py           # Core application
├── tests/test_main.py    # Unit tests
├── load_test.py          # Load testing
├── docker-compose.yml    # Service orchestration
├── Dockerfile            # Container image
├── requirements.txt      # Dependencies
└── README.md             # Documentation
```

## Common Issues

### Redis connection failed
```powershell
docker ps | grep redis
docker restart <redis-container-id>
```

### Import errors
```powershell
pip install -r requirements.txt -r requirements-dev.txt
```

### Port already in use
```powershell
# Stop existing services
docker compose down

# Or change port in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead
```

## URLs

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Make Commands (if using Makefile)

```bash
make install      # Install dependencies
make up           # Start services
make down         # Stop services
make test         # Run tests
make lint         # Lint code
make load-test    # Run load test
make clean        # Clean everything
```
