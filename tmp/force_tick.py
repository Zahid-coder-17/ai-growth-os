
import asyncio
from app.agents.growth_orchestrator import GrowthOrchestrator
from app.database import AsyncSessionLocal

async def force_tick():
    project_id = "2931ebe2-ac7c-47a1-a63a-d9f3fb57916c"
    print(f"Forcing tick for project {project_id}...")
    await GrowthOrchestrator.spawn_tick(project_id)
    print("Tick completed.")

if __name__ == "__main__":
    asyncio.run(force_tick())
