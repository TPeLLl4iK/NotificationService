import aiohttp
from src.backend.config import settings

from jinja2 import Template
from uuid import UUID
from src.backend.schemas.users import UserAddResponse
from src.backend.schemas.patterns import PatternAnswer
from src.backend.services.notifications import NotificationsService
from src.backend.services.base import BaseService
from src.backend.exceptions import (
    ObjectNotFoundException, 
    UserNotFoundException,
    PatternNotFoundException,
)

class SMSService(BaseService):

    async def send_sms(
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
            pattern.id, user_data.id, 'sms', message, mailing_id=mailing_id,
        )

        async with aiohttp.ClientSession(
            auth=aiohttp.BasicAuth(settings.SMSAERO_EMAIL, settings.SMSAERO_API_KEY),
            timeout=aiohttp.ClientTimeout(total=15),
        ) as session:
            async with session.post(
                "https://gate.smsaero.ru/v2/sms/send",
                data={
                    "number": user_data.phone,
                    "text": message,
                    "sign": settings.SMSAERO_SIGN,
                    "message": message,
                },
            ) as response:
                result = await response.json()

        await NotificationsService(self.db).set_status(
            notification.id, 'sent' if result.get('success') else 'failed',
            error=None if result.get('success') else result.get('message'),
        )
        return result
