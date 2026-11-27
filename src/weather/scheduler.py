"""Запуск по расписанию: полный цикл раз в сутки в заданное время.

Работает как отдельный сервис docker compose (scheduler): процесс ждёт времени
из настроек (schedule.daily_at, часовой пояс проекта), запускает задачу и снова ждёт.
"""

from __future__ import annotations

import logging
import signal
import threading
import time as clock
from collections.abc import Callable
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

log = logging.getLogger(__name__)

# Как часто сверяться с часами во время ожидания. Если компьютер «спал», запуск
# произойдёт сразу после пробуждения, а не на сутки позже
CHECK_EVERY_S = 60


def next_run(now: datetime, at: time) -> datetime:
    """Ближайший запуск строго после ``now`` (``now`` — с часовым поясом)."""
    candidate = datetime.combine(now.date(), at, tzinfo=now.tzinfo)
    if candidate <= now:
        candidate = datetime.combine(now.date() + timedelta(days=1), at, tzinfo=now.tzinfo)
    return candidate


def wait_until(moment: datetime, stop: threading.Event) -> bool:
    """Ждёт наступления ``moment``. False — если ожидание прервали (остановка сервиса)."""
    while True:
        left = moment.timestamp() - clock.time()
        if left <= 0:
            return True
        if stop.wait(min(left, CHECK_EVERY_S)):
            return False


def run_daily(job: Callable[[], int], at: time, timezone: str, stop: threading.Event | None = None) -> None:
    """Запускает ``job`` каждый день в ``at`` до сигнала остановки."""
    stop = stop or threading.Event()
    tz = ZoneInfo(timezone)

    # docker compose stop посылает SIGTERM. Процесс в контейнере запущен первым (PID 1),
    # и без своего обработчика сигнал не завершает его — Docker ждёт 10 с и убивает принудительно
    def on_signal(signum: int, _frame: object) -> None:
        log.info("Получен сигнал %s, расписание остановлено", signal.Signals(signum).name)
        stop.set()

    if threading.current_thread() is threading.main_thread():
        signal.signal(signal.SIGTERM, on_signal)
        signal.signal(signal.SIGINT, on_signal)

    while not stop.is_set():
        moment = next_run(datetime.now(tz), at)
        log.info("Следующий запуск по расписанию: %s (%s)", moment.strftime("%d.%m.%Y %H:%M"), timezone)
        if not wait_until(moment, stop):
            break
        log.info("Запуск по расписанию")
        try:
            code = job()
        except Exception as exc:  # ошибка одного запуска не должна останавливать расписание
            log.error("Запуск по расписанию завершился ошибкой: %s: %s", type(exc).__name__, exc)
            log.debug("Подробности", exc_info=True)
        else:
            log.info("Запуск по расписанию закончен, код возврата %d", code)
