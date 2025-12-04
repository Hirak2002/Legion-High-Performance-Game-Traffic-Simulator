from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import math
import random
import time
import os
import redis.asyncio as redis


class LoginIn(BaseModel):
    user_id: str


class PositionIn(BaseModel):
    user_id: str
    x: float
    y: float


REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
CPU_ITERATIONS = int(os.getenv("CPU_ITERATIONS", "10000"))

app = FastAPI(title="Dummy Game Lobby", version="1.0")
redis_client: redis.Redis | None = None


async def heavy_compute(iterations: int | None = None) -> float:
    if iterations is None:
        iterations = CPU_ITERATIONS
    s = 0.0
    for _ in range(iterations):
        s += math.sqrt(random.random())
    return s


@app.on_event("startup")
async def startup():
    global redis_client
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    try:
        await redis_client.ping()
    except Exception:
        redis_client = None


@app.get("/")
async def root():
    return {"service": "dummy-game-lobby", "status": "ok"}


@app.post("/login")
async def login(payload: LoginIn):
    if not redis_client:
        raise HTTPException(status_code=503, detail="redis unavailable")
    t0 = time.time()
    await heavy_compute()
    key = f"user:{payload.user_id}"
    await redis_client.hset(key, mapping={"user_id": payload.user_id, "last_seen": str(time.time())})
    await redis_client.expire(key, 60 * 60 * 24)
    return {"status": "ok", "user_id": payload.user_id, "took_ms": int((time.time() - t0) * 1000)}


@app.post("/update_position")
async def update_position(payload: PositionIn):
    if not redis_client:
        raise HTTPException(status_code=503, detail="redis unavailable")
    t0 = time.time()
    await heavy_compute()
    key = f"user:{payload.user_id}:pos"
    await redis_client.hset(key, mapping={"x": payload.x, "y": payload.y, "ts": str(time.time())})
    await redis_client.expire(key, 60 * 60 * 24)
    return {"status": "ok", "user_id": payload.user_id, "took_ms": int((time.time() - t0) * 1000)}


@app.get("/user/{user_id}")
async def get_user(user_id: str):
    if not redis_client:
        raise HTTPException(status_code=503, detail="redis unavailable")
    data = await redis_client.hgetall(f"user:{user_id}")
    if not data:
        raise HTTPException(status_code=404, detail="user not found")
    pos = await redis_client.hgetall(f"user:{user_id}:pos")
    return {"user": data, "pos": pos}
