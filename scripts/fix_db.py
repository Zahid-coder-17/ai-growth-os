
import asyncio
from app.database import engine, Base
from app.models import db_models  # Ensure all models are imported

async def fix_db():
    print("Attempting to create all missing tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Done.")

if __name__ == "__main__":
    asyncio.run(fix_db())
