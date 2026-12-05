import sqlite3

import pytest

from lib.chapter07.industry import (
    connect,
    herfindahl_index,
    industry_hhi,
    load_sample,
)


def test_1社が市場を独占するとハーフィンダール指数は10000() -> None:
    assert herfindahl_index([100]) == 10000


def test_ハーフィンダール指数はシェアの2乗の合計() -> None:
    assert herfindahl_index([30, 25, 20, 15, 10]) == 2250


def test_同じシェアの5社ならハーフィンダール指数は2000() -> None:
    assert herfindahl_index([20, 20, 20, 20, 20]) == 2000


def test_小数のシェアでも求められる() -> None:
    assert herfindahl_index([33.3, 33.3, 33.4]) == pytest.approx(3333.34)


def test_シェアがなければハーフィンダール指数は0() -> None:
    assert herfindahl_index([]) == 0


def test_シェアは0以上100以下でなければならない() -> None:
    assert herfindahl_index([0, 100]) == 10000
    with pytest.raises(ValueError, match="シェアは 0 以上 100 以下"):
        herfindahl_index([-1, 50])
    with pytest.raises(ValueError, match="シェアは 0 以上 100 以下"):
        herfindahl_index([101])


def test_シェアの合計は100を超えてはならない() -> None:
    with pytest.raises(ValueError, match="シェアの合計が 100 を超えている"):
        herfindahl_index([60, 40.5])


def test_データベースには3つのテーブルがある() -> None:
    connection = connect()
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()
    assert rows == [("company",), ("industry",), ("market_share",)]


def test_同じ業界の同じ企業のシェアは2行にできない() -> None:
    connection = connect()
    connection.execute("INSERT INTO industry VALUES (1, '家庭用調理家電')")
    connection.execute("INSERT INTO company VALUES (1, '架空商事')")
    connection.execute("INSERT INTO market_share VALUES (1, 1, 30)")
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        connection.execute("INSERT INTO market_share VALUES (1, 1, 40)")


def test_ない企業のシェアは登録できない() -> None:
    connection = connect()
    connection.execute("INSERT INTO industry VALUES (1, '家庭用調理家電')")
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        connection.execute("INSERT INTO market_share VALUES (1, 99, 30)")


def test_100を超えるシェアは登録できない() -> None:
    connection = connect()
    connection.execute("INSERT INTO industry VALUES (1, '家庭用調理家電')")
    connection.execute("INSERT INTO company VALUES (1, '架空商事')")
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        connection.execute("INSERT INTO market_share VALUES (1, 1, 120)")


def test_共通データを読み込む() -> None:
    connection = connect()
    load_sample(connection)
    count = "SELECT COUNT(*) FROM {}"
    assert connection.execute(count.format("industry")).fetchone() == (2,)
    assert connection.execute(count.format("company")).fetchone() == (6,)
    assert connection.execute(count.format("market_share")).fetchone() == (8,)


def test_業界のハーフィンダール指数をSQLで求める() -> None:
    connection = connect()
    load_sample(connection)
    assert industry_hhi(connection, industry_id=1) == 2250
    assert industry_hhi(connection, industry_id=2) == 3450


def test_シェアのない業界のハーフィンダール指数は0() -> None:
    connection = connect()
    assert industry_hhi(connection, industry_id=1) == 0
