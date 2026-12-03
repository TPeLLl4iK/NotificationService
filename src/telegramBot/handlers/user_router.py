from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from src.database import async_session_maker
from src.backend.schemas.tgBot import tgBotSendRequest
from src.backend.utils.db_manager import DBManager


user_router = Router()

@user_router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    async with DBManager(session_factory=async_session_maker) as db:
        user = await db.users.get_one_or_none(telegram_id=message.from_user.id)

        if not user:
            await db.users.create(
                   tgBotSendRequest(
                    telegram_id=message.from_user.id,
                    first_name=message.from_user.first_name,
                    username=message.from_user.username,
                    sent_time=message.date.date(),
                )
            )
            await message.answer(f'Добро пожаловать!')

        else:
            await message.answer(f'С возвращением!')

        await db.commit()