from typing import Annotated

from fastapi import APIRouter, Body

from src.backend.schemas.users import UserAddRequest, UserPatchRequest, UserAddResponse
from src.backend.services.users import UsersService
from src.backend.utils.dependencies import DBDep
from src.backend.exceptions import UserNotFoundException, UserNotFoundHTTPException

router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.get("", summary="Получить пользователей")
async def get_users(db: DBDep):
    users = await UsersService(db).get_users()
    return {"status": "got", "users": users}


@router.get("/{id}", summary="Получить пользователя по айди", response_model=UserAddResponse)
async def get_one_user(id: int, db: DBDep):

    try:
        user = await UsersService(db).get_one_user(id)

    except UserNotFoundException:
        raise UserNotFoundHTTPException
    
    return 


@router.post("", summary="Создать пользователя")
async def create_user(db: DBDep, user_data: Annotated[UserAddRequest, Body()]):
    data = await UsersService(db).create_user(user_data)
    return {"status": "added", "data": data}


@router.put("/{id}", summary="Полностью поменять пользователя")
async def put_user(id: int, db: DBDep, user_data: Annotated[UserAddRequest, Body()]):
    await UsersService(db).put_user(id, user_data)
    return {"status": "changed"}


@router.delete("/{id}", summary="Удалить пользователя")
async def delete_user(id: int, db: DBDep):
    await UsersService(db).delete_user(id)
    return {"status": "deleted"}


@router.patch(
    "/{id}",
    summary="Изменить данные пользователя",
    response_model=UserAddResponse,
)
async def patch_user(
    id: int,
    user_data: Annotated[UserPatchRequest, Body()],
    db: DBDep,
):
    return await UsersService(db).patch_user(id, user_data)
