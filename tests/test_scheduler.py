import threading
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from weather.scheduler import next_run, run_daily, wait_until

MSK = ZoneInfo("Europe/Moscow")


def test_next_run_later_today():
    now = datetime(2026, 11, 27, 5, 30, tzinfo=MSK)
    assert next_run(now, time(7, 0)) == datetime(2026, 11, 27, 7, 0, tzinfo=MSK)


def test_next_run_tomorrow_when_time_passed():
    now = datetime(2026, 11, 27, 9, 15, tzinfo=MSK)
    assert next_run(now, time(7, 0)) == datetime(2026, 11, 28, 7, 0, tzinfo=MSK)


def test_next_run_exactly_at_time_goes_to_next_day():
    # Сразу после запуска следующий запуск — завтра, а не повтор в ту же минуту
    now = datetime(2026, 12, 31, 7, 0, tzinfo=MSK)
    assert next_run(now, time(7, 0)) == datetime(2027, 1, 1, 7, 0, tzinfo=MSK)


def test_wait_until_past_moment_returns_at_once():
    assert wait_until(datetime.now(MSK) - timedelta(seconds=1), threading.Event())


def test_wait_until_interrupted_by_stop():
    stop = threading.Event()
    stop.set()
    assert not wait_until(datetime.now(MSK) + timedelta(hours=1), stop)


def test_run_daily_runs_job_and_survives_errors(monkeypatch):
    # Время запуска всегда «уже наступило»: задача вызывается сразу, без ожидания
    monkeypatch.setattr("weather.scheduler.next_run", lambda now, at: now - timedelta(seconds=1))
    stop = threading.Event()
    calls = []

    def job():
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("источник недоступен")
        stop.set()
        return 0

    run_daily(job, time(7, 0), "Europe/Moscow", stop)
    assert len(calls) == 2
