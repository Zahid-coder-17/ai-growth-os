
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import Project, LandingPage

async def run():
    async with AsyncSessionLocal() as db:
        res = await db.execute(select(Project).where(Project.name.like('%AI Testing%')))
        p = res.scalar_one_or_none()
        if p:
            print(f"Project Name: {p.name}")
            print(f"Project Idea: {p.business_idea}")
            lp_res = await db.execute(select(LandingPage).where(LandingPage.project_id == p.id))
            lps = lp_res.scalars().all()
            for lp in lps:
                print(f"  v{lp.version} created at {lp.created_at}")
                print(f"    Headline: {lp.hero_section.get('headline') if lp.hero_section else 'None'}")
if __name__ == "__main__":
    asyncio.run(run())
