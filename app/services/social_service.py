
import logging
import httpx
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import SocialAccount, PostQueue, SocialAnalytics, Project
from app.services.security_service import SecurityService
from app.config import settings

logger = logging.getLogger(__name__)

GRAPH_API_BASE = "https://graph.facebook.com/v19.0"

class SocialService:
    """Handles Official Instagram Graph API operations with Production safety."""

    @staticmethod
    async def post_to_instagram(
        db: AsyncSession,
        project_id: str,
        content: str,
        media_url: str = "https://placehold.co/1080x1080/000000/FFFFFF.png?text=AI+Generated+Content"
    ) -> bool:
        """Executes a 2-step IG Graph API post process."""
        
        # 1. Load project and account
        project = await db.get(Project, project_id)
        if not project: return False
        
        stmt = select(SocialAccount).where(
            SocialAccount.user_id == project.workspace.user_id,
            SocialAccount.platform == "instagram"
        )
        res = await db.execute(stmt)
        account = res.scalar_one_or_none()
        
        if not account or not account.encrypted_access_token:
            logger.warning("No linked Instagram account for project %s", project_id)
            return False

        # 2. Rate Limit Check
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        limit_stmt = select(func.count(PostQueue.id)).where(
            PostQueue.project_id == project_id,
            PostQueue.status == "SENT",
            PostQueue.scheduled_time >= today_start
        )
        limit_res = await db.execute(limit_stmt)
        if (limit_res.scalar() or 0) >= 3:
            logger.warning("Project %s hit daily IG limit", project_id)
            return False

        # 3. Execution (Mock or Real)
        payload = {"status": "FAILED", "ig_id": None}
        
        if settings.social_mock_mode:
            logger.info("SOCIAL_MOCK: Simulating post for %s: '%s'", project_id, content[:30])
            payload = {"status": "SENT", "ig_id": "MOCK_123456789"}
        else:
            try:
                token = SecurityService.decrypt(account.encrypted_access_token)
                ig_user_id = account.external_id # Linked IG Business ID
                
                async with httpx.AsyncClient() as client:
                    # STEP A: Create Media Container
                    cont_url = f"{GRAPH_API_BASE}/{ig_user_id}/media"
                    res_a = await client.post(cont_url, params={
                        "image_url": media_url,
                        "caption": content,
                        "access_token": token
                    })
                    if res_a.status_code != 200:
                        raise ValueError(f"Container Error: {res_a.text}")
                    container_id = res_a.json().get("id")

                    # STEP B: Publish Container
                    pub_url = f"{GRAPH_API_BASE}/{ig_user_id}/media_publish"
                    res_b = await client.post(pub_url, params={
                        "creation_id": container_id,
                        "access_token": token
                    })
                    if res_b.status_code != 200:
                        raise ValueError(f"Publish Error: {res_b.text}")
                    
                    payload = {"status": "SENT", "ig_id": res_b.json().get("id")}
            
            except Exception as e:
                logger.error("Instagram Graph API Failure: %s", e)
                payload["error"] = str(e)

        # 4. Persistence
        if payload["status"] == "SENT":
            post = PostQueue(
                project_id=project_id,
                platform="instagram",
                content=content,
                media_url=media_url,
                scheduled_time=datetime.utcnow(),
                status="SENT",
                external_id=payload["ig_id"]
            )
            db.add(post)
            await db.commit()
            return True
        
        return False

    @staticmethod
    async def fetch_analytics(db: AsyncSession, project_id: str):
        """Pulls engagement data from Graph API/Insights."""
        logger.info("Analytics fetch requested for %s", project_id)
        # In a real SaaS, this would iterate through SENT posts and call /{ig-id}/insights
        pass
