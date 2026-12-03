from datetime import datetime
from typing import Literal
from uuid import UUID


from pydantic import BaseModel


NotificationStatus = Literal["sending", "sent", "failed", "unknown"]



class NotificationStatusUpdate(BaseModel):
    status: NotificationStatus
    error: str | None = None


class NotificationAddRequest(BaseModel):
    pattern_id: int
    recipient_id: int
    channel: str
    message: str
    # scheduled_at: datetime
    status: NotificationStatus = "sending"
    error: str | None = None

    mailing_id: UUID | None = None


class NotificationAddResponse(NotificationAddRequest):
    id: int
    created_at: datetime
