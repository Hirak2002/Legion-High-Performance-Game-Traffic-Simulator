@echo off
REM Quick start script for Windows

echo [*] Building and starting services...
docker compose up --build -d

timeout /t 3 /nobreak

echo [*] API ready at http://localhost:8000
echo [*] Swagger docs at http://localhost:8000/docs
echo.
echo [*] Test endpoints:
echo     curl -X POST http://localhost:8000/login -H "Content-Type: application/json" -d "{\"user_id\":\"test\"}"
echo     curl http://localhost:8000/user/test
echo.
echo [*] To stop: docker compose down
