"""
campaigns.py
------------
v0.4 — Multi-Step Campaign & Email Performance API

Endpoints:
  POST   /api/v1/campaigns/              — Create campaign (LLM generates steps)
  GET    /api/v1/campaigns/              — List campaigns
  GET    /api/v1/campaigns/{id}          — Get campaign detail
  POST   /api/v1/email-logs/            — Log an email send
  PUT    /api/v1/email-logs/{id}        — Update reply/conversion status
  GET    /api/v1/templates/             — List email templates (ranked by score)
  POST   /api/v1/communication/classify — Classify objection + get response
"""

import asyncio
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.communication_agent import (
    classify_objection_and_respond,
    draft_outreach,
    generate_campaign_steps,
)
from app.agents.base_agent import new_job_id
from app.database import get_db
from app.models.db_models import Campaign, EmailLog, EmailTemplate, Lead, User
from app.models.schemas import (
    CampaignCreateRequest,
    CampaignOut,
    CommunicationRequest,
    CommunicationResponse,
    EmailLogCreate,
    EmailLogOut,
    EmailLogUpdate,
    EmailTemplateOut,
    ObjectionClassifyRequest,
    ObjectionClassifyResponse,
)
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Campaigns & Communication"])


# ---------------------------------------------------------------------------
# Campaigns
# ---------------------------------------------------------------------------

