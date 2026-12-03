from jinja2 import Template

from aiogram import Bot
from uuid import UUID
from src.backend.schemas.users import UserAddResponse
from src.backend.schemas.patterns import PatternAnswer
from src.backend.services.base import BaseService
from src.backend.services.notifications import NotificationsService
from src.backend.exceptions import (
    ObjectNotFoundException, 
    UserNotFoundException,
    PatternNotFoundException,
)

class TelegramBotService(BaseService):
    async def send_notification(
        self, 
        pattern_id: int,
        message_with_data: PatternAnswer,
        *,
        recipient: UserAddResponse | None = None,
        mailing_id: UUID | None = None,
    ):
        try:
            user_data = recipient or await self.db.users.get_userdata_by_username(message_with_data.username)

        except ObjectNotFoundException:
            raise UserNotFoundException

        try:
            pattern = await self.db.patterns.get_one(id=pattern_id)

        except ObjectNotFoundException:
            raise PatternNotFoundException

        tm = Template(pattern.message)
        message = tm.render(
            username=user_data.first_name,
            event_date=message_with_data.event_date,
            transaction_sum=message_with_data.transaction_sum,
        )

        notification = await NotificationsService(self.db).create_notification(
            pattern.id, user_data.id, 'telegram', message, mailing_id=mailing_id,
        )

        from src.telegramBot.config import settings

        # The client belongs to this event loop, not the API's global bot.
        async with Bot(token=settings.BOT_TOKEN) as bot:
            await bot.send_message(user_data.telegram_id, message)

        await NotificationsService(self.db).set_status(notification.id, 'sent')
        
        return {'status': 'sent'}


