
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import User, Workspace, Project, LandingPage

async def run():
    async with AsyncSessionLocal() as db:
        res = await db.execute(select(Project).join(Workspace).join(User))
        projects = res.scalars().all()
        print(f"DEBUG: Found {len(projects)} projects total.")
        for p in projects:
            ws = await db.get(Workspace, p.workspace_id)
            user = await db.get(User, ws.user_id)
            lp_res = await db.execute(select(LandingPage).where(LandingPage.project_id == p.id))
            lps = lp_res.scalars().all()
            print(f"- Project: '{p.name}' | User: {user.email} | LPs: {len(lps)}")
            for lp in lps:
                print(f"    v{lp.version}")

if __name__ == "__main__":
    asyncio.run(run())
