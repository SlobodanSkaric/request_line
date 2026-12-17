from pydantic import BaseModel, EmailStr, Field, field_validator


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1,max_length=128)

    @field_validator('email')
    @classmethod
    def normalize_email(cls, email: str) -> str:
        return email.lower().strip()

class RefreshRequest(BaseModel):
    refresh_token:str =  Field(min_length=1,max_length=512)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int