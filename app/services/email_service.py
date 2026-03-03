
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import EmailAccount, EmailLog, Lead, Campaign
from app.services.security_service import SecurityService
from app.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    """Handles SMTP-based email outreach with rate limiting and logging."""

    @staticmethod
    async def send_email(
        db: AsyncSession,
        email_account_id: str,
        to_email: str,
        subject: str,
        body: str,
        lead_id: str = None,
        campaign_id: str = None
    ) -> bool:
        """Sends a single email via SMTP."""
        
        # 1. Load account
        account = await db.get(EmailAccount, email_account_id)
        if not account or not account.active_status:
            logger.error("Email account not found or inactive")
            return False

        # 2. Check Daily Limit
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        stmt = select(func.count(EmailLog.id)).where(
            EmailLog.sent_at >= today_start,
            EmailLog.user_id == account.user_id
        )
        res = await db.execute(stmt)
        sent_today = res.scalar() or 0
        
        if sent_today >= account.daily_limit:
            logger.warning("Daily email limit reached for account %s", account.email)
            return False

        # 3. Decrypt password
        password = SecurityService.decrypt(account.encrypted_password)
        if password == "DECRYPTION_FAILED":
            logger.error("Failed to decrypt email password")
            return False

        # 4. Prepare message
        msg = MIMEMultipart()
        msg['From'] = account.email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add Unsubscribe link if lead provided
        if lead_id:
            unsubscribe_link = f"{settings.api_url}/api/v1/leads/{lead_id}/unsubscribe"
            body += f"\n\n---\nTo unsubscribe, click here: {unsubscribe_link}"
        
        msg.attach(MIMEText(body, 'plain'))

        # 5. Execute SMTP send
        try:
            with smtplib.SMTP(account.smtp_host, account.smtp_port) as server:
                server.starttls()
                server.login(account.email, password)
                server.send_message(msg)
            
            # 6. Log success
            log = EmailLog(
                user_id=account.user_id,
                lead_id=lead_id,
                campaign_id=campaign_id,
                sent_at=datetime.utcnow()
            )
            db.add(log)
            
            # Update Lead stats
            if lead_id:
                lead = await db.get(Lead, lead_id)
                if lead:
                    lead.emails_sent += 1
                    lead.last_contacted = datetime.utcnow()
                    lead.status = "CONTACTED"

            await db.commit()
            return True

        except Exception as e:
            logger.error("SMTP Error: %s", e)
            return False

    @staticmethod
    async def process_campaign_queue(db: AsyncSession, project_id: str):
        """Processes pending emails for active campaigns in a project."""
        # 1. Load active campaigns
        stmt = select(Campaign).where(Campaign.project_id == project_id, Campaign.status == "active")
        res = await db.execute(stmt)
        campaigns = res.scalars().all()
        
        for camp in campaigns:
            # 2. Get an active email account for this user
            acc_stmt = select(EmailAccount).where(EmailAccount.user_id == camp.user_id, EmailAccount.active_status == True)
            acc_res = await db.execute(acc_stmt)
            account = acc_res.scalar_one_or_none()
            if not account:
                logger.warning("No active email account for campaign %s", camp.name)
                continue

            # 3. Load leads for this project/segment
            lead_stmt = select(Lead).where(Lead.project_id == project_id)
            if camp.segment_id:
                lead_stmt = lead_stmt.where(Lead.segment == camp.segment_id)
            
            lead_res = await db.execute(lead_stmt)
            leads = lead_res.scalars().all()

            steps = camp.steps or []
            if not steps: continue

            for lead in leads:
                # 4. Check lead's progress in this campaign
                log_stmt = select(EmailLog).where(
                    EmailLog.lead_id == lead.id, 
                    EmailLog.campaign_id == camp.id
                ).order_by(EmailLog.sent_at.desc()).limit(1)
                
                log_res = await db.execute(log_stmt)
                last_log = log_res.scalar_one_or_none()

                next_step_idx = 0
                if last_log:
                    # Find which step was last sent
                    last_step_num = getattr(last_log, 'step_number', 1)
                    next_step_idx = last_step_num # index is 0-based, step_number is 1-based
                    
                    # Check if enough time has passed (days_offset)
                    if next_step_idx < len(steps):
                        days_delay = steps[next_step_idx].get('days_offset', 1)
                        if datetime.utcnow() < last_log.sent_at + timedelta(days=days_delay):
                            continue # Not ready for next step yet
                
                if next_step_idx < len(steps):
                    step_data = steps[next_step_idx]
                    logger.info("Auto-sending Step %d for campaign %s to %s", next_step_idx + 1, camp.name, lead.email)
                    
                    success = await EmailService.send_email(
                        db=db,
                        email_account_id=account.id,
                        to_email=lead.email,
                        subject=step_data.get('subject', 'Follow up'),
                        body=step_data.get('body', ''),
                        lead_id=lead.id,
                        campaign_id=camp.id
                    )
                    
                    if success:
                        # Update the log we just created with the step_number
                        # (The send_email creates a log but doesn't know the step_number yet)
                        # We refetch the latest log for this lead
                        new_log_res = await db.execute(
                            select(EmailLog).where(EmailLog.lead_id == lead.id).order_by(EmailLog.sent_at.desc()).limit(1)
                        )
                        new_log = new_log_res.scalar_one_or_none()
                        if new_log:
                            new_log.step_number = next_step_idx + 1
                            await db.commit()

