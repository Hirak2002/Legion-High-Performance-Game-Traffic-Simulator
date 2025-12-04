# Demo Guide

This guide walks through a complete demonstration of the application for recruiters and evaluators.

## Step 1: Start the Application

### Using Docker Compose (Recommended)
```powershell
docker compose up --build
```

**Expected Output:**
```
[+] Running 2/2
 ✔ Container redis-1  Started
 ✔ Container app-1    Started
```

Wait for: `Application startup complete` message

## Step 2: Verify Services

### Check API Health
```powershell
curl http://localhost:8000/
```

**Expected Response:**
```json
{
  "service": "dummy-game-lobby",
  "status": "ok"
}
```

### Access Swagger Documentation
Open browser: http://localhost:8000/docs

You'll see:
- Interactive API documentation
- All endpoints with schemas
- "Try it out" functionality

## Step 3: Create User Session

### Login Request
```powershell
curl -X POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"user_id":"demo_user_1"}'
```

**Expected Response:**
```json
{
  "status": "ok",
  "user_id": "demo_user_1",
  "took_ms": 42
}
```

**What Happened:**
1. Request validated by Pydantic
2. CPU bottleneck executed (10,000 sqrt operations)
3. User data stored in Redis hash: `user:demo_user_1`
4. 24-hour TTL set on the key
5. Response time includes CPU simulation (~40-50ms)

## Step 4: Update User Position

### Position Update Request
```powershell
curl -X POST http://localhost:8000/update_position -H "Content-Type: application/json" -d '{"user_id":"demo_user_1","x":100.5,"y":250.3}'
```

**Expected Response:**
```json
{
  "status": "ok",
  "user_id": "demo_user_1",
  "took_ms": 45
}
```

**What Happened:**
1. Coordinates validated (x, y as floats)
2. CPU bottleneck executed
3. Position stored in Redis hash: `user:demo_user_1:pos`
4. Timestamp recorded for position update

## Step 5: Retrieve User Data

### Get User Request
```powershell
curl http://localhost:8000/user/demo_user_1
```

**Expected Response:**
```json
{
  "user": {
    "user_id": "demo_user_1",
    "last_seen": "1701234567.89"
  },
  "pos": {
    "x": "100.5",
    "y": "250.3",
    "ts": "1701234567.92"
  }
}
```

**What Happened:**
1. Two Redis HGETALL operations (async)
2. User metadata and position retrieved
3. Combined into single response
4. No CPU bottleneck on read operations

## Step 6: Load Testing

### Run Load Test Script
```powershell
pip install aiohttp
python load_test.py
```

**Expected Output:**
```
User user_0 error: ...
User user_1 error: ...
...
50 users, 5 cycles each: 12.34s
```

**What's Being Tested:**
- 50 concurrent users
- Each user performs 5 position updates
- Login → 5x update_position → get_user
- Total: 50 logins + 250 position updates + 50 retrievals
- All concurrent using asyncio.gather()

**Performance Indicators:**
- Good: <15 seconds total
- Acceptable: 15-30 seconds
- Needs tuning: >30 seconds

### Reducing Load for Faster Testing
Edit `load_test.py`:
```python
asyncio.run(run_load_test(num_users=10, cycles_per_user=2))
```

Or reduce CPU iterations via environment:
```yaml
# docker-compose.yml
environment:
  - CPU_ITERATIONS=1000
```

## Step 7: Monitor Redis Data

### Access Redis CLI
```powershell
docker exec -it $(docker ps -q -f name=redis) redis-cli
```

### Check User Data
```redis
127.0.0.1:6379> HGETALL user:demo_user_1
1) "user_id"
2) "demo_user_1"
3) "last_seen"
4) "1701234567.89"

127.0.0.1:6379> HGETALL user:demo_user_1:pos
1) "x"
2) "100.5"
3) "y"
4) "250.3"
5) "ts"
6) "1701234567.92"

127.0.0.1:6379> TTL user:demo_user_1
(integer) 86395
```

### List All Keys
```redis
127.0.0.1:6379> KEYS user:*
1) "user:demo_user_1"
2) "user:demo_user_1:pos"
3) "user:user_0"
...
```

## Step 8: Run Unit Tests

### Execute Test Suite
```powershell
pip install -r requirements-dev.txt
pytest tests/ -v
```

