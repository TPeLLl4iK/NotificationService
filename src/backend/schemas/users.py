from datetime import date

from pydantic import BaseModel, EmailStr, Field


class UserAddRequest(BaseModel):
    username: str | None
    first_name: str
    sent_time: date
    email: EmailStr | None = None
    phone: str | None = None

class UserAddResponse(UserAddRequest):
    id: int
    telegram_id: int | None = None

class UserPatchRequest(BaseModel):

    telegram_id: int | None = Field(default=None, gt=0, le=2**63 - 1)
    username: str | None = Field(default=None, min_length=1)
    first_name: str | None = Field(default=None, min_length=1)
    sent_time: date | None = None
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=1, max_length=32)
