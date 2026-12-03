from src.backend.repositories.base import BaseRepository

from src.backend.models.mailing  import MailingScheduleORM
from src.backend.schemas.mailing import RepeatingLetters

class MailingsRepositry(BaseRepository):
    model = MailingScheduleORM
    schema = RepeatingLetters

    