from src.backend.repositories.base import BaseRepository

from src.backend.models.notifications import NotificationsORM
from src.backend.schemas.notifications import NotificationAddResponse

class NotificationsRepositry(BaseRepository):
    model = NotificationsORM
    schema = NotificationAddResponse

    