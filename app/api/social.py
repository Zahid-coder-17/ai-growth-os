
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.models.db_models import User, SocialAccount
from app.models.schemas import SocialAccountCreate, SocialAccountOut, PostQueueCreate, PostQueueOut
from app.services.auth_service import get_current_user
from app.services.security_service import SecurityService
from app.services.social_service import SocialService

router = APIRouter(prefix="/api/v1/social", tags=["Social Integration"])

@router.post("/accounts", response_model=SocialAccountOut)
async def link_social_account(
    body: SocialAccountCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Link a social account with encrypted tokens."""
    # Encrypt tokens before saving
    encrypted_access = SecurityService.encrypt(body.access_token)
    encrypted_refresh = SecurityService.encrypt(body.refresh_token) if body.refresh_token else None
    
    account = SocialAccount(
        user_id=user.id,
        platform=body.platform,
        encrypted_access_token=encrypted_access,
        encrypted_refresh_token=encrypted_refresh,
        expires_at=body.expires_at
    )
    db.add(account)
    await db.commit()
    return account

@router.post("/post", response_model=dict)
async def schedule_post(
    project_id: str,
    body: PostQueueCreate,
    db: AsyncSession = Depends(get_db)
):
    """Schedule or execute a social post."""
    success = await SocialService.post_to_instagram(
        db, project_id, body.content, body.media_url
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to post to Instagram")
    return {"status": "success"}
