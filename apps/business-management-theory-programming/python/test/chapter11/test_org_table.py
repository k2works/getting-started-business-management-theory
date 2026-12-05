import sqlite3

import pytest

from lib.chapter11.org_table import (
    connect_organization,
    headcount,
    load_organization_sample,
    load_tree,
    subtree,
)


def test_組織単位の木を上から順にたどる() -> None:
    connection = connect_organization()
    load_organization_sample(connection)
    assert subtree(connection, "厨房機器事業部") == [
        ("厨房機器事業部", 1),
        ("厨房機器開発部", 2),
        ("厨房機器製造部", 2),
        ("厨房機器営業部", 2),
    ]


def test_組織単位より下のすべての社員を数える() -> None:
    connection = connect_organization()
    load_organization_sample(connection)
    assert headcount(connection, "社長") == 15
    assert headcount(connection, "調理家電事業部") == 8
    assert headcount(connection, "経営企画室") == 1


def test_表からドメインモデルの木を組み立てる() -> None:
    connection = connect_organization()
    load_organization_sample(connection)
    tree = load_tree(connection, "社長")
    assert tree.count() == 10
    assert tree.depth() == 3
    assert tree.staff_names() == ["経営企画室"]


def test_ない組織単位は組み立てられない() -> None:
    connection = connect_organization()
    with pytest.raises(LookupError, match="組織単位 営業本部 はない"):
        load_tree(connection, "営業本部")


def test_ない上位の組織単位は指せない() -> None:
    connection = connect_organization()
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        connection.execute("INSERT INTO org_unit VALUES (1, '開発部', 'ライン', 99)")


def test_組織単位の種類はラインかスタッフ() -> None:
    connection = connect_organization()
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        connection.execute("INSERT INTO org_unit VALUES (1, '社長', '役員', NULL)")
