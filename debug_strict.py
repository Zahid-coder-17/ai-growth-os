
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import User, Workspace, Project, LandingPage

async def run():
    async with AsyncSessionLocal() as db:
        res = await db.execute(select(User))
        for u in res.scalars():
            print(f"USER: {u.email} (ID: {u.id})")
            ws_res = await db.execute(select(Workspace).where(Workspace.user_id == u.id))
            for ws in ws_res.scalars():
                print(f"  WORKSPACE: {ws.name} (ID: {ws.id})")
                p_res = await db.execute(select(Project).where(Project.workspace_id == ws.id))
                for p in p_res.scalars():
                    print(f"    PROJECT: {p.name} (ID: {p.id})")
                    lp_res = await db.execute(select(LandingPage).where(LandingPage.project_id == p.id))
                    for lp in lp_res.scalars():
                        print(f"      LP v{lp.version} | Created: {lp.created_at}")

if __name__ == "__main__":
    asyncio.run(run())
