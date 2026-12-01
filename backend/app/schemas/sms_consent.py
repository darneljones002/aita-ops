from pydantic import BaseModel, EmailStr, Field


class SmsConsentRequest(BaseModel):
    firstName: str = Field(min_length=1, max_length=100)
    lastName: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=7, max_length=50)

    operationalOptIn: bool = False
    marketingOptIn: bool = False

    # Spam honeypot.
    companyWebsite: str = ""


class SmsConsentResponse(BaseModel):
    success: bool
    operational_opt_in: bool
    marketing_opt_in: bool