# Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Layer                             │
│  (Load Test Script / Browser / cURL / Mobile App)           │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP/JSON
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  FastAPI Application                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Uvicorn Server (2 workers, uvloop event loop)      │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Endpoints:                                                  │
│  ├─ POST /login            → Create user session            │
│  ├─ POST /update_position  → Update (x,y) coordinates       │
│  └─ GET  /user/{id}        → Retrieve user data             │
│                                                              │
│  Middleware:                                                 │
│  ├─ Pydantic validation                                     │
│  ├─ Async request handling                                  │
│  └─ CPU bottleneck simulation (heavy_compute)               │
└────────────────────┬────────────────────────────────────────┘
                     │ redis.asyncio
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                     Redis Database                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  In-Memory Key-Value Store                          │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Data Structure:                                             │
│  ├─ user:{user_id}      → Hash {user_id, last_seen}        │
│  └─ user:{user_id}:pos  → Hash {x, y, ts}                  │
│                                                              │
│  Features:                                                   │
│  ├─ 24-hour TTL on all keys                                 │
│  ├─ Sub-millisecond latency                                 │
│  └─ Async connection pooling                                │
└─────────────────────────────────────────────────────────────┘

                     Docker Compose Orchestration
┌─────────────────────────────────────────────────────────────┐
│  Service: app                Service: redis                  │
│  Port: 8000                  Port: 6379                      │
│  Workers: 2                  Image: redis:7-alpine           │
│  Env: CPU_ITERATIONS=10000   Volume: redis-data              │
└─────────────────────────────────────────────────────────────┘

                          CI/CD Pipeline
┌─────────────────────────────────────────────────────────────┐
│  GitHub Actions Workflow (.github/workflows/ci.yml)         │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │  Flake8    │→ │   Mypy     │→ │   Pytest   │            │
│  │  Linting   │  │ Type Check │  │ Unit Tests │            │
│  └────────────┘  └────────────┘  └────────────┘            │
│                         ↓                                    │
│                  ┌────────────┐                              │
│                  │Docker Build│                              │
│                  └────────────┘                              │
└─────────────────────────────────────────────────────────────┘

                      Performance Flow
┌─────────────────────────────────────────────────────────────┐
│  Request → Validation → heavy_compute() → Redis I/O → JSON  │
│             (sync)         (CPU bound)      (async)          │
│                                                              │
│  Bottleneck: Intentional CPU load (10,000 sqrt operations)  │
│  Purpose: Simulate physics/game logic under stress          │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow Example

### Login Request
```
1. Client: POST /login {"user_id": "alice"}
2. FastAPI: Validate with Pydantic
3. FastAPI: Execute heavy_compute() (CPU stress)
4. Redis: HSET user:alice {user_id: alice, last_seen: 1701234567.89}
5. Redis: EXPIRE user:alice 86400
6. Response: {"status": "ok", "user_id": "alice", "took_ms": 45}
```

### Position Update
```
1. Client: POST /update_position {"user_id": "alice", "x": 10.5, "y": 20.3}
2. FastAPI: Validate coordinates
3. FastAPI: Execute heavy_compute() (CPU stress)
4. Redis: HSET user:alice:pos {x: 10.5, y: 20.3, ts: 1701234567.89}
5. Redis: EXPIRE user:alice:pos 86400
6. Response: {"status": "ok", "user_id": "alice", "took_ms": 42}
```

### User Retrieval
```
1. Client: GET /user/alice
2. FastAPI: No validation needed (path param)
3. Redis: HGETALL user:alice → {user_id: alice, last_seen: ...}
4. Redis: HGETALL user:alice:pos → {x: 10.5, y: 20.3, ts: ...}
5. Response: {"user": {...}, "pos": {...}}
```

## Scalability Pattern

```
          Load Balancer (nginx/traefik)
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
     App-1       App-2       App-3
    (worker)    (worker)    (worker)
        │           │           │
        └───────────┼───────────┘
                    ▼
            Redis Cluster
         ┌──────┬──────┬──────┐
         │ M1   │ M2   │ M3   │
         │ S1   │ S2   │ S3   │
         └──────┴──────┴──────┘
```
