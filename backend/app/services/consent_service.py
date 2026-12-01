from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.sms_consent import SmsConsentEvent
from app.services.phone_service import normalize_us_phone


class SmsConsentRequired(Exception):
    pass


def get_latest_sms_preferences(
    db: Session,
    phone: str,
) -> SmsConsentEvent | None:
    phone_e164 = normalize_us_phone(phone)

    statement = (
        select(SmsConsentEvent)
        .where(
            SmsConsentEvent.phone_e164 == phone_e164
        )
        .order_by(
            desc(SmsConsentEvent.created_at),
            desc(SmsConsentEvent.id),
        )
        .limit(1)
    )

    return db.scalar(statement)


def require_sms_consent(
    db: Session,
    phone: str,
    message_type: str,
) -> SmsConsentEvent:
    preferences = get_latest_sms_preferences(
        db,
        phone,
    )

    if preferences is None:
        raise SmsConsentRequired(
            "No SMS consent record exists for this recipient."
        )

    if message_type == "operational":
        if not preferences.operational_opt_in:
            raise SmsConsentRequired(
                "Recipient has not opted in to operational SMS."
            )

    elif message_type == "marketing":
        if not preferences.marketing_opt_in:
            raise SmsConsentRequired(
                "Recipient has not opted in to promotional SMS."
            )

    else:
        raise ValueError(
            f"Unsupported message type: {message_type}"
        )

    return preferences