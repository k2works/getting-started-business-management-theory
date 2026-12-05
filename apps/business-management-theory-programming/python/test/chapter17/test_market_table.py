import sqlite3
from collections import Counter

import pytest

from lib.chapter17.consumer import AdopterCategory, Loyalty
from lib.chapter17.market_table import (
    adopters,
    connect_market,
    load_market_sample,
    loyalty_by_customer,
    sales_by_segment,
)


@pytest.fixture
def connection() -> sqlite3.Connection:
    connection = connect_market()
    load_market_sample(connection)
    return connection


def test_態度は1から5(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("INSERT INTO customer VALUES (13, '20 代', 6)")


def test_ない製品の分類は入らない(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("INSERT INTO product VALUES (6, '鍋', '日用品')")


def test_いない顧客の購買は入らない(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO purchase VALUES (41, 99, 1, '2026-11-30', 1500)"
        )


def test_年代ごとの顧客数と売上を売上の多い順に(connection: sqlite3.Connection) -> None:
    assert sales_by_segment(connection) == [
        ("40 代", 3, 300_000),
        ("30 代", 4, 280_000),
        ("20 代", 3, 121_500),
        ("50 代以上", 2, 90_000),
    ]


def test_新製品を最初に買った順に採用者区分を決める(
    connection: sqlite3.Connection,
) -> None:
    assert adopters(connection, product_id=5) == [
        (9, AdopterCategory.INNOVATORS),
        (1, AdopterCategory.EARLY_ADOPTERS),
        (4, AdopterCategory.EARLY_MAJORITY),
        (11, AdopterCategory.EARLY_MAJORITY),
        (5, AdopterCategory.LATE_MAJORITY),
        (8, AdopterCategory.LATE_MAJORITY),
        (3, AdopterCategory.LATE_MAJORITY),
        (12, AdopterCategory.LAGGARDS),
    ]


def test_同じ日に初めて買った顧客は番号の順に並べる(
    connection: sqlite3.Connection,
) -> None:
    connection.execute("INSERT INTO product VALUES (6, '鍋', '買回品')")
    for purchase_id, customer_id in [(41, 3), (42, 2), (43, 1)]:
        connection.execute(
            "INSERT INTO purchase VALUES (?, ?, 6, '2026-11-30', 3000)",
            (purchase_id, customer_id),
        )
    assert [customer for customer, _ in adopters(connection, product_id=6)] == [1, 2, 3]


def test_誰も買っていない製品には採用者がいない(connection: sqlite3.Connection) -> None:
    connection.execute("INSERT INTO product VALUES (6, '鍋', '買回品')")
    assert adopters(connection, product_id=6) == []


def test_態度と購買の回数でロイヤルティを分ける(connection: sqlite3.Connection) -> None:
    result = loyalty_by_customer(connection)
    assert len(result) == 12
    assert {c for c, kind in result.items() if kind is Loyalty.TRUE} == {1, 4, 9, 11}
    assert {c for c, kind in result.items() if kind is Loyalty.LATENT} == {3, 7}
    assert Counter(result.values())[Loyalty.SPURIOUS] == 4


def test_ロイヤルティの基準は引数で変えられる(connection: sqlite3.Connection) -> None:
    result = loyalty_by_customer(connection, repeat_from=5, attitude_from=5)
    assert {c for c, kind in result.items() if kind is Loyalty.TRUE} == {1, 4, 9}
