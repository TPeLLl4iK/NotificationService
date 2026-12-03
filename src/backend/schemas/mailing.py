from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, Field, model_validator

class LettersRequest(BaseModel):
    pattern_id: int
    event_date: date | None = None
    transaction_sum: int | None = None

class RepeatingLettersAddRequest(LettersRequest):

    hour: int | None = Field(default=None, ge=0, le=23)
    minute: int = Field(default=0, ge=0, le=59)
    repeat_count: int = Field(ge=1)
    interval_seconds: int | None = Field(
        default=None, gt=0, le=2_147_483_647,
        description="Интервал в секундах. Если задан, hour и minute не используются.",
    )

    @model_validator(mode="after")
    def validate_schedule(self):
        if self.interval_seconds is None and self.hour is None:
            raise ValueError("Укажите hour для ежедневной рассылки или interval_seconds")
        return self


class MailingScheduleCreate(BaseModel):
    id: UUID
    data: dict
    hour: int = Field(ge=0, le=23)
    minute: int = Field(ge=0, le=59)
    interval_seconds: int | None = Field(default=None, gt=0, le=2_147_483_647)
    remaining_runs: int = Field(ge=1)
    is_active: bool
    next_run_at: datetime


class RepeatingLetters(MailingScheduleCreate):
    remaining_runs: int = Field(ge=0)
