from uuid import UUID

from src.backend.schemas.mailing import LettersRequest
from src.backend.schemas.patterns import PatternAnswer
from src.backend.services.base import BaseService
from src.backend.services.email import EmailService
from src.backend.services.sms import SMSService
from src.backend.services.telegramBot import TelegramBotService


class MailingDeliveryService(BaseService):
    async def send_all(self, mailing_id: UUID, request: LettersRequest, *, channel: str):
        send = {
            "telegram": TelegramBotService(self.db).send_notification,
            "email": EmailService(self.db).send_email,
            "sms": SMSService(self.db).send_sms,
        }[channel]
        users = await self.db.users.get_all_with_filter()
        data = PatternAnswer(
            event_date=request.event_date,
            transaction_sum=request.transaction_sum,
        )

        for user in users:
            await send(
                request.pattern_id, data,
                recipient=user, mailing_id=mailing_id,
            )

        return {"mailing_id": str(mailing_id), "processed": len(users)}