**Expected Output:**
```
tests/test_main.py::test_root PASSED
tests/test_main.py::test_login_success PASSED
tests/test_main.py::test_login_no_redis PASSED
tests/test_main.py::test_update_position_success PASSED
tests/test_main.py::test_get_user_found PASSED
tests/test_main.py::test_get_user_not_found PASSED

====== 6 passed in 0.42s ======
```

### Run with Coverage
```powershell
pip install pytest-cov
pytest tests/ --cov=app --cov-report=term-missing
```

## Step 9: Test Error Handling

### Non-existent User
```powershell
curl http://localhost:8000/user/nonexistent_user
```

**Expected Response (404):**
```json
{
  "detail": "user not found"
}
```

### Invalid Request Body
```powershell
curl -X POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"wrong_field":"test"}'
```

**Expected Response (422):**
```json
{
  "detail": [
    {
      "loc": ["body", "user_id"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## Step 10: View Logs

### Application Logs
```powershell
docker compose logs -f app
```

### Redis Logs
```powershell
docker compose logs -f redis
```

## Step 11: Stress Test Demonstration

### Simulate Heavy Load
Edit `load_test.py` to increase users:
```python
asyncio.run(run_load_test(num_users=200, cycles_per_user=10))
```

Run:
```powershell
python load_test.py
```

**Watch For:**
- Increased response times due to CPU bottleneck
- Potential connection pool exhaustion
- Redis performance under load
- Error rates if any

### Monitor Resource Usage
```powershell
docker stats
```

**Observe:**
- CPU usage spike during load test
- Memory consumption (should be low)
- Network I/O

## Step 12: Cleanup

### Stop Services
```powershell
docker compose down
```

### Remove Volumes (Clean Slate)
```powershell
docker compose down -v
```

### Remove Images (Full Cleanup)
```powershell
docker compose down -v --rmi all
```

## Common Demo Scenarios

### Scenario 1: Quick Demo (5 minutes)
1. `docker compose up --build` (1 min)
2. Show Swagger docs at /docs (1 min)
3. Run 3 curl commands (login, update, get) (1 min)
4. Show Redis data via redis-cli (1 min)
5. Run load test (1 min)

### Scenario 2: Technical Deep-Dive (15 minutes)
1. Show project structure and documentation (3 min)
2. Walk through `app/main.py` code (3 min)
3. Run unit tests with coverage (2 min)
4. Execute load test with monitoring (3 min)
5. Show CI/CD pipeline in `.github/workflows/ci.yml` (2 min)
6. Discuss scalability in ARCHITECTURE.md (2 min)

### Scenario 3: Code Review Focus (10 minutes)
1. Explain async/await pattern in endpoints (2 min)
2. Show Pydantic validation models (2 min)
3. Demonstrate Redis async client usage (2 min)
4. Review test mocking strategy (2 min)
5. Discuss type hints and code quality (2 min)

## Performance Benchmarks

### Default Configuration (CPU_ITERATIONS=10000)
- Single request latency: 40-50ms
- 50 concurrent users: 10-15s total
- 200 concurrent users: 40-60s total

### Light Configuration (CPU_ITERATIONS=1000)
- Single request latency: 4-8ms
- 50 concurrent users: 1-2s total
- 200 concurrent users: 5-10s total

### Redis Performance
- HSET operation: <1ms
- HGETALL operation: <1ms
- TTL check: <1ms

## Talking Points for Recruiters

1. **Async Architecture**: Proper use of async/await throughout
2. **Type Safety**: Complete type hints for better IDE support
3. **Testing**: Unit tests with mocked dependencies
4. **Containerization**: Production-ready Docker setup
5. **CI/CD**: Automated testing and builds
6. **Documentation**: Comprehensive guides and examples
7. **Code Quality**: Linting, type checking, consistent style
8. **Performance**: Configurable bottleneck for realistic testing
9. **Scalability**: Stateless design, Redis for state
10. **Best Practices**: Clean code, separation of concerns

## Questions & Answers

**Q: Why the CPU bottleneck?**
A: Real game servers have physics calculations. This simulates that load for realistic stress testing.

**Q: Why Redis over PostgreSQL?**
A: Sub-millisecond latency, perfect for session/position data. Easy horizontal scaling.

**Q: How would you scale this?**
A: Add load balancer, multiple app workers, Redis cluster with replication.

**Q: What about WebSockets?**
A: Next phase. FastAPI supports WebSockets for real-time position streaming.

**Q: Production readiness?**
A: Add: health checks, metrics (Prometheus), distributed tracing, rate limiting, auth.
