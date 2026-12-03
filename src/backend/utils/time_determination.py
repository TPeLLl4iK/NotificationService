from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def next_daily_run(hour: int, minute: int) -> datetime:
    now = datetime.now(ZoneInfo("Asia/Baku"))

    result = now.replace(
        hour=hour,
        minute=minute,
        second=0,
        microsecond=0,
    )

    if result <= now:
        result += timedelta(days=1)

    return result.astimezone(timezone.utc)


def next_mailing_run(
    hour: int | None,
    minute: int,
    interval_seconds: int | None = None,
) -> datetime:
    if interval_seconds is not None:
        if interval_seconds <= 0:
            raise ValueError("interval_seconds должен быть положительным")
        return datetime.now(timezone.utc) + timedelta(seconds=interval_seconds)
    if hour is None:
        raise ValueError("Для ежедневной рассылки необходим hour")
    return next_daily_run(hour, minute)
