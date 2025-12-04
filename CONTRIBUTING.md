# Contributing Guide

Thank you for your interest in this project! This guide outlines the development workflow and best practices.

## Development Setup

### Prerequisites
- Python 3.11+
- Docker Desktop
- Git
- Make (optional, for convenience commands)

### Local Environment

1. Clone the repository:
```bash
git clone <repository-url>
cd High-Concurrency-Game-Backend-Prototype
```

2. Create virtual environment:
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate    # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt -r requirements-dev.txt
```

4. Start Redis:
```bash
docker run -p 6379:6379 -d redis:7-alpine
```

5. Run the app:
```bash
uvicorn app.main:app --reload
```

## Development Workflow

### 1. Create a Branch
```bash
git checkout -b feature/your-feature-name
```

### 2. Make Changes
- Write clean, idiomatic Python
- Add type hints to all functions
- Keep functions small and focused
- Follow PEP 8 style guide

### 3. Write Tests
```python
# tests/test_your_feature.py
import pytest
from app.main import your_function

def test_your_function():
    result = your_function(input_data)
    assert result == expected_output
```

### 4. Run Tests Locally
```bash
pytest tests/ -v
```

### 5. Lint Your Code
```bash
flake8 app tests load_test.py --max-line-length=120
```

### 6. Type Check
```bash
mypy app --ignore-missing-imports
```

### 7. Commit Changes
```bash
git add .
git commit -m "feat: add new feature description"
```

**Commit Message Format:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Test additions/changes
- `refactor:` Code refactoring
- `perf:` Performance improvements

### 8. Push and Create PR
```bash
git push origin feature/your-feature-name
```

## Code Style Guidelines

### Python Style
- Use async/await for I/O operations
- Type hints on all function signatures
- Docstrings for public functions
- Max line length: 120 characters
- Use f-strings for formatting

### Example
```python
async def fetch_user_data(user_id: str) -> dict[str, any]:
    """
    Retrieve user data from Redis.
    
    Args:
        user_id: Unique identifier for the user
        
    Returns:
        Dictionary containing user data
        
    Raises:
        HTTPException: If user not found or Redis unavailable
    """
    if not redis_client:
        raise HTTPException(status_code=503, detail="redis unavailable")
    
    data = await redis_client.hgetall(f"user:{user_id}")
    if not data:
        raise HTTPException(status_code=404, detail="user not found")
    
    return data
```

## Testing Guidelines

### Unit Tests
- Mock external dependencies (Redis, HTTP clients)
- Test both success and failure cases
- Use descriptive test names
- Aim for >80% code coverage

### Integration Tests
- Use TestClient for API testing
- Test with real Redis in Docker
- Clean up test data after each test

### Load Tests
- Run `load_test.py` before major releases
- Monitor response times and error rates
- Test with various concurrency levels

## Docker Development

### Build Image
```bash
docker build -t dummy-game-lobby:dev .
```

### Run with Compose
```bash
docker compose up --build
```

### View Logs
```bash
docker compose logs -f app
```

### Stop Services
```bash
docker compose down
```

## Environment Variables

Create `.env` file (never commit this):
```env
REDIS_HOST=localhost
REDIS_PORT=6379
CPU_ITERATIONS=5000  # Lower for development
```

## Performance Tuning

### Reducing CPU Load (Development)
Set `CPU_ITERATIONS=1000` in your `.env` file.

### Redis Connection Pool
Adjust in `app/main.py`:
```python
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    max_connections=50,
    decode_responses=True
)
```

### Uvicorn Workers
For production, increase workers in `Dockerfile`:
```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

## Common Issues

### Redis Connection Failed
```bash
# Check if Redis is running
docker ps | grep redis

# Restart Redis
docker restart <redis-container-id>
```

### Import Errors
```bash
# Ensure you're in the virtual environment
which python  # Should point to .venv/bin/python

# Reinstall dependencies
pip install -r requirements.txt -r requirements-dev.txt
```

### Tests Failing
```bash
# Run with verbose output
pytest tests/ -v -s

# Run specific test
pytest tests/test_main.py::test_login_success -v
```

## Debugging

### Enable Debug Logging
```python
# app/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Use VS Code Debugger
Add to `.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "FastAPI",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": ["app.main:app", "--reload"],
            "jinja": true
        }
    ]
}
```

## Release Checklist

Before creating a release:

- [ ] All tests pass (`pytest tests/ -v`)
- [ ] No linting errors (`flake8 app tests`)
- [ ] Type checks pass (`mypy app`)
- [ ] Load test runs successfully (`python load_test.py`)
- [ ] Docker build succeeds (`docker build .`)
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Version number is bumped

## Questions or Issues?

- Check existing GitHub Issues
- Review documentation in `README.md` and `ARCHITECTURE.md`
- Create a new issue with detailed description

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.
