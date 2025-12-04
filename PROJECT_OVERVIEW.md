# Project Overview: High-Concurrency Game Backend Prototype

## Executive Summary

This project demonstrates a production-ready FastAPI microservice designed to handle high-frequency requests under load. Built as a "dummy" game lobby to showcase backend engineering skills in distributed systems, async programming, and containerization.

## Technical Architecture

### Stack
- **API Framework**: FastAPI (async Python)
- **Database**: Redis (in-memory, sub-millisecond latency)
- **Runtime**: Uvicorn with uvloop event loop
- **Containerization**: Docker + Docker Compose
- **Testing**: pytest with async support
- **CI/CD**: GitHub Actions

### Design Decisions

1. **FastAPI over Flask/Django**
   - Native async/await support for I/O-bound operations
   - Automatic OpenAPI documentation
   - Type validation with Pydantic

2. **Redis over PostgreSQL**
   - Sub-millisecond read/write latency
   - Perfect for session/position data with TTL
   - Horizontal scalability via clustering

3. **Intentional Bottleneck**
   - `heavy_compute()` simulates CPU-bound physics calculations
   - Configurable via `CPU_ITERATIONS` env var
   - Demonstrates realistic mixed workload (I/O + CPU)

## Key Features

### API Endpoints
- `POST /login` - User session creation with Redis storage
- `POST /update_position` - Real-time coordinate updates
- `GET /user/{id}` - Retrieve user state and position

### Performance Characteristics
- Async I/O for Redis operations
- Configurable CPU bottleneck for stress testing
- Multi-worker deployment (2 workers in Docker)
- Connection pooling via uvicorn

### Development Features
- Unit tests with mocked Redis
- Load testing script (50 concurrent users)
- Flake8 linting + mypy type checking
- Docker Compose for local dev
- GitHub Actions CI pipeline

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   └── main.py              # Core API logic
├── tests/
│   ├── __init__.py
│   └── test_main.py         # Unit tests
├── .github/
│   └── workflows/
│       └── ci.yml           # CI/CD pipeline
├── docker-compose.yml       # Multi-service orchestration
├── Dockerfile               # App containerization
├── requirements.txt         # Production dependencies
├── requirements-dev.txt     # Dev dependencies
├── load_test.py             # Async load testing
├── pytest.ini               # Test configuration
├── Makefile                 # Convenience commands
├── run.bat / run.sh         # Quick-start scripts
└── README.md                # Documentation
```

## Running the Project

### Quick Start (Docker)
```bash
docker compose up --build
```
Access: http://localhost:8000

### Development Mode
```bash
python -m venv .venv
.venv/Scripts/Activate.ps1   # Windows
pip install -r requirements.txt -r requirements-dev.txt
docker run -p 6379:6379 -d redis:7-alpine
uvicorn app.main:app --reload
```

### Running Tests
```bash
pytest tests/ -v
```

### Load Testing
```bash
python load_test.py
```

## Code Quality

### Testing Coverage
- Unit tests with mocked Redis
- Integration testing via TestClient
- Async test support via pytest-asyncio

### Linting & Type Safety
- Flake8 for code style
- Mypy for static type checking
- Type hints throughout codebase

### CI/CD Pipeline
- Automated linting on every push
- Test suite execution
- Docker build verification

## Scalability Considerations

### Horizontal Scaling
- Stateless API design (all state in Redis)
- Multiple uvicorn workers
- Redis clustering support

### Performance Tuning
- Configurable CPU iterations
- Connection pooling
- Async I/O for all database operations

## Skills Demonstrated

1. **Async Programming**: FastAPI + redis.asyncio
2. **Containerization**: Docker multi-stage builds
3. **Testing**: Unit tests, load tests, CI automation
4. **API Design**: RESTful endpoints with proper status codes
5. **Documentation**: Clear README, inline type hints
6. **DevOps**: Docker Compose, GitHub Actions
7. **Code Quality**: Linting, type checking, clean code principles

## Future Enhancements (Not Implemented)

- WebSocket support for real-time position streaming
- Rate limiting via Redis
- Prometheus metrics endpoint
- Distributed tracing (OpenTelemetry)
- Redis cluster configuration
- Kubernetes deployment manifests
- Load balancer configuration (nginx/traefik)

## Contact & Portfolio

This project serves as a technical demonstration for backend engineering roles requiring:
- High-concurrency systems design
- Async Python expertise
- Containerization & orchestration
- Test-driven development
- Production-ready code practices
