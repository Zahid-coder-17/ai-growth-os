
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.db_models import User, Workspace

async def check_db():
    async with AsyncSessionLocal() as db:
        # Get first user
        r = await db.execute(select(User).limit(1))
        user = r.scalar_one_or_none()
        if not user:
            print("No users found. Test script must register first.")
            return
        
        print(f"Testing for user: {user.email}")
        try:
            ws = Workspace(user_id=user.id, name="Manual Test", description="Testing DB", emoji="🧪")
            db.add(ws)
            await db.commit()
            print(f"SUCCESS: Created workspace {ws.id}")
        except Exception as e:
            print(f"FAILED: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(check_db())
