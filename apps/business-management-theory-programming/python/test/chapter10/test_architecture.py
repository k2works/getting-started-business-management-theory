import dataclasses
import sqlite3

import pytest

from lib.chapter10.architecture import (
    ArchitectureType,
    Component,
    Connection,
    Interface,
    Product,
    connect_architecture,
    load_product,
    save_product,
    sql_modularity,
)

BODY = Component("本体")
HEATER = Component("加熱部")
PANEL = Component("操作パネル")
APP = Component("アプリ")
USB = Interface("USB 給電", standardized=True)
WIRELESS = Interface("無線通信", standardized=True)
CUSTOM = Interface("専用の配線", standardized=False)

COOKER = Product(
    "調理家電",
    (
        Connection(BODY, HEATER, CUSTOM),
        Connection(BODY, PANEL, USB),
        Connection(PANEL, APP, WIRELESS),
    ),
)


def test_モジュール度は標準のインターフェースでつながる割合() -> None:
    assert COOKER.modularity() == pytest.approx(2 / 3)


def test_すべて標準ならモジュール型で標準がなければインテグラル型() -> None:
    assert COOKER.architecture_type() is ArchitectureType.MODULAR
    custom = Product("専用機", (Connection(BODY, HEATER, CUSTOM),))
    assert custom.architecture_type() is ArchitectureType.INTEGRAL


def test_モジュール度が基準ちょうどならモジュール型() -> None:
    half = Product(
        "半分", (Connection(BODY, HEATER, CUSTOM), Connection(BODY, PANEL, USB))
    )
    assert half.architecture_type() is ArchitectureType.MODULAR
    assert half.architecture_type(threshold=0.6) is ArchitectureType.INTEGRAL


def test_つながりのない製品のモジュール度は求められない() -> None:
    with pytest.raises(ValueError, match="部品のつながりがない"):
        Product("部品 1 つ", ()).modularity()


def test_同じ部品どうしはつながらない() -> None:
    with pytest.raises(ValueError, match="同じ部品どうしは、つながらない"):
        Connection(BODY, BODY, USB)


def test_製品とつながりは作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        COOKER.name = "専用機"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        COOKER.connections[0].interface = USB  # type: ignore[misc]


def test_保存した製品の部品のつながりを取り出せる() -> None:
    connection = connect_architecture()
    save_product(connection, COOKER)
    loaded = load_product(connection, "調理家電")
    assert set(loaded.connections) == set(COOKER.connections)


def test_モジュール度をSQLで求める() -> None:
    connection = connect_architecture()
    save_product(connection, COOKER)
    assert sql_modularity(connection) == pytest.approx(COOKER.modularity())


def test_同じ2つの部品のつながりは向きを変えても2行にできない() -> None:
    connection = connect_architecture()
    twice = Product(
        "重複", (Connection(BODY, PANEL, USB), Connection(PANEL, BODY, CUSTOM))
    )
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        save_product(connection, twice)
