
import logging
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from app.config import settings

logger = logging.getLogger(__name__)

class EmailAutomationService:
    @staticmethod
    async def send_transactional_email(to_email: str, subject: str, content: str):
        """
        Sends a transactional email using SendGrid.
        """
        if not settings.sendgrid_api_key:
            logger.warning("SENDGRID_API_KEY not configured. Skipping email.")
            return False

        message = Mail(
            from_email=settings.from_email,
            to_emails=to_email,
            subject=subject,
            plain_text_content=content
        )

        try:
            sg = SendGridAPIClient(settings.sendgrid_api_key)
            response = sg.send(message)
            logger.info(f"Email sent to {to_email}. Status Code: {response.status_code}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email via SendGrid: {str(e)}")
            return False

    @staticmethod
    async def track_campaign_performance(campaign_id: str):
        """
        Placeholder for tracking opens/clicks from SendGrid Webhooks.
        """
        pass
