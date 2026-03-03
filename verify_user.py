
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import User, Workspace, Project, LandingPage

async def run():
    async with AsyncSessionLocal() as db:
        email = "yadkizahidahmed32@gmail.com"
        res = await db.execute(select(User).where(User.email == email))
        user = res.scalar_one_or_none()
        if not user:
            print(f"ERROR: User {email} not found in DB.")
            return
        
        print(f"USER: {user.email} (ID: {user.id})")
        ws_res = await db.execute(select(Workspace).where(Workspace.user_id == user.id))
        workspaces = ws_res.scalars().all()
        print(f"Found {len(workspaces)} workspaces.")
        
        for ws in workspaces:
            print(f"  WORKSPACE: {ws.name} (ID: {ws.id})")
            p_res = await db.execute(select(Project).where(Project.workspace_id == ws.id))
            projects = p_res.scalars().all()
            print(f"    Found {len(projects)} projects.")
            for p in projects:
                print(f"    PROJECT: {p.name} (ID: {p.id}) | Idea: {p.business_idea[:50]}")
                lp_res = await db.execute(select(LandingPage).where(LandingPage.project_id == p.id).order_by(LandingPage.version.desc()))
                lps = lp_res.scalars().all()
                print(f"      LPs: {len(lps)}")
                for lp in lps:
                    print(f"        v{lp.version} - Created: {lp.created_at}")

if __name__ == "__main__":
    asyncio.run(run())
