import asyncio
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import text
from app.database import AsyncSessionLocal
from app.agents.growth_orchestrator import GrowthOrchestrator
from app.models.db_models import GrowthGoal

async def trigger_cycle():
    async with AsyncSessionLocal() as db:
        # Find first active goal
        r = await db.execute(
            text("SELECT id, project_id, user_id FROM growth_goals WHERE status = 'active' LIMIT 1")
        )
        row = r.fetchone()
        
        if not row:
            print("No active growth goals found to trigger.")
            return

        goal_id, project_id, user_id = row
        print(f"Triggering cycle for Goal: {goal_id}, Project: {project_id}")
        
        orch = GrowthOrchestrator(user_id=user_id, goal_id=goal_id, db=db, project_id=project_id)
        result = await orch.tick()
        await db.commit()
        
        print(f"Cycle Result: {result}")

if __name__ == "__main__":
    asyncio.run(trigger_cycle())
