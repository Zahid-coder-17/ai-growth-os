
import asyncio
import json
from datetime import datetime
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import User, Workspace, Project, AgentEventLog
from app.services.lifecycle_engine import LifecycleEngine

async def setup_nightwear_demo():
    async with AsyncSessionLocal() as db:
        # 1. Get or create a user (assuming dev mode has a user)
        res = await db.execute(select(User).limit(1))
        user = res.scalar()
        if not user:
            print("No user found. Please register first.")
            return

        # 2. Get or create Workspace
        ws_res = await db.execute(select(Workspace).where(Workspace.user_id == user.id))
        workspace = ws_res.scalar()
        if not workspace:
            workspace = Workspace(
                user_id=user.id,
                name="E-Commerce Mastery",
                description="Testing high-ticket retail ideas",
                emoji="🛍️"
            )
            db.add(workspace)
            await db.flush()

        # 3. Initialize the Project
        project = Project(
            workspace_id=workspace.id,
            name="Alpha Sleep: Men's Nightwear",
            business_idea="High-performance, moisture-wicking premium nightwear for high-achieving men.",
            target_audience="Professional men, 30-50, athletic build, high stress, values sleep quality.",
            niche="Luxury Athletic Sleepwear",
            pricing="Premium ($85 - $150 per set)",
            revenue_goal=10000.0,
            emoji="🌙",
            automation_level="semi_auto"
        )
        db.add(project)
        await db.flush()
        
        print(f"--- PROJECT CREATED: {project.id} ---")

        # 4. Immediate Execution: Run Market Validation (Fast)
        print("Running persistent market validation...")
        report = await LifecycleEngine.validate_market_persistent(project.id, db)
        print(f"Market Demand Score: {report.demand_score}%")

        # 5. Immediate Execution: Generate ICPs
        print("Generating Ideal Customer Profiles...")
        icps = await LifecycleEngine.generate_icp(project.id, db)
        print(f"Generated {len(icps)} persistent ICPs.")

        await db.commit()
        print("\nDEMO INITIALIZATION COMPLETE.")
        print(f"User can now visit: /projects/{project.id}")

if __name__ == "__main__":
    asyncio.run(setup_nightwear_demo())
