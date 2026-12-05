import dataclasses

import pytest

from lib.chapter11.organization import (
    OrgUnit,
    UnitKind,
    in_equilibrium,
    violates_unity_of_command,
)

KITCHEN = OrgUnit(
    "厨房機器事業部",
    children=(OrgUnit("開発部"), OrgUnit("製造部"), OrgUnit("営業部")),
)
COMPANY = OrgUnit(
    "社長",
    children=(
        OrgUnit("経営企画室", UnitKind.STAFF),
        OrgUnit("調理家電事業部"),
        KITCHEN,
    ),
)


def test_統制範囲は直属の組織単位の数() -> None:
    assert COMPANY.span_of_control() == 3
    assert KITCHEN.span_of_control() == 3
    assert OrgUnit("開発部").span_of_control() == 0


def test_組織単位の数は木のすべての単位を数える() -> None:
    assert COMPANY.count() == 7


def test_階層の数は最も深い枝で決まる() -> None:
    assert COMPANY.depth() == 3
    assert OrgUnit("社長").depth() == 1


def test_スタッフの組織単位を数える() -> None:
    assert COMPANY.staff_names() == ["経営企画室"]


def test_統制範囲が上限を超える組織単位を上から順に返す() -> None:
    assert COMPANY.wide_spans(limit=2) == ["社長", "厨房機器事業部"]
    assert COMPANY.wide_spans(limit=3) == []


def test_組織単位は作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        COMPANY.name = "会長"  # type: ignore[misc]


def test_上司が2人いる人は命令一元化に反する() -> None:
    reports = {"A": ["開発部長"], "B": ["開発部長", "製品の責任者"], "C": []}
    assert violates_unity_of_command(reports) == ["B"]


def test_誘因が貢献以上なら組織均衡が成り立つ() -> None:
    assert in_equilibrium(inducements=100, contributions=80)
    assert in_equilibrium(inducements=100, contributions=100)
    assert not in_equilibrium(inducements=79, contributions=80)
