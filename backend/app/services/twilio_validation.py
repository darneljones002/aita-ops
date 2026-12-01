from twilio.request_validator import RequestValidator

from app.core.config import settings


validator = RequestValidator(
    settings.twilio_auth_token
)


def validate_twilio_request(
    url: str,
    params: dict,
    signature: str | None,
) -> bool:
    if not signature:
        return False

    return validator.validate(
        url,
        params,
        signature,
    )