import sqlite3

import pytest

from lib.chapter09.value_chain import (
    Activity,
    ActivityKind,
    add_business,
    business_margins,
    connect_value_chain,
    margin,
)


def test_主活動は5つで支援活動は4つ() -> None:
    kinds = [activity.kind for activity in Activity]
    assert kinds.count(ActivityKind.PRIMARY) == 5
    assert kinds.count(ActivityKind.SUPPORT) == 4


def test_製造は主活動で調達は支援活動() -> None:
    assert Activity.OPERATIONS.kind is ActivityKind.PRIMARY
    assert Activity.PROCUREMENT.kind is ActivityKind.SUPPORT


def test_マージンは売上高から活動の費用の合計を引いた額() -> None:
    costs = {Activity.OPERATIONS: 500, Activity.TECHNOLOGY: 200}
    assert margin(sales=1000, costs=costs) == 300


def test_費用が売上高を超えるとマージンは負になる() -> None:
    assert margin(sales=100, costs={Activity.OPERATIONS: 150}) == -50


def test_活動の費用は0以上() -> None:
    assert margin(sales=100, costs={Activity.SERVICE: 0}) == 100
    with pytest.raises(ValueError, match="活動の費用は 0 以上"):
        margin(sales=100, costs={Activity.SERVICE: -1})


def test_活動の表には9つの活動が入っている() -> None:
    connection = connect_value_chain()
    rows = connection.execute("SELECT kind, COUNT(*) FROM activity GROUP BY kind")
    assert dict(rows.fetchall()) == {"主活動": 5, "支援活動": 4}


def test_事業ごとのマージンをSQLで求める() -> None:
    connection = connect_value_chain()
    add_business(connection, "家庭用調理家電", 1000, {Activity.OPERATIONS: 600})
    add_business(
        connection,
        "業務用厨房機器",
        800,
        {Activity.OPERATIONS: 300, Activity.SERVICE: 200},
    )
    assert business_margins(connection) == {
        "家庭用調理家電": 400,
        "業務用厨房機器": 300,
    }


def test_費用のない事業のマージンは売上高() -> None:
    connection = connect_value_chain()
    add_business(connection, "献立サービス", 500, {})
    assert business_margins(connection) == {"献立サービス": 500}


def test_負の売上高は登録できない() -> None:
    connection = connect_value_chain()
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        add_business(connection, "献立サービス", -1, {})


def test_同じ事業の同じ活動の費用は2行にできない() -> None:
    connection = connect_value_chain()
    add_business(connection, "献立サービス", 500, {Activity.SERVICE: 100})
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        connection.execute("INSERT INTO activity_cost VALUES (1, 5, 50)")
