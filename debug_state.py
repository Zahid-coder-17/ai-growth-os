
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import User, Workspace, Project, LandingPage

async def run():
    async with AsyncSessionLocal() as db:
        u_res = await db.execute(select(User))
        users = u_res.scalars().all()
        print(f"--- USERS: {len(users)} ---")
        for u in users:
            print(f"User: {u.email} (ID: {u.id})")
            ws_res = await db.execute(select(Workspace).where(Workspace.user_id == u.id))
            workspaces = ws_res.scalars().all()
            for ws in workspaces:
                print(f"  Workspace: {ws.name} (ID: {ws.id})")
                p_res = await db.execute(select(Project).where(Project.workspace_id == ws.id))
                projects = p_res.scalars().all()
                for p in projects:
                    print(f"    Project: {p.name} (ID: {p.id})")
                    lp_res = await db.execute(select(LandingPage).where(LandingPage.project_id == p.id).order_by(LandingPage.version.desc()))
                    lps = lp_res.scalars().all()
                    print(f"      LPs: {len(lps)}")
                    for lp in lps:
                        print(f"        v{lp.version} - Created: {lp.created_at}")
        print("-" * 30)

if __name__ == "__main__":
    asyncio.run(run())
