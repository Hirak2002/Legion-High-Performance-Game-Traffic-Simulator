import asyncio
import aiohttp
import random
import time
from typing import List


BASE_URL = "http://localhost:8000"


async def login_user(session: aiohttp.ClientSession, user_id: str) -> dict:
    async with session.post(
        f"{BASE_URL}/login",
        json={"user_id": user_id}
    ) as resp:
        return await resp.json()


async def update_position(session: aiohttp.ClientSession, user_id: str) -> dict:
    async with session.post(
        f"{BASE_URL}/update_position",
        json={"user_id": user_id, "x": random.uniform(0, 100), "y": random.uniform(0, 100)}
    ) as resp:
        return await resp.json()


async def get_user(session: aiohttp.ClientSession, user_id: str) -> dict:
    async with session.get(f"{BASE_URL}/user/{user_id}") as resp:
        if resp.status == 404:
            return {"error": "not found"}
        return await resp.json()


async def simulate_user(session: aiohttp.ClientSession, user_id: str, cycles: int = 5):
    try:
        await login_user(session, user_id)
        for _ in range(cycles):
            await update_position(session, user_id)
            await asyncio.sleep(random.uniform(0.1, 0.5))
        await get_user(session, user_id)
    except Exception as e:
        print(f"User {user_id} error: {e}")


async def run_load_test(num_users: int = 50, cycles_per_user: int = 5):
    connector = aiohttp.TCPConnector(limit=200)
    timeout = aiohttp.ClientTimeout(total=60)
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        t0 = time.time()
        tasks = [
            simulate_user(session, f"user_{i}", cycles_per_user)
            for i in range(num_users)
        ]
        await asyncio.gather(*tasks)
        elapsed = time.time() - t0
        print(f"\n{num_users} users, {cycles_per_user} cycles each: {elapsed:.2f}s")


if __name__ == "__main__":
    asyncio.run(run_load_test(num_users=50, cycles_per_user=5))
