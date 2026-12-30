import logging
import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage

from python_http_client.exceptions import HTTPError
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from app.core.env_config import env_config
from app.core.exceptions.third_party_services import EmailDeliveryError
from app.core.setting_config import app_config

logger = logging.getLogger(__name__)

# The Interface (The Contract)
class EmailProvider(ABC):
    """Abstract base class for email provider"""

    @abstractmethod
    def send_email(self, to_email: str, subject: str, html_body: str) -> None:
        pass


# SendGrid implementation
class SendGridProvider(EmailProvider):
    def send_email(self, to_email: str, subject: str, html_body: str) -> None:
        sender_email = app_config.mail.default_sender
        api_key = env_config.SENDGRID_API_KEY

        if not sender_email or not api_key:
            logger.error("SendGrid configuration is missing")
            return

        mail_object = Mail(
            from_email=sender_email,
            to_emails=to_email,
            subject=subject,
            html_content=html_body
        )

        try:
            sg = SendGridAPIClient(api_key)
            # Uncomment this if you need SendGrid to store and process data in the EU.
            # sg.set_sendgrid_data_residency("eu")
            sg.send(mail_object)
            logger.info(f"[SendGrid] Email sent to {to_email}")
        except HTTPError as e:
            logger.error(f"[SendGrid] API Error sending to {to_email}: {e.to_dict}")
            raise EmailDeliveryError(internal_detail=str(e.to_dict)) from e
        except Exception as e:
            logger.error(f"[SendGrid] Error sending to {to_email}: {e}", exc_info=True)
            raise EmailDeliveryError() from e

class SMTPProvider(EmailProvider):
    def send_email(self, to_email: str, subject: str, html_body: str) -> None:
        smtp_host = env_config.SMTP_HOST
        smtp_port = env_config.SMTP_PORT
        smtp_password = env_config.SMTP_PASSWORD
        sender_email = app_config.mail.default_sender

        if not all([smtp_host, smtp_password, sender_email]):
            logger.error("SMTP configuration is missing")
            return

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = sender_email
        message["To"] = to_email
        message.set_content("Please enable HTML to view this email")
        message.add_alternative(html_body, subtype="html")

        try:
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.starttls()
                server.login(sender_email, smtp_password)
                server.send_message(message)
            logger.info(f"[SMTP] Email sent successfully to {to_email}")
        except Exception as e:
            logger.error(f"[SMTP] Error sending to {to_email}: {e}", exc_info=True)
            raise EmailDeliveryError() from e

class ConsolePrinter(EmailProvider):
    def send_email(self, to_email: str, subject: str, html_body: str) -> None:
        logger.info("[ConsolePrinter]")
        logger.info(f"To: {to_email}")
        logger.info(f"Subject: {subject}")
        logger.info(f"Html body: {html_body}")


# The Factory
def get_email_provider() -> EmailProvider:
    """Dynamically returns the configured email provider"""
    provider_type = app_config.mail.mail_provider

    if provider_type == "sendgrid":
        return SendGridProvider()
    elif provider_type == "console":
        return ConsolePrinter()

    return SMTPProvider()

def send_verification_email(to_email: str, subject: str, html_body: str) -> None:
    provider = get_email_provider()
    provider.send_email(to_email, subject, html_body)
