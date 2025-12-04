from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import math
import random
import time

class LoginIn(BaseModel):
    user_id: str

class PositionIn(BaseModel):
    user_id: str
    x: float
    y: float

app = FastAPI(title="Dummy Game Lobby (Demo Mode)", version="1.0")

users_store = {}
positions_store = {}

async def heavy_compute(iterations: int = 10_000) -> float:
    s = 0.0
    for _ in range(iterations):
        s += math.sqrt(random.random())
    return s

@app.get("/")
async def root():
    return {"service": "dummy-game-lobby", "status": "ok", "mode": "demo"}

@app.post("/login")
async def login(payload: LoginIn):
    t0 = time.time()
    await heavy_compute()
    users_store[payload.user_id] = {
        "user_id": payload.user_id,
        "last_seen": str(time.time())
    }
    elapsed = int((time.time() - t0) * 1000)
    return {"status": "ok", "user_id": payload.user_id, "took_ms": elapsed}

@app.post("/update_position")
async def update_position(payload: PositionIn):
    t0 = time.time()
    await heavy_compute()
    positions_store[payload.user_id] = {
        "x": payload.x,
        "y": payload.y,
        "ts": str(time.time())
    }
    elapsed = int((time.time() - t0) * 1000)
    return {"status": "ok", "user_id": payload.user_id, "took_ms": elapsed}

@app.get("/user/{user_id}")
async def get_user(user_id: str):
    if user_id not in users_store:
        raise HTTPException(status_code=404, detail="user not found")
    
    user_data = users_store.get(user_id, {})
    pos_data = positions_store.get(user_id, {})
    
    return {"user": user_data, "pos": pos_data}

@app.get("/stats")
async def stats():
    return {
        "total_users": len(users_store),
        "total_positions": len(positions_store),
        "users": list(users_store.keys())
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
