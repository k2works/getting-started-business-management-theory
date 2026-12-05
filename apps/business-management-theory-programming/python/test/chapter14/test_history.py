import dataclasses
from datetime import date

import pytest

from lib.chapter14.history import (
    Employee,
    Entry,
    Grade,
    History,
    Period,
    Position,
)


def test_有効期間は終わりの日を含まない() -> None:
    period = Period(date(2024, 4, 1), date(2025, 4, 1))
    assert period.contains(date(2024, 4, 1))
    assert period.contains(date(2025, 3, 31))
    assert not period.contains(date(2025, 4, 1))
    assert not period.contains(date(2024, 3, 31))


def test_終わりのない有効期間はいまも続いている() -> None:
    assert Period(date(2024, 4, 1)).contains(date(2099, 1, 1))


def test_終わりが始まりより前の有効期間は作れない() -> None:
    with pytest.raises(ValueError, match="終わりは始まりより後"):
        Period(date(2024, 4, 1), date(2024, 4, 1))


def test_有効期間は変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        Period(date(2024, 4, 1)).start = date(2024, 5, 1)  # type: ignore[misc]


def test_履歴の行は変えられない() -> None:
    entry = Entry(Position.STAFF, Period(date(2020, 4, 1)))
    with pytest.raises(dataclasses.FrozenInstanceError):
        entry.value = Position.CHIEF  # type: ignore[misc]


def test_履歴はある日の値を答える() -> None:
    history: History[Position] = History()
    history.change(Position.STAFF, date(2020, 4, 1))
    history.change(Position.CHIEF, date(2023, 4, 1))
    assert history.as_of(date(2019, 3, 31)) is None
    assert history.as_of(date(2023, 3, 31)) is Position.STAFF
    assert history.as_of(date(2023, 4, 1)) is Position.CHIEF


def test_変わった日にいまの行を閉じる() -> None:
    history: History[Position] = History()
    history.change(Position.STAFF, date(2020, 4, 1))
    history.change(Position.CHIEF, date(2023, 4, 1))
    first, second = history.entries
    assert first.period == Period(date(2020, 4, 1), date(2023, 4, 1))
    assert second.period == Period(date(2023, 4, 1))


def test_履歴は日付の順にしか足せない() -> None:
    history: History[Position] = History()
    history.change(Position.STAFF, date(2020, 4, 1))
    with pytest.raises(ValueError, match="日付の順"):
        history.change(Position.CHIEF, date(2020, 4, 1))
    assert len(history.entries) == 1


def test_昇格しても昇進するとは限らない() -> None:
    employee = Employee.hire("佐藤", date(2020, 4, 1), Position.STAFF, Grade.G1)
    employee.upgrade(Grade.G2, date(2023, 4, 1))
    assert employee.grades.as_of(date(2023, 4, 1)) is Grade.G2
    assert employee.positions.as_of(date(2023, 4, 1)) is Position.STAFF


def test_昇進は職位の履歴だけを変える() -> None:
    employee = Employee.hire("佐藤", date(2020, 4, 1), Position.STAFF, Grade.G2)
    employee.promote(Position.CHIEF, date(2024, 4, 1))
    assert employee.positions.as_of(date(2024, 4, 1)) is Position.CHIEF
    assert len(employee.grades.entries) == 1
