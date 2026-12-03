import uvicorn
import sys
import logging
import asyncio

from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from aiogram.types import Update
from aiogram.exceptions import TelegramAPIError
from redis.exceptions import RedisError

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.telegramBot.bot import bot, dp, start_bot, stop_bot
from src.telegramBot.config import settings
from src.backend.init import redis_manager

from src.backend.api.patterns import router as notificationRouter
from src.backend.api.sending import router as telegramBotRouter
from src.backend.api.users import router as usersRouter

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        try:
            await redis_manager.connect()
            logging.info("Redis подключён")
        except RedisError:
            logging.exception(
                "Redis недоступен при запуске. API продолжит работу."
            )

        try:
            # Не задерживаем запуск API надолго.
            async with asyncio.timeout(10):
                await bot.set_webhook(
                    url=settings.get_webhook_url,
                    allowed_updates=dp.resolve_used_update_types(),
                    drop_pending_updates=False,
                )

            logging.info("Webhook настроен")

        except (TelegramAPIError, TimeoutError):
            logging.exception(
                "Не удалось настроить webhook. API продолжит работу."
            )

        # Выполняется и при успешной настройке, и при обработанной ошибке.
        yield

    finally:
        try:
            await bot.session.close()
        finally:
            await redis_manager.close()

app = FastAPI(lifespan=lifespan)

app.include_router(notificationRouter)
app.include_router(telegramBotRouter)
app.include_router(usersRouter)

@app.post("/webhook")
async def webhook(request: Request) -> None:
    logging.info("Received webhook request")
    update = Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot, update)
    logging.info("Update processed")


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css",
    )

if __name__ == '__main__':
    uvicorn.run("src.backend.main:app", host="0.0.0.0", reload=True)
