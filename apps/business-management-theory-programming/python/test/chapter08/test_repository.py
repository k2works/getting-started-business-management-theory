import dataclasses

import pytest

from lib.chapter07.industry import connect, load_sample
from lib.chapter08.repository import (
    Industry,
    IndustryRepository,
    InMemoryIndustryRepository,
    MarketShare,
    SqliteIndustryRepository,
)

KITCHEN = Industry(
    "家庭用調理家電",
    (MarketShare("架空商事", 30), MarketShare("A社", 25), MarketShare("B社", 20)),
)


def test_業界のハーフィンダール指数はシェアから求める() -> None:
    assert KITCHEN.hhi() == 900 + 625 + 400


def test_シェアがもっとも大きい企業が首位() -> None:
    industry = Industry("業界", (MarketShare("A社", 20), MarketShare("B社", 35)))
    assert industry.leader() == "B社"


@pytest.fixture(params=["メモリ", "SQLite"])
def repository(request: pytest.FixtureRequest) -> IndustryRepository:
    if request.param == "メモリ":
        return InMemoryIndustryRepository()
    return SqliteIndustryRepository(connect())


def test_保存した業界を名前で取り出せる(repository: IndustryRepository) -> None:
    repository.save(KITCHEN)
    assert repository.find("家庭用調理家電") == KITCHEN


def test_ない業界は取り出せない(repository: IndustryRepository) -> None:
    with pytest.raises(LookupError, match="業界 宇宙旅行 はない"):
        repository.find("宇宙旅行")


def test_同じ名前の業界を保存すると置き換わる(repository: IndustryRepository) -> None:
    repository.save(KITCHEN)
    changed = Industry("家庭用調理家電", (MarketShare("A社", 40),))
    repository.save(changed)
    assert repository.find("家庭用調理家電") == changed


def test_共通データの業界をSQLiteから取り出せる() -> None:
    connection = connect()
    load_sample(connection)
    industry = SqliteIndustryRepository(connection).find("家庭用調理家電")
    assert industry.leader() == "架空商事"
    assert industry.hhi() == 2250


def test_業界と市場シェアは作った後で変えられない() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        KITCHEN.name = "業務用厨房機器"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        KITCHEN.shares[0].share = 50  # type: ignore[misc]
