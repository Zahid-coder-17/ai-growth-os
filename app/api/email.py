
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.models.db_models import User, EmailAccount
from app.models.schemas import EmailAccountCreate, EmailAccountOut
from app.services.auth_service import get_current_user
from app.services.security_service import SecurityService

router = APIRouter(prefix="/api/v1/email", tags=["Email Automation"])

@router.post("/accounts", response_model=EmailAccountOut)
async def add_email_account(
    body: EmailAccountCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add an SMTP account with encrypted password."""
    encrypted_pw = SecurityService.encrypt(body.password)
    
    account = EmailAccount(
        user_id=user.id,
        email=body.email,
        smtp_host=body.smtp_host,
        smtp_port=body.smtp_port,
        encrypted_password=encrypted_pw,
        provider=body.provider,
        daily_limit=body.daily_limit
    )
    db.add(account)
    await db.commit()
    return account

@router.get("/accounts", response_model=List[EmailAccountOut])
async def list_email_accounts(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    from sqlalchemy import select
    stmt = select(EmailAccount).where(EmailAccount.user_id == user.id)
    res = await db.execute(stmt)
    return res.scalars().all()
