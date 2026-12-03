from pydantic import BaseModel

from datetime import date

class tgBotSendRequest(BaseModel):
    telegram_id: int
    username: str | None = None
    first_name: str
    sent_time: date
