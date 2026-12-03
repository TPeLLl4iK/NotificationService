from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from src.telegramBot.handlers.user_router import user_router
from src.telegramBot.config import settings

bot = Bot(token=settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

dp.include_router(user_router)

async def start_bot():
    await bot.send_message(settings.ADMIN_ID, f'Бот запущен')


async def stop_bot():
    await bot.send_message(settings.ADMIN_ID, f'Бот остановлен')
