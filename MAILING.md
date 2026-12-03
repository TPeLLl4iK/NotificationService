# Массовая и повторяющаяся рассылка

Один запрос создаёт одну задачу Celery. Worker загружает всех пользователей
через `get_all_with_filter()` и последовательно отправляет каждому сообщение.
Пользователи выбираются в момент выполнения задачи. Канал выбирается query-параметром `channel` (выпадающий список в Swagger):
`telegram`, `email` или `sms`. Push виден в списке, но пока возвращает 501: отправщик не реализован.

Существующие EmailService, SMSService и TelegramBotService создают для каждого
получателя запись `sending`, выполняют отправку и сохраняют `sent`.
SMSService также сохраняет `failed` и текст ответа, если SMS Aero вернул `success=false`.
Обработку исключений пока отложили: исключение останавливает задачу Celery,
текущая запись может остаться в `sending`, последующие пользователи не обрабатываются.
Проверок наличия контактов, автоматических повторов и восстановления нет.
`sent` означает принятие провайдером, а не прочтение или подтверждённую доставку.
Все записи одной рассылки объединяет `mailing_id` (UUID).

## Запуск из корня проекта

Celery уже установлен в локальном `.venv`; для нового окружения:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Миграция добавляет только nullable-поле `mailing_id` и индекс. `status`, `error`
и значения `sent`/`failed` уже были предусмотрены в проекте.

На этой машине обнаружен старый Redis 3.0.504: установленный клиент redis-py 8.1
получает от него `unknown command 'HELLO'`. Для Celery можно запустить отдельный
современный Redis на порту 6380, сохранив прежний сервер кэша:

1. Запустить Docker Desktop.
2. Выполнить `docker compose up -d celery-redis`.
3. Добавить в существующий `.env` строку:

```dotenv
CELERY_BROKER_URL=redis://127.0.0.1:6380/0
```

Если уже есть совместимый сервер Redis, укажите его URL вместо этого примера.
Без `CELERY_BROKER_URL` используется прежний `REDIS_URL`.
API и worker должны читать одинаковый адрес брокера.

В первом терминале запустить worker:

```powershell
.\.venv\Scripts\python.exe -m celery -A src.backend.tasks.celery_app:celery_app worker --loglevel=info --pool=solo -Q notifications
```

`solo` — последовательное выполнение для локальной проверки на Windows.
Celery официально не поддерживает Windows; для развёртывания используйте Linux/WSL.

Во втором терминале запустить API (или перезапустить уже работающий процесс):

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.backend.main:app --reload
```

В Swagger по адресу http://127.0.0.1:8000/docs появится раздел «Отправка сообщений».
Beat для ручного запуска не нужен.

## Запрос

`POST /send_message/mailings?channel=telegram`:

```json
{
  "pattern_id": 1,
  "event_date": "2026-11-26",
  "transaction_sum": 2000
}
```

Укажите ID существующего шаблона. Этот запрос отправляет сообщения **всем**
пользователям, а не одному тестовому адресату. Для Telegram нужен `telegram_id`
и доступ бота к соответствующему чату; для email — `email`, для SMS — `phone`.
В шаблоне `username` заменяется на `first_name` каждого получателя; дата и сумма
общие для этой рассылки. SMTP использует implicit TLS, как прежний EmailService.

Ответ `202`: `status: queued`, `mailing_id` и `task_id`. Запрос не ждёт отправок.
Публикация в Redis вынесена в thread pool, чтобы не блокировать event loop FastAPI.
Шаблон загружается сервисом отправки уже в worker. Отдельной обработки ошибок
публикации и предварительной проверки существования шаблона в API пока нет.

Результаты:

```text
GET /send_message/mailings/{mailing_id}/notifications
GET /send_message/mailings/{mailing_id}/notifications?status=failed
```

До начала обработки, для пустой базы пользователей или неизвестного ID вернётся
пустой список. Это список уже созданных записей, а не индикатор завершения задачи.
Отдельный result backend Celery не требуется — результаты хранятся в PostgreSQL.

## Повторяющаяся рассылка через Celery Beat

Расписание находится в `src/backend/tasks/beat_schedule.py`.
Пример настроен на каждый день в 09:00 по `Asia/Baku`, канал `telegram`,
шаблон `pattern_id=1`. Перед запуском укажите существующий шаблон, канал и данные.
`event_date` и `transaction_sum` передаются как задано в конфигурации:
дата автоматически не меняется на сегодняшнюю.

```python
"schedule": crontab(hour=9, minute=0),  # каждый день в 09:00
```

Для интервала в 24 часа после запуска планировщика вместо календарного времени:

```python
"schedule": 86400.0,  # интервал в секундах
```

Запустите worker указанной выше командой, а в отдельном терминале — один Beat:

```powershell
.\.venv\Scripts\python.exe -m celery -A src.backend.tasks.celery_app:celery_app beat --loglevel=info
```

Beat ставит `run_repeating_mailing_task` в очередь `notifications`.
Worker выполняет задачу, используя общую функцию `_send_mailing`.
Каждый запуск получает новый `task_id`, который используется как `mailing_id`;
его можно найти в логе worker и передать в endpoint просмотра уведомлений.
Выбор пользователей происходит заново при каждом запуске.
API для запуска расписания не нужен: Redis, Beat и worker должны работать.

После изменения конфигурации перезапустите Beat. После изменения задач — worker.
Для одного расписания запускайте только один процесс Beat, иначе будут дубли.
Для отключения удалите запись из `BEAT_SCHEDULE` и перезапустите Beat.
Это не отменяет уже поставленные в очередь или выполняющиеся задачи.
Не удаляйте файл `celerybeat-schedule*` без необходимости: он хранит время
последних запусков. Beat не гарантирует воспроизведение каждого пропущенного
запуска после простоя. Блокировки от одновременного выполнения двух рассылок нет:
выбирайте интервал с учётом времени отправки.

## Код

- `src/backend/api/sending.py` — постановка задачи и чтение результатов.
- `src/backend/tasks/send_emails.py` — подготовка данных и постановка задачи в очередь.
- `src/backend/tasks/tasks.py` — задачи `run_massive_mailing_task`, `run_repeating_mailing_task` и общая асинхронная функция `_send_mailing`.
- `src/backend/tasks/celery_app.py` — приложение Celery.
- `src/backend/tasks/beat_schedule.py` — расписание и параметры повторяющейся рассылки.
- `src/backend/services/mailings.py` — выбор существующего сервиса, `get_all` и цикл.
- `src/backend/services/email.py` — `EmailService.send_email`.
- `src/backend/services/sms.py` — `SMSService.send_sms`.
- `src/backend/services/telegramBot.py` — `TelegramBotService.send_notification`.

Обычные Celery-задачи выполняют асинхронную функцию `_send_mailing`
через `asyncio.run`. Engine SQLAlchemy и Bot
создаются для конкретного запуска и закрываются до завершения его event loop.
Одиночные и массовые отправки используют одни и те же сервисы. Для рассылки
в методы передаются необязательные аргументы `recipient` и `mailing_id`.
Старые вызовы без этих аргументов продолжают искать пользователя по username.

Автоматические повторы при ошибках, восстановление упавшего worker и авторизация
администратора в этот шаг не входят. Ошибка БД останавливает задачу: продолжать
рассылку, когда нельзя сохранить результаты, она не пытается.

Документация: [Celery](https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-celery.html),
[SMS Aero: проверка success](https://smsaero.ru/integration/documentation/api/).
