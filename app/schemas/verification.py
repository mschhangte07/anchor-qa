from pydantic import BaseModel, EmailStr, Field


class VerificationCodeRequest(BaseModel):
    email: EmailStr

class VerifyEmailRequest(BaseModel):
    email: EmailStr
    verification_code: str

class VerifyPasswordResetRequest(BaseModel):
    email: EmailStr
    password_reset_code: str
    new_password: str = Field(..., min_length=8, max_length=128)
