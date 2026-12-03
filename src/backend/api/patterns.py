
from fastapi import APIRouter, Query, Body
from typing import Annotated

from src.backend.services.patterns import NotificationsService
from src.backend.utils.dependencies import DBDep
from src.backend.schemas.patterns import PatternsAddRequest, PatternsPatchRequest, PatternsFilters
from src.backend.exceptions import ObjectNotFoundException, PatternNotFoundHTTPException, PatternNotFoundException
router = APIRouter(prefix="/notifications", tags=["Управление уведомлениями"])



@router.get('/{pattern_id}', summary='Получить шаблон по айди')
async def get_one_pattern(db: DBDep, pattern_id: int):

    try:
        pattern = await NotificationsService(db).get_one_pattern(pattern_id)

    except PatternNotFoundException:
        raise PatternNotFoundHTTPException

    return pattern


@router.get('', summary='Получить отфильтрованные шаблоны')
async def get_patterns(db: DBDep, patternsFilters: Annotated[PatternsFilters, Query()]):

    try:
        filtered_patterns = await NotificationsService(db).get_patterns(patternsFilters)
    
    except PatternNotFoundException:
        raise PatternNotFoundHTTPException
    
    return {'status': 'got', 'patterns': filtered_patterns}


@router.post('', summary='Создать шаблон')
async def create_pattern(
    db: DBDep,
    pattern_data: Annotated[
        PatternsAddRequest,
        Body(
            openapi_examples={
                '1': {
                    'summary': 'Первый пример',
                    'value': {'name': 'Подписка', 'creation_date': '2026-09-29', 'message': '{{ username }}, оплатите подписку, сумма: {{ transaction_sum }}, до {{ event_date }}!',},
                },
                '2': {
                    'summary': 'Второй пример',
                    'value': {'name': 'Подписка 2', 'creation_date': '2025-01-20', 'message': '{{ username }}, оплатите подписку',},
                },
            }
        ),
    ], 

):

    
    data = await NotificationsService(db).create_pattern(pattern_data)
    return {'status': 'added', 'data': data}


@router.delete('', summary='Удалить шаблон')
async def delete_pattern(db: DBDep, pattern_id: int):

    try:
        await NotificationsService(db).delete_pattern(pattern_id)

    except PatternNotFoundException:
        raise PatternNotFoundHTTPException
    
    return {'status': 'deleted'}

@router.put('/{pattern_id}', summary='Полностью поменять шаблон')
async def put_pattern(
    db: DBDep,
    pattern_id:int, 
    pattern_data: Annotated[PatternsAddRequest, Body()]
):

    try:
        await NotificationsService(db).put_pattern(pattern_id, pattern_data)

    except PatternNotFoundException:
        raise PatternNotFoundHTTPException
    
    return {'status': 'changed'}

@router.patch('/{pattern_id}', summary='Частично поменять шаблон')
async def patch_pattern(
    db: DBDep,
    pattern_id: int,
    pattern_data: Annotated[PatternsPatchRequest, Body()]
):

    try:
        await NotificationsService(db).patch_pattern(pattern_id, pattern_data)

    except PatternNotFoundException:
        raise PatternNotFoundHTTPException
    
    return {'status': 'changed'}





#Сделать дату отправки уведомления , когда буду делать автоиазц