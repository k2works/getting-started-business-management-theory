import sqlite3
from datetime import date

from lib.chapter07.industry import DATA_DIR, load_csv
from lib.chapter11.org_table import connect_organization, load_organization_sample
from lib.chapter14.history import Grade, History, Position

HISTORY_SCHEMA = """
CREATE TABLE position_history (  -- 職位の履歴
    employee_id INTEGER NOT NULL REFERENCES employee (id),
    position TEXT NOT NULL
        CHECK (position IN ('一般', '主任', '課長', '部長', '社長')),
    valid_from TEXT NOT NULL,
    valid_to TEXT CHECK (valid_from < valid_to),
    PRIMARY KEY (employee_id, valid_from)
);
CREATE TABLE grade_history (  -- 職能資格の履歴
    employee_id INTEGER NOT NULL REFERENCES employee (id),
    grade TEXT NOT NULL CHECK (grade IN ('1 等級', '2 等級', '3 等級', '4 等級')),
    valid_from TEXT NOT NULL,
    valid_to TEXT CHECK (valid_from < valid_to),
    PRIMARY KEY (employee_id, valid_from)
);
"""


def connect_history() -> sqlite3.Connection:
    """組織単位と社員の表に、2 つの履歴の表を足す。"""
    connection = connect_organization()
    connection.executescript(HISTORY_SCHEMA)
    return connection


def load_history_sample(connection: sqlite3.Connection) -> None:
    """共通データ（組織単位・社員）と、職位・職能資格の履歴を入れる。"""
    load_organization_sample(connection)
    for table in ["position_history", "grade_history"]:
        load_csv(connection, table, DATA_DIR / f"{table}.csv")


AS_OF = "valid_from <= :day AND (valid_to IS NULL OR :day < valid_to)"


def position_as_of(
    connection: sqlite3.Connection, employee_id: int, day: date
) -> Position | None:
    """ある日の社員の職位。その日に行がなければ None。"""
    row = connection.execute(
        f"SELECT position FROM position_history WHERE employee_id = :id AND {AS_OF}",
        {"id": employee_id, "day": day.isoformat()},
    ).fetchone()
    return None if row is None else Position(row[0])


def headcount_by_position(
    connection: sqlite3.Connection, day: date
) -> dict[Position, int]:
    """ある日の、職位ごとの人数。"""
    rows = connection.execute(
        f"SELECT position, COUNT(*) FROM position_history WHERE {AS_OF}"
        " GROUP BY position",
        {"day": day.isoformat()},
    ).fetchall()
    return {Position(position): count for position, count in rows}


def load_grades(connection: sqlite3.Connection, employee_id: int) -> History[Grade]:
    """表の行を日付の順に読み、職能資格の履歴（ドメインモデル）を組み立てる。"""
    history: History[Grade] = History()
    rows = connection.execute(
        "SELECT grade, valid_from FROM grade_history"
        " WHERE employee_id = ? ORDER BY valid_from",
        (employee_id,),
    ).fetchall()
    for grade, valid_from in rows:
        history.change(Grade(grade), date.fromisoformat(valid_from))
    return history
