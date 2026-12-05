import sqlite3
from collections import defaultdict
from collections.abc import Sequence
from datetime import date

from lib.chapter07.industry import DATA_DIR, load_csv
from lib.chapter11.org_table import connect_organization, load_organization_sample
from lib.chapter15.working_time import (
    WorkRecord,
    daily_overtime_minutes,
    weekly_overtime_minutes,
)
from lib.chapter16.overtime_limit import MonthlyHours

WORK_SCHEMA = """
CREATE TABLE work_record (  -- 勤務の記録
    employee_id INTEGER NOT NULL REFERENCES employee (id),
    day TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL CHECK (start_time < end_time),
    break_minutes INTEGER NOT NULL CHECK (break_minutes >= 0),
    legal_holiday INTEGER NOT NULL CHECK (legal_holiday IN (0, 1)),
    PRIMARY KEY (employee_id, day)
);
"""
NIGHTS = [(0, 5 * 60), (22 * 60, 24 * 60)]  # 深夜（22 時〜翌 5 時）


def connect_work() -> sqlite3.Connection:
    """組織単位と社員の表に、勤務の記録の表を足す。"""
    connection = connect_organization()
    connection.executescript(WORK_SCHEMA)
    return connection


def load_work_sample(connection: sqlite3.Connection) -> None:
    """共通データ（組織単位・社員・勤務の記録）を入れる。"""
    load_organization_sample(connection)
    load_csv(connection, "work_record", DATA_DIR / "work_record.csv")


def _minutes(clock: str) -> int:
    hours, minutes = clock.split(":")
    return int(hours) * 60 + int(minutes)


def night_minutes(start: int, end: int) -> int:
    """始業から終業まで（0 時からの分）のうち、深夜に当たる分。"""
    return sum(max(0, min(end, to) - max(start, since)) for since, to in NIGHTS)


def load_work_records(
    connection: sqlite3.Connection, employee_id: int, month: str
) -> list[WorkRecord]:
    """表の行を読み、ある社員のある月（YYYY-MM）の勤務の記録を組み立てる。"""
    rows = connection.execute(
        "SELECT day, start_time, end_time, break_minutes, legal_holiday"
        " FROM work_record WHERE employee_id = ? AND day LIKE ? ORDER BY day",
        (employee_id, f"{month}-%"),
    ).fetchall()
    records = []
    for day, start_time, end_time, break_minutes, legal_holiday in rows:
        start, end = _minutes(start_time), _minutes(end_time)
        worked = end - start - break_minutes
        # 休憩は深夜の外に取ったものとみなす。深夜は労働時間を超えない
        night = min(night_minutes(start, end), worked)
        record = WorkRecord(
            date.fromisoformat(day), worked, break_minutes, night, bool(legal_holiday)
        )
        records.append(record)
    return records


def monthly_hours(records: Sequence[WorkRecord]) -> MonthlyHours:
    """1 か月の時間外（1 日の超過 ＋ 週ごとの超過）と休日労働を数える。"""
    weeks: defaultdict[tuple[int, int], list[WorkRecord]] = defaultdict(list)
    for record in records:
        weeks[record.day.isocalendar()[:2]].append(record)
    overtime = sum(daily_overtime_minutes(r) for r in records) + sum(
        weekly_overtime_minutes(week) for week in weeks.values()
    )
    return MonthlyHours(overtime, sum(r.holiday_minutes for r in records))
