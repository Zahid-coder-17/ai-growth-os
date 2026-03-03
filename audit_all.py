
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import User, Workspace, Project, LandingPage

async def run():
    async with AsyncSessionLocal() as db:
        u_res = await db.execute(select(User))
        for u in u_res.scalars():
            print(f"USER: {u.email} (ID: {u.id})")
            ws_res = await db.execute(select(Workspace).where(Workspace.user_id == u.id))
            for ws in ws_res.scalars():
                print(f"  WORKSPACE: {ws.name} (ID: {ws.id})")
                p_res = await db.execute(select(Project).where(Project.workspace_id == ws.id))
                for p in p_res.scalars():
                    print(f"    PROJECT: {p.name} (ID: {p.id})")
                    lp_res = await db.execute(select(LandingPage).where(LandingPage.project_id == p.id).order_by(LandingPage.version.desc()))
                    lps = lp_res.scalars().all()
                    for lp in lps:
                        print(f"      LP v{lp.version} | Headline: {lp.hero_section.get('headline') if lp.hero_section else 'N/A'}")

if __name__ == "__main__":
    asyncio.run(run())
