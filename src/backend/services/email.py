import aiosmtplib

from email.message import EmailMessage
from jinja2 import Template
from uuid import UUID

from src.backend.config import settings
from src.backend.services.base import BaseService
from src.backend.services.notifications import NotificationsService
from src.backend.schemas.users import UserAddResponse
from src.backend.schemas.patterns import PatternAnswer
from src.backend.exceptions import ObjectNotFoundException, UserNotFoundException, PatternNotFoundException

class EmailService(BaseService):
    async def send_email(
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

        email = EmailMessage()
        email["From"] = settings.EMAIL_FROM
        email["To"] = user_data.email
        email["Subject"] = pattern.name
        email.set_content(message)

        notification = await NotificationsService(self.db).create_notification(
            pattern.id, user_data.id, 'email', message, mailing_id=mailing_id,
        )

        await aiosmtplib.send(
            email,
            hostname=settings.EMAIL_SMTP_HOST,
            port=settings.EMAIL_SMTP_PORT,
            username=settings.EMAIL_SMTP_USER,
            password=settings.EMAIL_SMTP_PASSWORD,
            use_tls=True,
        )

        await NotificationsService(self.db).set_status(notification.id, 'sent')

        return {"status": "accepted_by_smtp"}
