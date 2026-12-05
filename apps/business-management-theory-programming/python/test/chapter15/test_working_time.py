import dataclasses
from datetime import date

import pytest

from lib.chapter15.working_time import (
    WorkRecord,
    daily_overtime_minutes,
    has_enough_break,
    required_break_minutes,
    weekly_overtime_minutes,
)


def test_6時間までは休憩がいらない() -> None:
    assert required_break_minutes(0) == 0
    assert required_break_minutes(360) == 0


def test_6時間を超えると45分() -> None:
    assert required_break_minutes(361) == 45
    assert required_break_minutes(480) == 45


def test_8時間を超えると1時間() -> None:
    assert required_break_minutes(481) == 60


def test_労働時間は負にならない() -> None:
    with pytest.raises(ValueError, match="労働時間は 0 分以上"):
        required_break_minutes(-1)


def test_勤務の記録の休憩が足りるかを判定する() -> None:
    assert has_enough_break(WorkRecord(date(2026, 4, 1), 480, 45))
    assert not has_enough_break(WorkRecord(date(2026, 4, 1), 481, 45))


def test_1日8時間を超えた分が時間外() -> None:
    assert daily_overtime_minutes(WorkRecord(date(2026, 4, 1), 480, 60)) == 0
    assert daily_overtime_minutes(WorkRecord(date(2026, 4, 1), 540, 60)) == 60


def test_法定休日の労働は時間外ではなく休日労働() -> None:
    record = WorkRecord(date(2026, 4, 5), 540, 60, legal_holiday=True)
    assert daily_overtime_minutes(record) == 0
    assert record.holiday_minutes == 540
    assert WorkRecord(date(2026, 4, 1), 540, 60).holiday_minutes == 0


def test_1週40時間を超えた分は1日の時間外と重ねずに数える() -> None:
    # 月〜土に 7 時間ずつ 6 日で 42 時間。1 日の時間外はなく、週の時間外が 2 時間
    week = [WorkRecord(date(2026, 4, d), 420, 60) for d in range(6, 12)]
    assert weekly_overtime_minutes(week) == 120


def test_1日の時間外を除いて週40時間を数える() -> None:
    # 9 時間 × 5 日 = 45 時間。1 日の時間外が 5 時間で、残りは 8 時間 × 5 日 = 40 時間
    week = [WorkRecord(date(2026, 4, d), 540, 60) for d in range(6, 11)]
    assert sum(daily_overtime_minutes(r) for r in week) == 300
    assert weekly_overtime_minutes(week) == 0


def test_週の時間外は法定休日の労働を数えない() -> None:
    week = [WorkRecord(date(2026, 4, d), 480, 60) for d in range(6, 11)]
    week.append(WorkRecord(date(2026, 4, 12), 480, 60, legal_holiday=True))
    assert weekly_overtime_minutes(week) == 0


def test_深夜の時間は労働時間を超えない() -> None:
    assert WorkRecord(date(2026, 4, 1), 60, 0).night_minutes == 0
    assert WorkRecord(date(2026, 4, 1), 60, 0, night_minutes=60).night_minutes == 60
    with pytest.raises(ValueError, match="深夜の時間は労働時間を超えない"):
        WorkRecord(date(2026, 4, 1), 60, 0, night_minutes=61)


def test_勤務の記録は作った後で変えられない() -> None:
    record = WorkRecord(date(2026, 4, 1), 480, 60)
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.worked_minutes = 0  # type: ignore[misc]
