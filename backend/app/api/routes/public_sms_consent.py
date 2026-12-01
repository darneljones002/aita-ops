from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.sms_compliance import (
    CONSENT_TEXT_VERSION,
    PRIVACY_VERSION,
    TERMS_VERSION,
    SMS_DISCLOSURE_TEXT,
)
from app.db.session import get_db
from app.models.sms_consent import SmsConsentEvent
from app.schemas.sms_consent import (
    SmsConsentRequest,
    SmsConsentResponse,
)
from app.services.phone_service import (
    InvalidPhoneNumber,
    normalize_us_phone,
)


router = APIRouter(
    prefix="/api/public",
    tags=["Public SMS Consent"],
)


@router.post(
    "/sms-consent",
    response_model=SmsConsentResponse,
    status_code=status.HTTP_201_CREATED,
)
def save_sms_consent(
    payload: SmsConsentRequest,
    db: Session = Depends(get_db),
):
    # Honeypot submission.
    if payload.companyWebsite.strip():
        # Return success instead of telling bots what failed.
        return SmsConsentResponse(
            success=True,
            operational_opt_in=False,
            marketing_opt_in=False,
        )

    try:
        phone_e164 = normalize_us_phone(payload.phone)
    except InvalidPhoneNumber as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    event = SmsConsentEvent(
        first_name=payload.firstName.strip(),
        last_name=payload.lastName.strip(),
        email=str(payload.email).lower().strip(),
        phone_e164=phone_e164,

        operational_opt_in=payload.operationalOptIn,
        marketing_opt_in=payload.marketingOptIn,

        source="website_sms_consent",

        consent_text_version=CONSENT_TEXT_VERSION,
        privacy_version=PRIVACY_VERSION,
        terms_version=TERMS_VERSION,

        disclosure_text=SMS_DISCLOSURE_TEXT,
    )

    db.add(event)
    db.commit()

    return SmsConsentResponse(
        success=True,
        operational_opt_in=event.operational_opt_in,
        marketing_opt_in=event.marketing_opt_in,
    )