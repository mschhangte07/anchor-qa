from pydantic import BaseModel, EmailStr


class VerificationCodeRequest(BaseModel):
    email: EmailStr

class VerifyEmailRequest(BaseModel):
    email: EmailStr
    verification_code: str

class VerifyPasswordResetRequest(BaseModel):
    email: EmailStr
    password_reset_code: str
    new_password: str
