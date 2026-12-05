import sqlite3
from datetime import date

import pytest

from lib.chapter14.history import Grade, Position
from lib.chapter14.history_table import (
    connect_history,
    headcount_by_position,
    load_grades,
    load_history_sample,
    position_as_of,
)
from lib.chapter14.pay import point_retirement_allowance


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_history()
    load_history_sample(connection)
    return connection


def test_終わりが始まりより前の行は入らない(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO position_history VALUES (4, '主任', '2026-04-01', '2026-04-01')"
        )


def test_ない職位の行は入らない(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO position_history VALUES (4, '係長', '2026-04-01', NULL)"
        )


def test_同じ社員の同じ日に始まる行は2つ入らない(
    connection: sqlite3.Connection,
) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO grade_history VALUES (4, '3 等級', '2015-04-01', NULL)"
        )


def test_ある日の職位を問い合わせる(connection: sqlite3.Connection) -> None:
    assert position_as_of(connection, 3, date(2020, 3, 31)) is Position.MANAGER
    assert position_as_of(connection, 3, date(2020, 4, 1)) is Position.GENERAL_MANAGER
    assert position_as_of(connection, 3, date(2005, 3, 31)) is None


def test_ある日の職位ごとの人数(connection: sqlite3.Connection) -> None:
    counts = headcount_by_position(connection, date(2025, 4, 1))
    assert counts == {
        Position.STAFF: 6,
        Position.CHIEF: 3,
        Position.MANAGER: 3,
        Position.GENERAL_MANAGER: 2,
        Position.PRESIDENT: 1,
    }
    assert sum(headcount_by_position(connection, date(2010, 4, 1)).values()) == 7


def test_表から職能資格の履歴を組み立てて退職金を計算する(
    connection: sqlite3.Connection,
) -> None:
    grades = load_grades(connection, 14)
    assert [entry.value for entry in grades.entries] == [Grade.G1, Grade.G2, Grade.G3]
    # G1 を 5 年（50）、G2 を 7 年（140）、G3 を 2 年（60）で 250 ポイント
    allowance = point_retirement_allowance(grades, date(2025, 4, 1), 10_000)
    assert allowance == 2_500_000
