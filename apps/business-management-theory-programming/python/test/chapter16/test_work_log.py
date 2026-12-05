import sqlite3
from datetime import date

import pytest

from lib.chapter15.working_time import has_enough_break
from lib.chapter16.overtime_limit import MonthlyHours, Violation, check_overtime
from lib.chapter16.work_log import (
    connect_work,
    load_work_records,
    load_work_sample,
    monthly_hours,
    night_minutes,
)

H = 60


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_work()
    load_work_sample(connection)
    return connection


def test_終業が始業より前の行は入らない(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO work_record VALUES (5, '2026-11-02', '18:00', '09:00', 60, 0)"
        )


def test_法定休日の印は0か1(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO work_record VALUES (5, '2026-11-02', '09:00', '18:00', 60, 2)"
        )


def test_深夜は22時から5時まで() -> None:
    assert night_minutes(9 * H, 18 * H) == 0
    assert night_minutes(9 * H, 23 * H) == H
    assert night_minutes(0, H) == H
    assert night_minutes(4 * H, 9 * H) == H
    assert night_minutes(22 * H, 24 * H) == 2 * H


def test_表の行から勤務の記録を組み立てる(connection: sqlite3.Connection) -> None:
    records = load_work_records(connection, employee_id=4, month="2026-11")
    assert len(records) == 21
    last_friday = next(r for r in records if r.day == date(2026, 11, 27))
    assert last_friday.worked_minutes == 13 * H
    assert last_friday.night_minutes == H
    sunday = next(r for r in records if r.day == date(2026, 11, 15))
    assert sunday.legal_holiday


def test_深夜の時間は労働時間を超えない(connection: sqlite3.Connection) -> None:
    # 休憩は深夜の外に取ったものとみなし、深夜の時間を労働時間で頭打ちにする
    connection.execute(
        "INSERT INTO work_record VALUES (5, '2026-11-02', '22:00', '24:00', 30, 0)"
    )
    (record,) = load_work_records(connection, employee_id=5, month="2026-11")
    assert record.worked_minutes == 90
    assert record.night_minutes == 90


def test_月の時間外は1日と1週の超過を足し休日労働は分けて数える(
    connection: sqlite3.Connection,
) -> None:
    def hours(employee_id: int) -> MonthlyHours:
        return monthly_hours(load_work_records(connection, employee_id, "2026-11"))

    assert hours(2) == MonthlyHours(0, 0)
    assert hours(3) == MonthlyHours(36 * H, 0)
    assert hours(4) == MonthlyHours(76 * H, 5 * H)


def test_休憩が足りない日を見つける(connection: sqlite3.Connection) -> None:
    short = [
        (employee_id, r.day)
        for employee_id in [2, 3, 4]
        for r in load_work_records(connection, employee_id, "2026-11")
        if not has_enough_break(r)
    ]
    assert short == [(3, date(2026, 11, 30))]


def test_特別条項がなければ月76時間の社員は上限を超える(
    connection: sqlite3.Connection,
) -> None:
    month = monthly_hours(load_work_records(connection, 4, "2026-11"))
    assert check_overtime([month], special_clause=False) == [
        Violation("月 45 時間", "1 か月目: 76 時間")
    ]
    assert check_overtime([month], special_clause=True) == []
