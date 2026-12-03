import asyncio
from uuid import UUID, uuid4
from datetime import datetime, timezone
from sqlalchemy import select


from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.backend.tasks.celery_app import celery_app
from src.backend.config import settings
from src.backend.models.mailing  import MailingScheduleORM
from src.backend.schemas.mailing import LettersRequest
from src.backend.services.mailing import MailingDeliveryService
from src.backend.utils.db_manager import DBManager
from src.backend.utils.time_determination import next_mailing_run

@celery_app.task(name='run_mailing_task')
def run_mailing_task(mailing_id: str, data: dict):
    return asyncio.run(_run_mailing_task(mailing_id, data))

async def _run_mailing_task(mailing_id: str, data: dict):
    request = LettersRequest.model_validate(data)
    engine = create_async_engine(settings.DB_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with DBManager(session_factory) as db:
            return await MailingDeliveryService(db).send_all(
                UUID(mailing_id), request, channel=data['channel'],
            )
    finally:
        await engine.dispose()

@celery_app.task(name="check_mailing_schedules")
def check_mailing_schedules():
    return asyncio.run(_check_mailing_schedules())

async def _check_mailing_schedules():
    engine = create_async_engine(settings.DB_URL)
    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    queued = 0

    try:
        async with session_factory() as session:
            # Ограничиваем объём работы одной проверки.
            for _ in range(100):
                async with session.begin():
                    query = (
                        select(MailingScheduleORM)
                        .where(
                            MailingScheduleORM.is_active.is_(True),
                            MailingScheduleORM.remaining_runs > 0,
                            MailingScheduleORM.next_run_at
                            <= datetime.now(timezone.utc),
                        )
                        .order_by(MailingScheduleORM.next_run_at)
                        .limit(1)
                        .with_for_update(skip_locked=True)
                    )

                    result = await session.execute(query)
                    schedule = result.scalar_one_or_none()

                    if schedule is None:
                        break

                    mailing_id = str(uuid4())

                    await asyncio.to_thread(
                        run_mailing_task.apply_async,
                        args=[mailing_id, schedule.data],
                        task_id=mailing_id,
                    )

                    schedule.remaining_runs -= 1

                    if schedule.remaining_runs == 0:
                        schedule.is_active = False
                    else:
                        schedule.next_run_at = next_mailing_run(
                            schedule.hour,
                            schedule.minute,
                            schedule.interval_seconds,
                        )

                # session.begin() фиксирует изменения при успешном выходе.
                queued += 1

        return {"queued": queued}
    finally:
        await engine.dispose()

