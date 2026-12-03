
from fastapi import APIRouter, Body, HTTPException, Query
from typing import Annotated, Literal
from uuid import UUID


from src.backend.services.telegramBot import TelegramBotService
from src.backend.services.email import EmailService
from src.backend.services.sms import SMSService
from src.backend.services.notifications import NotificationsService
from src.backend.schemas.mailing import LettersRequest, RepeatingLettersAddRequest
from src.backend.schemas.patterns import PatternAnswer
from src.backend.utils.dependencies import DBDep
from src.backend.exceptions import (
    ObjectNotFoundException, 
    NotificationNotFoundException,
    NotificationNotFoundHTTPException,
    UserNotFoundException,
    UserNotFoundHTTPException,
    PatternNotFoundException,
    PatternNotFoundHTTPException
)
    


Channel = Literal['sms', 'email', 'push', 'telegram']   

router = APIRouter(prefix='/send_message', tags=["Отправка сообщений"])

@router.get('/mailings/{mailing_id}/notifications', summary='Получить уведомление')
async def get_mailing_notifications(notification_id: int, db: DBDep):

    try:
        notification = await NotificationsService(db).get_notification(notification_id)
        
    except NotificationNotFoundException:
        raise NotificationNotFoundHTTPException
    
    return notification


@router.post('/mailings/massive', status_code=202, summary='Отправить массовую рассылку всем пользователям')
async def create_massive_sending_mailing(db: DBDep, data: LettersRequest, channel: Annotated[Channel, Query()]):
    if channel == 'push':
        raise HTTPException(501, 'Push-отправка пока не реализована')

    try:
        res = await NotificationsService(db).create_massive_sending(data, channel)
    except ObjectNotFoundException as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc

    return {'status': 'queued', 'mailing_id': res, 'task_id': res}

@router.post('/mailings/repeating', summary='Создать повторяющуюся рассылку')
async def create_repeating_sending_mailing(db: DBDep, data: RepeatingLettersAddRequest, channel: Annotated[Channel, Query()]):
    if channel == 'push':
        raise HTTPException(501, 'Push-отправка пока не реализована')

    try:
        schedule_id = await NotificationsService(db).create_repeating_sending(data, channel)
    except ObjectNotFoundException as exc:
        raise HTTPException(status_code=404, detail=exc.detail) from exc

    return {'status': 'scheduled', 'schedule_id': schedule_id}



@router.post('/{pattern_id}', summary='Отправить сообщение')
async def send_notification_to_tgBot(
    db: DBDep, 
    pattern_id: int,
    channel: Annotated[Channel, Query()],
    message_with_data: Annotated[
        PatternAnswer,
        Body(
            openapi_examples={
                "notification": {
                    "summary": "Пример данных уведомления",
                    "value": {
                        "username": "TPeLLl4iK",
                        "event_date": "2026-11-26",
                        "transaction_sum": 2000,
                    },
                },
            },
        ),
    ],
):

    try:
        if channel == 'email':
            res = await EmailService(db).send_email(pattern_id, message_with_data)

        elif channel == 'telegram':
            res = await TelegramBotService(db).send_notification(pattern_id, message_with_data)

        elif channel == 'push':
            raise HTTPException(501, 'Push-отправка пока не реализована')

        elif channel == 'sms':
            res = await SMSService(db).send_sms(pattern_id, message_with_data)

    except UserNotFoundException:
        raise UserNotFoundHTTPException

    except PatternNotFoundException:
        raise PatternNotFoundHTTPException
    
    return res


