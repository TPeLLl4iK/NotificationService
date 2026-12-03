from uuid import UUID, uuid4
from starlette.concurrency import run_in_threadpool

from src.backend.schemas.notifications import (
    NotificationAddRequest,
    NotificationStatus,
    NotificationStatusUpdate,
)
from src.backend.schemas.mailing import RepeatingLettersAddRequest, LettersRequest, MailingScheduleCreate
from src.backend.utils.time_determination import next_mailing_run
from src.backend.services.base import BaseService
from src.backend.exceptions import ObjectNotFoundException, NotificationNotFoundException

class NotificationsService(BaseService):
    async def get_notification(self, notification_id: int):

        try:
            notification = await self.db.notifications.get_one(id=notification_id)

        except ObjectNotFoundException:
            raise NotificationNotFoundException
        
        return notification
    
    async def create_notification(
            self, 
            pattern_id: int, 
            recipient_id: int,
            channel: str,
            message: str,
            mailing_id: UUID | None = None,
    ):

        notification = await self.db.notifications.create(
            NotificationAddRequest(
                pattern_id=pattern_id,
                recipient_id=recipient_id,
                channel=channel,
                message=message,
                status='sending',
                error=None,
                mailing_id=mailing_id,
            )
        )

        await self.db.commit()
        return notification

    async def set_status(
        self,
        notification_id: int,
        status: NotificationStatus,
        error: str | None = None,
    ):
        await self.db.notifications.edit(
            NotificationStatusUpdate(status=status, error=error),
            exclude_unset=True,
            id=notification_id,
        )
        await self.db.commit()

    async def create_massive_sending(self, data: LettersRequest, channel: str) -> UUID:
            from src.backend.tasks.tasks import run_mailing_task
            
            mailing_id = uuid4()
            data_for_sending = data.model_dump(mode='json')
            data_for_sending['channel'] = channel
    
            await run_in_threadpool(
                run_mailing_task.apply_async,
                args=[str(mailing_id), data_for_sending],
                task_id=str(mailing_id),
            )
            return mailing_id
    
    async def create_repeating_sending(self, data: RepeatingLettersAddRequest, channel: str) -> UUID:

        data_for_sending = data.model_dump(
            mode="json",
            exclude={"hour", "minute", "repeat_count", "interval_seconds"},
        )
        data_for_sending["channel"] = channel

        schedule = await self.db.mailings.create(
            MailingScheduleCreate(
                id=uuid4(),
                data=data_for_sending,
                # Для интервального расписания время суток не используется.
                hour=data.hour if data.hour is not None else 0,
                minute=data.minute,
                interval_seconds=data.interval_seconds,
                remaining_runs=data.repeat_count,
                is_active=True,
                next_run_at=next_mailing_run(data.hour, data.minute, data.interval_seconds),
            )
        )
        await self.db.commit()
        return schedule.id
    
