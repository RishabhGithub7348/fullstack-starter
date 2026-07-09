from pydantic import BaseModel, EmailStr


class EmailSignupRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str = ""


class VerifyEmailRequest(BaseModel):
    email: EmailStr
    code: str


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class CheckEmailRequest(BaseModel):
    email: EmailStr


class EmailLoginRequest(BaseModel):
    email: EmailStr
    password: str
