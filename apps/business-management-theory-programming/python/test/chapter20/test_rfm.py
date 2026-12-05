import dataclasses
import sqlite3
from datetime import date

import pytest

from lib.chapter17.market_table import connect_market, load_market_sample
from lib.chapter20.rfm import RfmScore, rfm_scores

AS_OF = date(2026, 12, 1)


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_market()
    load_market_sample(connection)
    return connection


def test_顧客ごとにRFMの3つの値を求める(connection: sqlite3.Connection) -> None:
    scores = {s.customer_id: s for s in rfm_scores(connection, AS_OF)}
    assert len(scores) == 12
    assert scores[9] == RfmScore(9, 3, 5, 223_000, 3, 3, 3)
    assert scores[2] == RfmScore(2, 608, 1, 4_000, 1, 1, 1)


def test_12人の点(connection: sqlite3.Connection) -> None:
    points = {s.customer_id: (s.r, s.f, s.m) for s in rfm_scores(connection, AS_OF)}
    assert points == {
        1: (3, 3, 2),
        2: (1, 1, 1),
        3: (3, 1, 2),
        4: (3, 3, 3),
        5: (2, 2, 2),
        6: (2, 2, 1),
        7: (2, 1, 2),
        8: (3, 2, 2),
        9: (3, 3, 3),
        10: (2, 1, 2),
        11: (3, 2, 2),
        12: (3, 2, 2),
    }


def test_区切りの値ちょうどの境目(connection: sqlite3.Connection) -> None:
    connection.execute(
        "INSERT INTO customer VALUES (13, '20 代', 3), (14, '20 代', 3),"
        " (15, '20 代', 3)"
    )
    connection.execute(
        "INSERT INTO purchase VALUES (41, 13, 4, '2026-09-02', 100000),"
        " (42, 14, 1, '2025-11-30', 1500), (43, 15, 1, '2026-09-01', 1500)"
    )
    by_id = {s.customer_id: s for s in rfm_scores(connection, AS_OF)}
    assert (by_id[13].recency_days, by_id[13].r, by_id[13].m) == (90, 3, 3)
    assert (by_id[14].recency_days, by_id[14].r) == (366, 1)
    assert (by_id[15].recency_days, by_id[15].r) == (91, 2)


def test_区切りの日数ちょうどは上の点(connection: sqlite3.Connection) -> None:
    scores = {s.customer_id: s for s in rfm_scores(connection, AS_OF)}
    assert (scores[6].recency_days, scores[6].r) == (365, 2)
    assert (scores[10].recency_days, scores[10].r) == (342, 2)


def test_合計点の高い順に並べる(connection: sqlite3.Connection) -> None:
    ranked = rfm_scores(connection, AS_OF)
    assert [s.customer_id for s in ranked[:2]] == [4, 9]
    assert ranked[-1].customer_id == 2
    assert [s.total for s in ranked] == sorted((s.total for s in ranked), reverse=True)


def test_区切りは引数で変えられる(connection: sqlite3.Connection) -> None:
    scores = rfm_scores(connection, AS_OF, recency_days=(30, 90))
    by_id = {s.customer_id: s for s in scores}
    assert by_id[1].r == 3
    assert by_id[8].r == 2
    assert by_id[6].r == 1


def test_RFMの点は変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        RfmScore(1, 1, 1, 1, 1, 1, 1).r = 3  # type: ignore[misc]