@router.post("/api/v1/campaigns/", response_model=CampaignOut, status_code=201)
async def create_campaign(
    body: CampaignCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignOut:
    """
    Create a 3-step email campaign. LLM generates the step content.
    """

    loop = asyncio.get_event_loop()
    try:
        campaign_data = await loop.run_in_executor(
            None,
            lambda: generate_campaign_steps(
                idea=body.idea,
                target_audience=body.target_audience,
                channel=body.channel,
                tone=body.tone,
            ),
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    steps = campaign_data.get("steps", [])

    campaign = Campaign(
        user_id=user.id,
        name=body.name,
        idea=body.idea,
        status="active",
        steps=steps,
        daily_send_limit=body.daily_send_limit,
    )
    db.add(campaign)
    await db.flush()

    logger.info("Campaign created: %s (%s)", campaign.name, campaign.id)
    return CampaignOut.model_validate(campaign)


@router.get("/api/v1/campaigns/", response_model=list[CampaignOut])
async def list_campaigns(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[CampaignOut]:
    result = await db.execute(
        select(Campaign)
        .where(Campaign.user_id == user.id)
        .order_by(Campaign.created_at.desc())
    )
    campaigns = result.scalars().all()
    return [CampaignOut.model_validate(c) for c in campaigns]


@router.get("/api/v1/campaigns/{campaign_id}", response_model=CampaignOut)
async def get_campaign(
    campaign_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CampaignOut:
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id, Campaign.user_id == user.id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    return CampaignOut.model_validate(campaign)


# ---------------------------------------------------------------------------
# Email Logs
# ---------------------------------------------------------------------------

@router.post("/api/v1/email-logs/", response_model=EmailLogOut, status_code=201)
async def log_email_send(
    body: EmailLogCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> EmailLogOut:
    """Log an email send event. Updates template send_count."""
    # Verify lead belongs to user
    lead_result = await db.execute(
        select(Lead).where(Lead.id == body.lead_id, Lead.user_id == user.id)
    )
    lead = lead_result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")

    email_log = EmailLog(
        user_id=user.id,
        lead_id=body.lead_id,
        template_id=body.template_id,
        campaign_id=body.campaign_id,
        step_number=body.step_number,
    )
    db.add(email_log)

    # Update lead
    lead.emails_sent += 1
    lead.last_contacted = email_log.sent_at

    # Update template metrics if attached
    if body.template_id:
        tmpl_result = await db.execute(
            select(EmailTemplate).where(EmailTemplate.id == body.template_id)
        )
        tmpl = tmpl_result.scalar_one_or_none()
        if tmpl:
            tmpl.send_count += 1
            _update_template_score(tmpl)

    await db.flush()
    return EmailLogOut.model_validate(email_log)


@router.put("/api/v1/email-logs/{log_id}", response_model=EmailLogOut)
async def update_email_log(
    log_id: str,
    body: EmailLogUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> EmailLogOut:
    """Update reply/conversion status for a sent email."""
    result = await db.execute(
        select(EmailLog).where(EmailLog.id == log_id, EmailLog.user_id == user.id)
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Email log not found.")

    changed = False

    if body.reply_received and not log.reply_received:
        log.reply_received = True
        changed = True
        # Update lead engagement
        lead_result = await db.execute(select(Lead).where(Lead.id == log.lead_id))
        lead = lead_result.scalar_one_or_none()
        if lead:
            lead.replies_received += 1
            lead.engagement_score = min(lead.engagement_score + 20, 100)

        # Update template reply metrics
        if log.template_id:
            tmpl_result = await db.execute(select(EmailTemplate).where(EmailTemplate.id == log.template_id))
            tmpl = tmpl_result.scalar_one_or_none()
            if tmpl:
                tmpl.reply_count += 1
                _update_template_score(tmpl)

    if body.converted and not log.converted:
        log.converted = True
        changed = True
        if log.template_id:
            tmpl_result = await db.execute(select(EmailTemplate).where(EmailTemplate.id == log.template_id))
            tmpl = tmpl_result.scalar_one_or_none()
            if tmpl:
                tmpl.conversion_count += 1
                _update_template_score(tmpl)

    if body.objection_type:
        log.objection_type = body.objection_type
    if body.objection_response:
        log.objection_response = body.objection_response

    return EmailLogOut.model_validate(log)


def _update_template_score(tmpl: EmailTemplate) -> None:
    """template_score = conversion_rate * 0.6 + reply_rate * 0.4"""
    if tmpl.send_count > 0:
        tmpl.reply_rate = round(tmpl.reply_count / tmpl.send_count * 100, 2)
        tmpl.conversion_rate = round(tmpl.conversion_count / tmpl.send_count * 100, 2)
    tmpl.template_score = round(
        tmpl.conversion_rate * 0.6 + tmpl.reply_rate * 0.4, 4
    )


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------

@router.get("/api/v1/templates/", response_model=list[EmailTemplateOut])
async def list_templates(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[EmailTemplateOut]:
    """List email templates ranked by performance score."""
    result = await db.execute(
        select(EmailTemplate)
        .where(EmailTemplate.user_id == user.id)
        .order_by(EmailTemplate.template_score.desc())
    )
    templates = result.scalars().all()
    return [EmailTemplateOut.model_validate(t) for t in templates]


# ---------------------------------------------------------------------------
# Objection Classification
# ---------------------------------------------------------------------------

@router.post("/api/v1/communication/classify-objection", response_model=ObjectionClassifyResponse)
async def classify_objection(
    body: ObjectionClassifyRequest,
    idea: str = "",
    target_audience: str = "general audience",
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ObjectionClassifyResponse:
    """
    Classify a prospect reply as an objection and generate a tailored response.
    """
    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(
            None,
            lambda: classify_objection_and_respond(
                reply_text=body.reply_text,
                idea=idea,
                target_audience=target_audience,
            ),
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    # Update the email log if lead_id provided
    if body.lead_id:
        lead_result = await db.execute(
            select(Lead).where(Lead.id == body.lead_id, Lead.user_id == user.id)
        )
        lead = lead_result.scalar_one_or_none()
        if lead:
            lead.replies_received += 1
            lead.engagement_score = min(lead.engagement_score + 10, 100)

    return ObjectionClassifyResponse(
        objection_type=result.get("objection_type", "unknown"),
        tailored_response=result.get("tailored_response", ""),
    )
