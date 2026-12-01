from sqlalchemy.orm import Session
from twilio.rest import Client

from app.core.config import settings
from app.services.consent_service import require_sms_consent
from app.services.phone_service import normalize_us_phone


client = Client(
    settings.twilio_account_sid,
    settings.twilio_auth_token,
)


def send_sms(
    db: Session,
    to_phone: str,
    body: str,
    message_type: str = "operational",
):
    to_phone = normalize_us_phone(to_phone)

    # Hard compliance gate.
    require_sms_consent(
        db=db,
        phone=to_phone,
        message_type=message_type,
    )

    if settings.message_dry_run:
        return {
            "sid": "dry-run",
            "status": "dry_run",
        }

    message = client.messages.create(
        messaging_service_sid=(
            settings.twilio_messaging_service_sid
        ),
        to=to_phone,
        body=body,
        status_callback=(
            f"{settings.public_api_url}"
            "/api/webhooks/twilio/status"
        ),
    )

    return {
        "sid": message.sid,
        "status": message.status,
    }