import asyncio
from app.database import AsyncSessionLocal
from sqlalchemy import text

async def find_goal():
    async with AsyncSessionLocal() as db:
        res = await db.execute(text("SELECT id, project_id, user_id FROM growth_goals WHERE status = 'active' LIMIT 1"))
        goal = res.fetchone()
        if goal:
            print(f"Goal Found: ID={goal[0]}, Project={goal[1]}, User={goal[2]}")
        else:
            print("No active growth goals found.")

if __name__ == "__main__":
    asyncio.run(find_goal())
