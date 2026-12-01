from pydantic import BaseModel, EmailStr, Field


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class ProfileUpdate(BaseModel):
    headline: str | None = Field(None, max_length=200)
    summary: str | None = Field(None, max_length=3000)
    skills: list[str] | None = None
    voice_notes: str | None = Field(None, max_length=1000)


class CheckoutIn(BaseModel):
    plan: str
